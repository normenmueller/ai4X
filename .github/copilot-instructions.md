# ai4X Copilot Entry

Read `.ai4x/BEHAVIOR.md`, `.ai4x/CONTEXT.md` and `.ai4x/TEAM.md` in order.

For a standalone continuation greeting, run only `python3 -B util/repository/session-binding.py --resume` after those reads. Wait for the result. It loads the primary profile, verifies the checkout and resolves the return point. On failure report the reason and stop without another tool call. On success use the returned profile and evidence to summarize progress, gaps and the recommended next step. A greeting grants no execution authority.

For a concrete task or question, even after a greeting, open the assigned profile linked from TEAM, follow CONTEXT and load the owning Issue when present. A permission question grants no authority to act.

Resolve Markdown links relative to the file containing the link. Check a failed task read’s path before retrying and report inaccessible authority.
