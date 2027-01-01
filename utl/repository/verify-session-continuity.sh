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
script_directory=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
binding_mode=runtime
if test "$entry_check" = yes; then
  binding_mode=entry
elif test "$static_only" = yes || test "$observed_branch" = --integration; then
  binding_mode=static
fi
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

read_binding() {
  binding=$(python3 -B "$script_directory/session-binding.py" "$1" "$2" "$binding_mode") || exit 2
  validated_state_branch=$(printf '%s\n' "$binding" | sed -n '1p')
  validated_issue_field=$(printf '%s\n' "$binding" | sed -n '2p')
  validated_provider=$(printf '%s\n' "$binding" | sed -n '3p')
  case "$validated_issue_field" in
    none) validated_state_issue='direct PO assignment' ;;
    signal:cold-start) validated_state_issue='resolve exactly one open Issue labeled signal:cold-start' ;;
    *) validated_state_issue=$validated_issue_field ;;
  esac
}

verify_role_file() {
  role_file=$1
  role_directory=${role_file%/*}
  for role_owner in "${role_directory%/*}" "$role_directory" "$role_file"; do
    test ! -L "$role_owner" || fail "role path contains a symlink: $role_owner"
  done
  test -f "$role_file" && test -s "$role_file" || fail "missing or empty role profile: $role_file"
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
  for owner in BEHAVIOR.md CONTEXT.md TEAM.md "$operation_root/session-continuity.md" governance/work-authority.md; do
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
    .ai4x/team.json \
    .ai4x/startup.json \
    .ai4x/governance/work-authority.json \
    .ai4x/coordination/handoff.json \
    .ai4x/binding/github.json \
    .ai4x/TEAM.md \
    .ai4x/governance/work-authority.md \
    .ai4x/operation/session-continuity.md \
    .ai4x/context/curation.md \
    .ai4x/context/need-to-capability.md; do
    require_file "$file"
  done

  require_text AGENTS.md '.ai4x/CONTEXT.md'
  require_text .github/copilot-instructions.md '`AGENTS.md`'
  require_text .ai4x/BEHAVIOR.md 'operation/session-continuity.md'
  require_text .ai4x/BEHAVIOR.md 'governance/work-authority.md'
  require_text .ai4x/BEHAVIOR.md 'TEAM.md'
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
  require_sections "$team_file" '## Blocked work
## Direct work
## Co-author
## Independent reviewer
## Provider boundary'

  require_bounded_markdown "$authority_file" 180 18432
  test "$(sed -n '1p' "$authority_file")" = '# ai4X Work Authority' ||
    fail 'unexpected work-authority title'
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
}

verify_entry_files "$repository"
read_binding "$repository" source
state_branch=$validated_state_branch
source_provider=$validated_provider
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
active_target=
active_issue=
active_branch=

if test "$observed_branch" != trunk && test "$observed_branch" != "$state_branch"; then
  fail "binding for $state_branch does not apply on $observed_branch ($observed_clean)"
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
  read_binding "$active_target" 'ACTIVE target'
  if test -n "$validated_provider" && test "$source_provider" != "$validated_provider"; then
    fail 'ACTIVE target repository or project differs from the source binding'
  fi
  target_state_branch=$validated_state_branch
  test "$target_state_branch" = "$active_branch" ||
    fail 'ACTIVE target binding does not apply on its branch'
  active_issue=$validated_state_issue
  active_route=$active_worktree
fi

# Machine interface for --cold-start. Never parse the human-readable reports.
if test "$entry_check" = yes && test "${3:-}" = --route; then
  if test -z "$active_route" && test "$observed_branch" != "$state_branch"; then
    fail "dormant binding for $state_branch on $observed_branch"
  fi
  if test "$observed_branch" = trunk; then
    test "$observed_clean" = clean || fail 'dirty trunk cannot be used for re-entry'
  fi
  printf '%s\0%s\0%s' "${active_target:-$repository}" "$validated_state_branch" "$validated_issue_field"
  exit 0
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
  fail "binding for $state_branch does not apply on $observed_branch ($observed_clean)"
fi
