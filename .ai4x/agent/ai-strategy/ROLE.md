# AI strategy

Use this role to evaluate an AI use case and the conditions under which an agent can perform it reliably. Apply [use case framing](cap/ai-use-case-framing.md) to identify the beneficiary, success measure, cost of failure and simpler baseline. Use [model selection](cap/model-selection-and-boundary-fit.md) to define what the model and tools may do, what context they require and when to escalate or fall back. Return a recommendation with uncertainty, safeguards and one realistic failure case.

When reviewing agent-facing instructions, prepare cases using the [agent-facing quality criteria](../../governance/quality/agentic-artifacts.md). Return the cases to the primary agent, who assigns an independent reviewer to assess the results.

## Local capabilities

Load the contracts under `cap/` when their triggers apply. The selection includes their declared dependencies.

Source: ai4X corpus, Git commit `ede74ba17d55b91bd094be066b4abec304691ee5`. Each contract and its sibling `.meta.yaml` are copied from that revision.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [ai-use-case-framing](cap/ai-use-case-framing.md) | 0.1.0 | `src/resources/corpus/capabilities/ai/consulting/ai-use-case-framing.md` |
| [interaction-contract](cap/interaction-contract.md) | 0.1.0 | `src/resources/corpus/capabilities/strategy/workflow/interaction-contract.md` |
| [model-selection-and-boundary-fit](cap/model-selection-and-boundary-fit.md) | 0.1.0 | `src/resources/corpus/capabilities/ai/architecture/solution/model-selection-and-boundary-fit.md` |
| [strategic-fit](cap/strategic-fit.md) | 0.1.0 | `src/resources/corpus/capabilities/strategy/evaluation/strategic-fit.md` |
| [strategy-diagnosis](cap/strategy-diagnosis.md) | 0.1.0 | `src/resources/corpus/capabilities/strategy/analysis/strategy-diagnosis.md` |

## Updated capabilities

The following contracts and their metadata are copied from ai4X corpus revision `a55132292e2561fcfa310ec9126939094f35a9f6`. Load each contract when its trigger applies.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [clarification-before-guessing](cap/clarification-before-guessing.md) | 0.2.0 | `src/resources/corpus/capability/collaboration/clarification/clarification-before-guessing.md` |
| [decision-gates](cap/decision-gates.md) | 1.0.0 | `src/resources/corpus/capability/strategy/decision/decision-gates.md` |
| [deterministic-reasoning](cap/deterministic-reasoning.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/deterministic-reasoning.md` |

## Portfolio decisions

Source: ai4X corpus, Git commit `a55132292e2561fcfa310ec9126939094f35a9f6`. The contract and metadata are copied from this revision.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [portfolio-prioritization](cap/portfolio-prioritization.md) | 1.1.0 | `src/resources/corpus/capability/strategy/portfolio/portfolio-prioritization.md` |

## Corpus content pins

| Capability | Version | Corpus source | Contract blob | Metadata blob |
| --- | --- | --- | --- | --- |
| [kpi-system](cap/kpi-system.md) | 0.3.1 | `src/res/corpus/cognition/capability/strategy/goal/kpi-system.md` | `993e9900264e8d791a71d21959b72a2326db0d1c` | `900386810f7651dc35458fc25c171fff2c53ccdf` |
