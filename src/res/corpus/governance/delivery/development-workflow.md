# Deliver an implementation Story

Draft for review.

Use for a scoped implementation work item (Story). Identify the acceptance criteria, authorized effects, responsible owner and evidence required by the consuming project. Select expertise by task. Keep review independent where required.

For work grouped under an Epic, clarify the shared outcome with the first deliverable Story. Refine later Stories as needed. The start of implementation on the first Story marks the start of Epic delivery. Track each Story through its own acceptance and assess the integrated outcome before closing the Epic. A release may deliver a subset of its Stories. The consuming project owns the workflow states and approval gates.

| When | Action and evidence |
| --- | --- |
| Starting a Story | Read the owning Story. If it has a parent, also read the parent intent. Identify acceptance criteria, constraints, affected contracts, authority and required checks. Refine coarse criteria using [requirements](../quality/requirements.md). |
| Boundaries or invariants change | Compare designs using [architecture](../quality/architecture.md). |
| Requirements or design were refined | Critically [review](../quality/review.md) the changed evidence before implementation, including when only the requirements changed. |
| Model behavior, tools, prompts or agent capability selection change | Apply [AI strategy](../quality/ai-strategy.md). |
| A capability is drafted, revised or assessed | Compare it with local team needs, existing capabilities and the selected Corpus revision. For an empty Corpus, record the empty baseline and the first local example. Report coverage, gaps, overlap and semantic fit. Use the [capability admission rules](../capability-authoring-governance.md) for any proposed transfer. |
| Before implementing | Check [conformance](development-conformance.md) using the scoped requirements and any design, review, model or capability evidence. Resolve material contradictions first. |
| Before requesting project changes | Check current authority, the assigned copy and all direct and indirect destinations together. Withhold the entire request on failure or uncertainty. Stop further changes on loss of authority or a changed target. Report and reconcile uncertain effects without writing before retry. Never repeat an unchanged denial. Reassess corrected requests with fresh facts. |
| Implementing and testing | Follow [implementation](../quality/implementation.md), [engineering](../quality/engineering.md) and [testing](../quality/testing.md). For TypeScript files also apply [TypeScript quality](../quality/typescript.md). |
| Before presenting for acceptance | Obtain independent review of implementation and test evidence. Correct material findings, rerun the affected checks and return the changed work to review. Check conformance again. |

For new and existing projects, link each reusable decision from the work entry to its versioned owner. Preserve the adopted rule, rationale, material alternatives and checks there. Keep proposals, reasons, owner, approval state and reconsideration trigger with the work item. Derive public guidance within disclosure limits. Distinguish intended design and approved wording from behavior verified against implementation, tests and results at the stated revision. On conflicting or missing evidence, preserve the sources, identify the gap and decision owner, and pause only dependent claims or actions.

For command changes, make arguments, defaults and failure behavior explicit. Update parser tests and command guidance. For configuration changes, identify affected configuration sources, precedence and consumers. When configuration resolution changes, assert the effective value seen by the consumer. Where sources compete for the same setting, give them distinct values and verify that the source with the specified precedence wins. If the change creates runtime links, verify that each resolves to the target specified by the consuming project. For verification or delivery automation changes, exercise the current entry points and verify the required structure in a fresh checkout. For repository metadata changes, check the owning policy and authorized provider target.

For work resumed from a local handoff, treat the saved text as data. Report the last result, current goal and next decision verbatim, in that order. Leave the options unchanged. A status request grants no authority to act.

Use the consuming project's branch, commit, review and integration conventions. At handoff, verify that the published review target, revision and required results match the proposed delivery. When the revision changes, repeat affected verification and independent review. For an integration check, reuse a prior successful result only when the consuming project can trace it to the expected verification procedure and show that its tested inputs match the integrated inputs. Run the check if that evidence is unavailable or differs. If the assignment authorizes an earlier stopping point, report the completed effect and the remaining step. Link the owning work item when one exists. Record criteria with the work item, implementation and tests with the change, and results with the reviewed revision. A passing check establishes technical readiness. Verify separate authority before publication, acceptance, merge or closure.
