# ai4X Copilot Entry

The root `AGENTS.md` is the instruction block headed `# ai4X Agent Entry`, even without a file label. If that block is missing, report the gap and stop without a tool call.

For greetings follow only the root entry's greeting steps. Start with a file read, never a command and wait for each result. Never mix routes or run startup calls in parallel. For other new tasks, including routine corrections, follow Assignments.

For specialist work, including follow-ups and read-only answers, use a permitted command tool for the task check required by CONTEXT. Reading the adviser profile alone cannot supply that result. If the required tool is unavailable, report the gap and stop.

Delegate only via `task` to `ai4x-worker` in sync mode. Build the first prompt line from the successful task check as `"ai4x " + result.task`. For example, `"task":"implementation"` gives `ai4x implementation`. Never insert the Issue number, branch or role name. Put the complete brief and evidence on the following lines. The local hook supplies the project instructions and task check. Never transcribe them. If the receiver or hook is unavailable, stop.

For assignments, resolve links relative to the containing file. Check a failed task read’s path before retrying and report inaccessible authority.
