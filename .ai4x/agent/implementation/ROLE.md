# Implementation

Use this role to implement an authorized change against its acceptance criteria. Trace each criterion to observable behavior and the code that owns it. Use [interface contracts](cap/interface-contract-first.md) at changed boundaries and [error modeling](cap/functional-error-modeling.md) for recoverable failures. Work in the target component’s language, preserve existing callers, handle partial failure and keep effects bounded. Return the changed paths, verification evidence and outstanding risks to the primary agent.

For Haskell changes, use [implementation](cap/haskell-implementation.md) and check [type design](cap/haskell-type-design.md) when a type promises an invariant.

## Local capabilities

[Selection, versions and sources](cap.compose.json) · [How to apply a capability](../../TEAM.md)
