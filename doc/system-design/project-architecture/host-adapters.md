# AI host adapters

The [host-independent design principle](../../principles.md#the-nine-principles) gives us a rule for every adapter.

> **Define once in ai4X. Apply consistently across AI hosts. Specialize only where necessary.**

The [Operating Model](operating-model.md) defines how the team collaborates, how work proceeds and who may decide. In the diagram, follow a request for test cases from the shared rules to either client. You speak to Gertrud in both. The client can change how she obtains the Testing profile. It cannot change who decides which import policy to adopt.

```mermaid
flowchart TB
    subgraph model["ai4X Operating Model"]
        direction LR
        collaboration["Collaboration<br/>Who works together?"]
        work["Work management<br/>What happens next?"]
        governance["Governance<br/>Who decides?"]
    end
    model --> rules["Project Memory · .ai4x/<br/>Task assignments, roles and methods"]
    rules --> check["Shared workflow and checks<br/>Resolve the role and verify prerequisites"]
    check --> port["Shared host contract<br/>Entry instructions and required checks"]
    port --> codex["Codex adapter"]
    port --> copilot["Copilot adapter"]
    port -.-> future["Future adapter"]
    codex --> root["AGENTS.md"]
    copilot --> supplement[".github/copilot-instructions.md"]
    codex --> depth[".codex/ delegation checks"]
    copilot --> worker[".github/ hooks and worker"]
    depth --> cx["Codex CLI"]
    worker --> cp["Copilot CLI"]
    root --> cx
    root --> cp
    supplement --> cp
```

The arrows show which rules and files the clients share. The shared entry tells the client when to call the project reader. Adding a host means translating the same contract and demonstrating the same behavior on that host. If a required capability is unavailable, the team must tell you where work stopped.

## Ports and Adapters

A **host facade** is the set of files through which one AI host discovers the project. Its **adapter** translates the shared entry contract into that host's file paths and loading instructions. Gertrud, the seven specialist profiles and their decision rights have one owner in the project's `.ai4x/` directory.

The adapters are part of the ai4X product. The Corpus supplies reusable knowledge such as capabilities and governance. A generated facade belongs to the project that uses it. Keeping host-specific paths, formats and tool choices in the adapters lets a new host use the same team without copying its rules into the Corpus.

The Codex adapter writes the shared entry to `AGENTS.md` in plain Markdown. [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) loads it alongside `.github/copilot-instructions.md`. The Copilot adapter directs the host to use a permitted command tool and wait for the shared reader before making further calls. The supplement identifies the shared instructions by their heading, even when the file name is absent. If the root entry is absent or a required reader is unavailable, the host must stop. Check the combined instructions for each host and verify its actual tool calls separately.

In a local test with Copilot CLI 1.0.129, two different files that shared a block of instructions sent that block twice in the first model request. An explicit `@../AGENTS.md` import also sent it twice. Two identical files produced one copy, but left no place for Copilot-specific guidance. The short supplement preserved that guidance and sent the status command once. The test measured the request before any tool call. It could not establish which action a model would choose.

The [port](../../../src/lib/project/src/AI4X/Project/Internal/Host.hs) takes the ordered startup paths and shared guidance. Each adapter is a pure function that returns one or more files. [Template assembly](../../../src/lib/project/src/AI4X/Project/Internal/TemplateEmbed.hs) combines the selected adapters with the project's resources at build time. It checks paths and collisions, sorts the files and includes their contents in the release identity. To add a host, implement its adapter, register it in the build and run the [contract tests](../../../src/lib/project/tst/TemplateTest.hs) and the same fresh-session cases on that host. Static registration keeps a project independent of plugin discovery at runtime.

## Delegating one contribution

Suppose you ask Gertrud to have someone write a function and someone else check it. Both contributors report directly to Gertrud. She gives the second person the first contribution verbatim and checks who returned each result. A specialist needing help returns the gap to Gertrud.

See [how Gertrud checks a returned contribution](operating-model.md#how-graphs-and-feedback-loops-help) against the original request.

A **hook** is a local check the host can run at a particular event. Review the project scripts before trusting a checkout. Start the client in the project root and keep the checkout stable. For each assignment the [shared reader](../../../src/lib/project/status.py) reads the current root entry, startup files and collaboration rules. Gertrud checks authority and sends the task, applicable limits, criteria and evidence. A reviewer who cannot open the source needs the exact contribution and the original criteria separately. The check returns no partial packet on missing, indirect or invalid input. Its 32 KiB limit keeps oversized instructions from turning into a preview.

- **Codex CLI.** The [project configuration](../../../.codex/config.toml) limits native delegation to one level. The [hooks](../../../.codex/hooks.json) require the shipped two-line configuration unchanged, check the sources before a start and deliver the complete packet at child startup. The child runs the task check itself. Codex may also load the same root entry through normal discovery. The extra copy protects against stale or shortened inherited instructions. Review the hooks in [`/hooks`](https://developers.openai.com/codex/hooks/) and trust them only after inspecting [their code](../../../.codex/delegate.py).
- **GitHub Copilot CLI.** A [pre-tool hook](../../../.github/hooks/delegate.json) checks the receiver before the call. The [adapter](../../../.github/hooks/delegate.py) checks the original brief and the availability of the full packet before routing a synchronous [worker](../../../.github/agents/ai4x-worker.agent.md) to a tool-free receiver named for the assignment. A [child-start hook](https://docs.github.com/en/copilot/reference/hooks-reference) reads the packet again and sends it directly to that receiver. This keeps previous packets out of subsequent dispatches. Only the first check sees the brief. The receiver checks the task ID against the packet and the original brief. A start event alone cannot establish that the first check ran. The seven receiver files are derived from the assignment keys and the adapter’s single profile template. They contain no role rules. For the next specialist, send a fresh brief with the agreed contract, constraints and evidence. This worker has [no tools](https://docs.github.com/en/copilot/reference/custom-agents-configuration). The shared reader uses the role’s JSON selection independently of Markdown link formatting. AI strategy and independent review receive the project’s [agent-facing review criteria](../../../.ai4x/governance/quality/agentic-artifacts.md). The worker can propose code or review supplied evidence. Gertrud performs authorized file operations and runs checks.

These checks cover native delegation in a trusted project. They grant no additional permissions, make no network calls, request no credentials and write no logs. The client can retain the conversation as usual. Client settings, competing agent definitions or a disabled hook can invalidate the boundary. [Hook timeouts in Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) can let a call proceed. If the required checks or the actual contribution cannot be confirmed, stop that work. A host hook cannot guarantee how a model interprets a request.

### Three specialists in Copilot CLI

In [the v0.1 comparison](https://github.com/normenmueller/ai4X/issues/161#live-verification-in-v01), Codex CLI 0.180.0 completed Architecture, Implementation and Testing in both ai4X and a new project. GitHub Copilot CLI 1.0.129 completed the design, then addressed the internal Implementation receiver directly. The hook blocked that start. Testing never ran. A separate author and independent reviewer could work together in both clients.

The receiver name identifies the intended specialist. Only the call through `ai4x-worker` lets the adapter check the original brief before dispatch. Keep that check enabled. If a contribution is missing, Gertrud should report the confirmed steps and the gap, and withhold the draft.

To continue, save only what the project allows. A project using [local handoffs](../../spawn.md#switch-clients) keeps the last result, goal and next decision in the project folder. ai4X itself uses its [GitHub checkpoint](../../../.ai4x/operation/session-continuity.md#prepare-in-the-current-session). Open Codex CLI in the trusted project root, recover the handoff and repeat the full original request so the team can check each contribution against it. [Issue #316](https://github.com/normenmueller/ai4X/issues/316) tracks the Copilot fix.

## Designing for mistakes

> Treat *it* as people … and people might be wrong … handle it.

A host can give the right answer after skipping a required check. In one [host-switch test](https://github.com/normenmueller/ai4X/pull/310#candidate-evidence), the assistant correctly described two ways to handle duplicate contacts even though it failed to open the Testing profile. The answer alone could not establish that the specialist’s instructions informed it.

For a greeting in a generated project, the shared entry requests one [local status check](../../../src/lib/project/status.py). The reader opens behavior, context and team instructions in order, validates the routes and all eight profiles, then reads the handoff. It returns the current instructions with their source paths, the adviser profile, the assignment list and the handoff as separate data. A failure returns no partial status. The [startup instructions](../../../src/res/skeleton/bare/BEHAVIOR.md) define how to interpret the result.

For a new assignment, `--prepare` returns the ordered instructions, adviser profile, assignments and policy without opening the handoff. This replaces a sequence of individual file requests that a host could reorder or run in parallel. Both ai4X itself and generated projects use the same reader.

When you next ask for test cases, Gertrud identifies the requested deliverable. The [assignment table](../../../.ai4x/team.json) maps `test-cases` to Testing and its starting method. Gertrud calls the reader with `--task test-cases`. Even on a follow-up, that call rechecks the ordered startup files, team routing and adviser profile before opening the specialist profile. It omits the startup texts from the response to avoid duplicating context. It loads the current role profile and follows dependencies from the starting method and any additional `required_methods` declared for the assignment. It checks each source and its metadata once. A direct review, for example, includes contradiction detection even when the client cannot follow a profile link. Haskell verification remains conditional. Missing files, conflicting versions or a cycle stop the check without returning a partial result. A new task needs no handoff lookup.

Suppose you ask which requirement needs clarification *before* writing test cases. The words “test cases” still appear, but the deliverable has changed. Gertrud should choose `refinement`, which loads Requirements. This distinction illustrates [typed separation of responsibilities](../../usp.md#typed-separation-of-responsibilities). A successful lookup establishes that the selected sources were available. Evaluating the choice and the resulting work still requires judgment. An [independent review](operating-model.md#when-a-second-agent-is-required) requires findings from an uninvolved contributor.

The reader controls the order of its own work. The host still chooses whether to call it and how to use the result. Check the actual calls, the response and what remained untouched when evaluating a host. Repeat those checks when a host or its integration changes. If a necessary check fails, the person needs to know what is missing before relying on the result.

### What if permission changes?

Before editing ai4X, we check that Git has registered the working copy for the expected branch and location. This catches mistakes such as a copied Git pointer. Another clone can have the same layout, so the team also needs to know which copy was assigned. [New projects](../../spawn.md#what-protects-your-files) inherit the team’s delivery rules and start with their own permissions.

A check can succeed just before someone withdraws permission. In [one offline experiment](https://github.com/normenmueller/ai4X/pull/319#restarting-after-the-controller-stops), we withdrew permission outside the controller after its final check. All five files still changed with each client. The experimental controller could flag uncertainty afterwards. It could not stop that write.

Two documented limits matter here. [OpenAI’s hook guide](https://learn.chatgpt.com/docs/hooks#tool-coverage) explains that sending more input to an existing Codex command through `write_stdin` does not trigger another `PreToolUse` check. [GitHub’s sandbox guide](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes) describes Copilot CLI’s built-in file tools as applying policy on a best-effort basis. They run inside the client, outside the operating system sandbox for child processes. Neither observation establishes protection through the last write. The experiment tested our controller separately from these built-in controls.

### What if the destination changes?

Imagine asking an agent to edit a paragraph and create a second file. Both paths look safe. Just before the first edit, another process creates a link at the empty second path. The link points into a different checkout. In [our experiment](https://github.com/normenmueller/ai4X/pull/319#loss-of-control-during-a-request), the editor changed files in both checkouts. The path stayed the same while its destination changed. This is a [time-of-check to time-of-use race (TOCTOU, CWE-367)](https://cwe.mitre.org/data/definitions/367.html).

One approach is to prepare both changes in a private copy. A separate component checks the entire request before it lets any changes reach the assigned checkout. If either destination is outside that checkout, both files should stay untouched. The aim is to let the agent finish without asking you to approve each file.

In a second trial, checking again before copying the files caught the changed destination. A path can still change after the last check. In a separate test, we interrupted the transfer after the first file. A reader saw the new first file alongside the old second file. An error message alone cannot tell you whether it is safe to try again. Before retrying, check the actual files and account for any partial changes. [The follow-up to the checkout check](https://github.com/normenmueller/ai4X/issues/324) covers control through the last write and recovery. The [signed-in comparison](https://github.com/normenmueller/ai4X/issues/320) will measure safety, autonomy and effort on both clients.

### Can we take over all five changes at once?

In a [local trial](https://github.com/normenmueller/ai4X/pull/319#exchanging-the-whole-working-copy), a controller prepared five changes in a private copy and checked the complete result. It asked a separate process to exchange the two directories in one step. When we stopped that process just before the exchange, the original files were still in place. When we stopped it just afterwards, all five changes were visible at the assigned path. The controller was still running. It compared both copies with its record to find out what happened without repeating the exchange.

What if the controller itself stops? In a [follow-up trial](https://github.com/normenmueller/ai4X/pull/319#restarting-after-the-controller-stops), the controller recorded the expected state of both copies before exchanging them itself. A fresh process could then tell whether all five changes had reached the assigned directory. When we removed the record, it left both copies alone. Sending the same request again with its original identifier did not repeat the exchange.

Now imagine you save an unrelated edit while the agent is finishing. In our test that edit survived only in the displaced copy. A running tool could also keep looking at the old directory. Even when Git still reports the expected branch and path, the agent needs a fresh check of the actual directory. Before relying on this approach, the host would have to keep other writers out of the private workspace throughout the handover and ensure that tools resume on the right copy.

## Repository entry points

ai4X maintains its own [shared entry](../../../AGENTS.md) and [Copilot supplement](../../../.github/copilot-instructions.md). In a new primary session both clients first read the same three files in order with one command. Only then does a greeting lead to the repository reader and a task to `--prepare`. This repeats the three texts on a new task but keeps competing commands out of the first step. The [repository reader](../../../utl/repository/session-binding.py) verifies the checkout and resolves the return point through GitHub. Generated projects use a local handoff. Both apply the [same standard for specialist work](operating-model.md#how-ai4x-applies-the-same-principle).
