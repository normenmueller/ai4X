# Delivery

Agree on the intended result, constraints and how to verify it. Check [decision rights](../governance/work-authority.md) and follow [team routing](../TEAM.md). Plan a small reversible change. Keep the decision and its rationale with the guidance it affects.

For changed behavior, reproduce the problem or observe the new test fail for the intended reason. Implement the change, then run the test and relevant regression checks. Verify invalid input, failure recovery and affected public contracts. Update guidance alongside behavior. If a check cannot run, identify the gap and the risk.

Arrange independent review when required by [the team rules](../TEAM.md). Correct material findings and recheck the affected revision. Give the decision owner the result, evidence, contributors, open risks and next decision.
