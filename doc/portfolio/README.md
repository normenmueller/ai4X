# Portfolio

The ai4X portfolio describes the reusable options a project can draw on. The corpus offers both [capabilities](capability/README.md) for individual tasks and [agent profiles](agent/README.md) that combine capabilities for a role. The [classification guide](capability/classification.md) explains how a capability can be found by the result a project needs.

The corpus includes both cognitive and technological capabilities. An agent profile combines the capabilities a role needs. A [compatible host](../system-design/runtime-activation/README.md#changing-hosts) makes the required tools available under the agreed conditions.

## Where the sources live

| Under `src/res/` | What a project can use |
| --- | --- |
| [corpus/cognition/capability/](../../src/res/corpus/cognition/capability/README.md) | Cognitive capabilities, each with a contract and version metadata. |
| [corpus/cognition/agent/](../../src/res/corpus/cognition/agent/) | Reusable roles composed of capabilities pinned to a source revision. |
| [corpus/governance/](../../src/res/corpus/governance/) | Reusable rules a project can adopt. |
| [corpus/assurance/](../../src/res/corpus/assurance/) | Reserved for explicitly selected check packs. The pack definition belongs here; execution and receipts belong to the assurance domain. |
| [corpus/schema/](../../src/res/corpus/schema/) | Definitions of artifact formats. |
| [bundle/](../../src/res/bundle/) | Reserved for project bundles that select versioned inputs together. |
| [skeleton/](../../src/res/skeleton/) | Reserved for starter files for a new project. |

`src/res/` owns declarative product artifacts. This guide gives people a portfolio overview. Agents discover candidates through project bindings and source inventories. For example, [Mechthild](../../src/res/corpus/cognition/agent/curation/mechthild/ROLE.md) inspects both capabilities and existing profiles after the requester confirms the need. A separate machine-readable portfolio manifest would merit a home under resources if the client needs to discover a specific offered set of revisions. [Source architecture](../../.ai4x/context/architecture.md) · [Product architecture](../../.ai4x/context/need-to-capability.md)

A corpus release identifies the exact selection admitted for use. A Git revision identifies the source tree, which may contain drafts alongside admitted contracts. The first release consumer will inform the storage format for approval evidence. Project entry and named team bundles have their own design questions. [Project entry](https://github.com/normenmueller/ai4X/issues/86) · [Named teams](https://github.com/normenmueller/ai4X/issues/208)
