"""Print the verified source job URL, or leave stdout empty for a full trunk check."""

import json
import os
import re
import subprocess
import sys


WORKFLOW = ".github/workflows/verify.yml"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def only(items, reason):
    require(len(items) == 1, reason)
    return items[0]


def api(repository, endpoint):
    output = subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", f"repos/{repository}/{endpoint}"],
        text=True, timeout=20,
    )
    return json.loads(output)


def complete_page(response, key):
    items = response[key]
    require(isinstance(items, list) and response["total_count"] == len(items),
            f"Incomplete {key} listing")
    return items


def successful(item):
    return item["status"] == "completed" and item["conclusion"] == "success"


def source_job(repository, merged, before):
    commit, parents, tree = subprocess.check_output(
        ["git", "show", "-s", "--format=%H%n%P%n%T", "HEAD"], text=True,
    ).splitlines()
    require(commit == merged and parents == before and re.fullmatch("[0-9a-f]{40}", before),
            "Push does not contain a single checked-out, single-parent commit")

    pr = only(api(repository, f"commits/{merged}/pulls?per_page=2"),
              "Expected one PR associated with the squash commit")
    head = pr["head"]["sha"]
    require(pr["state"] == "closed" and pr["merged_at"] and pr["merge_commit_sha"] == merged
            and pr["base"]["ref"] == "trunk" and pr["base"]["repo"]["full_name"] == repository
            and pr["head"]["repo"]["full_name"] == repository and re.fullmatch("[0-9a-f]{40}", head),
            "PR does not identify a merged revision from this repository into trunk")

    workflow = api(repository, "actions/workflows/verify.yml")
    require(workflow["path"] == WORKFLOW, "Unexpected workflow path")
    runs = complete_page(api(repository, f"actions/workflows/{workflow['id']}/runs"
                             f"?event=pull_request&head_sha={head}&per_page=100"), "workflow_runs")
    # GitHub may empty pull_requests after merge. The workflow's run-name binds
    # the PR number at event time, including when several PRs share a head SHA.
    candidates = [run for run in runs if run["display_title"] == f"verify PR #{pr['number']}"]
    require(candidates, "Expected a verification run for the merged PR")
    latest = max(run["run_number"] for run in candidates)
    run = only([run for run in candidates if run["run_number"] == latest], "Ambiguous latest PR run")
    require(run["workflow_id"] == workflow["id"] and run["path"] == WORKFLOW
            and run["event"] == "pull_request" and run["head_sha"] == head
            and run["head_branch"] == pr["head"]["ref"]
            and run["repository"]["full_name"] == repository
            and run["head_repository"]["full_name"] == repository
            and [linked["number"] for linked in run["pull_requests"]] in ([], [pr["number"]])
            and successful(run), "Latest PR workflow run has insufficient provenance or did not pass")

    run_id, attempt = run["id"], run["run_attempt"]
    jobs = complete_page(api(repository, f"actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100"),
                         "jobs")
    job = only([job for job in jobs if job["name"] == f"haskell ({tree})"],
               "Expected one Haskell job for the integrated Git tree")
    require(job["run_id"] == run_id and job["run_attempt"] == attempt and job["head_sha"] == head
            and "ubuntu-latest" in job["labels"] and successful(job),
            "Haskell job has insufficient provenance or did not pass")
    for name in ("Confirm the Linux checkout", "Verify Haskell", "Test completion in interactive shells"):
        step = only([step for step in job["steps"] if step["name"] == name],
                    f"Expected one '{name}' step")
        require(successful(step), f"'{name}' did not pass")
    url = f"https://github.com/{repository}/actions/runs/{run_id}/job/{job['id']}"
    require(job["html_url"] == url, "Unexpected source job URL")
    return url


def main():
    try:
        url = source_job(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"], os.environ["BEFORE_SHA"])
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"Haskell reuse unavailable: {error}", file=sys.stderr)
    else:
        print(url)


if __name__ == "__main__":
    main()
