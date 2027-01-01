# Evaluate a design

Draft for review.

Use when a change affects responsibilities, domain invariants or integration contracts. Identify the affected contexts, their owners, the data crossing each boundary and the invariants at risk. When several values must satisfy a domain rule together, state the rule and show how each change that affects those values preserves it. Check dependencies against the consuming project’s declared dependency boundaries.

Use the owning issue as the source of the goal, constraints and observable acceptance criteria. When it supplies these inputs, proceed directly. If missing information could change the design choice, name the specific gap and keep the recommendation provisional until it is resolved.

When multiple hosts implement one operating model, define role selection, workflow, decision rights and failure conditions once. Where order matters, enforce prerequisites inside the shared operation even when called directly. Check that order separately from whether the host invoked the operation and used the result. Keep only necessary discovery, invocation and format differences in adapters. Exercise the same assignment, a nearby alternative and a missing prerequisite on each host. Compare the work performed and the evidence of required checks. Report an unmet requirement and stop the affected action. Where the system also serves its builders, repeat the checks on their own working configuration. For required independent review, verify that the reviewer took no part in producing the work. Trace the findings to the exact revision and original criteria. Loading a role or starting a second agent alone supplies no review evidence.

Separate a blocked step from a specialist contribution. After startup, allow a report without a role check only if the step is already mandatory and current evidence rules out every permitted way to perform it. Report the reason and leave the affected result open. Require a current role check before contributing or dispatching work. Test confirmed unavailability against uncertain availability and permitted direct work. Keep role failures separate from delegation failures so one cannot hide the other.

For delegated work, identify who may delegate and enforce that boundary before another agent starts. Transfer current instructions from their source. Test for omissions in the middle as well as missing or stale input. Verify the receiver’s actual tools, inputs and return path. Check both the assignment and the returned work against the original request. Even a faithful transfer can carry a changed requirement. Record which guarantees depend on host settings, failure modes or model behavior.

When a design affects existing commands or configuration settings, preserve their observable behavior and the meaning of existing values. For each intended change in behavior or meaning, identify who is affected and describe how they can migrate.

Compare at least two designs. For each, describe how to verify its invariants, coupling, affected callers and migration cost. Challenge the leading option with a concrete counterexample. State the assumptions, rejected option, recommendation, trade-offs and remaining risks. Keep the recommendation provisional while an open question could change the choice. Name that question. Finish the design once you can show how the chosen option can meet each acceptance criterion, how its invariants can be verified, and why you chose it over the rejected alternative.

Record each significant architecture decision and its rationale where the decision is owned, for example in the relevant issue. Use a dedicated document when the scope warrants it and link it from the decision record.
