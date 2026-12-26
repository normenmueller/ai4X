# Need to Capability

## What do you actually need?

Suppose you ask for a team to review a set of pitches. What decision would that review help you make? You might realize that you need to decide which pitches deserve a second look and explain your choices against the same criteria.

**Recognizing your own need can be the first insight.** You may find that agreeing on the criteria is enough to continue on your own. You can stop here.

## Who does what?

**Together, you and ai4X discover what you need. At your request, ai4X curates a constellation to meet it. You decide.**

You don’t need to be an expert in curation. You can start with a problem, even if you have no idea which agents, tools or workflow would help.

| Stage | You | ai4X |
| --- | --- | --- |
| Scouting | Describe your situation. Refine the need with ai4X and confirm it when it captures what you want to achieve. | Asks what matters and how you’ll recognize success. Reflects your answers back so you can correct or refine them. |
| Curation | Ask for a proposal. You can request changes, reject it or accept it. | Curates an Agentic Constellation for your confirmed need. It explains the choices, identifies gaps and revises the proposal on request. |
| Activation | Decide whether, when and where to activate the constellation. | Prepares the accepted constellation for that environment and applies the plan only with your authorization. |

Accepting a proposal leaves the team inactive. After activation, the agents carry out the work in your chosen [agent host](../runtime-activation/README.md). Here, curation gives you a team ready to review the pitches. The team then produces the assessments you use to decide which pitches deserve a second look.

## From a confirmed need to a proposal

**Need → Capability** is the design principle. To compare claims across pitches, a reviewer needs to find the evidence behind each claim and judge whether the figures are comparable.

ai4X considers cognitive and technological capabilities from the same [corpus](../../portfolio/capability/README.md). A tool can extract figures from a pitch. A reviewer needs the judgment to tell what those figures measure and whether they support the claim.

The same reviewers can work together in two different ways, depending on your need.

- **Independent assessments.** Two reviewers record their judgments before either can see the other’s assessment. A coordinator then compares the results.
- **Critical review.** One reviewer makes a recommendation. The second needs to see it to challenge its reasoning and identify missing evidence.

Both reviewers need to evaluate evidence. What changes is who sees whose work and when. This pattern of roles and handoffs is the team’s *collaboration topology*.

## Two independent assessments of a pitch

You want two independent assessments before deciding whether a pitch deserves a second look. ai4X proposes two reviewers and a coordinator. The proposed workflow lets the reviewers see each other’s drafts. If the rules omit independence, that workflow can pass every formal check. You ask for a revision so neither reviewer can see the other’s assessment before submitting their own.

You accept the revised proposal and authorize activation. The coordinator recommends a second look based on 12 free trials. A workflow check confirms that both assessments arrived before the comparison. But do those trials tell you whether people are willing to pay?

### An example of the Insight Chain

The **Insight Chain** illustrates one way to learn from a review. The steps are optional. A need can arise at any one of them.

| Step | What you learn |
| --- | --- |
| Data | Two pitches both report the number 12. |
| Information | One counts paying customers. The other counts free trials. |
| Knowledge | Your criterion is evidence of willingness to pay. Starting a free trial leaves that question open. |
| Insight | Before comparing the pitches on this criterion, ask how many of the 12 trials converted to paid subscriptions. |

### The next pitch

For the next pitch, you activate the accepted constellation on [another compatible host](../runtime-activation/README.md#changing-hosts).

Your reviewers still work independently. The coordinator still waits for both assessments. And you still decide whether to pursue the pitch.

## How to read the architecture poster

Start with the left column, **Human Authority**. Read down to follow the decisions you make in the pitch review.

1. **Scouting.** Confirm what you need. Do you want independent assessments or a critique of an existing recommendation?
2. **Curation.** Review the proposed team and workflow. If the reviewers can see each other’s work too soon, ask for a change before accepting the proposal.
3. **Spawning.** Accepting the proposal leaves the team inactive. You decide whether and when to authorize activation on the chosen host.

The constellation tree shows what the work requires. The proposal identifies the capabilities selected for each role. The library checks those selections against the exact corpus release. A separate [host check](../runtime-activation/README.md#changing-hosts) establishes whether the reviewers can use the extraction tool and keep their assessments independent.

Read across the other three columns to see what informs those decisions. The AI interprets your need and explains its choices. The ai4X library checks formal rules. Versioned records preserve the proposal and the evidence behind each check.

[![Architecture poster showing the human decisions, AI proposals, formal checks and versioned records across the three stages.](need-to-capability.png)](need-to-capability.png?raw=true)

[Open the full-size poster](need-to-capability.png?raw=true) · [TikZ source](need-to-capability.tex)

## Related material

See the [product identity and review guidance](../../../.ai4x/context/need-to-capability.md#product-identity) for how to apply these distinctions when designing or reviewing ai4X.

The [user journey](user-journey.md) starts with a request for a dashboard. Follow it through need discovery, a choice between one specialist and a team, and a decision about activation.

See [runtime activation](../runtime-activation/README.md) for how a versioned declaration lets you reproduce the agreed setup on another compatible host. The [earlier design scenario](design-scenario.md) and [research model](need-specification/README.md) explore configuration and need specification.

The [use cases](../../use-cases/README.md) follow the people who use these capabilities in their work.
