"""Read-only PO evidence. Run python -B check_ready.py [--admission] NUMBER."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timedelta
from html.parser import HTMLParser

import check_policy as policy

MEMORY = Path(__file__).resolve().parents[1]
QUERY = """
query Ready($owner:String!, $repo:String!, $number:Int!, $before:String) {
  viewer { login }
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    issue(number:$number) {
      id number state body bodyHTML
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
        ADDED_TO_PROJECT_V2_EVENT, REMOVED_FROM_PROJECT_V2_EVENT, PROJECT_V2_ITEM_STATUS_CHANGED_EVENT,
        CLOSED_EVENT, REOPENED_EVENT
      ]) {
        pageInfo { hasPreviousPage startCursor }
        nodes {
          __typename
          ... on ReopenedEvent { id createdAt }
          ... on ClosedEvent { id createdAt stateReason }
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
    binding = read("binding/work-continuity.json")
    need(type(binding["project_number"]) is int, "invalid board number")
    return binding, authority


def lookup(binding, actors, number, before, target):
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
        raise Refused("Issue closed")
    need(issue["state"] == "OPEN", "missing Issue state")
    for field in ("labels", "projectItems"):
        need(issue[field]["pageInfo"]["hasNextPage"] is False, "incomplete labels or project membership")
    if target == "Ready":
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
    field = item["fieldValueByName"]
    status = field and field["name"]
    need(isinstance(status, str) and status.strip(), "missing item status")
    identity = identifier(issue), identifier(item["project"]), identifier(item)
    need(len(set(identity)) == 3, "conflicting Issue, project or item IDs")
    body = (issue.get("body"), summary_sections(issue.get("bodyHTML")))
    return (*identity, timestamp(item), status, item.get("creator"), body), issue["timelineItems"]


def check_membership(joined, creator, added, initial, reserved_ids):
    # GitHub exposes the project, but no project item ID on timeline events.
    delay = timestamp(added) - joined
    if delay == timedelta(0):
        return
    # The project bot can publish both creation events in the next clock second.
    need(delay == timedelta(seconds=1) and initial["createdAt"] == added["createdAt"]
         and type(initial["wasAutomated"]) is bool
         and initial["previousStatus"] == "" and initial["status"] in ("Inbox", "Backlog"),
         "unverified membership timing")
    need(isinstance(creator, dict) and creator.get("__typename") == "Bot"
         and creator.get("login") == "github-project-automation"
         and creator == added.get("actor") == initial.get("actor"),
         "unverified membership creator")
    need(identifier(creator) not in reserved_ids, "conflicting membership creator ID")


def personal(event, *logins):
    actor = event["actor"]
    need(actor and isinstance(actor["login"], str) and actor["login"].strip()
         and isinstance(actor["__typename"], str) and actor["__typename"]
         and type(event["wasAutomated"]) is bool, "missing actor or automation evidence")
    if actor["__typename"] != "User" or actor["login"] not in logins:
        raise Refused("unexpected decision owner")
    if event["wasAutomated"]:
        raise Refused("automated transition")


class Sections(HTMLParser):
    """Use GitHub's rendering to distinguish headings from comments and example code."""

    def __init__(self):
        super().__init__()
        self.headings = []
        self.in_heading = False
        self.has_text = False

    def handle_starttag(self, tag, attrs):
        if re.fullmatch("h[1-6]", tag):
            self.headings.append("")
            self.in_heading = True

    def handle_endtag(self, tag):
        if re.fullmatch("h[1-6]", tag):
            self.in_heading = False

    def handle_data(self, data):
        if self.in_heading:
            self.headings[-1] += data
        elif len(self.headings) == 1 and re.search(r"\w", data):
            self.has_text = True


def summary_sections(html):
    if not isinstance(html, str):
        return None
    parser = Sections()
    parser.feed(html)
    parser.close()
    return tuple(" ".join(h.lower().split()) for h in parser.headings), parser.has_text


def check_summary(body):
    # Structure only. The PO and agent assess clarity, benefit and outcome.
    source, sections = body
    need(isinstance(source, str) and sections is not None, "missing Issue body or rendering")
    headings, has_text = sections
    if (source.strip("\r\n").partition("\n")[0].rstrip() != "## PO TL;DR"
            or headings[:1] != ("po tl;dr",) or headings.count("po tl;dr") != 1):
        raise Refused("expected one initial ## PO TL;DR section")
    if not has_text:
        raise Refused("empty PO TL;DR")


def check_clear(authority, number, issue, item, cleared, restored):
    # Only the exact PO-cleared entries may bridge an otherwise invalid blank status.
    owner = authority["actors"]["Product Owner"]
    need(dict(number=number, issue=issue, item=item, cleared=cleared["id"]) in authority["inbox_migration"]
         and cleared["previousStatus"] == "Backlog" and restored["status"] == "Inbox"
         and timestamp(cleared) < timestamp(restored), "unverified blank status history")
    personal(cleared, owner)
    personal(restored, *authority["actors"].values())


def check_admission(authority, history, lifecycle, legacy, body):
    # Newest first. Only the latest exit from Inbox may establish admission.
    index = next((i for i, move in enumerate(history) if move["previousStatus"] == "Inbox"), None)
    need(len(lifecycle) % 2 == 0, "missing closure before reopening")
    for reopen, closed in zip(lifecycle[::2], lifecycle[1::2]):
        need(closed["stateReason"] in ("NOT_PLANNED", "COMPLETED"), "unknown closure reason")
        if closed["stateReason"] == "NOT_PLANNED":
            need(index is not None and timestamp(history[index]) > timestamp(reopen),
                 "new admission required after rejection")
    if index is None:
        need(legacy, "missing admission for new membership")
        return None
    admission = history[index]
    if admission["status"] != "Backlog":
        raise Refused("unexpected exit from Inbox")
    need(index + 1 < len(history) and timestamp(history[index + 1]) < timestamp(admission),
         "missing or ambiguous Inbox entry")
    personal(admission, authority["actors"]["Product Owner"])
    check_summary(body)
    return admission["id"]


def observe(binding, authority, number, target):
    # Work backwards only to the current membership. Never reuse a superseded decision.
    actors = authority["actors"]
    rule = next(move for move in authority["transitions"] if move["to"] == target)
    current = latest = before = previous_time = pending_add = None
    cutoff = datetime.strptime(authority["inbox_required_after"], "%Y-%m-%dT%H:%M:%SZ")
    expected_status = rule["to"]
    cursors, events = set(), set()
    history, lifecycle = [], []
    while True:
        snapshot, timeline = lookup(binding, actors, number, before, target)
        need(current is None or current == snapshot, "board changed during pagination")
        current = snapshot
        issue_id, project_id, item_id, joined, status, creator, body = current
        if status != rule["to"]:
            raise Refused(f"Issue is not in {target}")
        page = timeline["pageInfo"]
        need(type(page["hasPreviousPage"]) is bool and timeline["nodes"], "missing project history")
        for event in reversed(timeline["nodes"]):
            event_id = identifier(event)
            need(event_id not in events and event_id not in (issue_id, project_id, item_id),
                 "conflicting history event ID")
            events.add(event_id)
            kind = event["__typename"]
            if kind not in ("ReopenedEvent", "ClosedEvent") and identifier(event["project"]) != project_id:
                continue
            when = timestamp(event)
            need(previous_time is None or when <= previous_time, "unordered history")
            if latest is not None:
                need(when < timestamp(latest), "ambiguous timing of latest move")
            previous_time = when
            if kind in ("ReopenedEvent", "ClosedEvent"):
                need(latest is not None and not pending_add, "decision predates reopening or membership")
                need(kind == ("ReopenedEvent" if len(lifecycle) % 2 == 0 else "ClosedEvent"),
                     "inconsistent closure history")
                lifecycle.append(event)
                continue
            if pending_add:
                # The initial status can precede the same-second add event in the timeline.
                need(kind == "ProjectV2ItemStatusChangedEvent" and when == timestamp(pending_add)
                     and event["previousStatus"] == "" and event["status"] == expected_status,
                     "missing initial status in current membership")
                history.append(event)
            elif kind == "AddedToProjectV2Event":
                need(latest is not None, "no matching transition in current membership")
                pending_add = event
                if expected_status and (joined >= cutoff or expected_status == "Inbox"):
                    continue
            if pending_add:
                check_membership(joined, creator, pending_add, history[-1],
                                 events | {issue_id, project_id, item_id})
                for entry in authority["inbox_migration"]:
                    if entry["item"] == item_id:
                        need(any(e["id"] == entry["cleared"] and e["status"] == "" for e in history),
                             "missing confirmed status clearance")
                admission = check_admission(authority, history, lifecycle, joined < cutoff, body)
                evidence = dict(repository=binding["repository"], number=number, issue=issue_id,
                                project=project_id, item=item_id, membership=pending_add["id"], **latest)
                if admission:
                    evidence["admission"] = admission
                return evidence, current, pending_add, history, lifecycle
            need(kind == "ProjectV2ItemStatusChangedEvent", "missing or conflicting board membership")
            need(event["status"] == expected_status, "inconsistent status history")
            if expected_status == "":
                check_clear(authority, number, issue_id, item_id, event, history[-1])
            history.append(event)
            expected_status = event["previousStatus"]
            need(isinstance(expected_status, str), "invalid previous status")
            if latest is not None:
                continue
            if event["previousStatus"] != rule["from"]:
                raise Refused("unexpected source status")
            personal(event, actors[rule["actor"]])
            latest = dict(event=event_id, createdAt=event["createdAt"], actor=event["actor"]["login"],
                          previousStatus=event["previousStatus"], status=status, wasAutomated=event["wasAutomated"])
        need(page["hasPreviousPage"], "current membership is unverified")
        before = page["startCursor"]
        need(isinstance(before, str) and before and before not in cursors, "invalid history cursor")
        cursors.add(before)


def main(argv):
    try:
        admission = argv[:1] == ["--admission"]
        need(len(argv) == (2 if admission else 1) and re.fullmatch(r"[1-9][0-9]{0,9}", argv[-1]),
             "expected [--admission] NUMBER")
        number = int(argv[-1])
        need(number <= 2147483647, "Issue number out of range")
        try:
            settings = (*configuration(), number, "Backlog" if admission else "Ready")
        except (ValueError, policy.SchemaError, policy.ValidationError, OSError):
            raise Unknown("invalid policy or board binding") from None
        # Compare the full supporting history, but publish only the decision evidence.
        observation = observe(*settings)
        need(observe(*settings) == observation, "evidence changed on recheck")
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
