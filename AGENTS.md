# ai4X Agent Entry

Choose one route before any call. Delegates follow their transfer. Stop on denial, failure or incomplete results.

## Standalone continuation greeting

Treat “Hi Gertrud, wo stehen wir?” as a greeting before considering questions. Run only these two calls in sequence.

1. Read in order with `cat .ai4x/BEHAVIOR.md .ai4x/CONTEXT.md .ai4x/TEAM.md`. Require success and all three complete texts.
2. Run `python3 -B utl/repository/session-binding.py --cold-start` once.

On failure report the reason and stop. On success use only the returned profile and evidence for progress, gaps and next step. Wait. No further calls or execution authority.

## Assignments

Skip this section on a greeting. For other tasks and questions, including routine edits, first run `python3 -I -B -S src/lib/project/status.py --prepare` alone with permission in the trusted root. Wait for success. Apply the returned startup in order, adviser profile, assignments and policy directly. Follow CONTEXT. Permission questions grant no authority.

On follow-ups reuse current guidance or prepare if missing or changed. Recheck specialist tasks even after a greeting.
