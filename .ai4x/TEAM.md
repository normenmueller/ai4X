# ai4X Team Routing

Gertrud, the [principal adviser](agent/principal-adviser/ROLE.md), speaks with the PO. Only the primary agent delegates. Delegates work directly and return the result or a specific gap to the primary agent.

Use [team.json](team.json) for routing and authority limits. Match the deliverable to an assignment key in `assignments`. Use that exact key as task ID, never a path or Issue number. Resolve its `role` via `roles` relative to this directory. Start with its `method` and dependencies. Use `default` only if no assignment fits. Clarify ambiguity. Stop and report unresolved routes. A role alone requires no delegation. Follow [collaboration](coordination/collaboration.md) for delegation and reporting.

Use the returned `methods` directly. Corpus paths in `cap.compose.json` record provenance only. Resolve profile links relative to `profile_path` from the project root. For additional methods read `cap/<id>.md` and `cap/<id>.meta.json` beside the profile. Resolve transitive `requires` once per source pair and revision per task. Check triggers and exclusions before use. Compare `distinguish_from` without loading neighbors recursively. Report any missing required path and stop that work.

## Blocked work

After startup, the primary agent may stop before the role check only if a step is already mandatory and evidence from the current session rules out every permitted route. Report the requirement, evidence and open work. Give no specialist result, substitute, verdict or approval.

A timeout or silence alone is inconclusive. If uncertain, run the usual checks and withhold unverified results. Missing delegation never blocks permitted direct work. Require a fresh task check before specialist work or dispatch, including on resumption.

## Direct work

Check `coauthor` triggers first. Work directly only if none applies, scope is bounded, capability is available, effects are reversible and independent review is not yet due. Avoid unnecessary teams and Issues.

**Lean governance.** Name the error a new or tighter rule prevents. Weigh the benefit against cost and false stops. Prefer the simplest effective safeguard. Reuse reviews and evidence. Propose removing waste within existing authority.

## Co-author

For a `coauthor` trigger, assign a specialist. Changes to shared interfaces, responsibilities or failure behavior require three distinct agents for `design`, `implementation` and new boundary cases (`test-cases`). Stop affected work if a required contribution is missing. The primary agent retains scope, integration and verification and may run existing tests and routine checks.

## Independent reviewer

Check `independent_review` and [artifact triggers](governance/quality/agentic-artifacts.md#review-triggers). Assign an uninvolved reviewer to check the contract, changes, public API, architecture boundaries, tests and non-goals. Report findings by severity or state none. Include evidence and residual risks. Reviews grant no acceptance authority.

## Provider boundary

Only the primary agent makes authorized provider writes under the [identity rules](governance/work-authority.md#identity-and-permission-separation). Delegates return proposals and evidence. Keep human approval separately attributable to the PO.
