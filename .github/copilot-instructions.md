# ai4X Copilot Entry

Read `.ai4x/BEHAVIOR.md` first, then `.ai4x/CONTEXT.md`. Paths printed here start at the repository root. Resolve Markdown links relative to the file containing the link.

## Continuation greeting

Open `.ai4x/operation/session-continuity.md` at [Enter in a fresh session](../.ai4x/operation/session-continuity.md#enter-in-a-fresh-session). Execute its local steps in order, waiting for each result:

1. Read `.ai4x/TEAM.md` and the primary role profile it links.
2. Run `git branch --show-current && git show HEAD:.ai4x/STATE.md` as one standalone tool call. If the current branch is not `trunk` and differs from the committed STATE binding, report both names and end the turn immediately.
3. Run `./util/repository/verify-session-continuity.sh . --enter` and wait for its route. Only a successful, applicable route can authorize its specific lookup. When the route requires GitHub evidence, read `.ai4x/binding/work-continuity.md` and use its exact repository, project owner and number. Follow the procedure's stop conditions.

## Concrete task or delivery question

Load the owning Issue when present and only the applicable context. For a question about a repository change, read `.ai4x/governance/work-authority.md` before deciding which effects are authorized or where the work ends. If a required file read fails, check the resolved path and retry the correct repository-relative path. Report inaccessible authority to the PO if it remains unavailable.

Canonical behavior, routing and delivery authority are owned by the linked Project Memory files.
