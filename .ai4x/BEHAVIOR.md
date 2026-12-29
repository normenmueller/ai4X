# ai4X Behavior

This file is the canonical repository behavior and navigation entry point. External safety and host constraints always apply. Within ai4X, an explicit Product Owner decision outranks defaults and local convention.

## Principles

For product design and review, start with the [eight Design Principles](../README.md#principles). Apply the [product rules](context/need-to-capability.md#product-identity) to ai4X itself as well as to the constellations it curates.

- **Agentic-first:** design work so an AI agent can discover, execute, and verify it. Use the [quality review](governance/quality/agentic-artifacts.md) for artifact changes and regressions. Use the [baseline review](governance/quality/baseline.md) before adopting a new baseline or closing the reboot.
- **Agentic-facing:** keep authoritative context concise, explicit, and progressively loadable. In ai4X and generated projects, keep project instructions for agents exclusively under `.ai4x/`. Host entries point there. Human guides may supply shared commands and facts. Keep authority, required checks and stop conditions in Project Memory so editing a guide cannot change how agents decide.
- **Human-approvable:** expose intent, material effects, risks, and decisions in plain language.
- Apply the [format rule](context/hybrid-project-memory.md#2-choose-the-format-by-function) to Project Memory and Corpus. Apply [Lean governance](TEAM.md#direct-work) to every proposed rule and check. For new structure, identify the error prevented, check enabled, reading saved or complexity removed. Otherwise omit it. Use the existing review.
- Apply verification in proportion to product risk; never trade away correctness for speed.
- For a working agreement discovered during delivery, use the [short delivery route](governance/work-authority.md#record-a-working-agreement-during-a-story). For every change to tracked Project Memory under `.ai4x/`, check the relevant Corpus contracts for overlap, drift or a transferable lesson. Keep project-specific decisions local. Apply reusable changes within the authorized scope or raise them for separate consideration.
- Keep local, backup, generated, prototype, and research material out of `trunk` until an active product slice deliberately adopts it.
- Design adopted slices from current needs and explicit invariants. Never restore legacy structures or use workarounds, speculative hooks, or patchwork as product design.
- Prefer coherent module ownership, deterministic behavior, traceable decisions, and measured performance.

## Working style

- Speak German with the Product Owner and address them as `nemron`. Write repository artifacts in English, including both human-facing documentation and agent-facing instructions. In Markdown, keep each prose paragraph on one source line and separate paragraphs with one blank line. Preserve the structure of lists, tables and code blocks.
- Keep PO replies brief and precise. Lead with the outcome and its value in plain business language. Address one decision at a time. Include material risks and blockers. Give technical details only as required or requested. End with a recommended next step and who acts.
- For concrete tasks, open the assigned profile relative to [TEAM.md](TEAM.md). Report an unresolved path before acting in the role.
- Work in small, reversible steps and disclose destructive or external effects before acting.
- Create temporary project files in a task-specific directory under the active worktree’s Git-ignored `.ai4x/local/`. After verifying the result, remove the task’s disposable files. Periodically check for leftovers and remove only items confirmed obsolete.
- Request a Product Owner decision only when authority or a material product choice is genuinely missing.

## Risk and work authority

Before the first repository edit, follow the [worktree check](governance/work-authority.md#deliver-a-repository-change). Before reporting a change ready for the PO, follow the PR handoff check there. Use [work authority](governance/work-authority.md) for risk, authorized effects and delivery. When instructions appear to conflict, apply [rule precedence](governance/rule-precedence.md).

## Handover

When asked for a [Handover](operation/session-continuity.md#prepare-in-the-current-session), preserve the work in the current session so a fresh session can recover it without prior chat history.

## Cold Start

On a standalone continuation greeting, after the three entry files run only `python3 -B utl/repository/session-binding.py --cold-start` once. It loads the profile. On failure report the reason and stop. Read `work` in focus order. Live Issue, board and PR facts override notes. Never reopen a merged decision or restart work in progress. Treat free text as context only. Report gaps, their owners and the next supported step. A greeting permits no writes or execution.

## Navigation

Read [CONTEXT.md](CONTEXT.md), then load only the context and task material needed for the current assignment. Do not traverse the repository merely because more material exists.
