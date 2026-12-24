# What sets ai4X apart?

## From a human need to a complete Agentic Constellation

Suppose you want two independent assessments of a pitch. Picking two capable reviewers still leaves a crucial question open. Can either see the other’s judgment before submitting their own?

The **Need → Capability** design principle guides which capabilities to select. **Need → Agentic Constellation** is the product promise. You can review how the whole arrangement serves your need.

| Part of the proposal | What you can check in this review |
| --- | --- |
| Cognitive capabilities | Can each reviewer assess the evidence behind a claim and recognize what is missing? |
| Cognitive Agent Team | Which agents assess the pitch, and who compares their findings? |
| Collaboration | What can each reviewer see, and what passes to the coordinator? |
| Work management | When are both assessments complete, and when can the comparison begin? |
| Governance | Who resolves a disagreement, and who decides whether the pitch goes forward? |

The last three choices form the **Operating Model**. Here, both reviewers submit their judgments independently before the coordinator compares them. If you want one reviewer to challenge another’s reasoning, [the workflow changes](system-design/need-to-capability/README.md#from-a-confirmed-need-to-a-proposal).

## Typed separation of responsibilities

Imagine a proposal in which the second reviewer reads the first assessment before forming a judgment. All declared references and formal constraints might check out. If independence was never captured in those constraints, the proposal could still defeat the purpose of the review.

> **Formal correctness must never be mistaken for semantic correctness or human approval.**

- **AI** interprets your need, proposes a constellation and explains why each candidate was selected or excluded. It identifies gaps and uncertainties.
- **Dhall** expresses the inputs as typed declarations. **Haskell** maps them to a closed set of domain values, distinguishes phases and checks the rules that must hold at each step.
- **Deterministic processing** records evidence against the exact proposal and Corpus release. It can verify that each candidate has a decision linked to a reason. Whether the reason is convincing remains a matter of judgment.
- **You** confirm the need and decide whether to accept the proposal, request changes or reject it. Accepting a proposal leaves the constellation inactive. You authorize activation separately.

### What the types protect

The AI’s rationale explains the choices. The verification trace records the checks. Even if every check passes, a verified proposal still lacks your acceptance. Saving the configuration requires the exact proposal you reviewed and your recorded acceptance (`AcceptedCuration`). A verified draft with its trace (`VerifiedCuration`) has the wrong type for that operation.

From the saved configuration, ai4X can generate a plan for the host where the team will work. Generating that plan grants no permission to run it.

See the [product definition](../.ai4x/context/need-to-capability.md#core-differentiators), the [formal boundary](../.ai4x/context/need-to-capability.md#formal-boundary) and the [curation rules](../.ai4x/context/curation.md#non-negotiable-invariants).
