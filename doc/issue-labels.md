# Issue labels

[GitHub labels](https://github.com/normenmueller/ai4X/labels) help you find related Issues. The [board](../GOVERNANCE.md#board) shows progress and the Product Owner decides when work may start.

## What outcome do you expect?

| Kind | Expected result |
| --- | --- |
| `kind:research` | New knowledge from testing a hypothesis or establishing a formal result. |
| `kind:discovery` | A clearer need, problem or set of possible approaches. |
| `kind:evaluation` | An assessment of a named approach or a comparison against explicit criteria. |
| `kind:feature` | A new or improved capability for users or contributors. |
| `kind:bug` | A correction that restores expected behavior. |
| `kind:chore` | Maintenance, housekeeping or routine governance work. |

When responsibilities change, finding out what a team needs is **discovery**. Comparing two existing setups against those needs is **evaluation**. Testing whether one agent can adapt its capabilities while preserving accountability is **research** ([#216](https://github.com/normenmueller/ai4X/issues/216)).

## Which part of ai4X is affected?

| Area | Scope |
| --- | --- |
| `area:curation` | Match needs to capabilities, select roles and compose a team. |
| `area:governance` | Decide who may act, what checks apply and what evidence counts. |
| `area:integration` | Connect ai4X to AI hosts or external systems through technical interfaces. |
| `area:usage` | Introduce ai4X into a project, keep local practices when updating it or coordinate work across projects. |
| `area:distribution` | Package, release, install and upgrade ai4X. |
| `area:knowledge` | Find, understand and share knowledge through guides and onboarding. |
| `area:portfolio` | Maintain and reuse the capabilities, agent profiles and other offerings in the ai4X Portfolio. |

“What would ai4X add to the agent setup I already use?” combines `kind:evaluation` and `area:usage` ([#293](https://github.com/normenmueller/ai4X/issues/293)). “How can two AI hosts resume work with the same team?” concerns `area:integration` ([#161](https://github.com/normenmueller/ai4X/issues/161)).

## What else does the label tell you?

| Label | Meaning |
| --- | --- |
| `topic:tsr` | [Typed separation of responsibilities](usp.md#typed-separation-of-responsibilities) across areas, including typed declarations, invariants and verifiable workflow transitions. |
| `level:epic` | A larger outcome that groups related Stories. |
| `level:story` | A scoped outcome with its own acceptance criteria. GitHub's parent and sub-issue links show the hierarchy. |
| `signal:cold-start` | The single open Issue a new session reads to resume work on `trunk`. |
| `signal:deferred` | The Product Owner reviewed the idea in the Inbox and postponed the decision to admit it to the Backlog. |
| [`signal:second-mac`](https://github.com/normenmueller/ai4X/labels/signal%3Asecond-mac) | The test needs a second Mac. Its original Issue can proceed independently. |
