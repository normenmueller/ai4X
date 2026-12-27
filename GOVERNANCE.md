# Governance

ai4X uses lean, risk-based repository governance.

## Standard path

1. Capture an idea in a GitHub Issue. A short description is enough.
2. On admission, summarize the benefit. During [refinement](.ai4x/governance/work-authority.md#apply-lifecycle-decisions), name the outcome in the title and write acceptance criteria that let users verify the benefit.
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

In the **Backlog** view, the Product Owner reviews ideas in **Inbox** and moves the ones to pursue into **Backlog**. Each newly admitted Issue starts with **PO TL;DR**. In one to three sentences, explain who needs what and how success will help them. Keep technical details below.

A question or a reason to revisit can stay in Inbox. Rejected ideas close as *not planned* and return to Inbox if reopened. They never count as delivered. When the PO explicitly requests [manual completion](.ai4x/operation/issue-intake.md#manual-completion), Gertrud closes the Issue as *completed* and marks its board item *Done*. See the [intake rules](.ai4x/governance/work-authority.md#capture-and-admit-an-issue).

**Overview** shows open work from Inbox through review. **Focus** combines v0.1 Backlog Stories with all work in Refinement, Ready, In progress, Paused and In review. The [planned views](https://github.com/normenmueller/ai4X/issues/266#target-views) require a separate rollout decision.

[Assignees](.ai4x/governance/work-authority.md#assign-responsibility) show who is responsible. The Product Owner joins at Refinement. Gertrud joins when implementation starts. Existing assignees stay on the Issue. Assignment alone grants no approval.

Only the Product Owner moves an Issue to `Ready`. Moving a Story personally from `Refinement` to `Ready` authorizes its agreed implementation through `In review`. Gertrud [verifies the transition](.ai4x/governance/work-authority.md#atomic-work-unit-authority) and moves the Story to `In progress` when work begins. No second approval is needed to start. The Product Owner retains acceptance and merge authority.
