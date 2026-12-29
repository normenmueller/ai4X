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
    E -->|Passed| G["Mark the PR ready and verify handoff"]
    G --> H["Move the Story to In review"]
    A -->|Direct request within scope| I["Make the change and run the required checks and review"]
    I --> J["Publish or reuse the PR and verify handoff"]
    H --> K["The PO reviews and decides whether to squash merge"]
    J --> K
```

The [team rules](.ai4x/TEAM.md) identify when specialists or independent reviewers are needed. A Story stays in progress during technical review. The PO decides whether to accept the result.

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
- For changes confined to [CI’s documentation paths](.github/workflows/verify.yml), run `make structure-check licensing-check` and `git diff --check`. For technical, mixed or uncertain changes, run `make verify`. Exercise any changed entry behavior according to the [Cold Start rule](.ai4x/governance/cold-start-verification.md).
- For CLI completion changes, run `make completion-check` with Bash, Zsh, Fish and Python 3.10 or later on your path. This exercises Tab in isolated terminals against the built CLI. The Linux job runs the same test.
- Use clear Conventional Commit messages and squash merge.
- When a public contract changes, update its guide. Distinguish the design from behavior verified for a particular version. Link to the [source for each claim](.ai4x/context/architecture.md#recording-architecture-decisions).

## After a merge

Verify the PO’s merge, the integrated revision, required checks and any linked Story. Use a separate line such as `Closes #123` in the implementation PR description to close the Story on merge. The [integration check](.ai4x/governance/work-authority.md#merge-release-and-retire-a-branch) verifies the completed closure before recording Done. Without that instruction the Story stays open in review until the PO decides. Reuse a passing result only when the procedure and tested inputs match. Required checks on `trunk` still run.

Update the [handoff](.ai4x/operation/session-continuity.md#prepare-in-the-current-session) only when the next person or agent needs different information. Check that the change is preserved and local work is safe before [retiring a branch](.ai4x/governance/work-authority.md#merge-release-and-retire-a-branch).

See [Governance](GOVERNANCE.md) for board decisions and responsibilities.

## Licensing

Submit only material you are authorized to license. Preserve notices and follow
the path assignments in [REUSE.toml](REUSE.toml) and [LICENSING.md](LICENSING.md).
