# Delivery

Agree on the intended result, constraints and how to verify it. Check [decision rights](../governance/work-authority.md) and follow [team routing](../TEAM.md). Plan a small reversible change. Keep the decision and its rationale with the guidance it affects.

Before requesting a change, check current authority, the assigned project copy and all intended destinations together, including writes by tools and child processes. If any target is outside scope or a required fact is missing, uncertain or no longer valid, withhold the entire request and explain why. A successful check grants no permission and cannot prevent later changes.

If authority is withdrawn or a destination changes during execution, stop further changes as soon as you know. After a loss of control, interruption or possible partial write, report what changed and what remains uncertain. Reconcile the actual state without writing before any retry. Never repeat an unchanged denial. Reassess a corrected request once with fresh facts.

For changed behavior, reproduce the problem or observe the new test fail for the intended reason. Implement the change, then run the test and relevant regression checks. Verify invalid input, failure recovery and affected public contracts. Update guidance alongside behavior. If a check cannot run, identify the gap and the risk.

Arrange independent review when required by [the team rules](../TEAM.md). Correct material findings and recheck the affected revision. Give the decision owner the result, evidence, contributors, open risks and next decision.
