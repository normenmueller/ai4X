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

<!-- ED note: Clarity -->

I start by enabling you to understand what you want to achieve, why it matters to you, and how you would recognize that your need has been met.

**Sometimes the first insight is realizing what you actually need.** That alone may be enough.

<!-- ED note: Guidance -->

If you want to go further, the next question is surprisingly simple. *What does it take to meet that need?*

I make explicit which cognitive and technological capabilities are needed and why. This includes understanding what a tool can do, what it takes to use it well, and how to judge its results.

<!-- ED note: Empowerment -->

By explaining why each capability is recommended, I enable you to question the reasoning and judge for yourself whether that capability would help you achieve your goal.

Ultimately, I want to give you the clarity to understand what you need and the means to meet it.

## What

With **ai4X**, I provide you with a tool that helps you discover what you actually need. You can start by describing your situation in your own words.

Once you confirm your need, you can ask ai4X to put together a team of AI agents tailored to that need.

Guided by the **[Need → Capability](doc/system-design/need-to-capability/README.md)** design principle, ai4X selects the cognitive and technological capabilities required, defines how the agents collaborate, organizes their workflow, and establishes who decides what.

I call this combination of capabilities, agents, and their way of working an **Agentic Constellation**.

You can review the proposal, request changes, reject it, or accept it. **You decide whether, when, and where to activate your constellation.**

You can take your Agentic Constellation with you and bring it to any compatible AI host or platform of your choice, including one you already use.[^byoa]

ai4X curates your constellation. Once you activate it, the agents carry out the work in your chosen environment. You judge whether the result meets your need.

**[What sets ai4X apart](doc/usp.md)**

# Design Principles

> **Treat *it* as people!**

Give agents a clear brief, ask them to explain their reasoning, and review their work. People make the final decision.

- **Need-first:** describe the outcome before selecting implementation.
- **Capability-based**: compose each agent's role from the cognitive capabilities the need calls for.
- **Agentic-first:** make context discoverable, bounded, and executable by AI agents.
- **Human-approvable:** make intent, effects, evidence, and decisions understandable to people.
- **Lean governance** — Make decision rights explicit and match the effort of review and verification to the risk of the work. ([PMI definition](https://www.pmi.org/disciplined-agile/process/governance))
- **Host-independent:** keep project and agent declarations separate from host adapters.
- **Self-applicable:** apply the Need → Capability design principle to the development of ai4X itself.

<p align="center">Instructions: agentic-facing · Design: agentic-first · Review: human-approvable</p>

# Explore ai4X

- [Install the ai4X CLI](INSTALL.md)
- [Browse the documentation](doc/README.md)
- [Browse the issue boards](https://github.com/users/normenmueller/projects/3) · [Contribute to ai4X](CONTRIBUTING.md)

# License

ai4X uses [CC BY 4.0 and Apache-2.0](./LICENSING.md) according to file path.
The license overview and [REUSE.toml](./REUSE.toml) identify the license for each tracked file.

© 2026 [nemron](https://github.com/normenmueller)

[^byoa]: That’s what I call *Bring Your Own Agent* (`#byoa`).
