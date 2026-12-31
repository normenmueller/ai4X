"""Read the current project's local status. Run only from a trusted project root.

The host must keep the checkout stable and restrict this command to read-only
access. File checks reject indirect paths, not concurrent filesystem changes.
"""

import json
from pathlib import Path
import re
import sys


ROLES = {"principal-adviser", "ai-strategy", "architecture", "capability-governance",
         "critical-reviewer", "implementation", "requirements", "testing"}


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


def team_routes(team):
    """The bare team contract is identical at assembly and on fresh entry."""
    roles = {role: f"agent/{role}/ROLE.md" for role in ROLES}
    if not isinstance(team, dict):
        raise ValueError("invalid team.json object")
    for key in ("coauthor", "independent_review"):
        triggers = team.get(key)
        if not isinstance(triggers, list) or not triggers or not distinct_labels(triggers):
            raise ValueError(f"invalid team.json triggers for {key}")
    tasks = team.get("assignments")
    if (team.get("primary") != "principal-adviser" or team.get("default") != "primary agent"
            or team.get("remote_mutation_executor") != "primary agent"
            or team.get("review_independence") is not True or team.get("roles") != roles
            or not isinstance(tasks, dict) or not distinct_labels(tasks)
            or not all(isinstance(role, str) for role in tasks.values())
            or sorted(tasks.values()) != sorted(ROLES - {team["primary"]})):
        raise ValueError("invalid team.json routing or authority")
    return team["roles"]


def read(path):
    """All paths come from fixed routes or one validated binding filename."""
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


def checked_team():
    routes = team_routes(object_at("team.json"))
    profiles = {role: check_profile(role, path, read(path)) for role, path in routes.items()}
    return profiles["principal-adviser"]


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


def main():
    try:
        # Use a list to preserve both order and the base path for relative links.
        # Nothing is emitted until the entire read has succeeded.
        startup = [{"path": ".ai4x/" + name, "text": read(name)}
                   for name in ("BEHAVIOR.md", "CONTEXT.md", "TEAM.md")]
        profile = checked_team()
        # Do not even open the handoff until every team check has succeeded.
        state = handoff()
    except (OSError, ValueError, RecursionError) as error:
        print(f"Project status unavailable. {error}", file=sys.stderr)
        return 1
    print(json.dumps({"startup": startup, "profile": profile, "handoff": state}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
