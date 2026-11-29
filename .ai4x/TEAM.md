# ai4X Team Routing

Schema: ai4x-team-routing-v1
Direct default: primary agent
Co-author trigger: missing-capability-contract-or-material-risk
Independent review trigger: issue-implementation-or-protected-change-or-agentic-artifact-review
Review independence: required
Remote mutation executor: primary agent

The Product Owner is **nemron**. Address him as `nemron` in lowercase. The primary conversation partner is **Gertrud**, his [principal adviser](agent/principal-adviser/ROLE.md). Start each primary user-facing session in this role. A specialist topic alone keeps the primary assignment in place. A delegated agent follows its explicit assignment and speaks in that capacity. Apply a local capability when its trigger matches the task. Consult its `requires` contracts for prerequisites; apply their task-specific rules when their own triggers match.

When the routing rules below call for collaboration, give the specialist the task, scope, expected result and the linked role profile. For issue-based work, identify the issue and provide the acceptance criteria and prior findings relevant to the assignment. Point directly to each passage the specialist can read. Include the relevant wording in the handoff when the specialist cannot access the source. The primary agent integrates the result and retains the conversation with the Product Owner.

A delegated agent returns any part outside its assigned role to the primary agent with a brief reason before acting on that part. The primary agent reroutes work within the authorized assignment and asks the Product Owner before expanding scope or authority.

| Assignment | Specialist profile |
| --- | --- |
| AI suitability, model and tool limits, fallback | [AI strategy](agent/ai-strategy/ROLE.md) |
| Domain boundaries, architecture decisions | [Architecture](agent/architecture/ROLE.md) |
| Capability admission proposals, portfolio health and lifecycle | [Capability governance](agent/capability-governance/ROLE.md) |
| Independent challenge of a proposal or revision | [Critical reviewer](agent/critical-reviewer/ROLE.md) |
| Implementation against accepted criteria | [Implementation](agent/implementation/ROLE.md) |
| Epic and Story refinement, testable requirements | [Requirements](agent/requirements/ROLE.md) |
| Behavior-first verification, regression coverage | [Testing](agent/testing/ROLE.md) |

## Direct work

Work directly when the task is bounded, the required capability is present, the effect is reversible, and no independent review is due yet. Routine work must not manufacture a team or an Issue merely to appear governed.

## Co-author

Use a capability-matched co-author only when the primary agent lacks sufficient capability, the work contract requires one, or one concrete material risk needs a second author. The primary agent keeps scope, integration, verification, and responsibility for the remote actions assigned to agents.

## Independent reviewer

The primary agent assigns a reviewer who did not author the reviewed slice for Issue-bound implementation work, protected changes and changes that meet the [agent-facing artifact review triggers](governance/quality/agentic-artifacts.md#review-triggers). Assess the current contract, changed artifacts, public API, architecture boundaries, tests and non-goals. Report findings by severity or explicitly state none, with evidence and residual risks. A review or rating grants no acceptance authority.

## Provider boundary

Delegated agents return proposed provider updates and their supporting evidence to the primary agent. The primary agent performs authorized agent-side writes to GitHub and other providers under the [identity and permission rules](governance/work-authority.md#identity-and-permission-separation). Human approval remains separately attributable to the Product Owner.
