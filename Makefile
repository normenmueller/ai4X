.PHONY: verify structure-check licensing-check haskell-check completion-check install uninstall

# Pass the user's literal directory through Make, including dollar signs.
PREFIX ?= /usr/local
override PREFIX := $(value PREFIX)
export PREFIX

JSON_PYTHON ?= python3
GHC_VERSION := 9.10.3
CABAL_VERSION := 3.16.1.0
AI4X_LOCAL_TMP := $(CURDIR)/.ai4x/local/build-tmp

REQUIRED_FILES := \
	.ai4x/.gitignore \
	.ai4x/BEHAVIOR.md \
	.ai4x/CONTEXT.md \
	.ai4x/startup.json \
	.ai4x/TEAM.md \
	.ai4x/coordination/handoff.json \
	.ai4x/binding/github.json \
	.ai4x/context/architecture.md \
	.ai4x/context/curation.md \
	.ai4x/context/domain-language.md \
	.ai4x/context/need-to-capability.md \
	.ai4x/governance/work-authority.md \
	.ai4x/operation/session-continuity.md \
	.github/CODEOWNERS \
	.github/copilot-instructions.md \
	.github/workflows/verify.yml \
	AGENTS.md \
	CODE_OF_CONDUCT.md \
	CONTRIBUTING.md \
	GOVERNANCE.md \
	LICENSES/Apache-2.0.txt \
	LICENSES/CC-BY-4.0.txt \
	LICENSING.md \
	README.md \
	REUSE.toml \
	SECURITY.md \
	src/cabal.project \
	src/cabal.project.freeze \
	src/hie.yaml \
	src/cli/LICENSE \
	src/cli/ai4x-cli.cabal \
	src/cli/src/app/Main.hs \
	src/cli/src/lib/AI4X/CLI.hs \
	src/cli/tst/Main.hs \
	src/lib/project/LICENSE \
	src/lib/project/ai4x-project.cabal \
	src/lib/project/src/AI4X/Project.hs \
	src/lib/project/tst/Main.hs \
	utl/cabal.sh \
	utl/repository/tst/verify-spawn.py \
	src/lib/core/LICENSE \
	src/lib/core/ai4x-core.cabal \
	src/lib/core/src/AI4X/Core.hs \
	src/lib/core/src/AI4X/Core/Internal/Identifier.hs \
	src/lib/core/src/AI4X/Core/Internal/Sha256.hs \
	src/lib/core/tst/Main.hs \
	src/lib/core/tst/AI4X/Core/IdentifierTest.hs \
	src/lib/core/tst/AI4X/Core/Sha256Test.hs \
	src/lib/ctx/LICENSE \
	src/lib/ctx/ai4x-context-protocol.cabal \
	src/lib/ctx/src/AI4X/ContextProtocol.hs \
	src/lib/ctx/src/AI4X/ContextProtocol/Internal/Port.hs \
	src/lib/ctx/src/AI4X/ContextProtocol/Internal/Reference.hs \
	src/lib/ctx/src/AI4X/ContextProtocol/Internal/Value.hs \
	src/lib/ctx/tst/Main.hs \
	src/lib/ctx/tst/AI4X/ContextProtocol/PortTest.hs \
	src/lib/ctx/tst/AI4X/ContextProtocol/ReferenceTest.hs \
	src/lib/ctx/tst/AI4X/ContextProtocol/ValueTest.hs \
	src/lib/decl/LICENSE \
	src/lib/decl/ai4x-declaration-protocol.cabal \
	src/lib/decl/src/AI4X/DeclarationProtocol.hs \
	src/lib/decl/src/AI4X/DeclarationProtocol/Internal/Json.hs \
	src/lib/decl/src/AI4X/DeclarationProtocol/Internal/Protocol.hs \
	src/lib/decl/tst/Main.hs \
	src/lib/decl/tst/AI4X/DeclarationProtocol/CodecTest.hs \
	src/lib/decl/tst/AI4X/DeclarationProtocol/ContractTest.hs \
	src/lib/decl/tst/AI4X/DeclarationProtocol/Fixture.hs \
	src/lib/decl/tst/AI4X/DeclarationProtocol/ValidationTest.hs \
	src/lib/gen/LICENSE \
	src/lib/gen/ai4x-generation.cabal \
	src/lib/gen/src/AI4X/Generation.hs \
	src/lib/gen/src/AI4X/Generation/Internal/Port.hs \
	src/lib/gen/src/AI4X/Generation/Internal/Reader.hs \
	src/lib/gen/tst/Main.hs \
	src/lib/gen/tst/AI4X/Generation/ContractTest.hs \
	src/lib/gen/tst/AI4X/Generation/FailureTest.hs \
	src/lib/gen/tst/AI4X/Generation/Fixture.hs \
	src/lib/gen/tst/AI4X/Generation/ProtocolTest.hs \
	src/lib/gen/tst/AI4X/Generation/SuccessTest.hs \
	utl/repository/verify-foundation.sh \
	utl/repository/verify-session-continuity.sh \
	utl/repository/tst/verify-foundation.sh \
	utl/repository/tst/verify-session-continuity.sh

REQUIRED_DIRS := \
	.ai4x/agent \
	.ai4x/binding \
	.ai4x/coordination \
	.ai4x/context \
	.ai4x/operation \
	.github/workflows \
	doc/portfolio \
	doc/portfolio/agent \
	doc/portfolio/capability \
	doc/use-cases \
	doc/system-design \
	doc/system-design/need-to-capability \
	doc/system-design/need-to-capability/need-specification \
	doc/system-design/runtime-activation \
	doc/system-design/project-architecture \
	acc/brand \
	src/lib/core \
	src/lib/ctx \
	src/lib/decl \
	src/lib/gen \
	src/cli \
	src/res/bundle \
	src/res/corpus/assurance \
	src/res/corpus/cognition/agent \
	src/res/corpus/cognition/capability \
	src/res/corpus/governance \
	src/res/corpus/schema \
	src/res/skeleton \
	utl/assurance \
	utl/documentation \
	utl/repository \
	utl/repository/tst

LEGACY_DIRS := \
	.ai4x/planning \
	.ai4x/team \
	adm \
	cli \
	crp \
	doc/agn \
	doc/arc \
	doc/usr \
	src/assurance \
	src/bundles \
	src/corpus \
	src/domains \
	src/foundation \
	src/interfaces \
	src/light \
	src/packages \
	src/policy \
	src/resources \
	src/res/corpus/agent \
	src/res/corpus/capability \
	src/skeletons \
	utl/assurance/vendor \
	util

verify: structure-check licensing-check haskell-check
	@git diff --check
	@echo '[ai4x] verify: passed'

install uninstall:
	@sh utl/install-cli.sh $@

structure-check:
	@for path in $(REQUIRED_FILES); do \
		test -f "$$path" || { echo "[ai4x] ERROR missing file: $$path" >&2; exit 2; }; \
	done
	@for path in $(REQUIRED_DIRS); do \
		test -d "$$path" || { echo "[ai4x] ERROR missing directory: $$path" >&2; exit 2; }; \
	done
	@for path in $(LEGACY_DIRS); do \
		test ! -e "$$path" || { echo "[ai4x] ERROR legacy root remains: $$path" >&2; exit 2; }; \
	done
	@test ! -e cabal.project || { echo '[ai4x] ERROR Cabal project belongs under src/' >&2; exit 2; }
	@test ! -e cabal.project.freeze || { echo '[ai4x] ERROR Cabal freeze file belongs under src/' >&2; exit 2; }
	@test ! -e hie.yaml || { echo '[ai4x] ERROR HLS configuration belongs under src/' >&2; exit 2; }
	@test -z "$$(find . -maxdepth 1 -name '*.cabal' -print -quit)" || { echo '[ai4x] ERROR Cabal packages belong under src/' >&2; exit 2; }
	@test -x utl/repository/verify-session-continuity.sh || { echo '[ai4x] ERROR session-continuity verifier is not executable' >&2; exit 2; }
	@test -x utl/repository/tst/verify-session-continuity.sh || { echo '[ai4x] ERROR session-continuity tests are not executable' >&2; exit 2; }
	@./utl/repository/verify-foundation.sh
	@./utl/repository/tst/verify-foundation.sh
	@./utl/repository/verify-session-continuity.sh . --static
	@./utl/repository/tst/verify-session-continuity.sh
	@python3 -B utl/repository/tst/test-delivery.py
	@python3 -B utl/repository/tst/test-verification-scope.py
	@python3 -B utl/repository/tst/test-haskell-reuse.py
	@ruby utl/repository/tst/test-haskell-selection.rb
	@$(JSON_PYTHON) -B .ai4x/utl/check_policy.py
	@$(JSON_PYTHON) -B utl/repository/tst/test-policy.py
	@$(JSON_PYTHON) -B utl/repository/tst/test-ready.py
	@python3 -B utl/repository/tst/test-project.py
	@ruby utl/repository/verify-project-memory.rb
	@ruby utl/repository/tst/test-project-memory.rb
	@ruby utl/repository/verify-corpus-compositions.rb
	@ruby utl/repository/tst/test-corpus-compositions.rb

licensing-check:
	@command -v reuse >/dev/null 2>&1 || { echo '[ai4x] ERROR reuse is required' >&2; exit 2; }
	@reuse --no-multiprocessing lint
	@python3 utl/repository/tst/check-license-examples.py

completion-check:
	@sh utl/cabal.sh build exe:ai4x --ghc-options=-Werror
	@python3 -B utl/repository/tst/verify-completion.py "$$(sh utl/cabal.sh list-bin exe:ai4x)"

haskell-check:
	@command -v ghc >/dev/null 2>&1 || { echo '[ai4x] ERROR GHC $(GHC_VERSION) is required' >&2; exit 2; }
	@command -v cabal >/dev/null 2>&1 || { echo '[ai4x] ERROR Cabal $(CABAL_VERSION) is required' >&2; exit 2; }
	@test "$$(ghc --numeric-version)" = "$(GHC_VERSION)" || { echo '[ai4x] ERROR GHC $(GHC_VERSION) is required' >&2; exit 2; }
	@test "$$(cabal --numeric-version)" = "$(CABAL_VERSION)" || { echo '[ai4x] ERROR Cabal $(CABAL_VERSION) is required' >&2; exit 2; }
	@mkdir -p "$(AI4X_LOCAL_TMP)"
	@python3 -B utl/repository/tst/test-cli-preview.py
	@python3 -B utl/repository/tst/test-cli-install.py
	@TMPDIR="$(AI4X_LOCAL_TMP)" sh utl/cabal.sh build all --ghc-options=-Werror
	@TMPDIR="$(AI4X_LOCAL_TMP)" sh utl/cabal.sh test all --ghc-options=-Werror
	@sh utl/repository/tst/verify-spawn-faults.sh
	@python3 -B utl/repository/tst/verify-spawn.py "$$(sh utl/cabal.sh list-bin exe:ai4x)"
	@TMPDIR="$(AI4X_LOCAL_TMP)" sh utl/cabal.sh haddock all
	@cd src/lib/project && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/cli && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/lib/core && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/lib/ctx && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/lib/decl && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/lib/gen && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
