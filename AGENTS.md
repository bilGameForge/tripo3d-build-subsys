# Agent instructions for tripo3d-build-subsys

> **Bootstrap first.** Before using Game Factory tools in any game, read the [Game Factory Handbook](https://github.com/bilGameForge/game-factory-handbook#readme) and its [agent instructions](https://github.com/bilGameForge/game-factory-handbook/blob/main/AGENTS.md). Use its catalog to select tools, then follow the local setup instructions.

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
