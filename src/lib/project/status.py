"""Prepare project context, read status or resolve a task. Run only from a trusted project root.

The host must keep the checkout stable and restrict this command to read-only
access. File checks reject indirect paths, not concurrent filesystem changes.
"""

import json
from pathlib import Path
import posixpath
import re
import sys


ROLES = {"principal-adviser", "ai-strategy", "architecture", "capability-governance",
         "critical-reviewer", "implementation", "requirements", "testing"}

# A receiver without tools cannot follow links. Only these project documents
# travel automatically alongside the startup texts and the role's methods.
ARTIFACT_RULES = "governance/quality/agentic-artifacts.md"
ROLE_GUIDANCE = {
    "ai-strategy": (ARTIFACT_RULES,),
    "critical-reviewer": (ARTIFACT_RULES,),
    "requirements": ("coordination/work-management.md", "governance/quality/requirements.md"),
}


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate key")
    return fields


def nonblank(value):
    return isinstance(value, str) and value.strip() and "\0" not in value


def distinct_labels(values):
    return (all(nonblank(value) for value in values)
            and len({" ".join(value.casefold().split()) for value in values}) == len(values))


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value)


def check_assignments(team):
    tasks = team.get("assignments")
    if not isinstance(tasks, dict):
        raise ValueError("missing assignments in team.json")
    for task, rule in tasks.items():
        if (not identifier(task) or not isinstance(rule, dict)
                or rule.keys() - {"required_methods"} != {"deliverable", "role", "method"}
                or not identifier(rule["role"]) or not identifier(rule["method"])):
            raise ValueError("invalid assignment in team.json")
        if "required_methods" in rule:
            extra = rule["required_methods"]
            if not extra or not identifiers(extra) or rule["method"] in extra:
                raise ValueError("invalid required_methods in team.json")
    if (not distinct_labels([rule["deliverable"] for rule in tasks.values()])
            or sorted(rule["role"] for rule in tasks.values()) != sorted(ROLES - {"principal-adviser"})):
        raise ValueError("ambiguous or incomplete assignments in team.json")


def team_routes(team):
    """The bare team contract is identical at assembly and on fresh entry."""
    roles = {role: f"agent/{role}/ROLE.md" for role in ROLES}
    if not isinstance(team, dict):
        raise ValueError("invalid team.json object")
    for key in ("coauthor", "independent_review"):
        triggers = team.get(key)
        if not isinstance(triggers, list) or not triggers or not distinct_labels(triggers):
            raise ValueError(f"invalid team.json triggers for {key}")
    check_assignments(team)
    if (team.get("primary") != "principal-adviser" or team.get("default") != "primary agent"
            or team.get("remote_mutation_executor") != "primary agent"
            or team.get("review_independence") is not True or team.get("roles") != roles):
        raise ValueError("invalid team.json routing or authority")
    return team["roles"]


def read(path):
    """Only fixed routes, validated identifiers and a checked binding filename enter here."""
    source = Path(".ai4x") / path
    if (any(p.is_symlink() for p in (source, *source.parents))
            or not source.is_file()):
        raise ValueError(f"missing or indirect file {source}")
    try:
        text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"cannot read {source}") from error
    if not nonblank(text):
        raise ValueError(f"invalid text in {source}")
    return text


def reject_constant(_):
    raise ValueError("invalid JSON number")


def object_at(path):
    text = read(path)
    try:
        value = json.loads(text, object_pairs_hook=unique_fields, parse_constant=reject_constant)
    except json.JSONDecodeError as error:
        raise ValueError(f"malformed JSON in {path}") from error
    except ValueError as error:
        raise ValueError(f"invalid JSON or duplicate key in {path}") from error
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {path}")
    return value


def check_profile(role, path, text):
    heading, _, body = text.partition("\n")
    if heading.strip().casefold() != "# " + role.replace("-", " ") or not body.strip():
        raise ValueError(f"invalid role profile {path}")
    return text


def policy(team):
    """Expose the current boundaries without returning arbitrary project settings."""
    return {key: team[key] for key in ("default", "coauthor", "independent_review",
                                       "review_independence", "remote_mutation_executor")}


def checked_entry():
    """Always finish the ordered reads before selecting a specialist, even on a direct task call."""
    startup = [{"path": ".ai4x/" + name, "text": read(name)}
               for name in ("BEHAVIOR.md", "CONTEXT.md", "TEAM.md")]
    team = object_at("team.json")
    path = team_routes(team)[team["primary"]]
    profile = check_profile(team["primary"], path, read(path))
    return startup, team, profile


def identifiers(values):
    return (isinstance(values, list) and all(identifier(item) for item in values)
            and len(set(values)) == len(values))


def load_methods(rule, pins, read_text, read_object, *, transfer_profile=None):
    """Load each local source pair once, rejecting back edges before returning any work."""
    role = rule["role"]
    base = f"agent/{role}/cap/"
    methods = {}
    visiting = []

    def visit(name):
        if name in methods:
            return
        if name in visiting:
            cycle = " -> ".join(visiting[visiting.index(name):] + [name])
            raise ValueError(f"cyclic dependency in {base}{cycle}")
        visiting.append(name)
        pin = pins.get(name)
        if not isinstance(pin, dict) or not nonblank(pin.get("version")):
            raise ValueError(f"missing selection for {base}{name}")
        # Always construct paths locally. Origin references are provenance only.
        path = base + name
        text = read_text(path + ".md")
        meta = read_object(path + ".meta.json")
        deps = meta.get("requires") if isinstance(meta, dict) else None
        if (not nonblank(text) or not identifiers(deps) or not identifiers(meta.get("conflicts"))
                or not isinstance(meta.get("do_not_use_when"), list)
                or not distinct_labels(meta["do_not_use_when"])
                or meta.get("id") != name or meta.get("version") != pin["version"]):
            raise ValueError(f"invalid method or metadata at {path}")
        for dependency in deps:
            if dependency not in pins:
                raise ValueError(f"missing dependency {dependency} required by {path}")
            visit(dependency)
        visiting.pop()
        methods[name] = {"text": text, "metadata": meta}

    visit(rule["method"])
    for name in rule.get("required_methods", ()):
        visit(name)
    if transfer_profile is not None:
        # Links can expose a broken selection, but never select or open a file.
        # Check inline and reference destinations, including ./cap/ and anchors.
        destinations = r"\](?:\(|:)\s*<?([^#\s()<>]+)\.md(?=[#>\s)]|$)"
        for link in re.findall(destinations, transfer_profile):
            target = posixpath.normpath(f"agent/{role}/{link}")
            if target.startswith(base) and target[len(base):] not in pins:
                raise ValueError(f"missing selection for {target}")
        # Source and installed manifests can differ in key order. Preserve
        # prerequisite order and check conflicts across the whole selection.
        for name in sorted(pins):
            if not identifier(name):
                raise ValueError("invalid selected capability")
            visit(name)
    for name, pair in methods.items():
        for other in pair["metadata"]["conflicts"]:
            if other in methods:
                raise ValueError(f"conflicting methods in {base}{name} and {other}")
    return methods


def activate(task):
    """Recheck the current rules without repeating their text in each task result."""
    _, team, _ = checked_entry()
    return _assignment(team, task)


def _assignment(team, task, *, self_contained=False):
    """Use only the team validated by checked_entry in this call."""
    rule = team["assignments"].get(task)
    if rule is None:
        raise ValueError("unknown task in team.json")
    role = rule["role"]
    path = team["roles"][role]
    profile = check_profile(role, path, read(path))
    selection = f"agent/{role}/cap.compose.json"
    pins = object_at(selection).get("capabilities")
    if not isinstance(pins, dict):
        raise ValueError(f"invalid selection in {selection}")
    methods = load_methods(rule, pins, read, object_at,
                           transfer_profile=profile if self_contained else None)
    # Relative links in the embedded profile need the same base as the source file.
    return {"task": task, "role": role, "profile_path": ".ai4x/" + path,
            "profile": profile, "methods": methods, "policy": policy(team),
            "deliverable": rule["deliverable"]}


class ReviewBriefError(ValueError):
    """Only fixed field diagnostics may reach the caller."""


def check_review_brief(brief):
    """Inspect a copy. The original brief travels unchanged."""
    if not nonblank(brief):
        raise ReviewBriefError("Missing review brief.")
    heading, _, body = brief.replace("\r\n", "\n").lstrip("\n").partition("\n")
    if heading != "Original requirements":
        raise ReviewBriefError("Start the brief with Original requirements.")
    header, _, rest = body.partition("\n")
    try:
        fields = json.loads(header, object_pairs_hook=unique_fields, parse_constant=reject_constant)
    except (ValueError, RecursionError):
        fields = None
    if (not isinstance(fields, dict) or set(fields) != {"required_signature"}
            or (fields["required_signature"] is not None and not nonblank(fields["required_signature"]))):
        raise ReviewBriefError("Below Original requirements, supply one JSON object with only "
                               "required_signature as a nonblank string or null if unspecified.")
    # Match the first heading even if the criteria are missing.
    criteria, _, subject = ("\n" + rest).partition("\nReview subject\n")
    if not nonblank(criteria) or not nonblank(subject):
        raise ReviewBriefError("Supply criteria and a separate Review subject with content.")


PACKET_LIMIT = 32768
PACKET_START = "Delegated assignment."
TASK_HEADING = "Current task check"
PACKET_END = "End of project instructions."


def delegation(task=None, *, brief=None, nested_task=None, for_receiver=False):
    """Read the current project contract afresh. Never reconstruct it from a chat.

    A receiver without tools needs the resolved assignment in the same transfer.
    A receiver with project access runs its own task check.
    """
    # The start event carries the receiver identity but no copy of the brief.
    if for_receiver and (task is None or brief is not None or nested_task is not None):
        raise ValueError("unexpected receiver input")
    entry = Path("AGENTS.md")
    if entry.is_symlink() or not entry.is_file() or entry.stat().st_size > 32768:
        raise ValueError("invalid project entry")
    text = entry.read_bytes().decode("utf-8")
    if not nonblank(text):
        raise ValueError("empty project entry")
    parts = [PACKET_START + " Return your part to the primary agent without waiting for other agents.",
             "AGENTS.md\n" + text]
    startup, team, _ = checked_entry()
    parts.extend(item["path"] + "\n" + item["text"] for item in startup)
    parts.append(".ai4x/coordination/collaboration.md\n" + read("coordination/collaboration.md"))
    if nested_task in team["assignments"]:
        raise ValueError("second assignment header")
    if task is not None:
        result = _assignment(team, task, self_contained=True)
        if result["role"] == "critical-reviewer" and not for_receiver:
            check_review_brief(brief)
        for name in ROLE_GUIDANCE.get(result["role"], ()):
            parts.append(".ai4x/" + name + "\n" + read(name))
        parts.append(TASK_HEADING + "\n" + json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    else:
        parts.append("Run the required task check for this assignment before working.")
    parts.append(PACKET_END + " Return your contribution or a gap directly to the primary agent.")
    packet = "\n\n".join(parts)
    if len(packet.encode("utf-8")) > PACKET_LIMIT:
        raise ValueError("project instructions exceed the transfer limit")
    return packet


def handoff():
    value = object_at("coordination/handoff.json")
    if value == {"state": "not_started"}:
        return value
    if (value.get("state") == "handoff"
            and set(value) == {"state", "last_result", "current_goal", "next_decision"}
            and all(nonblank(field) for field in value.values())):
        return value
    if value.get("state") == "external" and set(value) == {"state", "binding"}:
        ref = value["binding"]
        if not isinstance(ref, str) or not re.fullmatch(r"\.\./binding/[A-Za-z0-9_-]+\.json", ref):
            raise ValueError("invalid binding path in handoff.json")
        system = object_at(ref[3:]).get("system")
        if not nonblank(system) or not system.isprintable():
            raise ValueError("invalid work system in binding")
        # Never pass credentials or other provider settings to the host.
        return {"state": "external", "system": system}
    raise ValueError("invalid state or fields in handoff.json")


def prepare(*, include_handoff=False):
    """A fresh request needs routing and guidance, never saved work."""
    startup, team, profile = checked_entry()
    result = {"startup": startup, "profile": profile,
              "profile_path": ".ai4x/" + team["roles"][team["primary"]],
              "assignments": team["assignments"], "policy": policy(team)}
    if include_handoff:
        # The adviser has already been checked. Validate the rest before opening saved work.
        for role, path in team["roles"].items():
            if role != team["primary"]:
                check_profile(role, path, read(path))
        current = handoff()
        result["handoff"] = current
        if current["state"] == "handoff":
            result["reply_verbatim"] = "\n".join(
                current[key] for key in ("last_result", "current_goal", "next_decision")
            )
    return result


def main():
    try:
        if len(sys.argv) == 1:
            result = prepare(include_handoff=True)
        elif sys.argv[1:] == ["--prepare"]:
            result = prepare()
        elif len(sys.argv) == 3 and sys.argv[1] == "--task":
            result = activate(sys.argv[2])
        else:
            raise ValueError("expected no arguments, --prepare or --task <id>")
        # Never emit a partial result, even if a transitive prerequisite fails.
        output = json.dumps(result, ensure_ascii=True, separators=(",", ":"))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Project {'status' if len(sys.argv) == 1 else 'task'} unavailable. {error}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
