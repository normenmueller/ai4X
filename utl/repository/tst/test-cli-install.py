"""Exercise the documented install commands and the executable outside the checkout."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]


class CLIInstallTest(unittest.TestCase):
    def test_install_failed_reinstall_and_uninstall(self):
        # A user invokes make directly, independently of the parent test runner.
        env = os.environ.copy()
        for key in ("MAKEFLAGS", "MFLAGS", "MAKELEVEL", "GNUMAKEFLAGS"):
            env.pop(key, None)
        env["LC_ALL"] = "C"

        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory).resolve()
            self.assertNotIn(ROOT, (outside, *outside.parents))
            prefix = outside / ("user prefix $cash " + "x" * 42)
            binary = prefix / "bin/ai4x"

            def make(target, **extra_env):
                return subprocess.run(
                    ["make", target, f"PREFIX={prefix}"], cwd=ROOT, env=env | extra_env,
                    text=True, capture_output=True,
                )

            result = make("install")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertEqual(result.stdout.splitlines(), [
                "[ai4X|info] Building ai4x.", "[ai4X|info] Installed", f"            {binary}.",
            ])
            help_output = subprocess.check_output([binary, "--help"], cwd=outside, text=True)
            self.assertIn("Usage: ai4x", help_output)
            version = "ai4X, v0.1, (C) 2026 nemron\n"
            self.assertEqual(subprocess.check_output([binary, "--version"], cwd=outside, text=True), version)

            # A failing build must keep both tool streams quiet and preserve the working CLI.
            cabal = outside / "cabal"
            cabal.write_text("#!/bin/sh\necho compiler-output\necho compiler-diagnostic >&2\nexit 1\n")
            cabal.chmod(0o755)
            result = make("install", PATH=str(outside) + os.pathsep + env["PATH"])
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout.splitlines(), ["[ai4X|info] Building ai4x."])
            errors = result.stderr.splitlines()
            self.assertTrue(errors and errors[0].startswith("[ai4X|error] Build failed."), errors)
            self.assertLessEqual(len(errors[0]), 60)
            # GNU Make adds its own final target status, with version-specific wording.
            self.assertLessEqual(len(errors), 2, errors)
            if len(errors) == 2:
                self.assertRegex(errors[1], r"^(?:g?make)(?:\[\d+\])?: \*\*\* \[.*install\] Error \d+$")
            self.assertEqual(subprocess.check_output([binary, "--version"], cwd=outside, text=True), version)

            sibling = binary.with_name("another-tool")
            sibling.touch()
            result = make("uninstall")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, f"[ai4X|info] Removed\n            {binary}.\n")
            self.assertEqual(result.stderr, "")
            self.assertFalse(binary.exists())
            self.assertTrue(sibling.is_file())
            if os.geteuid() != 0:
                prefix.chmod(0)
                try:
                    result = make("uninstall")
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("[ai4X|error] Cannot remove", result.stderr)
                finally:
                    prefix.chmod(0o700)
            result = make("uninstall")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertEqual(result.stderr, f"[ai4X|warn] No ai4x installed at\n            {binary}.\n")


if __name__ == "__main__":
    unittest.main()
