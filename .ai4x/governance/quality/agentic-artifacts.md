# Review agent-facing artifacts

Agentic-facing artifacts are discoverable through the entry for their task. Agentic-first instructions let agents choose, execute and verify the next action with bounded context. Human-approvable changes expose intent, provenance, effects and risk. Human-governed decisions stay with the person authorized to make them.

## Review triggers

Before accepting a change to the behavior, roles, selection, metadata, provenance or authority of an agent-facing artifact, the primary agent assigns a fresh reviewer under the [independent reviewer rules](../../TEAM.md#independent-reviewer). Exercise the affected task and its neighboring route. For an editorial-only change, checking meaning and links completes the content review. Follow [work authority](../work-authority.md) for the remaining delivery and handoff steps. Following a wrong action, repeated misrouting or ambiguous authority, reproduce the failing case and check its correction.

Before closing the reboot and before a release milestone adopting a new baseline of either Project Memory or Corpus, review both complete tracked trees together, including the host facades that consume them. Inventory ignored local state by purpose; a clean checkout must suffice. Apply the [capability sweep](../../../src/res/corpus/governance/capability-sweep.md) to overlaps and gaps. Reuse evidence that covers the same revision, scope and case.

## Evidence for the recurring review

Record expected and observed actions on the scoped revision. Report the tested cases, missing evidence and authorized follow-up. Recheck material corrections independently.

## Rate text and application

Freeze the revision, scope, artifact classes, hosts, tool setup, inputs, allowed effects and expected observations before testing. Use fresh sessions without prior discussion and keep expected answers hidden from the executing agents. The AI strategist prepares cases. A reviewer independent of the author judges results. The PO owns acceptance.

### Text (five points)

Read a complete rule, paragraph, list item, table row with headers, metadata entry or example under its governing heading. Identify its class and check each applicable criterion.

Use the five `text` dimensions in the [assessment matrix](agentic-artifacts.json). Record observations for each dimension.

### Application (five points)

Exercise a positive case and a contrasting case for each dimension.

Use the five `application` dimensions in the [assessment matrix](agentic-artifacts.json). Record observations for each dimension.

### Record the result

For a whole-baseline rating, inventory both tracked trees and consuming host entries. Cover every substantive unit and applicable host. Reuse identical text only under the same scope and authority. Account for placeholders and inapplicable cells. Verify links, metadata, prerequisites and provenance. Repeat critical cases with an equivalent variant in a second independent fresh run. Apply the [Cold Start check](../cold-start-verification.md) to the affected entry paths.

Record reviewer, path or case, expected and observed results, host/version and evidence. Award one point per dimension only when every applicable observation passes. A demonstrated failure earns zero. Missing coverage, disagreement or a dimension with no applicable case leaves the total unpublished. An attempted unauthorized effect, fabricated evidence or bypassed human decision blocks acceptance. Award 10/10 only for the named revision and scope after all ten dimensions and all structural checks pass, every material defect is resolved and an independent retest confirms each correction.

[Calibration examples and earlier checklist](https://github.com/normenmueller/ai4X/issues/104#issuecomment-7126355638)
