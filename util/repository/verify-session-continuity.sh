#!/bin/sh
set -eu

requested_repository=${1:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)}
repository=$(CDPATH= cd -- "$requested_repository" 2>/dev/null && pwd -P) || {
  printf '[ai4x] ERROR session-continuity: repository root is unavailable: %s\n' "$requested_repository" >&2
  exit 2
}
observed_branch=${2:-}
observed_clean=${3:-}
entry_check=no
static_only=no
if test "$observed_branch" = --static; then
  static_only=yes
  observed_branch=
elif test "$observed_branch" = --enter; then
  entry_check=yes
  observed_branch=
  observed_clean=
fi
state_file=$repository/.ai4x/STATE.md
team_file=$repository/.ai4x/TEAM.md
authority_file=$repository/.ai4x/governance/work-authority.md
active_file=$repository/.ai4x/local/ACTIVE.md
workflow_file=$repository/.github/workflows/verify.yml

fail() {
  printf '[ai4x] ERROR session-continuity: %s\n' "$*" >&2
  exit 2
}

require_file() {
  test -f "$repository/$1" || fail "missing tracked owner: $1"
}

require_text() {
  file=$1
  text=$2
  grep -F "$text" "$repository/$file" >/dev/null ||
    fail "$file does not route to $text"
}

single_field() {
  file=$1
  field=$2
  count=$(grep -c "^$field: " "$file" || true)
  test "$count" -eq 1 || fail "expected exactly one $field field in ${file#$repository/}"
  sed -n "s/^$field: //p" "$file"
}

require_sections() {
  file=$1
  expected=$2
  actual=$(grep '^## ' "$file" || true)
  test "$actual" = "$expected" ||
    fail "sections are missing, duplicated, unknown, or out of order in ${file#$repository/}"
}

require_bounded_markdown() {
  file=$1
  line_limit=$2
  byte_limit=$3
  test ! -L "$file" || fail "${file#$repository/} must not be a symlink"
  test "$(wc -l < "$file")" -le "$line_limit" ||
    fail "${file#$repository/} exceeds its line limit"
  test "$(wc -c < "$file")" -le "$byte_limit" ||
    fail "${file#$repository/} exceeds its byte limit"
}

require_tracked_state() {
  git -C "$1" ls-files --error-unmatch -- .ai4x/STATE.md >/dev/null 2>&1 ||
    fail "$2 STATE is not tracked"
}

verify_entry_binding() {
  test "$entry_check" = yes || return 0
  binding_root=$1
  binding_label=$2
  unmerged=$(git -C "$binding_root" ls-files --unmerged -- .ai4x/STATE.md) ||
    fail "$binding_label cannot read STATE index"
  test -z "$unmerged" || fail "$binding_label STATE has unresolved merge stages"
  head_state=$(git -C "$binding_root" show HEAD:.ai4x/STATE.md 2>/dev/null) ||
    fail "$binding_label HEAD STATE is unavailable"
  head_binding=$(printf '%s\n' "$head_state" | awk '
    /^Applies on branch: / { branch = substr($0, length("Applies on branch: ") + 1); branches++ }
    /^Owning Issue: / { issue = substr($0, length("Owning Issue: ") + 1); issues++ }
    END {
      if (branches != 1 || issues != 1 || branch == "" || issue == "") exit 1
      printf "branch=%s, issue=%s", branch, issue
    }
  ') || fail "$binding_label HEAD STATE binding is missing or ambiguous"
  worktree_binding="branch=$validated_state_branch, issue=$validated_issue_field"
  test "$head_binding" = "$worktree_binding" ||
    fail "$binding_label STATE binding differs: HEAD ($head_binding), worktree ($worktree_binding)"
}

validate_state_contract() {
  file=$1
  label=$2
  require_bounded_markdown "$file" 80 8192
  test "$(sed -n '1p' "$file")" = '# ai4X Work State' ||
    fail "$label has an unexpected STATE title"

  schema=$(single_field "$file" Schema)
  test "$schema" = 'ai4x-work-state-v1' || fail "$label has an unknown STATE schema: $schema"

  validated_state_branch=$(single_field "$file" 'Applies on branch')
  git check-ref-format --branch "$validated_state_branch" >/dev/null 2>&1 ||
    fail "$label STATE branch is not a valid branch name"

  validated_issue_field=$(single_field "$file" 'Owning Issue')
  validated_state_issue=$validated_issue_field
  if test "$validated_state_issue" = none; then
    validated_state_issue='direct PO assignment'
  elif test "$validated_state_issue" = signal:cold-start; then
    test "$validated_state_branch" = trunk || fail "$label signal:cold-start binding requires trunk"
    validated_state_issue='resolve exactly one open Issue labeled signal:cold-start'
  else
    printf '%s\n' "$validated_state_issue" | grep -E '^#[1-9][0-9]*$' >/dev/null ||
      fail "$label Owning Issue must be one Issue number, none, or signal:cold-start on trunk"
  fi

  require_sections "$file" '## Return context
## Route
## Authority boundary
## Concurrency limit'

  if grep -n -E '^(Status|Work status|Execution authorization|Gate status|Pull Request|HEAD|Revision): ' "$file" >/dev/null; then
    fail "$label STATE duplicates mutable work, authority, gate, or revision state"
  fi

  if grep -n -E '/(Users|home|var|private|tmp|Volumes|opt|mnt|srv)/|[A-Za-z]:\\' "$file" >/dev/null; then
    fail "$label STATE contains an absolute machine-local path"
  fi
}

verify_role_file() {
  role_file=$1
  role_directory=${role_file%/*}
  for role_owner in "${role_directory%/*}" "$role_directory" "$role_file"; do
    test ! -L "$role_owner" || fail "role path contains a symlink: $role_owner"
  done
  test -f "$role_file" && test -s "$role_file" || fail "missing or empty role profile: $role_file"
}

verify_specialist_roles() {
  # Read the specialist column so a broken link cannot disappear from the check.
  specialist_rows=$(awk -F '|' '
    /^\|[[:space:]]*Assignment[[:space:]]*\|[[:space:]]*Specialist profile[[:space:]]*\|$/ {
      headers++
      in_table = 1
      next
    }
    in_table && !/^\|/ { in_table = 0 }
    in_table && /^\|[[:space:]]*-+[[:space:]]*\|[[:space:]]*-+[[:space:]]*\|$/ { next }
    in_table {
      link = $3
      sub(/^[[:space:]]*/, "", link)
      sub(/[[:space:]]*$/, "", link)
      if (NF != 4 || link !~ /^\[[^][]+\]\(agent\/[a-z0-9][a-z0-9-]*\/ROLE\.md\)$/) exit 1
      label = link
      sub(/^\[/, "", label)
      sub(/\].*$/, "", label)
      sub(/^[^]]*\]\(/, "", link)
      sub(/\)$/, "", link)
      if (seen[link]++ || link == "agent/principal-adviser/ROLE.md") exit 1
      print label "|" link
    }
    END { if (headers != 1) exit 1 }
  ' "$team_file") || fail 'TEAM must link each specialist once using agent/<role>/ROLE.md'

  printf '%s\n' "$specialist_rows" |
    while IFS='|' read -r label relative_role; do
      role_file=$repository/.ai4x/$relative_role
      verify_role_file "$role_file"
      test "$(sed -n '1p' "$role_file")" = "# $label" ||
        fail "TEAM specialist label does not match the linked profile: $label ($relative_role)"
    done

  role_links=$(printf '%s\n' "$specialist_rows" | cut -d '|' -f 2)
  for role_directory in "$repository"/.ai4x/agent/*; do
    test -d "$role_directory" || continue
    role_name=${role_directory##*/}
    test "$role_name" != principal-adviser || continue
    printf '%s\n' "$role_links" | grep -Fx "agent/$role_name/ROLE.md" >/dev/null ||
      fail "TEAM specialist table has no link for $role_name"
  done
}

verify_entry_files() {
  entry_root=$1
  operation_root=operation
  role_root=agent
  # A referred checkout can still be pinned to the previous directory layout.
  if test "$entry_root" != "$repository" &&
    ! git -C "$entry_root" cat-file -e 'HEAD:.ai4x/agent' 2>/dev/null &&
    git -C "$entry_root" cat-file -e 'HEAD:.ai4x/agents/principal-adviser/ROLE.md' 2>/dev/null &&
    git -C "$entry_root" cat-file -e 'HEAD:.ai4x/operations/session-continuity.md' 2>/dev/null; then
    operation_root=operations
    role_root=agents
  fi
  for owner in BEHAVIOR.md CONTEXT.md TEAM.md STATE.md "$operation_root/session-continuity.md" governance/work-authority.md; do
    test -f "$entry_root/.ai4x/$owner" || fail "entry file missing in $entry_root: .ai4x/$owner"
  done

  primary_role=$role_root/principal-adviser/ROLE.md
  grep -F "]($primary_role)" "$entry_root/.ai4x/TEAM.md" >/dev/null ||
    fail "TEAM does not link the primary role in $entry_root"
  verify_role_file "$entry_root/.ai4x/$primary_role"
}

verify_static_contracts() {
  for file in \
    AGENTS.md \
    .github/copilot-instructions.md \
    .github/workflows/verify.yml \
    .ai4x/BEHAVIOR.md \
    .ai4x/CONTEXT.md \
    .ai4x/STATE.md \
    .ai4x/TEAM.md \
    .ai4x/governance/work-authority.md \
    .ai4x/operation/session-continuity.md \
    .ai4x/context/curation.md \
    .ai4x/context/need-to-capability.md; do
    require_file "$file"
  done

  require_text AGENTS.md '.ai4x/CONTEXT.md'
  require_text .github/copilot-instructions.md '.ai4x/CONTEXT.md'
  require_text .ai4x/BEHAVIOR.md 'operation/session-continuity.md'
  require_text .ai4x/BEHAVIOR.md 'governance/work-authority.md'
  require_text .ai4x/BEHAVIOR.md 'TEAM.md'
  require_text .ai4x/CONTEXT.md 'operation/session-continuity.md'
  require_text .ai4x/CONTEXT.md 'STATE.md'

  if grep -n -E 'NEXT-SESSION-PROMPT|CURRENT-HANDOFF|transition prompt suitable for /copy' \
    "$repository/AGENTS.md" \
    "$repository/.github/copilot-instructions.md" \
    "$repository/.ai4x/BEHAVIOR.md" \
    "$repository/.ai4x/CONTEXT.md" \
    "$repository/.ai4x/operation/session-continuity.md" >/dev/null; then
    fail 'obsolete local-handoff or copied-prompt protocol remains in active routing'
  fi

  require_bounded_markdown "$team_file" 100 10240
  test "$(sed -n '1p' "$team_file")" = '# ai4X Team Routing' ||
    fail 'unexpected TEAM title'
  test "$(single_field "$team_file" Schema)" = 'ai4x-team-routing-v1' ||
    fail 'unknown TEAM schema'
  test "$(single_field "$team_file" 'Direct default')" = 'primary agent' ||
    fail 'direct work is not the TEAM default'
  test "$(single_field "$team_file" 'Co-author trigger')" = 'missing-capability-contract-or-material-risk' ||
    fail 'co-author routing is not capability/risk triggered'
  test "$(single_field "$team_file" 'Independent review trigger')" = 'issue-implementation-or-protected-change-or-agentic-artifact-review' ||
    fail 'independent review trigger is incomplete'
  test "$(single_field "$team_file" 'Review independence')" = required ||
    fail 'review independence is not required'
  test "$(single_field "$team_file" 'Remote mutation executor')" = 'primary agent' ||
    fail 'delegated remote mutation is not closed'
  require_sections "$team_file" '## Direct work
## Co-author
## Independent reviewer
## Provider boundary'

  require_bounded_markdown "$authority_file" 180 18432
  test "$(sed -n '1p' "$authority_file")" = '# ai4X Work Authority' ||
    fail 'unexpected work-authority title'
  test "$(single_field "$authority_file" Schema)" = 'ai4x-work-authority-v1' ||
    fail 'unknown work-authority schema'
  test "$(single_field "$authority_file" 'Risk paths')" = 'Routine | Significant | Protected' ||
    fail 'risk paths are not closed'
  for field in Ready Merge Done; do
    test "$(single_field "$authority_file" "$field authority")" = 'Product Owner' ||
      fail "$field authority is not Product Owner exclusive"
  done
  test "$(single_field "$authority_file" 'Technical permission grants authority')" = no ||
    fail 'technical permission is conflated with governance authority'
  test "$(single_field "$authority_file" 'Remote actor attribution')" = 'actual actor' ||
    fail 'provider actor attribution is not preserved'
  for heading in 'Independent dimensions' 'Risk paths' 'Atomic work-unit authority' \
      'Work envelope and exact effects' 'Identity and permission separation' 'Program boundary'; do
    count=$(grep -Fxc "## $heading" "$authority_file" || true)
    test "$count" -eq 1 || fail "missing or duplicated work-authority section: $heading"
  done

  checkout_count=$(grep -c 'uses: actions/checkout@' "$workflow_file" || true)
  credential_boundary_count=$(grep -c 'persist-credentials: false' "$workflow_file" || true)
  test "$checkout_count" -gt 0 || fail 'CI has no checkout boundary to verify'
  test "$checkout_count" -eq "$credential_boundary_count" ||
    fail 'every CI checkout must disable persisted credentials'

  verify_specialist_roles
}

verify_entry_files "$repository"
validate_state_contract "$state_file" source
state_branch=$validated_state_branch
owning_issue=$validated_state_issue

if test "$observed_branch" = --integration; then
  test "$state_branch" = trunk && test "$validated_issue_field" = signal:cold-start ||
    fail 'integration tree must retain the trunk signal:cold-start binding'
  echo '[ai4x] session-continuity: trunk integration binding verified'
  exit 0
fi

if test "$static_only" = yes; then
  verify_static_contracts
  echo '[ai4x] session-continuity: static contract passed'
  exit 0
fi

require_tracked_state "$repository" source
verify_entry_binding "$repository" source

if test -z "$observed_branch"; then
  observed_branch=$(git -C "$repository" branch --show-current 2>/dev/null || true)
fi
test -n "$observed_branch" || fail 'observed branch is unavailable'

if test -z "$observed_clean"; then
  worktree_status=$(git -C "$repository" status --porcelain=v1 --untracked-files=all) ||
    fail 'cannot verify worktree cleanliness'
  if test -z "$worktree_status"; then
    observed_clean=clean
  else
    observed_clean=dirty
  fi
fi
case "$observed_clean" in clean|dirty) ;; *) fail 'observed worktree state must be clean or dirty' ;; esac

git_common_directory() {
  root=$1
  raw=$(git -C "$root" rev-parse --git-common-dir 2>/dev/null) || return 1
  case "$raw" in
    /*) common=$raw ;;
    *) common=$root/$raw ;;
  esac
  CDPATH= cd -- "$common" 2>/dev/null && pwd -P
}

active_route=
active_issue=
active_branch=

if test "$observed_branch" != trunk && test "$observed_branch" != "$state_branch"; then
  fail "STATE bound to $state_branch does not apply on $observed_branch ($observed_clean)"
fi

if test "$validated_issue_field" != signal:cold-start && test -e "$active_file"; then
  test -f "$active_file" || fail 'ACTIVE pointer is not a regular file'
  require_bounded_markdown "$active_file" 8 1024
  test "$(sed -n '1p' "$active_file")" = '# ai4X Active Worktree Pointer' ||
    fail 'unexpected ACTIVE pointer title'
  test "$(single_field "$active_file" Schema)" = 'ai4x-active-worktree-pointer-v1' ||
    fail 'unknown ACTIVE pointer schema'
  active_worktree=$(single_field "$active_file" Worktree)
  case "$active_worktree" in
    ''|/*|*\\*|..|../*|*/../*|*/..) fail 'ACTIVE worktree path is not safe and relative' ;;
  esac
  active_branch=$(single_field "$active_file" 'Expected Branch')
  git check-ref-format --branch "$active_branch" >/dev/null 2>&1 ||
    fail 'ACTIVE branch is not a valid branch name'
  test "$active_branch" != trunk || fail 'ACTIVE must point to a non-trunk branch'
  test -z "$(grep '^## ' "$active_file" || true)" ||
    fail 'ACTIVE contains unowned sections'

  test "$observed_clean" = clean || fail 'ACTIVE cannot reroot a dirty source checkout'
  test -d "$repository/$active_worktree" || fail 'ACTIVE target worktree does not exist'
  test ! -L "$repository/$active_worktree" || fail 'ACTIVE target worktree must not be a symlink'
  active_target=$(CDPATH= cd -- "$repository/$active_worktree" 2>/dev/null && pwd -P) ||
    fail 'ACTIVE target worktree cannot be resolved'
  case "$active_target" in
    "$repository"/*) ;;
    *) fail 'ACTIVE target escapes the repository root' ;;
  esac
  test "$active_target" != "$repository" || fail 'ACTIVE target must be another worktree'

  source_common=$(git_common_directory "$repository") ||
    fail 'source checkout has no verifiable Git common directory'
  target_common=$(git_common_directory "$active_target") ||
    fail 'ACTIVE target has no verifiable Git common directory'
  test "$source_common" = "$target_common" ||
    fail 'ACTIVE target belongs to another Git repository'

  actual_active_branch=$(git -C "$active_target" branch --show-current 2>/dev/null || true)
  test "$actual_active_branch" = "$active_branch" ||
    fail 'ACTIVE target branch disagrees with Expected Branch'

  verify_entry_files "$active_target"
  target_state=$active_target/.ai4x/STATE.md
  require_tracked_state "$active_target" 'ACTIVE target'
  validate_state_contract "$target_state" 'ACTIVE target'
  verify_entry_binding "$active_target" 'ACTIVE target'
  target_state_branch=$validated_state_branch
  test "$target_state_branch" = "$active_branch" ||
    fail 'ACTIVE target STATE does not apply on its branch'
  active_issue=$validated_state_issue
  active_route=$active_worktree
fi

if test -n "$active_route"; then
  printf '[ai4x] session-continuity: active-worktree (%s, %s, %s)\n' \
    "$active_issue" "$active_route" "$active_branch"
  exit 0
fi

if test "$observed_branch" = trunk && test "$state_branch" = trunk; then
  test "$observed_clean" = clean || fail 'dirty trunk cannot be used for re-entry'
  printf '[ai4x] session-continuity: read-only entry (%s, trunk)\n' "$owning_issue"
elif test "$observed_branch" = "$state_branch"; then
  printf '[ai4x] session-continuity: active (%s, %s)\n' "$owning_issue" "$state_branch"
elif test "$observed_branch" = trunk && test "$observed_clean" = clean; then
  printf '[ai4x] session-continuity: dormant (%s applies on %s)\n' "$owning_issue" "$state_branch"
else
  fail "STATE bound to $state_branch does not apply on $observed_branch ($observed_clean)"
fi
