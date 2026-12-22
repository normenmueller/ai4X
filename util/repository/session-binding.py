"""Read local session bindings and resolve already-filtered signal candidates offline."""

import json
import re
import subprocess
import sys
from pathlib import Path

BINDING = ".ai4x/binding/work-continuity.json"
LEGACY = ".ai4x/STATE.md"
SIGNAL = "signal:cold-start"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], stderr=subprocess.DEVNULL)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def decode(raw):
    def invalid_number(token):
        raise ValueError(f"invalid JSON number {token}")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_number)


def read_binding(raw, legacy):
    require(len(raw) <= 8192, "oversize work-continuity binding")
    if legacy:
        # Only an explicitly referred historical checkout may use this format.
        text = raw.decode("utf-8")
        require(len(text.splitlines()) <= 80, "oversize historical binding")
        require(text.startswith("# ai4X Work State\n"), "invalid legacy title")
        require(re.findall(r"^## (.+)$", text, re.M) ==
                ["Return context", "Route", "Authority boundary", "Concurrency limit"],
                "invalid legacy sections")
        require(not re.search(r"^(Status|Work status|Execution authorization|Gate status|Pull Request|HEAD|Revision): ", text, re.M),
                "mutable legacy state")
        require(not re.search(r"/(Users|home|var|private|tmp|Volumes|opt|mnt|srv)/|[A-Za-z]:\\", text),
                "machine-local legacy path")
        fields = unique(re.findall(r"^(Schema|Applies on branch|Owning Issue): (.*)$", text, re.M))
        require(fields.get("Schema") == "ai4x-work-state-v1", "unknown legacy schema")
        data = {"branch": fields.get("Applies on branch"), "issue": fields.get("Owning Issue")}
    else:
        data = decode(raw)
        require(type(data) is dict and set(data) == {
            "schema", "repository", "project_owner", "project_number", "branch", "issue"
        }, "unexpected or missing work-continuity fields")
        require(data["schema"] == "ai4x-work-continuity-v1", "unknown binding schema")
        require(re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9._-]+", data["repository"]) and
                re.fullmatch(r"[a-zA-Z0-9-]+", data["project_owner"]) and
                type(data["project_number"]) is int and data["project_number"] > 0,
                "invalid provider binding")

    branch, issue = data["branch"], data["issue"]
    require(type(branch) is str and branch and
            git(".", "check-ref-format", "--branch", branch).decode("utf-8") == branch + "\n",
            "invalid branch")
    require(type(issue) is str and re.fullmatch(r"none|signal:cold-start|#[1-9][0-9]*", issue),
            "invalid owning Issue")
    require(issue != SIGNAL or branch == "trunk", "signal:cold-start binding requires trunk")
    return data


def verify(root, label, mode):
    legacy = bool(label == "ACTIVE target"
                  and not git(root, "ls-tree", "HEAD", "--", BINDING)
                  and git(root, "ls-tree", "HEAD", "--", LEGACY))
    path = LEGACY if legacy else BINDING
    file = root / path
    require(file.is_file() and file.resolve() == file, f"{label} missing binding or symlink")
    other = BINDING if legacy else LEGACY
    require(not (root / other).exists(), f"{label} competing bindings")
    data = read_binding(file.read_bytes(), legacy)
    branch, issue = data["branch"], data["issue"]
    if mode in ("runtime", "entry"):
        require(git(root, "ls-files", "--", path), f"{label} binding is not tracked")
    if mode == "entry":
        require(not git(root, "ls-files", "--", other) and not git(root, "ls-tree", "HEAD", "--", other),
                f"{label} competing tracked bindings")
        require(not git(root, "ls-files", "-u", "--", path), f"{label} binding has unresolved merge stages")
        try:
            head = git(root, "show", "HEAD:" + path)
        except subprocess.CalledProcessError:
            raise ValueError(f"{label} HEAD binding is unavailable") from None
        original = read_binding(head, legacy)
        require(original == data, f"{label} binding differs: HEAD (branch={original['branch']}, issue={original['issue']}), "
                f"worktree (branch={branch}, issue={issue})")
        require(read_binding(git(root, "show", ":" + path), legacy) == data, f"{label} staged binding differs")
        if not legacy:
            for owner in ("team.json", "startup.json", "governance/work-authority.json"):
                relative = ".ai4x/" + owner
                target = root / relative
                require(target.resolve() == target and target.is_file() and git(root, "ls-files", "--", relative),
                        f"{label} missing tracked entry file {owner}")
                contents = decode(target.read_bytes())
                require(isinstance(contents, dict) and contents and
                        contents == decode(git(root, "show", "HEAD:" + relative)) ==
                        decode(git(root, "show", ":" + relative)), f"{label} changed entry file {owner}")
            if issue == "none":
                trailers = git(root, "log", "-1", "--format=%(trailers:key=AI4X-Return,unfold)").decode()
                entries = [line for line in trailers.splitlines() if line.strip()]
                require(len(entries) == 1 and entries[0].partition(":")[2].strip(),
                        f"{label} missing or ambiguous direct return point")
    print(branch)
    print(issue)
    if not legacy:
        print(data["repository"], data["project_owner"], data["project_number"])


def select(matches):
    require(type(matches) is list and len(matches) == 1, "expected exactly one open signal Issue")
    candidate = matches[0]
    require(type(candidate) is dict and set(candidate) == {"number"} and
            type(candidate["number"]) is int and candidate["number"] > 0,
            "invalid Issue number")
    return candidate["number"]


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--select"]:
            print(select(decode(sys.stdin.buffer.read())))
        else:
            _, root, label, mode = sys.argv
            require(mode in ("entry", "runtime", "static"), "unknown check")
            verify(Path(root).resolve(), label, mode)
    except (ValueError, TypeError, OSError, subprocess.CalledProcessError, RuntimeError) as error:
        sys.exit(f"[ai4x] ERROR session-continuity: {error}")
