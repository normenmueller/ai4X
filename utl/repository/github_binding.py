"""Read the ai4X repository's GitHub handoff without contacting the provider."""

import json
import re
import subprocess

HANDOFF = ".ai4x/coordination/handoff.json"
BINDING = ".ai4x/binding/github.json"
PREVIOUS = ".ai4x/binding/work-continuity.json"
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
        require(type(data["repository"]) is str and type(data["project_owner"]) is str and
                re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9._-]+", data["repository"]) and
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


def check_handoff(raw):
    # Validate the sole supported reference. Never resolve a path supplied by JSON.
    require(len(raw) <= 8192 and decode(raw) == {
        "state": "external", "binding": "../binding/github.json"
    }, "invalid handoff for ai4X")


def coordination_guide(path):
    return path.startswith(".ai4x/coordination/") and path.endswith(".md")


def tracked_paths(root, label, *, index):
    paths = (".ai4x/coordination", ".ai4x/binding", LEGACY)
    args = ("ls-files", "--stage") if index else ("ls-tree", "-r", "HEAD")
    records = git(root, *args, "-z", "--", *paths).split(b"\0")
    result = set()
    for record in filter(None, records):
        header, name = record.split(b"\t", 1)
        name = name.decode()
        if coordination_guide(name):
            continue
        mode, _, stage = header.split()
        require(mode in (b"100644", b"100755"), f"{label} non-file or symlink in binding")
        require(not index or stage == b"0", f"{label} binding has unresolved merge stages")
        result.add(name)
    return result


def verified_binding(root, label="source", mode="entry"):
    """Historical layouts are valid only on explicitly referred, committed targets."""
    referred = label == "ACTIVE target"
    head = tracked_paths(root, label, index=False) if mode == "entry" or referred else set()
    path = BINDING
    if referred and head in ({PREVIOUS}, {LEGACY}):
        path, = head
    expected = {HANDOFF, BINDING} if path == BINDING else {path}
    for name in expected:
        file = root / name
        kind = "handoff" if name == HANDOFF else "binding"
        require(file.resolve() == file and file.is_file(), f"{label} missing {kind} or symlink")
    for folder in (".ai4x/coordination", ".ai4x/binding"):
        directory = root / folder
        require(not directory.is_symlink(), f"{label} symlink in binding")
        if directory.exists():
            names = (str(p.relative_to(root)) for p in directory.iterdir())
            require(all(name in expected or coordination_guide(name) for name in names),
                    f"{label} competing bindings")
    require(path == LEGACY or not ((root / LEGACY).exists() or (root / LEGACY).is_symlink()),
            f"{label} competing bindings")
    if mode != "static":
        index = tracked_paths(root, label, index=True)
        require(expected <= index, f"{label} binding is not tracked")
        require(index == expected, f"{label} competing tracked bindings")
    if mode == "entry":
        require(expected <= head, f"{label} HEAD binding is unavailable")
        require(head == expected, f"{label} competing tracked bindings")

    if path == BINDING:
        check_handoff((root / HANDOFF).read_bytes())
        if mode == "entry":
            check_handoff(git(root, "show", "HEAD:" + HANDOFF))
            check_handoff(git(root, "show", ":" + HANDOFF))
    legacy = path == LEGACY
    data = read_binding((root / path).read_bytes(), legacy)
    if mode == "entry":
        original = read_binding(git(root, "show", "HEAD:" + path), legacy)
        require(original == data, f"{label} binding differs: HEAD (branch={original['branch']}, issue={original['issue']}), "
                f"worktree (branch={data['branch']}, issue={data['issue']})")
        require(read_binding(git(root, "show", ":" + path), legacy) == data, f"{label} staged binding differs")
    return data
