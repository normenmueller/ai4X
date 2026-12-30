"""Select verification for a complete change. Only proven documentation is exempt."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
GUIDES = {
    "AGENTS.md", "CODE_OF_CONDUCT.md", "GOVERNANCE.md",
    "LICENSING.md", "README.md", "SECURITY.md", ".github/copilot-instructions.md",
}
OPTIONS = "src/cli/src/lib/AI4X/CLI/Options.hs"
HELP_PATHS = {OPTIONS, "src/cli/tst/Main.hs", "utl/repository/tst/verify-spawn.py"}
REASONS = {
    "documentation": "Repository documentation only. Structure and licensing checks apply.",
    "inspect-help": "Technical. Inspect the entire diff for help wording only before deferring Linux for Mac feedback.",
    "technical": "Full verification required before preview or review.",
}


def template_inputs():
    # Use the compiler's input list, not a second list of roles or capabilities.
    data = subprocess.check_output([sys.executable, "-I", ROOT / "src/lib/project/assemble.py"])
    sources, version, entry, _ = data.split(b"\0", 3)
    if not sources or not version or not entry:
        raise ValueError("Incomplete template inventory")
    return set(sources.decode().splitlines())


def guide(path):
    if path.startswith(".ai4x/governance/") or path == ".ai4x/operation/cli-preview.md":
        return False  # These govern verification itself.
    return path in GUIDES or (path.startswith(("doc/", ".ai4x/")) and path.endswith(".md"))


def classify(paths, inputs=None):
    if OPTIONS in paths and paths <= HELP_PATHS:
        # This is a prompt for human/agent inspection, never a waiver.
        return "inspect-help"
    if not paths or not all(map(guide, paths)):
        return "technical"
    # Changes to the assembler or its JSON selections already count as technical.
    if paths & (template_inputs() if inputs is None else inputs):
        return "technical"
    return "documentation"


def select(root, event, base, head):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.PIPE)

    def paths(*args):
        return {os.fsdecode(p) for p in git(*args).split(b"\0") if p}

    def diff(*args):
        return paths("diff", "--name-only", "--no-renames", "-z", *args, "--")

    try:
        if event == "local":
            base = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
            head = git("rev-parse", "HEAD").decode().strip()
        elif event not in ("push", "pull_request"):
            return "technical"
        if not all(re.fullmatch(r"[a-f0-9]{40}", oid) and oid != "0" * 40 for oid in (base, head)):
            return "technical"
        if event != "push":
            # Never pick one arbitrary base when history has several.
            base, = git("merge-base", "--all", base, head).decode().splitlines()
        changed = diff(base, head)
        if event == "local":
            # A staged edit can be undone in the working tree and still ship.
            changed |= diff("--cached", head) | diff()
            changed |= paths("ls-files", "--others", "--exclude-standard", "-z", "--")
        return classify(changed)
    except (OSError, ValueError, subprocess.CalledProcessError):
        return "technical"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", metavar="BASE", help="compare with BASE including pending work")
    mode.add_argument("--ci", action="store_true", help="read the verify workflow event")
    args = parser.parse_args()
    if args.ci:
        env = os.environ
        event = env["EVENT_NAME"]
        base, head = (("EVENT_BASE_SHA", "EVENT_HEAD_SHA") if event == "pull_request"
                      else ("EVENT_BEFORE", "CURRENT_SHA"))
        result = select(ROOT, event, env.get(base, ""), env.get(head, ""))
        with open(env["GITHUB_OUTPUT"], "a") as out:
            print("haskell_required=" + str(result != "documentation").lower(), file=out)
        with open(env["GITHUB_STEP_SUMMARY"], "a") as summary:
            print(REASONS[result], file=summary)
    else:
        print(REASONS[select(ROOT, "local", args.local, "HEAD")])


if __name__ == "__main__":
    main()
