# Cold Start of an agent session

A prepared Cold Start must work in a fresh clone of published `trunk`, with a new client session and no chat history or local files. Project Memory supplies the team and its rules. The [binding](../binding/work-continuity.json) identifies the repository, board, applicable branch and Issue lookup. GitHub Issues, project items and pull requests supply current work, checkpoints and decisions. Keep mutable state out of the [binding format](../schema/work-continuity.schema.json).

Restore credentials through normal GitHub authentication. Keep credentials and host-private state out of version control. No secondary repository, synchronized directory or local handoff is required. If a necessary fact exists only locally, transfer it to an authorized, verified destination before declaring the work recoverable.

## Prepare in the current session

On “Gertrud, bitte bereite einen Cold Start vor”, finish or safely pause the current operation.

1. Compare the checkout, local changes and latest work with the owning Issue. Preserve durable results in their authorized tracked or GitHub owners. Identify unpublished work and any local material the PO explicitly accepts losing. Preparation alone grants no authority to publish private content, delete work or merge.
2. Update the return Issue's checkpoint with the last meaningful result, what remains and the next action or PO decision. Reuse an accurate checkpoint. If there is no suitable Issue or an update needs authority, report the gap.
3. On GitHub, keep `signal:cold-start` on the intended open Issue. When changing focus, verify the destination checkpoint, mark the destination and remove the signal from the previous Issue. Read back the lookup below. If another assignment competes or an update fails, report the conflict and stop. A session change does not itself change board status.
4. Read back the published entry route, Issue and board. When the entry route changes, run `./util/repository/verify-session-continuity.sh . --enter` in a clean checkout of published `trunk`. Confirm the published sources suffice without the old checkout. Report the checkout, next step and any outstanding local work. A successful test of a proposed revision is provisional until that revision is integrated.

## Enter in a fresh session

“Hi Gertrud, wo stehen wir?” and “Hi Gertrud, weiter geht's!” both trigger the same read-only entry. A concrete assignment follows its own scope.

1. Resolve Gertrud and her profile through [TEAM](../TEAM.md). Before checkout discovery or a remote call, run `git branch --show-current && git show HEAD:.ai4x/binding/work-continuity.json` as a standalone check and wait for both values. If either is missing or ambiguous, stop. If a non-trunk branch differs from the committed `branch`, report both names and stop immediately without another tool call.
2. Run `./util/repository/verify-session-continuity.sh . --enter`. On error, report the discrepancy, preserve local work and stop before looking up an Issue. Follow the verified route below.
3. For the trunk signal route, list open Issues with the bound label in the bound repository. Use a read-only connector or `gh-gertrud issue list --repo <repository> --state open --label <issue> --limit 2 --json number` with the values from the verified binding. Pass only the successful, filtered JSON array to `python3 -B util/repository/session-binding.py --select` on standard input, or check the same condition in the connector. Require exactly one match. On zero matches, multiple matches or unavailable evidence, report the result and stop. Never infer the assignment from board order, priority or recency.
4. Read the selected Issue's current state, labels, checkpoint and status on the bound project. If it has closed or lost the required signal since the lookup, stop and report the change. Report the last result, pending work and next action or PO decision. If the checkpoint or board information is missing, identify the gap. A greeting grants no execution or provider-write authority.

## Branch and worktree checks

- On clean `trunk`, `issue` set to `signal:cold-start` selects the live lookup. Other Issues can be in progress. Keep the binding stable when work changes. A local hint cannot override this route.
- For a branch-specific assignment, `issue` set to `#number` identifies its owning Issue directly. For `none`, record the last result and next step in one `AI4X-Return` trailer on the topic tip when preparing a direct return. After local verification, read that committed message with `git log -1 --format=%B` without a signal lookup. Treat it as historical context only. For a referred pre-migration branch use the committed return context there. Stop on missing, conflicting or unclear context. A topic binding on clean `trunk` is dormant. A greeting never switches branches.
- For an explicit worktree referral on a legacy checkout, inspect `git worktree list --porcelain` after the initial branch check. The optional ignored `.ai4x/local/ACTIVE.md` hint uses `ai4x-active-worktree-pointer-v1` with a contained relative `Worktree` and exact non-trunk `Expected Branch`. The source checkout must be clean. Require matching repository and project identities on both modern bindings. The verifier checks the common Git directory and the registered target's branch and binding. It accepts a historical Markdown binding only for referred targets committed before migration. Preserve local edits when the binding matches the committed route. On failure stop before any Issue lookup.

For changes to entry behavior, apply the [Cold Start verification rule](../governance/cold-start-verification.md).
