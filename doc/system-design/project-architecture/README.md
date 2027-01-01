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

The [host-independent design principle](../../principles.md#the-eight-principles) gives us a rule for every adapter.

> **Define once in ai4X. Apply consistently across AI hosts. Specialize only where necessary.**

The **Operating Model** defines how the team collaborates, how work proceeds and who may decide. In the diagram, follow a request for test cases from the shared rules to either client. You speak to Gertrud in both. The client can change how she obtains the Testing profile. It cannot change who decides which import policy to adopt.

```mermaid
flowchart TB
    subgraph model["ai4X Operating Model"]
        direction LR
        collaboration["Collaboration<br/>Who works together?"]
        work["Work management<br/>What happens next?"]
        governance["Governance<br/>Who decides?"]
    end
    model --> rules["Project Memory · .ai4x/<br/>Task assignments, roles and methods"]
    rules --> check["Shared workflow and checks<br/>Resolve the role and verify prerequisites"]
    check --> port["Shared host contract<br/>Entry instructions and required checks"]
    port --> codex["Codex adapter"]
    port --> copilot["Copilot adapter"]
    port -.-> future["Future adapter"]
    codex --> root["AGENTS.md"]
    copilot --> supplement[".github/copilot-instructions.md"]
    codex --> depth[".codex/ delegation checks"]
    copilot --> worker[".github/ hooks and worker"]
    depth --> cx["Codex CLI"]
    worker --> cp["Copilot CLI"]
    root --> cx
    root --> cp
    supplement --> cp
```

The arrows show which rules and files the clients share. At runtime the client calls the project reader. Adding a host means translating the same contract and demonstrating the same behavior on that host. If a required capability is unavailable, the team must tell you where work stopped.

A **host facade** is the set of files through which one AI host discovers the project. Its **adapter** translates the shared entry contract into that host's file paths and loading instructions. Gertrud, the seven specialist profiles and their decision rights have one owner in the project's `.ai4x/` directory.

The adapters are part of the ai4X product. The Corpus supplies reusable knowledge such as capabilities and governance. A generated facade belongs to the project that uses it. Keeping host-specific paths, formats and tool choices in the adapters lets a new host use the same team without copying its rules into the Corpus.

The Codex adapter writes the shared entry to `AGENTS.md` in plain Markdown. [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) loads it alongside `.github/copilot-instructions.md`. The Copilot adapter tells the host to read startup files in order and use a permitted command tool for specialist assignments, including follow-ups. If the root entry is absent or a required reader is unavailable, the host must stop. Check the combined instructions for each host and verify its actual tool calls separately.

In a local test with Copilot CLI 1.0.129, two different files that shared a block of instructions sent that block twice in the first model request. An explicit `@../AGENTS.md` import also sent it twice. Two identical files produced one copy, but left no place for Copilot-specific guidance. The short supplement preserved that guidance and sent the status command once. The test measured the request before any tool call. It could not establish which action a model would choose.

The [port](../../../src/lib/project/src/AI4X/Project/Internal/Host.hs) takes the ordered startup paths and shared guidance. Each adapter is a pure function that returns one or more files. [Template assembly](../../../src/lib/project/src/AI4X/Project/Internal/TemplateEmbed.hs) combines the selected adapters with the project's resources at build time. It checks paths and collisions, sorts the files and includes their contents in the release identity. To add a host, implement its adapter, register it in the build and run the [contract tests](../../../src/lib/project/tst/TemplateTest.hs) and the same fresh-session cases on that host. Static registration keeps a project independent of plugin discovery at runtime.

### Delegating one contribution

Suppose you ask Gertrud to have someone write a function and someone else check it. Both contributors report directly to Gertrud. She gives the second person the first contribution verbatim and checks who returned each result. A specialist needing help returns the gap to Gertrud.

Suppose you asked for `valid(packet, expected)` and the author returned `validate(packet, expected)`. Both agents could agree on the new name and still miss your requirement. Gertrud checks the brief and the result against your original request. The reviewer gets the original criteria alongside the exact code.

A **hook** is a local check the host can run at a particular event. Review the project scripts before trusting a checkout. Start the client in the project root and keep the checkout stable. For each assignment the [shared reader](../../../src/lib/project/status.py) reads the current root entry, startup files and collaboration rules. The brief carries the task, scope, criteria and evidence. The check returns no partial packet on missing, indirect or invalid input. Its 32 KiB limit keeps oversized instructions from turning into a preview.

- **Codex CLI.** The [project configuration](../../../.codex/config.toml) limits native delegation to one level. The [hooks](../../../.codex/hooks.json) require the shipped two-line configuration unchanged, check the sources before a start and deliver the complete packet at child startup. The child runs the task check itself. Codex may also load the same root entry through normal discovery. The extra copy protects against stale or shortened inherited instructions. Review the hooks in [`/hooks`](https://developers.openai.com/codex/hooks/) and trust them only after inspecting [their code](../../../.codex/delegate.py).
- **GitHub Copilot CLI.** A [pre-tool hook](../../../.github/hooks/delegate.json) checks the receiver before the call. The [adapter](../../../.github/hooks/delegate.py) adds the packet, the current task result and the methods linked from the profile with their prerequisites to the original brief for a synchronous [worker](../../../.github/agents/ai4x-worker.agent.md). This worker has [no tools](https://docs.github.com/en/copilot/reference/custom-agents-configuration). It can propose code or review supplied evidence. Gertrud performs authorized file operations and runs checks.

These checks cover native delegation in a trusted project. They grant no additional permissions, make no network calls, request no credentials and write no logs. The client can retain the conversation as usual. Client settings, competing agent definitions or a disabled hook can invalidate the boundary. [Hook timeouts in Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) can let a call proceed. If the required checks or the actual contribution cannot be confirmed, stop that work. A host hook cannot guarantee how a model interprets a request.

### Designing for mistakes

> Treat *it* as people … and people might be wrong … handle it.

A host can give the right answer after skipping a required check. In one [host-switch test](https://github.com/normenmueller/ai4X/pull/310#candidate-evidence), the assistant correctly described two ways to handle duplicate contacts even though it failed to open the Testing profile. The answer alone could not establish that the specialist’s instructions informed it.

For a greeting in a generated project, the shared entry requests one [local status check](../../../src/lib/project/status.py). The reader opens behavior, context and team instructions in order, validates the routes and all eight profiles, then reads the handoff. It returns the current instructions with their source paths, the adviser profile, the assignment list and the handoff as separate data. A failure returns no partial status. The [startup instructions](../../../src/res/skeleton/bare/BEHAVIOR.md) define how to interpret the result.

When you next ask for test cases, Gertrud identifies the requested deliverable. The [assignment table](../../../.ai4x/team.json) maps `test-cases` to Testing and its starting method. In a generated project, the same reader now runs with `--task test-cases`. It loads the current role profile and follows the method’s dependencies, checking each source and its metadata once. Missing files, conflicting versions or a cycle stop the check without returning a partial result. A new task needs no handoff lookup.

Suppose you ask which requirement needs clarification *before* writing test cases. The words “test cases” still appear, but the deliverable has changed. Gertrud should choose `refinement`, which loads Requirements. This distinction illustrates [typed separation of responsibilities](../../usp.md#typed-separation-of-responsibilities). A successful lookup establishes that the selected sources were available. Evaluating the choice and the resulting work still requires judgment. A required independent review also needs a different contributor.

The reader controls the order of its own work. The host still chooses whether to call it and how to use the result. Check the actual calls, the response and what remained untouched when evaluating a host. Repeat those checks when a host or its integration changes. If a necessary check fails, the person needs to know what is missing before relying on the result.

### How ai4X applies the same principle

ai4X uses the same assignment table and [task reader](../../../src/lib/project/status.py) for its own development. Its greeting has a different job because this repository tracks work on GitHub. ai4X uses its own [repository entry](../../../AGENTS.md) and [Copilot entry](../../../.github/copilot-instructions.md). The shared entry owns the startup order and [repository reader](../../../utl/repository/session-binding.py). The Copilot file adds tool and path guidance. The reader checks the checkout and resolves the GitHub return point. The repository maintains its entries separately from the generated template. Its GitHub binding stays local to ai4X. A freshly generated project starts with a local handoff and needs no GitHub account.

## How the CLI uses the library

The CLI handles arguments and displays the result. In the [new-project workflow](https://github.com/normenmueller/ai4X/issues/226), the library checks the target before writing. If the target is non-empty, the operation stops and leaves the target unchanged. Otherwise, it creates the project structure, including `.ai4x/`, `doc/`, `src/`, `utl/` and a `README.md` that introduces the team and the decisions left to the project. Host adapters provide the entry files for Codex CLI and GitHub Copilot CLI. An IDE could call the same library operation.

Creating the project gives the team no permission to begin work. [Adopting or updating an existing project](https://github.com/normenmueller/ai4X/issues/225) is a separate design question beyond v0.1.
