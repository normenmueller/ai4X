# What sets ai4X apart?

## From a human need to an Agentic Constellation

You may already know what you need, or you may discover it together with ai4X. Once you confirm your need, you can ask ai4X to propose an [Agentic Constellation](../.ai4x/context/domain-language.md#agentic-constellation) to help you meet it.

ai4X selects cognitive and technological capabilities from the [corpus](portfolio/capability/README.md) and combines them into specialized AI agents. Sometimes **one specialist** is enough. When the work calls for several, ai4X assembles an **agent team**.

The **operating model** defines how work proceeds, how agents collaborate and who makes each decision.

## Typed separation of responsibilities

When you review the proposed Agentic Constellation, you may wonder what ai4X has already checked and what still calls for your judgment.

**AI** interprets your need and explains why each candidate capability was selected or excluded. **You** decide whether to accept the proposal and, separately, whether to authorize activation.

ai4X uses strong, static typing to keep verification and approval separate. **Dhall** is a total language for declarative inputs such as workflow rules. Its well-typed expressions always finish evaluating. **Haskell** models each phase with a distinct, closed domain type. Even if a proposal passes every check, ai4X can save it as your project configuration only after you accept it. ([How verification works](../.ai4x/context/curation.md#non-negotiable-invariants) · [Dhall and Haskell](../.ai4x/context/need-to-capability.md#formal-boundary))

Haskell’s pure functions check invariants deterministically. Given the same proposal and corpus release, they produce the same evidence, including whether each candidate has exactly one decision linked to a reason.

After activation, your team’s **operating model** keeps these responsibilities separate. Agents explain their recommendations, checks show which formal rules the work satisfies, and you make the decisions reserved for you.

> [!IMPORTANT]
> **Formal correctness must never be mistaken for semantic correctness or human approval.**

## Bring Your Own Agent (`#byoa`)

With ai4X, you’re free to choose where and when you work with your team.

You can take your entire Agentic Constellation to another compatible AI host or platform. **Roles, collaboration rules, workflow and decision rights stay intact.**

From the same saved configuration, ai4X generates an activation plan for the new host. Identical inputs produce identical plans. You decide whether and when to [activate your constellation there](system-design/runtime-activation/README.md#changing-hosts).

## One example, all three benefits

<details>
<summary>Two independent assessments of a pitch</summary>

You need two independent assessments of a pitch. ai4X proposes two reviewers and a coordinator who compares their findings.

If the rules omit independence, a proposal that lets reviewers share drafts can pass every formal check. You ask for a revision so neither reviewer sees the other’s assessment before submitting their own.

After activation, the coordinator recommends pursuing the pitch based on 12 free trials. A check confirms that both assessments arrived before the comparison. You still need to know how many trial users became paying customers.

For the next pitch, you activate the accepted constellation on another compatible host.

Your reviewers still work independently. The coordinator still waits for both assessments. And you still decide whether to pursue the pitch.

[Explore the pitch review](system-design/need-to-capability/README.md#from-a-confirmed-need-to-a-proposal)

</details>
