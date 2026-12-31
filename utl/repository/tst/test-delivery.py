"""Exercise checkout placement with real Git and handoff decisions with provider fixtures."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "utl/repository/verify-delivery.py"
spec = importlib.util.spec_from_file_location("delivery", SCRIPT)
delivery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(delivery)


class WorktreeTests(unittest.TestCase):
    def test_new_resume_and_wrong_checkout(self):
        scratch = ROOT / ".ai4x/local/verification"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            primary = Path(directory) / "trunk"
            topic = primary.parent / "doc/example"

            def git(cwd, *args):
                return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()

            env = os.environ.copy()
            provider = primary.parent / "gh-gertrud"
            provider.write_text('#!/bin/sh\nprintf "%s\\n" "$PUBLISHED_TRUNK"\n')
            provider.chmod(0o755)
            env["PATH"] = str(primary.parent) + os.pathsep + env["PATH"]

            def probe(cwd, *options):
                return subprocess.run([sys.executable, str(SCRIPT), "worktree", "doc/example", *options],
                                      cwd=cwd, env=env, capture_output=True, text=True)

            primary.mkdir()
            git(primary, "init", "-q", "-b", "trunk")
            git(primary, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-q", "--allow-empty", "-m", "base")
            base = git(primary, "rev-parse", "HEAD")
            git(primary, "switch", "-qc", "doc/example")
            self.assertIn("Main worktree", probe(primary).stderr)
            git(primary, "switch", "-q", "trunk")
            wrong = primary.parent / "wrong"
            git(primary, "worktree", "add", "-q", str(wrong), "doc/example")
            self.assertIn("sibling worktree", probe(wrong).stderr)
            topic.parent.mkdir()
            git(primary, "worktree", "move", str(wrong), str(topic))
            env["PUBLISHED_TRUNK"] = base
            self.assertEqual(probe(topic, "--new").returncode, 0)
            git(topic, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-q", "--allow-empty", "-m", "advanced published revision")
            self.assertNotEqual(probe(topic, "--new").returncode, 0)
            self.assertEqual(probe(topic).returncode, 0)
            env["PUBLISHED_TRUNK"] = git(topic, "rev-parse", "HEAD")
            self.assertEqual(probe(topic, "--new").returncode, 0)
            (topic / "ongoing").write_text("existing work")
            self.assertNotEqual(probe(topic, "--new").returncode, 0)
            self.assertEqual(probe(topic).returncode, 0)
            self.assertEqual((topic / "ongoing").read_text(), "existing work")


class HandoffTests(unittest.TestCase):
    pr = dict(state="OPEN", isDraft=False, isCrossRepository=False, baseRefName="trunk",
              headRefName="doc/example", headRefOid="abc", url="example", mergeStateStatus="BLOCKED",
              reviewDecision="")

    def test_pr_must_match(self):
        delivery.check_pr(self.pr, "doc/example", "abc")
        for field, value in dict(state="MERGED", isDraft=True, baseRefName="release", headRefOid="old",
                                 headRefName="doc/other", isCrossRepository=True,
                                 mergeStateStatus="DIRTY", reviewDecision="CHANGES_REQUESTED").items():
            with self.subTest(field=field), self.assertRaises(delivery.GateError):
                delivery.check_pr({**self.pr, field: value}, "doc/example", "abc")

    def test_discovery_distinguishes_a_push_from_an_open_pr(self):
        with patch.object(delivery, "run", return_value="[]"), self.assertRaises(delivery.GateError):
            delivery.open_pr_number("doc/example")
        candidates = '[{"number":4,"isCrossRepository":true},{"number":5,"isCrossRepository":false}]'
        with patch.object(delivery, "run", return_value=candidates):
            self.assertEqual(delivery.open_pr_number("doc/example"), "5")

    def test_retirement_requires_preserved_work_and_matching_tips(self):
        head, merge = "a" * 40, "b" * 40
        pr = dict(self.pr, state="MERGED", headRefOid=head, mergedBy={"login": "normenmueller"},
                  mergeCommit={"oid": merge})
        repo = {"nameWithOwner": delivery.REPOSITORY, "pullRequest": pr,
                "pullRequests": {"nodes": []}, "asBase": {"nodes": []}, "topic": {"target": {"oid": head}},
                "trunk": {"target": {"oid": merge}}}

        def probe(source, local=head, status="", tree="tree"):
            def fake(*args):
                if args[0] == "gh-gertrud":
                    self.assertIn("baseRefName:$branch", args[4])
                    return json.dumps({"data": {"repository": source, "viewer": {"login": "gertrud-ai4x"}}})
                if args[1] == "status":
                    self.assertIn("--ignored", args)
                    self.assertIn("--untracked-files=all", args)
                    return status
                if args[1] == "rev-parse":
                    if args[-1] == "HEAD":
                        return local
                    return tree if args[-1].startswith(merge) else "tree"
                if args[1] == "merge-base":
                    return ""
                self.fail(args)
            with patch.object(delivery, "run", side_effect=fake):
                return delivery.retirement("doc/example", 17, head)

        self.assertEqual(probe(repo), merge)
        self.assertEqual(probe(dict(repo, topic=None)), merge)
        for changed in (dict(pr, state="OPEN"), dict(pr, headRefOid=merge), dict(pr, mergedBy=None),
                        dict(pr, mergedBy={"login": "another"}), dict(pr, headRefName="doc/other"),
                        dict(pr, baseRefName="other"), dict(pr, isCrossRepository=True)):
            with self.assertRaises(delivery.GateError):
                probe(dict(repo, pullRequest=changed))
        for changed in (dict(repo, topic={"target": {"oid": merge}}),
                        dict(repo, asBase={"nodes": [{"number": 45}]}),
                        dict(repo, pullRequests={"nodes": [{"number": 44}]})):
            with self.assertRaises(delivery.GateError):
                probe(changed)
        for change in (dict(local=merge), dict(tree="different"), dict(status="!! ignored"),
                       dict(status="?? untracked"), dict(status="M  staged")):
            with self.assertRaises(delivery.GateError):
                probe(repo, **change)

    def test_all_required_checks(self):
        good = {"name": "verify", "bucket": "pass"}
        delivery.check_required([good])
        for checks in ([], [{"name": "other", "bucket": "pass"}],
                       [{"name": "draft-verify", "bucket": "pass"}],
                       [good, {"name": "policy", "bucket": "pending"}],
                       [{"name": "verify", "bucket": "skipping"}],
                       [{"name": "verify", "bucket": "fail"}]):
            with self.subTest(checks=checks), self.assertRaises(delivery.GateError):
                delivery.check_required(checks)

    def test_local_head_cannot_move_during_handoff(self):
        with patch.object(delivery, "read_pr", return_value=self.pr), \
             patch.object(delivery, "worktree"), \
             patch.object(delivery, "clean_head", side_effect=["abc", "new"]), \
             patch.object(delivery, "run", return_value='[{"name":"verify","bucket":"pass"}]'), \
             self.assertRaisesRegex(delivery.GateError, "Local revision changed"):
            delivery.handoff("doc/example", "1")

    def test_rereads_pr_after_checks(self):
        changed = self.pr.copy()
        changed["headRefOid"] = "new"
        with patch.object(delivery, "read_pr", side_effect=[self.pr, changed]), \
             patch.object(delivery, "run", side_effect=["", "abc", '[{"name":"verify","bucket":"pass"}]']), \
             self.assertRaises(delivery.GateError):
            delivery.handoff("doc/example", "1")


if __name__ == "__main__":
    unittest.main()
