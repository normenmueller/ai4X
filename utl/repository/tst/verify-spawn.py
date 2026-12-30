"""Exercise the built ai4x executable against disposable, independent Git repositories."""

import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import tempfile
import unittest


def snapshot(root, exclude=None):
    """Observe names, bytes and replacements without refreshing Git's index."""
    result = {}
    for entry in root.rglob("*"):
        if exclude in (entry, *entry.parents):
            continue
        st = entry.lstat()
        content = entry.read_bytes() if entry.is_file() else None
        result[entry.relative_to(root)] = st.st_mode, st.st_ino, st.st_mtime_ns, content
    return result


def files(root):
    return {path: value[-1] for path, value in snapshot(root, root / ".git").items()}


def succeeded(result):
    """A caller can classify results without enumerating every code."""
    return result["status"] == "success"


class SpawnTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        # No account, identity, global hooks or enclosing project.
        self.env = {
            "PATH": os.environ["PATH"], "HOME": str(self.home),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C",
        }
        self.assertFalse(any((p / ".git").exists() for p in self.root.parents))

    def git(self, cwd, *args):
        return subprocess.check_output(
            ["git", *args], cwd=cwd, env=self.env, text=True, stderr=subprocess.PIPE,
        )

    def fresh(self, name):
        repo = self.root / name
        repo.mkdir(parents=True)
        self.git(repo, "init", "-q")
        self.assertEqual(list(repo.iterdir()), [repo / ".git"])
        return repo

    def commit(self, repo, message):
        self.git(repo, "-c", "user.name=Tester", "-c", "user.email=test@example.org",
                 "commit", "-q", "--allow-empty", "-m", message)

    def cli(self, *args, cwd=None, env=None, before_exec=None):
        return subprocess.run(
            [BINARY, *args], cwd=cwd or self.root, env=self.env | (env or {}),
            preexec_fn=before_exec,
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20,
        )

    def test_help(self):
        repo = self.fresh("yap")
        before = snapshot(self.root)
        summary = (
            "  spawn        Spawn a fit-for-purpose Agentic Constellation\n"
            "               for your project.\n"
        )
        for args in [(), ("--help",), ("spawn", "--help"), ("spawn", "--help", "--json")]:
            with self.subTest(args=args):
                result = self.cli(*args, cwd=repo)
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertNotIn("[ai4X|", result.stdout)
                example = "Example:\n  git init\n  ai4x spawn --bare .\n"
                commands = result.stdout.removesuffix(example) if "spawn" in args else result.stdout
                self.assertNotRegex(commands, r"\b(init|inject)\b")
                self.assertTrue(all(len(line) <= 60 for line in result.stdout.splitlines()))
                if "spawn" in args:
                    self.assertEqual(result.stdout.splitlines()[0], "Spawn an Agentic Constellation to fit your project's needs.")
                    self.assertIn("Usage: ai4x spawn --bare <path> [--json]", result.stdout)
                    self.assertIn(
                        "Requirements:\n"
                        "  Use a fresh Git repository with no commits.\n"
                        "  Only the .git/ directory may be present.\n",
                        result.stdout,
                    )
                    self.assertTrue(result.stdout.endswith(example))
                    for part in ("--bare", "--json", "--help"):
                        self.assertIn(part, result.stdout)
                    self.assertEqual(result.stdout.count("Gertrud"), 1)
                    self.assertIn(
                        "  --bare    Start a new project with Gertrud\n"
                        "            and all seven specialists.\n"
                        "            Skip scouting and curation.\n",
                        result.stdout,
                    )
                else:
                    self.assertIn(summary, result.stdout)
                    for detail in ("--bare", "--json", "<path>", "Gertrud", "Requirements:"):
                        self.assertNotIn(detail, result.stdout)
                self.assertEqual(snapshot(self.root), before)

    def rejected(self, code, path, *args, cwd=None, env=None):
        """Both presentations must stop without touching any fixture."""
        before = snapshot(self.root)
        human = self.cli("spawn", *args, cwd=cwd, env=env)
        self.assertEqual(snapshot(self.root), before)
        machine = self.cli("spawn", *args, "--json", cwd=cwd, env=env)
        self.assertEqual(snapshot(self.root), before)
        self.assertGreater(human.returncode, 0)
        self.assertEqual(machine.returncode, human.returncode)
        self.assertEqual(human.stdout, "")
        self.assertEqual(human.stderr, machine.stderr)
        self.diagnostic(human.stderr, path)
        for diagnostic in (human.stderr, machine.stderr):
            self.assertNotIn("[ai4X|debug]", diagnostic)
            self.assertNotIn("fatal:", diagnostic)
        expected = {"status": "error", "code": code}
        if path is not None:
            expected["path"] = path
        parsed = json.loads(machine.stdout)
        self.assertEqual(parsed, expected)
        self.assertFalse(succeeded(parsed))
        if code in ("invalid_arguments", "missing_option", "missing_target"):
            self.assertEqual(human.stderr.splitlines()[1:], [
                "[ai4X|info]:  Usage: ai4x spawn --bare <path> [--json]",
            ])
        else:
            self.assertIn(path, human.stderr)
            self.assertNotIn("Usage:", human.stderr)
        return human.stderr

    def diagnostic(self, text, path=None):
        prefix = "[ai4X|error]: "
        self.assertTrue(text.startswith(prefix), text)
        for i, line in enumerate(text.splitlines()):
            if i and not line.startswith("[ai4X|info]:  Usage: ai4x "):
                self.assertTrue(line.startswith(" " * len(prefix)), line)
            if len(line) > 60:
                self.assertIsNotNone(path, line)
                self.assertEqual(line[len(prefix):], path, line)

    def test_global_diagnostics(self):
        for arg in ("--unknown", "--" + "x" * 100, "--bad\n[ai4X|info]: forged", "--\x1b[31m"):
            result = self.cli(arg)
            self.assertEqual((result.returncode, result.stdout), (1, ""))
            self.diagnostic(result.stderr)
            self.assertNotIn("\x1b", result.stderr)
            self.assertNotIn("forged", result.stderr)
            self.assertEqual(result.stderr.count("[ai4X|info]"), 1)
            self.assertTrue(result.stderr.splitlines()[-1].startswith("[ai4X|info]:  Usage: ai4x "))

    def test_missing_path_hint(self):
        diagnostic = self.rejected("missing_target", None, "--bare")
        self.assertEqual(diagnostic, (
            "[ai4X|error]: Supply a path. Use . for this directory.\n"
            "[ai4X|info]:  Usage: ai4x spawn --bare <path> [--json]\n"
        ))

    def test_console_layout(self):
        repo = self.fresh("short")
        result = self.cli("spawn", "--bare", ".", cwd=repo)
        self.assertEqual(result.stdout, (
            "[ai4X|info]: Project created at `.`.\n"
            '[ai4X|info]: See "Getting started with ai4X" in `README.md`.\n'
            "[ai4X|info]: Review, stage and commit your changes.\n"
            "[ai4X|info]: Include Project Memory and provenance.\n"
        ))
        self.assertIn("## Getting started with ai4X", (repo / "README.md").read_text().splitlines())
        self.assertTrue(all(len(line) <= 60 for line in result.stdout.splitlines()))
        path = "a long folder name " * 4 + "end"
        self.fresh(path)
        result = self.cli("spawn", "--bare", path)
        self.assertEqual(result.stdout.splitlines()[:2], [
            "[ai4X|info]: Project created at", " " * 13 + f"`{path}`.",
        ])
        self.rejected("target_not_empty", path, "--bare", path)

    def test_unfamiliar_code(self):
        self.assertTrue(succeeded({"status": "success", "code": "new_outcome"}))
        self.assertFalse(succeeded({"status": "error", "code": "new_failure"}))

    def test_syntax(self):
        repo = self.fresh("yap")
        for code, path, args in [
            ("missing_option", "./yap", ["./yap"]),
            ("missing_option", "./absent", ["./absent"]),
            ("missing_target", None, ["--bare"]),
            ("missing_target", None, ["--bare", ""]),
            ("invalid_arguments", None, ["--bare", "./yap", "other"]),
            ("invalid_arguments", None, ["--bare=./yap"]),
            ("invalid_arguments", None, ["--" + "x" * 100]),
            ("invalid_arguments", "./yap", ["--unknown", "--bare", "./yap"]),
        ]:
            with self.subTest(args=args):
                self.rejected(code, path, *args, cwd=repo if code == "missing_target" else None)

    def test_runtime_arguments(self):
        self.fresh("yap")
        for token in ("--RTS", "-RTS"):
            self.rejected("invalid_arguments", "yap", "--bare", "yap", token)
        self.rejected("invalid_arguments", None, "--bare", "yap", "+RTS")

    def test_indirect_or_invalid_metadata(self):
        other = self.fresh("other")
        for name in ("commondir", "index", "config", "HEAD", "include", "includeIf"):
            repo = self.fresh(name)
            item = repo / ".git" / name
            if name == "commondir":
                item.write_text(str(other / ".git") + "\n")
            elif name == "HEAD":
                item.write_text("ref: refs/heads/not a legal branch\n")
            elif name.startswith("include"):
                key = "include.path" if name == "include" else "includeIf.gitdir:*/.git.path"
                self.git(repo, "config", key, "../README.md")
            else:
                item.unlink(missing_ok=True)
                item.symlink_to("../README.md")
            with self.subTest(name=name):
                self.rejected("target_check_failed", name, "--bare", name)

    def test_descriptor_exhaustion(self):
        def limit():
            resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        repo = self.fresh("limited")
        before = snapshot(repo)
        result = self.cli("spawn", "--bare", "limited", "--json", before_exec=limit)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {
            "status": "error", "code": "write_failed", "path": "limited", "rollback": "complete",
        })
        self.assertEqual(snapshot(repo), before)

    def test_missing_repository_and_unavailable_git(self):
        (self.root / "empty").mkdir()
        path = "./empty"
        args = path, "--bare", path
        self.assertIn("git init", self.rejected("no_git_repository", *args))
        without_git = self.rejected("git_unavailable", *args, env={"PATH": str(self.home)})
        self.assertNotIn("git init", without_git)

    def test_unsuitable_targets(self):
        (self.root / "file").touch()
        repo = self.fresh("repo")
        (repo / "sub").mkdir()
        self.git(self.root, "init", "--bare", "-q", "bare")
        for path in ("file", "./repo/sub", "./bare"):
            with self.subTest(path=path):
                self.rejected("invalid_target", path, "--bare", path)
        for path in ("./missing", str(self.root / "My Projects")):
            with self.subTest(path=path):
                self.rejected("target_not_found", path, "--bare", path)

    def test_uncertain_repository(self):
        repo = self.fresh("repo")
        (repo / ".git/HEAD").write_text("invalid\n")
        diagnostic = self.rejected("target_check_failed", "./repo", "--bare", "./repo")
        self.assertNotIn("git init", diagnostic)

    def test_path_before_sentence_period(self):
        for folder, path, shown in (
            ("here", ".", "`.`"),
            ("ends.", "./ends.", "`./ends.`"),
            ("a`b", "./a`b", '"./a`b"'),
        ):
            with self.subTest(path=path):
                repo = self.fresh(folder)
                (repo / ".git/HEAD").write_text("invalid\n")
                diagnostic = self.rejected("target_check_failed", path, "--bare", path,
                                           cwd=repo if path == "." else self.root)
                self.assertEqual(diagnostic.splitlines()[0],
                                 f"[ai4X|error]: Cannot verify the working tree at {shown}.")

    def test_occupied(self):
        committed = self.fresh("committed")
        self.commit(committed, "Empty")
        unborn = self.fresh("unborn")
        self.commit(unborn, "Another branch")
        self.git(unborn, "symbolic-ref", "HEAD", "refs/heads/fresh-branch")
        staged = self.fresh("staged")
        (staged / "removed").touch()
        self.git(staged, "add", "removed")
        (staged / "removed").unlink()
        ignored = self.fresh("ignored")
        (ignored / ".git/info/exclude").write_text("ignored\n")
        (ignored / "ignored").touch()
        (self.fresh("hidden") / ".hidden").touch()
        (self.fresh("directory") / "empty").mkdir()
        for path in ("committed", "unborn", "staged", "ignored", "hidden", "directory"):
            with self.subTest(path=path):
                self.rejected("target_not_empty", path, "--bare", path)
        # A wrapper must not be able to hide the real index or redirect the checks.
        other = self.fresh("other")
        inherited = {"GIT_INDEX_FILE": str(other / ".git/index"),
                     "GIT_WORK_TREE": str(other), "GIT_DIR": str(other / ".git")}
        self.rejected("target_not_empty", "staged", "--bare", "staged", env=inherited)

    def created(self, repo, path, *, cwd=None, shell=None, human=False):
        before = snapshot(self.root, repo)
        metadata = snapshot(repo / ".git")
        if shell:
            # The shell receives only fixed expressions from the tests below.
            result = subprocess.run(
                ["/bin/sh", "-c", 'exec "$1" spawn --bare ' + shell + " --json", "sh", BINARY],
                cwd=self.root, env=self.env, stdin=subprocess.DEVNULL,
                capture_output=True, text=True, timeout=20,
            )
        elif human:
            result = self.cli("spawn", "--bare", path, cwd=cwd)
        else:
            result = self.cli("spawn", "--bare", path, "--json", cwd=cwd)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(snapshot(self.root, repo), before)
        self.assertEqual(snapshot(repo / ".git"), metadata)
        if human:
            for line in result.stdout.splitlines():
                self.assertTrue(line.startswith("[ai4X|info]:"), line)
            self.assertIn(path, result.stdout)
            for word in ("review", "stage", "commit"):
                self.assertIn(word, result.stdout.lower())
        else:
            parsed = json.loads(result.stdout)
            self.assertEqual(parsed, {"status": "success", "code": "project_created", "path": path})
            self.assertTrue(succeeded(parsed))
        return files(repo)

    def test_targets_and_reproducibility(self):
        repo = self.fresh("yap")
        expected = self.created(repo, "./yap")
        self.rejected("target_not_empty", "./yap", "--bare", "./yap")
        dot = self.fresh("dot")
        self.assertEqual(self.created(dot, ".", cwd=dot), expected)
        self.rejected("target_not_empty", ".", "--bare", ".", cwd=dot)
        absolute = self.fresh("absolute")
        self.assertEqual(self.created(absolute, str(absolute)), expected)
        self.rejected("target_not_empty", str(absolute), "--bare", str(absolute))
        human = self.fresh("human")
        self.assertEqual(self.created(human, "./human", human=True), expected)

    def test_success_path_delimiters(self):
        for folder, path, shown in (
            ("here", ".", "`.`"),
            ("with spaces", "./with spaces", "`./with spaces`"),
            ("back`tick", "./back`tick", '"./back`tick"'),
            ("line\u2028break", "./line\u2028break", r'"./line\8232break"'),
            ("para\u2029break", "./para\u2029break", r'"./para\8233break"'),
        ):
            with self.subTest(path=path):
                repo = self.fresh(folder)
                result = self.cli("spawn", "--bare", path, cwd=repo if path == "." else self.root,
                                  env={"LC_ALL": "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"})
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertEqual(result.stdout.splitlines()[0], f"[ai4X|info]: Project created at {shown}.")

    def test_shell_and_literal_arguments(self):
        tilde = self.fresh("home/projects/yap")
        spaced = self.fresh("home/My Projects/yap")
        for literal in ("~/projects/yap", "${HOME}/My Projects/yap"):
            self.rejected("target_not_found", literal, "--bare", literal)
        expected = self.created(tilde, str(tilde), shell="~/projects/yap")
        self.assertEqual(self.created(spaced, str(spaced), shell='"${HOME}/My Projects/yap"'), expected)
        self.rejected("target_not_empty", str(spaced), "--bare", str(spaced))
        spaced.rename(self.root / "shell-expanded")
        direct = self.fresh("home/My Projects/yap")
        self.assertEqual(self.created(direct, str(direct)), expected)

    def test_json_escaping(self):
        path = './a "quoted" path 🐝\\'
        self.rejected("target_not_found", path, "--bare", path,
                      env={"LC_ALL": "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"})
        path = "./line\nbreak\t"
        result = self.cli("spawn", "--bare", path, "--json")
        self.assertEqual(json.loads(result.stdout)["path"], path)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertIn(r'./line\nbreak\t', result.stderr)
        self.diagnostic(result.stderr)

    def test_partial_write_and_retry(self):
        def limit_writes():
            # The CLI must survive SIGXFSZ and handle the partial write.
            resource.setrlimit(resource.RLIMIT_FSIZE, (2048, 2048))

        repo = self.fresh("yap")
        before = snapshot(repo)
        args = "spawn", "--bare", "./yap"
        human = self.cli(*args, before_exec=limit_writes)
        self.assertEqual(snapshot(repo), before)
        machine = self.cli(*args, "--json", before_exec=limit_writes)
        self.assertEqual(snapshot(repo), before)
        self.assertGreater(human.returncode, 0)
        self.assertEqual(human.returncode, machine.returncode)
        self.assertEqual(human.stdout, "")
        self.assertIn("[ai4X|error]:", human.stderr)
        self.assertIn("./yap", human.stderr)
        self.assertRegex(human.stderr.lower(), r"rollback complete|restored")
        self.assertEqual(json.loads(machine.stdout), {
            "status": "error", "code": "write_failed", "path": "./yap", "rollback": "complete",
        })
        self.created(repo, "./yap")

    def clean_copy(self, repo, name):
        copy = self.root / name
        self.git(self.root, "clone", "-q", "--no-local", str(repo), name)
        self.git(copy, "remote", "remove", "origin")
        self.assertEqual(self.git(copy, "remote"), "")
        self.assertEqual(self.git(copy, "status", "--porcelain"), "")
        self.assertFalse((copy / ".ai4x/local").exists())
        self.assertEqual(files(copy), files(repo))
        return copy

    def test_self_application_and_local_handoff(self):
        repo = self.fresh("ai4X")
        self.created(repo, ".", cwd=repo)
        self.assertEqual(self.git(repo, "ls-files"), "")
        self.assertEqual(self.git(repo, "rev-list", "--all"), "")
        initial = {"state": "not_started"}
        self.assertEqual(json.loads((repo / ".ai4x/state.json").read_text()), initial)
        provenance = (repo / ".ai4x/release.json").read_bytes()
        self.assertRegex(json.loads(provenance)["template"], r"^sha256:[0-9a-f]{64}$")
        (repo / "README.md").write_text("# A project of my own\n")
        self.git(repo, "add", ".")
        self.commit(repo, "Start")
        copy = self.clean_copy(repo, "first")
        memory = copy / ".ai4x"
        self.assertEqual((memory / "release.json").read_bytes(), provenance)
        self.assertEqual(json.loads((memory / "state.json").read_text()), initial)
        for directory in ("doc", "src", "utl"):
            self.assertTrue((copy / directory).is_dir(), directory)
        for name in ("GOVERNANCE.md", "CONTRIBUTING.md", ".ai4x/TEAM.md", ".ai4x/BEHAVIOR.md"):
            self.assertTrue((copy / name).read_text().strip(), name)
        self.assertIn("**Lean governance.**", (memory / "TEAM.md").read_text())
        self.assertFalse((memory / "utl/check_ready.py").exists())
        for entry in ("AGENTS.md", ".github/copilot-instructions.md"):
            instructions = (copy / entry).read_text()
            self.assertIn("You are Gertrud", instructions)
            self.assertIn("within that root", instructions)
            for path in (".ai4x/BEHAVIOR.md", ".ai4x/CONTEXT.md", ".ai4x/TEAM.md"):
                self.assertIn(path, instructions)
                self.assertTrue((copy / path).is_file())
        # A local project must resolve the operating model without the source tree.
        for document in memory.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text()):
                if document == memory / "attribution.md" and link.startswith("https://"):
                    continue
                target = (document.parent / link.split("#")[0]).resolve()
                self.assertTrue(target.is_relative_to(copy) and target.is_file(), (document, link))

        team = json.loads((memory / "team.json").read_text())
        self.assertEqual(team["primary"], "principal-adviser")
        self.assertEqual(set(team["roles"]), {
            "principal-adviser", "architecture", "implementation", "testing",
            "critical-reviewer", "capability-governance", "requirements", "ai-strategy",
        })
        for profile in team["roles"].values():
            role = (memory / profile).resolve()
            self.assertTrue(role.is_relative_to(memory) and role.is_file(), profile)
            caps = json.loads((role.parent / "cap.compose.json").read_text())["capabilities"]
            self.assertTrue(caps, profile)
            for key, pin in caps.items():
                self.assertEqual(pin["source"], f"cap/{key}.md")
                self.assertEqual(pin["metadata"], f"cap/{key}.meta.json")
                self.assertTrue((role.parent / pin["source"]).is_file(), key)
                meta = json.loads((role.parent / pin["metadata"]).read_text())
                self.assertEqual((meta["id"], meta["version"]), (key, pin["version"]))
                self.assertTrue(set(meta["requires"]) <= caps.keys(), key)

        handoff = {"state": "handoff", "last_result": "Created a project",
                   "current_goal": "Write a guide", "next_decision": "Who will read it?"}
        (memory / "state.json").write_text(json.dumps(handoff))
        self.git(copy, "add", ".ai4x/state.json")
        self.commit(copy, "Pause")
        resumed = self.clean_copy(copy, "resume")
        self.assertEqual(json.loads((resumed / ".ai4x/state.json").read_text()), handoff)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
