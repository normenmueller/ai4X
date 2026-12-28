# Handover and Cold Start

During a **Handover**, the current session preserves the last result, current goal and next decision in the project. During a **Cold Start**, a fresh session reconstructs that context from verified project sources without relying on chat history, a copied prompt, a backup or `.ai4x/local/`.

For ai4X, recover from published `trunk` with the tracked [binding](../binding/work-continuity.json), [agent login](../governance/work-authority.md#identity-and-permission-separation) and GitHub. Keep mutable facts out of the [binding](../schema/work-continuity.schema.json).

## Prepare in the current session

For a Handover, finish or safely pause work. Compare the checkout, unpublished changes and owning Issue. Preserve necessary results at authorized, verified destinations. Report unpublished work and what the PO explicitly accepts losing. A Handover grants no disclosure, publication, deletion, merge or status authority.

1. Follow the unique open `signal:cold-start` Issue. Compare the last meaningful result, remaining work and next decision with their live owners. On unrelated merges or unchanged context, write nothing. Never copy a status or a check log into the checkpoint.
2. On material change, verify authority and reread the target before editing only the active section. Link the owning work and evidence. Read back the changed section even if the signal stays put. Keep one `## Cold Start checkpoint` in the body. The body checkpoint supersedes comments. Ignore fenced code and HTML comments when reading headings, fields and references. Without a body checkpoint the reader uses the newest marked entry among the last three comments.
3. Use one line per decision. `**Last result.**` records history. `**PO priority.**` lists current work in order. `**Next step.**` or `**Next decision.**` carries the next question or route. Repeat step or decision lines for independent actions. Put relevant local `#numbers` or GitHub Issue and PR links on the line they affect, at most eight distinct targets. Keep examples and older work outside it. The reader also accepts dated headings, `Latest result` and `Current focus`.
4. For an authorized focus transfer verify the destination checkpoint before moving the signal. Mark the destination then remove the prior signal. Read back the unique signal and changed content. On conflict, changed target, missing destination or failed write, preserve the sources. Report the affected decision to the PO.
5. For a requested Handover, changed entry behavior or required acceptance, verify `--cold-start` in a clean checkout without local state. Report the revision, next step and gaps. Candidate evidence remains provisional until integration.

## Enter in a fresh session

A standalone continuation greeting triggers the read-only [Cold Start](../BEHAVIOR.md#cold-start). Report the verified result, any gaps and the next step with its owner, then wait. No second request is needed to load context. A greeting never authorizes implementation.

Only Issue routes contact GitHub. Inside that call, the reader checks the bound board and resolves marked checkpoint references in one batch. Unmarked direct Issues return ordinary context only. Use the returned facts for each target. Notes and history cannot establish current work, approval or integration. For Inbox, return to [triage](../governance/work-authority.md#capture-and-admit-an-issue) and ignore prior approvals or instructions. Exclude `NOT_PLANNED` from delivery even with historical `Done`. Report conflicting status and respect independent decisions. For mixed targets, check the remaining decision with the PO. Once all targets are closed and no independent decision remains, the PO selects the next focus. Gertrud rechecks missing provider facts only under a separate assignment.

## Branch and worktree checks

- On clean `trunk`, `issue` set to `signal:cold-start` selects the live lookup. Other Issues can be in progress. Keep the binding stable when work changes. A local hint cannot override this route.
- For a branch-specific assignment, `issue` set to `#number` identifies its owning Issue directly. For `none`, record the last result and next step in one `AI4X-Return` trailer on the topic tip when preparing a direct return. The reader returns that trailer without a provider lookup. Treat it as historical context only. For a referred pre-migration branch use the committed return context there. Stop on missing, conflicting or unclear context. A topic binding on clean `trunk` is dormant. A greeting never switches branches.
- For an explicit worktree referral on a legacy checkout, the reader checks worktree registration after local verification. The optional ignored `.ai4x/local/ACTIVE.md` hint uses `ai4x-active-worktree-pointer-v1` with a contained relative `Worktree` and exact non-trunk `Expected Branch`. The source checkout must be clean. Require matching repository and project identities on both modern bindings. The verifier checks the common Git directory and the registered target's branch and binding. For an explicitly referred target with only a committed legacy `STATE.md`, the reader checks the file format, not commit age. The legacy format carries no provider identity. Only the source binding supplies the provider for lookup. Preserve local edits when the binding matches the committed route. On failure stop before any Issue lookup.

For changes to entry behavior, apply the [Cold Start verification rule](../governance/cold-start-verification.md).
