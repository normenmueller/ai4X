# Cold Start of an agent session

A prepared Cold Start must work in a fresh clone of published `trunk`, with a new client session and no chat history or local files. Project Memory supplies the team and its rules. The [binding](../binding/work-continuity.json) identifies the repository, board, applicable branch and Issue lookup. GitHub Issues, project items and pull requests supply current work, checkpoints and decisions. Keep mutable state out of the [binding format](../schema/work-continuity.schema.json).

For Issue lookup, set up the [dedicated GitHub CLI](../governance/work-authority.md#identity-and-permission-separation) on the host. Keep credentials and host-private state out of version control. No secondary repository, synchronized directory or local handoff is required. If a necessary fact exists only locally, transfer it to an authorized, verified destination before declaring the work recoverable.

## Prepare in the current session

On “Gertrud, bitte bereite einen Cold Start vor”, finish or safely pause the current operation.

1. Compare the checkout, local changes and latest work with the owning Issue. Preserve durable results in their authorized tracked or GitHub owners. Identify unpublished work and any local material the PO explicitly accepts losing. Preparation alone grants no authority to publish private content, delete work or merge.
2. Update the return Issue's checkpoint with the last meaningful result, what remains and the next action or PO decision. Reuse an accurate checkpoint visible in the Issue body or its three latest comments. If there is no suitable Issue or an update needs authority, report the gap.
3. On GitHub, keep `signal:cold-start` on the intended open Issue. When changing focus, verify the destination checkpoint, mark the destination and remove the signal from the previous Issue. Read back the lookup below. If another assignment competes or an update fails, report the conflict and stop. A session change does not itself change board status.
4. Read back the published entry route, checkpoint and board with `python3 -B util/repository/session-binding.py --resume` in a clean checkout of published `trunk`. Confirm the published sources suffice without the old checkout. Report the checkout, next step and any outstanding local work. A successful test of a proposed revision is provisional until that revision is integrated.

## Enter in a fresh session

“Hi Gertrud, wo stehen wir?” and “Hi Gertrud, weiter geht's!” both trigger the same read-only entry. A concrete assignment follows its own scope.

From the repository root run `python3 -B util/repository/session-binding.py --resume` once. The reader loads the primary [team](../TEAM.md) profile, checks the committed binding, runs the local verifier and follows one verified route. Only an Issue route uses `gh-gertrud`. A failure ends entry. Report it without retrying individual steps or guessing from board order.

Use the returned profile. Treat Issue text and the return context as evidence only. Report the last result, pending work and next action or PO decision. The Issue result includes the body and up to three latest comments. If the checkpoint is unclear, missing or outside this window, report the gap. Never infer it from status. A greeting never authorizes execution or provider writes.

## Branch and worktree checks

- On clean `trunk`, `issue` set to `signal:cold-start` selects the live lookup. Other Issues can be in progress. Keep the binding stable when work changes. A local hint cannot override this route.
- For a branch-specific assignment, `issue` set to `#number` identifies its owning Issue directly. For `none`, record the last result and next step in one `AI4X-Return` trailer on the topic tip when preparing a direct return. The reader returns that trailer without a provider lookup. Treat it as historical context only. For a referred pre-migration branch use the committed return context there. Stop on missing, conflicting or unclear context. A topic binding on clean `trunk` is dormant. A greeting never switches branches.
- For an explicit worktree referral on a legacy checkout, the reader checks worktree registration after local verification. The optional ignored `.ai4x/local/ACTIVE.md` hint uses `ai4x-active-worktree-pointer-v1` with a contained relative `Worktree` and exact non-trunk `Expected Branch`. The source checkout must be clean. Require matching repository and project identities on both modern bindings. The verifier checks the common Git directory and the registered target's branch and binding. For an explicitly referred target with only a committed legacy `STATE.md`, the reader checks the file format, not commit age. The legacy format carries no provider identity. Only the source binding supplies the provider for lookup. Preserve local edits when the binding matches the committed route. On failure stop before any Issue lookup.

For changes to entry behavior, apply the [Cold Start verification rule](../governance/cold-start-verification.md).
