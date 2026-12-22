# ai4X Work-continuity Recovery

> Historical workstation-reset drill (#181). These steps describe the earlier
> exercise. For current sessions use the Cold Start procedure in the checkout at `.ai4x/operation/session-continuity.md`.

For current repository checks, follow the [contributor setup](../../CONTRIBUTING.md#before-changing-code) after cloning.

## Start from GitHub

```sh
git clone --branch trunk git@github.com:normenmueller/ai4X.git ai4X
cd ai4X
```

Read `AGENTS.md`, `.ai4x/BEHAVIOR.md`, `.ai4x/CONTEXT.md`, and the tracked
session-continuity procedure. Start a fresh agent session here with
`Hi Gertrud, wo stehen wir?` or `Hi Gertrud, weiter geht's!`.
No copied prompt, previous chat, local ACTIVE pointer, iCloud directory, or
backup archive is required.

Use the [binding](../../.ai4x/binding/work-continuity.json) for the read-only entry route. Resolve its candidate
against the live Issue, project item, remote branch, Pull Request, and checks.
Read the owning Issue's return context and report the next safe step, including
any genuinely missing Product Owner decision. The live project is
https://github.com/users/normenmueller/projects/3.

After establishing branch-reconstruction authority, create a local tracking
branch from that verified remote branch and repeat discovery there. Do not merge
unfinished work into `trunk` merely to make it discoverable. A greeting alone
does not authorize branch switching, lifecycle changes, or implementation.

## Host prerequisites

Reinstall Git and an AI host that reads the root facade; restore GitHub access
through normal account sign-in. `gh` is useful for Issue and board inspection.
For verification, install the GHC/Cabal versions pinned in `Makefile` and the
REUSE version pinned in `.github/workflows/verify.yml`. Diagram prerequisites
are owned by the render script on its work branch.

Credentials, SSH keys, host settings, and other laptop data are outside this
project recovery path. Re-establish access rather than recovering credentials
from repository files. If GitHub is unavailable, preserve the checkout and
report the missing live evidence; never infer authority from an old backup.

## Historical local material

Old draft Issue bodies, copied reference diagrams, generated previews, and
superseded local Git branches are not prerequisites for the current work route.
Canonical accepted semantics and the actual ai4X diagram live in the published
work branch. Historical backup receipts and provisional checkpoint tools remain
evidence of earlier experiments, not instructions to restore a cloud archive.

Do not search for or recreate an old local target binding. Do not restore an old
handoff or treat it as execution authority. No separate recovery repo is needed.
