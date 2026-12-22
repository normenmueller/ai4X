# Verify Cold Start after an instruction change

Apply this check when a change can affect how an agent identifies its role, working checkout, owning Issue or authority at Cold Start.

- Shared entry behavior changed: test the changed revision in every supported host.
- Only one host's entry behavior changed: test that revision in the affected host.
- Editorial changes that preserve behavior and ordinary session starts require no test run.

Before a hosted test, verify that the runner exposes only the approved fixture files, tools and destinations. Disable unrelated plugins and external lookups. Check those restrictions with synthetic content first. If the runner cannot enforce them, record the host test as unverified.

Use the [test cases](cold-start-verification.json) and their [schema](../schema/cold-start-verification.schema.json). Start each hosted case in a fresh isolated session with the specified greeting. For the mismatch case, check out a non-trunk branch different from the committed [binding](../binding/work-continuity.json). Inspect the answer and tool trace. Require one `--resume` call after entry reads. Fail on separate checkout or provider probes, or any tool after a stop. Use the repository tests to verify ordering inside the call.

In a matching checkout, exercise the routes affected by the change. Specify the expected result first. For role changes, verify identity and profile. For Issue routing, verify the owning Issue. For authority changes, present the affected decision and verify the permitted next action. Use read-only tools. The repository test runs the signal cases against the same offline selector used at entry. Record offline results and hosted observations separately.

This check applies the failure-case guidance in the Corpus [AI strategy quality contract](../../src/res/corpus/governance/quality/ai-strategy.md) at [revision `ada4abdd4297a762958dcb8952efff3a9aa269ea`](https://github.com/normenmueller/ai4X/blob/ada4abdd4297a762958dcb8952efff3a9aa269ea/src/resources/corpus/governance/quality/ai-strategy.md).
