#!/usr/bin/env python3
"""Read-only evidence for ai4X delivery on a developer workstation."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

REPOSITORY = "normenmueller/ai4X"
PREFIXES = {"feat", "fix", "doc", "chore", "refactor"}


class GateError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True)
    require(result.returncode == 0, result.stderr.strip() or result.stdout.strip()
            or f"{args[0]} failed with exit {result.returncode}")
    return result.stdout.rstrip("\n")


def worktree(branch):
    prefix, separator, topic = branch.partition("/")
    require(separator and prefix in PREFIXES and topic, f"Unexpected topic branch: {branch}")
    run("git", "check-ref-format", "--branch", branch)
    require(run("git", "branch", "--show-current") == branch, f"Expected checkout of {branch}")
    root = Path(run("git", "rev-parse", "--show-toplevel")).resolve()
    records = run("git", "worktree", "list", "--porcelain", "-z").split("\0\0")
    fields = records[0].split("\0")
    require("branch refs/heads/trunk" in fields, "Main worktree must be on trunk")
    main_root = Path(fields[0].removeprefix("worktree ")).resolve()
    expected = main_root.parent / branch
    require(root != main_root and root == expected, f"Expected registered sibling worktree at {expected}")


def new_worktree():
    base = run("gh-gertrud", "api", f"repos/{REPOSITORY}/git/ref/heads/trunk", "--jq", ".object.sha")
    head = run("git", "rev-parse", "HEAD")
    require(head == base,
            "New worktree must start on the verified trunk revision")
    require(not run("git", "status", "--porcelain", "--untracked-files=all"),
            "New worktree has local changes; preserve and inspect them")


def read_pr(number):
    fields = "state,isDraft,isCrossRepository,baseRefName,headRefName,headRefOid,url,mergeStateStatus,reviewDecision"
    return json.loads(run("gh-gertrud", "pr", "view", number, "--repo", REPOSITORY, "--json", fields))


def check_pr(pr, branch, head):
    require(pr["state"] == "OPEN" and not pr["isDraft"], "Expected an open, non-draft PR")
    require(not pr["isCrossRepository"] and pr["baseRefName"] == "trunk"
            and pr["headRefName"] == branch and pr["headRefOid"] == head,
            "PR repository, target, topic or commit differs from the intended delivery")
    require(pr["mergeStateStatus"] not in {"BEHIND", "DIRTY", "UNKNOWN"},
            f"Check PR integration state: {pr['mergeStateStatus']}")
    require(pr["reviewDecision"] != "CHANGES_REQUESTED", "PR has requested changes")


def check_required(checks):
    require(checks and any(c["name"] == "verify" for c in checks), "Missing required verify result")
    for check in checks:
        require(check["bucket"] == "pass", f"Required check {check['name']}: {check['bucket']}")


def clean_head():
    require(not run("git", "status", "--porcelain", "--untracked-files=all"),
            "Uncommitted work remains in the delivery worktree")
    return run("git", "rev-parse", "HEAD")


def open_pr_number(branch):
    candidates = json.loads(run("gh-gertrud", "pr", "list", "--repo", REPOSITORY, "--state", "open",
                                "--base", "trunk", "--head", branch, "--limit", "100",
                                "--json", "number,isCrossRepository"))
    matches = [pr["number"] for pr in candidates if not pr["isCrossRepository"]]
    require(len(candidates) < 100 and len(matches) == 1,
            f"Expected exactly one matching open PR for {branch} -> trunk; found {len(matches)}")
    return str(matches[0])


def handoff(branch, number):
    head = clean_head()
    if number is None:
        number = open_pr_number(branch)
    pr = read_pr(number)
    check_pr(pr, branch, head)
    checks = run("gh-gertrud", "pr", "checks", number, "--repo", REPOSITORY, "--required",
                 "--json", "name,bucket")
    check_required(json.loads(checks))
    check_pr(read_pr(number), branch, head)
    worktree(branch)
    require(clean_head() == head, "Local revision changed during handoff")
    print(f"{pr['url']} {head} | required verify and reported checks passed; PO review and squash merge remain separate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    start = stages.add_parser("worktree", help="verify checkout location and branch before editing")
    start.add_argument("branch")
    start.add_argument("--new", action="store_true", help="for a new branch, compare clean HEAD to live published trunk")
    ready = stages.add_parser("handoff", help="verify local HEAD, open PR and required live GitHub checks")
    ready.add_argument("branch")
    ready.add_argument("number", type=int, nargs="?", help="optional known PR; otherwise find it by branch")
    args = parser.parse_args()
    worktree(args.branch)
    if args.stage == "handoff":
        handoff(args.branch, str(args.number) if args.number is not None else None)
    else:
        if args.new:
            new_worktree()
        print(f"Worktree verified: {args.branch}")


if __name__ == "__main__":
    try:
        main()
    except (GateError, OSError, ValueError, KeyError) as error:
        sys.exit(f"Delivery check failed: {error}")
