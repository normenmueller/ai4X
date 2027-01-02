#!/usr/bin/env python3
"""Read-only evidence for ai4X delivery on a developer workstation."""

import argparse
from contextlib import ExitStack, contextmanager
import json
import os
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
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0") if args[0] == "git" else None
    result = subprocess.run(args, capture_output=True, text=True, env=env)
    require(result.returncode == 0, result.stderr.strip() or result.stdout.strip()
            or f"{args[0]} failed with exit {result.returncode}")
    return result.stdout.rstrip("\n")


def _contains(parent, child):
    """Compare directory identities even when a volume treats case variants as aliases."""
    return any(parent.samefile(path) for path in (child, *child.parents))


def _registration(branch, primary=None, candidate=None):
    """Observe placement. A supplied primary anchors discovery outside the candidate."""
    prefix, separator, topic = branch.partition("/")
    require(separator and prefix in PREFIXES and topic, f"Unexpected topic branch: {branch}")
    require(not {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"}.intersection(os.environ),
            "Git checkout or index redirected by environment")
    run("git", "check-ref-format", "--branch", branch)
    anchor = primary if primary is not None else "."
    raw = run("git", "-C", anchor, "worktree", "list", "--porcelain", "-z")
    records = [entry.split("\0") for entry in raw.split("\0\0") if entry]
    require(records and "branch refs/heads/trunk" in records[0], "Main worktree must be on trunk")
    main = Path(records[0][0].removeprefix("worktree "))
    require(main == main.resolve(strict=True) and (primary is None or primary == main),
            "Unexpected primary worktree")
    expected = main.parent / branch
    matches = [record for record in records[1:] if record[0] == f"worktree {expected}"]
    require(len(matches) == 1 and f"branch refs/heads/{branch}" in matches[0]
            and not any(field.startswith("prunable") for field in matches[0]),
            f"Expected registered sibling worktree at {expected}")
    require(candidate is None or Path(candidate) == expected, f"Expected checkout at {expected}")
    git = ("git", "-C", candidate if candidate is not None else ".")
    root = Path(run(*git, "rev-parse", "--show-toplevel")).resolve(strict=True)
    require(root == expected, f"Expected registered sibling worktree at {expected}")
    for record in records:
        if record is not matches[0]:
            other = Path(record[0].removeprefix("worktree ")).resolve(strict=True)
            require(not (_contains(root, other) or _contains(other, root)),
                    f"Topic and registered worktree overlap: {other}")
    require(run(*git, "symbolic-ref", "HEAD") == f"refs/heads/{branch}", f"Expected checkout of {branch}")
    head = run(*git, "rev-parse", "--verify", "HEAD")
    require(f"HEAD {head}" in matches[0], "Checkout revision differs from registration")
    common = Path(run(*git, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    linked = Path(run(*git, "rev-parse", "--absolute-git-dir"))
    require(common == main / ".git" and linked.parent == common / "worktrees"
            and linked.resolve(strict=True) == linked, "Unexpected Git registration directory")
    backpointer = (linked / "gitdir").read_text().removesuffix("\n")
    require((root / ".git").is_file() and not (root / ".git").is_symlink()
            and (linked / backpointer).resolve(strict=True) == root / ".git",
            "Wrong Git registration backpointer")
    return main, common, root, linked


def worktree(branch):
    _registration(branch)


@contextmanager
def assigned_worktree(primary, branch):
    """Pin directory identities from trusted setup for repeated snapshot checks.

    The caller owns the assignment lifetime and must separately control writes.
    No successful observation authorizes a later operation.
    """
    primary = Path(primary)
    paths = _registration(branch, primary, primary.parent / branch)
    with ExitStack() as stack:
        handles = []
        for path in paths:
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            stack.callback(os.close, fd)
            handles.append(fd)
        stack.callback(handles.clear)

        def verify(candidate):
            require(handles and candidate is not None, "Missing or expired worktree assignment")
            require(_registration(branch, primary, candidate) == paths
                    and all(os.path.samefile(fd, path) for fd, path in zip(handles, paths)),
                    "Assigned worktree changed")

        yield verify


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


def retirement(branch, number, reviewed):
    """Check the routine squash case. This command never deletes anything."""
    query = """
    query($owner:String!, $name:String!, $number:Int!, $branch:String!, $ref:String!) {
      viewer { login }
      repository(owner:$owner, name:$name) {
        nameWithOwner
        trunk:ref(qualifiedName:"refs/heads/trunk") { target { oid } }
        topic:ref(qualifiedName:$ref) { target { oid } }
        pullRequests(states:OPEN, headRefName:$branch, first:1) { nodes { number } }
        asBase:pullRequests(states:OPEN, baseRefName:$branch, first:1) { nodes { number } }
        pullRequest(number:$number) {
          state isCrossRepository baseRefName headRefName headRefOid
          mergedBy { login } mergeCommit { oid }
        }
      }
    }
    """
    owner, name = REPOSITORY.split("/")
    result = json.loads(run("gh-gertrud", "api", "graphql", "-f", "query=" + query, "-f", "owner=" + owner,
                            "-f", "name=" + name, "-F", f"number={number}", "-f", "branch=" + branch,
                            "-f", "ref=refs/heads/" + branch))
    policy = Path(__file__).resolve().parents[2] / ".ai4x/governance/work-authority.json"
    actors = json.loads(policy.read_text())["actors"]
    require(not result.get("errors") and result["data"]["viewer"]["login"] == actors["primary agent"],
            "Incomplete response or unexpected GitHub identity")
    repo = result["data"]["repository"]
    pr = repo["pullRequest"]
    require(repo["nameWithOwner"] == REPOSITORY and pr and pr["state"] == "MERGED"
            and pr["isCrossRepository"] is False and pr["baseRefName"] == "trunk"
            and pr["headRefName"] == branch and pr["headRefOid"] == reviewed
            and pr["mergedBy"] and pr["mergedBy"]["login"] == actors["Product Owner"]
            and pr["mergeCommit"], "Cannot establish PO merge of the reviewed PR")
    require(repo["pullRequests"]["nodes"] == repo["asBase"]["nodes"] == [], "An open PR needs this branch")
    require(repo["topic"] is None or repo["topic"]["target"]["oid"] == reviewed, "Remote tip changed")
    merged = pr["mergeCommit"]["oid"]
    run("git", "merge-base", "--is-ancestor", merged, repo["trunk"]["target"]["oid"])
    require(run("git", "rev-parse", reviewed + "^{tree}") == run("git", "rev-parse", merged + "^{tree}"),
            "Integrated tree differs. Preserve the branch pending verification of the actual changes.")
    require(run("git", "rev-parse", "HEAD") == reviewed, "Local tip changed")
    require(not run("git", "status", "--porcelain", "--untracked-files=all", "--ignored"),
            "Preserve and inspect local work including ignored files")
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    start = stages.add_parser("worktree", help="verify checkout location and branch before editing")
    start.add_argument("branch")
    start.add_argument("--new", action="store_true", help="for a new branch, compare clean HEAD to live published trunk")
    ready = stages.add_parser("handoff", help="verify local HEAD, open PR and required live GitHub checks")
    ready.add_argument("branch")
    ready.add_argument("number", type=int, nargs="?", help="optional known PR; otherwise find it by branch")
    retire = stages.add_parser("retirement", help="check routine squash preservation without deleting anything")
    retire.add_argument("branch")
    retire.add_argument("number", type=int)
    retire.add_argument("reviewed", help="full reviewed PR head SHA")
    args = parser.parse_args()
    worktree(args.branch)
    if args.stage == "retirement":
        merged = retirement(args.branch, args.number, args.reviewed)
        print(f"Matching tips, tree and clean worktree for {merged}. Verify checks and removal authority separately.")
    elif args.stage == "handoff":
        handoff(args.branch, str(args.number) if args.number is not None else None)
    else:
        if args.new:
            new_worktree()
        print(f"Worktree verified: {args.branch}")


if __name__ == "__main__":
    try:
        main()
    except (GateError, OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Delivery check failed: {error}")
