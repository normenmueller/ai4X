# Project architecture

Codex CLI and GitHub Copilot CLI are two entry points to the same project rules. Consider a patch aimed at the wrong worktree. The acceptance case requires the target files to remain unchanged on each host. A successful test on one host leaves the other host's result open. A future Kiro integration would face the same test. See [host facades](../../../.ai4x/context/architecture.md#host-facades).

For a product workflow that permits one retry, a Dhall declaration could describe the states, transitions and retry limit. Haskell could validate the destinations and decide whether a failed check leads to another attempt or a stop. The [Python worktree verifier](../../../util/repository/verify-delivery.py) illustrates a repository tool that inspects Git's checkout facts. See the [formal product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary) and [repository tooling decision](../../../.ai4x/context/architecture.md#repository-tooling-and-product-semantics).

The [architecture proposal](architecture-proposal.md) records the boundaries, alternatives and reasoning discussed for [issue #81](https://github.com/normenmueller/ai4X/issues/81). Its proposed repository layout and authority rules belong to that design stage. Consult the [current architecture context](../../../.ai4x/context/architecture.md) for the adopted boundaries.

## How we choose between Markdown and JSON

[Hybrid Project Memory and Corpus](structured-data.md) explains where to find each fact, how Markdown, JSON, Dhall and Haskell work together, and how to reproduce the checks.

## Who moved the Story to Ready?

Imagine two Stories side by side on the ai4X board. Both show **Ready**. Can Gertrud start work on either one?

| What GitHub records | What Gertrud can conclude |
| --- | --- |
| The Product Owner personally moved the Story from Refinement to Ready. | The move authorizes the agreed implementation. Check the scope and dependencies before starting. |
| An agent moved the Story after reading a comment saying “Ready”. | The required personal move is missing. Leave the Story untouched. |
| Only another board’s history is available, or the relevant event is missing. | The decision is unverified. Stop and explain which evidence is missing. |

The [offline checker](../../../.ai4x/utl/check_policy.py) validates the [rule and accounts](../../../.ai4x/governance/work-authority.json). The [Ready reader](../../../.ai4x/utl/check_ready.py) checks what GitHub recorded. Immediately before a Story start, follow the [start instructions](../../../.ai4x/governance/work-authority.md#start-a-story) and pass the Issue number as digits, for example `python -B .ai4x/utl/check_ready.py 256`.

For [Story #256](https://github.com/normenmueller/ai4X/issues/256), GitHub recorded the PO moving the item from Refinement to Ready at 23:50:11 UTC on 22 December 2026. Gertrud then moved it to In progress. The original decision remains in the history. Checking the Story again at that point correctly refuses a second start.

The reader checks the open Story and board, then follows the latest status event back to the current membership. Removing and adding an Issue creates a new membership. A previous decision cannot carry over. The reader pages through history and stops if labels or board memberships exceed its single page of 100 each. A positive result requires two matching observations of the board item and its status history back to the latest addition. GitHub reports the acting account and whether a workflow automated the move. Those fields cannot prove who operated an account. Stop if delegation is known or the evidence is unclear.

GitHub can record the board item and its addition in different seconds. The reader accepts a one-second delay only when the same GitHub project bot created the item, added it and set its first status to Inbox or, historically, Backlog. The addition and initial status must share a timestamp. This cross-check concerns board membership only. The personal Ready decision still requires its own evidence.

| Exit | Result | Next action |
| --- | --- | --- |
| 0 | Matching GitHub evidence, including separate board item and event IDs, account, time, stages and automation flag | Check scope, dependencies and any contrary evidence before acting. |
| 1 | Observed state or transition fails the rule | Leave the Story untouched. |
| 2 | Invalid input, missing access, incomplete or conflicting evidence | Report the gap and stop. |

For an Issue admitted from Inbox, the reader also checks the [earlier admission](../../../.ai4x/governance/work-authority.md#capture-and-admit-an-issue) and the structure of its PO summary. People assess whether that summary explains the outcome. The reader never changes GitHub or saves a decision. A greeting does not invoke it. Run the synthetic cases with `python -B util/repository/tst/test-ready.py` in the same environment.

## What can a version do?

Imagine seeing `init` in the help text. Before recommending it, compare the [parser](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/src/lib/AI4X/CLI/Options.hs) and [tests](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/tst/Main.hs) with an actual run of that revision. At [the tested revision](https://github.com/normenmueller/ai4X/commit/96c240bff558b814c24a31dc722b11fd9104006f), `ai4x --version` reports the version. The overview lists `init`, but the parser rejects it. The [design](#how-the-cli-uses-the-library) explains the intended workflow.

## How the CLI uses the library

The planned `init` and `inject` workflows belong in the library so other applications can reuse them. For example, an IDE could show the same change plan as the CLI and apply it after the user approves. Both would use the same checks to protect local edits. Each application supplies its own interface.

- **`init` starts a new project.** The operation checks that the target is empty, then sets up `.ai4x/` for the selected Portfolio agent and revision. Core supplies shared types such as identifiers. Each adapter renders the entry files its host reads. [New-project example](https://github.com/normenmueller/ai4X/issues/226)
- **`inject` adds an agent to an existing project.** The adapters render the proposed host entries. The operation compares them with the current files and shows the exact changes. It uses Core’s content digests to detect edits since preview and applies only the approved changes to the reviewed state. A conflicting project rule stays in place until the owner resolves it. [Existing-project example](https://github.com/normenmueller/ai4X/issues/225)
