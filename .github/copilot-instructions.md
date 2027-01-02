# ai4X Copilot Entry

The root `AGENTS.md` is the instruction block headed `# ai4X Agent Entry`, even without a file label. If that block is missing, report the gap and stop without a tool call.

For every new primary session, including routine corrections, run the root entry’s literal `cat` command alone first. Wait for all three texts before following its route. On denial or failure stop immediately.

For specialist work, including follow-ups and read-only answers, the primary agent must use a permitted command tool for the task check required by CONTEXT. Repeat the check on each specialist turn even if the role is unchanged. If the required tool is unavailable, report the gap and stop.

When delegating, wait for the assignment's own successful task check. Pair each fresh task check with one synchronous `task`. Always set `agent_type` to `ai4x-worker` and `mode` to `sync`. Never copy a receiver from a previous call. Wait for the worker before checking the next assignment.

Use exactly one of these lines as the first line of the prompt. Its second word must equal the current `result.task`.

```
ai4x ai-suitability
ai4x capability-assessment
ai4x design
ai4x implementation
ai4x independent-review
ai4x refinement
ai4x test-cases
```

Put the complete brief and evidence immediately after a real newline. For review, line 1 is `ai4x independent-review` and line 2 is `Original requirements`. Follow the profile layout exactly. Put only its JSON object on line 3. Copy the requested signature verbatim from the original request into `required_signature`. Check the decoded value character for character. Use JSON null only if no signature was requested. For a design handoff include the agreed contract, exact signature and constraints. Keep original review criteria and subject intact. Write a fresh prompt for every call. Do not summarize the task check. The hook routes the call and sends instructions directly to the child. Never transcribe them or imitate a previous expanded call. Stop on failure.

Credit actual contributions by role, including your own. Use completed calls as evidence. Never infer authorship from the requester or invent names. If blocked, withhold the draft and any verdict. Report only the requirement, observed evidence and open work.

For assignments, resolve links relative to the containing file. Check a failed task read’s path before retrying and report inaccessible authority.
