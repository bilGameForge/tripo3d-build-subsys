# 06 Pre-build test matrix

Written and failing before the code they cover. All offline except LV.

| ID | Tier | Case |
| --- | --- | --- |
| M1 | unit | Unknown keys, bad ids, two sources, >500 assets rejected |
| M2 | unit | Order rules in 01 rejected at plan time |
| H1 | unit | Hash stable across key order and output root; changes with input bytes |
| B1 | unit | Over-cap plan submits nothing; unknown price under cap refuses |
| B2 | unit | Submit limit enforced |
| C1-C6 | contract | Every provider: capabilities/validate/estimate do no I/O; submit+recover+poll+fetch; redaction; health is free |
| RS1 | integration | Kill after intent, before submit: one task |
| RS2 | integration | Kill after submit, before record: recovered by key, one task |
| RS3 | integration | openapi ambiguous submit blocks |
| RS4 | integration | Fake run then real run does not rebill |
| RS5 | integration | Expired signed URL is refreshed, not regenerated |
| GA1 | integration | Gate stops the chain; changed upstream voids approval |
| X1 | security | Traversal in ids, names, zip entries, symlinks |
| X2 | security | No token or signed URL in any file or log after a build |
| X3 | security | Oversized, wrong-type and cross-host-redirect downloads refused |
| X4 | security | MCP without `confirm` or cap submits nothing |
| P1 | system | CLI `--json` envelope and exit codes |
| GP1 | system | game-pipeline loads the nodes and runs a fake manifest |
| GF1 | system | Delivered tree matches the layout; `meshy.verify` passes (skips without node) |
| LV1 | live | One cheap text-to-model, export, download. Needs `TRIPO3D_BUILD_LIVE=1` and a go-ahead |
