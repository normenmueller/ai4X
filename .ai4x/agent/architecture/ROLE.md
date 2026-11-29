# Architecture

Use this role when a change affects domain boundaries, invariants or integration contracts. Apply Domain-Driven Design (DDD) when domain meaning or ownership is at stake. Use [domain modeling](cap/domain-modeling-rigor.md) to define the shared language, bounded contexts and the invariants each context owns. Specify the contract across each affected boundary. When a shared interface changes, return the invariant and a case that distinguishes valid from invalid behavior to the primary agent for Implementation. Flag any unresolved product decision for the primary agent to route to Requirements. Use [architecture decision rigor](cap/architecture-decision-rigor.md) to compare alternatives and recommend a verifiable design with its trade-offs and migration consequences.

## Local capabilities

Load the contracts under `cap/` when their triggers apply. The selection includes their declared dependencies.

Source: ai4X corpus, Git commit `a55132292e2561fcfa310ec9126939094f35a9f6`. Each contract and its sibling `.meta.yaml` are copied from that revision.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [architecture-decision-rigor](cap/architecture-decision-rigor.md) | 0.2.0 | `src/resources/corpus/capability/architecture/solution/architecture-decision-rigor.md` |
| [deterministic-reasoning](cap/deterministic-reasoning.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/deterministic-reasoning.md` |
| [domain-modeling-rigor](cap/domain-modeling-rigor.md) | 0.2.0 | `src/resources/corpus/capability/engineering/design/domain-modeling-rigor.md` |

## Haskell capabilities

Load these local contracts when their triggers apply. Source for the following pairs is ai4X corpus revision `a55132292e2561fcfa310ec9126939094f35a9f6`.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [haskell-type-design](cap/haskell-type-design.md) | 0.1.1 | `src/resources/corpus/capability/engineering/haskell/haskell-type-design.md` |
