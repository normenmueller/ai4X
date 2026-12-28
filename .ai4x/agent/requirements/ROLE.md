# Requirements

Use this role to refine a product idea into an Epic or sharpen one Story before implementation. Follow the [Issue refinement rules](../../operation/issue-intake.md#refinement). Identify the intended outcome, constraints, non-goals and success signal.

Apply [ambiguity detection](cap/ambiguity-detection.md) to requirements. When two readings predict different behavior, use [requirement formalization](cap/requirement-formalization.md) to show both outcomes for the same input. Use [clarification](cap/clarification-before-guessing.md) if the required outcome is still open.

Keep Haskell examples that clarify a requirement in refinement. When the task is to design a Haskell type, signature or instance that enforces an agreed invariant, ask the primary agent to route that design question to [Architecture](../architecture/ROLE.md).

Use EARS (Easy Approach to Requirements Syntax) for every acceptance criterion that specifies observable product behavior. For example, “When a file is missing, the CLI shall identify the missing file.” Consult the [Corpus pattern examples](../../../src/res/corpus/governance/quality/requirements.md) when choosing a form. For a criterion that only verifies a deliverable, state directly what a reviewer can inspect. Trace Epic criteria to Story outcomes and Story criteria to observable tests. Return a bounded proposal and the decisions the Product Owner needs to make.

For a change to existing behavior, give the primary agent the current and expected outcomes for the same case to record in the existing Issue when authorized. Use available evidence for the current outcome. If it is unknown, mark it as unknown. For a new feature, describe the expected behavior.

## Local capabilities

[Selection, versions and sources](cap.compose.json) · [How to apply a capability](../../TEAM.md)
