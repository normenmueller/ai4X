# Contributing

Thank you for contributing to ai4X.

## How a request becomes a contribution

Have an idea? Describe the need in a new Issue. The Product Owner [reviews ideas in the Inbox](GOVERNANCE.md#board). A brief description is enough to get started.

For a question, Gertrud checks the source and answers. For a change, she checks scope, risk and [authority](.ai4x/governance/work-authority.md#risk-paths) first. The Product Owner (PO) decides whether a Story is ready. If authority is unclear, Gertrud pauses the affected action.

```mermaid
flowchart TD
    A{"What authorizes the change?"}
    A -->|Implementation Story| B["Verify the PO's personal move to Ready"]
    B -->|Verified at start| C["Move to In progress and implement"]
    C --> D["Open a linked draft PR at the first reviewable commit"]
    D --> E["Run checks and independent review"]
    E -->|Material findings| F["Correct the draft and repeat affected checks"]
    F --> E
    E -->|More feedback| D2["Keep the PR in draft and incorporate feedback"]
    D2 --> E
    E -->|Feedback complete and checks passed| G["Mark the PR ready and verify handoff"]
    G --> H["Move the Story to In review"]
    A -->|Direct request within scope| I["Make the change and run the required checks and review"]
    I --> J["Publish or reuse the PR and verify handoff"]
    H --> K["The PO reviews and decides whether to squash merge"]
    J --> K
```

The [team rules](.ai4x/TEAM.md) identify when specialists or independent reviewers are needed. A Story stays in progress during technical review. The PO decides whether to accept the result.

## Issue labels

[GitHub labels](https://github.com/normenmueller/ai4X/labels) help you find related Issues. The [board](GOVERNANCE.md#board) shows progress and the Product Owner decides when work may start.

### What outcome do you expect?

| Kind | Expected result |
| --- | --- |
| `kind:research` | New knowledge from testing a hypothesis or establishing a formal result. |
| `kind:discovery` | A clearer need, problem or set of possible approaches. |
| `kind:evaluation` | An assessment of a named approach or a comparison against explicit criteria. |
| `kind:feature` | A new or improved capability for users or contributors. |
| `kind:bug` | A correction that restores expected behavior. |
| `kind:chore` | Maintenance, housekeeping or routine governance work. |

When responsibilities change, finding out what a team needs is **discovery**. Comparing two existing setups against those needs is **evaluation**. Testing whether one agent can adapt its capabilities while preserving accountability is **research** ([#216](https://github.com/normenmueller/ai4X/issues/216)).

### Which part of ai4X is affected?

| Area | Scope |
| --- | --- |
| `area:curation` | Match needs to capabilities, select roles and compose a team. |
| `area:governance` | Decide who may act, what checks apply and what evidence counts. |
| `area:integration` | Connect ai4X to AI hosts or external systems through technical interfaces. |
| `area:usage` | Introduce ai4X into a project, keep local practices when updating it or coordinate work across projects. |
| `area:distribution` | Package, release, install and upgrade ai4X. |
| `area:knowledge` | Find, understand and share knowledge through guides and onboarding. |
| `area:portfolio` | Maintain and reuse the capabilities, agent profiles and other offerings in the ai4X Portfolio. |

“What would ai4X add to the agent setup I already use?” combines `kind:evaluation` and `area:usage` ([#293](https://github.com/normenmueller/ai4X/issues/293)). “How can two AI hosts resume work with the same team?” concerns `area:integration` ([#161](https://github.com/normenmueller/ai4X/issues/161)).

### What else does the label tell you?

| Label | Meaning |
| --- | --- |
| `topic:tsr` | [Typed separation of responsibilities](doc/usp.md#typed-separation-of-responsibilities) across areas, including typed declarations, invariants and verifiable workflow transitions. |
| `level:epic` | A larger outcome that groups related Stories. |
| `level:story` | A scoped outcome with its own acceptance criteria. GitHub's parent and sub-issue links show the hierarchy. |
| `signal:cold-start` | The single open Issue a new session reads to resume work on `trunk`. |
| `signal:deferred` | The Product Owner reviewed the idea in the Inbox and postponed the decision to admit it to the Backlog. |

## Before changing code

For repository checks, install the [JSON Schema dependency](utl/repository/requirements.txt) in an isolated Python environment. Run the checks in that environment or pass its interpreter to Make with `JSON_PYTHON`.

```sh
python3 -m venv .ai4x/local/checks/venv
. .ai4x/local/checks/venv/bin/activate
python -m pip install -r utl/repository/requirements.txt
```

See [Hybrid Project Memory and Corpus](doc/system-design/project-architecture/structured-data.md) for the format choices and verification commands.

1. Follow the [project entry](AGENTS.md) to find your role and the relevant sources.
2. Confirm the intended outcome and acceptance criteria. Follow [work authority](.ai4x/governance/work-authority.md#risk-paths) to determine when a Ready Issue is required.
3. Load only the context, source, tests, and documentation needed for the change.

## Delivery

- Use `feat/*`, `fix/*`, `doc/*`, `chore/*`, or `refactor/*`. Follow the [worktree and PR checks](.ai4x/governance/work-authority.md#deliver-a-repository-change) before editing and at handoff.
- Keep one coherent, reviewable change per pull request.
- Add tests in proportion to behavior and risk.
- During development, test the affected behavior. Before committing, run `python3 -B utl/repository/verification_scope.py --local origin/trunk` from the repository root with an up-to-date base. This uses the [same selection as CI](utl/repository/verification_scope.py) and includes committed, staged, unstaged and untracked changes. Inspect the cumulative diff and its dependencies.
- For repository documentation alone, run `make structure-check licensing-check` and `git diff --check`. For technical, mixed or uncertain changes, run `make verify`. CLI help changes, verification rules and Markdown embedded in generated projects all count as technical. Exercise changed entry behavior under the [Cold Start rule](.ai4x/governance/cold-start-verification.md).
- For CLI completion changes, run `make completion-check` with Bash, Zsh, Fish and Python 3.10 or later on your path. This exercises Tab in isolated terminals against the built CLI. The Linux job runs the same test.
- Use clear Conventional Commit messages and squash merge.
- When a public contract changes, update its guide. Distinguish the design from behavior verified for a particular version. Link to the [source for each claim](.ai4x/context/architecture.md#recording-architecture-decisions).

### Feedback and review

Keep the PR in draft during feedback. Return it to draft if development resumes. A technical draft first runs structure and licensing. A [Mac preview](.ai4x/operation/cli-preview.md) limited to verified CLI help wording and matching tests can receive early feedback after those checks and the complete local and Homebrew tests. The file list alone cannot establish that the parser is unchanged. Other technical previews require Linux first.

Once feedback is complete, confirm [full Linux verification](.ai4x/governance/work-authority.md#verify-haskell-changes) on the current technical revision before requesting formal review. Re-run all jobs on the current draft when needed. A passing `draft-verify` never satisfies the required `verify` check.

## After a merge

Verify the PO’s merge, the integrated revision, required checks and any linked Story. Use a separate line such as `Closes #123` in the implementation PR description to close the Story on merge. The [integration check](.ai4x/governance/work-authority.md#merge-release-and-retire-a-branch) verifies the completed closure before recording Done. Without that instruction the Story stays open in review until the PO decides. Reuse a passing result only when the procedure and tested inputs match. Required checks on `trunk` still run.

Update the [handoff](.ai4x/operation/session-continuity.md#prepare-in-the-current-session) only when the next person or agent needs different information. Check that the change is preserved and local work is safe before [retiring a branch](.ai4x/governance/work-authority.md#merge-release-and-retire-a-branch).

See [Governance](GOVERNANCE.md) for board decisions and responsibilities.

## Licensing

Submit only material you are authorized to license. Preserve notices and follow
the path assignments in [REUSE.toml](REUSE.toml) and [LICENSING.md](LICENSING.md).
