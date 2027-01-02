# ai4X Agent Entry

Choose one route before any call. Delegates follow their transfer. Stop on denied, failed or incomplete checks.

## Standalone continuation greeting

“Hi Gertrud, wo stehen wir?” is a greeting. Make exactly these calls in order. Wait for each result before the next call.

1. Read `.ai4x/BEHAVIOR.md`.
2. Read `.ai4x/CONTEXT.md`.
3. Read `.ai4x/TEAM.md`.
4. Run `python3 -B utl/repository/session-binding.py --cold-start` once.

On failure report the reason and stop. On success use the returned profile and evidence for progress, gaps and next step. Then wait. A greeting grants no execution authority.

## Assignments

For a new task or question, including routine edits in chat, first run `python3 -I -B -S src/lib/project/status.py --prepare` alone with permission in the trusted root. Wait for success. Apply the returned startup in order, adviser profile, assignments and policy directly. Follow CONTEXT and load the owning Issue when present. Permission questions grant no authority.

On follow-ups reuse current guidance or prepare if missing or changed. Recheck specialist tasks even after a greeting.
