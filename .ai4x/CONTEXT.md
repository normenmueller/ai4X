# ai4X Context

Start with [BEHAVIOR.md](BEHAVIOR.md). Then load only what the task needs:

- [context/architecture.md](context/architecture.md) for structure, authority boundaries, recording architecture decisions, [Haskell client and library boundaries](context/architecture.md#haskell-client-and-library-boundaries), host facades and repository tooling;
- [Hybrid Project Memory and Corpus](context/architecture.md#hybrid-project-memory-and-corpus) for format selection, JSON migration and evidence checks.
- [context/domain-language.md](context/domain-language.md) for core terminology;
- [operation/session-continuity.md](operation/session-continuity.md) when a
  fresh session begins with only a continuation greeting, including discovery
  of the preferred working checkout from another registered worktree;
- [STATE.md](STATE.md) for the branch-bound return pointer when it applies;
- [governance/work-authority.md](governance/work-authority.md) for risk,
  execution authority, effect bounds, identity, and gate separation;
- [CLI preview handoff](governance/work-authority.md#hand-off-a-cli-preview-for-po-testing) for every Homebrew build prepared for PO testing.
- [context/need-to-capability.md](context/need-to-capability.md) for the Need-to-Capability architecture in #103 and the formal boundary for product graphs and loops;
- [context/curation.md](context/curation.md) only for the canonical Curation
  algebra and type-state flow;
- the owning GitHub Issue for requirements and live status when the work has one;
- the affected source, tests, and nearby documentation for implementation work.

GitHub Issues and the project board own work state. Repository files must not duplicate mutable status, approval, priority, or scheduling facts.
