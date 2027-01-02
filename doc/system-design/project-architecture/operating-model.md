# How the ai4X team works

Imagine you are importing contacts. You have chosen CSV, but you still need to decide what to do when an incoming ID already exists. In a project created with [`ai4x spawn --bare`](../../spawn.md), you can ask Gertrud the same question in either supported client.

> Contact 17 is Ada. The new row for ID 17 says Eve. Show me what each option would do. Leave the choice open.

**Skip** keeps Ada. **Update** changes the name on the existing contact to Eve. Neither example requires a second contact. You can compare the consequences before choosing a policy.

## Three parts of the Operating Model

The [ai4X concept](../need-to-capability/README.md) starts with a need and identifies the capabilities to address it. For v0.1, `--bare` supplies a team and a way of working together. The **Operating Model** answers three questions.

| Your question | What the team does |
| --- | --- |
| Who helps me? | **Collaboration.** Gertrud remains your principal adviser. She matches the result you need to one of seven specialist roles. You can ask for test cases without selecting an agent in the client. |
| Where do we pick up? | **Work management.** A saved handoff records the last result, current goal and next decision. Here those are CSV, importing contacts and how to handle duplicates. |
| Who decides? | **Governance.** You establish who can decide and approve work. Explaining the two outcomes leaves the choice with that person. |

## Switch clients without losing the decision

Ask Gertrud to save the handoff. Open the other client in the same folder and ask where you stand. The saved files carry the decision, even before a commit. For a fresh checkout, [include the handoff in the commit](../../spawn.md#switch-clients). Only saved project state travels with the files.

**Version Control** records changes to project files. **Issue Tracking** keeps track of tasks, requirements, bugs and their status. A project can use Git with a GitHub remote and choose Jira as its Issue Tracking System (ITS). Adding a remote leaves local handoffs in effect. It neither selects an issue tracker nor grants access to one.

On greeting, Gertrud checks the team and repeats the three saved sentences exactly. If you left the choice between skipping and updating duplicates open, switching clients should never introduce a third option.

A follow-up asking for test cases needs the current Testing profile and methods. Asking which requirement is ambiguous instead calls for Requirements, even if your question mentions test cases.

## How graphs and feedback loops help

**A dependency graph** connects a method to its prerequisites. For Testing, [Interface Contract First](../../../.ai4x/agent/testing/cap/interface-contract-first.meta.json) needs both domain modeling and a check of the boundaries between components. The [boundary check](../../../.ai4x/agent/testing/cap/abstraction-boundary-discipline.meta.json) also needs domain modeling. The [role checker](../../../src/lib/project/status.py) loads that shared dependency once per check. If a dependency is missing or leads back to itself, the check stops. You can fix the broken link before relying on an incomplete method.

**A feedback loop** keeps the original request in view. Suppose you asked for `valid(packet, expected)` and the author returned `validate(packet, expected)`. Gertrud compares the brief and the returned work with your request. She corrects a mistaken brief and withholds an unresolved mismatch. When a correction changes the draft, any required review must cover the revised version. The team follows this loop under its [collaboration rules](../../../.ai4x/coordination/collaboration.md). The reader checks files and dependencies. Judging whether the answer meets your request remains the team’s job.

## When a second agent is required

Gertrud can correct a typo or run existing tests herself when the [team rules](../../../.ai4x/TEAM.md) allow it. Using a specialist’s method still counts as her own work. A requirement for another contributor takes priority, even for a small change.

Suppose the importer must now report duplicate IDs to every caller. This changes a shared interface. An Architecture agent designs the contract, an Implementation agent implements it and a Testing agent derives new boundary cases from your requirements. The same division of work applies to changes in who owns a decision or what happens on failure. Gertrud coordinates the work, checks the combined result and tells you who contributed. Each specialist can send Gertrud a draft as soon as the necessary inputs arrive. Gertrud waits for all three contributions before sharing even a draft with you.

In v0.1, use Codex CLI for this combination of three specialists. [GitHub Copilot CLI can stop after the design](host-adapters.md#three-specialists-in-copilot-cli). The team still needs every required contribution before it can share the draft.

An [independent review](../../../.ai4x/coordination/collaboration.md) needs findings from someone who took no part in producing the work. That reviewer receives your original criteria separately from the exact draft. If you asked for `valid(packet, expected)` and the draft defines `validate(packet, expected)`, the reviewer can flag the name change even if the body works. The assignment must state the required signature or explicitly say none was requested. Missing evidence leaves the review open.

**One demonstrably impossible requirement is enough to stop the affected work. Success requires every prerequisite to be met.** Every specialist contribution and delegation still needs a current role check. Suppose Gertrud wrote the function and the current session explicitly disables the only permitted way to involve another agent. She can [report the obstacle](../../../.ai4x/TEAM.md#blocked-work) before loading a reviewer profile. An assessment from Gertrud would still be a self-review, even if presented as a note about risk.

> I wrote the function. I can’t bring in a second agent in this session. The independent review is still open.

A timeout alone leaves availability uncertain. If it takes a role check to establish who must participate, the check comes first. You can still ask Gertrud for test cases she is allowed to prepare directly. She checks the Testing role again before answering.

## How ai4X applies the same principle

ai4X uses the same [assignment table](../../../.ai4x/team.json), team rules and role reader in its own development. Its [repository entry](../../../AGENTS.md) checks the checkout and resolves the return point through GitHub. A new project starts with a local handoff and its own decisions. It needs no GitHub account to recover its work.

The [host adapters](host-adapters.md) connect both clients to those rules. The [design principles](../../principles.md) explain why ai4X uses the same model for its own team.
