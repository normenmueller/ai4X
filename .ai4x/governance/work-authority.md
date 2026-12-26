# ai4X Work Authority

The [policy](work-authority.json) identifies the decision owner. For conditions, exceptions or action, check the actor, risk and transition there and apply the relevant scope and evidence rules below. The transition list covers Stories from Refinement onward. A missing transition grants no authority. GitHub owns live decisions.

## Independent dimensions

Treat these as separate observations:

```text
Work status             <- live GitHub project item
Execution authorization <- current explicit PO decision + exact work contract
Acceptance gate         <- required review, Pull Request, and checks
Technical permission    <- sandbox, credentials, provider and host controls
```

For a Story, the PO’s personal [Ready transition](#atomic-work-unit-authority) is the explicit decision. A status snapshot, assignment or green check alone grants no authority. A PO decision cannot override a denied technical control.

## Risk paths

Classify the change using `risk` in the policy. A direct PO request can cover Routine work without an Issue. Significant changes to the product or architecture need an exact Ready Story.

Treat authority, governance, security, lifecycle, destructive, release, merge, cleanup and materially irreversible effects as Protected. When no Issue is required, the PO may authorize each effect directly by naming the actor, target, effect and bounds. All applicable Issue requirements, reviews, checks, technical controls and PO reservations still apply.

When uncertain between paths, use the higher-risk path or ask one focused question if the distinction materially changes the result.

## Atomic work-unit authority

A direct PO request to change routine repository content authorizes Gertrud to prepare its topic worktree, edit, verify, commit, push the topic, open or reuse its focused PR against `trunk`, follow CI and hand the checked revision to the PO. An explicitly narrower request ends at its stated effect. Report the result and the outstanding delivery step. A request to inspect, review or discuss grants read-only access unless the PO also requests a change.

### Assign responsibility

For every Issue entering `Refinement`, add the Product Owner. At the actual `Ready` → `In progress` start, add Gertrud alongside the PO. Use the [policy actors](work-authority.json). Add only missing assignees and preserve everyone already assigned. Read back the assignments. Report any mismatch separately. An assignment never grants approval or changes status.

### Start a Story

Gertrud recommends readiness and leaves the Issue in `Refinement`. The personal Ready move defined in the [transition policy](work-authority.json) authorizes implementation of that Story within its agreed scope through `In review`. No second start approval is needed.

Immediately before starting, run `python -B .ai4x/utl/check_ready.py NUMBER` from trusted, current `trunk` with the [repository check environment](../../CONTRIBUTING.md#before-changing-code) and [agent login](#identity-and-permission-separation). The [reader](../utl/check_ready.py) verifies the latest move on the current board item against the policy. Only exit 0 supplies matching GitHub evidence. Stop on failure, known delegation, ambiguity, changed scope or blocked dependencies. Report the gap and leave the Story untouched. Never reuse an earlier result or run this check for a greeting.

For a named Story, check that Story directly. When choosing the next Story, take the first eligible Story in the current Epic’s Focus order. Respect an explicit allocation to another implementer. Stop if responsibility is unclear. Explain skipped candidates. If none can start, report the blocker or empty selection. Stop selection if the Epic or order is unclear. When work begins, Gertrud moves the Story to `In progress`. Each authorization covers one Story.

```text
implementation
-> capability-matched co-authoring when triggered
-> for implementation Stories, publish the first reviewable commit and open its linked draft PR
-> independent review when required
-> corrections within the same scope
-> verification
-> publish the verified revision and follow PR checks
-> In review
```

The Ready Issue covers only the declared work through `In review`. Apply the exact effects named in a narrower PO instruction. A request to inspect or verify locally authorizes reading and reporting. Editing or committing the result requires authority for that additional effect. Correct a rejected review within the same scope. Scope expansion, releases, destructive actions and other protected effects need their own exact authority.

### Merge, release and retire a branch

The PO personally performs the squash merge into `trunk`. Hand the reviewed revision to the PO once the required checks pass.

For v0.1, integrate each accepted Story directly into `trunk` across milestones. Milestones group work for planning and can contribute to the same release. A release requires a separate PO decision identifying the version and the tested commit on `trunk`. Tag that exact commit and publish the approved release under the PO’s release authorization.

The PO’s standing instruction authorizes retirement of the matching local and remote topic branches after a verified merge. Confirm their tips match the merged PR head, the work is preserved in `trunk`, and no open PR, active worktree or local changes need the branch. Delete only the verified revisions and confirm the remaining refs. Preserve the branch if a check is inconclusive.

Before retiring a worktree, confirm its registered path and branch, the merged PR head, and that its tracked, untracked and ignored contents contain no work that needs preserving. Confirm authority to remove that particular worktree. Leave unexpected content or a moved ref intact. For remote retirement, bind deletion to the verified expected tip. Verify preservation against the actual squash result on published `trunk`.

After removing a local worktree, use `rmdir` to remove any empty grouping directories left by its branch name (for example, `chore/` or `feat/`). Stop at the first nonempty directory or the directory that holds the worktrees.

## Work envelope and exact effects

Use the smallest scope that covers the risk. Confirm these facts and read the subsections for every intended effect.

- owning Issue or the direct PO instruction permitted by the applicable risk path;
- repository and work branch;
- outcome, scope, acceptance criteria, and explicit exclusions;
- exact protected remote targets and revision/digest facts needed by a material
  effect.

Ordinary in-scope local edits do not require per-file approval or predeclared digests. Missing, stale, or conflicting facts required for a material external or protected effect fail closed.

### Deliver a repository change

1. **Prepare the worktree.** Keep the primary checkout on `trunk`. Inspect `git worktree list --porcelain`. For new work, use `git worktree add -b <branch> <sibling-path> <published-trunk-oid>`. The sibling path mirrors the branch name under the directory containing the primary checkout, for example `doc/update-guide/`. For existing work, inspect and reuse its matching worktree. Preserve unexpected changes and occupied paths.
2. **Verify before editing.** In the topic worktree run `python3 util/repository/verify-delivery.py worktree <branch> --new`. This compares a new branch with live published `trunk`. Omit `--new` when resuming an existing branch, including one newly checked out on this machine. Resolve a failed check before editing. For a fresh-session greeting, follow [Cold Start](../operation/session-continuity.md) from published `trunk` unless a branch-specific return route was explicitly prepared.
3. **Prepare the revision.** Make the authorized change. For a Project Memory change, record in the PR which Corpus contracts were compared and what changed or why the decision belongs to this project. Run the [proportionate repository checks](../../CONTRIBUTING.md#delivery) and obtain any required independent review. For an implementation Story, publish the first reviewable commit as a linked draft PR using step 4, then continue verification and independent review on that PR. Commit with the authorized identity. Honor an expressly narrower stopping point.
4. **Publish and follow CI.** Push the topic branch. Look up the open PR for its repository, branch and base before creating one, including after an interrupted request. Open or reuse the focused PR against `trunk`. For an implementation Story, use the same draft PR through the lifecycle gate below. Follow pending checks. Diagnose failures and correct them within scope. A revision change requires renewed affected checks and review.
5. **Hand off the PR.** Run `python3 util/repository/verify-delivery.py handoff <branch>` in the topic worktree. Confirm any additional Issue-specific gates. Give the PO the verified PR URL and commit. If a gate needs unavailable evidence or a new decision, report which action remains. The PO performs the squash merge.

### Hand off a CLI preview for PO testing

Gertrud must complete these steps in order for every ai4X CLI build handed to the PO for hands-on testing. Use the fully qualified Homebrew formula from the designated tap. Developers retain the [Make workflow](../../INSTALL.md) in a separate prefix. PR review alone does not trigger a local installation. Tap changes, artifact publication and releases require their own authorization.

Bind the candidate to its exact source commit, target architecture, archive SHA-256 and a unique, increasing Homebrew preview version. Keep the same candidate throughout. If no previous preview is installed, first install a verified older preview of the same formula. For the first handoff prepare two distinct versions. A reinstall or a no-op cannot demonstrate an upgrade.

1. **Upgrade.** Record the installed baseline version. Run `brew upgrade <formula>` and verify the transition to the candidate version.
2. **Check the upgrade.** Outside the checkout, confirm that `ai4x` resolves to the candidate's Homebrew executable. Check its reported CLI version and exercise basic commands. Use the package version and executable identity to distinguish previews that share a CLI version.
3. **Uninstall.** Run `brew uninstall <formula>`. Confirm the formula is absent and its installed executable and links are gone. Preserve user data and unrelated installations. Report any other `ai4x` on the search path.
4. **Install fresh.** Run `brew install <formula>` from the same tap and verify that Homebrew installed the same candidate.
5. **Verify the fresh install.** Run `brew test <formula>`. In a fresh interactive login shell outside any checkout, with the PO's normal environment, verify the resolved executable again. Run `ai4x --version`, `ai4x --help` and the Story-specific tests against that installation. Check the expected output and exit statuses.
6. **Hand over.** Leave the verified Homebrew candidate installed and ready to run in a new terminal. Give the PO the tested commit, preview version, executable path, results of both installation paths and the scenarios to try.

If a step fails or lacks evidence, withhold the handoff. Report the failed step and current installation state. Correct the cause within scope and repeat the affected checks in order. A changed candidate requires a new preview version and the full sequence.

### Record a working agreement during a Story

When the PO adopts an improvement to how the team works, record it in the owning Project Memory file. Check the corresponding Corpus contract and update it in the same PR if the lesson applies across projects. If the change belongs to the active Story’s acceptance criteria, include it in its draft PR. Otherwise, deliver the working agreement in a small, separate PR against `trunk`. The PO’s agreement authorizes the documentation change without a separate tracking Issue. Separate implementation work, such as changing CI, follows its own work contract.

Gertrud handles the worktree, applicable review and checks. The PO squash-merges the PR. Continue independent Story work while the agreement is in review. If the Story depends on the agreement, bring the merged revision into the Story branch before relying on it and verify the updated Story revision.

### Verify Haskell changes

For technical changes, match the completed `verify.yml` pull request run to the current PR head. Gertrud runs `gh-gertrud run rerun <run-id>` (all jobs) to obtain the full Linux `verify` after `draft-verify` or when full verification is missing.

- **Development.** Test the affected Haskell code locally. Routine draft pushes run the remote structure and licensing checks.
- **Handoff.** For changes requiring Haskell verification, confirm full Linux success on the current revision before marking a draft ready, moving to `In review`, handing off or merging. A new push invalidates earlier evidence. On a reviewable PR it triggers the full check automatically.
- **Integration.** After a squash merge to `trunk`, reuse the successful PR Haskell check only when the expected workflow ran that check and the Git tree it actually tested matches the merged tree. Link the source run in the verification summary. If the tree differs or the evidence is missing or inconclusive, run the full Linux check for changes requiring Haskell verification. Keep structure, licensing, and the required aggregate on `trunk`.

Apply the existing documentation-only classification and release checks.

### Apply lifecycle decisions

- GitHub Issues and the board own work state. Keep each Issue on the board and reflect the authorized stage reached when work starts, pauses, resumes, enters review or completes. Correct stale status only within your authority. Never set `Ready`, even to repair a mismatch or relay chat approval. Follow the [PO transition rule](#atomic-work-unit-authority). Read back Issue state and board status before reporting a transition. Report any mismatch.
- Require human approval for product and governance decisions. Only the PO decides `In review -> Done`. Automation may execute it only upon the PO’s squash merge with an explicit Issue closing keyword.
- Without a closing keyword, a merged implementation remains open in
  `In review` until the Product Owner separately decides Issue closure and
  `Done`. Verify the Issue and Project effects after every merge.
- Review every implementation Story independently before merge, resolve every
  material finding, and rerun the proportionate verification gates. Keep the
  Story `In progress` during implementation, local verification, and independent
  technical review. Move it to `In review` only when its focused pull request is
  published with explicit authority, all Issue-required verification is green,
  and it is ready for Product Owner review. Acceptance evidence shows how checks cover the Story criteria. PO acceptance remains a separate decision.
- Use the [independent reviewer criteria](../TEAM.md#independent-reviewer) for findings, evidence and residual risks.
- When selecting the first Story of an Epic, move both to `Refinement`. Clarify the Epic outcome and its contribution to the milestone, and refine the selected Story's acceptance criteria. Pull subsequent Stories into refinement as their turn approaches.
- Each implementation Story has its own linked PR against `trunk`. Keep it in draft during implementation and technical review, then mark it ready for review at the Story’s existing `In review` gate. The parent Epic tracks the integrated outcome across these PRs.
- When the first Story starts, also move its Epic to `In progress`. The Epic tracks the overall work while its Stories pass through their own review and acceptance gates. A milestone may ship while the Epic continues into a later release.
- After all Stories of an Epic are merged and `Done`, review the integrated Epic
  against its acceptance criteria and dependency boundaries before requesting
  Epic `Done`. Do not defer Story-level review until that final Epic review.
- Keep Issue titles outcome-focused. Native relationships and `level:*` labels own structural level, so do not prefix titles with `Epic:` or `Story:`.
- Do not publish, merge, close, delete, rewrite, or force-push without authority covering that exact effect.
- Repository administration bypass and force-push capability remain available to the Product Owner for emergencies. They are not normal delivery paths.

## Identity and permission separation

For agent-authored commits set Gertrud’s Git author and committer identity for that operation. Read back both identities on the resulting commit before publication. Before an authorized GitHub write, verify the authenticated login against the primary agent in the policy. Stop if the login differs or cannot be verified. For Issue lookup and agent work, provide an executable `gh-gertrud` on the host's `PATH` using GitHub CLI with a dedicated configuration.

```sh
#!/bin/sh
unset GH_TOKEN GITHUB_TOKEN GH_HOST
GH_CONFIG_DIR="$HOME/.config/gh-gertrud" exec gh "$@"
```

Sign in as the primary agent with `gh-gertrud auth login` and verify `gh-gertrud api user --jq .login` against the policy. Keep personal credentials separate.

For a Git push, including remote branch retirement, authenticate the actual Git transport as Gertrud. On this workstation use the repository’s HTTPS URL with the per-command Git options `-c credential.helper= -c 'credential.helper=!gh-gertrud auth git-credential'`. A CLI login check alone does not identify the SSH key used by `origin`. Stop if the transport identity is uncertain.

Record PO authority through the personal board transition, explicit decision or merge action. A sandbox or credential prompt supplies no product authority.

## Program boundary

Each authorization covers one bounded assignment under the applicable risk path. A mandate for a sequence of Issues is separate Portfolio research in #190.
