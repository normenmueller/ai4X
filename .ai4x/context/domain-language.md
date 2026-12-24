# Domain Language

- **Agentic Cognition Engineering (ACE):** the discipline of turning human intent into fit-for-purpose Agentic Constellations by combining cognitive and technological capabilities. Semantic judgment stays cognitive. Formal checks, evidence and projections remain deterministic.
- **Need:** the outcome or problem that motivates work.
- **Capability:** reusable knowledge or behavior that may satisfy part of a Need. A tool’s ability to extract figures from a document is technological. Judging whether the figures support a claim is cognitive.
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
  Cognitive Job coverage or a recorded gap.
- **Agent:** a reusable composition of selected Capabilities.
- **Cognitive Agent Team:** a team composed only of AI Agents. Humans may
  participate in the surrounding collaboration but are not members of the
  Cognitive Agent Team.
- **Portfolio:** the governed reusable solution space available for curation. It
  may include cognitive Capabilities; Collaboration, Work Management, and
  Governance Models; Assurance Packs and deterministic controls; operational
  tools; and integrations or adapters. Portfolio membership does not imply
  project fitness, selection, composition, or activation.
- **Agentic Constellation:** a coherent composition of selected Capabilities,
  a Cognitive Agent Team, and an Operating Model comprising Collaboration, Work
  Management, and Governance Models; it is curated for a concrete Need from
  the Portfolio and remains inert until explicitly activated.
- **Operating Model:** the Collaboration, Work Management, and Governance
  Models within an Agentic Constellation; not a synonym for ai4X or for the
  whole Constellation.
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
- **Participant:** an Agent or human acting in a concrete collaboration.
- **Assignment:** bounded work with explicit context, ownership, and authority.
- **Project Memory:** the canonical, progressively loadable project context under `.ai4x/`.
- **Facade:** a thin host-specific discovery surface that points to canonical owners.
- **Evidence:** proportionate, reviewable support for a claim; never authority by itself.
