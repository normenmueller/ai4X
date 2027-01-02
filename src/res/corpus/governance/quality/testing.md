# Test observable behavior

Draft for review.

Select the requested outcome. Clarifying a requirement belongs to Requirements even if the request mentions future tests. For requested tests, map every acceptance criterion to a case, input, expected observation and failure condition. Define the order of checks. Include a falsification attempt, invalid input and relevant failure paths. For new behavior, demonstrate that the test fails for the expected reason before implementing the smallest change that makes it pass. For a defect, preserve a regression check.

When an artifact has a specified maximum size, identify the measured content and unit. Test the largest allowed size and one unit over it. Record the limit, observed size and outcome for each case. Verify that overflow follows the specified behavior and that required evidence is never silently discarded.

When comparing transitions, apply the same input to the same initial state for each alternative. Check the exact resulting state, including absent values and the count per key where relevant. For an allowed transition, assert that the expected target state is reached. For a disallowed transition, assert both that the transition is rejected and that the state remains unchanged.

Name tests by behavior. Keep pure domain tests isolated and exercise effects with targeted integration checks. Record commands, results, untested edges and residual risk. Block completion if a criterion lacks evidence or a required gate cannot be verified.
