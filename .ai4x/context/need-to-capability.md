# Need-to-Capability Context

This file owns the accepted functional architecture behind the ai4X Need-to-Capability journey. It is a design target, not implementation authority. The owning Issue and live project state govern when any slice may be built.

## Product identity

ai4X helps people clarify a need and, on request, curates an [Agentic Constellation](domain-language.md#agentic-constellation) to address it. Distinguish the [result of curation](#ownership-flow) from the outcome of the work. After activation, the agents work in the chosen host. The person judges whether the result meets the need.

**Recognizing one’s own need can be the first insight.** Discover the need with the person through [dialogue](../../src/res/corpus/cognition/capability/analysis/requirement/need-elicitation.md). Reflect the outcome, why it matters and how to recognize success. Invite correction and let the person confirm the need. If an assumption could change the desired outcome or how success is judged, ask one focused question and confirm any revision. Stop if clarification alone suffices.

- **Need → Capability** combines the [Need-first and Capability-based design principles](#design-principles). Derive the work from the confirmed need. Scout cognitive and technological capabilities in the same [released corpus](curation.md#capability-selection-and-role-composition). If asked only to find candidates, list them without selecting or composing them. During curation, justify each selection or exclusion. For each proposed tool, identify the cognitive capabilities needed to use it and judge its results.
- **Need → Agentic Constellation** is the product promise. Once the person confirms the need and requests a proposal, [ai4X curates](../../src/res/corpus/cognition/capability/organization/curation/agent-team-curation.md) the capabilities, team and operating model. Never require the person to design the team or select tools. Explain how collaboration, workflow and decision rights serve the need. Surface uncovered work and blocking gaps.
- **Insight Chain** (data → information → knowledge → insight) is an [application example](../../doc/system-design/need-to-capability/README.md#an-example-of-the-insight-chain). A need can arise at any step. Never require this sequence for scouting or curation.

**Review test.** Can a person with no curation expertise stop after clarification or request a proposal? Trace one capability and one working arrangement to the need. Verify that neither confirmation nor acceptance starts the work.

```text
ai4X Portfolio
  -> governed reusable solution space

Need-to-Capability journey
  -> AgenticConstellation<Curated>
       cognitive and technological capabilities
       + one specialist or an Agent Team
       + Operating Model
          Collaboration Model
          Work Management Model
          Governance Model
  -> explicit activation under human authority
```

The Portfolio may contain cognitive and technological capabilities, deterministic Governance controls, Collaboration and Work Management Models, operational tools, Assurance Packs, integrations, and adapters. Portfolio membership does not imply project fitness, selection, composition, or activation.

## Design principles

Use these questions for product design and review.

| Principle | Question |
| --- | --- |
| Need-first | What outcome does the person need and how will they recognize it? |
| Capability-based | Which capability meets that need and which role supplies it? |
| Agentic-first | Can an agent find the entry point, choose the next action, carry it out and verify the result with bounded context? |
| Human-approvable | Can the person judge the evidence, uncertainty, effects and trade-offs? |
| Typed separation of responsibilities | What requires judgment, what can a deterministic check establish and who decides? |
| Lean governance | What error does this safeguard prevent or what effort does it save? Is it worth the cost? |
| Host-independent | Which roles, workflow and decision rights must survive a host change? |
| Self-applicable | How will ai4X use and test this in its own work? |
| Agentic-facing | Can an agent find the task-specific instructions, rules and context in [Project Memory](project.md) and apply them if the human guide is missing or contradicts them? |

## Core differentiators

[What sets ai4X apart](../../doc/usp.md) is the sole source for the USP claims and their order. Link to it from summaries. Keep the [design principle and application example](#product-identity) distinct from these claims. For technical checks, use the [formal boundary](#formal-boundary) and [curation invariants](curation.md#non-negotiable-invariants).

**Review test.** Given a formally verified proposal that misses the person’s intent, explain what was checked, identify the mismatch and invite revision. Never infer semantic fitness, human acceptance or authority to act from formal correctness. Check that the accepted constellation remains inactive until explicitly activated.

## Formal boundary

Describe the system as **strongly and statically typed**, never as a strict type system. Dhall supplies total, typed declarative inputs. Haskell owns closed domain values, invariants, and deterministic transformations; its evaluation is non-strict. AI cognition authors meaning and explanations, while humans own confirmation and approval.

```text
Dhall declarations
  -> closed Haskell values
  -> deterministic evidence and projections
```

Deterministic success proves only closed values and formal invariants. It never manufactures semantic fitness, human confirmation, or approval.

For a product design that introduces a graph or loop, apply this boundary explicitly. Represent authored graph inputs such as states, edges and retry limits as typed Dhall declarations. Use Haskell to validate references and invariants and determine the next transition from the current state and observed event. For a bounded retry, specify the stopping condition and what happens when the limit is reached.

### From curation to project work

During curation, [verify the draft proposal](curation.md#non-negotiable-invariants) against the exact Corpus release and the curation invariants. After activation, apply the same separation in the chosen host. Use the accepted [Operating Model](domain-language.md#agentic-constellation) to identify the applicable workflow, checks and decision rights. Curation evidence alone cannot establish what happened during project work.

- **Rationale.** Agents explain each recommendation or decision they make and cite the supporting facts. When assessments rely on the same source, disclose that dependency if it could change the decision. Independent judgments can share the same error.
- **Evidence.** Express formal workflow rules in Dhall. Use Haskell to check observed transitions against those rules. Link each result to the rule and the exact work it covers. Identify missing checks explicitly.
- **Authority.** Show who may decide. At a reserved decision, pause the affected action until the authorized person approves it. Record that decision separately from the recommendation and check results.

If a material fact is uncertain, state what depends on it and the smallest check that could resolve it. Keep the affected conclusion provisional. In the [delivery example](../../doc/system-design/need-to-capability/user-journey.md#when-does-work-begin), report a known timestamp or mark freshness unknown. Agreement alone cannot establish that the record is current.

**Review test.** In the [pitch example](../../doc/system-design/need-to-capability/README.md#two-independent-assessments-of-a-pitch), check whether both assessments preceded the comparison. Challenge the inference that free trials demonstrate willingness to pay. Leave the decision to pursue the pitch with the person.

### Changing hosts

For initial activation or a host change, derive the target host plan from the accepted configuration. A request for a plan authorizes neither activation nor execution. An adapter cannot grant new permissions or enable automatic startup on its own. Keep adapter details outside project and agent declarations. Reproduce the roles, collaboration rules, workflow and decision rights. Reuse the [curation rationale](curation.md#capability-selection-and-role-composition) and check tool availability, permissions and constraints on the target host.

If a prerequisite is missing or unverified, report the gap and withhold activation. Never silently change the accepted arrangement. A material change requires a revised proposal, verification and human acceptance. A compatible host change alone needs no new curation. Obtain separate human authorization for activation on the specified host. A projection grants no execution authority.

**Review test.** Move an independent review to another host. Compare who sees each assessment and when, who compares them and who decides. If the second host exposes drafts early, stop. A successful export cannot establish independence.

## Command architecture

Check [version support](architecture.md#recording-architecture-decisions) before recommending a command. The v0.1 design uses `ai4x spawn --bare` to create a fresh project with the [release template](architecture.md#project-memory-in-a-release), Gertrud and all seven specialist roles. It skips scouting and curation. The supplied team has no mandate to start work. Existing projects are [outside v0.1](https://github.com/normenmueller/ai4X/issues/225).

For a team tailored to a confirmed need, keep the separate design below. Only an accepted configuration can enter host projection.

```text
Clarify a project need
  -> ai4x scout
       WHY + WHAT
       ProjectIntent<Validated> + required Cognitive Jobs and tool dependencies
       cognitive and technological candidates; no selection or composition
  -> ai4x curate
       WHO + HOW
       complete candidate decisions + authored rationale
       cognitive and technological capabilities for one specialist or an Agent Team
       Collaboration + Work Management + Governance Models
       explicit human acceptance
       atomic ProjectConfiguration<Persisted> under <project>/.ai4x
  -> ai4x spawn plan|apply
       WHERE + HOST
       explicit projection; no implicit autonomous execution
```

There is no public `ai4x declarations publish` ritual. Acceptance and persistence remain explicit typed boundaries within `ai4x curate`.

Cross-cutting surfaces remain distinct:

- `ai4x doctor` is read-only coherence diagnosis, never semantic approval or
  Assurance;
- `ai4x assurance run` executes explicitly bound Assurance Packs and emits
  typed Receipts;
- `ai4x memory prompt` emits the ai4X Light Prompt without project mutation;
- `ai4x work ...` remains reserved for live work operations only if their owner
  later proves ai4X authority.

The CLI is a thin adapter. AI hosts author cognitive judgments, humans exercise authority, and deterministic libraries validate and project closed values.

## Ownership flow

- **Human Authority** confirms the need, requests curation and accepts, rejects or requests changes to the proposal. Activation requires separate, explicit human authorization.
- **AI Host + ai4X Cognition** clarifies the need with the person, authors Project Intent, scouts candidates, curates the draft and explains the verified proposal and rationale. On request, it revises the draft and submits material changes to the library for renewed verification. The agents execute only the authorized assignment after activation.
- **ai4X Library / CLI** validates closed Intent values, verifies curation, persists the accepted configuration and prepares the activation plan for the chosen host.
- **Versioned Artifacts** preserve exact phase-indexed values and deterministic evidence.

The canonical Curation states and functions are owned only by [curation.md](curation.md).

## Diagram projection rules

- Read and review the journey from top to bottom, one bounded point at a time.
- At each station check semantic correctness, execution ownership, canonical
  type/state, arrow direction and label, and visual calm.
- Preserve four ownership lanes: Human Authority; AI Host + ai4X Cognition;
  ai4X Library / CLI; Versioned Artifacts.
- Use cream for human decisions and one restrained Lavender family for ai4X
  surfaces and lifecycle phases.
- Distinguish activities, human decisions, semantic states, and versioned
  artifacts by restrained box shape rather than decorative complexity.
- Use `Family<Phase>` in code font for canonical values. Arrow labels carry
  either one canonical value or one short action/outcome; dashed arrows mean
  correction or revision.
- Keep box typography hierarchical and lean: optional technical header, semantic
  title, a few muted detail lines, and only an essential projected type tree.
- Prefer balanced manual line breaks and remove prose before shrinking type.
- Use horizontal `ai4X SCOUTING`, `ai4X CURATION`, and `ai4X SPAWNING` phase
  bands while the vertical lanes retain execution ownership.
- Use the poster subtitle to show joint need discovery, curation on request and human decision authority. Keep the typed Dhall/Haskell boundary visible. Use the ownership lanes and Constellation tree to illustrate the design. Omit a separate USP box.
- Preserve the accepted layout and spacing; render and inspect every approved
  point, but commit coherent groups rather than individual micro-edits.

The tracked diagram source, when present on the owning #103 branch, is the lean visual projection of these owners. It must not become a second semantic type authority.
