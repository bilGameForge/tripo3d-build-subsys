# Agent instructions for tripo3d-build-subsys

Read `spec/README.md` first. Write the tests in `spec/06-test-matrix.md` before the code.

<!-- game-skills:start -->
## Game skills: everything stays coordinated

This applies to people and AI agents alike. Skills for this game factory live in [game-skills](https://github.com/bsommers/game-skills). Planned skills: `paid-generation-safety`, and `tripo-batch` once generation works.

When you change a command, flag, format, paid behaviour or workflow here, update the skills that describe it in [game-skills](https://github.com/bsommers/game-skills) and this repo's [handbook](https://github.com/bsommers/game-factory-handbook) page in the same working session. If you cannot, write "game-skills update needed" or "Handbook update needed" in your pull request or checkpoint.

Check the [skill catalog](https://github.com/bsommers/game-skills/blob/HEAD/docs/CATALOG.md) before writing a new skill. New game skills go in game-skills, not here.
<!-- game-skills:end -->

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
