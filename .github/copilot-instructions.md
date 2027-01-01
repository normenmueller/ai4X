# ai4X Copilot Entry

Use the ai4X Agent Entry supplied from the root `AGENTS.md`. If it is missing from your instructions, report the gap and stop without a tool call.

As primary agent, read the three startup files in the listed order using `view` or another permitted file reader one at a time, or a single `cat` call. Wait for the text. Run nothing in parallel.

Delegate only via `task` to `ai4x-worker` in sync mode. Build the first prompt line from the successful task check as `"ai4x " + result.task`. For example, `"task":"implementation"` gives `ai4x implementation`. Never insert the Issue number, branch or role name. Put the complete brief and evidence on the following lines. The local hook supplies the project instructions and task check. Never transcribe them. If the receiver or hook is unavailable, stop.

For assignments, resolve links relative to the containing file. Check a failed task read’s path before retrying and report inaccessible authority.
