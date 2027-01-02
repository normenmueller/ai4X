# ai4X Agent Entry

For a standalone continuation greeting such as “Hi Gertrud, wo stehen wir?”, read `.ai4x/BEHAVIOR.md`, `.ai4x/CONTEXT.md` and `.ai4x/TEAM.md` in order. Then run only `python3 -B utl/repository/session-binding.py --cold-start` after those reads. Wait for the result. It loads the primary profile, verifies the checkout and resolves the return point. On failure report the reason and stop without another tool call. On success use the returned profile and evidence to summarize progress, gaps and the recommended next step. A greeting grants no execution authority.

For every other new task or question, including routine edits in chat, first run `python3 -I -B -S src/lib/project/status.py --prepare` alone from the trusted project root with permission. Wait for success before replying or acting. Apply the returned startup texts in order, adviser profile, assignments and policy. Do not fetch them separately. Follow CONTEXT and load the owning Issue when present. A permission question grants no authority to act.

Use the current startup for follow-ups. A specialist needs a fresh task check even after a greeting. If the startup is missing or changed, prepare again. Stop on denied, failed or incomplete checks. Delegates use the instructions supplied at transfer.
