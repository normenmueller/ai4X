# Verify Cold Start

When the reader changes, replay the failure and a valid case through `--cold-start` in the [automated tests](../../utl/repository/tst/verify-session-continuity.sh). Assert the selected work, stops and provider calls, including lookups that must never occur. For changed entry behavior, also [verify recovery without local state](../operation/session-continuity.md#prepare-in-the-current-session).

Choose the first matching scope for host tests. Use the broader scope if uncertain.

1. **Every [supported host](../context/architecture.md#host-facades).** Test a new full baseline or a change to the shared entry contract. This includes the invocation (except a verified reader move), call sequence, inputs, output format and rules for interpreting results, selecting the role, checkout or Issue, stopping or granting authority.
2. **Affected hosts only.** Test each host whose adapter or instructions change behavior specific to that host.
3. **Reader only.** Test a verified reader move or an internal fix that restores existing behavior without changing the invocation, output contract or required agent decisions. Reader tests cannot establish host behavior.
4. **No extra run.** Ordinary starts and editorial changes that preserve behavior need no Cold Start test.

For a **verified reader move**, compare both revisions. Only the reader path may change in the entry instructions. The reader and verifier must each be byte-identical across revisions, with unchanged access requirements. Run the documented command before and after the move in clean fixtures without local state. Require the expected, identical results, exit statuses and provider calls for a matching checkout and a branch mismatch. A mismatch must stop before any provider call. If equivalence is uncertain, test every supported host. Keep outstanding host checks open.

## Host tests

Before a hosted test, verify with synthetic data that the runner exposes only the approved fixture files, tools and destinations. Disable unrelated plugins and external lookups. If isolation cannot be enforced, do not run the session. Record the missing evidence and keep the affected host acceptance open.

Use the [test cases](cold-start-verification.json) and their [schema](../schema/cold-start-verification.schema.json). Define the expected result first. For each required host, run the specified greeting in a fresh read-only session per case. Record the revision, host, version, response and tool trace. Require the entry reads followed by exactly one `--cold-start` call. Fail on separate checkout or provider probes, actions beyond discovery or any call after a stop.

- **Matching checkout.** Check the affected route against the expected role, owning Issue and permitted next action. Use repository tests to verify ordering inside the call.
- **Branch mismatch.** Use a non-trunk branch different from the committed [binding](../binding/work-continuity.json). Require the observed and expected branches and an immediate stop.

This check applies the failure-case guidance in the Corpus [AI strategy quality contract](../../src/res/corpus/governance/quality/ai-strategy.md) at [revision `ada4abdd4297a762958dcb8952efff3a9aa269ea`](https://github.com/normenmueller/ai4X/blob/ada4abdd4297a762958dcb8952efff3a9aa269ea/src/resources/corpus/governance/quality/ai-strategy.md).
