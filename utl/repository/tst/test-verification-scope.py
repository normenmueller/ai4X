"""Exercise the same cumulative change selection as contributors and CI."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "utl/repository"))
import verification_scope as scope


class SelectionTest(unittest.TestCase):
    def test_only_repository_documentation_is_exempt(self):
        for path in ("README.md", "doc/reference/example.md", ".ai4x/context/architecture.md",
                     ".github/copilot-instructions.md"):
            self.assertEqual(scope.classify({path}), "documentation", path)
        for path in (".ai4x/governance/work-authority.md", ".ai4x/operation/cli-preview.md",
                     "CONTRIBUTING.md", ".ai4x/governance/cold-start-verification.md",
                     ".ai4x/governance/quality/baseline.md", "Makefile",
                     ".github/workflows/verify.yml", "future/README.md",
                     "doc/example.sh", "README.md\nother", ".github/agents/reviewer.md"):
            self.assertEqual(scope.classify({"README.md", path}), "technical", path)
        self.assertEqual(scope.classify(set()), "technical")
        self.assertEqual(scope.classify({"README.md"}, {"README.md"}), "technical")

    def test_projection_inputs_are_technical_even_in_isolation(self):
        inputs = scope.template_inputs()
        for name in (".ai4x/TEAM.md", ".ai4x/agent/requirements/ROLE.md",
                     ".ai4x/agent/requirements/cap/ambiguity-detection.md"):
            self.assertIn(name, inputs)
        for path in inputs:
            self.assertEqual(scope.classify({path}, inputs), "technical", path)

    def test_missing_inventory_requires_verification(self):
        with patch.object(scope, "template_inputs", side_effect=ValueError("incomplete")):
            with patch.object(scope.subprocess, "check_output", return_value=b".ai4x/TEAM.md\0"):
                self.assertEqual(scope.select(ROOT, "push", "a" * 40, "b" * 40), "technical")

    def test_draft_sequence_and_cumulative_packaging_change(self):
        scratch = ROOT / ".ai4x/local/verification"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org", *args],
                    cwd=root, text=True).strip()

            def commit():
                git("add", "-A")
                git("commit", "-qm", "test")
                return git("rev-parse", "HEAD")

            @patch.object(scope, "template_inputs", return_value=scope.template_inputs())
            def selection(head, _inputs):
                result = scope.select(root, "pull_request", base, head)
                output, summary = root / ".git/output", root / ".git/summary"
                output.write_text("")
                env = dict(EVENT_NAME="pull_request", EVENT_BASE_SHA=base, EVENT_HEAD_SHA=head,
                           GITHUB_OUTPUT=str(output), GITHUB_STEP_SUMMARY=str(summary))
                with patch.object(scope, "ROOT", root), patch.object(sys, "argv", ["scope", "--ci"]), \
                        patch.dict(os.environ, env):
                    scope.main()
                expected = "false" if result == "documentation" else "true"
                self.assertEqual(output.read_text().strip(), "haskell_required=" + expected)
                return result

            git("init", "-q", "-b", "trunk")
            guide = root / ".ai4x/TEAM.md"
            guide.parent.mkdir()
            guide.write_text("shared")
            readme = root / "README.md"
            readme.write_text("old")
            base = commit()
            readme.write_text("new")
            docs = commit()
            self.assertEqual(selection(docs), "documentation")
            self.assertEqual(scope.select(root, "push", base, docs), "documentation")
            self.assertEqual(scope.select(root, "workflow_dispatch", base, docs), "technical")
            for missing in ("", "0" * 40, "a" * 40):
                self.assertEqual(scope.select(root, "pull_request", missing, docs), "technical")
            self.assertEqual(scope.select(root, "local", base, "HEAD"), "documentation")
            guide.unlink()
            self.assertEqual(scope.select(root, "local", base, "HEAD"), "technical")
            self.assertEqual(selection(commit()), "technical")
            git("switch", "-qc", "rename", base)
            guide.replace(readme)
            self.assertEqual(selection(commit()), "technical")
            git("switch", "-qc", "help", base)
            options = root / "src/cli/src/lib/AI4X/CLI/Options.hs"
            options.parent.mkdir(parents=True)
            package = root / "utl/package_cli.py"
            package.parent.mkdir()
            for i in range(3):
                options.write_text(f"wording {i}")
                self.assertEqual(selection(commit()), "inspect-help")
            package.write_text("build")
            self.assertEqual(scope.select(root, "local", base, "HEAD"), "technical")
            git("add", "utl/package_cli.py")
            package.unlink()
            self.assertEqual(scope.select(root, "local", base, "HEAD"), "technical")
            git("commit", "-qm", "packaging")
            git("restore", "utl/package_cli.py")
            options.write_text("wording only again")
            last = commit()
            self.assertEqual(selection(last), "technical")
            self.assertEqual(scope.select(root, "local", base, "HEAD"), "technical")


if __name__ == "__main__":
    unittest.main()
