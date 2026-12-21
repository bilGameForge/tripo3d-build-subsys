# 05 Integrations

## game-pipeline (in-process plugin)

Registered through its entry-point group:

```toml
[project.entry-points."game_pipeline.nodes"]
tripo3d = "tripo3d_build.integrations.game_pipeline"   # module exposing ADAPTERS
```

The entry point is added in the same commit as the first adapter (07/T8), not before.

| Node type | Inputs | Outputs |
| --- | --- | --- |
| `tripo3d.model` | `image?` | `mesh` .glb, `handle` .json |
| `tripo3d.views` | `image` | `front,left,back,right` .png |
| `tripo3d.texture` | `handle` | `mesh`, `handle` |
| `tripo3d.lowpoly` | `handle` | `mesh`, `handle` |
| `tripo3d.rig` | `handle` | `mesh`, `handle` |
| `tripo3d.animate` | `handle` | `mesh`, `handle`, `clips` .json |

Every type name starts with `tripo3d.`. A duplicate type name makes the host's whole registry fail, so
every manifest would stop loading. Built-in `image_to_3d` / `tripo3d_ingest` stay usable. Optional
inputs are declared `Port(required=False)`.

Adapter rules, each answering a behaviour of the host engine:

- R-70 `providers = ("studio", "openapi")`, `network_providers` the same, custom `run_fake` writing real GLB.
- R-71 `estimate(params, provider)` returns 0 for `fake`, else USD = credits x configured
  `usd_per_credit`, never 0 for a paid provider (the host treats 0 as free and caches it differently).
  The rate is notional. `params.max_credits` is the hard cap.
- R-72 Resume uses our job ledger keyed by request hash, not the stage journal (which is keyed by
  stage id and replaced by a later fake run).
- R-73 A `TransientError` after submit is converted to `StageFailed`, so the engine's retry wrapper
  cannot re-enter a paid call. Even if it did, R-51 makes it safe.
- R-74 Set `version` on every behaviour change; paid stages are cached by it.
- R-75 One file per port. Extra files stay in our output archive.
- R-76 `mesh` is uncompressed binary glTF, metres, Y up. `handle` follows `schemas/handle.v1.json`.
- R-77 Call `ctx.add_cost` with the estimated USD (Studio reports no actual charge) and put task ids,
  prompt and model version in `ctx.provenance`.

Fallback when the package cannot share the interpreter: the host's `exec` node calling
`tripo3d-build gen ...` through `settings.tools.tripo3d`. Retries are safe because of R-54.

**Contract test:** install both packages in one environment, run a fake-mode manifest end to end.

The host's owners would like to drop or delegate its own `tripo` provider once `tripo3d.model` works
against the live service.

## game-factory (files on disk)

game-factory has no runtime plugin interface and no Tripo code. It does have a built-in capability
registry, so a `tripo.*` capability set could be added inside it later. First step is files on disk;
`deliver --to game-factory` writes:

```
<game>/assets/_incoming/tripo/<YYYYMMDD_HHmmss>_<id>_<task8>/{metadata.json, <stage>.glb}
```

`metadata.json` uses Meshy's key names (`root_task_id`, `project_name`, `tasks[]`) and adds `plan`,
`visibility`, and `provenance {source: "tripo", generator: "tripo", terms_url}`. Each file records
`sha256`, triangle count, texture size and facing. This tree does not fit `meshy.mcp-intake` as it
stands; a Tripo intake is needed there.

| Our step | Stage name |
| --- | --- |
| model | `model` |
| texture, pbr | `retextured` |
| lowpoly, remesh | `remeshed` |
| rig | `rigged` |
| export with animations | `animated` |

- R-80 Run `factory call meshy.verify` on `rigged` and `animated` files only: it fails any mesh without
  a skin. Static meshes get our own checks (magic, triangle count, texture size, bounds, no
  compression), since game-factory has no gate for them.
- R-81 Optionally read a `props/v1` catalogue as a manifest source (`prompt`, `targetTris`,
  `realHeightM`, `texRes`). Read only.
- R-82 Delivered GLB is uncompressed: game-factory rejects Meshopt and Draco. Decode with
  `gltf-transform` before delivery.
- R-83 The sidecar says whether there is an `idle` clip; game-factory warns when there is none.

Changes game-factory would need (proposed there, not made from here):

| ID | Change |
| --- | --- |
| U1 | Add `tripo` to the prop catalogue `source` enum |
| U2 | Accept `tripo`/`tripo-mcp` in `meshy.import` provenance, or add a neutral `models.import` |
| U3 | Let `props.plan` / `props.ingest` handle non-Meshy sources |
| U4 | Tripo licence derivation in `library/license.mjs` (needs the terms first) |

## audio-build-subsys and ai-audio-pipeline

Neither has a 3D or plugin interface, so there is **no direct coupling**. They meet in the game:

- R-90 Asset ids use a shared character set, so `door_heavy` can name both a model and its sounds.
- R-91 The sidecar lists animation clip names and durations, for anyone scripting sound cues.
- R-92 Same habits: manifest, lock, sidecar, `--json`, 0600 records.

In a game-pipeline manifest, audio and Tripo stages simply sit side by side.
