# Capability inventory

Start with the requested result. Use Purpose and Use When in the matching index to find candidates. Check the trigger and expected output in the contract and the exclusions in its sibling `.meta.json`.

Resolve candidates and transitive `requires` once per source pair and revision per task. Apply each contract only when its trigger fits and no exclusion applies. Check the purpose as well as the trigger. For example, persisting a file alone does not make an import an agentic system. Use `distinguish_from` to compare plausible alternatives. Stop when the boundary is clear. A shared prerequisite, a neighboring method or a matching keyword alone creates no extra assignment.

| Result sought | Source index |
| --- | --- |
| Agree on an assignment, review a proposal, hand work to an expert or guide a learner through practice. | [Collaboration](collaboration/index.md) |
| Describe a publication, extract evidence, clarify a need, formalize requirements or derive a mathematical result. | [Analysis](analysis/index.md) |
| Set direction, prioritize initiatives or define how a goal will be steered. | [Strategy](strategy/index.md) |
| Assign accountability, design an operating model or curate a team. | [Organization](organization/index.md) |
| Shape a system or landscape and assess its architectural constraints. | [Architecture](architecture/index.md) |
| Implement, verify or tune a technical solution, or reconcile a catalogue with its documents. | [Engineering](engineering/index.md) |

Use the four rightmost columns of each index as a derived reading aid. Edit the capability metadata first. The repository check compares every row with the parsed exclusions, neighboring capabilities, prerequisites and conflicts. On a mismatch it prints the replacement cells in column order.

## Status meanings

A catalog entry identifies a source pair. The owner is responsible for its meaning. An absent status label or a mandatory rule in the text implies no release approval or project authority. Check the decision for the exact revision.

- `draft`: in progress and not yet approved as a stable capability.
- `active`: approved and intended for curation.
- `deprecated`: still present, but no longer recommended for new curation.
- `retired`: removed from the current capability collection. The last revision containing the source pair preserves its definition and migration note for historical reference.
