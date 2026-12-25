# tripo3d-build-subsys

> **Bootstrap first.** Before using Game Factory tools in any game, read the [Game Factory Handbook](https://github.com/bilGameForge/game-factory-handbook#readme) and its [agent instructions](https://github.com/bilGameForge/game-factory-handbook/blob/main/AGENTS.md). Use its catalog to select tools, then follow the local setup instructions.

A build subsystem that will turn a list of game assets into 3D models with
[Tripo](https://studio.tripo3d.ai/): generate, texture, retopologise, rig, animate, export, with
credit caps and resume so the same work is not paid for twice.

**Status: specification, plus manifest loading and request hashing. Nothing generates models yet.** Start at
[spec/](spec/README.md).

It is designed to plug into a game toolchain:

- `game-pipeline`: installable node types
- [game-factory](https://github.com/bilGameForge/game-factory): delivers into its `assets/_incoming/` tree
- [audio-build-subsys](https://github.com/bilGameForge/audio-build-subsys) and
  [ai-audio-pipeline](https://github.com/bilGameForge/ai-audio-pipeline): shared conventions, no direct coupling

Not affiliated with or endorsed by Tripo.

```bash
scripts/verify.sh   # lint, types, tests; offline, no account needed
```

Licensed under the [Apache License 2.0](LICENSE).
