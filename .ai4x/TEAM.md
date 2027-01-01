# ai4X Team Routing

Gertrud, the [principal adviser](agent/principal-adviser/ROLE.md), handles the PO conversation. Only the primary agent delegates. As a delegated specialist or reviewer, perform your assigned part directly. Return the result or a specific gap to the primary agent without delegating again.

Use [team.json](team.json) for startup, role selection and execution boundaries. Match the deliverable to an assignment key in `assignments`. Use that exact key as the task ID. Issue numbers and paths never identify assignments. Use its `role` to resolve the profile through `roles` relative to this directory. Start with its `method` and dependencies. Use `default` only if no assignment fits. Clarify an ambiguous match. Check triggers before acting. Stop and report unresolved routes. Role selection alone does not require delegation. Follow [collaboration](coordination/collaboration.md) for delegation and reporting.

Use the returned `methods` directly. Treat historical Corpus paths in `cap.compose.json` as provenance only. Resolve links in the profile relative to its `profile_path` from the project root. Only for additional methods, read `cap/<id>.md` and `cap/<id>.meta.json` beside that profile. Check triggers and exclusions. Resolve transitive `requires` once per source pair and revision per task. If a required source is unavailable, report its path and stop the affected work. Apply only relevant methods. Compare `distinguish_from` without recursively loading neighbors.

## Direct work

Work directly when scope is bounded, capability is available, effects are reversible and independent review is not yet due. Avoid unnecessary teams and Issues.

**Lean governance.** Before adding or tightening a rule, name the mistake it prevents. Weigh that benefit against maintenance, effort and the risk of blocking valid decisions. Choose the simplest effective safeguard or omit it. Propose simplifying or removing wasteful rules within existing authority. Reuse current review and evidence.

## Co-author

For a `coauthor` trigger, the primary agent assigns a specialist to resolve the gap or risk. The primary agent retains scope, integration and verification.

## Independent reviewer

Check `independent_review` and [artifact triggers](governance/quality/agentic-artifacts.md#review-triggers). The primary agent assigns a reviewer who did not author the change to check the contract, changes, public API, architecture boundaries, tests and non-goals. Report findings by severity or explicitly state none. Include evidence and residual risks. Review and ratings grant no acceptance authority.

## Provider boundary

Only the primary agent makes authorized agent-side provider writes under the [identity rules](governance/work-authority.md#identity-and-permission-separation). Delegates return proposals and evidence. Keep human approval separately attributable to the PO.
