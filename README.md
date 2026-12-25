# tripo3d-build-subsys

A build subsystem that will turn a list of game assets into 3D models with
[Tripo](https://studio.tripo3d.ai/): generate, texture, retopologise, rig, animate, export, with
credit caps and resume so the same work is not paid for twice.

**Status: specification, plus manifest loading and request hashing. Nothing generates models yet.** Start at
[spec/](spec/README.md).

It is designed to plug into a game toolchain:

- `game-pipeline`: installable node types
- [game-factory](https://github.com/bsommers/game-factory): delivers into its `assets/_incoming/` tree
- [audio-build-subsys](https://github.com/bsommers/audio-build-subsys) and
  [ai-audio-pipeline](https://github.com/bsommers/ai-audio-pipeline): shared conventions, no direct coupling

Not affiliated with or endorsed by Tripo.

```bash
scripts/verify.sh   # lint, types, tests; offline, no account needed
```

Licensed under the [Apache License 2.0](LICENSE).


<!-- game-factory-handbook:start -->
## Game toolchain

Use the [handbook bootstrap](https://github.com/bsommers/game-factory-handbook/tree/HEAD/bootstrap) to find related tools.
From the workspace containing both checkouts, run
`python3 game-factory-handbook/bootstrap/bootstrap.py status --repo tripo3d-build-subsys`.
Run the commands below inside `tripo3d-build-subsys`. Preserve local project instructions.

### Prepare model requests

Use this optional tool when a game needs 3D assets. The current implementation loads manifests and hashes requests. Model generation and delivery to `game-factory` are planned. Use `blender-swarm-kit` to inspect existing meshes.

Read [the specification](spec/README.md) first. With Python 3.11+ and uv, run `scripts/verify.sh` from this checkout for lint, type checks and offline tests.

Agents should start with [the test matrix](spec/06-test-matrix.md), retain job records and sidecars, and mark untested service behavior as unverified. Paid operations require owner approval and a credit cap. Never resubmit an unconfirmed job.
<!-- game-factory-handbook:end -->
