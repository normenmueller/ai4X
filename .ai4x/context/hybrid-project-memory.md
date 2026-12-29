# Hybrid Project Memory and Corpus

Use this decision when authoring, migrating or reviewing Project Memory and Corpus artifacts. Choose the format by the job a reader or program must do. An agent should be able to find the applicable rule, test its conditions and explain the result to a person. Keep one authoritative definition per fact. Derive other views from it.

## 1. Starting point

At [revision 7cf76e4](https://github.com/normenmueller/ai4X/tree/7cf76e4740116a2b0e16cf86209d1dd85dacba24), Project Memory contained 70 Markdown and 48 YAML files. The Corpus contained 307 Markdown and 286 YAML files. Neither tree contained JSON files. The count covers tracked files in `.ai4x/` and `src/res/corpus/`. It includes copies bound to specific revisions.

The existing split already helps. A capability's Markdown explains its purpose and trigger. Its metadata records its identity and relationships. Seventeen profile manifests select capabilities from pinned inventories. The comparison design uses JSON for role selection, startup files and transition prerequisites. A useful test is to omit the project binding, then supply a well-formed but invented one. A structural check can reject the omission. Verifying the reference requires separate evidence.

## 2. Choose the format by function

The table defines the target design. For each existing group, its current files and readers remain authoritative until the verified switch described in section 5.

| What a consumer needs | Target source or representation |
| --- | --- |
| Behavior, instructions, judgment-based exceptions and recovery | Markdown |
| Domain knowledge, reasons and decision criteria | Markdown |
| Role descriptions and the meaning of capabilities | Markdown |
| Task routing, role assignments and capability composition | JSON |
| Identities, versions, provenance, dependencies and conflicts | JSON |
| Project permissions, actor constraints and transition prerequisites | JSON |
| Repository, board and provider bindings | JSON |
| Data shapes and required fields | JSON Schema |
| Current work, priority, lifecycle decisions and status changes | Live GitHub Issues, Projects and pull requests |
| A snapshot for a specific consumer | Derived JSON with its source and observation time |

Keep purpose, judgment and recovery in Markdown. Store machine-consumed conditions and exceptions once in JSON. Enforce them in code, reusing existing readers and checks first. Keep fixed execution order in the reader unless another consumer needs it as data. Replace redundant instructions and measure the reads or steps saved. Keep provenance limits and permissions visible after parsing. Comments and disposable snapshots never own a decision. For a fresh continuation greeting, follow the [Cold Start procedure](../operation/session-continuity.md#enter-in-a-fresh-session) in order. For a direct assignment, use its own scope and owning Issue when present. Never restore an approval from a snapshot. Keep entry files small and load only the contracts required by the task.

## 3. Check a decision against the event

Apply this to [admission](../governance/work-authority.md#capture-and-admit-an-issue) and [Ready](../governance/work-authority.md#start-a-story). Build the project validator under `.ai4x/utl/` and extend it when a concrete task needs another check. Keep it read-only. Distinguish three questions.

1. **What does the rule require?** Resolve the allowed transition, actor role, manual action and required evidence from project policy. Reject unsupported moves, duplicate keys and malformed inputs.
2. **What happened?** Resolve the evidence against the provider. Match the repository, open Issue, board and item. Compare the current status with the latest applicable status event, including its actor, origin, previous stage and destination. A plausible reference can point to an invented or superseded decision.
3. **What may proceed?** Explain the observed result and identify any missing evidence. Withhold a positive result on a mismatch. If history is unavailable, incomplete or contradictory, report the uncertainty and stop the affected action. Apply the existing scope and dependency checks before acting.

A personal move supplies the PO decision. The validator supplies evidence about it. A comment, an agent changing the board and a successful schema check cannot substitute for that decision. Recheck mutable evidence immediately before acting. Enforce restrictions at the write boundary wherever possible. See the [worked example](../../doc/system-design/project-architecture/README.md#who-moved-the-story-to-ready).

## 4. Separate reusable contracts from project choices

- **Markdown** explains what a capability means, when to use it and how to recover from a failure.
- **JSON and JSON Schema** carry structured metadata, bindings and constraints. The Corpus can supply reusable shapes, role identifiers and assurance cases. Project Memory binds them to the project's people, provider and policy. Keep local account names and board IDs out of reusable contracts.
- **Dhall and Haskell** retain the [formal product boundary](need-to-capability.md#formal-boundary). Dhall supplies typed product declarations. Haskell checks invariants, composes values and computes deterministic outcomes. Derive JSON views of product graphs from their typed source. Avoid maintaining the same graph in two languages.

## 5. Standardize structured data on JSON

Prioritize the switch to JSON. Introduce a new group of structured files in JSON together with its readers, schema and repository checks. For an existing group, keep additions in the currently supported format until the group switches. Update the [resource checks](../../utl/repository/verify-foundation.sh), readers and writers alongside the files. Avoid parallel editable copies.

A common representation lets consumers share schemas, fixtures and validation logic. Conversion costs include updating readers, preserving types and proving that references to historical inventories still resolve.

Preserve meaning across the conversion. A renamed file can have different bytes even when its decoded fields agree. Validate the original against its pinned revision, then compare the converted values and selected capabilities. Preserve version history and cite the conversion evidence. Keep the [obsolete schema proposal](../../src/res/corpus/schema/capability-meta.schema.json) as historical evidence only. Changing formats cannot approve new requirements.

## 6. Verify adoption

- **Project Memory.** Check that a fresh agent reaches the correct role, rule and evidence through the normal entry. Keep human guidance and executable checks linked. [Knowledge and documentation boundaries, #248](https://github.com/normenmueller/ai4X/issues/248)
- **Corpus.** Verify that reusable capabilities, profiles, governance contracts and assurance cases work without the originating project's identities. Compare route accuracy, missed stops, false stops, context loaded and maintenance effort on identical tasks across two clients. [Hybrid evaluation, #249](https://github.com/normenmueller/ai4X/issues/249)
- **Ready pilot.** Test the same apparent status with a personal move, an agent move and missing history. Check a superseding event and a different board. Require an explanation and zero provider writes. [Validator, #256](https://github.com/normenmueller/ai4X/issues/256)
- **Migration.** Switch readers, files and checks in verifiable groups. From a clean checkout, compare decoded values, provenance, selection, dependencies and conflicts. Reject broken links and stale active references. The format decision stands independently of the pilot. [JSON migration, #255](https://github.com/normenmueller/ai4X/issues/255)
