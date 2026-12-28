# ai4X Copilot Entry

Start with `cat .ai4x/BEHAVIOR.md .ai4x/CONTEXT.md .ai4x/TEAM.md` or read those files in order. Run nothing in parallel. Wait for the text.

**Standalone continuation greeting.** The only remaining call is `python3 -B utl/repository/session-binding.py --cold-start`. It loads the profile and checks the checkout and return route. End the turn with the failure reason or summarize the verified result, gaps and recommended next step. Use only returned evidence. Never start work on a greeting.

**Concrete task or question, even after a greeting.** Open the assigned profile linked from TEAM, follow CONTEXT and load the owning Issue when present. A permission question grants no authority to act. Resolve links relative to the containing file. Check a failed task read’s path before retrying and report inaccessible authority.
