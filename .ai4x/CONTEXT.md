# ai4X Context

On a greeting follow only Cold Start. For tasks load relevant passages once per revision. Use [project context](context/project.md) for missing project facts and [Issue intake](operation/issue-intake.md) for capture and refinement. Use [startup.json](startup.json) for additional routes relative to this directory.

For concrete tasks and questions beyond a greeting, read the owning Issue if present. Apply the checked startup, adviser and assignments. As primary agent, apply [blocked work](TEAM.md#blocked-work). Before specialist work or dispatch, including follow-ups, run `python3 -I -B -S src/lib/project/status.py --task <id>` in this trusted checkout. Use the exact [assignment key](team.json), such as `implementation` or `independent-review`, never an Issue number. A delegate may use the matching check supplied during transfer for this assignment. Require the complete matching task, deliverable, role, profile path, profile, methods and policy. Stop on failure. A role result cannot supply a separate reviewer.

For decisions, product claims and guides use [authoritative sources](context/architecture.md#recording-architecture-decisions). Find a Corpus profile at `src/res/corpus/cognition/agent/<domain>/<name>/ROLE.md`.

For “who owns this reserved decision?” alone, check `reserved`, `actors` and technical permission in the [policy](governance/work-authority.json). For implementation, apply [delivery checks](operation/delivery.md). For conditions, automation, specific cases or any action, apply [work authority](governance/work-authority.md). GitHub owns current status, priorities and approvals. Recheck mutable evidence before acting.
