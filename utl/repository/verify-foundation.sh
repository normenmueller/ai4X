#!/bin/sh

set -eu

fail() {
  category=$1
  subject=$2
  detail=$3
  printf '[ai4x] ERROR foundation:%s: %s: %s\n' "$category" "$subject" "$detail" >&2
  exit 2
}

if [ "$#" -gt 1 ]; then
  fail workspace arguments 'expected at most one repository root'
fi

requested_root=${1:-.}
if ! repository_root=$(CDPATH= cd "$requested_root" 2>/dev/null && pwd -P); then
  fail workspace "$requested_root" 'repository root is unavailable'
fi

project_file=src/cabal.project
makefile=Makefile

[ -f "$repository_root/$project_file" ] || fail workspace "$project_file" 'file is missing'
[ -f "$repository_root/$makefile" ] || fail tracked-input "$makefile" 'file is missing'

project_packages() {
  awk '
    /^packages:[[:space:]]*$/ {
      active = 1
      next
    }
    active && /^[[:space:]]*$/ {
      exit
    }
    active && /^[^[:space:]]/ {
      exit
    }
    active {
      line = $0
      sub(/^[[:space:]]+/, "", line)
      sub(/[[:space:]]*\\[[:space:]]*$/, "", line)
      if (line != "") {
        print line
      }
    }
  ' "$repository_root/$project_file"
}

extract_cabal_field() {
  cabal_file=$1
  wanted_section=$2
  wanted_field=$3

  awk -v wanted_section="$wanted_section" -v wanted_field="$wanted_field" '
    function emit(line) {
      sub(/^[[:space:],]*/, "", line)
      if (line != "") {
        print line
      }
    }
    /^[^[:space:]]/ {
      collecting = 0
      if ($0 == "library") {
        current_section = "library"
      } else if ($0 ~ /^test-suite[[:space:]]/) {
        current_section = "test-suite"
      } else {
        current_section = ""
      }
    }
    current_section == wanted_section {
      field_pattern = "^  " wanted_field ":[[:space:]]*"
      if ($0 ~ field_pattern) {
        line = $0
        sub(field_pattern, "", line)
        emit(line)
        collecting = 1
        next
      }
      if (collecting) {
        if ($0 ~ /^  [[:alnum:]-]+:/) {
          collecting = 0
          next
        }
        if ($0 ~ /^[^[:space:]]/) {
          exit
        }
        emit($0)
      }
    }
  ' "$cabal_file"
}

normalize_modules() {
  awk '
    {
      gsub(/,/, " ")
      for (field_index = 1; field_index <= NF; field_index += 1) {
        print $field_index
      }
    }
  '
}

local_dependencies() {
  awk '
    {
      gsub(/[,()]/, " ")
      for (field_index = 1; field_index <= NF; field_index += 1) {
        dependency = tolower($field_index)
        sub(/[:^<>=].*$/, "", dependency)
        if (dependency ~ /^ai4x-[[:alnum:]-]+$/) {
          print dependency
        }
      }
    }
  '
}

all_local_dependencies() {
  awk '
    /^name:[[:space:]]*/ || /^test-suite[[:space:]]/ {
      next
    }
    {
      line = $0
      sub(/--.*/, "", line)
      gsub(/[,()]/, " ", line)
      field_count = split(line, fields, /[[:space:]]+/)
      for (field_index = 1; field_index <= field_count; field_index += 1) {
        dependency = tolower(fields[field_index])
        sub(/[:^<>=].*$/, "", dependency)
        if (dependency ~ /^ai4x-[[:alnum:]-]+$/) {
          print dependency
        }
      }
    }
  '
}

check_components_and_surfaces() {
  relative_cabal=$1
  expected_test_suite=$2
  cabal_file="$repository_root/$relative_cabal"

  components=$(awk '
    {
      lower_line = tolower($0)
    }
    lower_line ~ /^(library|test-suite|executable|foreign-library|benchmark)([[:space:]]|$)/ {
      print $0
    }
  ' "$cabal_file")
  expected_components=$(printf 'library\ntest-suite %s' "$expected_test_suite")
  [ "$components" = "$expected_components" ] || \
    fail surface "$relative_cabal" 'expected exactly one main library and one package test suite'

  surface_shape=$(awk '
    {
      lower_line = tolower($0)
      if (lower_line ~ /^[[:space:]]*exposed-modules[[:space:]]*:/) {
        exposed_count += 1
        if ($0 !~ /^  exposed-modules:[[:space:]]/) {
          noncanonical_count += 1
        }
      }
      if (lower_line ~ /^[[:space:]]*other-modules[[:space:]]*:/) {
        other_count += 1
        if ($0 !~ /^  other-modules:[[:space:]]*$/) {
          noncanonical_count += 1
        }
      }
    }
    END {
      printf "%d %d %d\n", exposed_count + 0, other_count + 0, noncanonical_count + 0
    }
  ' "$cabal_file")
  set -- $surface_shape
  [ "$1" -eq 1 ] && [ "$2" -eq 2 ] && [ "$3" -eq 0 ] || \
    fail surface "$relative_cabal" 'module fields must be canonical and unconditional'

  unsupported_surface=$(awk '
    {
      lower_line = tolower($0)
    }
    lower_line ~ /^[[:space:]]*(reexported-modules|signatures|mixins|virtual-modules)[[:space:]]*:/ {
      field = $0
      sub(/^[[:space:]]*/, "", field)
      sub(/[[:space:]]*:.*$/, "", field)
      print tolower(field)
      exit
    }
  ' "$cabal_file")
  [ -z "$unsupported_surface" ] || \
    fail surface "$relative_cabal" "unsupported public-surface field $unsupported_surface"
}

check_allowed_dependencies() {
  relative_cabal=$1
  section=$2
  allowed=$3
  dependencies=$(extract_cabal_field "$repository_root/$relative_cabal" "$section" build-depends | local_dependencies)

  while IFS= read -r dependency; do
    [ -n "$dependency" ] || continue
    case " $allowed " in
      *" $dependency "*) ;;
      *) fail dependency "$relative_cabal" "$section depends on forbidden local package $dependency" ;;
    esac
  done <<EOF
$dependencies
EOF
}

check_package() {
  package_directory=$1
  package_name=$2
  facade=$3
  library_dependencies=$4
  test_dependencies=$5
  relative_cabal="src/lib/$package_directory/$package_name.cabal"
  cabal_file="$repository_root/$relative_cabal"

  [ -f "$cabal_file" ] || fail workspace "$relative_cabal" 'package declaration is missing'

  actual_name=$(awk '/^name:[[:space:]]*/ { sub(/^name:[[:space:]]*/, ""); print; exit }' "$cabal_file")
  [ "$actual_name" = "$package_name" ] || fail workspace "$relative_cabal" "expected package name $package_name"

  check_components_and_surfaces "$relative_cabal" "$package_name-test"

  exposed_modules=$(extract_cabal_field "$cabal_file" library exposed-modules | normalize_modules)
  [ "$exposed_modules" = "$facade" ] || fail surface "$relative_cabal" "expected sole exposed module $facade"

  internal_modules=$(extract_cabal_field "$cabal_file" library other-modules | normalize_modules)
  [ -n "$internal_modules" ] || fail surface "$relative_cabal" 'library implementation modules are missing'
  while IFS= read -r module_name; do
    [ -n "$module_name" ] || continue
    case "$module_name" in
      "$facade".Internal.*) ;;
      *) fail surface "$relative_cabal" "implementation module is outside $facade.Internal: $module_name" ;;
    esac
  done <<EOF
$internal_modules
EOF

  check_allowed_dependencies "$relative_cabal" library "$library_dependencies"
  check_allowed_dependencies "$relative_cabal" test-suite "$test_dependencies"

  direct_dependencies=$(
    {
      extract_cabal_field "$cabal_file" library build-depends
      extract_cabal_field "$cabal_file" test-suite build-depends
    } | local_dependencies | LC_ALL=C sort
  )
  declared_dependencies=$(all_local_dependencies <"$cabal_file" | LC_ALL=C sort)
  [ "$declared_dependencies" = "$direct_dependencies" ] || \
    fail dependency "$relative_cabal" 'local dependencies must be declared directly in the library or test suite'
}

expected_packages='cli
lib/core
lib/ctx
lib/decl
lib/gen
lib/project'
actual_packages=$(project_packages)

while IFS= read -r package_path; do
  [ -n "$package_path" ] || continue
  case "$package_path" in
    cli | lib/core | lib/ctx | lib/decl | lib/gen | lib/project) ;;
    *) fail workspace "$project_file" "unexpected package entry $package_path" ;;
  esac
done <<EOF
$actual_packages
EOF

while IFS= read -r package_path; do
  occurrence_count=$(printf '%s\n' "$actual_packages" | awk -v target="$package_path" '$0 == target { count += 1 } END { print count + 0 }')
  [ "$occurrence_count" -eq 1 ] || fail workspace "$project_file" "expected one $package_path entry, found $occurrence_count"
done <<EOF
$expected_packages
EOF

while IFS= read -r cabal_file; do
  [ -n "$cabal_file" ] || continue
  relative_cabal=${cabal_file#"$repository_root"/}
  case "$relative_cabal" in
    src/cli/ai4x-cli.cabal | src/lib/core/ai4x-core.cabal | \
      src/lib/ctx/ai4x-context-protocol.cabal | \
      src/lib/decl/ai4x-declaration-protocol.cabal | \
      src/lib/gen/ai4x-generation.cabal | src/lib/project/ai4x-project.cabal) ;;
    *) fail workspace "$relative_cabal" 'unexpected materialized Cabal package' ;;
  esac
done <<EOF
$(find "$repository_root/src" -type f -name '*.cabal' -print | LC_ALL=C sort)
EOF

for library_directory in "$repository_root"/src/lib/*; do
  [ -d "$library_directory" ] || continue
  relative_directory=${library_directory#"$repository_root"/}
  case "$relative_directory" in
    src/lib/core | src/lib/ctx | src/lib/decl | src/lib/gen | src/lib/project) ;;
    *) fail workspace "$relative_directory" 'unexpected materialized library directory' ;;
  esac
done

while IFS= read -r future_file; do
  [ -n "$future_file" ] || continue
  relative_future=${future_file#"$repository_root"/}
  # The reboot preserves the historical corpus before formal release admission.
  case "$relative_future" in
    src/res/corpus/cognition/agent/architecture/adelheid/* | src/res/corpus/cognition/agent/architecture/alfhilde/* | src/res/corpus/cognition/agent/architecture/brunhilde/* | src/res/corpus/cognition/agent/architecture/dagmar/* | src/res/corpus/cognition/agent/architecture/gerlinde/* | src/res/corpus/cognition/agent/architecture/hildegard/* | src/res/corpus/cognition/agent/architecture/tilda/* | src/res/corpus/cognition/agent/curation/mechthild/* | src/res/corpus/cognition/agent/engineering/accessible-interaction-designer/* | src/res/corpus/cognition/agent/engineering/graphion/* | src/res/corpus/cognition/agent/learning/lamby/* | src/res/corpus/cognition/agent/learning/citty/* | src/res/corpus/cognition/agent/advisory/gertrud/* | src/res/corpus/cognition/agent/information/evidence-steward/* | src/res/corpus/cognition/agent/information/librarian/* | src/res/corpus/cognition/agent/strategy/portfolio-benefits-analyst/* | src/res/corpus/cognition/agent/strategy/sigrid/*)
      profile_file=${relative_future#src/res/corpus/cognition/agent/*/*/}
      case "$profile_file" in
        cap/*/*) ;;
        ROLE.md | cap/cap.compose.json | cap/*.md | cap/*.meta.json) continue ;;
      esac
      ;;
    src/res/skeleton/bare/*.md | src/res/skeleton/bare/release) continue ;;
    src/res/corpus/schema/capability-meta.schema.json | src/res/corpus/schema/capability-source.schema.json | src/res/corpus/schema/composition.schema.json | src/res/corpus/schema/governance-index.schema.json) continue ;;
    src/res/corpus/governance/index.json | src/res/corpus/governance/*.md) continue ;;
    src/res/corpus/cognition/capability/*.md | src/res/corpus/cognition/capability/*.meta.json) continue ;;
  esac
  fail workspace "$relative_future" 'later product surface was materialized'
done <<EOF
$(find "$repository_root/src/res" -type f ! -name '.gitkeep' -print | LC_ALL=C sort)
EOF

check_package project ai4x-project AI4X.Project 'ai4x-core' 'ai4x-core'
check_package core ai4x-core AI4X.Core '' 'ai4x-core'
check_package ctx ai4x-context-protocol AI4X.ContextProtocol 'ai4x-core' 'ai4x-core ai4x-context-protocol'
check_package decl ai4x-declaration-protocol AI4X.DeclarationProtocol 'ai4x-core' 'ai4x-core ai4x-declaration-protocol'
check_package gen ai4x-generation AI4X.Generation 'ai4x-core ai4x-declaration-protocol' 'ai4x-core ai4x-declaration-protocol ai4x-generation'

if ! git -C "$repository_root" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  fail tracked-input "$repository_root" 'Git index is unavailable'
fi

# Inspect the index so ignored build directories do not affect the source layout.
source_roots=$(git -C "$repository_root" ls-files -- 'src/*/*' | cut -d/ -f2 | LC_ALL=C sort -u)
[ "$source_roots" = "$(printf 'cli\nlib\nres')" ] || fail workspace src 'expected only cli, lib and res as tracked directories'

required_files=$(awk '
  /^REQUIRED_FILES :=/ {
    active = 1
    next
  }
  active && /^[^[:space:]]/ {
    exit
  }
  active {
    line = $0
    sub(/^[[:space:]]+/, "", line)
    sub(/[[:space:]]*\\[[:space:]]*$/, "", line)
    if (line != "") {
      print line
    }
  }
' "$repository_root/$makefile")

while IFS= read -r required_file; do
  [ -n "$required_file" ] || continue
  [ -f "$repository_root/$required_file" ] || fail tracked-input "$required_file" 'required file is missing'
  git -C "$repository_root" ls-files --error-unmatch -- "$required_file" >/dev/null 2>&1 || \
    fail tracked-input "$required_file" 'required file is not tracked'
done <<EOF
$required_files
EOF

while IFS= read -r package_input; do
  [ -n "$package_input" ] || continue
  relative_input=${package_input#"$repository_root"/}
  git -C "$repository_root" ls-files --error-unmatch -- "$relative_input" >/dev/null 2>&1 || \
    fail tracked-input "$relative_input" 'materialized package input is not tracked'
done <<EOF
$(find "$repository_root/src/lib" -type f -print | LC_ALL=C sort)
EOF

printf '[ai4x] foundation: passed\n'
