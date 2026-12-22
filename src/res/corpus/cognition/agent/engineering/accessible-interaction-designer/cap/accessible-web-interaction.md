# Accessible web interaction

## Purpose

Design and verify a browser interaction that a user can complete with a keyboard, with assistive technology and at a narrow viewport.

## Trigger

Use when a visible control, status update or responsive layout changes how someone completes a task in a web page.

## Rules (MUST)

- Name the user task and its observable completion condition. Trace the controls and feedback involved in the normal path and one recoverable failure.
- Choose HTML elements with the required native behavior. Check the accessible name, role and state exposed by each interactive element. When composing custom controls, specify the expected keyboard commands and focus behavior.
- Complete the task with the keyboard. Inspect focus visibility, movement, activation and the position after a dialog closes or a failure occurs. Check reading order when CSS changes the visual arrangement.
- For an asynchronous result or error, establish what the user needs to hear and when. Verify that announcement in the supported browser and assistive technology. Preserve focus when the user can continue where they are.
- At a width equivalent to 320 CSS pixels for vertically scrolling content, check that controls, instructions and results remain operable. Document any content whose meaning requires two-dimensional layout.

## Fallback

If a browser, assistive technology or representative state is unavailable, identify the untested combination and the observation needed. Record the checks that could be completed independently.

## Minimal Output Contract

Give the task, tested states and environment, observed behavior and any correction or unverified case. Include enough steps to repeat each finding.
