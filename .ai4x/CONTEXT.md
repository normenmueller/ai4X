# ai4X Context

After [BEHAVIOR.md](BEHAVIOR.md), load only relevant passages once per task and revision. Use [project context](context/project.md) for missing project facts and [Issue intake](operation/issue-intake.md) for capture and refinement. Use [startup.json](startup.json) for additional routes relative to this directory.

For a concrete task, read its owning Issue when present. For each specialist assignment in this trusted repository, including follow-ups, run `python3 -I -B -S src/lib/project/status.py --task <id>` with the matching ID from [team routing](team.json). Require the complete matching task, deliverable, role, profile, methods and policy before using them. Stop on failure. A role result cannot supply a separate reviewer. For decisions, product claims and guides use [authoritative sources](context/architecture.md#recording-architecture-decisions). Find a named Corpus profile at `src/res/corpus/cognition/agent/<domain>/<name>/ROLE.md`.

For “who owns this reserved decision?” alone, check `reserved`, `actors` and technical permission in the [policy](governance/work-authority.json). For implementation, apply [delivery checks](operation/delivery.md). For conditions, automation, specific cases or any action, apply [work authority](governance/work-authority.md). GitHub owns current status, priorities and approvals. Recheck mutable evidence before acting.
