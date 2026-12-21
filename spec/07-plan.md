# 07 Plan

Each task starts from failing tests, ends green, is one commit.

- [ ] **T1 Spike** (timeboxed, results into `research.md`): DCR + device flow with our own client;
      tool schema snapshot; one paid task end to end; export quota on the owner's plan; GLB
      compression in Godot.
- [x] **T2** models, errors, manifest, hashing (M, H). Done 2026-12-20.
- [ ] **T3** job ledger, budget, paths, records (B, RS1-2)
- [ ] **T4** fake provider and contract suite (C)
- [ ] **T5** runner, gates, `plan`/`build`/`status`/`recover`/`approve` (RS, GA, P1)
- [ ] **T6** studio auth and provider (C, X2, X3)
- [ ] **T7** MCP server (X4)
- [ ] **T8** game-pipeline nodes (GP1)
- [ ] **T9** game-factory delivery (GF1); draft U1-U4 for that repo
- [ ] **T10** openapi provider (RS3)
- [ ] **T11** docs, live smoke (LV1)

T1 before T6. T2-T5 do not need an account. T8 and T9 need T5.

## Failure modes

| Failure | Answer | Test |
| --- | --- | --- |
| Double billing on crash or retry | R-51..54 | RS1-4 |
| Runaway batch | R-41, R-44 | B1, B2 |
| Studio tool schema changes | R-30 | C |
| Token theft from disk or logs | R-60, R-61 | X2 |
| Hostile download | R-62, R-64 | X1, X3 |
| Bad base mesh paid through the chain | gates | GA1 |

## Open decisions

| ID | Question | Current assumption |
| --- | --- | --- |
| D1 | `studio` or `openapi` as default? | `studio` |
| D2 | `usd_per_credit` for game-pipeline budgets | owner supplies; a high placeholder until then |
| D3 | Make U1-U4 in game-factory? | yes, separately, after T9 |
| D4 | Retire game-pipeline's built-in Tripo code once ours works? | keep it |
| D5 | Which engine is the first target? | Godot |
