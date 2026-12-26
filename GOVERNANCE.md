# Governance

ai4X uses lean, risk-based repository governance.

## Standard path

1. Capture meaningful work in a GitHub Issue with a clear outcome and acceptance criteria.
2. Refine only until the work is understandable and safely executable.
3. Follow the [Story authorization rule](#board). Obtain fresh Product Owner approval for a change in scope or product intent.
4. Deliver one focused change on a short-lived topic branch.
5. Require proportionate tests, green repository checks, and human review.
6. Follow the [merge handoff and branch retirement rules](.ai4x/governance/work-authority.md#atomic-work-unit-authority).

Small, low-risk maintenance may use a correspondingly small Issue and review.
High-risk security, authority, migration, or destructive changes require stronger
evidence and an explicit decision. Process weight follows risk; it is not a fixed
ceremony.

## Authority and safeguards

- The Product Owner decides product intent, priority, readiness, acceptance, and exceptional administration actions.
- Automation validates facts and policy but cannot manufacture approval.
- `trunk` protection is the ordinary merge guard.
- Administrative bypass and force push remain available to the Product Owner for emergencies and recovery, but are never the default workflow.
- Secrets, destructive actions, repository settings, and external publication require explicit scope and authority.

## Board

The board uses `Backlog`, `Refinement`, `Ready`, `In progress`, `Paused`, `In review` and `Done`.

[Assignees](.ai4x/governance/work-authority.md#assign-responsibility) show who is responsible. The Product Owner joins at Refinement. Gertrud joins when implementation starts. Existing assignees stay on the Issue. Assignment alone grants no approval.

Only the Product Owner moves an Issue to `Ready`. Moving a Story personally from `Refinement` to `Ready` authorizes its agreed implementation through `In review`. Gertrud [verifies the transition](.ai4x/governance/work-authority.md#atomic-work-unit-authority) and moves the Story to `In progress` when work begins. No second approval is needed to start. The Product Owner retains acceptance and merge authority.
