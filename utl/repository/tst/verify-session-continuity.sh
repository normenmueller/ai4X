#!/bin/sh
set -eu

script_directory=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
repository=$(CDPATH= cd -- "$script_directory/../../.." && pwd -P)
verifier=$repository/utl/repository/verify-session-continuity.sh
fixture_branch=feature/session-continuity-fixture
scratch_parent=$repository/.ai4x/local/verification
mkdir -p "$scratch_parent"
scratch_root=$(mktemp -d "$scratch_parent/session-continuity.XXXXXX")

cleanup() {
  case "$scratch_root" in
    "$scratch_parent"/session-continuity.*) rm -rf "$scratch_root" ;;
    *) printf 'refusing unsafe test cleanup: %s\n' "$scratch_root" >&2 ;;
  esac
}
trap cleanup EXIT HUP INT TERM

# Edit a single value without depending on JSON key order or indentation.
change() {
  python3 -B - "$@" <<'PY'
import json, sys
from pathlib import Path
p, key, value = Path(sys.argv[1]), *sys.argv[2:]
obj = json.loads(p.read_bytes())
obj[key] = value
p.write_text(json.dumps(obj, indent=2) + "\n")
PY
}

duplicate_key() {
  sed -i.bak '1s/^{/{"issue":"#189",/' "$1"
  rm "$1.bak"
}

make_fixture() {
  target=$1
  mkdir -p "$target/.github/workflows" "$target/.ai4x/context" \
    "$target/.ai4x/governance" "$target/.ai4x/operation"
  cp "$repository/.ai4x/.gitignore" "$target/.ai4x/.gitignore"
  cp "$repository/AGENTS.md" "$target/AGENTS.md"
  cp "$repository/.github/copilot-instructions.md" "$target/.github/copilot-instructions.md"
  cp "$repository/.github/workflows/verify.yml" "$target/.github/workflows/verify.yml"
  cp "$repository/.ai4x/BEHAVIOR.md" "$target/.ai4x/BEHAVIOR.md"
  cp "$repository/.ai4x/CONTEXT.md" "$target/.ai4x/CONTEXT.md"
  mkdir -p "$target/.ai4x/binding" "$target/.ai4x/coordination"
  cp "$repository/.ai4x/coordination/handoff.json" "$target/.ai4x/coordination/handoff.json"
  touch "$target/.ai4x/coordination/work-management.md"
  cp "$repository/.ai4x/binding/github.json" "$target/.ai4x/binding/github.json"
  change "$target/.ai4x/binding/github.json" branch "$fixture_branch"
  change "$target/.ai4x/binding/github.json" issue '#188'
  git -C "$target" init -q
  git -C "$target" add .ai4x/coordination/handoff.json .ai4x/binding/github.json
  for owner in team.json startup.json governance/work-authority.json; do
    cp "$repository/.ai4x/$owner" "$target/.ai4x/$owner"
  done
  cp "$repository/.ai4x/TEAM.md" "$target/.ai4x/TEAM.md"
  for role_file in "$repository"/.ai4x/agent/*/ROLE.md; do
    role_directory=${role_file%/ROLE.md}
    destination=$target/.ai4x/agent/${role_directory##*/}
    mkdir -p "$destination"
    cp "$role_file" "$destination/ROLE.md"
  done
  cp "$repository/.ai4x/governance/work-authority.md" "$target/.ai4x/governance/work-authority.md"
  cp "$repository/.ai4x/operation/session-continuity.md" "$target/.ai4x/operation/session-continuity.md"
  cp "$repository/.ai4x/context/curation.md" "$target/.ai4x/context/curation.md"
  cp "$repository/.ai4x/context/need-to-capability.md" "$target/.ai4x/context/need-to-capability.md"
}

make_git_fixture() {
  target=$1
  make_fixture "$target"
  git -C "$target" config user.name 'ai4X fixture'
  git -C "$target" config user.email 'fixture@ai4x.invalid'
  git -C "$target" add .
  git -C "$target" commit -q -m fixture
  git -C "$target" branch -M trunk
}

write_active_pointer() {
  target=$1
  worktree=$2
  branch=$3
  mkdir -p "$target/.ai4x/local"
  printf '%s\n' \
    '# ai4X Active Worktree Pointer' \
    'Schema: ai4x-active-worktree-pointer-v1' \
    "Worktree: $worktree" \
    "Expected Branch: $branch" \
    > "$target/.ai4x/local/ACTIVE.md"
}

expect_failure() {
  name=$1
  shift
  if "$@" >"$scratch_root/$name.out" 2>&1; then
    printf 'expected failure was accepted: %s\n' "$name" >&2
    exit 1
  fi
}

valid=$scratch_root/valid
make_fixture "$valid"
change "$valid/.ai4x/binding/github.json" issue '#188'
"$verifier" "$valid" "$fixture_branch" clean | grep -F '#188' >/dev/null
change "$valid/.ai4x/binding/github.json" issue 'none'
"$verifier" "$valid" "$fixture_branch" clean | grep -F 'direct PO assignment' >/dev/null
change "$valid/.ai4x/binding/github.json" issue 'unknown'
expect_failure malformed-owner "$verifier" "$valid" "$fixture_branch" clean
change "$valid/.ai4x/binding/github.json" issue 'signal:cold-start'
expect_failure label-on-topic-branch "$verifier" "$valid" "$fixture_branch" clean

entry_source=$scratch_root/entry-source
make_git_fixture "$entry_source"
entry_target=$entry_source/.ai4x/local/worktrees/entry
git -C "$entry_source" worktree add -q -b "$fixture_branch" "$entry_target"
write_active_pointer "$entry_source" '.ai4x/local/worktrees/entry' "$fixture_branch"
entry_state=$entry_target/.ai4x/binding/github.json
# Pin the fixture binding independently of the development branch's current Issue.
change "$entry_state" issue 'none'
git -C "$entry_target" add .ai4x/binding/github.json
git -C "$entry_target" commit -q --allow-empty -m 'Bind fixture to direct assignment'
expect_failure no-direct-return "$verifier" "$entry_target" --enter
grep -F 'missing or ambiguous direct return point' "$scratch_root/no-direct-return.out" >/dev/null
git -C "$entry_target" commit -q --allow-empty -m 'Duplicate return point' \
  -m 'AI4X-Return:
AI4X-Return: Verified the example. Next check the links.'
expect_failure duplicate-direct-return "$verifier" "$entry_target" --enter
grep -F 'missing or ambiguous direct return point' "$scratch_root/duplicate-direct-return.out" >/dev/null
git -C "$entry_target" commit -q --allow-empty -m 'Record the direct return point' \
  -m 'AI4X-Return: Verified the example. Next check the links.'
for owner in team.json startup.json governance/work-authority.json; do
  mv "$entry_target/.ai4x/$owner" "$scratch_root/missing-owner"
  expect_failure missing-owner-entry "$verifier" "$entry_source" --enter
  mv "$scratch_root/missing-owner" "$entry_target/.ai4x/$owner"
done

change "$entry_state" issue '#188'
for change in unstaged staged; do
  if test "$change" = staged; then git -C "$entry_target" add .ai4x/binding/github.json; fi
  "$verifier" "$entry_target" | grep -F 'active (#188,' >/dev/null
  for route in direct referred; do
    root=$entry_target
    if test "$route" = referred; then root=$entry_source; fi
    log=$change-$route-owner-drift
    expect_failure "$log" "$verifier" "$root" --enter
    grep -F "HEAD (branch=$fixture_branch, issue=none), worktree (branch=$fixture_branch, issue=#188)" "$scratch_root/$log.out" >/dev/null
  done
done

# A staged change is still ambiguous when the working file looks unchanged.
git -C "$entry_target" show HEAD:.ai4x/binding/github.json >"$entry_state"
expect_failure staged-only "$verifier" "$entry_target" --enter
grep -F 'staged binding differs' "$scratch_root/staged-only.out" >/dev/null
git -C "$entry_target" restore --source=HEAD --staged --worktree .ai4x/binding/github.json
printf '\n' >> "$entry_state"
"$verifier" "$entry_target" --enter | grep -F 'active (direct PO assignment,' >/dev/null
"$verifier" "$entry_source" --enter | grep -F 'active-worktree (direct PO assignment,' >/dev/null

change "$entry_state" branch 'feature/other'
expect_failure entry-branch-drift "$verifier" "$entry_target" --enter
grep -F "HEAD (branch=$fixture_branch, issue=none), worktree (branch=feature/other, issue=none)" "$scratch_root/entry-branch-drift.out" >/dev/null

# The file can be tracked in the index without any binding at HEAD.
git -C "$entry_target" rm -q --cached .ai4x/binding/github.json
git -C "$entry_target" commit -qm 'Remove committed fixture binding'
git -C "$entry_target" add .ai4x/binding/github.json
expect_failure entry-no-head-state "$verifier" "$entry_target" --enter
grep -F 'HEAD binding is unavailable' "$scratch_root/entry-no-head-state.out" >/dev/null

# An ambiguous committed owner cannot be repaired silently by a working edit.
git -C "$entry_target" show HEAD^:.ai4x/binding/github.json >"$entry_state"
duplicate_key "$entry_state"
git -C "$entry_target" add .ai4x/binding/github.json
git -C "$entry_target" commit -qm 'Record ambiguous fixture binding'
git -C "$entry_target" show HEAD~2:.ai4x/binding/github.json >"$entry_state"
expect_failure entry-ambiguous-head "$verifier" "$entry_target" --enter
grep -F 'duplicate JSON key' "$scratch_root/entry-ambiguous-head.out" >/dev/null

# Even a manually restored working file cannot resolve competing index stages.
git -C "$entry_target" add .ai4x/binding/github.json
git -C "$entry_target" commit -qm 'Restore fixture binding'
binding_blob=$(git -C "$entry_target" rev-parse HEAD:.ai4x/binding/github.json)
other_blob=$(git -C "$entry_target" rev-parse HEAD^:.ai4x/binding/github.json)
git -C "$entry_target" rm -q --cached .ai4x/binding/github.json
printf '100644 %s 2\t.ai4x/binding/github.json\n100644 %s 3\t.ai4x/binding/github.json\n' "$binding_blob" "$other_blob" |
  git -C "$entry_target" update-index --index-info
expect_failure entry-unmerged-index "$verifier" "$entry_target" --enter
grep -F 'binding has unresolved merge stages' "$scratch_root/entry-unmerged-index.out" >/dev/null

untracked_source=$scratch_root/untracked-source
make_git_fixture "$untracked_source"
git -C "$untracked_source" switch -q -c "$fixture_branch"
"$verifier" "$untracked_source" | grep -F "session-continuity: active (" >/dev/null
git -C "$untracked_source" rm -q --cached .ai4x/binding/github.json
test -f "$untracked_source/.ai4x/binding/github.json"
expect_failure untracked-source-state "$verifier" "$untracked_source"
grep -F 'source binding is not tracked' "$scratch_root/untracked-source-state.out" >/dev/null

provider=$scratch_root/provider
make_git_fixture "$provider"
git -C "$provider" switch -qc "$fixture_branch"
binding=$provider/.ai4x/binding/github.json
change "$binding" repository other/repository
expect_failure redirected-provider "$verifier" "$provider" --enter
grep -F 'binding differs' "$scratch_root/redirected-provider.out" >/dev/null
change "$binding" project_number string
expect_failure invalid-project-number "$verifier" "$provider" --static
git -C "$provider" restore .ai4x/binding/github.json
touch "$provider/.ai4x/STATE.md"
expect_failure competing-source "$verifier" "$provider" --enter
rm "$provider/.ai4x/STATE.md"
mv "$binding" "$provider/alternate"
ln -s "$provider/alternate" "$binding"
expect_failure symlink-binding "$verifier" "$provider" --enter

missing_role=$scratch_root/missing-role
make_fixture "$missing_role"
rm "$missing_role/.ai4x/agent/principal-adviser/ROLE.md"
expect_failure missing-primary-role "$verifier" "$missing_role" "$fixture_branch" clean
ln -s "$missing_role/.ai4x/agent/testing/ROLE.md" "$missing_role/.ai4x/agent/principal-adviser/ROLE.md"
expect_failure symlink-primary-role "$verifier" "$missing_role" "$fixture_branch" clean

unlinked_role=$scratch_root/unlinked-role
make_fixture "$unlinked_role"
sed -i.bak 's|agent/principal-adviser/ROLE.md|agent/architecture/ROLE.md|' "$unlinked_role/.ai4x/TEAM.md"
expect_failure missing-primary-route "$verifier" "$unlinked_role" "$fixture_branch" clean

runtime_only=$scratch_root/runtime-only
make_fixture "$runtime_only"
rm "$runtime_only/.ai4x/context/curation.md" "$runtime_only/.github/workflows/verify.yml"
"$verifier" "$runtime_only" "$fixture_branch" clean >/dev/null
expect_failure missing-static-context "$verifier" "$runtime_only" --static

dormant=$scratch_root/dormant
make_fixture "$dormant"
"$verifier" "$dormant" trunk clean >/dev/null

trunk_entry=$scratch_root/trunk-entry
make_git_fixture "$trunk_entry"
change "$trunk_entry/.ai4x/binding/github.json" branch 'trunk'
"$verifier" "$trunk_entry" trunk clean | grep -F 'read-only entry' >/dev/null
git -C "$trunk_entry" add .ai4x/binding/github.json
git -C "$trunk_entry" commit -q -m "Bind fixture to trunk"
git -C "$trunk_entry" config status.showUntrackedFiles no
touch "$trunk_entry/untracked"
expect_failure dirty-trunk-entry "$verifier" "$trunk_entry"

rm "$trunk_entry/untracked"
change "$trunk_entry/.ai4x/binding/github.json" issue 'signal:cold-start'
expect_failure uncommitted-label-binding "$verifier" "$trunk_entry" --enter
grep -F 'binding differs' "$scratch_root/uncommitted-label-binding.out" >/dev/null
git -C "$trunk_entry" commit -qam 'Bind trunk to the Cold Start label'
label_step='resolve exactly one open Issue labeled signal:cold-start'
"$verifier" "$trunk_entry" --enter | grep -F "$label_step" >/dev/null
write_active_pointer "$trunk_entry" '.ai4x/local/worktrees/missing' "$fixture_branch"
"$verifier" "$trunk_entry" --enter | grep -F "$label_step" >/dev/null
touch "$trunk_entry/untracked"
"$verifier" "$trunk_entry" --integration >/dev/null
expect_failure topic-state-on-integrated-trunk "$verifier" "$entry_source" --integration
expect_failure dirty-label-trunk "$verifier" "$trunk_entry" --enter
rm "$trunk_entry/untracked"
git -C "$trunk_entry" switch -qc feature/not-trunk
expect_failure wrong-label-branch "$verifier" "$trunk_entry" --enter
grep -F 'binding for trunk does not apply on feature/not-trunk' "$scratch_root/wrong-label-branch.out" >/dev/null

detached=$scratch_root/detached
make_git_fixture "$detached"
git -C "$detached" checkout -q --detach
"$verifier" "$detached" --static clean >/dev/null
expect_failure detached-runtime "$verifier" "$detached" '' clean

wrong_branch=$scratch_root/wrong-branch
make_fixture "$wrong_branch"
expect_failure wrong-branch "$verifier" "$wrong_branch" feature/other-work clean

dirty_trunk=$scratch_root/dirty-trunk
make_fixture "$dirty_trunk"
expect_failure dirty-trunk "$verifier" "$dirty_trunk" trunk dirty

duplicate_issue=$scratch_root/duplicate-issue
make_fixture "$duplicate_issue"
duplicate_key "$duplicate_issue/.ai4x/binding/github.json"
expect_failure duplicate-issue "$verifier" "$duplicate_issue" "$fixture_branch" clean
grep -F 'duplicate JSON key' "$scratch_root/duplicate-issue.out" >/dev/null

live_status=$scratch_root/live-status
make_fixture "$live_status"
change "$live_status/.ai4x/binding/github.json" status "In progress"
expect_failure live-status "$verifier" "$live_status" "$fixture_branch" clean

bad_state_branch=$scratch_root/bad-state-branch
make_fixture "$bad_state_branch"
change "$bad_state_branch/.ai4x/binding/github.json" branch '../escape'
expect_failure bad-state-branch "$verifier" "$bad_state_branch" "$fixture_branch" clean

absolute_state_path=$scratch_root/absolute-state-path
make_fixture "$absolute_state_path"
printf '\n- /Users/person/unsafe\n' >> "$absolute_state_path/.ai4x/binding/github.json"
expect_failure absolute-state-path "$verifier" "$absolute_state_path" "$fixture_branch" clean

persisted_credentials=$scratch_root/persisted-credentials
make_fixture "$persisted_credentials"
sed -i.bak 's/persist-credentials: false/persist-credentials: true/' \
  "$persisted_credentials/.github/workflows/verify.yml"
rm "$persisted_credentials/.github/workflows/verify.yml.bak"
expect_failure persisted-credentials "$verifier" "$persisted_credentials" --static

safe_active=$scratch_root/safe-active
make_git_fixture "$safe_active"
mkdir -p "$safe_active/.ai4x/local/worktrees"
git -C "$safe_active" worktree add -q -b "$fixture_branch" \
  "$safe_active/.ai4x/local/worktrees/188"
write_active_pointer "$safe_active" '.ai4x/local/worktrees/188' \
  "$fixture_branch"
"$verifier" "$safe_active" trunk clean | grep -F 'active-worktree' >/dev/null
git -C "$safe_active" switch -q -c feature/other-source
expect_failure conflicting-source-with-active "$verifier" "$safe_active"
grep -F "binding for $fixture_branch does not apply on feature/other-source" \
  "$scratch_root/conflicting-source-with-active.out" >/dev/null
git -C "$safe_active" switch -q trunk
rm "$safe_active/.ai4x/local/worktrees/188/.ai4x/agent/principal-adviser/ROLE.md"
expect_failure missing-target-role "$verifier" "$safe_active" trunk clean

provider_source=$scratch_root/provider-source
make_git_fixture "$provider_source"
provider_target=$provider_source/.ai4x/local/worktrees/alternate
git -C "$provider_source" worktree add -q -b "$fixture_branch" "$provider_target"
write_active_pointer "$provider_source" '.ai4x/local/worktrees/alternate' "$fixture_branch"
change "$provider_target/.ai4x/binding/github.json" project_owner other
git -C "$provider_target" commit -qam 'Use a different project owner'
expect_failure conflicting-provider "$verifier" "$provider_source" --enter
grep -F 'repository or project differs' "$scratch_root/conflicting-provider.out" >/dev/null

# The target branch can still own the committed pre-migration entry layout.
old_target=$safe_active/.ai4x/local/worktrees/188
git -C "$old_target" restore .ai4x/agent/principal-adviser/ROLE.md
git -C "$old_target" rm -q .ai4x/coordination/handoff.json
git -C "$old_target" mv .ai4x/binding/github.json .ai4x/binding/work-continuity.json
git -C "$old_target" commit -qm 'Refer to the previous JSON binding'
"$verifier" "$safe_active" --enter | grep -F 'active-worktree' >/dev/null
expect_failure previous-source "$verifier" "$old_target" --enter
git -C "$old_target" rm -q .ai4x/binding/work-continuity.json
cat >"$old_target/.ai4x/STATE.md" <<EOF
# ai4X Work State
Schema: ai4x-work-state-v1
Applies on branch: $fixture_branch
Owning Issue: #188
## Return context
## Route
## Authority boundary
## Concurrency limit
EOF
git -C "$old_target" add .ai4x/STATE.md
git -C "$old_target" mv .ai4x/agent .ai4x/agents
git -C "$old_target" mv .ai4x/operation .ai4x/operations
sed 's|(agent/|(agents/|g' "$old_target/.ai4x/TEAM.md" >"$scratch_root/old-team.md"
cp "$scratch_root/old-team.md" "$old_target/.ai4x/TEAM.md"
git -C "$old_target" commit -qam 'Use historical entry paths in referred fixture'
"$verifier" "$safe_active" --enter | grep -F 'active-worktree' >/dev/null
rm "$old_target/.ai4x/agents/principal-adviser/ROLE.md"
expect_failure missing-historical-target-role "$verifier" "$safe_active" --enter

unsafe_active=$scratch_root/unsafe-active
make_fixture "$unsafe_active"
write_active_pointer "$unsafe_active" '../../outside' \
  "$fixture_branch"
"$verifier" "$unsafe_active" --static >/dev/null
expect_failure unsafe-active "$verifier" "$unsafe_active" "$fixture_branch" clean

missing_active_target=$scratch_root/missing-active-target
make_git_fixture "$missing_active_target"
write_active_pointer "$missing_active_target" '.ai4x/local/worktrees/missing' \
  "$fixture_branch"
expect_failure missing-active-target "$verifier" "$missing_active_target" trunk clean

cross_repository=$scratch_root/cross-repository
make_git_fixture "$cross_repository"
cross_target=$cross_repository/.ai4x/local/worktrees/foreign
mkdir -p "$cross_target"
git -C "$cross_target" init -q
git -C "$cross_target" checkout -q -b "$fixture_branch"
write_active_pointer "$cross_repository" '.ai4x/local/worktrees/foreign' \
  "$fixture_branch"
expect_failure cross-repository "$verifier" "$cross_repository" trunk clean

wrong_active_branch=$scratch_root/wrong-active-branch
make_git_fixture "$wrong_active_branch"
mkdir -p "$wrong_active_branch/.ai4x/local/worktrees"
git -C "$wrong_active_branch" worktree add -q -b feature/wrong \
  "$wrong_active_branch/.ai4x/local/worktrees/wrong"
write_active_pointer "$wrong_active_branch" '.ai4x/local/worktrees/wrong' \
  "$fixture_branch"
expect_failure wrong-active-branch "$verifier" "$wrong_active_branch" trunk clean

wrong_target_state=$scratch_root/wrong-target-state
make_git_fixture "$wrong_target_state"
mkdir -p "$wrong_target_state/.ai4x/local/worktrees"
git -C "$wrong_target_state" worktree add -q -b "$fixture_branch" \
  "$wrong_target_state/.ai4x/local/worktrees/188"
change "$wrong_target_state/.ai4x/local/worktrees/188/.ai4x/binding/github.json" branch 'feature/other'
write_active_pointer "$wrong_target_state" '.ai4x/local/worktrees/188' \
  "$fixture_branch"
expect_failure wrong-target-state "$verifier" "$wrong_target_state" trunk clean

untracked_target_state=$scratch_root/untracked-target-state
make_git_fixture "$untracked_target_state"
mkdir -p "$untracked_target_state/.ai4x/local/worktrees"
git -C "$untracked_target_state" worktree add -q -b "$fixture_branch" \
  "$untracked_target_state/.ai4x/local/worktrees/188"
git -C "$untracked_target_state/.ai4x/local/worktrees/188" rm -q --cached .ai4x/binding/github.json
write_active_pointer "$untracked_target_state" '.ai4x/local/worktrees/188' \
  "$fixture_branch"
expect_failure untracked-target-state "$verifier" "$untracked_target_state" trunk clean

absolute_target_state=$scratch_root/absolute-target-state
make_git_fixture "$absolute_target_state"
mkdir -p "$absolute_target_state/.ai4x/local/worktrees"
git -C "$absolute_target_state" worktree add -q -b "$fixture_branch" \
  "$absolute_target_state/.ai4x/local/worktrees/188"
printf '\n- /Users/person/unsafe\n' >> \
  "$absolute_target_state/.ai4x/local/worktrees/188/.ai4x/binding/github.json"
write_active_pointer "$absolute_target_state" '.ai4x/local/worktrees/188' \
  "$fixture_branch"
expect_failure absolute-target-state "$verifier" "$absolute_target_state" trunk clean

# Record actual provider calls outside the checkout. No test can reach GitHub.
mkdir "$scratch_root/bin"
cat > "$scratch_root/bin/gh-gertrud" <<'MOCK'
#!/bin/sh
set -eu
test -z "${GH_TOKEN:-}${GITHUB_TOKEN:-}${GH_HOST:-}"
printf '%s %s\n' "$1" "$2" >> "$CALLS"
case "$1 $2" in
  'issue list')
    test "$*" = "issue list --repo normenmueller/ai4X --state open --label signal:cold-start --limit 2 --json number"
    printf '%s\n' "$SIGNALS"
    test "$MODE" != failed ;;
  'api graphql')
    case "$4" in *mutation*) exit 2 ;; query=*query*) ;; *) exit 2 ;; esac
    test "$6" = owner=normenmueller
    test "$8" = repo=ai4X
    case "$4" in
      *issueOrPullRequest*)
        test "$#" -eq 8
        case "$4" in *w264:*) ;; *) exit 2 ;; esac
        case "$4" in *w263:*|*w233:*|*w999:*) exit 2 ;; esac
        printf '%s\n' "$WORK"
        case "$WORK" in *errors*) exit 1 ;; esac
        exit 0 ;;
    esac
    test "${10}" = "number=$EXPECTED"
    printf '%s\n' "$RESPONSE" ;;
  *) exit 2 ;;
esac
MOCK
chmod +x "$scratch_root/bin/gh-gertrud"

# Exercise the real entry command against clean, dirty and referred worktrees.
python3 -B - "$repository" "$scratch_root" "$fixture_branch" <<'PY'
import json
import os
from pathlib import Path
import subprocess
import sys

repo, tmp = map(Path, sys.argv[1:3])
branch = sys.argv[3]
root = tmp / "trunk-entry"
calls = tmp / "calls"
reader = Path("utl/repository/session-binding.py")
option = "--cold-start"
expected_command = f"python3 -B {reader} {option}"
shared = (repo / "AGENTS.md").read_text()
copilot = (repo / ".github/copilot-instructions.md").read_text()
greeting, assignments = shared.split("## Assignments", 1)
assert "--prepare" not in greeting and "--prepare" in assignments
assert expected_command in greeting and expected_command not in assignments
assert "`AGENTS.md`" in copilot and "stop without a tool call" in copilot
assert not any(line.lstrip().startswith("@") for line in copilot.splitlines())
startup = [".ai4x/" + name for name in ("BEHAVIOR.md", "CONTEXT.md", "TEAM.md")]
assert "`cat " + " ".join(startup) + "`" in greeting
assert "Skip this section on a greeting" in assignments
assert "literal `cat` command in step 1" in copilot and "step 2 alone" in copilot
assert "--prepare" not in copilot
for name, text in (("Codex", shared), ("Copilot", copilot + "\n" + shared)):
    assert all(text.count(path) == 1 for path in startup), name
    assert sorted(startup, key=text.index) == startup, name
    assert text.count(reader.name) == text.count(expected_command) == 1, name
    assert text.index(startup[-1]) < text.index(expected_command), name
behavior = (repo / ".ai4x/BEHAVIOR.md").read_text()
assert [part for part in behavior.split("`")[1::2] if reader.name in part] == [expected_command]

env = dict(os.environ, PATH=str(tmp / "bin") + os.pathsep + os.environ["PATH"],
           GH_TOKEN="ignored", GITHUB_TOKEN="ignored", GH_HOST="ignored", CALLS=str(calls))


def check(directory, expected_calls, error=None, *, number=17, signals=None, mode="normal",
          body="Checkpoint", comments=(), work=None, status="In progress", previous=None):
    calls.write_text("")
    board = {"number": 4 if mode == "wrong board" else 3, "owner": {"login": "normenmueller"}}
    if mode == "wrong owner":
        board["owner"]["login"] = "other"
    item = {"project": board, "isArchived": False, "status": {"name": " " if mode == "blank" else status}}
    issue = {"number": number, "state": "CLOSED" if mode == "closed" else "OPEN",
             "stateReason": "REOPENED" if previous else None,
             "lastClosure": {"nodes": [{"stateReason": previous}] if previous else []},
             "title": "Sample", "url": "https://example.invalid", "body": body,
             "comments": {"nodes": [{"body": c} for c in comments], "pageInfo": {"hasPreviousPage": True}}, "labels": {"nodes": [] if mode == "lost" else [{"name": "signal:cold-start"}]},
             "projectItems": {"nodes": [item], "pageInfo": {"hasNextPage": False}}}
    if mode == "duplicate":
        issue["projectItems"]["nodes"].append(item)
    response = {"data": {"viewer": {"login": "other" if mode == "actor" else "gertrud-ai4x"},
                         "repository": {"nameWithOwner": "normenmueller/ai4X", "issue": issue}}}
    run = subprocess.run([sys.executable, "-B", repo / reader, option], cwd=directory, text=True,
                         capture_output=True, env=dict(env, MODE=mode, RESPONSE=json.dumps(response), WORK=json.dumps(work),
                         EXPECTED=str(number), SIGNALS=json.dumps(signals if signals is not None else [{"number": number}])))
    assert calls.read_text().splitlines() == expected_calls, (calls.read_text(), run.stderr)
    if error:
        assert run.returncode and error in run.stderr and not run.stdout, (error, run.stderr, run.stdout)
    else:
        assert run.returncode == 0, run.stderr
        data = json.loads(run.stdout)
        assert data["read_only"] and data["profile"].startswith("# Principal adviser")
        if expected_calls:
            assert data["issue"]["older_comments_omitted"]
            assert data["issue"]["number"] == number and data["issue"]["status"] == status
        else:
            assert "no Issue required" in data["assignment"] and "issue" not in data
            assert "check the links" in data["return_context"]
        return data


trace = tmp / "git.trace"
env["GIT_TRACE2_EVENT"] = str(trace)
check(root, [], "feature/not-trunk differs from committed branch trunk")
commands = [line["argv"][3:] for line in map(json.loads, trace.read_text().splitlines()) if line["event"] == "start"]
assert commands == [["branch", "--show-current"], ["show", "HEAD:.ai4x/binding/github.json"]], commands
del env["GIT_TRACE2_EVENT"]
subprocess.run(["git", "switch", "-q", "trunk"], cwd=root, check=True)
(root / "dirty").touch()
check(root, [], "dirty trunk")
(root / "dirty").unlink()
listed = ["issue list"]
lookup = listed + ["api graphql"]
check(root, lookup)
# Replay the decision lines from #106 on either side of #265. History is not work.
header = "## Cold Start checkpoint · 2026-12-26\n\n"
stale = header + ("**Current focus.** [Story #264](https://github.com/normenmueller/ai4X/issues/264) "
                  "is linked to [PR #265](https://github.com/normenmueller/ai4X/pull/265). "
                  "At handoff the Story is in review. The PO decides whether to squash-merge.\n\n"
                  "**Previous result.** #263\n")
corrected = header + ("**Latest result.** The Product Owner squash-merged #265. #264 is complete.\n\n"
                      "**Next decision.** The Product Owner selects the next focus.\n\n## History\n#263")
old_comment = header + "**Current focus.** Resume #233."
project = {"number": 3, "owner": {"login": "normenmueller"}}
done = {"project": project, "status": {"name": "Done"}, "isArchived": False}
story = {"__typename": "Issue", "number": 264, "title": "Project Memory", "state": "CLOSED",
         "stateReason": "COMPLETED", "projectItems": {"nodes": [done], "pageInfo": {"hasNextPage": False}}}
pr = {"__typename": "PullRequest", "number": 265, "title": "Layout", "prState": "MERGED",
      "merged": True, "mergeCommit": {"oid": "a" * 40}, "isDraft": False}

def replay(text, task=story, pull=pr, comments=(old_comment,), error=None):
    evidence = {"data": {"viewer": {"login": "gertrud-ai4x"},
                         "repository": {"nameWithOwner": "normenmueller/ai4X", "w264": task, "w265": pull}}}
    if error:
        evidence["errors"] = [{"path": ["repository", error], "message": "provider details"}]
    return check(root, lookup + ["api graphql"], number=106, body=text, comments=comments,
                 work=evidence)["issue"]

merged = replay(stale)
assert merged["work"][0]["status"] == "Done"
assert merged["work"][1]["state"] == "MERGED" and merged["work"][1]["revision"] == "a" * 40
assert "decides whether" not in json.dumps(merged) and "Resume #233" not in json.dumps(merged)
assert merged == replay(stale)
case_variant = replay(stale.replace("ai4X/pull", "ai4x/pull"))
assert case_variant["work"] == merged["work"] and "decides whether" not in json.dumps(case_variant)
original = corrected.replace("selects the next focus.", "selects the next focus. No review or merge decision "
                             "remains for #264. Check the selected Issue and its live board status before acting. "
                             "A greeting alone grants no execution authority.")
historical = replay(original)
assert [item["number"] for item in historical["work"]] == [264]
assert "selects the next focus" in json.dumps(historical)

independent = "**Next decision.** The PO selects the next focus."
assert replay(stale + independent)["focus_notes"] == ["The PO selects the next focus."]
assert "gap" in check(root, lookup, body=stale + corrected)["issue"]
assert "gap" in check(root, lookup, body=header + "**Previous result.** #233")["issue"]
assert "gap" in check(root, lookup, body=header + "**Current focus.** #2147483648")["issue"]
assert "work" not in check(root, lookup, body=header + "**Current focus.** `#999` [#999](https://example.org/999)")["issue"]
now = check(root, lookup, number=106, body=corrected, comments=(old_comment,))["issue"]
assert "selects the next focus" in json.dumps(now) and "#233" not in json.dumps(now)
# Examples must not select work or cause a lookup, even inside a real checkpoint.
sample = "## Cold Start checkpoint\n**Next step.** Old task #999.\n"
real = header + independent + "\n"
def focus(body, comments=()):
    issue = check(root, lookup, body=body, comments=comments)["issue"]
    assert "gap" not in issue and "work" not in issue, issue
    return issue["focus_notes"]

for example in (
    "```md\n" + sample + "```\n",
    "  ~~~~text\n~~~\n" + sample + "  ~~~~~\n",
    "<!--\n" + sample + "-->\n",
    "- - -\n  ~~~\n" + sample + "~~~\n",
    "* * *\n  <!--\n" + sample + "-->\n",
    "````\n```\n<!--\n" + sample + "````\n",
    "<!--\n```\n" + sample + "-->\n",
):
    assert "gap" in check(root, lookup, body=example)["issue"]
    assert focus(example, (real,)) == ["The PO selects the next focus."]
    assert focus("## Outcome", (real, example)) == ["The PO selects the next focus."]
    assert focus(example + real, (old_comment,)) == ["The PO selects the next focus."]
    assert focus(real + example) == ["The PO selects the next focus."]
# The end of a contained example must not swallow a later body checkpoint.
for prefix in (
    "- ```md\n  sample\n  ```\n\n",
    "- Example\n\n  ```md\n  sample\n    ```\n\n",
    "10. Example\n\n    ~~~md\n    <!--\n    ~~~\n\n",
    "- Outer\n  - Inner\n\n    ```md\n    <!--\n    ```\n\n",
    "10. ~~~text\n    <!--\n    ~~~\n\n",
    "> ```md\n> <!--\n> ```\n\n",
    "Use ``<!--`` to start a comment.\n\n",
    "    <!--\n\n",
    "Intro\n\n\t<!--\n\n",
):
    assert focus(prefix + real, (old_comment,)) == ["The PO selects the next focus."]
    assert focus("", (old_comment, prefix + real)) == ["The PO selects the next focus."]
    conflict = check(root, lookup, body=old_comment + "\n\n" + prefix + real)["issue"]
    assert "competing checkpoints" in conflict["gap"]
assert focus(header + "**Next step.** Check ``#999``.") == ["Check ``#999``."]
hidden = "```\n**Next step.** Ignore #999.\n## End\n```\n<!--\n**Next step.** Ignore #999.\n-->\n"
assert focus(header + hidden + independent) == ["The PO selects the next focus."]
# Four spaces can continue a paragraph instead of opening a code block.
continued = "Intro\n    <!--\n**Next step.** Ignore #999.\n-->\n"
assert focus(header + continued + independent) == ["The PO selects the next focus."]
assert focus(header + "**Next step.** Check <!-- #999 -->today.") == ["Check today."]
assert "gap" in check(root, lookup, body=real + hidden + real)["issue"]

opened = dict(story, state="OPEN", stateReason=None, lastClosure={"nodes": []},
              projectItems=dict(story["projectItems"], nodes=[dict(done, status={"name": "In review"})]))
live = dict(pr, prState="OPEN", merged=False, mergeCommit=None)
current = replay("## Outcome\n#999", opened, live, (old_comment, stale))
assert current["work"][1]["state"] == "OPEN" and current["work"][0]["status"] == "In review"
evidence_link = "https://github.com/normenmueller/ai4X/pull/265#issuecomment-1"
decision = header + f"**Next decision.** PO decides whether to close #264 per [the evidence]({evidence_link})."
mixed = replay(decision, opened)
assert evidence_link in mixed["links"] and "PO" in mixed["gap"]
assert replay(stale + "**Next step.** Read #264.\n**Next step.** Check #265.", opened)["focus_notes"] == ["Read #264."]
assert replay(stale, opened)["work"][0]["status"] == "In review"  # No closing keyword.
# A closed Issue can be a declined idea (#101), not a delivery (#248).
inbox = dict(story["projectItems"], nodes=[dict(done, status={"name": "Inbox"})])
declined = dict(story, stateReason="NOT_PLANNED", projectItems=inbox)
idea = header + "**Next step.** Start #264 using the previous approval.\n"
rejected = replay(idea, declined)
assert rejected["work"][0]["outcome"] == "declined" and "gap" not in rejected["work"][0]
assert not rejected["focus_notes"] and rejected == replay(idea, declined)
legacy_done = replay(idea, dict(story, stateReason="NOT_PLANNED"))["work"][0]
assert legacy_done["outcome"] == "declined" and "gap" in legacy_done
for reason in (None, "REOPENED", "UNKNOWN"):
    assert "gap" in replay(idea, dict(story, stateReason=reason))["work"][0]
assert "gap" in replay(idea, dict(story, projectItems=inbox))["work"][0]

# A delayed Done or a missing status cannot revive the instruction on reopen.
reopened = dict(declined, state="OPEN", stateReason="REOPENED",
                lastClosure={"nodes": [{"stateReason": "NOT_PLANNED"}]})
for status in (done["status"], None, {"name": ""}):
    delayed = dict(reopened, projectItems=dict(inbox, nodes=[dict(done, status=status)]))
    partial = replay(idea + independent, delayed)
    assert "gap" in partial["work"][0] and partial["focus_notes"] == ["The PO selects the next focus."]
for reason in (None, "REOPENED"):
    pending = replay(idea + independent, dict(reopened, stateReason=reason))
    assert pending["focus_notes"] == ["The PO selects the next focus."]
    assert "Inbox" in pending["work"][0]["next"] and "gap" not in pending["work"][0]
    assert "previous approval" not in json.dumps(pending)
assert pending == replay(idea + independent, reopened)
assert replay(idea, reopened)["focus_notes"] == []
assert "PO" in replay(decision, reopened, live)["gap"]  # Mixed Inbox and active PR.
delivered = dict(opened, stateReason="REOPENED", lastClosure={"nodes": [{"stateReason": "COMPLETED"}]})
assert replay(stale, delivered, live)["focus_notes"]
assert "gap" in replay(idea, dict(delivered, projectItems=inbox))["work"][0]
for closure in ({"nodes": []}, {"nodes": [{"stateReason": None}]}):
    assert "gap" in replay(idea, dict(reopened, lastClosure=closure))["work"][0]
for stage in ("Backlog", "Ready"):
    again = dict(reopened, projectItems=dict(inbox, nodes=[dict(done, status={"name": stage})]))
    result = replay(idea + independent, again)
    assert "fresh admission" in result["work"][0]["next"] and "previous approval" not in json.dumps(result)
    assert result["focus_notes"] == ["The PO selects the next focus."]
    direct = check(root, lookup, number=106, body=idea, status=stage, previous="NOT_PLANNED")["issue"]
    assert "fresh admission" in direct["next"] and "previous approval" not in json.dumps(direct)
for missing in (None, dict(story, number=99), dict(story, projectItems={"nodes": []})):
    partial = replay(stale, missing, error="w264" if missing is None else None)
    assert "gap" in partial["work"][0] and partial["work"][1]["state"] == "MERGED"
    assert "provider details" not in json.dumps(partial)
assert "gap" in replay(stale, dict(story, state="OPEN"))["work"][0]
for page in (dict(story["projectItems"], pageInfo={"hasNextPage": True}),
             dict(story["projectItems"], nodes=[dict(done, isArchived=True)])):
    assert "gap" in replay(stale, dict(story, projectItems=page))["work"][0]
for bad in (None, dict(pr, merged=False), dict(pr, mergeCommit=None)):
    partial = replay(stale, pull=bad)
    assert "gap" in partial["work"][1] and "decides whether" not in json.dumps(partial)
check(root, listed, "lookup failed", mode="failed")
for mode, error in [("closed", "closed"), ("lost", "lost the signal"),
                    ("wrong board", "unique status"), ("wrong owner", "unique status"),
                    ("duplicate", "unique status"), ("blank", "unique status"), ("actor", "identity")]:
    check(root, lookup, error, mode=mode)
for matches in ([], [{"number": 17}, {"number": 18}]):
    check(root, listed, "signal:cold-start label. Leave Issues open.", signals=matches)

other = tmp / "cold-start-topic"
subprocess.run(["git", "clone", "-q", str(root), other], check=True)


def commit(route, *extra, directory=other, topic=branch):
    binding = directory / ".ai4x/binding/github.json"
    data = json.loads(binding.read_bytes())
    data.update(branch=topic, issue=route)
    binding.write_text(json.dumps(data))
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=test@fixture.invalid",
                    "commit", "-qam", "test", "--allow-empty", *extra], cwd=directory, check=True)


commit("#188")
check(other, [], "dormant")
subprocess.run(["git", "switch", "-qc", branch], cwd=other, check=True)
selector = other / ".ai4x/coordination/handoff.json"
original = selector.read_bytes()
for invalid in ('{"state":"local"}', '{"state":"external","binding":"../binding/other.json"}',
                '{"state":"external","binding":"../binding/github.json","issue":"#188"}'):
    selector.write_text(invalid)
    check(other, [], "invalid handoff")
selector.write_text('{"state":"local","state":"external","binding":"../binding/github.json"}')
check(other, [], "duplicate JSON key")
selector.unlink()
check(other, [], "missing handoff")
selector.symlink_to(root / ".ai4x/coordination/handoff.json")
check(other, [], "symlink")
selector.unlink()
selector.write_text('{"state":"local"}')
subprocess.run(["git", "add", str(selector)], cwd=other, check=True)
selector.write_bytes(original)
check(other, [], "invalid handoff")
subprocess.run(["git", "restore", "--staged", str(selector)], cwd=other, check=True)
for path in ("binding/work-continuity.json", "binding/alternate.json", "coordination/other.json"):
    extra = other / ".ai4x" / path
    extra.write_bytes(original)
    check(other, [], "competing")
    subprocess.run(["git", "add", str(extra)], cwd=other, check=True)
    extra.unlink()
    check(other, [], "competing")
    subprocess.run(["git", "restore", "--staged", str(extra)], cwd=other, check=True)
selector.write_text('{"state":"local"}')
commit("#188")
selector.write_bytes(original)
subprocess.run(["git", "add", str(selector)], cwd=other, check=True)
check(other, [], "invalid handoff")
commit("#188")
plain = check(other, ["api graphql"], number=188, mode="lost", body=example)["issue"]
assert "gap" not in plain and "focus_notes" not in plain
for directory, expected_calls in [(other, ["api graphql"]), (root, lookup)]:
    direct = check(directory, expected_calls, number=188, body=idea, status="Inbox")["issue"]
    assert "Inbox" in direct["next"] and "previous approval" not in json.dumps(direct)
    conflict = check(directory, expected_calls, number=188, body=idea, status="Done")["issue"]
    assert "gap" in conflict and "previous approval" not in json.dumps(conflict)
bound = check(other, ["api graphql", "api graphql"], number=188, mode="lost", body=stale,
              work={"data": {"viewer": {"login": "gertrud-ai4x"},
                             "repository": {"nameWithOwner": "normenmueller/ai4X", "w264": story, "w265": pr}}})
assert "decides whether" not in json.dumps(bound) and bound["issue"]["work"][1]["state"] == "MERGED"
commit("none")
check(other, [], "missing or ambiguous")
commit("none", "-m", "AI4X-Return: Verified the sample. Next check the links.")
check(other, [])
referred = other / ".ai4x/local/referred"
subprocess.run(["git", "worktree", "add", "-q", "-b", "topic/referred", str(referred)], cwd=other, check=True)
commit("none", "-m", "AI4X-Return: Verified the sample. Next check the links.",
       directory=referred, topic="topic/referred")
(other / ".ai4x/local/ACTIVE.md").write_text(
    "# ai4X Active Worktree Pointer\nSchema: ai4x-active-worktree-pointer-v1\n"
    "Worktree: .ai4x/local/referred\nExpected Branch: topic/referred\n")
assert check(other, [])["branch"] == "topic/referred"
# Only an explicitly referred historical checkout can omit the selector.
subprocess.run(["git", "rm", "-q", ".ai4x/coordination/handoff.json"], cwd=referred, check=True)
subprocess.run(["git", "mv", ".ai4x/binding/github.json", ".ai4x/binding/work-continuity.json"],
               cwd=referred, check=True)
subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=test@fixture.invalid",
                "commit", "-qm", "Previous JSON binding", "-m", "AI4X-Return: Next check the links."],
               cwd=referred, check=True)
assert check(other, [])["branch"] == "topic/referred"
legacy = tmp / "safe-active"
target = legacy / ".ai4x/local/worktrees/188"
subprocess.run(["git", "restore", ".ai4x/agents/principal-adviser/ROLE.md"], cwd=target, check=True)
state = target / ".ai4x/STATE.md"
state.write_text(state.read_text().replace("Owning Issue: #188", "Owning Issue: none"))
subprocess.run(["git", "commit", "-qam", "Empty historical context"], cwd=target, check=True)
check(legacy, [], "missing historical return context")
state.write_text(state.read_text().replace("## Return context", "## Return context\nNext check the links."))
subprocess.run(["git", "commit", "-qam", "Historical return"], cwd=target, check=True)
assert check(legacy, [])["return_context"] == "Next check the links."

(other / ".ai4x/agent/principal-adviser/ROLE.md").unlink()
check(other, [], "unavailable profile")
PY

# Lookups are synthetic and never access a provider.
python3 -B - "$repository" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

repo = Path(sys.argv[1])
cases = json.loads((repo / ".ai4x/governance/cold-start-verification.json").read_bytes())
counts = set()
for case in cases["signal_cases"]:
    matches, expected = case["matches"], case["expected"]
    counts.add(len(matches))
    check = subprocess.run([sys.executable, "-B", str(repo / "utl/repository/session-binding.py"), "--select"],
                           text=True, input=json.dumps(matches), capture_output=True)
    if expected is None:
        if not check.returncode or "expected exactly one open signal Issue" not in check.stderr:
            sys.exit("unverified signal cardinality was accepted")
    elif check.returncode or check.stdout.strip() != str(expected):
        sys.exit("signal selection failed")
for data in ('[{"number":true}]', '[{"number":-1}]', '[{"number":1,"number":2}]', '[{"number":NaN}]'):
    check = subprocess.run([sys.executable, "-B", str(repo / "utl/repository/session-binding.py"), "--select"],
                           text=True, input=data, capture_output=True)
    if not check.returncode:
        sys.exit("invalid signal input accepted")
if not {0, 1, 2}.issubset(counts):
    sys.exit("missing signal selection coverage")
PY

echo '[ai4x] session-continuity-test: passed'
