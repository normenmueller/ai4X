"""Build the bare template from an explicit selection of this source release.

The compiler reads a NUL-delimited stream of UTF-8 fields. No directory walks,
network requests, Git commands or reads from the user's project are involved.
"""

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
SKELETON = "src/res/skeleton/bare/"
ROLES = {"principal-adviser", "ai-strategy", "architecture", "capability-governance",
         "critical-reviewer", "implementation", "requirements", "testing"}


def encode(data):
    return json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


# Only these shared rules and their local dependencies belong in every project.
# Project settings, current work and provider connections stay in the source checkout.
SHARED = (
    "TEAM.md", "team.json", ".gitignore",
    "context/project.md",
    "coordination/collaboration.md", "coordination/work-management.md",
    "governance/quality/agentic-artifacts.md", "governance/quality/requirements.md",
    "operation/delivery.md",
)


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate key in bare team data")
    return fields


def project(read):
    files = {"README.md": read(SKELETON + "README.md")}
    for area in ("doc", "src", "utl"):
        files[f"{area}/README.md"] = read(SKELETON + area + ".md")
    for name in ("BEHAVIOR.md", "CONTEXT.md", "attribution.md"):
        files[".ai4x/" + name] = read(SKELETON + name)
    files[".ai4x/governance/work-authority.md"] = read(SKELETON + "work-authority.md")
    files[".ai4x/coordination/handoff.json"] = encode({"state": "not_started"})
    for name in SHARED:
        files[".ai4x/" + name] = read(".ai4x/" + name)

    team = json.loads(files[".ai4x/team.json"], object_pairs_hook=unique_fields)
    if (team["primary"] != "principal-adviser" or team["default"] != "primary agent"
            or team["remote_mutation_executor"] != "primary agent"
            or team["review_independence"] is not True or set(team["roles"]) != ROLES
            or not all(task.strip() for task in team["assignments"])
            or sorted(team["assignments"].values()) != sorted(ROLES - {team["primary"]})):
        raise ValueError("review changed bare team")
    for role, path in team["roles"].items():
        if path != f"agent/{role}/ROLE.md":
            raise ValueError(f"unexpected route for {role}")
        base = f".ai4x/agent/{role}/"
        files[base + "ROLE.md"] = read(base + "ROLE.md")
        selection = base + "cap.compose.json"
        capabilities = json.loads(read(selection), object_pairs_hook=unique_fields)["capabilities"]
        if not capabilities:
            raise ValueError(f"empty capability selection for {role}")
        local = {}
        for name, pin in capabilities.items():
            if not re.fullmatch(r"[a-z0-9-]+", name):
                raise ValueError(f"invalid capability name in {selection}")
            contract = "cap/" + name + ".md"
            metadata = "cap/" + name + ".meta.json"
            files[base + contract] = read(base + contract)
            files[base + metadata] = read(base + metadata)
            meta = json.loads(files[base + metadata], object_pairs_hook=unique_fields)
            if (meta["id"] != name or meta["version"] != pin["version"]
                    or not set(meta["requires"]) <= capabilities.keys()):
                raise ValueError(f"incomplete selection for {role}/{name}")
            # Keep source evidence distinct from the paths that resolve offline.
            local[name] = dict(version=pin["version"], source=contract, metadata=metadata, origin=pin)
        files[selection] = encode({"capabilities": local})
    return files


def check_identity(path, text):
    # A bibliographic URL may cite a repository under the publisher's account.
    # No account may be assigned to a role or carried as an authority.
    if path.endswith(".meta.json"):
        metadata = json.loads(text)
        if "owner" in metadata:
            raise ValueError(f"unexpected capability owner in {path}")
        for source in metadata["sources"]:
            source["url"] = source["url"].removeprefix("https://github.com/normenmueller/")
        text = encode(metadata)
    if path != ".ai4x/attribution.md" and re.search(r"nemron|normenmueller|gertrud-ai4x", text):
        raise ValueError(f"source project identity in {path}")


def main():
    inputs = []

    def read(path):
        source = ROOT / path
        if source.resolve() != source:
            raise ValueError(f"indirect source {path}")
        value = source.read_text(encoding="utf-8")
        if not value.strip() or "\0" in value:
            raise ValueError(f"unreadable template source {path}")
        inputs.append(path)
        return value

    version = read(SKELETON + "release").strip()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.+-]*", version):
        raise ValueError("invalid release identifier")
    entry = read(SKELETON + "entry.md")
    files = project(read)
    check_identity("entry.md", entry)
    for path, text in files.items():
        check_identity(path, text)
    fields = ["\n".join(inputs), version, entry]
    for path, text in sorted(files.items()):
        fields.extend((path, text))
    sys.stdout.buffer.write("\0".join(fields).encode("utf-8"))


if __name__ == "__main__":
    main()
