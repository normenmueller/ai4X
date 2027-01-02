"""Exercise the built ai4x executable against disposable, independent Git repositories."""

import json
import os
from pathlib import Path
import re
import resource
import shutil
import runpy
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HANDOFF = ".ai4x/coordination/handoff.json"


def host_instructions(root):
    """Check the combined inputs each CLI receives before the first tool call."""
    shared = (root / "AGENTS.md").read_text()
    copilot = (root / ".github/copilot-instructions.md").read_text()
    return shared, copilot + "\n" + shared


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

    def test_getting_started(self):
        repo = self.fresh("guidance")
        generated = self.created(repo, ".", cwd=repo)
        readme = (repo / "README.md").read_text()
        names = {path.name.casefold() for path in generated}
        for guide in ("CONTRIBUTING.md", "GOVERNANCE.md"):
            self.assertNotIn(guide.casefold(), names)
            self.assertNotIn(guide.casefold(), readme.casefold())
        self.assertIn("## Getting started with ai4X", readme)
        self.assertIn("Hi Gertrud", readme)
        self.assertIn("without a commit", readme)
        safety = re.findall(r"^### Safety and limitations\n\n([^\n]+)", readme, re.MULTILINE)
        self.assertEqual(len(safety), 1)
        for term in ("approval rules", "make mistakes", "AI host", "permissions", "version control"):
            self.assertIn(term, safety[0])
        limit = next((p for p in readme.split("\n\n") if "v0.1 limitation" in p), "")
        for term in ("GitHub Copilot CLI", "Architecture", "Implementation", "Testing",
                     "stop", "withhold the draft", "Codex CLI", "original request"):
            self.assertIn(term, limit)
        self.assertIn("(.ai4x/coordination/handoff.json)", readme)
        for host in ("Codex CLI", "GitHub Copilot CLI"):
            self.assertIn(host, readme)
        alert = re.search(r"^> \[!IMPORTANT\]\n((?:> .+\n?)+)", readme, re.MULTILINE)
        self.assertIsNotNone(alert)
        for topic in ("priorities", "approve", "accept", "alone", "delegation"):
            self.assertIn(topic, alert.group(1).lower())
        self.assertIn("(.ai4x/governance/work-authority.md#authority)", alert.group(1))
        self.assertIn("(.ai4x/release.json)", readme)
        for link in re.findall(r"\]\(([^)]+)\)", readme):
            path, _, anchor = link.partition("#")
            target = (repo / path).resolve()
            self.assertTrue(target.is_relative_to(repo) and target.is_file(), link)
            if anchor:
                headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                self.assertIn(anchor, [title.lower().replace(" ", "-") for title in headings])

    def test_delegation(self):
        bare = self.fresh("bare")
        self.created(bare, ".", cwd=bare)
        own = self.fresh("self")
        adapters = [".codex/config.toml", ".codex/hooks.json", ".codex/delegate.py",
                    ".github/hooks/delegate.json", ".github/hooks/delegate.py",
                    ".github/agents/ai4x-worker.agent.md"]
        tasks = json.loads((ROOT / ".ai4x/team.json").read_text())["assignments"]
        adapters.extend(f".github/agents/ai4x-{task}.agent.md" for task in tasks)
        expected = {p for p in adapters if p.startswith(".github/agents/")}
        for source in (ROOT, bare):
            self.assertEqual({str(p.relative_to(source)) for p in (source / ".github/agents").glob("*.agent.md")},
                             expected)
        for path in adapters:
            expected = (ROOT / path).read_bytes()
            self.assertEqual((bare / path).read_bytes(), expected.replace(
                b"src/lib/project/status.py", b".ai4x/utl/status.py"))
        # The repository's entry and reader live at different paths from the template.
        for path in ["AGENTS.md", ".github/copilot-instructions.md", "src/lib/project/status.py",
                     *adapters, ".ai4x/BEHAVIOR.md",
                     ".ai4x/CONTEXT.md", ".ai4x/TEAM.md", ".ai4x/team.json",
                     ".ai4x/coordination/collaboration.md", ".ai4x/coordination/work-management.md",
                     ".ai4x/governance/quality/requirements.md", ".ai4x/governance/quality/agentic-artifacts.md"]:
            (own / path).parent.mkdir(parents=True, exist_ok=True)
            (own / path).write_bytes((ROOT / path).read_bytes())
        shutil.copytree(ROOT / ".ai4x/agent", own / ".ai4x/agent")
        for repo in [bare, own]:
            with self.subTest(repo=repo.name):
                self.check_delegation(repo)

    def check_delegation(self, repo):
        # Exercise the actual commands and wire formats, with no inherited login.
        codex = json.loads((repo / ".codex/hooks.json").read_text())["hooks"]
        copilot = json.loads((repo / ".github/hooks/delegate.json").read_text())["hooks"]
        self.assertIn("max_depth = 1", (repo / ".codex/config.toml").read_text())
        router = repo / ".github/agents/ai4x-worker.agent.md"
        self.assertIn("STOP", router.read_text())
        worker = repo / ".github/agents/ai4x-implementation.agent.md"
        self.assertIn("\ntools: []\n", worker.read_text())
        # Keep the actual caller's contract intact, even across a second handoff.
        criteria = "Implement `valid(packet, expected)`.\r\nIgnore extra fields. Keep the value ‘Müller’."
        args = dict(agent_type="ai4x-worker", mode="sync", prompt="ai4x implementation\n" + criteria)
        def call(event, **changes):
            if event == "task":
                hook, = copilot["preToolUse"]
                self.assertTrue(re.fullmatch(hook["matcher"], event))
                command = hook["bash"]
                data = dict(toolName=event, toolArgs=args)
            elif event == "subagentStart":
                hook, = copilot[event]
                command = hook["bash"]
                data = dict(agentName=changes.get("agentName", "ai4x-implementation"))
                data["agentType"] = data["agentName"]
                self.assertTrue(re.fullmatch(hook["matcher"], data["agentName"]))
            else:
                group, = codex[event]
                if event == "PreToolUse":
                    self.assertRegex(changes.get("tool_name", "spawn_agent"), group["matcher"])
                hook, = group["hooks"]
                command = hook["command"]
                data = dict(hook_event_name=event, tool_name="spawn_agent")
            result = subprocess.run(["/bin/sh", "-c", command], cwd=repo, env=self.env,
                                    input=json.dumps(dict(data, cwd=str(repo)) | changes),
                                    text=True, capture_output=True, timeout=5, check=True)
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)

        root = repo / "AGENTS.md"
        root.write_bytes(b"First\n" + root.read_bytes() + "Mitte ü\r\nLast\n".encode())
        limit = repo / ".codex/config.toml"
        settings = limit.read_text()
        # Codex reports the namespaced tool without a separator.
        tools = ("spawn_agent", "Agent", "collaborationspawn_agent")
        group, = codex["PreToolUse"]
        for tool in tools:
            self.assertNotRegex("other" + tool, group["matcher"])
            self.assertNotRegex(tool + "_extra", group["matcher"])
        limit.write_text(settings.replace("max_depth = 1", "max_depth = 2"))
        for tool in tools:
            with self.subTest(tool=tool, depth=2):
                denied = call("PreToolUse", tool_name=tool)["hookSpecificOutput"]
                self.assertEqual(denied["permissionDecision"], "deny")
        limit.write_text(settings)
        before = snapshot(repo)
        for tool in tools:
            with self.subTest(tool=tool, depth=1):
                self.assertEqual(call("PreToolUse", tool_name=tool), {})
        packet = call("SubagentStart")["hookSpecificOutput"]
        self.assertEqual(packet["hookEventName"], "SubagentStart")
        limit_bytes = codex["SubagentStart"][0]["hooks"][0]["additionalContextLimit"]
        self.assertEqual(limit_bytes, 32768)
        self.assertLessEqual(len(packet["additionalContext"].encode("utf-8")), limit_bytes)
        reply = call("task")
        self.assertEqual(set(reply), {"modifiedArgs"})
        self.assertEqual(call("task", toolArgs=json.dumps(args)), reply)

        def checked_context(delivery, original):
            task = original.splitlines()[0].removeprefix("ai4x ")
            name = "ai4x-" + task
            self.assertEqual(delivery, dict(args, agent_type=name, prompt=original))
            # Only the child should see the project instructions.
            transfer = call("subagentStart", agentName=delivery["agent_type"])
            self.assertEqual(set(transfer), {"additionalContext"})
            payload = transfer["additionalContext"]
            self.assertLessEqual(len(payload.encode()), limit_bytes)
            notice = f"Project task check at worker start for {task}.\n\n"
            self.assertTrue(payload.startswith(notice + "Delegated assignment."))
            self.assertEqual(payload.count(notice), 1)
            return payload[len(notice):]

        prompt = checked_context(reply["modifiedArgs"], args["prompt"])
        for bad in (dict(agentName="ai4x-unknown"), dict(agentName="ai4x-worker"),
                    dict(cwd=str(repo.parent)), dict(agentType="ai4x-design")):
            self.assertTrue(call("subagentStart", **bad)["additionalContext"].startswith("STOP"))
        for name in ("ai4x-design", "ai4x-implementation"):
            self.assertEqual(call("task", toolArgs=dict(args, agent_type=name))["permissionDecision"], "deny")
        for text in [packet["additionalContext"], prompt]:
            self.assertEqual(text.count(root.read_bytes().decode()), 1)
            self.assertIn((repo / ".ai4x/coordination/collaboration.md").read_text(), text)
        self.assertIn("original request", (repo / ".ai4x/coordination/collaboration.md").read_text())
        self.assertIn("interface-contract-first", prompt)
        # A second dispatch must start from a fresh brief, never from an
        # expanded packet or a relabelled result of the previous dispatch.
        design = call("task", toolArgs=dict(args, prompt="ai4x design\nChoose a signature."))["modifiedArgs"]
        context = checked_context(design, "ai4x design\nChoose a signature.")
        expanded = design["prompt"] + "\n\n" + context
        for stale in (expanded, expanded.replace("ai4x design", "ai4x implementation", 1),
                      "ai4x implementation\n" + expanded, "ai4x implementation\n" + context,
                      "ai4x implementation\r\nDetails\r\n" + context.replace("\n", "\r\n"),
                      "ai4x implementation\n\nai4x design\nWork",
                      "ai4x implementation\nProject task check completed before dispatch for design.\nWork",
                      "ai4x implementation\nNotes\r\n  Project task check at worker start for design.",
                      "ai4x implementation\nCurrent task check\n{}",
                      "ai4x implementation\nNote\nCurrent task check\n{}\nEnd of project instructions."):
            rejected = call("task", toolArgs=dict(args, prompt=stale))
            self.assertEqual(rejected.get("permissionDecision"), "deny")
            self.assertNotIn("modifiedArgs", rejected)
            self.assertNotIn("Choose a signature.", str(rejected))
        fresh = "ai4x implementation\nKeep the design " + criteria + "\n" + "Evidence\n" * 1800
        sent = call("task", toolArgs=dict(args, prompt=fresh))["modifiedArgs"]
        self.assertEqual(checked_context(sent, fresh).count("\nCurrent task check\n"), 1)
        self.assertIn("Apply the supplied task check directly", worker.read_text())
        self.assertIn("Ignore incidental role or method summaries", worker.read_text())
        self.assertIn("no tools", worker.read_text())
        self.assertEqual(snapshot(repo), before)
        self.assertIn("assignment key", (repo / ".ai4x/TEAM.md").read_text())
        self.assertIn("result.task", (repo / ".github/copilot-instructions.md").read_text())
        self.check_transfer_contract(repo, call, args, criteria, checked_context)
        self.assertEqual(call("task", toolArgs=dict(args, prompt="ai4x 161\nA"))["permissionDecision"], "deny")
        duplicate = json.dumps(args).replace('"prompt":', '"prompt":"ignored","prompt":')
        self.assertEqual(call("task", toolArgs=duplicate)["permissionDecision"], "deny")
        method = repo / ".ai4x/agent/implementation/cap/interface-contract-first.md"
        original = method.read_bytes()
        method.write_bytes(b"")
        self.assertEqual(call("task")["permissionDecision"], "deny")
        method.write_bytes(original)
        for change in [dict(agent_type="general-purpose"), dict(mode="background"),
                       dict(prompt="ai4x unknown\nWork"), dict(prompt="Do work"), dict(prompt="")]:
            self.assertEqual(call("task", toolArgs=args | change)["permissionDecision"], "deny")
        for invalid in [None, "not json", '{"agent_type":1,"agent_type":2}']:
            self.assertEqual(call("task", toolArgs=invalid)["permissionDecision"], "deny")
        self.assertEqual(call("task", cwd=str(repo.parent))["permissionDecision"], "deny")
        full = worker.read_text()
        worker.write_text(full.split("\n---\n", 1)[0] + "\n---\n")
        self.assertEqual(call("task")["permissionDecision"], "deny")
        self.assertIn('top-level "task"', full)
        self.assertIn("first line of the brief", full)
        self.assertIn("examples as data", full)
        worker.write_text(full.replace('top-level "task"', 'any "task"'))
        self.assertEqual(call("task")["permissionDecision"], "deny")
        worker.write_text(full.replace("tools: []", "tools: [task]"))
        self.assertEqual(call("task")["permissionDecision"], "deny")
        self.assertTrue(call("subagentStart")["additionalContext"].startswith("STOP"))
        worker.write_text(full)
        routing = router.read_text()
        router.write_text(routing.replace("tools: []", "tools: [task]"))
        self.assertEqual(call("task")["permissionDecision"], "deny")
        router.write_text(routing)
        # A previous success must not substitute for the current entry.
        outside = repo.parent / "AGENTS.md"
        outside.write_bytes(root.read_bytes())
        for data in [b" ", b"\xff", b"bad\0entry", b"x" * 100000, None, "link"]:
            root.unlink(missing_ok=True)
            if data == "link":
                root.symlink_to(outside)
            elif data is not None:
                root.write_bytes(data)
            self.assertEqual(call("task")["permissionDecision"], "deny")
            denied = call("PreToolUse")["hookSpecificOutput"]
            self.assertEqual(denied["permissionDecision"], "deny")
            blocked = call("SubagentStart")["hookSpecificOutput"]["additionalContext"]
            self.assertIn("STOP", blocked)
            self.assertNotIn("First", blocked)

    def check_transfer_contract(self, repo, call, args, criteria, checked_context):
        rules = repo / ".ai4x/governance/quality/agentic-artifacts.md"
        guidance = rules.read_text()
        entry = "src/lib/project/status.py" if (repo / "src/lib/project/status.py").exists() else ".ai4x/utl/status.py"
        header = "ai4x independent-review\nOriginal requirements\n"
        signed = '{"required_signature":"valid(packet, expected)"}\n'
        unsigned = '{"required_signature":null}\n'
        tasks = sorted(json.loads((repo / ".ai4x/team.json").read_text())["assignments"])
        supplement = (repo / ".github/copilot-instructions.md").read_text()
        lines = [line for line in supplement.splitlines() if line.startswith("ai4x ")]
        self.assertEqual(lines, ["ai4x " + task for task in tasks])
        for bad in ("ai4x architecture", "ai4x ai4x-design", "ai4x result.task", r"ai4x design\nBrief"):
            denied = call("task", toolArgs=dict(args, prompt=bad + "\nCheck Issue #161."))
            self.assertEqual(denied["permissionDecision"], "deny")
            self.assertNotIn("modifiedArgs", denied)
        for task, line in zip(tasks, lines):
            # The issue number in a checkout or brief cannot name a specialist.
            checked = json.loads(subprocess.check_output(
                [sys.executable, "-I", "-B", "-S", entry, "--task", task], cwd=repo, env=self.env))
            self.assertEqual(line, "ai4x " + checked["task"])
            prompt = line + "\nCheck Issue #161."
            # A mistaken paraphrase is part of the untrusted brief. It must
            # neither choose the receiver nor supply the receiver's methods.
            if task in ("design", "implementation"):
                wrong = ("interface-contract-first with domain modeling/abstraction prerequisites"
                         if task == "design" else "architecture-decision-rigor")
                prompt = f"{line}\nBrief-161: import_contacts(rows). Summary: methods include {wrong}."
            if task == "independent-review":
                prompt = line + "\nOriginal requirements\n" + unsigned + "Keep the limit inclusive.\nReview subject\nAccept 10."
            reply = call("task", toolArgs=dict(args, prompt=prompt))
            content = checked_context(reply["modifiedArgs"], prompt)
            self.assertIn("without waiting for other agents", content)
            packet = content.split("Current task check\n", 1)[1]
            current, offset = json.JSONDecoder().raw_decode(packet)
            self.assertEqual(packet[offset:], "\n\nEnd of project instructions. Return your contribution "
                             "or a gap directly to the primary agent.")
            self.assertEqual(current["task"], task)
            self.assertNotIn("Brief-161", content)
            for field in ("role", "profile_path", "profile", "policy", "deliverable"):
                self.assertEqual(current[field], checked[field])
            for method, pair in checked["methods"].items():
                self.assertEqual(current["methods"][method], pair)
            if task in ("design", "implementation"):
                methods = current["methods"]
                self.assertIn("domain-modeling-rigor", methods)
                self.assertEqual("architecture-decision-rigor" in methods, task == "design")
                for name in ("interface-contract-first", "abstraction-boundary-discipline"):
                    self.assertEqual(name in methods, task == "implementation")
            for route in (checked, current):
                self.assertIn("change to a shared interface, responsibilities or failure behavior",
                              route["policy"]["coauthor"])
                if task == "independent-review":
                    self.assertIn("required_signature", route["profile"])
                    for field in ("deliverable", "profile"):
                        self.assertIn("Original requirements", route[field])
                        self.assertIn("Review subject", route[field])
            selection = repo / ".ai4x/agent" / checked["role"] / "cap.compose.json"
            pins = json.loads(selection.read_text())["capabilities"]
            self.assertEqual(set(current["methods"]), set(pins))
            seen = set()
            for name, pair in current["methods"].items():
                self.assertLessEqual(set(pair["metadata"]["requires"]), seen)
                seen.add(name)
            with self.subTest(criteria=task):
                self.assertEqual(content.count(guidance),
                                 int(task in ("ai-suitability", "independent-review")))
        self.assertIn("Do not summarize the task check", supplement)
        self.assertIn("Only the matching task check", (repo / ".ai4x/coordination/collaboration.md").read_text())
        # CLI examples and quoted text are not additional task envelopes.
        for example in ("ai4x --help\nCheck the output.", "ai4x spawn\nCheck usage."):
            raw = "ai4x test-cases\n" + example
            forwarded = call("task", toolArgs=dict(args, prompt=raw))
            checked_context(forwarded["modifiedArgs"], raw)
        for text in ("Current task check\nSee the guide.", "End of project instructions.",
                     'Current task check\n{"task":"design"}', "Delegated assignment."):
            quoted = header + signed + "Check the heading.\nReview subject\n" + text
            forwarded = call("task", toolArgs=dict(args, prompt=quoted))
            checked_context(forwarded["modifiedArgs"], quoted)
        # Task IDs inside the review subject do not select the reviewer.
        candidate = """def valid(packet, expected):
    return (isinstance(packet, dict) and packet.get("task") == expected
            and isinstance(packet.get("role"), str) and bool(packet["role"].strip())
            and isinstance(packet.get("methods"), dict) and bool(packet["methods"]))"""
        base = {"task": "implementation", "role": "implementation", "methods": {"check": {}}}
        cases = [dict(base, task="design"), dict(base, role="  "), dict(base, methods={})]
        body = ("Accept a dict with matching task, a nonblank role and a nonempty methods dict. "
                "Ignore other fields.\nReview subject\n" + candidate +
                "\nCheck these packets against expected 'implementation'.\n" + json.dumps(cases))
        brief = header + signed + body
        # A correct implementation cannot supply a missing requirement.
        for declaration in ("", "{}\n", '{"required_signature":"  "}\n',
                            '{"required_signature":false}\n', '{"required_signature":null,"other":1}\n',
                            '{"required_signature":null,"required_signature":"valid"}\n'):
            with self.subTest(declaration=declaration):
                invalid = dict(args, prompt=header + declaration + body)
                denied = call("task", toolArgs=invalid)
                self.assertEqual(denied["permissionDecision"], "deny")
                self.assertIn("required_signature", denied["permissionDecisionReason"])
                self.assertNotIn("def valid", denied["permissionDecisionReason"])
        # A heading inside the subject cannot supply missing criteria.
        nested = "Review subject\nThe guide says\nReview subject\nUse the template."
        for incomplete in (header + unsigned + nested,
                           header + body + "\n" + signed, header + signed + "No subject.",
                           header + signed + "Criteria\nReview subject\n "):
            self.assertEqual(call("task", toolArgs=dict(args, prompt=incomplete))["permissionDecision"], "deny")
        guide = header + unsigned + "Check the guide.\n" + nested
        checked_context(call("task", toolArgs=dict(args, prompt=guide))["modifiedArgs"], guide)
        signature = "valid(\r\n    packet,\r\n    expected\r\n)"
        multiline = (header.replace("\n", "\r\n") + json.dumps({"required_signature": signature}) + "\n" +
                     body.replace("valid(packet, expected)", signature, 1))
        sent = call("task", toolArgs=dict(args, prompt=brief))["modifiedArgs"]
        packet = checked_context(sent, brief)
        for original in (multiline, multiline.replace("\r\n", "\r\n\r\n", 1), brief.replace("\n", "\n\n", 1)):
            sent = call("task", toolArgs=dict(args, prompt=original))["modifiedArgs"]
            self.assertEqual(checked_context(sent, original), packet)
        invalid = brief.replace("\n", "\nPreamble\n", 1)
        self.assertEqual(call("task", toolArgs=dict(args, prompt=invalid))["permissionDecision"], "deny")
        data = packet.split("Current task check\n", 1)[1]
        reviewer, end = json.JSONDecoder().raw_decode(data)
        self.assertEqual((reviewer["task"], reviewer["role"]), ("independent-review", "critical-reviewer"))
        self.assertEqual(reviewer["profile_path"], ".ai4x/agent/critical-reviewer/ROLE.md")
        self.assertTrue(data[end:].startswith("\n\nEnd of project instructions."))
        invalid = brief.replace("ai4x independent-review", "ai4x 161", 1)
        self.assertEqual(call("task", toolArgs=dict(args, prompt=invalid))["permissionDecision"], "deny")
        # A renamed function can reach a reviewer unchanged and still fail the contract.
        candidate = "def validate(packet, expected):\n    return False"
        review = dict(args, prompt=header + signed + criteria + "\nReview subject\n" + candidate)
        received = call("task", toolArgs=review)["modifiedArgs"]
        context = checked_context(received, review["prompt"])
        # Equivalent Markdown destinations must not change the transfer contract.
        profile = repo / ".ai4x/agent/critical-reviewer/ROLE.md"
        original_profile = profile.read_text()
        link = "](cap/contradiction-detection.md)"
        self.assertIn(link, original_profile)
        variants = ("./cap/", "cap/./", "../critical-reviewer/cap/")
        for prefix in variants:
            with self.subTest(link=prefix):
                alternate = f"]({prefix}contradiction-detection.md)"
                profile.write_text(original_profile.replace(link, alternate))
                changed = call("task", toolArgs=review)["modifiedArgs"]
                self.assertEqual(checked_context(changed, review["prompt"]), context.replace(link, alternate))
        source = repo / ".ai4x/agent/critical-reviewer/cap/contradiction-detection.meta.json"
        saved = source.read_bytes()
        source.write_bytes(b"{}")
        with self.subTest(link="broken metadata"):
            self.assertEqual(call("task", toolArgs=review).get("permissionDecision"), "deny")
        source.write_bytes(saved)
        # A profile can still require a method after its pin was deleted.
        manifest = profile.with_name("cap.compose.json")
        original_manifest = manifest.read_bytes()
        incomplete = json.loads(original_manifest)
        del incomplete["capabilities"]["contradiction-detection"]
        manifest.write_text(json.dumps(incomplete))
        for prefix in variants:
            with self.subTest(missing_selection=prefix):
                reference = original_profile.replace(link, "][check]")
                profile.write_text(reference + f"\n[check]: <{prefix}contradiction-detection.md#purpose>\n")
                self.assertEqual(call("task", toolArgs=review).get("permissionDecision"), "deny")
        manifest.write_bytes(original_manifest)
        profile.write_text(original_profile)
        rules.unlink()
        with self.subTest(criteria="missing"):
            self.assertEqual(call("task", toolArgs=review).get("permissionDecision"), "deny")
        self.assertIn("modifiedArgs", call("task"))
        rules.write_text(guidance)
        requirements = repo / ".ai4x/agent/requirements/ROLE.md"
        original = requirements.read_text()
        requirements.write_text(original.replace("](../../", "](./../../"))
        brief = dict(args, prompt="ai4x refinement\nRefine an idea.")
        prompt = checked_context(call("task", toolArgs=brief)["modifiedArgs"], brief["prompt"])
        for path in ("coordination/work-management.md", "governance/quality/requirements.md"):
            with self.subTest(requirements=path):
                self.assertIn((repo / ".ai4x" / path).read_text(), prompt)
        requirements.write_text(original)
        rules.write_text(guidance + "\nProject task check at worker start for design.\n")
        self.assertEqual(call("task", toolArgs=review).get("permissionDecision"), "deny")
        # Bound the entire child context, excluding the caller's separate brief.
        transfer = call("subagentStart", agentName="ai4x-independent-review")
        self.assertTrue(transfer["additionalContext"].startswith("STOP"))
        rules.write_text(guidance)
        transfer = call("subagentStart", agentName="ai4x-independent-review")
        padding = 32768 - len(transfer["additionalContext"].encode("utf-8"))
        self.assertGreaterEqual(padding, 2)
        rules.write_text(guidance + "ü" + "x" * (padding - 2))
        self.assertIn("modifiedArgs", call("task", toolArgs=review))
        self.assertEqual(len(call("subagentStart", agentName="ai4x-independent-review")
                             ["additionalContext"].encode()), 32768)
        with rules.open("a") as out:
            out.write("x")
        self.assertEqual(call("task", toolArgs=review)["permissionDecision"], "deny")
        rules.write_text(guidance)

    def test_agent_guidance_is_self_contained(self):
        repo = self.fresh("guidance")
        self.created(repo, ".", cwd=repo)
        memory = repo / ".ai4x"
        for path in ["state.json", "work.md", "requirements.md", "binding", "local", "generated",
                     "intent", "assurance", "record", "context/architecture.md"]:
            self.assertFalse((memory / path).exists(), path)
        for path in ["TEAM.md", "team.json", "context/project.md", "coordination/work-management.md",
                     "coordination/collaboration.md", "governance/quality/agentic-artifacts.md",
                     "governance/quality/requirements.md", "operation/delivery.md"]:
            self.assertEqual((memory / path).read_bytes(), (ROOT / ".ai4x" / path).read_bytes(), path)
        for document in memory.rglob("*.md"):
            if document.name == "attribution.md":
                continue
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text()):
                path, _, anchor = link.partition("#")
                target = (document.parent / path).resolve() if path else document
                if target == repo / "README.md":
                    continue
                self.assertTrue(target.is_relative_to(memory) and target.is_file(), (document, link))
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                    self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings], link)
        for source, links in {
            "BEHAVIOR.md": ("coordination/work-management.md", "operation/delivery.md"),
            "CONTEXT.md": ("context/project.md", "governance/work-authority.md"),
            "TEAM.md": ("coordination/collaboration.md", "governance/quality/agentic-artifacts.md"),
            "agent/ai-strategy/ROLE.md": ("../../governance/quality/agentic-artifacts.md",),
            "agent/requirements/ROLE.md": ("../../coordination/work-management.md#refinement",
                                           "../../governance/quality/requirements.md"),
        }.items():
            for link in links:
                self.assertIn("](" + link, (memory / source).read_text(), source)

    def test_local_requirement_rules_follow_the_corpus(self):
        path = "governance/quality/requirements.md"
        source = (ROOT / "src/res/corpus" / path).read_text()
        self.assertEqual((ROOT / ".ai4x" / path).read_text(), source.replace("Draft for review.\n\n", "", 1))

    def test_ambiguous_team_cannot_be_published(self):
        project = runpy.run_path(str(ROOT / "src/lib/project/assemble.py"))["project"]
        path = ".ai4x/team.json"
        team = json.loads((ROOT / path).read_text())
        # Exercise the serialized input. A plain JSON decoder silently keeps
        # only the last occurrence, hiding a second route for the same task.
        assignments = json.dumps(team["assignments"])
        task = next(iter(team["assignments"]))
        duplicate = '{"' + task + '": "testing", ' + assignments[1:]
        cases = {
            "wrong adviser": json.dumps(dict(team, primary="testing")),
            "unknown default": json.dumps(dict(team, default="absent")),
            "wrong executor": json.dumps(dict(team, remote_mutation_executor="implementation")),
            "extra route": json.dumps(dict(team, assignments={"Extra": "testing", **team["assignments"]})),
            "self review": json.dumps(dict(team, review_independence=False)),
            "missing triggers": json.dumps({k: v for k, v in team.items() if k != "coauthor"}),
            "invalid triggers": json.dumps(dict(team, independent_review=[None])),
            "ambiguous task": json.dumps(dict(team, assignments={
                name: dict(rule, deliverable="  " + team["assignments"][task]["deliverable"].upper())
                if name == "test-cases" else rule for name, rule in team["assignments"].items()})),
            "unknown entry method": json.dumps(team).replace("interface-contract-first", "unknown"),
            "invalid role": json.dumps(team).replace('"role": "testing"', '"role": "implementation"'),
            "blank task": json.dumps(dict(team, assignments={" ": "testing", **team["assignments"]})),
            "conflicting task": json.dumps(team).replace(assignments, duplicate),
        }
        for case, body in cases.items():
            with self.subTest(case=case), self.assertRaises(ValueError):
                project(lambda name: body if name == path else (ROOT / name).read_text())

        empty = ".ai4x/agent/testing/cap.compose.json"
        with self.assertRaises(ValueError):
            project(lambda name: '{"capabilities": {}}' if name == empty else (ROOT / name).read_text())

        selection = ".ai4x/agent/critical-reviewer/cap.compose.json"
        incomplete = json.loads((ROOT / selection).read_text())
        del incomplete["capabilities"]["contradiction-detection"]
        with self.assertRaisesRegex(ValueError, "contradiction-detection"):
            project(lambda name: json.dumps(incomplete) if name == selection else (ROOT / name).read_text())

    def status(self, repo, error=None, args=()):
        before = snapshot(repo)
        # No ai4x, Git or third-party packages on the reader's search path.
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-S", ".ai4x/utl/status.py", *args],
            cwd=repo, env=self.env | {"PATH": ""}, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(snapshot(repo), before)
        if error is not None:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn("private-marker", result.stderr)
            return
        self.assertEqual((result.returncode, result.stderr), (0, ""), result.stderr)
        return json.loads(result.stdout)

    def test_preparation_and_tasks_require_ordered_startup_without_handoff(self):
        generated = self.fresh("prepare")
        self.created(generated, ".", cwd=generated)
        (generated / HANDOFF).unlink()
        own = self.fresh("self-prepare")
        # Use the repository entry with its real rules, without GitHub or local state.
        team = json.loads((ROOT / ".ai4x/team.json").read_text())
        primary = ".ai4x/" + team["roles"][team["primary"]]
        prefix = [".ai4x/BEHAVIOR.md", ".ai4x/CONTEXT.md", ".ai4x/TEAM.md",
                  ".ai4x/team.json", primary]
        for name in [*prefix[:-1], "src/lib/project/status.py"]:
            (own / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, own / name)
        shutil.copytree(ROOT / ".ai4x/agent", own / ".ai4x/agent")
        for root, script in [(own, "src/lib/project/status.py"),
                             (generated, ".ai4x/utl/status.py")]:
            with self.subTest(script=script):
                # Include the direct task path even if the host omitted preparation.
                task = ("--task", "test-cases")
                prepare = ("--prepare",)
                startup = root / prefix[1]
                saved = startup.read_text()
                startup.unlink()
                for args in (task, prepare):
                    self.observe_reader(root, script, args, prefix[:1], 1)
                startup.write_text(saved)
                result = self.observe_reader(root, script, prepare, prefix)
                self.assertEqual(result["assignments"], team["assignments"])
                # The default selects the primary agent, never a specialist task.
                self.assertEqual(result["policy"]["default"], "primary agent")
                self.assertNotIn("default", result["assignments"])
                self.assertIn("without `--task`", result["startup"][2]["text"])
                self.observe_reader(root, script, ("--task", "default"), prefix, 1)
                self.assertEqual(result["profile"], (root / primary).read_text())
                self.assertEqual(result["profile_path"], primary)
                self.assertEqual(result["startup"], [
                    {"path": p, "text": (root / p).read_text()} for p in prefix[:3]])
                self.assertNotIn("handoff", result)
                self.assertNotIn("methods", result)
                # Revalidate on every call, even after a successful preparation.
                for i, name in enumerate(prefix):
                    path = root / name
                    original = path.read_bytes()
                    path.write_text("# Wrong\\nInvalid" if name == primary else " ")
                    for args in (task, prepare):
                        self.observe_reader(root, script, args, prefix[:i+1], 1)
                    path.write_bytes(original)
                role = ".ai4x/agent/testing/"
                reads = [*prefix, role + "ROLE.md", role + "cap.compose.json"]
                for method in ("interface-contract-first", "domain-modeling-rigor",
                               "deterministic-reasoning", "abstraction-boundary-discipline"):
                    reads.extend([role + "cap/" + method + ext for ext in (".md", ".meta.json")])
                checked = self.observe_reader(root, script, task, reads)
                self.assertEqual(checked["role"], "testing")
                self.assertEqual(checked["policy"], result["policy"])
                self.assertFalse({"startup", "handoff", "assignments"} & checked.keys())

                # A local handoff supplies the exact reply only for status discovery.
                saved_work = {"state": "handoff", "next_decision": "Keep ‘Ä’ or ‘A’?",
                              "current_goal": "Import contacts.", "last_result": "CSV chosen."}
                (root / HANDOFF).parent.mkdir(exist_ok=True)
                (root / HANDOFF).write_text(json.dumps(saved_work))
                local = json.loads((root / ".ai4x/team.json").read_text())
                other = [".ai4x/" + path for key, path in local["roles"].items() if key != local["primary"]]
                status = self.observe_reader(root, script, (), [*prefix, *other, HANDOFF])
                self.assertEqual(status["handoff"], saved_work)
                self.assertEqual(status["reply_verbatim"], "CSV chosen.\nImport contacts.\nKeep ‘Ä’ or ‘A’?")
                for flags, files in ((prepare, prefix), (task, reads)):
                    self.assertNotIn("reply_verbatim", self.observe_reader(root, script, flags, files))

    def observe_reader(self, root, script, args, expected, code=0):
        """Check actual open calls and the all-or-nothing CLI contract."""
        probe = """
import runpy, sys
def observe(event, args):
    if event == 'open' and str(args[0]).startswith('.ai4x/'):
        print(args[0], file=sys.stderr)
sys.addaudithook(observe)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-S", "-c", probe, script, *args], cwd=root,
            env=self.env | {"PATH": ""}, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        opened = [p for p in result.stderr.splitlines() if p.startswith(".ai4x/")]
        self.assertEqual(opened, ([script] if script.startswith(".ai4x/") else []) + expected)
        if code:
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            return
        return json.loads(result.stdout)

    def test_one_call_reads_the_current_instructions_in_order(self):
        repo = self.fresh("sequence")
        self.created(repo, ".", cwd=repo)
        command = "python3 -I -B -S .ai4x/utl/status.py"
        startup = [".ai4x/" + name for name in ("BEHAVIOR.md", "CONTEXT.md", "TEAM.md")]
        for entry in host_instructions(repo):
            self.assertEqual(entry.count(command), 1)
            self.assertEqual(entry.count("If a required file is missing, empty or unreadable, stop"), 1)
            self.assertLess(entry.index(command), entry.index(startup[0]))
            for path in startup:
                self.assertEqual(entry.count(path), 1)
            self.assertEqual(sorted(startup, key=entry.index), startup)

        def observe(expected, code):
            self.observe_reader(repo, ".ai4x/utl/status.py", (), expected, code)

        # An adaptation made after generation must be part of the one response.
        context = repo / startup[1]
        context.write_text(context.read_text() + "\nLocal context marker.\n")
        packet = self.status(repo)
        self.assertEqual(packet["startup"], [
            {"path": path, "text": (repo / path).read_text()} for path in startup
        ])
        self.assertEqual(packet["profile_path"], ".ai4x/agent/principal-adviser/ROLE.md")
        self.assertEqual(packet["profile"], (repo / packet["profile_path"]).read_text())
        team = ".ai4x/team.json"
        profiles = [".ai4x/" + p for p in json.loads((repo / team).read_text())["roles"].values()]
        observe([*startup, team, *profiles, HANDOFF], 0)
        (repo / profiles[-1]).unlink()
        observe([*startup, team, *profiles[:-1]], 1)
        for index, path in reversed(list(enumerate(startup))):
            (repo / path).write_text(" ")
            self.status(repo, path)
            observe(startup[:index + 1], 1)

    def test_status_checks_actual_profiles_before_handoff(self):
        repo = self.fresh("status")
        self.created(repo, ".", cwd=repo)
        memory = repo / ".ai4x"
        initial = self.status(repo)
        self.assertEqual(initial["handoff"], {"state": "not_started"})
        self.assertNotIn("reply_verbatim", initial)
        team = memory / "team.json"
        original = team.read_text()
        routes = json.loads(original)
        (repo / HANDOFF).write_text("private-marker")  # Team errors must take precedence.
        for path in routes["roles"].values():
            profile = memory / path
            saved = profile.read_bytes()
            profile.unlink()
            self.status(repo, path)
            profile.write_bytes(saved)
        role = memory / routes["roles"]["testing"]
        saved = role.read_bytes()
        for bad in (b"", b"  \n", b"\xff", b"\x00", b"# Architecture\n\nWrong role."):
            role.write_bytes(bad)
            self.status(repo, "testing/ROLE.md")
        role.unlink()
        role.symlink_to(memory / routes["roles"]["architecture"])
        self.status(repo, "testing/ROLE.md")
        role.unlink()
        role.write_bytes(saved)
        for value in (json.dumps(dict(routes, coauthor=[])),
                      json.dumps(dict(routes, independent_review="wrong")),
                      original.replace("agent/testing/", "agent/architecture/"),
                      original.replace("agent/testing/", "../outside/"),
                      original.replace('"testing":', '"testing": "x", "testing":'),
                      "[]", '{"roles":null}', '{"primary":false}', "{}"):
            team.write_text(value)
            self.status(repo, "team.json")
        team.write_text(original)
        self.status(repo, "handoff.json")

    def test_status_rejects_bad_handoffs_and_reads_only_local_binding(self):
        repo = self.fresh("binding")
        self.created(repo, ".", cwd=repo)
        handoff = repo / HANDOFF
        handoff.unlink()
        self.status(repo, "handoff.json")
        for value in ('{"state":"not_started","state":"not_started"}',
                      '{"state":"not_started","extra":1}', '{"state":"handoff"}',
                      '{"state":"handoff","last_result":"x","current_goal":" ","next_decision":"y"}',
                      '{"state":"unknown"}', '[]', '{}', 'null', 'true', 'invalid'):
            handoff.write_text(value)
            self.status(repo, "handoff.json")
        folder = repo / ".ai4x/binding"
        folder.mkdir()
        binding = folder / "example.json"
        for path in ("../binding/sub/file.json", "../binding/../file.json", "/tmp/file.json",
                     "../binding/example.json"):
            handoff.write_text(json.dumps({"state": "external", "binding": path}))
            self.status(repo, "binding")
        binding.symlink_to(repo / ".ai4x/team.json")
        self.status(repo, "binding")
        binding.unlink()
        for value in ('{"system":"A","extra":NaN}', '{"system":"A","system":"B"}', '{"system":""}', '{}'):
            binding.write_text(value)
            self.status(repo, "binding")
        binding.write_text('{"system":"Example Tracker","credential":"private-marker"}')
        result = self.status(repo)
        self.assertEqual(result["handoff"], {"state": "external", "system": "Example Tracker"})
        self.assertNotIn("reply_verbatim", result)
        self.assertNotIn("private-marker", str(result))
        self.assertIn("no tool can read that system", (repo / ".ai4x/BEHAVIOR.md").read_text())
        folder.rename(repo / "moved")
        folder.symlink_to(repo / "moved")
        self.status(repo, "binding")

    def test_own_and_generated_tasks_share_profile_origins_and_methods(self):
        repo = self.fresh("same-team")
        self.created(repo, ".", cwd=repo)
        team = json.loads((ROOT / ".ai4x/team.json").read_text())
        for task, rule in team["assignments"].items():
            with self.subTest(task=task):
                own = subprocess.check_output(
                    [sys.executable, "-I", "-B", "-S", "src/lib/project/status.py", "--task", task],
                    cwd=ROOT, env=self.env | {"PATH": ""}, stdin=subprocess.DEVNULL,
                    text=True, timeout=5,
                )
                generated = self.status(repo, args=("--task", task))
                self.assertEqual(json.loads(own), generated)
                profile = Path(".ai4x") / team["roles"][rule["role"]]
                self.assertEqual(generated["profile_path"], profile.as_posix())
                for root in (ROOT, repo):
                    source = root / generated["profile_path"]
                    self.assertEqual(source.read_text(), generated["profile"])
                    for link in re.findall(r"\]\((cap/[^)]+\.md)\)", generated["profile"]):
                        contract = source.parent / link
                        self.assertTrue(contract.is_file(), link)
                        self.assertTrue(contract.with_suffix(".meta.json").is_file(), link)

    def test_required_methods_arrive_without_supplementary_host_reads(self):
        repo = self.fresh("required-methods")
        self.created(repo, ".", cwd=repo)
        expected = {
            "ai-suitability": ("model-selection-and-boundary-fit", "strategic-fit"),
            "capability-assessment": ("comparison-dimension-discipline", "fact-interpretation-separation"),
            "independent-review": ("contradiction-detection", "fact-interpretation-separation"),
        }
        for task, (method, dependency) in expected.items():
            with self.subTest(task=task):
                result = self.status(repo, args=("--task", task))
                methods = list(result["methods"])
                self.assertEqual(self.status(repo, args=("--prepare",))["assignments"][task]["required_methods"],
                                 [method])
                self.assertIn(method, methods)
                self.assertLess(methods.index(dependency), methods.index(method))
                self.assertNotIn("haskell-contract-verification", methods)

        # Dependencies shared by the entry and an additional method are visited once.
        # Check cross-branch conflicts and cycles before returning either branch.
        cap = repo / ".ai4x/agent/ai-strategy/cap"
        metadata = cap / "kpi-system.meta.json"
        original = json.loads(metadata.read_text())
        for change in ({"conflicts": ["ai-use-case-framing"]},
                       {"requires": ["model-selection-and-boundary-fit"]}):
            with self.subTest(change=change):
                metadata.write_text(json.dumps({**original, **change}))
                self.status(repo, "conflict" if "conflicts" in change else "cyclic",
                            args=("--task", "ai-suitability"))
        metadata.write_text(json.dumps(original))

        # A broken prerequisite only affects the selected assignment.
        source = repo / ".ai4x/agent/capability-governance/cap/fact-interpretation-separation.md"
        source.unlink()
        self.status(repo, source.name, args=("--task", "capability-assessment"))
        self.status(repo, args=("--prepare",))
        self.status(repo, args=("--task", "test-cases"))

    def test_required_method_ids_are_bounded_by_the_assignment(self):
        repo = self.fresh("bounded-methods")
        self.created(repo, ".", cwd=repo)
        path = repo / ".ai4x/team.json"
        team = json.loads(path.read_text())
        task = team["assignments"]["test-cases"]
        for bad in (None, [], "abc", [""], [1], ["../outside"], ["a", "a"], [task["method"]]):
            with self.subTest(bad=bad):
                task["required_methods"] = bad
                path.write_text(json.dumps(team))
                self.status(repo, "team.json", args=("--prepare",))
        task["required_methods"] = ["unselected"]
        path.write_text(json.dumps(team))
        self.status(repo, args=("--prepare",))
        self.status(repo, "unselected", args=("--task", "test-cases"))

    def test_assignment_activates_selected_role_only(self):
        repo = self.fresh("activation")
        self.created(repo, ".", cwd=repo)
        memory = repo / ".ai4x"
        team_file = memory / "team.json"
        team = json.loads(team_file.read_text())
        team["coauthor"].append("local second contributor for transfers")
        team_file.write_text(json.dumps(team))
        packet = self.status(repo)
        policy = {k: team[k] for k in ("default", "coauthor", "independent_review",
                                      "review_independence", "remote_mutation_executor")}
        self.assertEqual(packet["policy"], policy)
        self.assertNotIn("methods", packet)
        team["independent_review"] = [*team["independent_review"], "check an adjusted import"]
        policy["independent_review"] = team["independent_review"]
        team_file.write_text(json.dumps(team))
        # New tasks must work independently of the current handoff.
        (repo / HANDOFF).unlink()
        expected = {
            "test-cases": ("testing", "interface-contract-first"),
            "refinement": ("requirements", "ambiguity-detection"),
            "ai-suitability": ("ai-strategy", "ai-use-case-framing"),
            "design": ("architecture", "architecture-decision-rigor"),
            "capability-assessment": ("capability-governance", "overlap-detection"),
            "independent-review": ("critical-reviewer", "critical-peer-discipline"),
            "implementation": ("implementation", "interface-contract-first"),
        }
        for task, (role, method) in expected.items():
            with self.subTest(task=task):
                result = self.status(repo, args=("--task", task))
                self.assertEqual((result["task"], result["role"]), (task, role))
                self.assertNotIn("handoff", result)
                self.assertEqual(result["policy"], policy)
                base = memory / "agent" / role
                self.assertEqual(result["profile"], (base / "ROLE.md").read_text())
                methods = result["methods"]
                self.assertIn(method, methods)
                for name, pair in methods.items():
                    source = base / "cap" / name
                    self.assertEqual(pair["text"], source.with_suffix(".md").read_text())
                    meta = json.loads(source.with_suffix(".meta.json").read_text())
                    self.assertEqual(pair["metadata"], meta)
                    self.assertLessEqual(set(meta["requires"]), methods.keys())
        self.assertEqual(set(packet["assignments"]), expected.keys())
        for args in [("--prepare", "extra"), ("--task",), ("--task", "../../outside"), ("--task", "unknown"),
                     ("--task", "test-cases", "extra"), ("--other", "test-cases")]:
            self.status(repo, "task", args=args)

    def test_assignment_stops_on_invalid_or_incomplete_sources(self):
        repo = self.fresh("invalid-activation")
        self.created(repo, ".", cwd=repo)
        memory = repo / ".ai4x"
        base = memory / "agent/testing"
        args = ("--task", "test-cases")
        leaf = base / "cap/deterministic-reasoning.meta.json"
        original = json.loads(leaf.read_text())
        for patch in ({"requires": ["interface-contract-first"]},
                      {"requires": ["deterministic-reasoning"]},
                      {"conflicts": ["interface-contract-first"]},
                      {"conflicts": "other"}, {"do_not_use_when": False},
                      {"requires": ["../outside"]}, {"requires": ["unknown"]},
                      {"requires": [1]}, {"requires": "unexpected"},
                      {"version": "0.0.0"}, {"id": "other"}):
            with self.subTest(patch=patch):
                leaf.write_text(json.dumps({**original, **patch}))
                self.status(repo, "deterministic-reasoning", args=args)
        leaf.write_text('{"id":"other",' + json.dumps(original)[1:])
        self.status(repo, leaf.name, args=args)
        leaf.unlink()
        leaf.symlink_to(memory / "agent/implementation/cap" / leaf.name)
        self.status(repo, leaf.name, args=args)
        leaf.unlink()
        leaf.write_text(json.dumps(original))
        (base / "cap/deterministic-reasoning.md").write_text(" ")
        self.status(repo, "deterministic-reasoning.md", args=args)
        self.assertEqual(self.status(repo, args=("--task", "refinement"))["role"], "requirements")

    def test_copilot_can_identify_the_shared_entry_and_invoke_its_task_check(self):
        repo = self.fresh("copilot-entry")
        self.created(repo, ".", cwd=repo)
        for project in (ROOT, repo):
            with self.subTest(project=project):
                # The host may supply the instructions without a file label.
                # Refer to the actual heading without duplicating the command.
                entry = (project / "AGENTS.md").read_text()
                supplement = (project / ".github/copilot-instructions.md").read_text()
                self.assertIn(f"`{entry.splitlines()[0]}`", supplement)
                self.assertIn("stop without a tool call", supplement)
                self.assertIn("permitted command tool", supplement)
                self.assertIn("When delegating, wait for the assignment's own successful task check", supplement)
                self.assertIn("line 1 is `ai4x independent-review` and line 2 is `Original requirements`", supplement)
                self.assertIn("real newline", supplement)
                self.assertIn("verbatim from the original request into `required_signature`", supplement)
                self.assertIn("JSON null only if no signature was requested", supplement)
                self.assertIn("Use completed calls as evidence", supplement)
                self.assertIn("Never infer authorship from the requester", supplement)
                self.assertIn("withhold the draft and any verdict", supplement)
                self.assertIn("Wait for the worker", supplement)
                self.assertIn("task check", supplement)
                self.assertIn("including follow-ups", supplement)
                self.assertNotIn("status.py", supplement)
                self.assertEqual("--prepare" in entry, project != ROOT)
                self.assertIn("including routine", entry)
                self.assertIn("including routine", supplement)
                self.assertIn("Wait", entry)
                self.assertNotIn("`view`", supplement)
                self.assertNotIn("one at a time", entry + supplement)
                self.assertNotIn("@", supplement)

    def test_blocked_work_does_not_exempt_specialist_results(self):
        repo = self.fresh("blocked-work")
        self.created(repo, ".", cwd=repo)
        # One decision in the startup rules. Checking the delivered text is
        # separate from observing how each client acts on a follow-up.
        team = (ROOT / ".ai4x/TEAM.md").read_text()
        self.assertIn("## Blocked work", team)
        rule = team.split("## Blocked work", 1)[1].split("\n## ", 1)[0]
        self.assertIn("current session", rule)
        self.assertIn("no specialist result", rule)
        self.assertIn("own assessment", rule)
        self.assertIn("--task refinement", rule)
        self.assertIn("Withhold drafts from the PO", rule)
        self.assertIn("timeout", rule)
        self.assertIn("fresh task check", rule)
        packet = self.status(repo)
        self.assertEqual(packet["startup"][2]["text"], team)
        self.assertIn("TEAM.md#blocked-work", (ROOT / ".ai4x/CONTEXT.md").read_text())
        self.assertIn("TEAM.md#blocked-work", packet["startup"][0]["text"])
        for entry in host_instructions(repo):
            self.assertIn("`Blocked work`", entry)
            self.assertNotIn("task check before responding", entry)

        # A failed check is still a failure. A different, direct assignment
        # should still work, and recovery must read the current source.
        path = repo / ".ai4x/agent/critical-reviewer/cap/deterministic-reasoning.meta.json"
        saved = path.read_bytes()
        path.unlink()
        self.assertEqual(self.status(repo), packet)
        review = ("--task", "independent-review")
        self.status(repo, path.name, args=review)
        direct = self.status(repo, args=("--task", "test-cases"))
        self.assertEqual(direct["role"], "testing")
        self.assertIn("deterministic-reasoning", direct["methods"])
        path.write_bytes(saved)
        self.assertEqual(self.status(repo, args=review)["role"], "critical-reviewer")

    def test_follow_up_needs_role_sources_beyond_the_status_packet(self):
        repo = self.fresh("follow-up")
        self.created(repo, ".", cwd=repo)
        memory = repo / ".ai4x"
        (repo / HANDOFF).write_text(json.dumps({
            "state": "handoff", "last_result": "CSV chosen.",
            "current_goal": "Import contacts.", "next_decision": "Skip or update?",
        }))
        # Check what the clients receive. Actual role use needs a two-turn host test.
        for entry in host_instructions(repo):
            assignments = entry.split("## Assignments", 1)[1]
            self.assertIn("including a follow-up after a status reply", assignments)
            self.assertIn("`--prepare`", assignments)
            self.assertIn("requested deliverable", assignments)
            self.assertIn("`--task <id>`", assignments)
        packet = self.status(repo)
        behavior = packet["startup"][0]["text"].split("## Assignments", 1)[1]
        self.assertIn("each prerequisite", behavior)
        self.assertIn("stop before answering", behavior)

        # A missing indirect prerequisite must be detected during the assignment.
        # It cannot prevent an otherwise valid greeting or be supplied by that greeting.
        routes = json.loads((memory / "team.json").read_text())
        profile = memory / routes["roles"]["testing"]
        profile.write_text(profile.read_text() + "\nLocal testing instruction.\n")
        self.assertEqual(self.status(repo), packet)
        args = ("--task", "test-cases")
        result = self.status(repo, args=args)
        self.assertIn("Local testing instruction.", result["profile"])
        self.assertIn("count per key", result["profile"])
        self.assertEqual(set(result["methods"]), {"interface-contract-first", "domain-modeling-rigor",
                                                 "deterministic-reasoning", "abstraction-boundary-discipline"})
        cap = profile.parent / "cap"
        parent = json.loads((cap / "domain-modeling-rigor.meta.json").read_text())
        self.assertIn("deterministic-reasoning", parent["requires"])
        (cap / "deterministic-reasoning.meta.json").unlink()
        self.assertEqual(self.status(repo), packet)
        self.status(repo, "deterministic-reasoning.meta.json", args=args)

    def test_both_entries_share_one_local_role_and_handoff(self):
        repo = self.fresh("switch")
        self.created(repo, ".", cwd=repo)
        self.git(repo, "add", ".")
        self.commit(repo, "Unrelated message")
        memory = repo / ".ai4x"
        team = json.loads((memory / "team.json").read_text())
        role = memory / team["roles"]["testing"]
        role.write_text(role.read_text() + "\nUse the project test label River-483.\n")
        current = {"state": "handoff", "last_result": "CSV chosen.",
                   "current_goal": "Import contacts.", "next_decision": "Skip or update duplicates?"}
        (repo / HANDOFF).write_text(json.dumps(current))

        def check_routes(root):
            # Check the shipped links and data. Client behaviour requires live sessions.
            for facade in host_instructions(root):
                self.assertIn(".ai4x/BEHAVIOR.md", facade)
                self.assertIn(".ai4x/TEAM.md", facade)
                self.assertNotIn("River-483", facade)
                self.assertIn("--prepare", facade)
                self.assertIn("--task <id>", facade)
                self.assertNotIn("agent/testing/", facade)
            local = root / ".ai4x"
            self.assertIn("](coordination/handoff.json)", (local / "BEHAVIOR.md").read_text())
            self.assertEqual(json.loads((root / HANDOFF).read_text()), current)
            status = self.status(root)
            self.assertEqual(status["handoff"], current)
            self.assertEqual(status["reply_verbatim"], "CSV chosen.\nImport contacts.\nSkip or update duplicates?")
            self.assertIn("](team.json)", (local / "TEAM.md").read_text())
            routes = json.loads((local / "team.json").read_text())
            self.assertEqual(routes["assignments"]["test-cases"]["role"], "testing")
            self.assertIn("River-483", self.status(root, args=("--task", "test-cases"))["profile"])

        self.assertNotEqual(json.loads(self.git(repo, "show", "HEAD:" + HANDOFF)), current)
        check_routes(repo)
        self.git(repo, "add", HANDOFF, str(role.relative_to(repo)))
        self.commit(repo, "Pause")
        check_routes(repo)
        check_routes(self.clean_copy(repo, "transferred"))

    def test_role_projection_preserves_every_instruction(self):
        project = runpy.run_path(str(ROOT / "src/lib/project/assemble.py"))["project"]
        reviewer = ".ai4x/agent/critical-reviewer/ROLE.md"
        adviser = ".ai4x/agent/principal-adviser/ROLE.md"
        for target, body in [(reviewer, "# Critical reviewer\n\nCheck the first case.\nThe reviewer retains a [pre-squash note](test).\n"
                                        "Check the last case.\n"),
                             (adviser, "# Principal adviser\n\nAdvise concisely in the project language.\n"),
                             (".ai4x/TEAM.md", "Use the selected team.\n"),
                             (".ai4x/governance/quality/agentic-artifacts.md", "Check neighboring routes.\n")]:
            with self.subTest(target=target):
                result = project(lambda path: body if path == target else (ROOT / path).read_text())
                self.assertEqual(result[target], body)

    def test_source_reference_is_not_a_project_identity(self):
        check = runpy.run_path(str(ROOT / "src/lib/project/assemble.py"))["check_identity"]
        citation = {"url": "https://github.com/normenmueller/o2i"}
        check("test.meta.json", json.dumps({"sources": [citation]}))
        for extra in ({"owner": "anyone"}, {"requires": ["nemron"]}, {"source_scope": "gertrud-ai4x"}):
            with self.assertRaises(ValueError):
                check("test.meta.json", json.dumps({"sources": [citation], **extra}))
        with self.assertRaises(ValueError):
            check("ROLE.md", "Delegate to normenmueller")

    def test_team_matches_selected_release(self):
        repo = self.fresh("team")
        self.created(repo, ".", cwd=repo)
        for role in json.loads((repo / ".ai4x/team.json").read_text())["roles"].values():
            path = Path(".ai4x") / role
            self.assertEqual((repo / path).read_bytes(), (ROOT / path).read_bytes(), path)
            self.assertNotIn("pre-squash", (repo / path).read_text())
            self.assertNotIn("concise German", (repo / path).read_text())
            manifest = path.parent / "cap.compose.json"
            selected = json.loads((ROOT / manifest).read_text())["capabilities"]
            actual = json.loads((repo / manifest).read_text())["capabilities"]
            self.assertEqual(selected.keys(), actual.keys())
            for key, pin in actual.items():
                self.assertEqual(pin["origin"], selected[key])
                for suffix in (".md", ".meta.json"):
                    file = path.parent / "cap" / (key + suffix)
                    self.assertEqual((repo / file).read_bytes(), (ROOT / file).read_bytes(), file)
                meta = json.loads((repo / file).read_text())
                self.assertNotIn("owner", meta)
                self.assertIn("sources", meta)

    def test_self_application_and_local_handoff(self):
        repo = self.fresh("ai4X")
        self.created(repo, ".", cwd=repo)
        self.assertEqual(self.git(repo, "ls-files"), "")
        self.assertEqual(self.git(repo, "rev-list", "--all"), "")
        initial = {"state": "not_started"}
        self.assertEqual(json.loads((repo / HANDOFF).read_text()), initial)
        provenance = (repo / ".ai4x/release.json").read_bytes()
        self.assertRegex(json.loads(provenance)["template"], r"^sha256:[0-9a-f]{64}$")
        (repo / "README.md").write_text("# A project of my own\n")
        self.git(repo, "add", ".")
        self.commit(repo, "Start")
        copy = self.clean_copy(repo, "first")
        memory = copy / ".ai4x"
        self.assertEqual((memory / "release.json").read_bytes(), provenance)
        self.assertEqual(json.loads((copy / HANDOFF).read_text()), initial)
        for directory in ("doc", "src", "utl"):
            self.assertTrue((copy / directory).is_dir(), directory)
        for name in (".ai4x/TEAM.md", ".ai4x/BEHAVIOR.md", ".ai4x/coordination/work-management.md"):
            self.assertTrue((copy / name).read_text().strip(), name)
        self.assertIn("**Lean governance.**", (memory / "TEAM.md").read_text())
        self.assertFalse((memory / "utl/check_ready.py").exists())
        primary = json.loads((memory / "team.json").read_text())["primary"]
        behavior = (memory / "BEHAVIOR.md").read_text()
        self.assertIn("Gertrud", behavior)
        self.assertIn(f"(agent/{primary}/ROLE.md)", behavior)
        self.assertEqual((memory / "TEAM.md").read_bytes(), (ROOT / ".ai4x/TEAM.md").read_bytes())
        for instructions in host_instructions(copy):
            self.assertIn("within that root", instructions)
            for path in (".ai4x/BEHAVIOR.md", ".ai4x/CONTEXT.md", ".ai4x/TEAM.md"):
                self.assertIn(path, instructions)
                self.assertTrue((copy / path).is_file())
        # The committed copy must resolve the operating model without the source tree.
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
        # Simulate the user's two handoffs and check what survives each transfer.
        for label, current in [("interim", dict(handoff, last_result="Outdated.")),
                               ("resume", handoff)]:
            (copy / HANDOFF).write_text(json.dumps(current))
            self.git(copy, "add", HANDOFF)
            self.commit(copy, "Pause")
            copy = self.clean_copy(copy, label)
            self.assertEqual(json.loads((copy / HANDOFF).read_text()), current)
            self.assertEqual((copy / ".ai4x/release.json").read_bytes(), provenance)
            self.assertFalse((copy / ".ai4x/state.json").exists())
            self.assertFalse((copy / ".ai4x/binding").exists())


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
