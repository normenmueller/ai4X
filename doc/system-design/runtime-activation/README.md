# Runtime activation

How does a project start an Agentic Constellation in a particular agent host?

## Changing hosts

Suppose you want to move a pitch review from Codex CLI to another compatible host. Use the same accepted configuration. The reviewers still work independently, the coordinator waits for both reports, and you decide whether to pursue the pitch.

1. Check the required tools, permissions and review rules. If anything is missing or unverified, ai4X explains the gap and withholds activation. For example, both reviewers need access to the pitches, and neither may see the other’s draft.
2. Review the plan for the new host. The adapter translates the agreed setup into the files that host uses. Generating those files grants no authority to act.
3. Authorize activation separately for the assignment on that host. A compatible host change alone requires no new curation.

If the move requires a material change, such as a different review process, ai4X must verify a revised proposal. You decide whether to accept it. Activation still requires your separate authorization.

Moving to [another project](../../use-cases/team-portability.md) raises a different question. The second project may have its own checks and decision owners.

## Configuration examples

Two configuration examples from the [earlier design scenario](../need-to-capability/design-scenario.md) show the proposed division of responsibility. The [global configuration](global-config.yaml) declares the available hosts, their launch commands and the named runtimes. The [project configuration](project-config.yaml) selects `satya`, the runtime associated with VS Code and Copilot.

In this document, *host* means the environment that runs the agent, such as Codex CLI or VS Code with Copilot. The [alternative project configuration](client-config.example.yaml) calls the same environments `clients` and selects `altman` (Codex CLI) as its default.

## Host facades

Codex CLI and Copilot CLI both receive [AGENTS.md](../../../AGENTS.md) at session start. Copilot CLI also receives [its own reading instructions](../../../.github/copilot-instructions.md). The shared entry routes both hosts to the same [project behavior](../../../.ai4x/BEHAVIOR.md). The [team assignment](../../../.ai4x/TEAM.md) determines which role the agent assumes.

A project may also expose a repeatable task, such as an independent review, through a shared `.agents/skills/<task>/SKILL.md`. Both [Codex CLI](https://developers.openai.com/codex/skills/) and [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) discover skills there. Such a stub supplies the skill name, its trigger and the path to the owning project instructions. Selecting it uses the authority of the current assignment.

For the future Haskell generator, the shared path is a candidate for task discovery in both hosts. Decide whether to generate it when a concrete project task needs that entry point. Host-specific discovery formats belong in the adapters. The project-local roles and capabilities remain the source for every facade.
