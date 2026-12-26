# Domain Language

## Needs and capabilities

- **Need:** the outcome or problem that motivates work.
- **Capability:** an ability that helps meet a Need. Extracting figures with a tool is a technological capability. Judging whether the figures support a claim is a cognitive capability.
- **Capability Corpus:** the versioned collection of cognitive and technological capabilities. A release identifies the contracts admitted for selection. Tool access on a particular host requires separate evidence.
- **Governance rule:** specifies what an agent must do under stated conditions.
  For example, a review rule may require reporting an unresolved material
  contradiction as a blocker. Once adopted, that rule applies to whoever
  performs the review, regardless of their role.
- **Capability Candidate:** an existing Capability from a released Corpus that
  Scouting has identified as potentially fit for the validated Project Intent;
  it is a reasoned proposal for Curation, not yet a selection.
- **Candidate Decisions:** the complete Curation disposition of one identified
  Candidate set. Every Candidate is selected or not selected exactly once,
  refers to one authoritative rationale entry, and contributes to explicit
  coverage of the required work or a recorded gap.
- **Portfolio:** the governed reusable solution space available for curation. It
  may include cognitive and technological capabilities; Collaboration, Work Management, and
  Governance Models; Assurance Packs and deterministic controls; operational
  tools; and integrations or adapters. Portfolio membership does not imply
  project fitness, selection, composition, or activation.

## Agentic Constellation

An **Agentic Constellation** is one specialist AI agent or an Agent Team equipped to address a confirmed Need. It includes the cognitive and technological capabilities assigned to each role and the Operating Model that guides the work. Accepting a proposal leaves the constellation inactive. Activation requires separate human authorization.

- **Agent:** a reusable composition of selected Capabilities.
- **Agent Team:** two or more AI agents working together. People may participate in the surrounding collaboration and retain their decision rights.
- **Operating Model:** the Collaboration, Work Management and Governance Models that define how work proceeds, how agents collaborate and who decides what.

## Curation

- **Curation Proposal:** a phase-indexed package. In `<Draft>`, it binds the
  validated Project Intent and identified Capability Candidates to complete
  Candidate decisions, an `AgenticConstellation<Draft>`, and authored
  rationale. In `<Reviewable>`, it contains the exact `VerifiedCuration` and a
  cognitive review explanation; the proposal itself is not approval.
- **Verified Curation:** an opaque deterministic result binding the exact
  `CurationProposal<Draft>` to its `CurationTrace` and the released Capability
  Corpus used for verification. It cannot supply semantic fitness or human
  authority.
- **Accepted Curation:** the exact `CurationProposal<Reviewable>`, its unchanged
  Constellation phase-promoted to `AgenticConstellation<Curated>`, and recorded
  human acceptance. It is no longer a proposal.

## Project work

- **Participant:** an Agent or human acting in a concrete collaboration.
- **Assignment:** bounded work with explicit context, ownership, and authority.
- **Project Memory:** the canonical, progressively loadable project context under `.ai4x/`.
- **Facade:** a thin host-specific discovery surface that points to canonical owners.
- **Evidence:** proportionate, reviewable support for a claim; never authority by itself.
