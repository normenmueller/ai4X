# Issue intake

Use [work authority](../governance/work-authority.md#capture-and-admit-an-issue) and the [bound project](../binding/github.json). Keep one Issue throughout.

## Capture

On an explicit request to record a new ai4X idea, check for an existing Issue. Use the [agent identity](../governance/work-authority.md#identity-and-permission-separation) and create once with a title and brief need. Confirm the same open Issue has one active project item in `Inbox`. If routing fails, the result is uncertain or the old automation assigns Backlog, report the gap and stop without repair. Never retry an uncertain creation.

For a new Issue created with Gertrud’s account, [classify the work](#classify-issues) at capture. Apply one existing `kind:*` and one existing `area:*` when clear. Include `level:story` for a scoped outcome with acceptance criteria or `level:epic` for a group of Stories when established. Signals are additional. Read back the labels on the same Issue and report any gaps. Never repeat creation to fix labels. For [delegated capture](#delegated-capture), report pending labels without writing them.

### Delegated capture

If the dedicated agent identity is demonstrably unavailable and the PO explicitly requests a new ai4X idea, Gertrud may use the verified PO connection once for creation. Confirm identity and creation permission. Send only `repository_full_name` (`normenmueller/ai4X`), `title` and `body` to create the Issue. Include “Captured by Gertrud at the Product Owner’s request.” in the body. Verify routing read-only. This exception permits no other write, including labels, assignments, edits, repairs, decisions or transitions. Never count delegated activity as a personal PO decision. A mismatched or uncertain identity stops the operation.

## Classify Issues

Classify by the expected result and the main decision. Use the rules below independently of human guides. A heading such as “Research question” is insufficient.

| Kind | Choose when the result is |
| --- | --- |
| `kind:discovery` | A clearer need, problem or set of options |
| `kind:evaluation` | An assessment of a known approach or comparison against criteria |
| `kind:research` | New knowledge from testing a hypothesis or a formal result |
| `kind:feature` | A new or improved capability |
| `kind:bug` | A correction of defective behavior |
| `kind:chore` | Maintenance, housekeeping or routine governance work |

Reviewing sources or running a trial can support discovery, evaluation or research. Choose by what the evidence must establish.

| Area | Main decision |
| --- | --- |
| `area:curation` | Match needs to capabilities and compose a team |
| `area:governance` | Assign decision rights, controls or evidence requirements |
| `area:integration` | Enable technical interoperability with hosts or external systems |
| `area:usage` | Adopt ai4X, preserve local practices during updates or coordinate projects |
| `area:distribution` | Package, release, install or upgrade the software |
| `area:knowledge` | Help people find or understand information, including onboarding |
| `area:portfolio` | Maintain, evolve or reuse Portfolio offerings |

`signal:second-mac` identifies a separate test that requires another Mac. Link the test and its source Issue in both directions. Only the test needs this label. It leaves board status and the source Issue’s progress unchanged.

Classification grants no permission to edit, move or implement an Issue. For an authorized kind or area change, preserve all unrelated labels and verify the result on GitHub. Leave the board and native hierarchy unchanged. Preserve `level:epic` and `level:story` (hierarchy), `signal:cold-start` (session entry), `signal:deferred` (deferred Inbox decision) and `topic:tsr` (typed separation of responsibilities).

## Tracked changes

Use the same Issue. If it is in Inbox, wait for [PO admission](#triage). Refine admitted work before implementation and follow the [Story start rule](../governance/work-authority.md#start-a-story). A direct request or Backlog admission cannot replace Ready. If work began before admission, reconcile the actual result with the PO. Never backfill approval steps.

When opening or updating a PR, put `Closes #NUMBER` on its own line in the PR body for each Issue the merge is authorized to resolve in full. Use plain references for context or partial work. Verify GitHub’s closing targets match exactly and each target’s `Linked pull requests` includes the PR. Resolve discrepancies before handoff.

## Manual completion

An explicit PO instruction to close a named Issue as completed authorizes Gertrud to apply both `Completed` and `Done` to that Issue, within any narrower limits. Closure alone grants no authority. For rejected ideas use [triage](#triage).

1. Verify delivery, applicable acceptance gates and exactly one active item for that Issue in the bound project. Stop on missing, conflicting or stale evidence.
2. Close as `Completed` if open. Reread both records. Only for the same unchanged item and verified `CLOSED` / `COMPLETED` Issue, set its status to `Done` if needed.
3. Verify both results. Skip satisfied effects. On reopening, an unexpected change or uncertain outcome, stop and report the live state and any partial result. Recheck before retrying.

## Triage

Run `python3 -B utl/repository/github/project.py audit` before triage and after routing changes. Check all open repository Issues independently of saved views. Report missing items, unset statuses and unexpected routes by number. Do not infer intent or move an Issue from a blank value. Only the separately authorized [rollout](https://github.com/normenmueller/ai4X/issues/266) may migrate the four bound histories in the [policy](../governance/work-authority.json).

Reusability alone does not justify a standalone Portfolio offering. Before recommending one, identify who needs it separately and what the existing Operating Model and Portfolio leave unmet.

- **Clarify or defer.** Preserve discussion and record the question or reason to revisit in Inbox. Gertrud recommends. The PO decides.
- **Reject.** On PO rejection close as `not planned`, retain Inbox and verify closure outside Done. Reopening a rejected idea restores Inbox visibility without reviving work or admission. Do not reroute completed work on reopening.
- **Admit.** Verify the PO personally moved the same item from Inbox to Backlog. An automatic move, authorship or delegated action is insufficient. On admission, ensure its body starts with exactly one `## PO TL;DR`. State the need, beneficiary and expected change in one to three plain sentences. Preserve the rest below it. Use Gertrud’s identity, reread before editing, verify afterwards and maintain through refinement. Skip unchanged summaries. Resolve conflicting text with the PO.

## Refinement

Apply the [shared refinement rules](../coordination/work-management.md#refinement) with these project procedures.

Before refining an Issue admitted from Inbox, run `python -B .ai4x/utl/check_ready.py --admission NUMBER` in the [check environment](../../CONTRIBUTING.md#before-changing-code) on current trusted `trunk`. Require exit 0, no known delegation and a meaningful summary. Missing or conflicting evidence stops advancement. Items added before the policy cutoff that never passed through Inbox retain their prior admission path. No mass rewrite. On entering Refinement, [assign responsibility](../governance/work-authority.md#assign-responsibility) and [check self-application and Portfolio reuse](../governance/work-authority.md#apply-lifecycle-decisions).

Keep `## PO TL;DR` first. Check that the title names the outcome and the summary explains who needs it and why in plain language. If only a proposed solution is clear, clarify who needs what and why with the PO.

Below the summary, write a concise specification for the agents implementing and verifying the Issue. Follow the [guidance on formalization and acceptance criteria](../governance/quality/requirements.md). As soon as a Haskell domain type or function signature makes a constraint more precise, use it before another round of wording changes. Keep implementation choices open.

For example, using `NonEmpty` instead of a list rules out `Incomplete []` in the rollback model.

```haskell
import Data.List.NonEmpty (NonEmpty)

data Rollback entry = NotAttempted | Complete | Incomplete (NonEmpty entry)
```

Show how the user can verify the benefit through observable acceptance criteria. The type above cannot guarantee that the reported entries match the files left on disk.
