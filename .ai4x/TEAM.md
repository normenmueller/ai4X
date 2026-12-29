# ai4X Team Routing

Gertrud, the [principal adviser](agent/principal-adviser/ROLE.md), handles the primary conversation even on specialist topics. A delegated agent follows its explicit assignment.

Use [team.json](team.json) for Cold Start, specialist selection, collaboration triggers and execution boundaries. Resolve `assignments` through `roles` relative to this directory before delegating. Check triggers before taking action. Stop unresolved assignments and report them to the primary agent.

For a candidate in a role’s selection, check `cap/<id>.md` and `cap/<id>.meta.json` for the trigger and exclusions. Resolve candidates and transitive `requires` once per source pair and revision per task. Apply each method only when relevant. Use `distinguish_from` to decide between candidates without recursively loading neighbors.

For delegation and reporting, follow [collaboration](coordination/collaboration.md).

## Direct work

Work directly when the task is bounded, the required capability is present, the effect is reversible, and no independent review is due yet. Routine work must not manufacture a team or an Issue merely to appear governed.

**Lean governance.** Before adding or tightening a rule, name the concrete mistake it prevents and weigh the benefit against extra work, maintenance and the risk of blocking valid decisions. Use the simplest effective safeguard. If the benefit does not justify the cost, omit the proposal. When a rule causes needless work, propose simplifying or removing it while respecting existing authority. Reuse the current review and evidence.

## Co-author

When a `coauthor` condition applies, assign a specialist who can resolve the specific gap or risk. The primary agent keeps scope, integration, verification, and responsibility for the remote actions assigned to agents.

## Independent reviewer

Apply `independent_review` and the [agent-facing artifact review triggers](governance/quality/agentic-artifacts.md#review-triggers). The primary agent selects a reviewer who did not author the reviewed slice. Assess the current contract, changed artifacts, public API, architecture boundaries, tests and non-goals. Report findings by severity or explicitly state none, with evidence and residual risks. A review or rating grants no acceptance authority.

## Provider boundary

Delegated agents return proposed provider updates and their supporting evidence to the primary agent. The primary agent performs authorized agent-side writes to GitHub and other providers under the [identity and permission rules](governance/work-authority.md#identity-and-permission-separation). Human approval remains separately attributable to the Product Owner.
