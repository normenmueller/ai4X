# Need to Capability

## What do you actually need?

Suppose you ask for a team to review a set of pitches. What decision would that review help you make? You might realize that you need to decide which pitches deserve a second look and explain your choices against the same criteria.

**Recognizing your own need can be the first insight.** You may find that agreeing on the criteria is enough to continue on your own. You can stop here.

## From a confirmed need to a proposal

**Need → Capability** is the design principle. If you confirm that need and ask for a proposal, the work determines the capabilities. To compare claims across pitches, a reviewer needs to find the evidence behind each claim and judge whether the figures are comparable. A tool can extract figures from documents. The reviewer still needs to interpret what they measure.

**Need → Agentic Constellation** is the product promise. The proposal shows how a team of agents would use those capabilities, which tools they would use, how work moves between them and which decisions remain yours. Consider two ways of reviewing the same pitches.

- **Independent assessments.** Two reviewers record their judgments before either can see the other’s assessment. A coordinator then compares the results.
- **Critical review.** One reviewer makes a recommendation. The second needs to see it to challenge its reasoning and identify missing evidence.

Both reviewers need to evaluate evidence. What changes is who sees whose work and when. This pattern of roles and handoffs is the team’s *collaboration topology*. You can question the choices and request changes. You decide which pitches to pursue.

Once you accept the proposal, you can reproduce the agreed setup across agent hosts using its versioned declaration. Activation requires a separate decision from you.

## An example of the Insight Chain

The **Insight Chain** illustrates one way to learn from a review. The steps are optional. A need can arise at any one of them.

| Step | What you learn |
| --- | --- |
| Data | Two pitches both report the number 12. |
| Information | One counts paying customers. The other counts free trials. |
| Knowledge | Your criterion is evidence of willingness to pay. Starting a free trial leaves that question open. |
| Insight | Before comparing the pitches on this criterion, ask how many of the 12 trials converted to paid subscriptions. |

Here, the need to compare like with like explains why extracting numbers alone would leave the review incomplete.

## How to read the architecture poster

Start with the left column, **Human Authority**. Read down to follow the decisions you make in the pitch review.

1. **Scouting.** Confirm what you need. Do you want independent assessments or a critique of an existing recommendation?
2. **Curation.** Review the proposed team and workflow. If the reviewers can see each other’s work too soon, ask for a change before accepting the proposal.
3. **Spawning.** Accepting the proposal leaves the team inactive. You decide whether and when to authorize activation on the chosen host.

Read across the other three columns to see how Agentic Cognition Engineering (ACE) supports those decisions. The AI interprets your need and explains its choices. The ai4X library checks formal rules. Versioned records preserve the proposal and the evidence behind each check.

[![Architecture poster showing the human decisions, AI proposals, formal checks and versioned records across the three stages.](need-to-capability.png)](need-to-capability.png?raw=true)

[Open the full-size poster](need-to-capability.png?raw=true) · [TikZ source](need-to-capability.tex)

## Related material

See the [product identity and review guidance](../../../.ai4x/context/need-to-capability.md#product-identity) for how to apply these distinctions when designing or reviewing ai4X.

The [user journey](user-journey.md) follows a user through scouting, curation and activation. It also explores direct access to an expert through `ask`. Commands and paths in the journey describe the proposed experience.

The [design scenario](design-scenario.md) asks how one project would use both VS Code with Copilot and Codex CLI. Follow the [need specification](need-specification/README.md) for the inputs to curation and [runtime activation](../runtime-activation/README.md) for the choice of host.

The [use cases](../../use-cases/README.md) follow the people who use these capabilities in their work.
