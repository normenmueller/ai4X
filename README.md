<p align="center">
  <img src="acc/brand/ai4x-logo.jpg" alt="ai4X" width="260">
</p>

<p align="center">
  <em>From human intent to fit-for-purpose Agentic Constellations.</em>
</p>

<p align="center">
  <a href="https://github.com/normenmueller/ai4X/actions/workflows/verify.yml"><img src="https://github.com/normenmueller/ai4X/actions/workflows/verify.yml/badge.svg" alt="verify"></a>
</p>

# Purpose

## Why

I believe in having an honest good time together ([`#hgtt`](https://github.com/normenmueller/normenmueller/blob/trunk/hgtt.md)). For me, that starts with sharing what we know, what motivates us, and what we expect from one another.

Sharing our knowledge and insights creates common ground for mutual understanding and honesty.

The more we understand what shapes each other’s perspectives, motivations, and expectations, the easier it becomes to appreciate why we think, decide, and act the way we do, even when we disagree.

Shared knowledge alone cannot guarantee honesty. It does, however, create an essential foundation for honesty to become a natural part of how we relate to one another.

And that, for me, is what makes the time we spend together a genuinely good time.

## How

The needs along the insight chain are diverse: putting data into context, deriving reliable information from it, connecting information into knowledge, and turning knowledge into insight.

Different situations require different capabilities.

For that, I provide an operating frame in which cognitive capabilities can be curated consistently and fit for purpose, so that teams can arrive at reliable insights in a transparent and reviewable way.

## What

Such an operating frame needs clear responsibilities, binding contracts, and a robust separation between the operating framework, runtime orchestration, and cognitive capabilities.

With **ai4X**, I provide a *reproducible operating model for agentic AI development and operations*. ai4X deliberately separates the operating framework, runtime orchestration, behavior curation, and the source-of-truth layers for cognitive capabilities. The result is reproducible, reviewable, and team-scalable AI workflows instead of isolated, hard-to-control one-off solutions.

> [!IMPORTANT]
> **ai4X** is a fit-for-purpose, consistent curation of cognitive capabilities for insight generation.

To put those capabilities to work, people decide what each agent will do.

# Design Principles

> **Treat *it* as people!**

Give agents a clear brief, ask them to explain their reasoning, and review their work. People make the final decision.

- **Need-first:** describe the outcome before selecting implementation.
- **Capability-based**: compose each agent's role from the cognitive capabilities the need calls for.
- **Agentic-first:** make context discoverable, bounded, and executable by AI agents.
- **Human-approvable:** make intent, effects, evidence, and decisions understandable to people.
- **Lean governance** — Make decision rights explicit and match the effort of review and verification to the risk of the work. ([PMI definition](https://www.pmi.org/disciplined-agile/process/governance))
- **Host-independent:** keep project and agent declarations separate from host adapters.
- **Self-applicable:** evolve ai4X using the same Need-to-Capability discipline it provides.

<p align="center">Instructions: agentic-facing · Design: agentic-first · Review: human-approvable</p>

# From Need to Capability

Your need is at the heart of ai4X. Through conversation, you clarify what you want to achieve, why it matters and what success would look like. The *how* comes later — with the right agents for the job! Once you confirm that need, ai4X curates the cognitive capabilities to meet it and proposes an **Agentic Constellation**. You can then see what each agent would do, how they would work together and where they would need your approval. You decide when to put that plan into action.

<p align="center">
  <a href="doc/system-design/need-to-capability/need-to-capability.png">
    <img src="doc/system-design/need-to-capability/need-to-capability.png" alt="ai4X Need-to-Capability functional architecture" width="760">
  </a>
</p>

<p align="center">
  <sub>Open the diagram for the full-size architecture view. Publication source: <a href="doc/system-design/need-to-capability/need-to-capability.tex">TikZ</a>.</sub>
</p>

The [Need-to-Capability design](doc/system-design/need-to-capability/README.md) explains how scouting, curation and activation fit together in agentic cognition engineering (ACE).

# Explore ai4X

- [Install the ai4X CLI](INSTALL.md)
- [Browse the documentation](doc/README.md)
- [Browse the issue boards](https://github.com/users/normenmueller/projects/3) · [Contribute to ai4X](CONTRIBUTING.md)

# License

ai4X uses [CC BY 4.0 and Apache-2.0](./LICENSING.md) according to file path.
The license overview and [REUSE.toml](./REUSE.toml) identify the license for each tracked file.

© 2026 [nemron](https://github.com/normenmueller)
