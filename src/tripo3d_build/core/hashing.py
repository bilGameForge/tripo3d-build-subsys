"""Request identity (spec/04, R-50 and R-51).

Changing what goes into the hash makes every completed step look new and bill again.
Bump HASH_VERSION only on purpose, with a ledger migration.
"""

import hashlib
import json

from tripo3d_build.errors import BadInput
from tripo3d_build.models import FileInput, StepRequest

HASH_VERSION = 1


def request_hash(provider: str, request: StepRequest) -> str:
    inputs = [
        [i.role, "file", i.sha256]
        if isinstance(i, FileInput)
        else [i.role, "step", i.request_sha256]
        for i in request.inputs
    ]
    body = {
        "v": HASH_VERSION,
        "provider": provider,
        "op": request.op,
        "params": dict(request.params),
        "inputs": sorted(inputs),
    }
    try:
        text = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as error:
        raise BadInput(f"step parameters are not plain JSON: {error}") from error
    return hashlib.sha256(text.encode()).hexdigest()


def idempotency_key(digest: str, generation: int = 0) -> str:
    if generation < 0:
        raise BadInput("generation must not be negative")
    return f"t3b-{digest[:40]}-{generation}"
