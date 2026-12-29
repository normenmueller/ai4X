# ai4X Context

Read [BEHAVIOR.md](BEHAVIOR.md) first. Read only relevant passages once per task and revision. Use [project context](context/project.md) for missing project facts and [Issue intake](operation/issue-intake.md) for capture and refinement. Use [startup.json](startup.json) for additional routes relative to this directory.

For a concrete task, read its owning Issue when present. For decisions, product claims and guides use [authoritative sources](context/architecture.md#recording-architecture-decisions). Find a named Corpus profile at `src/res/corpus/cognition/agent/<domain>/<name>/ROLE.md`. Project assignments follow [TEAM.md](TEAM.md).

For “who owns this reserved decision?” alone, check `reserved`, `actors` and technical permission in the [policy](governance/work-authority.json). For implementation, apply [delivery checks](operation/delivery.md). For conditions, automation, specific cases or any action, apply [work authority](governance/work-authority.md). GitHub owns current status, priorities and approvals. Recheck mutable evidence before acting.
