"""Exercise the trunk reuse decision with real Git trees and offline GitHub responses."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("reuse", ROOT / "utl/repository/haskell-reuse.py")
reuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reuse)

REPO = "owner/project"
JOB_URL = f"https://github.com/{REPO}/actions/runs/7/job/12"


class ReuseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = ROOT / ".ai4x/local/verification"
        scratch.mkdir(parents=True, exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch)
        cls.addClassCleanup(directory.cleanup)
        cls.addClassCleanup(os.chdir, os.getcwd())
        os.chdir(directory.name)

        def git(*args):
            return subprocess.check_output(["git", *args], text=True).strip()

        git("init", "-q", "-b", "trunk")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.org")
        git("config", "commit.gpgsign", "false")
        git("commit", "-qm", "original base", "--allow-empty")
        cls.base = git("rev-parse", "HEAD")
        git("switch", "-qc", "topic")
        Path("topic.hs").write_text("module Topic where\n")
        git("add", ".")
        git("commit", "-qm", "topic")
        cls.head = git("rev-parse", "HEAD")
        cls.head_tree = git("rev-parse", "HEAD^{tree}")
        git("switch", "-q", "trunk")
        Path("other.hs").write_text("module Other where\n")
        git("add", ".")
        git("commit", "-qm", "advance trunk")
        cls.before = git("rev-parse", "HEAD")
        git("switch", "-qc", "pr-merge")
        git("merge", "--no-ff", "-qm", "PR test checkout", "topic")
        cls.tree = git("rev-parse", "HEAD^{tree}")
        git("switch", "-q", "trunk")
        git("merge", "--squash", "-q", "topic")
        git("commit", "-qm", "squash topic")
        cls.merged = git("rev-parse", "HEAD")

    def setUp(self):
        self.env = dict(GITHUB_REPOSITORY=REPO, BEFORE_SHA=self.before, GITHUB_SHA=self.merged)
        self.pr = dict(state="closed", merged_at="2026-11-29T12:00:00Z", merge_commit_sha=self.merged,
                       number=4, head=dict(sha=self.head, ref="topic", repo=dict(full_name=REPO)),
                       base=dict(ref="trunk", repo=dict(full_name=REPO)))
        self.workflow = dict(id=3, path=".github/workflows/verify.yml")
        success = dict(status="completed", conclusion="success")
        self.run = dict(id=7, run_number=5, run_attempt=2, display_title="verify PR #4",
                        workflow_id=3, path=self.workflow["path"], event="pull_request",
                        head_sha=self.head, head_branch="topic", repository=dict(full_name=REPO),
                        head_repository=dict(full_name=REPO), pull_requests=[], **success)
        self.steps = [dict(name=name, **success) for name in (
            "Confirm the Linux checkout", "Verify Haskell", "Test completion in interactive shells",
        )]
        self.job = dict(id=12, run_id=7, run_attempt=2, name=f"haskell ({self.tree})", head_sha=self.head,
                        html_url=JOB_URL, labels=["ubuntu-latest"], steps=self.steps, **success)
        self.runs = dict(total_count=1, workflow_runs=[self.run])
        self.jobs = dict(total_count=1, jobs=[self.job])
        self.responses = {
            f"commits/{self.merged}/pulls?per_page=2": [self.pr],
            "actions/workflows/verify.yml": self.workflow,
            f"actions/workflows/3/runs?event=pull_request&head_sha={self.head}&per_page=100": self.runs,
            "actions/runs/7/attempts/2/jobs?per_page=100": self.jobs,
        }

    def probe(self):
        def api(repository, endpoint):
            self.assertEqual(repository, REPO)
            return self.responses[endpoint]

        output, errors = io.StringIO(), io.StringIO()
        with patch.object(reuse, "api", api), patch.dict(os.environ, self.env), \
                redirect_stdout(output), redirect_stderr(errors):
            reuse.main()
        return output.getvalue(), errors.getvalue()

    def test_squash_matches_actual_pr_merge_tree(self):
        self.assertNotEqual(self.tree, self.head_tree)
        # A routine draft run on the same revision precedes the successful full run.
        self.runs.update(total_count=2, workflow_runs=[dict(self.run, id=6, run_number=4), self.run])
        self.assertEqual(self.probe(), (JOB_URL + "\n", ""))

    def test_fallback(self):
        cases = [
            (self.env, "BEFORE_SHA", self.base),
            (self.env, "GITHUB_SHA", self.head),
            (self.responses, f"commits/{self.merged}/pulls?per_page=2", [self.pr, self.pr]),
            (self.pr, "merged_at", None),
            (self.pr, "merge_commit_sha", self.head),
            (self.pr["base"], "ref", "release"),
            (self.pr["head"]["repo"], "full_name", "fork/project"),
            (self.workflow, "path", ".github/workflows/other.yml"),
            (self.runs, "total_count", 101),
            (self.runs, "workflow_runs", []),
            (self.run, "display_title", "verify PR #5"),
            (self.run, "pull_requests", [dict(number=5)]),
            (self.run, "workflow_id", 9),
            (self.run, "path", ".github/workflows/other.yml"),
            (self.run, "event", "workflow_dispatch"),
            (self.run, "head_sha", self.before),
            (self.run, "head_branch", "other"),
            (self.run["repository"], "full_name", "fork/project"),
            (self.run["head_repository"], "full_name", "fork/project"),
            (self.run, "conclusion", "failure"),
            (self.jobs, "total_count", 101),
            (self.job, "name", f"haskell ({self.head_tree})"),
            (self.job, "run_id", 8),
            (self.job, "run_attempt", 1),
            (self.job, "head_sha", self.before),
            (self.job, "labels", ["macos-latest"]),
            (self.job, "conclusion", "skipped"),
            (self.job, "status", "in_progress"),
            (self.job, "html_url", "https://example.org/untrusted"),
            (self.job, "steps", []),
            (self.steps[0], "conclusion", "failure"),
            (self.steps[1], "conclusion", "skipped"),
            (self.job, "steps", self.steps[:2]),
            (self.steps[2], "conclusion", "skipped"),
            (self.steps[2], "conclusion", "failure"),
        ]
        for target, key, value in cases:
            with self.subTest(key=key, value=value), patch.dict(target, {key: value}):
                output, errors = self.probe()
                self.assertEqual(output, "")
                self.assertIn("Haskell reuse unavailable", errors)

    def test_ambiguous_or_newer_unsuccessful_evidence(self):
        for extra in (dict(self.run), dict(self.run, run_number=6, conclusion="failure")):
            with self.subTest(extra=extra), patch.dict(self.runs, total_count=2, workflow_runs=[self.run, extra]):
                self.assertEqual(self.probe()[0], "")
        self.jobs.update(total_count=2, jobs=[self.job, self.job])
        self.assertEqual(self.probe()[0], "")

    def test_api_unavailable(self):
        output, errors = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, self.env), redirect_stdout(output), redirect_stderr(errors), \
                patch.object(reuse, "api", side_effect=subprocess.CalledProcessError(1, "gh api")):
            reuse.main()
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Haskell reuse unavailable", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
