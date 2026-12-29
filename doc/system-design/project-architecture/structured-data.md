# Hybrid Project Memory and Corpus

**Each fact has one authoritative source.** A reviewer should be able to trace every summary, generated view and pinned copy to that source. Choose a format by asking what an agent or a program can do more reliably with it.

## Where to look

| Question | Where to read or edit the answer | What the reader gains |
| --- | --- | --- |
| How should an agent behave, recover from an error or exercise judgment? | Markdown instructions, role descriptions and capability contracts | Reasons, examples and exceptions stay together. |
| Which specialist, context or capability fits a task? | JSON task routes and profile selections | An agent can follow a named assignment and load just the relevant contracts. |
| Which prerequisites, conflicts or versions matter? | JSON metadata and composition manifests | A check can follow dependencies, reject cycles and verify the source revision. |
| Who may act and under which conditions? | Project JSON policy, with its rationale in Markdown | A program can identify the required actor and distinguish a personal decision from an agent action. |
| Which repository, board and provider should I consult? | Project JSON binding | A session can check its checkout and stop before consulting the wrong board. |
| Which fields and values are valid? | JSON Schema | Authors get a reproducible failure for malformed input. |
| What is the current assignment, status or approval? | GitHub Issues, Projects, pull requests and their histories | A fresh session can verify the decision at its source. |
| Does a consumer need an offline snapshot? | Generate JSON with the source and observation time only when required. | The snapshot can be discarded and rebuilt. It grants no authority. |

For a concrete decision, follow [Who moved the Story to Ready?](README.md#who-moved-the-story-to-ready). The [project policy](../../../.ai4x/governance/work-authority.json) owns the rule. GitHub owns the event. The [binding](../../../.ai4x/binding/github.json) stores a lookup route. Maintaining a second status file would leave a returning agent with two potentially different answers.

## Three layers of the Corpus

1. **Markdown carries meaning.** Read [AI use-case framing](../../../src/res/corpus/cognition/capability/analysis/requirement/ai-use-case-framing.md) to decide whether an unclear benefit calls for this method. Put conditions that change a judgment in the relevant passage. They must survive removal of comments.
2. **JSON and JSON Schema describe relationships and checkable conditions.** Its [metadata](../../../src/res/corpus/cognition/capability/analysis/requirement/ai-use-case-framing.meta.json) identifies the two immediate prerequisites. The checker follows their own prerequisites and reports a missing reference or a cycle. Keep the scope of a group of citations in `source_scope`. Keep project accounts and board identifiers in Project Memory so another project can reuse the same capability.
3. **Dhall and Haskell own formal product behavior.** Dhall supplies typed declarations. Haskell composes them, checks invariants and computes deterministic results. Derive a JSON view of a product graph from that typed source. See the [product boundary](../../../.ai4x/context/need-to-capability.md#formal-boundary).

A field earns its place when a named reader uses it. For example, a comparison with a neighboring capability helps a reader choose. Treating every neighbor as a prerequisite would load unrelated instructions. The inventory checker validates neighbor identities separately from the dependency graph.

## Migration coverage

The [baseline](https://github.com/normenmueller/ai4X/tree/65c76161e96a4f9b713c85baa1ab6150326084ec) contains 71 Project Memory and 307 Corpus Markdown files. The following groups account for each of them. Counts include revision-bound copies. The migration replaces 48 and 286 YAML inputs respectively. The resulting trees contain 69 Markdown and 69 JSON files in Project Memory, 307 Markdown and 289 JSON files in the Corpus, including ten active schemas and one proposal across both trees.

| Project Memory group under `.ai4x/` | Decision and authoritative source | Who uses it and why |
| --- | --- | --- |
| `STATE.md`, `binding/work-continuity.md` | Consolidate the stable lookup in `binding/github.json`. Move the explanation to `operation/session-continuity.md`. | The session reader checks the branch and repository before remote access. A direct assignment without an Issue uses the verified topic commit message as its historical return point. |
| Eight `agent/*/ROLE.md` files | Split selection, version and provenance into sibling `cap.compose.json` files. | The project verifier checks source pairs without parsing Markdown tables. |
| `TEAM.md`, `CONTEXT.md` | Split assignments and routes into `team.json` and `startup.json`. | Agents resolve profiles and context directly. The policy checker verifies targets and headings. |
| `governance/work-authority.md` | Split actors, risks, reserved actions and moves into the sibling JSON policy. | The checker can reject agent ownership of a reserved move. A human assesses scope and evidence. |
| `operation/session-continuity.md`, `governance/cold-start-verification.md` | Keep recovery in Markdown. The binding defines the route and `governance/cold-start-verification.json` supplies test cases. The session reader enforces the order. | One `python3 -B utl/repository/session-binding.py --cold-start` call verifies the profile and checkout before a lookup. A signal lookup stops on zero or competing matches. The reader checks active references in one batch and leaves history out of the decision. An Issue-free return stays local. |
| `governance/quality/agentic-artifacts.md` | Split dimensions into the sibling JSON matrix. | Reviewers use a common checklist and record missing evidence. Qualitative judgment remains with the reviewer. |
| `BEHAVIOR.md`, all five `context/*.md` files, `governance/rule-precedence.md`, 48 `agent/*/cap/*.md` files | Retain meaning, examples, procedures and judgment in Markdown. | Agents read the relevant instruction. The verifier checks each pinned description and its converted metadata against its source. |

| Corpus group under `src/res/corpus/` | Decision and authoritative source | Who uses it and why |
| --- | --- | --- |
| 17 profiles and 180 local capability descriptions under `cognition/agent/` | Retain role guidance, conditional methods and pinned text. Convert the 17 composition manifests and local metadata to JSON. | The composition verifier resolves both commit and inventory tree pins and checks the full prerequisite set. |
| 87 contracts and seven navigation files under `cognition/capability/` | Keep triggers, comparisons and discovery questions in Markdown. Convert paired inventory metadata to JSON. | Agents can distinguish adjacent tasks. The inventory checker verifies identities, relationships and citation fields even outside selected profiles. It compares purpose and trigger in all six indexes with each contract and the remaining four selection fields with its metadata. |
| 16 files under `governance/` | Retain contract text and reading guidance. Convert task selections and ordering edges in `index.json`. | Readers follow prerequisites first. The checker detects missing targets and cycles. |
| `assurance/` and `schema/` | No Markdown to split in either directory. Keep the placeholder. Preserve the metadata proposal and add source, manifest and index schemas. | Schema checks validate represented data. The [authoring guidance](../../../src/res/corpus/governance/capability-authoring-governance.md) distinguishes proposed requirements from adopted ones. |

## Reproduce the checks

Use a full checkout with the pinned Git objects and the [contributor setup](../../../CONTRIBUTING.md#before-changing-code). From the repository root run the following commands on the migration revision.

```sh
ruby utl/repository/audit-json-migration.rb 65c76161e96a4f9b713c85baa1ab6150326084ec
make structure-check
make verify
```

The audit compares old Git objects with the converted files. Calendar dates become ISO date strings. Known source annotations become explicit metadata. The [historical reader](../../../utl/repository/pinned-data.rb) verifies the original metadata bytes against the pinned Git object ID before comparing a migrated copy. For historical YAML it compares converted values after dropping the obsolete top-level `owner` field. For JSON it requires byte equality outside that field’s original line. Descriptions always use byte equality. A pinned copy records an earlier selection and is refreshed through its source.

The [offline checker](../../../.ai4x/utl/check_policy.py) validates local data. [Mutation tests](../../../utl/repository/tst/test-policy.py) exercise invalid inputs. A passing run provides no evidence of a particular GitHub event or of successful behavior on a hosted client. See the [design and evaluation plan](../../../.ai4x/context/hybrid-project-memory.md) for the separate experiments.
