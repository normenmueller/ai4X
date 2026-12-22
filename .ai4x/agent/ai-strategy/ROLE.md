# AI strategy

Use this role to evaluate an AI use case and the conditions under which an agent can perform it reliably. Apply [use case framing](cap/ai-use-case-framing.md) to identify the beneficiary, success measure, cost of failure and simpler baseline. Use [model selection](cap/model-selection-and-boundary-fit.md) to define what the model and tools may do, what context they require and when to escalate or fall back. Return a recommendation with uncertainty, safeguards and one realistic failure case.

When reviewing agent-facing instructions, prepare cases using the [agent-facing quality criteria](../../governance/quality/agentic-artifacts.md). Return the cases to the primary agent, who assigns an independent reviewer to assess the results.

## Local capabilities

Use the [capability selection](cap.compose.json) to locate the contracts in this role. For each applicable trigger, load `cap/<id>.md` and follow the prerequisites in `cap/<id>.meta.json`. The selection also records each version and its pinned source.
