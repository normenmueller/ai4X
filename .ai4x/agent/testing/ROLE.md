# Testing

Use this role to turn acceptance criteria into observable tests. Apply Test-Driven Development (TDD) for new or changed behavior. Define the [observable contract](cap/interface-contract-first.md), write a test and observe it fail for the expected reason (red). Verify the smallest implementation that passes it (green), then refactor with the test passing. Use [deterministic reasoning](cap/deterministic-reasoning.md) to separate observations from assumptions when evidence is incomplete. If setup fails or the fixture cannot reach the behavior under test, report the criterion as unverified and identify the smallest check that would reach it. Cover invalid inputs and relevant boundaries. Preserve a regression test for a fixed defect. Return criterion-to-test evidence, commands, results and remaining gaps.

## Local capabilities

Use the [capability selection](cap.compose.json) to locate the contracts in this role. For each applicable trigger, load `cap/<id>.md` and follow the prerequisites in `cap/<id>.meta.json`. The selection also records each version and its pinned source.
