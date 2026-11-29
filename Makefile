.PHONY: verify structure-check licensing-check haskell-check install uninstall

# Pass the user's literal directory through Make, including dollar signs.
PREFIX ?= /usr/local
override PREFIX := $(value PREFIX)
export PREFIX

GHC_VERSION := 9.10.3
CABAL_VERSION := 3.16.1.0
AI4X_LOCAL_TMP := $(CURDIR)/.ai4x/local/build-tmp

REQUIRED_FILES := \
	.ai4x/.gitignore \
	.ai4x/BEHAVIOR.md \
	.ai4x/CONTEXT.md \
	.ai4x/STATE.md \
	.ai4x/TEAM.md \
	.ai4x/binding/work-continuity.md \
	.ai4x/context/architecture.md \
	.ai4x/context/curation.md \
	.ai4x/context/domain-language.md \
	.ai4x/context/need-to-capability.md \
	.ai4x/governance/work-authority.md \
	.ai4x/operation/session-continuity.md \
	util/work-continuity/INCLUDE.txt \
	util/work-continuity/README.md \
	util/work-continuity/RECOVERY.md \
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
	src/foundation/core/LICENSE \
	src/foundation/core/ai4x-core.cabal \
	src/foundation/core/src/AI4X/Core.hs \
	src/foundation/core/src/AI4X/Core/Internal/Identifier.hs \
	src/foundation/core/src/AI4X/Core/Internal/Sha256.hs \
	src/foundation/core/tst/Main.hs \
	src/foundation/core/tst/AI4X/Core/IdentifierTest.hs \
	src/foundation/core/tst/AI4X/Core/Sha256Test.hs \
	src/foundation/context-protocol/LICENSE \
	src/foundation/context-protocol/ai4x-context-protocol.cabal \
	src/foundation/context-protocol/src/AI4X/ContextProtocol.hs \
	src/foundation/context-protocol/src/AI4X/ContextProtocol/Internal/Port.hs \
	src/foundation/context-protocol/src/AI4X/ContextProtocol/Internal/Reference.hs \
	src/foundation/context-protocol/src/AI4X/ContextProtocol/Internal/Value.hs \
	src/foundation/context-protocol/tst/Main.hs \
	src/foundation/context-protocol/tst/AI4X/ContextProtocol/PortTest.hs \
	src/foundation/context-protocol/tst/AI4X/ContextProtocol/ReferenceTest.hs \
	src/foundation/context-protocol/tst/AI4X/ContextProtocol/ValueTest.hs \
	src/foundation/declaration-protocol/LICENSE \
	src/foundation/declaration-protocol/ai4x-declaration-protocol.cabal \
	src/foundation/declaration-protocol/src/AI4X/DeclarationProtocol.hs \
	src/foundation/declaration-protocol/src/AI4X/DeclarationProtocol/Internal/Json.hs \
	src/foundation/declaration-protocol/src/AI4X/DeclarationProtocol/Internal/Protocol.hs \
	src/foundation/declaration-protocol/tst/Main.hs \
	src/foundation/declaration-protocol/tst/AI4X/DeclarationProtocol/CodecTest.hs \
	src/foundation/declaration-protocol/tst/AI4X/DeclarationProtocol/ContractTest.hs \
	src/foundation/declaration-protocol/tst/AI4X/DeclarationProtocol/Fixture.hs \
	src/foundation/declaration-protocol/tst/AI4X/DeclarationProtocol/ValidationTest.hs \
	src/foundation/generation/LICENSE \
	src/foundation/generation/ai4x-generation.cabal \
	src/foundation/generation/src/AI4X/Generation.hs \
	src/foundation/generation/src/AI4X/Generation/Internal/Port.hs \
	src/foundation/generation/src/AI4X/Generation/Internal/Reader.hs \
	src/foundation/generation/tst/Main.hs \
	src/foundation/generation/tst/AI4X/Generation/ContractTest.hs \
	src/foundation/generation/tst/AI4X/Generation/FailureTest.hs \
	src/foundation/generation/tst/AI4X/Generation/Fixture.hs \
	src/foundation/generation/tst/AI4X/Generation/ProtocolTest.hs \
	src/foundation/generation/tst/AI4X/Generation/SuccessTest.hs \
	util/repository/verify-foundation.sh \
	util/repository/verify-session-continuity.sh \
	util/repository/tst/verify-foundation.sh \
	util/repository/tst/verify-session-continuity.sh \
	util/work-continuity/common.sh \
	util/work-continuity/create-checkpoint.sh \
	util/work-continuity/verify-checkpoint.sh \
	util/work-continuity/tst/verify-work-continuity.sh

REQUIRED_DIRS := \
	.ai4x/agent \
	.ai4x/assurance \
	.ai4x/binding \
	.ai4x/context \
	.ai4x/coordination \
	.ai4x/intent \
	.ai4x/operation \
	.ai4x/record/evidence/assurance \
	.ai4x/record/evidence/review \
	.ai4x/record/provenance \
	.ai4x/record/receipt \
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
	src/foundation/core \
	src/foundation/context-protocol \
	src/foundation/declaration-protocol \
	src/foundation/generation \
	src/domains/corpus \
	src/domains/intent \
	src/domains/curation \
	src/domains/collaboration \
	src/domains/work-management \
	src/domains/governance \
	src/domains/assurance \
	src/domains/declaration \
	src/domains/check \
	src/domains/project-entry \
	src/domains/activation \
	src/domains/bundle \
	src/cli \
	src/interfaces/adapters/codex \
	src/interfaces/adapters/github \
	src/resources/bundle \
	src/resources/corpus/agent \
	src/resources/corpus/assurance \
	src/resources/corpus/capability \
	src/resources/corpus/governance \
	src/resources/corpus/schema \
	src/resources/skeleton \
	util/assurance \
	util/documentation \
	util/repository \
	util/repository/tst \
	util/work-continuity \
	util/work-continuity/tst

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
	src/light \
	src/packages \
	src/policy \
	src/skeletons \
	util/assurance/vendor \
	utl

verify: structure-check licensing-check haskell-check
	@git diff --check
	@echo '[ai4x] verify: passed'

install uninstall:
	@sh util/install-cli.sh $@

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
	@test -x util/work-continuity/create-checkpoint.sh || { echo '[ai4x] ERROR checkpoint tool is not executable' >&2; exit 2; }
	@test -x util/work-continuity/verify-checkpoint.sh || { echo '[ai4x] ERROR checkpoint verifier is not executable' >&2; exit 2; }
	@test -x util/work-continuity/tst/verify-work-continuity.sh || { echo '[ai4x] ERROR work-continuity tests are not executable' >&2; exit 2; }
	@test -x util/repository/verify-session-continuity.sh || { echo '[ai4x] ERROR session-continuity verifier is not executable' >&2; exit 2; }
	@test -x util/repository/tst/verify-session-continuity.sh || { echo '[ai4x] ERROR session-continuity tests are not executable' >&2; exit 2; }
	@./util/repository/verify-foundation.sh
	@./util/repository/tst/verify-foundation.sh
	@./util/repository/verify-session-continuity.sh . --static
	@./util/repository/tst/verify-session-continuity.sh
	@python3 -B util/repository/tst/test-delivery.py
	@python3 -B util/repository/tst/test-haskell-reuse.py
	@ruby util/repository/tst/test-haskell-selection.rb
	@ruby util/repository/verify-project-memory.rb
	@ruby util/repository/tst/test-project-memory.rb
	@ruby util/repository/verify-corpus-compositions.rb
	@ruby util/repository/tst/test-corpus-compositions.rb
	@./util/work-continuity/tst/verify-work-continuity.sh

licensing-check:
	@command -v reuse >/dev/null 2>&1 || { echo '[ai4x] ERROR reuse is required' >&2; exit 2; }
	@reuse --no-multiprocessing lint
	@python3 util/repository/tst/check-license-examples.py

haskell-check:
	@command -v ghc >/dev/null 2>&1 || { echo '[ai4x] ERROR GHC $(GHC_VERSION) is required' >&2; exit 2; }
	@command -v cabal >/dev/null 2>&1 || { echo '[ai4x] ERROR Cabal $(CABAL_VERSION) is required' >&2; exit 2; }
	@test "$$(ghc --numeric-version)" = "$(GHC_VERSION)" || { echo '[ai4x] ERROR GHC $(GHC_VERSION) is required' >&2; exit 2; }
	@test "$$(cabal --numeric-version)" = "$(CABAL_VERSION)" || { echo '[ai4x] ERROR Cabal $(CABAL_VERSION) is required' >&2; exit 2; }
	@mkdir -p "$(AI4X_LOCAL_TMP)"
	@python3 -B util/repository/tst/test-cli-install.py
	@TMPDIR="$(AI4X_LOCAL_TMP)" cabal --project-dir=src build all --ghc-options=-Werror
	@TMPDIR="$(AI4X_LOCAL_TMP)" cabal --project-dir=src test all --ghc-options=-Werror
	@TMPDIR="$(AI4X_LOCAL_TMP)" cabal --project-dir=src haddock all
	@cd src/cli && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/foundation/core && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/foundation/context-protocol && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/foundation/declaration-protocol && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
	@cd src/foundation/generation && TMPDIR="$(AI4X_LOCAL_TMP)" cabal check
