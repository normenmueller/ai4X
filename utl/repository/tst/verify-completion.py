"""Send literal Tab to isolated Bash, Zsh and Fish sessions and inspect the resulting argv."""

import fcntl
import os
from pathlib import Path
import pty
import select
import shutil
import signal
import struct
import sys
import tempfile
import termios
import time

ROOT = Path(__file__).resolve().parents[3]
SHELLS = {
    "bash": (["--noprofile", "--norc"], 'source "$SCRIPTS/ai4x.bash"'),
    "zsh": (["-f"], 'fpath=("$SCRIPTS" $fpath)\nautoload -Uz compinit\ncompinit -D -i'),
    "fish": (["--no-config"], 'source "$SCRIPTS/ai4x.fish"'),
}

# Only completion queries reach the real CLI. Capture the literal arguments after Enter.
RECORDER = r"""#!/bin/sh
if [ "$1" = --complete ]; then exec "$BINARY" "$@"; fi
printf '%s\0' "$@" >> "$RECORD"
"""


def wait_for_prompt(fd):
    output = bytearray()
    deadline = time.monotonic() + 10
    while b"\036" not in output:
        timeout = deadline - time.monotonic()
        if timeout <= 0 or not select.select([fd], [], [], timeout)[0]:
            raise AssertionError(f"shell timed out: {output[-500:]!r}")
        chunk = os.read(fd, 8192)
        if not chunk:
            raise AssertionError(f"shell exited: {output[-500:]!r}")
        response = output[-3:] + chunk
        output.extend(chunk)
        # Fish queries terminal attributes on startup. Pretend to be a VT100.
        if b"\x1b[6n" in response:
            os.write(fd, b"\x1b[1;1R")
        if b"\x1b[0c" in response:
            os.write(fd, b"\x1b[?1;2c")


def snapshot(directory):
    result = {}
    for entry in directory.rglob("*"):
        st = entry.lstat()
        result[entry.relative_to(directory)] = st.st_mode, st.st_ino, st.st_mtime_ns
    return result


def exercise(shell, root, binary, scripts):
    project = root / "outside-git"
    project.mkdir()
    wrapper = root / "ai4x"
    wrapper.write_text(RECORDER)
    wrapper.chmod(0o755)
    record = root / "argv"
    flags, setup = SHELLS[shell]
    # The prompt reports exactly when the shell is ready for another line.
    mark = r"function fish_prompt; printf '\036'; end" if shell == "fish" else r"PS1=$'\036'"
    (root / "setup").write_text(setup + "\n" + mark + "\n")
    env = dict(PATH=f"{root}:{os.environ['PATH']}", HOME=str(root), TERM="xterm",
               LC_ALL="C", INPUTRC=os.devnull, BINARY=str(binary), SCRIPTS=str(scripts),
               RECORD=str(record), GIT_CEILING_DIRECTORIES=str(root))

    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(project)
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 160, 0, 0))
        args = [shell, *flags, "-i"]
        if shell == "fish":
            args.extend(["-C", 'source "$HOME/setup"'])
        os.execvpe(shell, args, env)

    def complete(line, *expected, suffix=""):
        before = snapshot(project)
        record.write_bytes(b"")
        os.write(fd, (line + suffix + "\x02" * len(suffix) + "\t\r").encode())
        try:
            wait_for_prompt(fd)
        except AssertionError as error:
            raise AssertionError(f"{shell} {line!r}: {error}") from error
        actual = record.read_text().split("\0")[:-1]
        if actual and actual[-1].endswith("/"):
            actual[-1] = actual[-1][:-1]
        if actual != list(expected):
            raise AssertionError(f"{shell} {line!r}: expected {expected!r}, got {actual!r}")
        if (project / "SENTINEL").exists() or snapshot(project) != before:
            raise AssertionError(f"{shell} {line!r}: completion changed the working directory")

    try:
        if shell != "fish":
            os.write(fd, b'source "$HOME/setup"\r')
        wait_for_prompt(fd)
        complete("ai4x sp", "spawn")
        complete("ai4x --he", "--help")
        complete("ai4x --ve", "--version")
        complete("ai4x --ba", "--ba")
        complete("ai4x spawn --ve", "spawn", "--ve")
        complete("ai4x spawn --ba", "spawn", "--bare")
        complete("ai4x spawn --bare --he", "spawn", "--bare", "--help")
        complete("ai4x spawn --bare --js", "spawn", "--bare", "--json")
        complete("ai4x spawn --bare --ba", "spawn", "--bare", "--ba")
        complete("ai4x spawn --json --ba", "spawn", "--json", "--bare")
        complete("ai4x spawn --bare -- ", "spawn", "--bare", "--")
        (project / "My Notes").write_text("leave intact")
        (project / "-demo").mkdir()
        complete("ai4x spawn --bare -- ", "spawn", "--bare", "--", "-demo")
        complete("ai4x spawn --bare -- -d", "spawn", "--bare", "--", "-demo")
        complete("ai4x spawn --bare -- -demo --js", "spawn", "--bare", "--", "-demo", "--js")
        (project / "etc" / "-demo").mkdir(parents=True)
        complete("ai4x spawn --bare -- ./etc/-d", "spawn", "--bare", "--", "./etc/-demo")
        (project / "target").mkdir()
        complete("ai4x spawn --bare ./target --js", "spawn", "--bare", "./target", "--json")
        for path in ("My Project", "Quote'\"name", "Meta$(touch SENTINEL);$HOME"):
            (project / path).mkdir()
            complete("ai4x spawn --bare ./" + path[:2], "spawn", "--bare", "./" + path)
        complete("ai4x spawn --bare ./target ./My", "spawn", "--bare", "./target", "./My")
        if shell != "fish":
            # Move left with Ctrl-B so Tab must respect arguments after the cursor.
            complete("ai4x spawn --ba", "spawn", "--ba", "--bare", suffix=" --bare")
            complete("ai4x spawn --bare ./My", "spawn", "--bare", "./My", "./target", suffix=" ./target")
            complete("ai4x spawn --js", "spawn", "--json", "--", "-demo", suffix=" -- -demo")
        print(f"[ai4x] {shell} completion: passed")
    finally:
        os.kill(pid, signal.SIGKILL)
        os.close(fd)
        os.waitpid(pid, 0)


if __name__ == "__main__":
    executable = Path(sys.argv[1]).resolve(strict=True)
    directory = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "src/cli/completions"
    for name in SHELLS:
        if not shutil.which(name):
            sys.exit(f"Missing shell for completion tests: {name}")
        with tempfile.TemporaryDirectory() as work:
            exercise(name, Path(work).resolve(), executable, directory)
