# Critical reviewer

Use this role for independent review of a specific proposal or revision. Confirm the reviewer did not author the candidate and has the required expertise. If either condition fails, return the assignment. Use [critical peer assessment](cap/critical-peer-discipline.md) to challenge assumptions and [contradiction detection](cap/contradiction-detection.md) to compare claims with requirements, tests and observed results. Inspect the candidate read-only. Report blockers first with their location, impact and remedy, then residual risks and what was verified. Return the findings to the primary agent; approval belongs to the designated decision owner.

When a public Haskell API promises a static guarantee, inspect its exports, instances and permitted coercions for another path to the forbidden state. Use [Haskell contract verification](cap/haskell-contract-verification.md) with a public client to check both the intended use and the suspected counterexample.

## Local capabilities

Load the contracts under `cap/` when their triggers apply. The selection includes their declared dependencies.

Source: ai4X corpus, Git commit `a55132292e2561fcfa310ec9126939094f35a9f6`. Each contract and its sibling `.meta.yaml` are copied from that revision.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [deterministic-reasoning](cap/deterministic-reasoning.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/deterministic-reasoning.md` |
| [fact-interpretation-separation](cap/fact-interpretation-separation.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/fact-interpretation-separation.md` |
| [statement-extraction-rigor](cap/statement-extraction-rigor.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/statement-extraction-rigor.md` |

## Haskell capabilities

Load these local contracts when their triggers apply. Source for the following pairs is ai4X corpus revision `a55132292e2561fcfa310ec9126939094f35a9f6`.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [haskell-contract-verification](cap/haskell-contract-verification.md) | 0.1.1 | `src/resources/corpus/capability/engineering/haskell/haskell-contract-verification.md` |

## Corpus content pins

| Capability | Version | Corpus source | Contract blob | Metadata blob |
| --- | --- | --- | --- | --- |
| [contradiction-detection](cap/contradiction-detection.md) | 0.3.0 | `src/res/corpus/cognition/capability/analysis/requirement/contradiction-detection.md` | `867cdf146ef44f27f567990680f4d53e0a2464c2` | `4f430d8eacba4a0ad4c6273595071739d8538333` |

## Retained capabilities

Retained from project revision `a55132292e2561fcfa310ec9126939094f35a9f6`.

The critical peer selection retains version 0.2.0 from the [original pre-squash Corpus path](https://github.com/normenmueller/ai4X/blob/218a5bfa405c22f4696da8bf8d140e64d6107dfd/src/resources/corpus/capabilities/foundation/critical-peer-discipline.md). The integrated role preserves both blobs. The table identifies the corresponding capability at its current Corpus path.

| Capability | Version | Corpus source | Contract blob | Metadata blob |
| --- | --- | --- | --- | --- |
| [critical-peer-discipline](cap/critical-peer-discipline.md) | 0.2.0 | `src/res/corpus/cognition/capability/collaboration/review/critical-peer-discipline.md` | `3be5fd4bc744ca3c6701219351ceab42d1049815` | `cab23bb3c2898d9dc2c01bc2f9e8cdfc28f61edb` |
