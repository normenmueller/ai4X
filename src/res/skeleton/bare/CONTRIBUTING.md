# Working together

Agree on the intended result, constraints and how to verify it. Check [decision rights](GOVERNANCE.md) and follow [team routing](.ai4x/TEAM.md). Plan a small reversible change. Keep the decision and its rationale with the guidance it affects.

For changed behavior, reproduce the problem or observe the new test fail for the intended reason. Implement the change, then run the test and relevant regression checks. Verify invalid input, failure recovery and affected public contracts. Update guidance alongside behavior. If a check cannot run, identify the gap and the risk.

Arrange independent review when required by [the team rules](.ai4x/TEAM.md). Correct material findings and recheck the affected revision. Give the decision owner the result, evidence, contributors, open risks and next decision.

For transfer, ask Gertrud for a [handoff](.ai4x/BEHAVIOR.md#local-handoff). Review it, then stage and commit the files you want to share. Test recovery in a clean copy by greeting Gertrud without prior conversation.

## Refinement

Describe the need, beneficiary, outcome and exclusions. Break a larger goal (Epic) into independently verifiable changes (Stories). Name the assumption most likely to change the decision and compare alternatives. Record acceptance criteria and examples in the project's chosen workspace. The PO decides scope and priorities. Refinement alone grants no permission to implement.

## Agent-facing changes

For changed behavior, routing, capabilities, provenance or authority, require a fresh reviewer who did not author the change. Have AI strategy prepare a representative case and a contrasting case. Exercise the affected and neighboring routes with only the intended context. Check which instruction an agent finds, what it selects, how it acts and whether it stops at the right boundary. Compare the observed actions with the expected outcome, including how a human can review the result. Record the revision, evidence and unresolved risks.
