"""Exercise checkout placement with real Git and handoff decisions with provider fixtures."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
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


def git(cwd, *args):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def scratch_directory():
    scratch = ROOT / ".ai4x/local/verification"
    scratch.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=scratch)


def inventory(root):
    """Include the index, registration files, ignored files and links without following them."""
    def contents(path):
        if path.is_symlink():
            return os.readlink(path)
        if path.is_file():
            return path.read_bytes()
    return {path.relative_to(root): (path.lstat().st_mode, contents(path)) for path in root.rglob("*")}


class WorktreeTests(unittest.TestCase):
    def test_new_resume_and_wrong_checkout(self):
        with scratch_directory() as directory:
            primary = Path(directory) / "trunk"
            topic = primary.parent / "doc/example"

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
            # A copied .git file can report both the expected branch and the expected root.
            topic.mkdir(parents=True)
            (topic / ".git").write_bytes((wrong / ".git").read_bytes())
            self.assertEqual(git(topic, "branch", "--show-current"), "doc/example")
            self.assertEqual(Path(git(topic, "rev-parse", "--show-toplevel")), topic)
            copied = probe(topic)
            self.assertNotEqual(copied.returncode, 0)
            self.assertIn("registered sibling", copied.stderr)
            topic.rename(primary.parent / "unregistered")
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

    def test_assignment_anchors_clone_and_preserves_local_work(self):
        with scratch_directory() as directory:
            seed = Path(directory) / "source"
            seed.mkdir()
            git(seed, "init", "-q", "-b", "trunk")
            (seed / ".gitignore").write_text("ignored\n")
            (seed / "tracked").write_text("initial")
            git(seed, "add", ".gitignore", "tracked")
            git(seed, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-qm", "base")
            branch = "doc/example"

            def clone(name):
                main = seed.parent / name / "trunk"
                topic = main.parent / branch
                git(seed, "clone", "-q", "--no-local", str(seed), str(main))
                git(main, "worktree", "add", "-q", "-b", branch, str(topic))
                return main, topic

            main, topic = clone("project one")
            other, foreign = clone("project two")
            sibling = main.parent / "doc/other"
            git(main, "worktree", "add", "-q", "-b", "doc/other", str(sibling))
            for checkout in (main, topic, sibling, other, foreign):
                (checkout / "tracked").write_text("staged")
                git(checkout, "add", "tracked")
                (checkout / "tracked").write_text("unstaged")
                (checkout / "untracked").write_text("keep")
                (checkout / "ignored").write_text("also keep")
                (checkout / "link").symlink_to("tracked")

            before = inventory(seed.parent)
            with delivery.assigned_worktree(main, branch) as verify:
                verify(topic)
                for target in (main, sibling, foreign, None):
                    with self.subTest(target=target), self.assertRaises(delivery.GateError):
                        verify(target)
                for variable in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
                    with patch.dict(os.environ, {variable: str(foreign)}), self.assertRaises(delivery.GateError):
                        verify(topic)
                with delivery.assigned_worktree(other, branch) as verify_other:
                    verify_other(foreign)
                verify(topic)
            with self.assertRaisesRegex(delivery.GateError, "expired"):
                verify(topic)
            self.assertEqual(inventory(seed.parent), before)

    def test_assignment_rejects_overlapping_registered_roots(self):
        for primary, other in (("feat", None), ("trunk", "feat"), ("trunk", "feat/a/inner"),
                               ("trunk", "feat/A/inner")):
            with self.subTest(primary=primary, other=other), scratch_directory() as directory:
                main = Path(directory) / primary
                main.mkdir()
                git(main, "init", "-q", "-b", "trunk")
                git(main, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "commit", "-q", "--allow-empty", "-m", "base")
                branch = "feat/a"
                topic = main.parent / branch
                if other == "feat":
                    git(main, "worktree", "add", "-q", "-b", "doc/other", str(main.parent / other))
                git(main, "worktree", "add", "-q", "-b", branch, str(topic))
                if other in (None, "feat"):
                    probe = subprocess.run([sys.executable, str(SCRIPT), "worktree", branch],
                                           cwd=topic, capture_output=True, text=True)
                    self.assertNotEqual(probe.returncode, 0)
                    self.assertIn("overlap", probe.stderr)
                    with self.assertRaisesRegex(delivery.GateError, "overlap"):
                        with delivery.assigned_worktree(main, branch):
                            pass
                    continue
                with delivery.assigned_worktree(main, branch) as verify:
                    verify(topic)
                    nested = main.parent / other
                    git(main, "worktree", "add", "-q", "-b", "doc/other", str(nested))
                    if nested.parent.samefile(topic):
                        with self.assertRaisesRegex(delivery.GateError, "overlap"):
                            verify(topic)
                    else:
                        verify(topic)  # Distinct directories on a case-sensitive filesystem.

    def test_assignment_rejects_detached_stale_and_replaced_checkout(self):
        with scratch_directory() as directory:
            main = Path(directory) / "trunk"
            main.mkdir()
            git(main, "init", "-q", "-b", "trunk")
            git(main, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-q", "--allow-empty", "-m", "base")
            branch = "doc/example"
            topic = main.parent / branch
            git(main, "worktree", "add", "-q", "-b", branch, str(topic))
            with delivery.assigned_worktree(main, branch) as verify:
                verify(topic)
                git(topic, "switch", "-q", "--detach")
                with self.assertRaises(delivery.GateError):
                    verify(topic)
                git(topic, "switch", "-q", branch)
                verify(topic)
                linked = Path(git(topic, "rev-parse", "--absolute-git-dir"))
                original = linked.rename(main.parent / "registration")
                shutil.copytree(original, linked)
                with self.assertRaisesRegex(delivery.GateError, "changed"):
                    verify(topic)
                linked.rename(main.parent / "copy")
                original.rename(linked)
                verify(topic)
                saved = topic.rename(main.parent / "saved")
                with self.assertRaises((delivery.GateError, OSError)):
                    verify(topic)
                shutil.copytree(saved, topic, symlinks=True)
                # The same Git registration can describe a different directory at the original path.
                with delivery.assigned_worktree(main, branch) as replacement:
                    replacement(topic)
                    with self.assertRaisesRegex(delivery.GateError, "changed"):
                        verify(topic)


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
