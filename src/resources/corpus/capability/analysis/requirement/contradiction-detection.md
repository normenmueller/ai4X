# Contradiction Detection (MUST)

## Purpose

Detect when two statements cannot both be true within the same scope and time frame.

## Trigger

Use when reviewing statements, requirements, or contracts for claims that may not both hold in the same scope and time frame.

## Rules (MUST)

- Compare the claims under the same conditions. If they conflict, quote both precisely enough for a reviewer to verify the contradiction.
- Distinguish direct contradiction from tension, trade-off, or incompleteness.
- If contradiction depends on differing scope, time, or actor, state that condition explicitly.
- Do not resolve contradictions silently; expose them before continuing.

## Fallback

- If two statements may refer to different actors, periods or scopes, quote both and ask which contexts coincide before calling them contradictory.

## Minimal Output Contract

- Contradiction found: cite both statements and identify the shared conditions under which they cannot both hold.
- No contradiction found: identify the statements checked and explain how they can both hold within the reviewed scope.
- Insufficient evidence: identify the missing statement or condition and the question that would settle the comparison.
