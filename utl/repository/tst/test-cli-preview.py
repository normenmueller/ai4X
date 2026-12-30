"""Check the package boundary on both CI and the preview builder."""

import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import package_cli as preview


class PreviewTest(unittest.TestCase):
    def test_committed_snapshot_contains_the_complete_projection(self):
        # The preview must build without the development checkout or ignored files.
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            preview.export_sources("HEAD", work)
            self.assertFalse((work / ".ai4x/local").exists())
            assembler = work / "src/lib/project/assemble.py"
            raw = subprocess.check_output([sys.executable, "-I", assembler], cwd=work)
            inputs = raw.split(b"\0", 1)[0].decode().splitlines()
            self.assertIn(".ai4x/coordination/work-management.md", inputs)
            self.assertNotIn(".ai4x/binding/github.json", inputs)
            self.assertNotIn(".ai4x/coordination/handoff.json", inputs)

    def test_require_arm64_macos_and_dynamic_homebrew_gmp(self):
        dylibs = "ai4x:\n\t/usr/lib/libSystem.B.dylib (compatibility version 1.0.0)"
        gmp = "/opt/homebrew/opt/gmp/lib/libgmp.10.dylib"
        system = dylibs
        dylibs += f"\n\t{gmp} (compatibility version 16.0.0)"
        build = "cmd LC_BUILD_VERSION\n platform 1\n minos 15.0\n"
        self.assertEqual(preview.runtime("arm64", build, dylibs, ""), {
            "arch": "arm64", "min_macos": "15.0", "libraries": ["/usr/lib/libSystem.B.dylib", gmp],
        })
        with self.assertRaisesRegex(ValueError, "embedded GMP"):
            preview.runtime("arm64", build, dylibs, "0000000100d860ec T ___gmp_assert_fail")
        for arch, info, libs in [
            ("arm64", build, system),
            ("x86_64", build, dylibs),
            ("arm64", "", dylibs),
            ("arm64", build.replace("platform 1", "platform 2"), dylibs),
            ("arm64", build, ""),
            ("arm64", build, dylibs + "\n\t@rpath/libHSbase.dylib (compatibility version 1)"),
            ("arm64", build, dylibs.replace("/usr/lib", "/opt/homebrew/lib")),
        ]:
            with self.subTest(arch=arch, info=info, libs=libs), self.assertRaises(ValueError):
                preview.runtime(arch, info, libs, "")

    def test_same_cli_two_packages_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            payload = directory / "payload"
            payload.mkdir()
            binary = payload / "ai4x"
            binary.write_bytes(b"same binary")
            binary.chmod(0o755)
            (payload / "LICENSE").write_text("license")
            commit = "a" * 40
            digests = set()
            for number in (2, 10):
                version = preview.next_version(directory, str(number))
                self.assertEqual(version, f"0.1.0-preview.{number}")
                archive = preview.pack(directory, payload, version, commit, {"arch": "arm64"})
                digests.add(hashlib.sha256(archive.read_bytes()).hexdigest())
                with gzip.open(archive) as compressed:
                    compressed.read(1)
                    self.assertEqual(compressed.mtime, 0)
                with tarfile.open(archive) as package:
                    self.assertEqual(set(package.getnames()), {"ai4x", "preview.json", "LICENSE"})
                    self.assertEqual(package.getmember("ai4x").mode, 0o755)
                    manifest = json.load(package.extractfile("preview.json"))
                    self.assertEqual(manifest["version"], version)
                    self.assertEqual(manifest["commit"], commit)
                    self.assertEqual(manifest["binary_sha256"], hashlib.sha256(b"same binary").hexdigest())
            self.assertEqual(len(digests), 2)
            for invalid in ("0", "01", "-1", "../3", "3", "10"):
                with self.subTest(number=invalid), self.assertRaises(ValueError):
                    preview.next_version(directory, invalid)
            with self.assertRaises(FileExistsError):
                preview.pack(directory, payload, version, commit, {"arch": "arm64"})
            self.assertIn(hashlib.sha256(archive.read_bytes()).hexdigest(), digests)


if __name__ == "__main__":
    unittest.main()
