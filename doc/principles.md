# ai4X design principles

[Our guiding idea](../README.md#principles) is to treat AI collaborators as we would colleagues. People make mistakes. A good working arrangement helps us spot those mistakes, limit their effects and recover.

## The eight principles

**[Need → Capability](system-design/need-to-capability/README.md)** connects the first two principles. Once you know which outcome matters, you can ask what expertise and tools it takes to achieve it. The remaining principles guide how the team works and how you can judge its work.

| Principle | What it means in practice |
| --- | --- |
| **Need-first** | Describe what you want to achieve and how you will recognize success. Clarifying the need may be enough. |
| **Capability-based** | Choose the knowledge and tools each role needs for that outcome. Explain why each belongs in the [proposed team](usp.md#from-a-human-need-to-an-agentic-constellation). |
| **Agentic-first** | Give agents a clear entry point, enough context for the task and a way to check their work. Keep all project instructions for agents in `.ai4x/`. Agents must be able to follow them without consulting human guides. |
| **Human-approvable** | Show reasons, evidence, uncertainty and risks so you can challenge a recommendation and decide for yourself. |
| **[Typed separation of responsibilities](usp.md#typed-separation-of-responsibilities)** | AI interprets the request. Formal checks verify explicit rules. People retain their decision rights. |
| **Lean governance**[^pmi][^lean-governance] | Make responsibilities explicit and match the effort of verification and review to the risk. |
| **[Host-independent](system-design/project-architecture/host-adapters.md)** | Keep the roles, collaboration rules, workflow and decision rights when you switch to another compatible host. |
| **[Self-applicable](system-design/project-architecture/operating-model.md#how-ai4x-applies-the-same-principle)** | Use ai4X to build and improve ai4X. We call this “Eat Your Own Dog Food” (`#eyodf`). |

## How they guide particular decisions

The eight principles apply across ai4X. More specific rules explain how to put them to work in a particular part of the product.

- **Architecture.** The [Operating Model](system-design/project-architecture/operating-model.md) and [host adapters](system-design/project-architecture/host-adapters.md) show where host independence meets the limits of an individual client.
- **Command line.** The [four CLI principles](spawn.md#four-cli-principles) explain how to recognize the effects of a command and act on its result.
- **Earlier proposals.** The [architecture proposal](system-design/project-architecture/architecture-proposal.md#2-design-principles) records the assumptions of an earlier design. For the current structure, see [Project architecture](system-design/project-architecture/README.md).

[^pmi]: [PMI definition](https://www.pmi.org/disciplined-agile/process/governance)
[^lean-governance]: For me, lean governance means minimizing the effort spent on verification while maximizing the reliability of decisions.
