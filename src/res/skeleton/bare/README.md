# Your project

Describe who this project is for, what you want to achieve and how you’ll know it works.

## Getting started with ai4X

Before trusting this project, review the [status reader](.ai4x/utl/status.py) and the local checks that can run automatically during delegation.

- Codex CLI uses a [one-level limit](.codex/config.toml) (keep this file unchanged), [hook commands](.codex/hooks.json) and a [Python check](.codex/delegate.py). Use `/hooks` to review and trust the project hooks. Leave them disabled if unsure.
- GitHub Copilot CLI uses [hook commands](.github/hooks/delegate.json), a [Python check](.github/hooks/delegate.py) and tool-free receivers for the seven assignments. The [entry](.github/agents/ai4x-worker.agent.md) stops if routing fails.

Gertrud is your AI adviser and coordinates a team of seven specialists. Open a fresh Codex CLI or GitHub Copilot CLI session in this project folder and try this greeting.

> Hi Gertrud, where do we stand?

Work from a trusted checkout. To start a task, check status or resume saved work, both hosts need permission to run the [local status reader](.ai4x/utl/status.py) with Python 3 and its standard library. Review the script before trusting it. A greeting needs no installed ai4X CLI, network access or Git operation. If the check cannot run, Gertrud stops.

Gertrud will confirm the team is available and ask about your goal. Ask Gertrud directly for what you need, for example “Which tests would tell us whether the import skips or updates duplicate contacts?” She coordinates the specialists and explains their contributions. When you’re ready, agree on a small first step and how you’ll check the result.

> [!IMPORTANT]
> **Who decides?** Decide who sets priorities (the Product Owner), who can approve changes and who accepts the results. If you work alone, you can make all three decisions yourself. ai4X assigns no decision rights by default. Record any delegation and its limits in [Project Memory](.ai4x/governance/work-authority.md#authority).

### Safety and limitations

ai4X helps reduce the risk of unintended changes through explicit responsibilities, approval rules and verification procedures. AI agents can still make mistakes. Technical enforcement depends on the capabilities and configuration of your AI host. Review permissions carefully and keep your work under version control.

### When Gertrud needs a separate contributor

Start the client in the project root. Gertrud coordinates each contributor directly. The Copilot worker has no tools and works from the supplied material. If the checks cannot run or the contribution cannot be verified, Gertrud should report the gap and stop that work.

**v0.1 limitation.** When a task requires Architecture, Implementation and Testing together, GitHub Copilot CLI may stop after the design. Keep the checks enabled and withhold the draft. To continue, save a handoff, switch to Codex CLI in the same project and repeat the full original request.

## Switch between Codex CLI and GitHub Copilot CLI

For local work, ask Gertrud to save a [handoff](.ai4x/coordination/handoff.json). Review the last result, current goal and next decision. Open the other client in the same folder and greet Gertrud again. This works with or without a commit. Gertrud summarizes the saved answers and waits for you.

For a fresh checkout, review, stage and commit the files you want to transfer, including the handoff. Keep `AGENTS.md`, `.codex/`, `.github/` and `.ai4x/` together, including the [original template identity](.ai4x/release.json). Any commit message works. No remote or issue tracker is required.

**Version Control** records changes in Git. **Issue Tracking** follows tasks and decisions. Adding a Git remote leaves local handoffs in place. Choose an Issue Tracking System (ITS) explicitly if you want to use an issue tracker. A remote grants no access to it.

[Starter material and attribution](.ai4x/attribution.md)
