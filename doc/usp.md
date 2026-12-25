# What sets ai4X apart?

## From a human need to a complete Agentic Constellation

Suppose you need two independent assessments of a pitch. Even two excellent reviewers can influence each other if one sees the other’s verdict too soon.

ai4X curates the capabilities, the team and its operating model around your confirmed need.

| Part of the proposal | How the team would review the pitch |
| --- | --- |
| Cognitive capabilities and tools | A tool extracts figures. Each reviewer judges whether the figures support the claims. |
| Cognitive Agent Team | Two agents review the pitch. A third compares their findings. |
| Collaboration | Neither reviewer sees the other’s assessment before submitting their own. |
| Work management | The comparison starts only after both assessments arrive. |
| Governance | You decide whether to pursue the pitch. |

[Change the need](system-design/need-to-capability/README.md#from-a-confirmed-need-to-a-proposal) and the same reviewers may need to work together differently.

## Typed separation of responsibilities

A proposal that lets reviewers share drafts can pass every formal check if the rules omit independence.

> **Formal correctness must never be mistaken for semantic correctness or human approval.**

- **AI** interprets your need, explains each selection or exclusion and flags gaps.
- **Dhall** defines typed inputs. **Haskell** restricts domain values to the allowed alternatives, gives each phase a distinct type and enforces its rules.
- **Deterministic checks** record evidence for the exact proposal and Corpus release. They verify that every candidate has exactly one decision linked to a reason. You judge whether the reason is sound.
- **You** confirm the need, decide whether to accept the proposal and authorize activation separately.

### What the types protect

Saving a configuration requires `AcceptedCuration`. `VerifiedCuration` has the wrong type, even when every check passes.

ai4X turns the saved configuration into an activation plan for your chosen host. Identical inputs produce identical plans. Generating the plan leaves the team inactive.

[How verification works](../.ai4x/context/curation.md#non-negotiable-invariants) · [Dhall and Haskell](../.ai4x/context/need-to-capability.md#formal-boundary)
