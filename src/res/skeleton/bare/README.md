# Your project

Describe who this project is for, what you want to achieve and how you’ll know it works.

## Getting started with ai4X

Gertrud is your AI adviser and coordinates a team of seven specialists. Open a fresh Codex CLI or GitHub Copilot CLI session in this project folder and try this greeting.

> Hi Gertrud, where do we stand?

Work from a trusted checkout. To check status or resume saved work, both hosts need permission to run the [local status reader](.ai4x/utl/status.py) with Python 3 and its standard library. Review the script before trusting it. A greeting needs no installed ai4X CLI, network access or Git operation. If the check cannot run, Gertrud stops.

Gertrud will confirm the team is available and ask about your goal. Ask Gertrud directly for what you need, for example “Which tests would tell us whether the import skips or updates duplicate contacts?” She coordinates the specialists and explains their contributions. When you’re ready, agree on a small first step and how you’ll check the result.

> [!IMPORTANT]
> **Who decides?** Decide who sets priorities (the Product Owner), who can approve changes and who accepts the results. If you work alone, you can make all three decisions yourself. ai4X assigns no decision rights by default. Record any delegation and its limits in [Project Memory](.ai4x/governance/work-authority.md#authority).

## Switch between Codex CLI and GitHub Copilot CLI

For local work, ask Gertrud to save a [handoff](.ai4x/coordination/handoff.json). Review the last result, current goal and next decision. Open the other client in the same folder and greet Gertrud again. This works with or without a commit. Gertrud summarizes the saved answers and waits for you.

For a fresh checkout, review, stage and commit the files you want to transfer, including the handoff. Keep `AGENTS.md`, `.github/copilot-instructions.md` and `.ai4x/` together, including the [original template identity](.ai4x/release.json). Any commit message works. No remote or issue tracker is required.

[Starter material and attribution](.ai4x/attribution.md)
