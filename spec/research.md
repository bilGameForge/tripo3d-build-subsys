# Research record

## Owner gates (before T1 spends anything)

1. Which Tripo Studio plan is the account on? It decides multiview, segmentation, P2, UV and **export**
   limits (Basic: exports only for HD v2.5, 15 per month, per the skill's table).
2. A go-ahead and credit cap for the live spike.
3. Tripo's licence terms for generated models on that plan.

## Verified 2026-12-20

- `msapi.tripo3d.ai/.well-known/oauth-protected-resource/mcp` lists authorization server
  `oauth.tripo3d.ai` and scopes including `offline_access`.
- The authorization server metadata advertises registration, authorization-code, refresh-token,
  client-credentials and device-code grants, and `none` client auth. Advertised, not exercised.
- Claude Code registered dynamically and signed in; `tools/list` and two read-only calls succeeded.
- Tool schemas offer `idempotency_key` with lookup-by-key tools for model and image tasks.
- game-pipeline: `NodeAdapter`, entry-point group `game_pipeline.nodes`, module-level `ADAPTERS` (read
  from source).
- game-factory: no Tripo support; provenance and prop `source` enums exclude it (read from source).

- `mcp` 2.4.0 (locked here) ships `OAuthClientProvider` and `TokenStorage`. Its `oauth2` module has no
  device-code or client-credentials grant, so `auth login --device` would be our own code.

## From the tripo-studio-mcp skill 0.1.16 (vendor reference, not checked against bills)

Reference credits: HD v3.5 30; HD v2.5-3.1 15; Smart Mesh P1 35, P2 100; 2K texture 10; PBR 5;
rig 20; retarget 10; segmentation 40; part generation 30; triangle retopology 5.
Source: <https://github.com/Tripo-Developer/Tripo-Studio-MCP>.

Reported by agents working on those projects, 2026-12-20, checked against their source: duplicate
node types are fatal in game-pipeline; `meshy.verify` fails unskinned and compressed meshes.

## Pending (spike T1)

Device flow and refresh with our own client; `client_credentials` eligibility; signed URL lifetime;
idempotency key retention; concurrency limit per plan; openapi endpoint shapes and idempotency;
export compression; export units and up axis; actual charges.
