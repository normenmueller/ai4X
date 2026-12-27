# Issue intake

Use [work authority](../governance/work-authority.md#capture-and-admit-an-issue) and the [bound project](../binding/work-continuity.json). Keep one Issue throughout.

## Capture

On an explicit request to record a new ai4X idea, check for an existing Issue. Use the [agent identity](../governance/work-authority.md#identity-and-permission-separation) and create once with a title and brief need. Confirm the same open Issue has one active project item in `Inbox`. If routing fails, the result is uncertain or the old automation assigns Backlog, report the gap and stop without repair. Never retry an uncertain creation.

### Delegated capture

If the dedicated agent identity is demonstrably unavailable and the PO explicitly requests a new ai4X idea, Gertrud may use the verified PO connection once for creation. Confirm identity and creation permission. Send only `repository_full_name` (`normenmueller/ai4X`), `title` and `body` to create the Issue. Include “Captured by Gertrud at the Product Owner’s request.” in the body. Verify routing read-only. This exception permits no other write, including labels, assignments, edits, repairs, decisions or transitions. Never count delegated activity as a personal PO decision. A mismatched or uncertain identity stops the operation.

## Triage

Run `python3 -B util/repository/github/project.py audit` before triage and after routing changes. Check all open repository Issues independently of saved views. Report missing items, unset statuses and unexpected routes by number. Do not infer intent or move an Issue from a blank value. Only the separately authorized [rollout](https://github.com/normenmueller/ai4X/issues/266) may migrate the four bound histories in the [policy](../governance/work-authority.json).

- **Clarify or defer.** Preserve discussion and record the question or reason to revisit in Inbox. Gertrud recommends. The PO decides.
- **Reject.** On PO rejection close as `not planned`, retain Inbox and verify closure outside Done. Reopening a rejected idea restores Inbox visibility without reviving work or admission. Do not reroute completed work on reopening.
- **Admit.** Verify the PO personally moved the same item from Inbox to Backlog. An automatic move, authorship or delegated action is insufficient. On admission, ensure its body starts with exactly one `## PO TL;DR`. State the need, beneficiary and expected change in one to three plain sentences. Preserve the rest below it. Use Gertrud’s identity, reread before editing, verify afterwards and maintain through refinement. Skip unchanged summaries. Resolve conflicting text with the PO.

Before refining an Issue admitted from Inbox, run `python -B .ai4x/utl/check_ready.py --admission NUMBER` in the [check environment](../../CONTRIBUTING.md#before-changing-code) on current trusted `trunk`. Require exit 0, no known delegation and a meaningful summary. Missing or conflicting evidence stops advancement. Items added before the policy cutoff that never passed through Inbox retain their prior admission path. No mass rewrite. On entering Refinement, [assign responsibility](../governance/work-authority.md#assign-responsibility) and [check self-application and Portfolio reuse](../governance/work-authority.md#apply-lifecycle-decisions).
