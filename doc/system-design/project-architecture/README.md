# Project architecture

Codex CLI and GitHub Copilot CLI are two entry points to the same project rules. Consider a patch aimed at the wrong worktree. The acceptance case requires the target files to remain unchanged on each host. A successful test on one host leaves the other host's result open. A future Kiro integration would face the same test. See [host facades](../../../.ai4x/context/architecture.md#host-facades).

For a product workflow that permits one retry, a Dhall declaration could describe the states, transitions and retry limit. Haskell could validate the destinations and decide whether a failed check leads to another attempt or a stop. The [Python worktree verifier](../../../util/repository/verify-delivery.py) illustrates a repository tool that inspects Git's checkout facts. See the [formal product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary) and [repository tooling decision](../../../.ai4x/context/architecture.md#repository-tooling-and-product-semantics).

The [architecture proposal](architecture-proposal.md) records the boundaries, alternatives and reasoning discussed for [issue #81](https://github.com/normenmueller/ai4X/issues/81). Its proposed repository layout and authority rules belong to that design stage. Consult the [current architecture context](../../../.ai4x/context/architecture.md) for the adopted boundaries.

## Who moved the Story to Ready?

Imagine two Stories side by side on the ai4X board. Both show **Ready**. Can Gertrud start work on either one?

| What GitHub records | What Gertrud can conclude |
| --- | --- |
| The Product Owner personally moved the Story from Refinement to Ready. | The move authorizes the agreed implementation. Check the scope and dependencies before starting. |
| An agent moved the Story after reading a comment saying “Ready”. | The required personal move is missing. Leave the Story untouched. |
| Only another board’s history is available, or the relevant event is missing. | The decision is unverified. Stop and explain which evidence is missing. |

The board shows where a Story is now. Its history shows how it got there. To check a decision yourself, open the Issue, find the latest status change for the same project and check that the move was manual. Compare the actor and both stages with the [project rule](../../../.ai4x/governance/work-authority.md#atomic-work-unit-authority). Check that no later action has superseded it.

A structured rule can describe what to look for. Here is an illustrative fragment.

```json
{
  "from": "Refinement",
  "to": "Ready",
  "actor": "product-owner",
  "manual": true,
  "authorizes": ["implementation"]
}
```

All three rows use the same rule. A schema can check the fields in this example. Only the history of the particular Story can tell us who performed the move. Even a perfectly formatted reference could point to a decision that never happened.

The same distinction applies to a capability. A reader uses its Markdown description to decide whether it fits the task. A program reads its metadata to identify dependencies. In the [hybrid design](../../../.ai4x/context/hybrid-project-memory.md), JSON is the target format for that metadata. Existing YAML sources remain in use during migration. You can perform the history check above directly in GitHub.

## How the CLI uses the library

The planned `init` and `inject` workflows belong in the library so other applications can reuse them. For example, an IDE could show the same change plan as the CLI and apply it after the user approves. Both would use the same checks to protect local edits. Each application supplies its own interface.

- **`init` starts a new project.** The operation checks that the target is empty, then sets up `.ai4x/` for the selected Portfolio agent and revision. Core supplies shared types such as identifiers. Each adapter renders the entry files its host reads. [New-project example](https://github.com/normenmueller/ai4X/issues/226)
- **`inject` adds an agent to an existing project.** The adapters render the proposed host entries. The operation compares them with the current files and shows the exact changes. It uses Core’s content digests to detect edits since preview and applies only the approved changes to the reviewed state. A conflicting project rule stays in place until the owner resolves it. [Existing-project example](https://github.com/normenmueller/ai4X/issues/225)
