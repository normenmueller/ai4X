# Project architecture

The **Operating Model** describes how the team works with you. **Project Memory** (`.ai4x/`) holds the rules, roles and decisions of one project. The **Corpus** provides reusable knowledge and methods. Host adapters connect the same project to different AI clients.

| I want to understand… | Start here |
| --- | --- |
| Who helps me and who decides | [The Operating Model in a contact import](operating-model.md) |
| What travels when I change clients | [Switching clients](operating-model.md#switch-clients-without-losing-the-decision) |
| What happens when a reviewer is unavailable | [When a second agent is required](operating-model.md#when-a-second-agent-is-required) |
| How the clients receive instructions | [Host adapters and their diagram](host-adapters.md) |
| Where to store a rule or verify a fact | [Hybrid Project Memory and Corpus](structured-data.md) |

## What a new project inherits

[`ai4x spawn --bare`](../../spawn.md) gives a new project Gertrud, seven specialists and their working agreements. A release can improve how the team saves a decision even if the CLI stays the same. Existing projects keep their own rules and history. See [how ai4X uses the same model](operating-model.md#how-ai4x-applies-the-same-principle).

## Designing for mistakes

A correct answer can hide a skipped check. [The duplicate contact example](host-adapters.md#designing-for-mistakes) shows why we inspect the actual calls and the result on each client.

## Who moved the Story to Ready?

In the ai4X repository, the Product Owner’s personal move from Refinement to Ready authorizes the agreed implementation. [The Story readiness check](story-readiness.md) explains how we verify that decision on GitHub.

## How the CLI uses the library

The CLI handles arguments and displays the result. In the [new-project workflow](https://github.com/normenmueller/ai4X/issues/226), the library checks the target before writing. The [target must be empty apart from its own Git metadata](../../spawn.md#check-the-repository-and-review-the-files). If that check fails, the target stays unchanged. On success, the library creates the project structure, including `.ai4x/`, `doc/`, `src/`, `utl/` and a `README.md` that introduces the team and the decisions left to the project. Host adapters provide the entry files for Codex CLI and GitHub Copilot CLI. An IDE could call the same library operation.

Creating the project gives the team no permission to begin work. [Adopting or updating an existing project](https://github.com/normenmueller/ai4X/issues/225) is a separate design question beyond v0.1.

## Design background

For a product workflow that permits one retry, a Dhall declaration could describe the states, transitions and retry limit. Haskell could validate the destinations and decide whether a failed check leads to another attempt or a stop. The [Python worktree verifier](../../../utl/repository/verify-delivery.py) illustrates a repository tool that inspects Git's checkout facts. See the [formal product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary) and [repository tooling decision](../../../.ai4x/context/architecture.md#repository-tooling-and-product-semantics).

The [architecture proposal](architecture-proposal.md) records the boundaries, alternatives and reasoning discussed for [issue #81](https://github.com/normenmueller/ai4X/issues/81). Its proposed repository layout and authority rules belong to that design stage. Consult the [current architecture context](../../../.ai4x/context/architecture.md) for the adopted boundaries.

### What can a version do?

Imagine seeing `init` in the help text. Before recommending it, compare the [parser](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/src/lib/AI4X/CLI/Options.hs) and [tests](https://github.com/normenmueller/ai4X/blob/96c240bff558b814c24a31dc722b11fd9104006f/src/cli/tst/Main.hs) with an actual run of that revision. At [the tested revision](https://github.com/normenmueller/ai4X/commit/96c240bff558b814c24a31dc722b11fd9104006f), `ai4x --version` reports the version. The overview lists `init`, but the parser rejects it. The [design](#how-the-cli-uses-the-library) explains the intended workflow.
