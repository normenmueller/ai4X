"""Read-only evidence for a Story start. Run with python -B check_ready.py NUMBER."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timedelta

import check_policy as policy

MEMORY = Path(__file__).resolve().parents[1]
QUERY = """
query Ready($owner:String!, $repo:String!, $number:Int!, $before:String) {
  viewer { login }
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    issue(number:$number) {
      id number state
      labels(first:100) { pageInfo { hasNextPage } nodes { name } }
      projectItems(first:100, includeArchived:true) {
        pageInfo { hasNextPage }
        nodes {
          id createdAt isArchived creator { __typename login ... on Bot { id } }
          project { id number owner { ... on User { login } ... on Organization { login } } }
          fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
        }
      }
      timelineItems(last:50, before:$before, itemTypes:[
        ADDED_TO_PROJECT_V2_EVENT, REMOVED_FROM_PROJECT_V2_EVENT, PROJECT_V2_ITEM_STATUS_CHANGED_EVENT
      ]) {
        pageInfo { hasPreviousPage startCursor }
        nodes {
          __typename
          ... on AddedToProjectV2Event {
            id createdAt project { id } actor { __typename login ... on Bot { id } }
          }
          ... on RemovedFromProjectV2Event { id createdAt project { id } }
          ... on ProjectV2ItemStatusChangedEvent {
            id createdAt project { id } actor { __typename login ... on Bot { id } }
            previousStatus status wasAutomated
          }
        }
      }
    }
  }
}
"""


class Unknown(Exception):
    """Only fixed, non-sensitive diagnostics may cross the command boundary."""


class Refused(Exception):
    """The observed facts fail the adopted rule."""


def need(condition, reason):
    if not condition:
        raise Unknown(reason)


def identifier(node):
    value = node["id"]
    need(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_=-]+", value), "invalid GitHub ID")
    return value


def timestamp(node):
    value = node["createdAt"]
    need(isinstance(value, str) and len(value) == 20, "invalid event time")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def configuration():
    def read(name):
        path = policy.file_at(MEMORY, name)
        schema = policy.file_at(MEMORY, f"schema/{path.stem}.schema.json")
        data = policy.load(path)
        policy.validator(schema).validate(data)
        return data

    authority = read("governance/work-authority.json")
    policy.check_authority(authority)
    rule = next(move for move in authority["transitions"] if move["to"] == "Ready")
    binding = read("binding/work-continuity.json")
    need(type(binding["project_number"]) is int, "invalid board number")
    return binding, authority["actors"], rule


def lookup(binding, actors, number, before):
    owner, repo = binding["repository"].split("/")
    variables = dict(owner=owner, repo=repo, number=number, before=before)
    env = os.environ.copy()
    for key in ("GH_TOKEN", "GITHUB_TOKEN", "GH_HOST"):
        env.pop(key, None)
    response = subprocess.run(["gh-gertrud", "api", "graphql", "--input", "-"],
                              input=json.dumps(dict(query=QUERY, variables=variables)).encode(),
                              env=env, capture_output=True, timeout=30)
    need(response.returncode == 0, "GitHub lookup failed, check gh-gertrud access")
    result = json.loads(response.stdout, object_pairs_hook=policy.unique, parse_constant=policy.invalid_number)
    need("errors" not in result, "incomplete GitHub response")
    data = result["data"]
    need(data["viewer"]["login"] == actors["primary agent"], "unexpected GitHub identity")
    repo = data["repository"]
    need(repo["nameWithOwner"] == binding["repository"], "repository mismatch")
    issue = repo["issue"]
    need(issue and type(issue["number"]) is int and issue["number"] == number, "missing or wrong Issue")
    if issue["state"] == "CLOSED":
        raise Refused("Story closed")
    need(issue["state"] == "OPEN", "missing Issue state")
    for field in ("labels", "projectItems"):
        need(issue[field]["pageInfo"]["hasNextPage"] is False, "incomplete labels or project membership")
    levels = [v["name"] for v in issue["labels"]["nodes"] if v["name"].startswith("level:")]
    need(levels == ["level:story"], "expected one Story label")
    matches = []
    for item in issue["projectItems"]["nodes"]:
        project = item["project"]
        need(type(project["number"]) is int, "invalid project number")
        if (project["number"] == binding["project_number"] and
                project["owner"]["login"] == binding["project_owner"]):
            matches.append(item)
    need(len(matches) == 1 and matches[0]["isArchived"] is False, "no unique active board item")
    item = matches[0]
    status = item["fieldValueByName"]["name"]
    need(isinstance(status, str) and status.strip(), "missing item status")
    identity = identifier(issue), identifier(item["project"]), identifier(item)
    need(len(set(identity)) == 3, "conflicting Issue, project or item IDs")
    return (*identity, timestamp(item), status, item.get("creator")), issue["timelineItems"]


def check_membership(joined, creator, added, initial, reserved_ids):
    # GitHub exposes the project, but no project item ID on timeline events.
    delay = timestamp(added) - joined
    if delay == timedelta(0):
        return
    # The project bot can publish both creation events in the next clock second.
    need(delay == timedelta(seconds=1) and initial["createdAt"] == added["createdAt"]
         and initial["previousStatus"] == "" and initial["status"] == "Backlog",
         "unverified membership timing")
    need(isinstance(creator, dict) and creator.get("__typename") == "Bot"
         and creator.get("login") == "github-project-automation"
         and creator == added.get("actor") == initial.get("actor"),
         "unverified membership creator")
    need(identifier(creator) not in reserved_ids, "conflicting membership creator ID")


def observe(binding, actors, rule, number):
    # Work backwards only to the current membership. Never fall back to an older Ready event.
    current = latest = before = previous_time = None
    expected_status = rule["to"]
    cursors, events = set(), set()
    history = []
    while True:
        snapshot, timeline = lookup(binding, actors, number, before)
        need(current is None or current == snapshot, "board changed during pagination")
        current = snapshot
        issue_id, project_id, item_id, joined, status, creator = current
        if status != rule["to"]:
            raise Refused("Story is not Ready")
        page = timeline["pageInfo"]
        need(type(page["hasPreviousPage"]) is bool and timeline["nodes"], "missing project history")
        for event in reversed(timeline["nodes"]):
            event_id = identifier(event)
            need(event_id not in events and event_id not in (issue_id, project_id, item_id),
                 "conflicting history event ID")
            events.add(event_id)
            if identifier(event["project"]) != project_id:
                continue
            when = timestamp(event)
            need(previous_time is None or when <= previous_time, "unordered history")
            if latest is not None:
                need(when < timestamp(latest), "ambiguous timing of latest move")
            previous_time = when
            kind = event["__typename"]
            if kind == "AddedToProjectV2Event":
                need(latest is not None, "no matching transition in current membership")
                check_membership(joined, creator, event, history[-1],
                                 events | {issue_id, project_id, item_id})
                evidence = dict(repository=binding["repository"], number=number, issue=issue_id,
                                project=project_id, item=item_id, membership=event_id, **latest)
                return evidence, current, event, history
            need(kind == "ProjectV2ItemStatusChangedEvent", "missing or conflicting board membership")
            need(event["status"] == expected_status and expected_status, "inconsistent status history")
            history.append(event)
            expected_status = event["previousStatus"]
            need(isinstance(expected_status, str), "invalid previous status")
            if latest is not None:
                continue
            actor = event["actor"]
            need(actor and isinstance(actor["login"], str) and actor["login"].strip()
                 and isinstance(actor["__typename"], str) and actor["__typename"]
                 and type(event["wasAutomated"]) is bool, "missing actor or automation evidence")
            if event["previousStatus"] != rule["from"]:
                raise Refused("unexpected source status")
            if actor["__typename"] != "User" or actor["login"] != actors[rule["actor"]]:
                raise Refused("unexpected decision owner")
            if rule["manual"] and event["wasAutomated"]:
                raise Refused("automated transition")
            latest = dict(event=event_id, createdAt=event["createdAt"], actor=actor["login"],
                          previousStatus=event["previousStatus"], status=status, wasAutomated=event["wasAutomated"])
        need(page["hasPreviousPage"], "current membership is unverified")
        before = page["startCursor"]
        need(isinstance(before, str) and before and before not in cursors, "invalid history cursor")
        cursors.add(before)


def main(argv):
    try:
        need(len(argv) == 1 and re.fullmatch(r"[1-9][0-9]{0,9}", argv[0]), "expected one positive Story number")
        number = int(argv[0])
        need(number <= 2147483647, "Story number out of range")
        try:
            settings = configuration()
        except (ValueError, policy.SchemaError, policy.ValidationError, OSError):
            raise Unknown("invalid policy or board binding") from None
        # Compare the full supporting history, but publish only the decision evidence.
        observation = observe(*settings, number)
        need(observe(*settings, number) == observation, "evidence changed on recheck")
        print(json.dumps(observation[0], sort_keys=True))
        return 0
    except Refused as exc:
        print(f"Not verified: {exc}", file=sys.stderr)
        return 1
    except Unknown as exc:
        print(f"Unverified: {exc}", file=sys.stderr)
    except (OSError, subprocess.SubprocessError):
        print("Unverified: GitHub CLI unavailable or timed out", file=sys.stderr)
    except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
        print("Unverified: malformed or incomplete evidence", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
