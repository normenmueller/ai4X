# Verify a CLI preview for PO feedback

Gertrud keeps the PR in draft during feedback. Follow the [Story status rules](../governance/work-authority.md#verify-haskell-changes) before and after handoff. Early feedback can expose a wording problem before Linux finishes. It cannot authorize [formal PR handoff](../governance/work-authority.md#verify-haskell-changes), merge or release.

## Decide whether Linux can wait

1. Check the current base, PR head and cumulative diff from the trusted merge base, including dependencies, deletions and both sides of renames. Use the [shared selection](../../CONTRIBUTING.md#delivery). Take the union of affected checks and apply the strictest condition.
2. Only a single draft limited to CLI help wording and its corresponding assertions may qualify. The selector flags paths for inspection. Verify by reading the changes and running tests that parsing, completion, streams, exit codes and side effects are unchanged. A change to the parser in the same file or a packaging change still present in the cumulative diff requires full Linux verification. So do platform, shared code, template, verification and uncertain changes.
3. Match the current `verify.yml` run to this PR and revision. Compare its checked-out Git tree with the packaged source tree. Reassess after a base or head change. Resolve differences and obtain matching evidence before handoff. A combined candidate needs full verification on the combination.
4. Require the complete local checks and a successful remote result. Only the intentional Linux deferral in a passing `draft-verify` qualifies for the exception above. Otherwise require [full Linux evidence](../governance/work-authority.md#verify-haskell-changes) for a technical preview. Block on failed, cancelled, missing or stale evidence. If a deferred check later fails, notify the PO, stop further handoff and retest the corrected candidate.

## Verify the installation

Gertrud must complete these steps in order for every ai4X CLI build handed to the PO for hands-on testing. Use the fully qualified Homebrew formula from the designated tap. Developers retain the [Make workflow](../../INSTALL.md) in a separate prefix. PR review alone does not trigger a local installation. Tap changes, artifact publication and releases require their own authorization.

Bind the candidate to its exact source commit, target architecture, archive SHA-256 and a unique, increasing Homebrew preview version. Keep the same candidate throughout. If no previous preview is installed, first install a verified older preview of the same formula. For the first handoff prepare two distinct versions. A reinstall or a no-op cannot demonstrate an upgrade.

1. **Upgrade.** Record the installed baseline version. Run `brew upgrade <formula>` and verify the transition to the candidate version.
2. **Check the upgrade.** Outside the checkout, confirm that `ai4x` resolves to the candidate's Homebrew executable. Check its reported CLI version and exercise basic commands. Use the package version and executable identity to distinguish previews that share a CLI version.
3. **Uninstall.** Run `brew uninstall <formula>`. Confirm the formula is absent and its installed executable and links are gone. Preserve user data and unrelated installations. Report any other `ai4x` on the search path.
4. **Install fresh.** Run `brew install <formula>` from the same tap and verify that Homebrew installed the same candidate.
5. **Verify the fresh install.** Run `brew test <formula>`. In a fresh interactive login shell outside any checkout, with the PO's normal environment, verify the resolved executable again. Run `ai4x --version`, `ai4x --help` and the Story-specific tests against that installation. Check the expected output and exit statuses.
6. **Hand over.** Leave the verified Homebrew candidate installed and ready to run in a new terminal. Give the PO the tested commit, preview version, executable path, results of both installation paths, the scenarios to try and the reason for the selected checks. State explicitly if Linux is still outstanding.

If a step fails or lacks evidence, withhold the handoff. Report the failed step and current installation state. Correct the cause within scope and repeat the affected checks in order. A changed candidate requires a new preview version and the full sequence.
