"""Check ai4X project routing independently of saved views. Default to read-only."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MEMORY = Path(__file__).resolve().parents[3] / ".ai4x"
BINDING = json.loads((MEMORY / "binding/work-continuity.json").read_text())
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
      nodes { number """ + MEMBERSHIP + """ }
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
                status = membership(issue)["status"]["name"]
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("audit", help="report open Issues with routing gaps, ignoring view filters")
    args = parser.parse_args()
    if args.command == "audit":
        print(audit())


if __name__ == "__main__":
    try:
        main()
    except Conflict as exc:
        sys.exit(f"Project check: {exc}")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        sys.exit("Project check: unavailable or invalid evidence. Verify live state before retrying.")
