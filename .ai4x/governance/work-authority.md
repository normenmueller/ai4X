# ai4X Work Authority

Check the [policy](work-authority.json) for the actor, risk and decision owner. Its transitions cover admission and Story delivery. Apply the scope and evidence rules below. A missing transition grants no authority. GitHub owns live decisions.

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

Before any change, even on direct request, check for an open Issue covering it. [Follow that Issue](../operation/issue-intake.md#tracked-changes), including newly captured work.

Without a tracking Issue, a direct PO request authorizes Gertrud to [deliver routine changes](#deliver-a-repository-change) through PR handoff. Respect narrower limits. Report the result and next step. Inspection, review and discussion alone are read-only.

### Capture and admit an Issue

Apply [Issue intake](../operation/issue-intake.md) for capture, deferral, rejection and admission. Only a personal PO move from Inbox to Backlog admits an idea. Verify it and the first `## PO TL;DR` before refinement. Admission never authorizes implementation.

### Assign responsibility

Use [policy actors](work-authority.json). Add only missing assignees. Preserve assignees and review requests. Read back assignments and report mismatches separately. Assignment never grants approval or changes status.

- **Issue.** Add the PO on entry to `Refinement` and Gertrud at the actual `Ready` → `In progress` start.
- **PR.** Assign Gertrud on creation or reuse, including drafts. `CODEOWNERS` requests PO review when ready.

### Start a Story

Gertrud recommends readiness and leaves the Issue in `Refinement`. The personal Ready move defined in the [transition policy](work-authority.json) authorizes implementation of that Story within its agreed scope through `In review`. No second start approval is needed.

Immediately before starting, run `python -B .ai4x/utl/check_ready.py NUMBER` from trusted, current `trunk` with the [repository check environment](../../CONTRIBUTING.md#before-changing-code) and [agent login](#identity-and-permission-separation). The [reader](../utl/check_ready.py) verifies the latest move on the current board item against the policy. Only exit 0 supplies matching GitHub evidence. Stop on failure, known delegation, ambiguity, changed scope or blocked dependencies. Report the gap and leave the Story untouched. Never reuse an earlier result or run this check for a greeting.

For a named Story, check that Story directly. When choosing the next Story, take the first eligible Story in the current Epic’s Focus order. Respect an explicit allocation to another implementer. Stop if responsibility is unclear. Explain skipped candidates. If none can start, report the blocker or empty selection. Stop selection if the Epic or order is unclear. When work begins, Gertrud moves the Story to `In progress`. Each authorization covers one Story.

Follow [delivery](#deliver-a-repository-change) and the [review gate](#apply-lifecycle-decisions) through `In review`. Correct rejected work within scope. Honor narrower instructions. Scope expansion and separate protected effects require their own authority.

### Merge, release and retire a branch

The PO personally performs the squash merge into `trunk`. Hand the reviewed revision to the PO once the required checks pass.

For v0.1, integrate each accepted Story directly into `trunk` across milestones. Milestones group work for planning and can contribute to the same release. A release requires a separate PO decision identifying the version and the tested commit on `trunk`. Tag that exact commit and publish the approved release under the PO’s release authorization.

After a reported merge, verify only the affected work. Preserve sources on missing, conflicting or changed evidence. Name the gap and decision owner, hold the dependent effect and repeat only affected checks.

1. Verify the PO as merger, base, reviewed PR head, squash revision on published `trunk` and actual integrated tree. Confirm required results. Reuse a result only for the same procedure and tested inputs. Follow [CI integration](#verify-haskell-changes). Skip duplicate local checks. Fast-forward only a clean checkout.
2. Check each closing line against the Issue and board. For a Story run `python3 -B util/repository/github/project.py complete NUMBER PR REVIEWED_HEAD` on trusted `trunk`. After the approved Inbox rollout add `--apply` and verify `COMPLETED` and `In review` → `Done`. For other completed Issues use [manual completion](../operation/issue-intake.md#manual-completion). Expect a submitted Story without a closing line to remain open in `In review`. Leave incidental references untouched. A link, status or closure grants no authority. Report gaps and reread both records before retrying.
3. Apply [checkpoint maintenance](../operation/session-continuity.md#prepare-in-the-current-session) only if the active return changes. Test clean recovery on request, on relevant entry changes or when acceptance requires it.
4. The PO authorizes retirement of matching local and remote topic branches after verified integration. In the registered topic worktree, use `python3 -B util/repository/verify-delivery.py retirement <branch> <PR> <reviewed-head-sha>` after fetching published `trunk`. It checks routine squash preservation, tips, open PRs and local work without deleting anything. If the integrated tree differs, verify preservation of the actual changes separately. Recheck active worktrees. Before removing a particular worktree, confirm its removal authority, registration, path, branch and absence of work to preserve, including staged, tracked, untracked and ignored files. Keep uncertain or moved targets intact.
5. Retire only unused branches. Bind local and remote deletion to the verified tips and confirm remaining refs. After worktree removal, use `rmdir` for empty grouping directories. Stop at a nonempty directory or the worktrees’ parent.

## Work envelope and exact effects

Use the smallest scope that covers the risk. Confirm these facts and read the subsections for every intended effect.

- owning Issue or the direct PO instruction permitted by the applicable risk path;
- repository and work branch;
- outcome, scope, acceptance criteria, and explicit exclusions;
- exact protected remote targets and revision/digest facts needed by a material
  effect.

Ordinary in-scope local edits do not require per-file approval or predeclared digests. Missing, stale, or conflicting facts required for a material external or protected effect fail closed.

### Deliver a repository change

For tracked changes, [verify PR links](../operation/issue-intake.md#tracked-changes) before handoff.

1. **Prepare the worktree.** Keep the primary checkout on `trunk`. Inspect `git worktree list --porcelain`. For new work, use `git worktree add -b <branch> <sibling-path> <published-trunk-oid>`. The sibling path mirrors the branch name under the directory containing the primary checkout, for example `doc/update-guide/`. For existing work, inspect and reuse its matching worktree. Preserve unexpected changes and occupied paths.
2. **Verify before editing.** In the topic worktree run `python3 util/repository/verify-delivery.py worktree <branch> --new`. This compares a new branch with live published `trunk`. Omit `--new` when resuming an existing branch, including one newly checked out on this machine. Resolve a failed check before editing. For a fresh-session greeting, follow [Cold Start](../operation/session-continuity.md) from published `trunk` unless a branch-specific return route was explicitly prepared.
3. **Prepare the revision.** Make the authorized change. For a Project Memory change, record in the PR which Corpus contracts were compared and what changed or why the decision belongs to this project. Run the [proportionate repository checks](../../CONTRIBUTING.md#delivery) and obtain any required independent review. For an implementation Story, publish the first reviewable commit as a linked draft PR using step 4, then continue verification and independent review on that PR. Commit with the authorized identity. Honor an expressly narrower stopping point.
4. **Publish and follow CI.** Push the topic branch. Before creating a PR, even on retry, check for an open match by repository, branch and base. Open or reuse the focused PR against `trunk` and [assign responsibility](#assign-responsibility). Keep the same Story draft PR through the gate below. Follow checks, diagnose failures and fix within scope. Repeat affected checks and review on revision.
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

- **Self-application.** At refinement of each Issue or idea, state how ai4X will use and test the result or why that does not apply. Link the relevant Portfolio entry, justify a distinct gap or explain why the result stays local. Before final acceptance, recheck both against actual results. Reuse Issue or PR evidence and flag gaps. Propose a new Issue only for a valuable gap no existing Issue covers.
- GitHub Issues and the board own work state. Keep each Issue on the board. Read back both after an authorized transition, including pause and resume. Report mismatches and correct only within authority. Never set `Ready`, including repairs or relayed approval. Apply the [start rule](#start-a-story). Capturing an idea or automatic Backlog placement supplies no PO approval.
- **User benefit.** At refinement, name the intended outcome in the title. Check that the [PO TL;DR](../operation/issue-intake.md#triage) says who needs what and why. If only the proposed solution is clear, clarify the need with the PO. Use the [acceptance criteria](../../src/res/corpus/governance/quality/requirements.md) to show how the user can tell the need is met.
- Use native relationships and `level:*` labels for structure. Omit `Epic:` and `Story:` title prefixes. Refine the Epic outcome and milestone contribution with its first Story, moving both to `Refinement`. Refine subsequent Stories as their turn approaches. Move the Epic to `In progress` when its first Story starts.
- Keep each implementation Story `In progress` with its own linked draft PR through [independent review](../TEAM.md#independent-reviewer). Resolve material findings and repeat affected checks and review. When all required checks pass and evidence covers the acceptance criteria, mark the PR ready, verify handoff and move the Story to `In review` for PO review.
- Keep product and governance decisions human. Only the PO decides `Done`. Apply [manual completion](../operation/issue-intake.md#manual-completion) or automate only on a [verified PO squash merge](#merge-release-and-retire-a-branch) with a closing keyword. Once all Stories are merged and `Done`, check the integrated Epic against its criteria and dependencies before requesting completion.
- Verify authority for each publication, merge, closure, deletion, rewrite or force-push. Administration bypass and force-push are reserved for PO emergencies.

## Identity and permission separation

Use the dedicated agent account. The sole PO connection exception is [one requested idea capture](../operation/issue-intake.md#delegated-capture). It supplies no PO decision.

For agent-authored commits set Gertrud’s Git author and committer identity for that operation. Read back both identities on the resulting commit before publication. Before any other authorized GitHub write, verify the authenticated login against the primary agent in the policy. Stop if the login differs or cannot be verified. For agent lookup and delivery, provide an executable `gh-gertrud` on the host's `PATH` using GitHub CLI with a dedicated configuration.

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
