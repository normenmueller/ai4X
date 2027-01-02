# Architecture Context

`.ai4x/` is the canonical, host-independent Project Memory. `src/` owns product implementation, `doc/` human-readable documentation and durable evidence, and `utl/` repository tooling. Agent entry files for individual hosts and any shared skill facades carry discovery metadata and route to the owning instructions in `.ai4x/`. Keep role definitions, capability composition and work authority in Project Memory. Use `.ai4x/utl/` for checks specific to the project’s local contracts.

Use the [decision and evidence sources](#recording-architecture-decisions) for product claims. For permission to act, check the current PO decision and [work authority](../governance/work-authority.md). GitHub owns lifecycle state. Preserve the observed worktree. Keep `.ai4x/local/` disposable. Historical recovery material describes past exercises.

The [handoff](../coordination/handoff.json) selects the current source for [work management](../coordination/work-management.md). The [work-continuity binding](../binding/github.json) identifies the expected branch and return route. It may identify directly assigned work or point to an owning Issue and canonical context but never owns board status, execution authorization, acceptance gates, or product facts. Those are reconstructed from their owners at Cold Start. Follow [team routing](../TEAM.md) and [work authority](../governance/work-authority.md) to their structured rules.

Add a Project Memory directory when an agent or tool needs its first tracked file. Omit placeholder files. Verify required inputs in a fresh checkout without prior local or generated state. [Project Memory layout #264](https://github.com/normenmueller/ai4X/issues/264)

Keep existing `.gitkeep` markers outside Project Memory until a decision changes them. Add library directories with the first concrete use case so a responsibility alone does not create an empty package.

The [Cabal workspace](../../src/cabal.project) contains the thin Haskell client in `src/cli/` and reusable packages in `src/lib/`. Keep argument parsing, terminal output and process exit behavior in the CLI. See [Haskell client and library boundaries](#haskell-client-and-library-boundaries) for the package and responsibility map.

Use `src/res/` for distributed resources. The [Portfolio guide](../../doc/portfolio/README.md#where-the-sources-live) maps `bundle/`, `corpus/` and `skeleton/` to their purposes. Under `corpus/cognition/`, `agent/<use-case-domain>/<name>/` contains reusable profiles and `capability/` contains the knowledge and behavior they compose. Its indexes group contracts by the work they perform. Keep adopted project roles in `.ai4x/agent/<role>/`. A versioned Corpus release identifies the cognitive and technological capabilities admitted for selection.

Keep `corpus/schema/` separate because several consumers can use the same artifact formats. Place reusable check packs in `corpus/assurance/<pack>/` and adoption rules in `corpus/governance/`. When moving resources, update active links and preserve paths bound to historical revisions. Run `make verify` to check the tracked roots, licenses and [profile sources](../../doc/portfolio/agent/README.md). [Resource layout decision #246](https://github.com/normenmueller/ai4X/issues/246)

Use singular names for ai4X domain directories in product resources and Project Memory. The documentation branch prefix and its worktree grouping directory also use singular `doc/`. See the [delivery conventions](../../CONTRIBUTING.md#delivery).

Keep dependencies pointing inward. Operations use shared types and adapter interfaces. Core stays independent of operations and adapters. Domain rules stay in the library, outside CLI and host format code. Use typed access to declarative resources and keep executable rules in code.

`light` and `policy` are not independent source roots: a future Light edition must be expressed as a justified bundle or skeleton, while policy belongs to Corpus Governance or Assurance packs.

The [formal boundary](need-to-capability.md#formal-boundary) specifies Dhall for authoritative project declarations and Haskell for closed product semantics. It owns the terminology for this design. Apply this boundary [from curation to project work](need-to-capability.md#from-curation-to-project-work). Prototype and historical evidence remain outside `trunk` until a product slice deliberately adopts a proven result.

The design calls for Haskell validation boundaries such as `validateIntent` to check an authored, decoded draft only for closed types and formal invariants. The intended result is typed defects or a phase-indexed validated value. Success provides deterministic evidence; it never supplies semantic fitness, human confirmation, or approval.

Use the [product identity](need-to-capability.md#product-identity) to distinguish the design principle, product promise and application examples. Use [What sets ai4X apart](../../doc/usp.md) for product differentiation and the [ownership flow](need-to-capability.md#ownership-flow) to identify who acts at each step. [Curation](curation.md) owns the normative algebra and invariants. Diagrams, vocabulary, examples, and local drafts serve as projections or evidence.

`.ai4x/generated/` and `.ai4x/local/` are declared exceptions to the tracked skeleton. They are created only on demand and remain ignored. Their intended runtime subtrees are:

- `generated/agent-context/`, `generated/assignment/`, `generated/assurance/`, `generated/declaration/`, and `generated/host/`;
- `local/declaration-cache/`, `local/locks/`, `local/session-scratch/`, and `local/staging/`.

## Fresh projects

The [CLI contract](cli.md) covers inputs, diagnostics and recovery. The [project operation](../../src/lib/project/src/AI4X/Project.hs) owns checks and writes so a second caller can create a project without a terminal. The operation has one public module. Its private [host adapters](#host-facades) share one entry contract. Separate adapter packages would add dependencies without independent callers.

For [#226](https://github.com/normenmueller/ai4X/issues/226), [assembly](../../src/lib/project/assemble.py) copies the selected roles, dependencies and shared rules from Project Memory. The [bare skeleton](../../src/res/skeleton/bare/README.md) supplies fresh project settings and introductions. Keep a local capability path and metadata path alongside each original source pin. The [requirements guidance](../governance/quality/requirements.md) adopts the Corpus text without its draft label. Check both texts together when the source changes. Embedding these at build time keeps an installed binary independent of a checkout or network. A release name plus a digest of sorted path and content pairs distinguishes changes to Project Memory alone. The trade-off is a rebuild for resource changes. The [build wrapper](../../utl/cabal.sh) keys Cabal output by projected inputs. Compare independent targets, a memory-only change and the [failure cases](../../utl/repository/tst/SpawnFaults.hs) with `make verify`.

## Project Memory in a release

Improving how we work on ai4X improves ai4X itself. Apply [self-application](../governance/work-authority.md#apply-lifecycle-decisions) to the [new-project design](https://github.com/normenmueller/ai4X/issues/106). Ship verified, reusable Project Memory as part of the Portfolio. Derive the template from the released revision of ai4X so a second copy of the rules cannot drift.

- **Select.** Include only declared reusable inputs and their required dependencies. Keep role names, routing and on-demand capability discovery. Exclude project history, active work assignments, account identities, access grants, provider bindings, secrets and local state. Bind the new project independently.
- **Version.** Identify the release and exact CLI, LIB and Portfolio versions in the [release record](https://github.com/normenmueller/ai4X/issues/227). A Project Memory change alone can justify a release. Record the source release in the new project. Never resolve a moving branch at creation time.
- **Verify.** Recreate ai4X’s own reusable foundation in an empty target. Compare the projected team, rules and structure with the released inputs. Confirm a fresh session can resume without the original workspace or access to the ai4X project.

## Hybrid Project Memory and Corpus

Apply the [format and validation decision](hybrid-project-memory.md) when changing structured Project Memory or Corpus data. Give each fact one authoritative source so people and tools can check the same decision. Use the linked migration checks to verify that readers preserve meaning and provenance. The [Ready example](../../doc/system-design/project-architecture/README.md#who-moved-the-story-to-ready) shows how a reviewer can distinguish a rule from evidence.

## Recording architecture decisions

Keep reusable knowledge in a discoverable, versioned source for each claim. Link it from the task entry. See the [original proposal and rationale](https://github.com/normenmueller/ai4X/issues/248#issuecomment-8101750317).

| Claim | Owner and check |
| --- | --- |
| Adopted design | In the owning Project Memory section, record trigger, action, rationale, material alternatives and how to verify the result. Link the decision Issue if available. |
| Open or deferred choice | In its Issue, preserve the proposal, reason, decision owner, approval state and trigger for reconsideration. |
| Approved wording | Use the designated publication for its exact wording, such as [the differentiators](../../doc/usp.md). Describe intended design separately from version support. |
| Supported behavior and limits | Check the implementation, tests and observed results for the same revision. For CLI claims compare the [parser](../../src/cli/src/lib/AI4X/CLI/Options.hs), [tests](../../src/cli/tst/Main.hs) and actual invocation. Help alone cannot establish support. |

Derive guides from verified sources within disclosure limits. Omit internal deliberations. On conflict, preserve the sources, identify the gap and its owner, and withhold only the affected claim or action. Repeat affected checks when the evidence changes.

For portfolio discovery, follow the project bindings and inventory to [Mechthild’s mandate](../../src/res/corpus/cognition/agent/curation/mechthild/ROLE.md) and [pinned composition](../../src/res/corpus/cognition/agent/curation/mechthild/cap/cap.compose.json). A pin proves provenance. Check admission to the exact release and host access separately. If admission evidence is missing, report availability as unknown. Claim a gap only after checking coverage. The [deferred manifest question](https://github.com/normenmueller/ai4X/issues/248#issuecomment-8101750317) belongs to the PO if a client needs an exact offered set of revisions beyond inventory discovery.

## Haskell client and library boundaries

[Library layout decision #245](https://github.com/normenmueller/ai4X/issues/245). Use the short directories below for source paths and the full Cabal names for dependencies and test components. Check both the workspace and [editor configuration](../../src/hie.yaml) when moving a package. Run `make verify` to check the package identities, public modules, dependencies, tests and installed CLI.

| Under `src/lib/` | Cabal package | Responsibility |
| --- | --- | --- |
| `core/` | `ai4x-core` | Shared identities and digests |
| `ctx/` | `ai4x-context-protocol` | Host-neutral context transport |
| `decl/` | `ai4x-declaration-protocol` | Declaration formats and codecs |
| `gen/` | `ai4x-generation` | Read and validate an accepted Generation |
| `project/` | `ai4x-project` | Check and create a fresh local project |

The former domain markers mixed operations, models and shipped resources. Use the following design targets to place new work. Check [version support](#recording-architecture-decisions) separately. Choose concrete modules when a caller needs them.

| Former marker | Responsibility |
| --- | --- |
| `project-entry` | Create a fresh project from the release template with `spawn --bare` |
| `intent` | Intent types and validation for `scout` |
| `curation` | Domain logic and operations for `curate` |
| `collaboration`, `work-management`, `governance` | Curation owns the Operating Model. Resources supply its definitions. |
| `declaration` | Curation decides when to persist accepted configuration using the declaration codecs. |
| `activation` | Library operations for `spawn plan` and `spawn apply` |
| `check` | Read-only coherence checks for `doctor` |
| `assurance` | The library checks and issues receipts. Resources supply assurance packs. |
| `corpus` | The library resolves references and checks them against the exact Corpus release. The curator selects capabilities for the need. |
| `bundle` | Resources supply bundles. Add assembly logic when a use case needs it. |
| `adapters/codex`, `adapters/github` | Library adapters for Codex and GitHub Copilot, respectively, as described below |

Keep `Main` as the executable entry and expose `AI4X.CLI.runCLI` from the private client library. Under `AI4X.CLI`, `Command` defines client requests, `Options` uses optparse-applicative for top-level options and a shared flag table for spawn help and syntax so invalid requests retain the supplied target and output format, and `Output` renders responses. The facade handles the process streams and exit status. Introduce a CLI error module when distinct client failures need a shared representation, as in [#235](https://github.com/normenmueller/ai4X/issues/235).

**Separation of concerns.** Keep shared value types in Core, host file formats in adapters, and use-case decisions in operations. The existing `ai4x-core` package owns shared identities and digests. Each host adapter exposes a small library interface for translating ai4X data to host-specific files, such as `AI4X.Adapter.Codex` and `AI4X.Adapter.Copilot`. A library operation coordinates a complete use case. For [fresh project creation](https://github.com/normenmueller/ai4X/issues/226), the library checks the empty target and materializes the release template. Adapters render the host entries. A Haskell caller can use the same operation without a CLI parser or terminal.

At review, check that another Haskell caller can execute the operation without a terminal, and that changing a host file format is confined to its adapter when the operation contract stays the same. See the [project entry example](../../doc/system-design/project-architecture/README.md#how-the-cli-uses-the-library).

Use the first implemented use case to settle module signatures and Cabal package boundaries. Decide then whether operations or adapters warrant separate packages. Review the Cabal exports and imports to verify that each public interface exposes the capability its caller needs and keeps implementation modules private.

## Host facades

Define once in ai4X. Apply consistently across AI hosts. Specialize only where necessary. For each host, compare the selected task, role, required methods, authority, stopping conditions and result for the same work. Record any unsupported requirement and stop the affected work. Require evidence of a separate contribution when mandated. Profile access alone cannot establish one.

Use **Ports and Adapters** for generated host facades ([#161](https://github.com/normenmueller/ai4X/issues/161)). A facade is the set of discovery and entry files for one host. The [shared port](../../src/lib/project/src/AI4X/Project/Internal/Host.hs) gives each adapter the same ordered startup paths and loading guidance. Each pure adapter returns one or more files. Keep paths, host syntax and tool choices in the adapter. Keep the team, capabilities, collaboration and authority in Project Memory. For a new task here and in generated projects, `--prepare` returns the startup rules, adviser profile and routing without a handoff. Each `--task` check revalidates those inputs in order before specialist selection. For greetings in generated projects, one project-local call loads the current startup instructions in order and checks the actual role files before opening the handoff. It grants no permissions. Test the order inside the reader and the [observed host behavior](../../doc/system-design/project-architecture/README.md#designing-for-mistakes) separately. A correct answer alone cannot prove that the required checks ran.

For [delegation](../coordination/collaboration.md), validate the current entry and shared startup sources on each request. Require a direct contributor without onward delegation. Supply verified assignment results to a receiver that cannot read the project. Verify the actual payload and refusal of a disallowed start on both this checkout and the generated project.

Register adapters at build time. Some hosts may need several files, which the former single-file interface could not express. Runtime plugin loading adds an installation and trust boundary without a current use case. Check [path ownership, collisions and deterministic assembly](../../src/lib/project/tst/TemplateTest.hs), verify the [generated project](../../utl/repository/tst/verify-spawn.py), then test the same behavior on each host under the [Cold Start verification rule](../governance/cold-start-verification.md). Entry files may differ. The [operating model](need-to-capability.md#changing-hosts) must survive a host change under human control. For [shared acceptance](https://github.com/normenmueller/ai4X/issues/106), record evidence independently for each supported host and version. Keep acceptance open while any host lacks evidence.

## Repository tooling and product semantics

Use Python for the repository worktree verifier and its Git regression tests because this reuses the delivery tooling under `utl/repository/`. The host or its operating-system sandbox must enforce any promised write restriction. A successful checkout check alone supplies evidence about that checkout. For product graphs and loops, follow the [Dhall and Haskell boundary](need-to-capability.md#formal-boundary). [Worktree decision in #231](https://github.com/normenmueller/ai4X/issues/231)

## Historical role evidence

The reviewer retains a [pre-squash critical peer contract](https://github.com/normenmueller/ai4X/blob/218a5bfa405c22f4696da8bf8d140e64d6107dfd/src/resources/corpus/capabilities/foundation/critical-peer-discipline.md). Its retained project revision proves the installed pair. The Corpus path identifies the corresponding capability.
