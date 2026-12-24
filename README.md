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

I believe that understanding a need is the starting point for determining which capabilities can best meet it. Making that understanding, the choice of capabilities, and the reasoning behind it explicit and accessible to others is my contribution to that common ground.

## How

I start by enabling you to understand what you want to achieve, why it matters to you, and how you would recognize that your need has been met.

**Sometimes the first insight is realizing what you actually need.** That alone may be enough.

Once you confirm what you need, I can identify the cognitive and technological capabilities to meet it. For each tool, I consider what it takes to use it well and judge its results.

If you ask for a proposal, I bring these capabilities together in an *Agentic Constellation*. I explain what each agent does, how the agents work together, and which decisions require your approval.

I document the choices and the reasons behind them so you can review and reproduce the setup. You decide whether and when to put it to work.

## What

With **ai4X**, I put the **Need → Capability** design principle into practice. You can trace every choice back to your need.

> [!IMPORTANT]
> **[What sets ai4X apart](doc/usp.md)**
>
> **Need → Agentic Constellation** is the promise. You can review the proposed team, its capabilities and tools, how the agents work together, and who decides what.
>
> **Typed separation of responsibilities.** AI proposes and explains. Dhall defines typed inputs. Haskell checks formal rules. You judge the fit, decide whether to accept the proposal, and authorize activation separately.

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

<p align="center">
  <a href="doc/system-design/need-to-capability/need-to-capability.png">
    <img src="doc/system-design/need-to-capability/need-to-capability.png" alt="ai4X Need-to-Capability functional architecture" width="760">
  </a>
</p>

<p align="center">
  <sub>Open the diagram for the full-size architecture view. Publication source: <a href="doc/system-design/need-to-capability/need-to-capability.tex">TikZ</a>.</sub>
</p>

Explore the [Need-to-Capability design](doc/system-design/need-to-capability/README.md) and the [Insight Chain example](doc/system-design/need-to-capability/README.md#an-example-of-the-insight-chain).

# Explore ai4X

- [Install the ai4X CLI](INSTALL.md)
- [Browse the documentation](doc/README.md)
- [Browse the issue boards](https://github.com/users/normenmueller/projects/3) · [Contribute to ai4X](CONTRIBUTING.md)

# License

ai4X uses [CC BY 4.0 and Apache-2.0](./LICENSING.md) according to file path.
The license overview and [REUSE.toml](./REUSE.toml) identify the license for each tracked file.

© 2026 [nemron](https://github.com/normenmueller)
