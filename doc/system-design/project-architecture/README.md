# Project architecture

Codex CLI and GitHub Copilot CLI are two entry points to the same project rules. Consider a patch aimed at the wrong worktree. The acceptance case requires the target files to remain unchanged on each host. A successful test on one host leaves the other host's result open. A future Kiro integration would face the same test. See [host facades](../../../.ai4x/context/architecture.md#host-facades).

For a product workflow that permits one retry, a Dhall declaration could describe the states, transitions and retry limit. Haskell could validate the destinations and decide whether a failed check leads to another attempt or a stop. The [Python verifier proposed in PR #230](https://github.com/normenmueller/ai4X/pull/230) illustrates a repository tool that inspects Git's checkout facts. See the [formal product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary) and [repository tooling decision](../../../.ai4x/context/architecture.md#repository-tooling-and-product-semantics).

The [architecture proposal](architecture-proposal.md) records the boundaries, alternatives and reasoning discussed for [issue #81](https://github.com/normenmueller/ai4X/issues/81). Its proposed repository layout and authority rules belong to that design stage. Consult the [current architecture context](../../../.ai4x/context/architecture.md) for the adopted boundaries.
