# 01 Architecture

```
 CLI (tripo3d-build)   MCP (tripo3d-build-mcp)   library (tripo3d_build.api)   game-pipeline nodes
          \______________________|______________________/__________________________/
                                 api.py  (the only entry to core)
                                        |
   core: manifest -> planner -> budget -> runner (step chain) -> delivery -> records
                                        |
                        providers: studio | openapi | fake
```

## Layout

```
src/tripo3d_build/
  api.py cli.py mcp_server.py models.py errors.py config.py secrets.py
  core/          manifest hashing planner budget runner jobs records paths download gates
  providers/     base registry studio openapi fake
  integrations/  game_pipeline game_factory
schemas/         *.v1.json (public contracts)
tests/           unit contract integration system security live fixtures
examples/  docs/  spec/  scripts/verify.sh
```

## Global constraints

- G1 Python >=3.11 (game-pipeline's floor; its nodes load in-process). Built with uv.
- G2 Core imports no provider SDK; importing `tripo3d_build` does no I/O.
- G3 CLI, MCP and nodes call `api.py` only.
- G4 No shell. External tools are argv lists.
- G5 Every paid submit goes through `core/runner.py`. There is no other path to `provider.submit`.
- G6 No silent provider fallback.
- G7 Writes are confined to the output root; only lock-owned files are overwritten.
- G8 Public repo: no ledgers, tokens, signed URLs, account IDs or machine names committed.

## Contracts

```python
@dataclass(frozen=True)
class StepRequest:
    op: str                      # "image_to_model", "texture", "rig", "export", ...
    params: Mapping[str, Any]    # provider-neutral, validated per op
    inputs: tuple[InputRef, ...] # file (sha256) or Handle

class Provider(Protocol):
    id: str
    def capabilities(self) -> Capabilities: ...                       # no I/O
    def validate(self, req: StepRequest) -> None: ...                 # no I/O
    def estimate(self, req: StepRequest) -> Credits | Unknown: ...    # no I/O
    async def submit(self, req: StepRequest, key: str) -> TaskRef: ...
    async def recover(self, op: str, key: str) -> TaskRef | None: ... # None = cannot tell
    async def poll(self, ref: TaskRef) -> TaskState: ...
    async def fetch(self, ref: TaskRef, dest: Path) -> Delivery: ...
    async def health(self) -> Health: ...                             # never a paid call
```

Unlike `audio-build`, calls are **asynchronous remote tasks**, so `submit`, `poll` and `fetch` are
separate and each is resumable.

## Step chain

An asset expands to a chain; only the declared steps run.

```
[views] -> model -> [gate] -> [segment -> complete] -> [texture|pbr] -> [gate]
        -> [lowpoly|remesh] -> [uv] -> [rig] -> [retarget...] -> export
```

Order rules enforced at plan time (from the Studio tool schemas):

- `remesh` needs an untextured, unsegmented, unrigged model; otherwise use `lowpoly`.
- `generate_parts` needs `texture=false`.
- `rig` needs a model that is not already rigged; retargets need a rigged one.
- Animations are baked only by `export`, only into GLB, FBX or USDZ.
- Generated view images must be downloaded and re-uploaded before modelling.
- `native` texture mode cannot be texture-upscaled.

## Gates

A step may carry `gate = "review"`. The runner stops there with status `awaiting_approval`, writes a
preview image, and continues only after `tripo3d-build approve <asset> <step>`. The approval records
the preview's sha256; a changed upstream result voids it. This keeps a bad base mesh from being
textured, rigged and paid for.
