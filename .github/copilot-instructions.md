# ai4X Copilot Entry

The root `AGENTS.md` is the instruction block headed `# ai4X Agent Entry`, even without a file label. If that block is missing, report the gap and stop without a tool call.

For a standalone greeting, start with the literal `cat` command in step 1 of the root entry. After success run step 2 alone and stop. No assignment preparation on a greeting. On denial or failure stop immediately. For other tasks, including routine corrections, follow Assignments.

For specialist work, including follow-ups and read-only answers, use a permitted command tool for the task check required by CONTEXT. Reading the adviser profile alone cannot supply that result. If the required tool is unavailable, report the gap and stop.

When delegating, wait for the assignment's own successful task check. Send one synchronous `task` to `ai4x-worker` with `mode` set to `sync`. Start the prompt with `"ai4x " + result.task` from that check alone. Insert a real newline, then the brief and evidence. For a design handoff include the agreed contract, exact signature and constraints. Keep original review criteria and subject intact. Write a fresh prompt for every call. The hook inserts project instructions and a check notice. Never transcribe them or imitate a previous expanded call. Wait for the worker before the next dispatch. Stop on failure.

For assignments, resolve links relative to the containing file. Check a failed task read’s path before retrying and report inaccessible authority.
