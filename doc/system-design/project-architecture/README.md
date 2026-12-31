# Project architecture

Codex CLI and GitHub Copilot CLI are two entry points to the same project rules. Consider a patch aimed at the wrong worktree. The acceptance case requires the target files to remain unchanged on each host. A successful test on one host leaves the other host's result open. A future Kiro integration would face the same test. See [host facades](../../../.ai4x/context/architecture.md#host-facades).

For a product workflow that permits one retry, a Dhall declaration could describe the states, transitions and retry limit. Haskell could validate the destinations and decide whether a failed check leads to another attempt or a stop. The [Python worktree verifier](../../../utl/repository/verify-delivery.py) illustrates a repository tool that inspects Git's checkout facts. See the [formal product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary) and [repository tooling decision](../../../.ai4x/context/architecture.md#repository-tooling-and-product-semantics).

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

For an Issue admitted from Inbox, the reader also checks the [earlier admission](../../../.ai4x/governance/work-authority.md#capture-and-admit-an-issue) and the structure of its PO summary. People assess whether that summary explains the outcome. The reader never changes GitHub or saves a decision. A greeting does not invoke it. Run the synthetic cases with `python -B utl/repository/tst/test-ready.py` in the same environment.

## What can a version do?

Imagine seeing `init` in the help text. Before recommending it, compare the [parser](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/src/lib/AI4X/CLI/Options.hs) and [tests](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/tst/Main.hs) with an actual run of that revision. At [the tested revision](https://github.com/normenmueller/ai4X/commit/96c240bff558b814c24a31dc722b11fd9104006f), `ai4x --version` reports the version. The overview lists `init`, but the parser rejects it. The [design](#how-the-cli-uses-the-library) explains the intended workflow.

## What a new project inherits

**Design goal for v0.1**

Start a new project with the proven operating model of ai4X, without prior scouting or curation.

The [planned `ai4x spawn --bare` command](https://github.com/normenmueller/ai4X/issues/106) will give you Gertrud and the seven specialists who work on ai4X. Your **Project Memory** in `.ai4x/` describes their roles, how they collaborate and when they ask for review. Your project starts with its own history and decisions. You choose whether to connect GitHub or GitLab.

Each release identifies the CLI, library and Portfolio versions it combines. Imagine two releases with the same CLI. The second improves how the team records an open decision before a session ends. A project created from that release inherits the improvement. Existing projects keep their own rules.

## Host facades

A **host facade** is the set of files through which one AI host discovers the project. Its **adapter** translates the shared entry contract into that host's file paths and loading instructions. Gertrud, the seven specialist profiles and their decision rights have one owner in the project's `.ai4x/` directory.

For example, the Codex adapter writes plain Markdown to `AGENTS.md`. The Copilot adapter writes `.github/copilot-instructions.md` and tells Copilot how to read the same files with its text viewer. Copilot can find both entries. It should perform the sequence once.

The [port](../../../src/lib/project/src/AI4X/Project/Internal/Host.hs) takes the ordered startup paths and shared guidance. Each adapter is a pure function that returns one or more files. [Template assembly](../../../src/lib/project/src/AI4X/Project/Internal/TemplateEmbed.hs) combines the selected adapters with the project's resources at build time. It checks paths and collisions, sorts the files and includes their contents in the release identity. To add a host, implement its adapter, register it in the build and run the [contract tests](../../../src/lib/project/tst/TemplateTest.hs) and the same fresh-session cases on that host. Static registration keeps a project independent of plugin discovery at runtime.

A greeting illustrates the separation. Both adapters direct the host to the same [local status reader](../../../src/lib/project/status.py). It checks the current routing and each role file before opening the handoff. A directory can outlive a deleted profile. If the file is absent, the reader reports the missing path and returns no status. The host must stop on failure. The [startup instructions](../../../src/res/skeleton/bare/BEHAVIOR.md) define how to interpret a successful result and when to wait for the user. The check proves structural availability. Only a separate task can demonstrate that a specialist can do the work.

## How the CLI uses the library

The CLI handles arguments and displays the result. In the [new-project workflow](https://github.com/normenmueller/ai4X/issues/226), the library checks the target before writing. If the target is non-empty, the operation stops and leaves the target unchanged. Otherwise, it creates the project structure, including `.ai4x/`, `doc/`, `src/`, `utl/` and a `README.md` that introduces the team and the decisions left to the project. Host adapters provide the entry files for Codex CLI and GitHub Copilot CLI. An IDE could call the same library operation.

Creating the project gives the team no permission to begin work. [Adopting or updating an existing project](https://github.com/normenmueller/ai4X/issues/225) is a separate design question beyond v0.1.
