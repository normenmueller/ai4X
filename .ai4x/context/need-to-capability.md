# Need-to-Capability Context

This file owns the accepted functional architecture behind the ai4X Need-to-Capability journey. It is a design target, not implementation authority. The owning Issue and live project state govern when any slice may be built.

## Product identity

ai4X is a human-led Need-to-Capability system for **Agentic Cognition Engineering (ACE)**. Apply these distinctions when describing, designing or reviewing the journey.

**Recognizing one’s own need can be the first insight.** During [need elicitation](../../src/res/corpus/cognition/capability/analysis/requirement/need-elicitation.md), help the person articulate the outcome, why it matters and how they would recognize success. Reflect their understanding and invite correction. If clarity is all they seek, stop there. A request for a tool or team can be a starting hypothesis. Confirmation of a need alone does not authorize curation or activation.

- **Need → Capability** is the design principle. Derive the work from the confirmed need. For each candidate, explain the choice or exclusion in terms of that work. When proposing a tool, identify the cognitive capabilities needed to use it and judge its results.
- **Need → Agentic Constellation** is the product promise. When a proposal is requested, [curate](../../src/res/corpus/cognition/capability/organization/curation/agent-team-curation.md) the capabilities, agent team and operating model for that need. Explain how collaboration, workflow and decision rights serve it. Keep acceptance and explicit human authorization to activate separate.
- **Insight Chain** (data → information → knowledge → insight) is an [application example](../../doc/system-design/need-to-capability/README.md#an-example-of-the-insight-chain). A need can arise at any step. Never require this sequence as a condition for scouting or curation.

To check the distinction, ask whether the person could stop after clarifying the need. For a proposal, trace a capability and a working arrangement back to the need. For example, independent assessments require reviewers to form their judgments before seeing one another’s conclusions. The capability list alone cannot establish independence.

```text
ai4X Portfolio
  -> governed reusable solution space

Need-to-Capability journey
  -> AgenticConstellation<Curated>
       selected cognitive Capabilities
       + Cognitive Agent Team
       + Operating Model
          Collaboration Model
          Work Management Model
          Governance Model
  -> explicit activation under human authority
```

The Portfolio may contain cognitive Capabilities, deterministic Governance controls, Collaboration and Work Management Models, operational tools, Assurance Packs, integrations, and adapters. Portfolio membership does not imply project fitness, selection, composition, or activation.

## Core differentiators

This section owns the two core USPs of ai4X. Use this order for the [public explanation](../../doc/usp.md) and other product descriptions. Keep the [design principle and application example](#product-identity) distinct from these claims.

1. **Human Need → complete Agentic Constellation.** Show how the confirmed need shapes the selected cognitive capabilities, the Cognitive Agent Team and the Operating Model for collaboration, work management and governance. A list of agents or tools leaves their working arrangements unexplained. Surface any uncovered work or blocking gap.
2. **Typed separation of responsibilities.** Apply the [formal boundary](#formal-boundary). AI authors the interpretation and rationale. Dhall supplies typed declarations. Haskell enforces closed values, phase distinctions and invariants. Deterministic processing produces evidence and projections. Humans confirm the need, decide on the proposal and separately authorize activation.

Treat phase-indexed states, the exact Corpus release, complete candidate decisions, separate rationale and evidence, and explicit activation as supporting mechanisms. Use the [curation invariants](curation.md#non-negotiable-invariants) for their precise scope. Dhall and Haskell make the second claim concrete.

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

## Command architecture

```text
ai4x project adopt|create
  -> ai4x scout
       WHY + WHAT
       ProjectIntent<Validated> + required Cognitive Jobs
       need-fit Capability candidates; no selection or composition
  -> ai4x curate
       WHO + HOW
       complete candidate decisions + authored rationale
       selected cognitive Capabilities + Cognitive Agent Team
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

- Human Authority confirms the Need, reviews Curation, accepts or requests
  focused revision, and authorizes activation.
- AI Host + ai4X Cognition elicits WHY and WHAT, authors Project Intent, scouts
  Candidates, curates the Draft Constellation and rationale, and explains the
  verified Proposal.
- ai4X Library / CLI validates closed Intent values, verifies Curation, persists
  accepted project configuration, and projects explicit activation plans.
- Versioned Artifacts own exact phase-indexed values and deterministic evidence.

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
- Keep the poster free of a separate USP box. Keep the ACE statement as the value
  proposition, give the Dhall/Haskell boundary restrained typographic emphasis
  as the formal core, and let the ownership lanes and Constellation tree show
  the remaining product differentiation.
- Preserve the accepted layout and spacing; render and inspect every approved
  point, but commit coherent groups rather than individual micro-edits.

The tracked diagram source, when present on the owning #103 branch, is the lean visual projection of these owners. It must not become a second semantic type authority.
