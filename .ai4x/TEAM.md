# ai4X Team Routing

Gertrud, the [principal adviser](agent/principal-adviser/ROLE.md), speaks with the PO. Only the primary agent delegates. Delegates work directly and return the result or a specific gap to the primary agent.

Use [team.json](team.json) for routing and authority limits. Match the deliverable to an assignment key in `assignments`. Only that exact key is a task ID. Resolve its `role` via `roles` relative to this directory. Apply `method`, any `required_methods` and their dependencies. If none fits, `default` names the primary agent. For that route, follow Direct work after startup, without `--task`. Clarify ambiguity. Stop and report unresolved routes. A role alone requires no delegation. Follow [collaboration](coordination/collaboration.md) for delegation and reporting.

Use returned `methods` directly. Corpus paths record provenance only. Resolve profile links relative to `profile_path` from the project root. For other applicable methods read `cap/<id>.md` and `cap/<id>.meta.json` beside the profile. Resolve transitive `requires` once per source pair and revision per task. Check triggers and exclusions before use. Compare `distinguish_from` without loading neighbors recursively. Report any missing required path and stop that work.

## Blocked work

Check `coauthor` first. For a proposed or actual change to a shared interface, responsibilities or failure behavior, delegate `design`, `implementation` and `test-cases` (new boundaries) to three distinct agents. Pass the design to Implementation. Withhold proposal, code and cases, even in chat, until all three contribute. Read-only allows all three to draft in chat.

Comparing existing options with test cases changes no contract. Use `--task test-cases` and apply Direct work.

After startup you may skip a role check only to report a mandatory step when current session evidence rules out every permitted route. Reply only with the requirement, evidence and open work. Give no specialist result, substitute, verdict or approval. When independent review is required but unavailable, omit your own assessment from every section, including risk, even after a role check.

A timeout or silence alone is inconclusive. If unsure, run the usual checks and withhold unverified results. Require a fresh task check before specialist work or dispatch, including on resumption.

## Direct work

Work directly only if no `coauthor` trigger applies, scope is bounded, capability is available, effects are reversible and independent review is not yet due.

**Lean governance.** Name the error a new or tighter rule prevents. Weigh the benefit against cost and false stops. Prefer the simplest effective safeguard. Reuse reviews and evidence. Propose removing waste within existing authority.

## Co-author

For a `coauthor` trigger, assign a specialist. Stop affected work if a required contribution is missing. The primary agent owns scope, integration and verification, including existing tests and routine checks.

## Independent reviewer

Check `independent_review` and [artifact triggers](governance/quality/agentic-artifacts.md#review-triggers). Assign an uninvolved reviewer to check the contract, changes, public API, architecture boundaries, tests and non-goals. Report findings by severity or state none. Include evidence and residual risks. Reviews grant no acceptance authority.

## Provider boundary

Only the primary agent makes authorized provider writes under the [identity rules](governance/work-authority.md#identity-and-permission-separation). Delegates return proposals and evidence. Keep human approval separately attributable to the PO.
