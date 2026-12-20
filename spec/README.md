# tripo3d-build-subsys specification

Status: **draft 1, 2026-12-20**. Nothing below is implemented yet; the package holds stubs only.

| Doc | Content |
| --- | --- |
| [00-overview](00-overview.md) | Goal, done-means, scope, terms |
| [01-architecture](01-architecture.md) | Layers, layout, contracts, pipeline stages |
| [02-manifest-and-interfaces](02-manifest-and-interfaces.md) | Manifest, outputs, CLI, MCP, library |
| [03-providers](03-providers.md) | `studio`, `openapi`, `fake` |
| [04-safety-and-spend](04-safety-and-spend.md) | Credits, resume, records, secrets, downloads |
| [05-integrations](05-integrations.md) | game-pipeline, game-factory, audio siblings |
| [06-test-matrix](06-test-matrix.md) | Tests to write before the code |
| [07-plan](07-plan.md) | Build tasks in order, open decisions |
| [research](research.md) | What is verified, what is not, owner gates |

Requirement IDs: `R-*` requirements, `G*` global constraints, test IDs in 06.
A statement marked **UNVERIFIED** must not be relied on until the spike in 07/T1 records it in `research.md`.
