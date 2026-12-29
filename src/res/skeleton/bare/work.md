# Project work

## Authority

Identify the people who may decide priorities, approve changes and accept results for this project. Record the scope of any delegation before relying on it. The Product Owner (PO) is the human responsible for product decisions. This template assigns no person, account or permission.

A request for advice permits analysis. For a change, confirm the requester has authority over the outcome and effects. Work within the explicit request. If authority, scope or an important product choice is unclear, stop that part, explain the consequence and ask the decision owner. A recommendation, handoff, check result or technical permission cannot grant approval.

Obtain explicit approval for each destructive or external effect, governance or permission change, merge, publication or release. Explain the target, effect, risks and recovery options before acting. Respect host restrictions, preserve unrelated work and keep secrets out of Project Memory. The user manages Git configuration, staging, commits and remotes.

Only an explicit project decision can select a work system. Adding a Git remote does not select one. The team creates no provider resources by default.

## Delivery

Agree on the intended result, constraints and how to verify it. Check [decision rights](work.md#authority) and follow [team routing](TEAM.md). Plan a small reversible change. Keep the decision and its rationale with the guidance it affects.

For changed behavior, reproduce the problem or observe the new test fail for the intended reason. Implement the change, then run the test and relevant regression checks. Verify invalid input, failure recovery and affected public contracts. Update guidance alongside behavior. If a check cannot run, identify the gap and the risk.

Arrange independent review when required by [the team rules](TEAM.md). Correct material findings and recheck the affected revision. Give the decision owner the result, evidence, contributors, open risks and next decision.

## Refinement

Describe the need, beneficiary, outcome and exclusions. Break a larger goal (Epic) into independently verifiable changes (Stories). Name the assumption most likely to change the decision and compare alternatives. Record acceptance criteria and examples in the project's chosen workspace. The PO decides scope and priorities. Refinement alone grants no permission to implement.

## Agent-facing changes

For changed behavior, routing, capabilities, provenance or authority, require a fresh reviewer who did not author the change. Have AI strategy prepare a representative case and a contrasting case. Exercise the affected and neighboring routes with only the intended context. Check which instruction an agent finds, what it selects, how it acts and whether it stops at the right boundary. Compare the observed actions with the expected outcome, including how a human can review the result. Record the revision, evidence and unresolved risks.
