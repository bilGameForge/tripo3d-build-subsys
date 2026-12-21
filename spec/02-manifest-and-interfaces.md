# 02 Manifest and interfaces

## Manifest (TOML, `schema = 1`, unknown keys rejected)

See [examples/models.toml](../examples/models.toml); shape in `schemas/manifest.v1.json`.

- R-10 `id` matches `^[a-z0-9][a-z0-9_]{0,63}$` (also valid as a game-factory prop id); at most 500 assets.
- R-11 Exactly one source per asset: `prompt`, `image`, `views`, or `import`.
- R-12 `max_credits` is required for a real build (in the file or `--max-credits`).
- R-13 Model versions are explicit in the lock even when the manifest says `"default"`.
- R-14 Input files must lie inside the manifest's directory (after symlinks), be a supported type and
  within Studio's upload limits (image 20 MiB, model 100 MiB). `output_root` is relative to that directory.
- R-15 Optional steps per asset: `texture{quality,pbr,mode,upscale}`, `parts{granularity}`,
  `segment{granularity}`, `complete`, `lowpoly{faces,quad}`, `remesh{faces,quad}`, `uv`, `rig`,
  `animations` (preset ids, or `{text,seconds}`), `gates`. No `texture` means an untextured model.

## Outputs

```
<output_root>/
  models.lock.json                      # id -> step hashes, files, handles
  <id>/<id>.glb                         # delivered export(s)
  <id>/<id>.glb.model.json              # sidecar, schemas/asset-result.v1.json
  <id>/<id>.tripo.json                  # handle, schemas/handle.v1.json
  <id>/preview.png
```

A file and its sidecar are written both or neither.

## CLI

| Command | Spends | Purpose |
| --- | --- | --- |
| `auth login [--device]`, `auth status`, `auth logout` | no | Studio sign-in |
| `doctor` | no | Config, auth, tool and schema checks |
| `providers` | no | Capabilities |
| `plan <manifest>` | no | Steps to run, blockers, estimated credits |
| `build <manifest> [--only id] [--force id] [--max-credits N] [--provider p]` | **yes** | Run |
| `gen --prompt/--image ... --max-credits N` | **yes** | One-off asset |
| `status [--wait]` | no | Outstanding jobs |
| `recover` | no | Reconcile unconfirmed submits |
| `approve <asset> <step>` / `reject` | no | Gates |
| `export <handle> --format fbx --preset blender` | **may** (quota) | Extra formats |
| `deliver <manifest> --to game-factory <game>` | no | Write the ingest tree |
| `usage` | no | Ledger summary |

- R-20 `--json` prints `{ok, data, error, next}` to stdout; human text goes to stderr.
- R-21 Exit codes: 0 ok, 1 failed, 2 bad input, 3 not found, 4 conflict or awaiting approval,
  5 auth, plan or billing, 7 budget. 0-4 follow game-factory and game-pipeline.
- R-22 Never prompts, except `auth login`.

## MCP server

`plan_model_build`, `run_model_build`, `generate_model`, `get_build_status`, `approve_step`,
`list_providers`, `get_usage`.

- R-25 `run_model_build` and `generate_model` only plan until `confirm=true` **and** `max_credits` is set.
- R-26 Paths are confined to `TRIPO3D_BUILD_ROOT`. Tools carry read-only/destructive annotations.

## Library

`tripo3d_build.api.Session.create(root).plan(...) / build(...) / generate(...)`.
