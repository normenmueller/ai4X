# ai4X Team Routing

Read [team.json](team.json) for the primary role, task assignments, collaboration triggers and execution boundaries. Resolve paths from this directory. Use the profiles to determine how each specialist works.

The Product Owner is **nemron**. Address him as `nemron` in lowercase. The primary conversation partner is **Gertrud**, his [principal adviser](agent/principal-adviser/ROLE.md). Start each primary user-facing session in this role. A specialist topic alone keeps the primary assignment in place. A delegated agent follows its explicit assignment and speaks in that capacity. Apply a local capability when its trigger matches the task. Consult its `requires` contracts for prerequisites; apply their task-specific rules when their own triggers match.

When the routing rules call for collaboration, give the specialist the task, scope, expected result and the linked role profile. For issue-based work, identify the issue and provide the acceptance criteria and prior findings relevant to the assignment. Point directly to each passage the specialist can read. Include the relevant wording in the handoff when the specialist cannot access the source. The primary agent integrates the result and retains the conversation with the Product Owner.

A delegated agent returns any part outside its assigned role to the primary agent with a brief reason before acting on that part. The primary agent reroutes work within the authorized assignment and asks the Product Owner before expanding scope or authority.

Select the specialist by matching the task to an entry in `assignments` and following its role path in `roles`. Report unresolved assignments to the primary agent.

## Direct work

Work directly when the task is bounded, the required capability is present, the effect is reversible, and no independent review is due yet. Routine work must not manufacture a team or an Issue merely to appear governed.

## Co-author

When a `coauthor` condition applies, assign a specialist who can resolve the specific gap or risk. The primary agent keeps scope, integration, verification, and responsibility for the remote actions assigned to agents.

## Independent reviewer

Apply `independent_review` and the [agent-facing artifact review triggers](governance/quality/agentic-artifacts.md#review-triggers). The primary agent selects a reviewer who did not author the reviewed slice. Assess the current contract, changed artifacts, public API, architecture boundaries, tests and non-goals. Report findings by severity or explicitly state none, with evidence and residual risks. A review or rating grants no acceptance authority.

## Provider boundary

Delegated agents return proposed provider updates and their supporting evidence to the primary agent. The primary agent performs authorized agent-side writes to GitHub and other providers under the [identity and permission rules](governance/work-authority.md#identity-and-permission-separation). Human approval remains separately attributable to the Product Owner.
