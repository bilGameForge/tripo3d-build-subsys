# 03 Providers

Tripo has two separate surfaces. Their tasks and assets are **not** interchangeable, so a lock records
which provider made each step, and a chain cannot cross providers except by exporting and re-importing.

| | `studio` (default) | `openapi` | `fake` |
| --- | --- | --- | --- |
| Endpoint | `https://msapi.tripo3d.ai/mcp` (MCP, Streamable HTTP) | `https://api.tripo3d.ai/v2/openapi` | local |
| Auth | OAuth 2.1, dynamic client registration | `TRIPO_API_KEY` | none |
| Billing | Studio plan credits | API credits | free |
| Idempotency key | yes, plus lookup by key | **UNVERIFIED**, assume none | yes |
| Operations | full v1 scope | **UNVERIFIED**; v1 = image/text to model | all |

## studio

- We are an MCP **client** with our own OAuth registration and token store. We do not borrow the
  token of Claude Code or any other client.
- `auth login` uses the browser code flow (the `mcp` SDK supports it). `--device` needs our own
  device-flow code and is **UNVERIFIED** for dynamically registered clients. `offline_access` gives refresh.
- Request only the scopes used: `asset:read asset:download asset:upload asset:create asset:edit
  task:read task:cancel offline_access`. No canvas scopes.
- R-30 `doctor` compares the server's tool input schemas with a recorded snapshot and reports drift.
  A tool whose required arguments changed is not called.
- R-31 Uploads use the grant + signed PUT tools; downloads use `export_model` then `get_model_export`.
- R-32 Only personal accounts work. The tools expose no balance, so affordability cannot be checked.
- Plan concurrency is limited: `jobs` defaults to 1.

## openapi

Matches what game-pipeline's built-in `image_to_3d` already calls, adding a durable job record.
With no idempotency key, an unconfirmed submit **blocks** that step until the user resolves it
(`recover --abandon <job>`); it is never resubmitted automatically.

## fake

Deterministic, offline, writes valid, densely tessellated GLB v2 meshes (not 8-vertex boxes, which
Blender trim and decimate steps reduce to nothing) and PNG previews, supports scripted failures
(timeout after accept, task failure, expired URL, changed schema). It is what every test uses.

## Agent-driven use

An agent that already has the Studio MCP connected can do the work by hand (see the
`tripo-studio-mcp` skill). Those results enter the toolchain with `import`/`deliver`; v1 has no
separate "agent" provider.
