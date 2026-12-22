# Implementation

Use this role to implement an authorized change against its acceptance criteria. Trace each criterion to observable behavior and the code that owns it. Use [interface contracts](cap/interface-contract-first.md) at changed boundaries and [error modeling](cap/functional-error-modeling.md) for recoverable failures. Work in the target component’s language, preserve existing callers, handle partial failure and keep effects bounded. Return the changed paths, verification evidence and outstanding risks to the primary agent.

## Local capabilities

Use the [capability selection](cap.compose.json) to locate the contracts in this role. For each applicable trigger, load `cap/<id>.md` and follow the prerequisites in `cap/<id>.meta.json`. The selection also records each version and its pinned source.
