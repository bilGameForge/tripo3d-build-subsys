# Agent instructions for tripo3d-build-subsys

> **Bootstrap first.** Before using Game Factory tools in any game, read the [Game Factory Handbook](https://github.com/bilGameForge/game-factory-handbook#readme) and its [agent instructions](https://github.com/bilGameForge/game-factory-handbook/blob/main/AGENTS.md). Use its catalog to select tools, then follow the local setup instructions.

<!-- game-skills:start -->
## Game skills: everything stays coordinated

This applies to people and AI agents alike. Skills for this game factory live in [game-skills](https://github.com/bilGameForge/game-skills). Planned skills: `paid-generation-safety`, and `tripo-batch` once generation works.

When you change a command, flag, format, paid behaviour or workflow here, update the skills that describe it in [game-skills](https://github.com/bilGameForge/game-skills) and this repo's [handbook](https://github.com/bilGameForge/game-factory-handbook) page in the same working session. If you cannot, write "game-skills update needed" or "Handbook update needed" in your pull request or checkpoint.

Check the [skill catalog](https://github.com/bilGameForge/game-skills/blob/HEAD/docs/CATALOG.md) before writing a new skill. New game skills go in game-skills, not here.
<!-- game-skills:end -->

Read `spec/README.md` first. Write the tests in `spec/06-test-matrix.md` before the code.

## Money

- Never run a paid Tripo operation, live test or spike without the owner's go-ahead and a credit cap.
- Every submit goes through `core/runner.py`: job record first, then submit with its idempotency key.
- Never resubmit an unconfirmed job. Recover it, or leave it blocked.

## Records

- Never delete the job ledger, usage log, archived files, a sidecar or `models.lock.json`.
- This repository is public: no ledgers, tokens, signed URLs, account ids or machine names.

## Gates

- `scripts/verify.sh` must pass. Do not weaken a test to pass it.
- Mark anything not exercised against the real service **UNVERIFIED**.

<!-- game-factory-handbook:start -->
## Game toolchain

Use the [handbook bootstrap](https://github.com/bilGameForge/game-factory-handbook/tree/main/bootstrap) to find related tools.
From the workspace containing both checkouts, run
`node game-factory-handbook/scripts/bootstrap.mjs status --repo tripo3d-build-subsys`.
Run the commands below inside `tripo3d-build-subsys`. Preserve local project instructions.

### Prepare model requests

Use this optional tool when a game needs 3D assets. The current implementation loads manifests and hashes requests. Model generation and delivery to `game-factory` are planned. Use `blender-swarm-kit` to inspect existing meshes.

Read [the specification](spec/README.md) first. With Python 3.11+ and uv, run `scripts/verify.sh` from this checkout for lint, type checks and offline tests.

Agents should start with [the test matrix](spec/06-test-matrix.md), retain job records and sidecars, and mark untested service behavior as unverified. Paid operations require owner approval and a credit cap. Never resubmit an unconfirmed job.
<!-- game-factory-handbook:end -->
