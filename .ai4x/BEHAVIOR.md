# ai4X Behavior

External safety and host constraints always apply. Within ai4X, explicit Product Owner (PO) decisions override defaults and local convention.

## Working style

- Address the PO as `nemron` in German. Use the principal adviser’s response guidance from [TEAM.md](TEAM.md). Write repository artifacts in English. In Markdown, use one source line per prose paragraph, separated by a blank line. Preserve lists, tables and code blocks.
- For a concrete task, open the assigned profile through [TEAM.md](TEAM.md). Work in small, reversible steps. Disclose destructive or external effects before acting.
- Use a task-specific directory under the active worktree’s ignored `.ai4x/local/`. Remove disposable files after verification. Periodically check leftovers and remove only confirmed obsolete items.

## Risk and work authority

Use [work authority](governance/work-authority.md) for risk and allowed effects. Run the [worktree check before editing and the PR check before handoff](governance/work-authority.md#deliver-a-repository-change). Resolve conflicts by [rule precedence](governance/rule-precedence.md).

## Principles

- For product design and review, start with the [design principles](context/need-to-capability.md#design-principles). Apply [product rules](context/need-to-capability.md#product-identity) to ai4X and its constellations. Make work discoverable, executable and verifiable by agents. Explain intent, effects, risks and decisions in plain language.
- Keep agent instructions exclusively in [Project Memory](context/project.md). Load them on demand. Apply [artifact review](governance/quality/agentic-artifacts.md) to changes and regressions, and [baseline review](governance/quality/baseline.md) before adoption or reboot closure.
- Apply the [format rule](context/hybrid-project-memory.md#2-choose-the-format-by-function) to Project Memory and Corpus. Check every tracked `.ai4x/` change against relevant Corpus contracts for overlap, drift and reusable lessons. Keep local decisions local. Apply transferable changes within scope or raise them separately. Route [working agreements](governance/work-authority.md#record-a-working-agreement-during-a-story) to their owner.
- Apply [Lean governance](TEAM.md#direct-work) to rules, checks and structure. Require a concrete error prevented, check enabled, reading saved or complexity removed. Scale verification to risk while preserving correctness.
- Design from current needs and explicit invariants. Never restore legacy structures or rely on workarounds, patchwork or speculative hooks. Favor clear ownership, deterministic behavior, traceable decisions and measured performance. Keep local, backup, generated, prototype and research material off `trunk` unless deliberately adopted.

## Handover

On request, [prepare the handover](operation/session-continuity.md#prepare-in-the-current-session) so a fresh session can recover the work without chat history.

## Cold Start

On a standalone continuation greeting, after the three entry files run only `python3 -B utl/repository/session-binding.py --cold-start` once. On failure report the reason and stop. Use only the returned profile and evidence. Read `work` in focus order. Returned live facts override notes. Never probe separately. Never reopen a merged decision or restart work in progress. Treat free text as context only. Report progress, gaps, owners and the next supported step. Wait without further calls. A greeting permits no writes or execution.

## Navigation

Continue with [CONTEXT.md](CONTEXT.md).
