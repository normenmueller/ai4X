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

With **ai4X**, I provide you with a tool that helps you discover what you actually need. You can start by describing your situation [in your own words](doc/system-design/need-to-capability/user-journey.md).

Once you confirm your need, you can ask ai4X to propose a specialist AI agent or a team of agents to meet it.

Guided by the **[Need → Capability](doc/system-design/need-to-capability/README.md)** design principle, ai4X combines the cognitive and technological capabilities each role requires. It defines how the work proceeds, how agents collaborate and who decides what.

I call this combination of capabilities, agents, and their way of working an [**Agentic Constellation**](.ai4x/context/domain-language.md#agentic-constellation).

You can review the proposed Agentic Constellation, request changes, reject it, or accept it. **You decide whether, when, and where to activate your constellation.**

You can take your Agentic Constellation with you and bring it to any compatible AI host or platform of your choice[^byoa], including one you already use.

Once you activate your constellation, the agents get to work in your chosen environment. You judge whether the result meets your need.

# Benefits

- **[Get clear on what you really need.](doc/usp.md#from-a-human-need-to-an-agentic-constellation)** ai4X helps you articulate *what* you want to achieve before deciding *how* to achieve it. At your request, ai4X selects a specialist or assembles a team with the right expertise.
- **[Make informed decisions.](doc/usp.md#typed-separation-of-responsibilities)** Whether you’re reviewing the proposed team or working with it, understand the reasoning behind each recommendation, what has been verified and where your judgment matters.
- **[Take your team with you.](doc/usp.md#bring-your-own-agent-byoa)** Change where you work without having to redefine who does what, how you work together or who makes the decisions.

# Principles

> **Treat *it* as people!**

Whether you call it an AI agent or an assistant, I treat it as I would a colleague. And I’ve yet to meet a colleague who never makes mistakes.

*Handle it!*

These eight Design Principles are my way of doing just that in ai4X.

- **Need-first** — Help people discover what they need and how they’ll recognize success before choosing a solution.
- **Capability-based** — Select cognitive and technological capabilities from the corpus to meet the confirmed need, then combine them in one specialist or a team.
- **Agentic-first** — Make context discoverable, bounded, and executable by AI agents.
- **Human-approvable** — Explain the reasons, evidence and risks so people can challenge recommendations, request changes and decide for themselves.
- **Typed separation of responsibilities** — Keep AI judgment, formal verification and human authority distinct throughout curation and project work.
- **Lean governance**[^pmi][^lean-governance] — Make decision rights and responsibilities explicit and match review and verification to the risk of the work.
- **Host-independent** — Reproduce the team’s roles, collaboration rules, workflow and decision rights on any compatible host.
- **Self-applicable** — Apply the Need → Capability design principle to the development of ai4X itself. We use ai4X to build and improve ai4X—in the true spirit of “Eat Your Own Dog Food” (`#eyodf`).

<p align="center">Instructions: agentic-facing · Design: agentic-first · Review: human-approvable</p>

# Explore

- [Install the ai4X CLI](INSTALL.md)
- [Browse the documentation](doc/README.md)
- [Browse the issue boards](https://github.com/users/normenmueller/projects/3) · [Contribute to ai4X](CONTRIBUTING.md)

# License

ai4X uses [CC BY 4.0 and Apache-2.0](./LICENSING.md) according to file path.
The license overview and [REUSE.toml](./REUSE.toml) identify the license for each tracked file.

© 2026 [nemron](https://github.com/normenmueller)

[^byoa]: That’s what I call *Bring Your Own Agent* (`#byoa`).

[^pmi]: [PMI definition](https://www.pmi.org/disciplined-agile/process/governance)
[^lean-governance]: For me, lean governance means minimizing the effort spent on verification while maximizing the reliability of decisions.
