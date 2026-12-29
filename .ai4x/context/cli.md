# Project command contract

Proposed v0.1 behavior for [spawn](https://github.com/normenmueller/ai4X/issues/226). Verify availability against the installed CLI and the [executable tests](../../utl/repository/tst/verify-spawn.py).

1. **Explicit inputs.** For `ai4x spawn --bare <path> [--json]`, require the command, valueless mode flag and exactly one nonempty positional path from argv. No configuration or implicit target is allowed. Other commands that accept configuration must document its source and give explicit arguments precedence.
2. **Useful output.** Never prompt. Use unprefixed help and requested results on stdout. Send actionable diagnostics to stderr. Avoid progress noise and debug traces.
3. **Machine-readable results.** Every domain command must support `--json`. Capture stdout, stderr and exit separately. Parse stdout as exactly one object for success and failure, including syntax errors. Help is a separate request. Presentation cannot change effects, checks or exit.
4. **Actionable codes.** Introduce a code only for a distinct caller response. Diagnostics explain the cause. Warning levels never determine success.

Pass the target as one argument without a shell. Resolve variables and home paths in the caller if intended. Preserve literal arguments. An absolute path names the target directly. A relative path starts at the caller's working directory. `ai4x spawn --bare .` explicitly selects it. `ai4x spawn --bare` must stop.

Use [the library operation](../../src/lib/project/src/AI4X/Project.hs) for creation. Before writing, require an existing directory at the root of its own fresh Git working tree. Check locally without writing. Require no commits, no index entries and no contents except Git metadata, including no ignored files. Stop on any rejection or uncertainty before writing, repair or rollback. Leave absent paths absent. Never initialize, stage, commit, modify Git metadata, contact providers or infer authority to start work. The user reviews, stages and commits their selection, including Project Memory and provenance, with any message.

For `ai4x spawn --bare ./yap --json`, `ai4x spawn ./yap --json` and `ai4x spawn --bare --json`, respectively, expect one of the following objects per invocation given a fresh target.

```json
{"status":"success","code":"project_created","path":"./yap"}
```

```json
{"status":"error","code":"missing_option","path":"./yap"}
```

```json
{"status":"error","code":"missing_target"}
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
