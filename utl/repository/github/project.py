"""Check ai4X project routing independently of saved views. Default to read-only."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MEMORY = Path(__file__).resolve().parents[3] / ".ai4x"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from github_binding import verified_binding

try:
    BINDING = verified_binding(MEMORY.parent)
except (ValueError, OSError, subprocess.SubprocessError, RuntimeError):
    sys.exit("Project check: unavailable or invalid handoff or GitHub binding.")
POLICY = json.loads((MEMORY / "governance/work-authority.json").read_text())
AGENT = POLICY["actors"]["primary agent"]
PO = POLICY["actors"]["Product Owner"]
REPO = BINDING["repository"]
BOARD = BINDING["project_number"]

MEMBERSHIP = """
projectItems(first:100, includeArchived:true) {
  pageInfo { hasNextPage }
  nodes { id createdAt isArchived
    project { id number owner { ... on User { login } ... on Organization { login } } }
    status:fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
  }
}
"""
OPEN = """
query($owner:String!, $repo:String!, $after:String) {
  viewer { login }
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    issues(states:OPEN, first:50, after:$after, orderBy:{field:CREATED_AT,direction:ASC}) {
      totalCount pageInfo { hasNextPage endCursor }
      nodes { number """ + MEMBERSHIP + """
        move:timelineItems(last:1, itemTypes:[PROJECT_V2_ITEM_STATUS_CHANGED_EVENT]) {
          nodes { ... on ProjectV2ItemStatusChangedEvent {
            project { id } previousStatus status actor { __typename login } wasAutomated
          } }
        }
      }
    }
  }
}
"""


class Conflict(Exception):
    """Stop the affected action without exposing arbitrary provider output."""


def require(condition, message):
    if not condition:
        raise Conflict(message)


def graphql(query, **variables):
    env = {k: v for k, v in os.environ.items() if k not in ("GH_HOST", "GH_TOKEN", "GITHUB_TOKEN")}
    proc = subprocess.run(["gh-gertrud", "api", "graphql", "--input", "-"],
                          input=json.dumps(dict(query=query, variables=variables)).encode(),
                          env=env, capture_output=True, timeout=45)
    require(proc.returncode == 0, "GitHub request failed. Check identity, access and live state before retrying.")
    result = json.loads(proc.stdout)
    require("errors" not in result, "incomplete GitHub response")
    return result["data"]


def read(query, **variables):
    owner, repo = REPO.split("/")
    data = graphql(query, owner=owner, repo=repo, **variables)
    require(data["viewer"]["login"] == AGENT, "unexpected GitHub identity")
    require(data["repository"]["nameWithOwner"] == REPO, "wrong repository")
    return data["repository"]


def membership(issue):
    page = issue["projectItems"]
    wanted = {"number": BOARD, "owner": {"login": BINDING["project_owner"]}}
    rows = [r for r in page["nodes"] if all(r["project"][k] == v for k, v in wanted.items())]
    require(page["pageInfo"]["hasNextPage"] is False and len(rows) == 1 and rows[0]["isArchived"] is False,
            "missing, ambiguous or archived project item")
    row = rows[0]
    require(row["status"] and row["status"]["name"].strip(), "missing status")
    return row


def audit():
    # An Issue missed by auto-add is absent even from an unfiltered project view.
    seen, errors = set(), []
    after = total = None
    while True:
        page = read(OPEN, after=after)["issues"]
        if total is None:
            total = page["totalCount"]
        require(page["totalCount"] == total, "open set changed during audit")
        for issue in page["nodes"]:
            number = issue["number"]
            require(number not in seen, "duplicate Issue in audit")
            seen.add(number)
            try:
                item = membership(issue)
                status = item["status"]["name"]
                if status == "Backlog" and item["createdAt"] >= POLICY["inbox_required_after"]:
                    # Detect the old auto-add rule without treating this audit as admission evidence.
                    moves = issue["move"]["nodes"]
                    require(len(moves) == 1 and moves[0]["project"]["id"] == item["project"]["id"]
                            and moves[0]["previousStatus"] == "Inbox" and moves[0]["status"] == status
                            and moves[0]["actor"] == {"__typename": "User", "login": PO}
                            and moves[0]["wasAutomated"] is False, "verify unexpected Backlog routing")
                require(status in ("Inbox", "Backlog", "Refinement", "Ready", "In progress", "Paused", "In review"),
                        f"unexpected status {status!r} on open Issue")
            except Conflict as exc:
                errors.append(f"#{number}: {exc}")
        if page["pageInfo"]["hasNextPage"] is False:
            break
        after = page["pageInfo"]["endCursor"]
        require(after and page["nodes"], "incomplete Issue list")
    require(len(seen) == total, "incomplete Issue list")
    require(not errors, "\n".join(errors))
    return f"{total} open Issues have a project status. No approval inferred."


# Read the actual closing event as well as the PR. A linked PR alone can be unrelated.
DELIVERY = """
query($owner:String!, $repo:String!, $number:Int!, $pr:Int!) {
  viewer { login }
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    issue(number:$number) {
      id number state stateReason
      labels(first:100) { nodes { name } pageInfo { hasNextPage } }
      """ + MEMBERSHIP + """
      closure:timelineItems(last:1, itemTypes:[CLOSED_EVENT,REOPENED_EVENT]) {
        nodes { __typename ... on ClosedEvent { id createdAt stateReason actor { login }
          closer { ... on PullRequest { id } } } }
      }
      move:timelineItems(last:1, itemTypes:[PROJECT_V2_ITEM_STATUS_CHANGED_EVENT]) {
        nodes { ... on ProjectV2ItemStatusChangedEvent {
          id createdAt project { id } previousStatus status actor { login }
        } }
      }
    }
    pullRequest(number:$pr) {
      id number body lastEditedAt state isCrossRepository baseRefName headRefOid mergedBy { login } mergedAt
      mergeCommit { oid tree { oid } parents(first:2) { totalCount } }
      closingIssuesReferences(first:100) { nodes { id } }
      manual:closingIssuesReferences(first:100, userLinkedOnly:true) { nodes { id } pageInfo { hasNextPage } }
      commits(last:1) { nodes { commit { oid tree { oid } statusCheckRollup { state } } } }
    }
  }
}
"""
OPTIONS = """
query($id:ID!) {
  viewer { login }
  node(id:$id) { ... on ProjectV2 {
    id field(name:"Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
  } }
}
"""
UPDATE = """
mutation($project:ID!, $item:ID!, $field:ID!, $option:String!) {
  updateProjectV2ItemFieldValue(input:{projectId:$project, itemId:$item, fieldId:$field,
    value:{singleSelectOptionId:$option}}) { projectV2Item { id } }
}
"""


def time_of(node, field="createdAt"):
    return datetime.strptime(node[field], "%Y-%m-%dT%H:%M:%SZ")


def completion(number, pr, reviewed, *, after_write=False):
    repo = read(DELIVERY, number=number, pr=pr)
    issue, pull = repo["issue"], repo["pullRequest"]
    require(issue["number"] == number and pull["number"] == pr and issue["id"] and pull["id"],
            "wrong Issue or PR")
    labels = issue["labels"]
    require(labels["pageInfo"]["hasNextPage"] is False and
            [x["name"] for x in labels["nodes"] if x["name"].startswith("level:")] == ["level:story"],
            "expected one Story")
    item = membership(issue)
    status = item["status"]["name"]
    require(issue["state"] == "CLOSED" and issue["stateReason"] == "COMPLETED"
            and status in ("In review", "Done"), "expected completed Story in review or already Done")
    require(pull["state"] == "MERGED" and pull["mergedBy"]["login"] == PO
            and pull["isCrossRepository"] is False and pull["baseRefName"] == "trunk",
            "expected PO merge into trunk")
    merge = pull["mergeCommit"]
    head, = pull["commits"]["nodes"]
    commit = head["commit"]
    require(re.fullmatch("[0-9a-f]{40}", reviewed) and pull["headRefOid"] == commit["oid"] == reviewed
            and commit["statusCheckRollup"]["state"] == "SUCCESS"
            and merge["oid"] != reviewed and merge["parents"]["totalCount"] == 1
            and merge["tree"]["oid"] and merge["tree"] == commit["tree"],
            "verify reviewed head, checks and squash tree")
    # Require the explicit closing line and GitHub's resolved target, not a body substring.
    keyword = rf"^(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)[ \t]+#{number}[ \t]*\r?$"
    manual = pull["manual"]
    require(manual["pageInfo"]["hasNextPage"] is False and {"id": issue["id"]} not in manual["nodes"]
            and (pull["lastEditedAt"] is None or time_of(pull, "lastEditedAt") <= time_of(pull, "mergedAt"))
            and re.search(keyword, pull["body"], re.M | re.I) and
            {"id": issue["id"]} in pull["closingIssuesReferences"]["nodes"], "missing closing instruction")
    close, = issue["closure"]["nodes"]
    require(close["__typename"] == "ClosedEvent" and close["stateReason"] == "COMPLETED"
            and close["actor"]["login"] == PO
            and close["closer"] == {"id": pull["id"]} and time_of(close) >= time_of(pull, "mergedAt"),
            "latest closure does not match the PO merge")
    move, = issue["move"]["nodes"]
    require(move["project"]["id"] == item["project"]["id"] and move["status"] == status
            and time_of(item) <= time_of(move), "changed project membership or status")
    if status == "In review":
        require(move["actor"]["login"] == AGENT and move["previousStatus"] == "In progress"
                and time_of(move) < time_of(pull, "mergedAt"), "missing handoff before merge")
    else:
        require(move["previousStatus"] == "In review" and time_of(move) >= time_of(close),
                "Done does not follow the verified closure")
        if after_write:
            require(move["actor"]["login"] == AGENT, "another actor recorded Done")
    return (item["project"]["id"], item["id"], issue["id"], merge["oid"], close["id"], move["id"], status)


def complete(number, pr, reviewed, apply):
    evidence = completion(number, pr, reviewed)
    project, item = evidence[:2]
    if evidence[-1] == "Done":
        return f"#{number} already Done. No write."
    if not apply:
        return f"#{number} eligible for Done after #{pr}. No write."
    options = graphql(OPTIONS, id=project)
    require(options["viewer"]["login"] == AGENT and options["node"]["id"] == project, "identity changed")
    field = options["node"]["field"]
    done, = (v["id"] for v in field["options"] if v["name"] == "Done")
    require(any(v["name"] == "Inbox" for v in field["options"]), "Inbox rollout pending")
    require(all(evidence) and done and field["id"] and completion(number, pr, reviewed) == evidence,
            "delivery evidence changed before write")
    try:
        result = graphql(UPDATE, project=project, item=item, field=field["id"], option=done)
        require(result["updateProjectV2ItemFieldValue"]["projectV2Item"]["id"] == item, "unexpected update")
    finally:
        # Even a timeout can follow a committed write. Never retry a mutation here.
        current = completion(number, pr, reviewed, after_write=True)
        require(current[:5] == evidence[:5] and current[5] and current[5] != evidence[5]
                and current[-1] == "Done", "unconfirmed update, inspect live state")
    return f"#{number} verified Done after #{pr}."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("audit", help="report open Issues with routing gaps, ignoring view filters")
    finish = commands.add_parser("complete", help="verify a PO squash merge before marking its Story Done")
    finish.add_argument("issue", type=int)
    finish.add_argument("pr", type=int)
    finish.add_argument("reviewed", help="full reviewed PR head SHA")
    finish.add_argument("--apply", action="store_true", help="apply the verified transition once")
    args = parser.parse_args()
    if args.command == "audit":
        print(audit())
    else:
        print(complete(args.issue, args.pr, args.reviewed, args.apply))


if __name__ == "__main__":
    try:
        main()
    except Conflict as exc:
        sys.exit(f"Project check: {exc}")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        sys.exit("Project check: unavailable or invalid evidence. Verify live state before retrying.")
