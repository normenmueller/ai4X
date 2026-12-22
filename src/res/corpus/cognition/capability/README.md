# Capability inventory

Start with the result the requester needs. Open the matching index, then check the candidate’s trigger, expected output and sibling `.meta.json` before selection.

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

A catalog entry identifies a source pair. Approval of a release requires a decision for its exact revision.

- `draft`: in progress and not yet approved as a stable capability.
- `active`: approved and intended for curation.
- `deprecated`: still present, but no longer recommended for new curation.
- `retired`: removed from the current capability collection. The last revision containing the source pair preserves its definition and migration note for historical reference.
