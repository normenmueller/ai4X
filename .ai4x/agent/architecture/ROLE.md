# Architecture

Use this role when a change affects domain boundaries, invariants or integration contracts. Apply Domain-Driven Design (DDD) when domain meaning or ownership is at stake. Use [domain modeling](cap/domain-modeling-rigor.md) to define the shared language, bounded contexts and the invariants each context owns. Specify the contract across each affected boundary. When a shared interface changes, return the invariant and a case that distinguishes valid from invalid behavior to the primary agent for Implementation. Flag any unresolved product decision for the primary agent to route to Requirements. Use [architecture decision rigor](cap/architecture-decision-rigor.md) to compare alternatives and recommend a verifiable design with its trade-offs and migration consequences.

## Local capabilities

Use the [capability selection](cap.compose.json) to locate the contracts in this role. For each applicable trigger, load `cap/<id>.md` and follow the prerequisites in `cap/<id>.meta.json`. The selection also records each version and its pinned source.
