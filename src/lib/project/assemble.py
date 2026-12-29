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


def replace_once(text, source, replacement):
    if text.count(source) != 1:
        raise ValueError(f"review changed template source near {source!r}")
    return text.replace(source, replacement)


def role_text(role, text):
    # Keep the adopted role and its local capability links. Route project-specific
    # references to local guidance and drop the historical verification note.
    if role == "critical-reviewer":
        text, note, _ = text.partition("\nThe reviewer retains a [pre-squash")
        if not note:
            raise ValueError("review changed critical reviewer attribution")
        return text
    if role == "principal-adviser":
        return replace_once(text, "answer directly in concise German", "answer concisely in the user's language")
    if role == "ai-strategy":
        return replace_once(text, "../../governance/quality/agentic-artifacts.md",
                            "../../../CONTRIBUTING.md#agent-facing-changes")
    if role == "requirements":
        text = replace_once(text, "../../operation/issue-intake.md#refinement",
                            "../../../CONTRIBUTING.md#refinement")
        return replace_once(text, "../../../src/res/corpus/governance/quality/requirements.md",
                            "../../requirements.md")
    return text


def project(read):
    files = {path: read(SKELETON + path) for path in ("README.md", "CONTRIBUTING.md", "GOVERNANCE.md")}
    for area in ("doc", "src", "utl"):
        files[f"{area}/README.md"] = read(SKELETON + area + ".md")
    for name in ("BEHAVIOR.md", "CONTEXT.md", "attribution.md"):
        files[".ai4x/" + name] = read(SKELETON + name)
    files[".ai4x/state.json"] = encode({"state": "not_started"})
    files[".ai4x/.gitignore"] = "/local/\n"
    rules = read(".ai4x/TEAM.md")
    rules = replace_once(rules, "Address the Product Owner as `nemron`. ", "")
    rules = replace_once(rules, "governance/quality/agentic-artifacts.md#review-triggers",
                         "../CONTRIBUTING.md#agent-facing-changes")
    rules = replace_once(rules, "(governance/work-authority.md#identity-and-permission-separation)",
                         "(../GOVERNANCE.md)")
    files[".ai4x/TEAM.md"] = rules
    patterns = read("src/res/corpus/governance/quality/requirements.md")
    start = patterns.index("Use EARS for every")
    files[".ai4x/requirements.md"] = "# Requirement patterns\n\n" + patterns[start:patterns.index("\nSupply a concrete", start)]

    files[".ai4x/team.json"] = read(".ai4x/team.json")
    team = json.loads(files[".ai4x/team.json"])
    if (team["primary"] != "principal-adviser" or set(team["roles"]) != ROLES
            or set(team["assignments"].values()) != ROLES - {team["primary"]}):
        raise ValueError("review changed bare team")
    for role, path in team["roles"].items():
        if path != f"agent/{role}/ROLE.md":
            raise ValueError(f"unexpected route for {role}")
        base = f".ai4x/agent/{role}/"
        files[base + "ROLE.md"] = role_text(role, read(base + "ROLE.md"))
        selection = base + "cap.compose.json"
        capabilities = json.loads(read(selection))["capabilities"]
        local = {}
        for name, pin in capabilities.items():
            if not re.fullmatch(r"[a-z0-9-]+", name):
                raise ValueError(f"invalid capability name in {selection}")
            contract = "cap/" + name + ".md"
            metadata = "cap/" + name + ".meta.json"
            files[base + contract] = read(base + contract)
            meta = json.loads(read(base + metadata))
            if (meta["id"] != name or meta["version"] != pin["version"]
                    or not set(meta["requires"]) <= capabilities.keys()):
                raise ValueError(f"incomplete selection for {role}/{name}")
            # Selection preserves behavior and dependency edges. Account ownership,
            # historical repository locations and external sources stay upstream.
            fields = ("id", "version", "requires", "conflicts", "do_not_use_when", "distinguish_from")
            files[base + metadata] = encode({key: meta[key] for key in fields})
            local[name] = dict(version=pin["version"], source=contract, metadata=metadata)
        files[selection] = encode({"capabilities": local})
    return files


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
    for path, text in files.items():
        if path != ".ai4x/attribution.md" and re.search(r"nemron|normenmueller|gertrud-ai4x", text):
            raise ValueError(f"source project identity in {path}")
    fields = ["\n".join(inputs), version, entry]
    for path, text in sorted(files.items()):
        fields.extend((path, text))
    sys.stdout.buffer.write("\0".join(fields).encode("utf-8"))


if __name__ == "__main__":
    main()
