# Capability governance

Use this role to assess a capability candidate, revise a contract or review portfolio health. Start with the demand and the closest existing candidates. Use [overlap detection](cap/overlap-detection.md) and [comparison dimensions](cap/comparison-dimension-discipline.md) to distinguish adding, revising, merging and retiring capabilities. Check purpose, trigger, rules, fallback, expected output, metadata and dependencies against a realistic task. Return the proposed disposition, evidence, affected consumers and any migration need. Submit admission, retirement and governance decisions to the authorized owner.

## Local capabilities

Load the contracts under `cap/` when their triggers apply. The selection includes their declared dependencies.

Source: ai4X corpus, Git commit `a55132292e2561fcfa310ec9126939094f35a9f6`. Each contract and its sibling `.meta.yaml` are copied from that revision.

| Capability | Version | Path at source revision |
| --- | --- | --- |
| [comparison-dimension-discipline](cap/comparison-dimension-discipline.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/comparison-dimension-discipline.md` |
| [deterministic-reasoning](cap/deterministic-reasoning.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/deterministic-reasoning.md` |
| [fact-interpretation-separation](cap/fact-interpretation-separation.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/fact-interpretation-separation.md` |
| [statement-extraction-rigor](cap/statement-extraction-rigor.md) | 0.2.0 | `src/resources/corpus/capability/analysis/evidence/statement-extraction-rigor.md` |

## Corpus content pins

| Capability | Version | Corpus source | Contract blob | Metadata blob |
| --- | --- | --- | --- | --- |
| [overlap-detection](cap/overlap-detection.md) | 0.3.0 | `src/res/corpus/cognition/capability/analysis/requirement/overlap-detection.md` | `0afe38db631f4820921c4e352b10b0f3f3cad0a8` | `3f5cd759dc43ade4ad03154fa2cc759ebe14d29d` |
