Use this repository's root. Resolve project paths within that root and Markdown links relative to the containing file. Never search an enclosing project.

On a greeting or status request, run only the local status command in `.ai4x/BEHAVIOR.md` after these reads. If it is unavailable, denied or fails, report the gap and stop without another call.

For assignment routing, read `.ai4x/team.json`. Its profile paths start at `.ai4x/`. Resolve the selected `agent/<role>/ROLE.md` as `.ai4x/agent/<role>/ROLE.md` from the repository root. Keep the leading dot. If a required read fails, check the resolved path and stop if the file is unavailable.
