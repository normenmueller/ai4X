# Start a new project with Gertrud

**Proposed for v0.1.** Check `ai4x spawn --help` in your [installation](../INSTALL.md). The [candidate](https://github.com/normenmueller/ai4X/issues/226) supplies Gertrud and seven specialists with their working agreements. They wait for your first request.

The [ai4X concept](system-design/need-to-capability/README.md) explains how a need shapes a team. With `--bare` you start with the team that builds ai4X. See the [Operating Model](system-design/project-architecture/operating-model.md) for a contact import example that follows a decision across clients.

## Create and review the files

In a directory of your choice, create a new project called `yap`. Run each step only after the previous one succeeds.

```sh
mkdir yap
cd yap
git init
ai4x spawn --bare .
```

The required path tells ai4X exactly where it may write. The dot selects the current directory. Omitting it stops the command even inside a fresh repository. The flag `--bare` chooses the supplied team. Git itself needs an ordinary working tree.

### What your project inherits

Your team’s roles and working agreements live in `.ai4x/`, the project’s **Project Memory**. The left side shows the files tracked in the ai4X repository. The right side shows what `spawn --bare` creates in your project.

[![The new project keeps the team and shared rules. Its handoff starts at not_started, and the ai4X repository’s GitHub connection stays behind.](spawn-projection.svg)](spawn-projection.svg?raw=true)

[Open the full-size diagram](spawn-projection.svg?raw=true) · [Diagram source](../utl/documentation/render-spawn-projection.py)

All eight role profiles carry over unchanged. The adapted files in `agent/` point to local copies of the team’s capabilities. You can change your copy independently. The highlighted `handoff.json` starts with `not_started` because your project has its own goals and decisions.

### What protects your files?

Imagine you ask Gertrud to change two files. If only one is in the approved project, the team’s shared rules call for stopping the whole request before submitting either edit. If an edit is interrupted, you should hear which files changed and what is still uncertain before anyone tries again.

The generated README explains what to check under **Safety and limitations**. Your project inherits the same delivery rules we use for ai4X. It gets its own permissions and Git layout. The ai4X repository’s checkout check stays here. Your host and its settings determine which writes it can actually block. [See what happened when permission changed during an edit](system-design/project-architecture/host-adapters.md#what-if-permission-changes).

### Other ways to specify the path

Use one of these alternatives per fresh repository. A relative path starts at your working directory. An absolute path names the location directly. Your shell expands an unquoted leading tilde or a variable such as `$HOME`. Quotes keep spaces in one argument. A quoted tilde remains literal.

```sh
ai4x spawn --bare ./yap
ai4x spawn --bare /projects/yap
ai4x spawn --bare ~/projects/yap
ai4x spawn --bare "${HOME}/My Projects/yap"
```

### Check the repository and review the files

Before writing, ai4X checks the existing directory and its Git metadata locally. Only the repository's own `.git/` may be present. Even an empty commit, a staged file removed from disk, an ignored file or an empty subdirectory prevents creation. Keep the directory stable during generation. The command leaves Git unchanged and contacts no work provider.

Start with **Getting started with ai4X** in the generated `README.md`. It introduces Gertrud and helps you decide who sets priorities, approves changes and accepts results. You can add `CONTRIBUTING.md` and `GOVERNANCE.md` later if your project needs them.

For greetings, status requests and explicit requests to resume saved work, both clients need Python 3 and permission to run the generated `.ai4x/utl/status.py` from the project root. Review the script before trusting a checkout. It uses only the standard library. A single call reads the current startup instructions in order and checks the team before reading any saved work. On a greeting, Gertrud reports the status and waits. For a fresh assignment, the same reader uses `--prepare` to return the current instructions, adviser profile and assignment table without opening saved work. The receiving machine needs no installed ai4X CLI. If execution is unavailable or the reader reports a gap, the host must stop. Resolve the cause before trying again.

Before each specialist contribution or delegation, including a follow-up, both clients need permission to run the reader with `--task` and an assignment ID. Gertrud chooses the ID from your request. You can ask for test cases in your own words, without choosing an agent. The reader rechecks the startup files, team routing and adviser profile in order before returning the selected role profile, the starting method, any other methods required for that assignment and their dependencies. The team loads conditional methods only when needed. If a source is missing or invalid, Gertrud should explain the gap and stop.

If the session rules out every permitted way to complete a mandatory step, Gertrud can [report the obstacle](system-design/project-architecture/operating-model.md#when-a-second-agent-is-required) immediately after startup. For example, an unavailable reviewer leaves the review open. Gertrud can still check the Testing role and prepare test cases directly when allowed.

The [assignment table](../.ai4x/team.json) in a newly generated project uses stable IDs. Each entry describes the deliverable, role and starting method. Existing projects keep their previous table and reader. Keep the matching versions together when comparing project copies.

Keep the role paths in `.ai4x/team.json` and the matching first-level profile headings when adapting the team. For example, `agent/testing/ROLE.md` starts with `# Testing` and has a nonempty body. A folder alone cannot establish that the role is available. See [host facades](system-design/project-architecture/host-adapters.md).

When a task requires a separate contributor, the client can run local Python checks automatically. Inspect the scripts in `.codex/` and `.github/hooks/`, the Copilot worker in `.github/agents/` and the shared reader before you trust the project. In Codex, review the project hooks with `/hooks`. Start in the project root. See [delegation and its limits](system-design/project-architecture/host-adapters.md#delegating-one-contribution).

**v0.1 limitation.** For work that requires Architecture, Implementation and Testing together, use Codex CLI. GitHub Copilot CLI can [stop after the design](system-design/project-architecture/host-adapters.md#three-specialists-in-copilot-cli). Keep the checks enabled. Save a handoff, switch clients and repeat your full original request.

Review the generated files and adapt them to your project. You choose what to stage and commit. Include `AGENTS.md`, `.codex/`, `.github/`, `.ai4x/` and its original release record `.ai4x/release.json` for transfer. Any commit message works, including `Start`. Greet Gertrud in a fresh Codex CLI or GitHub Copilot CLI session. Ask Gertrud for the work you need in either client. She coordinates the specialists and brings you the results and any decisions you need to make.

### Switch clients

Ask Gertrud to save a local handoff. For example, you chose CSV, you want to import contacts and you still need to decide how to handle duplicates. Open the other client in the same folder and greet Gertrud. She should resume from those three facts and wait for you. You can do this before or after a commit.

For a clean copy, include the updated `.ai4x/coordination/handoff.json` in your commit. The user who opens that copy can continue from the transferred files alone. A Git remote belongs to [Version Control](system-design/project-architecture/operating-model.md#switch-clients-without-losing-the-decision). For **Issue Tracking**, local handoffs remain the default. Choosing an Issue Tracking System (ITS) and authorizing access to that issue tracker are separate decisions.

## Four CLI principles

1. **Explicit inputs.** Choose the action, team and target. Missing arguments never imply permission to write.
2. **Useful output.** Read the outcome and next step on stdout. Errors and warnings go to stderr.
3. **Machine-readable results.** Add `--json` to a project command for one object on stdout. Checks, effects and exit status stay the same.
4. **Actionable codes.** Different remedies have distinct codes. Read diagnostics for details.

These two calls request the same operation. Use separate fresh targets or choose one format.

```sh
ai4x spawn --bare ./yap
ai4x spawn --bare ./yap --json
```

```text
[ai4X|info]: Project created at `./yap`.
[ai4X|info]: See "Getting started with ai4X" in `README.md`.
[ai4X|info]: Review, stage and commit your changes.
[ai4X|info]: Include Project Memory and provenance.
```

```json
{"status":"success","code":"project_created","path":"./yap"}
```

Human messages use up to 60 characters per line, including the prefix. Continuations align under the message. A long path stays intact even when it needs more space. JSON stays on one line.

For a syntax error, the CLI sends both the error and a separate usage hint to stderr. For example, `ai4x spawn --bare` omits the required path.

```text
[ai4X|error]: Supply a path. Use . for this directory.
[ai4X|info]:  Usage: ai4x spawn --bare <path> [--json]
```

Running `ai4x spawn --bare ./yap --json` again after a successful creation stops before writing.

```json
{"status":"error","code":"target_not_empty","path":"./yap"}
```

## Read the result

Only `project_created` means success. It returns exit 0 and `"status":"success"`. Every failure returns a nonzero exit and `"status":"error"`. Use the stable `code` to decide what to do. Classify an unfamiliar code by `status`.

| Code | Meaning and next action |
| --- | --- |
| `project_created` | Files created. Review and adapt them before staging. |
| `missing_option` | Specify `--bare` to select the supplied team. |
| `missing_target` | Provide a nonempty path. Use `.` for the working directory. |
| `invalid_arguments` | Correct unknown or repeated flags, values attached to flags or extra paths. See `ai4x spawn --help`. |
| `target_not_found` | The path does not exist. Create the intended directory and initialize a fresh repository there. |
| `invalid_target` | Choose the root of a working tree. A file, a subdirectory of another repository or a bare Git repository cannot serve as the target. |
| `target_not_empty` | The target contains files, index entries or a commit. Preserve it and choose a different, fresh repository. |
| `git_unavailable` | Git cannot run. Make Git available on PATH before checking again. |
| `no_git_repository` | Git confirmed the empty directory is outside a repository. The user can run `git init` there. |
| `target_check_failed` | A check was inconclusive. Inspect access and Git metadata, including locks, split indexes, config includes or indirect Git directories. |
| `template_unavailable` | The embedded template is missing, incomplete or unreadable. Check the installed release. |
| `write_failed` | A file or directory could not be created or written. Inspect any rollback report, permissions, free space and the open file limit. |
| `internal_error` | Unexpected failure. Inspect the target and report the problem. |

Only a successful check can establish that a directory needs Git initialization. When Git is unavailable or checks are inconclusive, an existing repository could be hidden. Do not initialize or repair it on that evidence.

The top-level `path` repeats the single nonempty positional argument exactly as received, even on failure. It is absent for a missing, empty or ambiguous target. Each `remaining[].path` is relative to that target.

## Inspect a failed write

Keep the target stable. Each created entry holds an open file descriptor until completion so that a replacement with identical bytes can be detected. Cleanup cannot be atomic against concurrent changes. If the process is killed or power is lost, inspect the target manually before retrying.

Success, rejection and failures without a rollback attempt omit both `rollback` and `remaining`. After creation begins, ai4X attempts to remove only unchanged entries it created and only empty directories. It preserves the target and Git metadata. A complete rollback restores the original working tree. Fix the cause before retrying. An incomplete rollback always includes a nonempty `remaining` list. Inspect every entry and preserve user work. Never use the list as deletion instructions.

```json
{"status":"error","code":"write_failed","path":"./yap","rollback":"complete"}
```

```json
{"status":"error","code":"write_failed","path":"./yap","rollback":"incomplete","remaining":[{"path":"README.md","reason":"modified"}]}
```

```json
{"status":"error","code":"write_failed","path":"./yap","rollback":"incomplete","remaining":[{"path":".","reason":"unverified"}]}
```

Here `.` means the target root could not be verified and no individual child could be named. Known entries use their own paths.

| Reason | What remains |
| --- | --- |
| `modified` | A generated entry changed. |
| `foreign` | Someone else created or replaced this entry. |
| `not_empty` | A generated directory still contains protected entries. |
| `removal_failed` | An attempted removal failed. |
| `unverified` | The state of this entry could not be established. |
