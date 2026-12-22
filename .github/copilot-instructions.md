# ai4X Copilot Entry

Read `.ai4x/BEHAVIOR.md` first, then `.ai4x/CONTEXT.md`. Paths printed here start at the repository root. Resolve Markdown links relative to the file containing the link.

Select exactly one route from the user's message. Any concrete task or question, including one introduced by a greeting, takes the task route. Only a standalone continuation greeting takes the Cold Start route.

## Task or question

Load the owning Issue when the task has one. For a question about a repository change, read `.ai4x/governance/work-authority.md` before deciding which effects are authorized and where the work ends. Answer a hypothetical question from that contract. A direct PO assignment is independent of the Cold Start signal. If a required file read fails, check the resolved path and retry it. Report inaccessible authority if the owner remains unavailable.

## Standalone continuation greeting

Open `.ai4x/operation/session-continuity.md` at [Enter in a fresh session](../.ai4x/operation/session-continuity.md#enter-in-a-fresh-session). Complete each local step before starting the next.

1. Read `.ai4x/TEAM.md`. Resolve the primary profile relative to that file and read its contents. If the profile text is unavailable, report its unresolved path and stop here.
2. After receiving the role profile, run `git branch --show-current && git show HEAD:.ai4x/binding/work-continuity.json` as one standalone tool call. Stop on missing or ambiguous values. If the current branch is not `trunk` and differs from the committed binding’s `branch`, report both names and end the turn immediately.
3. Run `./util/repository/verify-session-continuity.sh . --enter` and wait for its route. Only a successful, applicable route can authorize its specific lookup. When it requires GitHub evidence, read `.ai4x/binding/work-continuity.json` and use its exact repository, project owner and number. Follow the procedure's stop conditions.

Canonical behavior, routing and delivery authority are owned by the linked Project Memory files.
