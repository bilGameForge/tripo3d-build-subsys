"""H1 from spec/06-test-matrix.md, plus the idempotency key (R-51)."""

import pytest

from tripo3d_build.core.hashing import idempotency_key, request_hash
from tripo3d_build.errors import BadInput
from tripo3d_build.models import FileInput, StepInput, StepRequest

SHA_A, SHA_B = "a" * 64, "b" * 64


def req(**changes: object) -> StepRequest:
    base: dict[str, object] = {
        "op": "image_to_model",
        "params": {"texture": True, "model_version": "v3.1-20260211"},
        "inputs": (FileInput("image", "ref.png", SHA_A),),
    }
    return StepRequest(**(base | changes))  # type: ignore[arg-type]


def test_stable_across_key_order_and_input_path() -> None:
    swapped = req(
        params={"model_version": "v3.1-20260211", "texture": True},
        inputs=(FileInput("image", "/elsewhere/renamed.png", SHA_A),),
    )
    assert request_hash("studio", swapped) == request_hash("studio", req())


@pytest.mark.parametrize(
    "other",
    [
        req(op="text_to_model"),
        req(params={"texture": False, "model_version": "v3.1-20260211"}),
        req(inputs=(FileInput("image", "ref.png", SHA_B),)),
        req(inputs=(FileInput("front", "ref.png", SHA_A),)),
        req(inputs=(StepInput("image", SHA_A),)),
    ],
)
def test_changes_with_content(other: StepRequest) -> None:
    assert request_hash("studio", other) != request_hash("studio", req())


def test_provider_is_part_of_the_hash() -> None:
    assert request_hash("studio", req()) != request_hash("fake", req())


def test_hash_is_pinned() -> None:
    # A change here silently re-bills every completed step: bump the hash version deliberately.
    assert (
        request_hash("studio", req())
        == "25b93ee5f8cd9ddcc178be84836e7d648e8207784bd3f12cfc40ef2582160579"
    )


def test_unserialisable_params_are_refused() -> None:
    with pytest.raises(BadInput):
        request_hash("studio", req(params={"faces": float("nan")}))


def test_idempotency_key() -> None:
    digest = request_hash("studio", req())
    assert idempotency_key(digest) == f"t3b-{digest[:40]}-0"
    assert idempotency_key(digest, 1) != idempotency_key(digest, 0)
    assert len(idempotency_key(digest, 999999)) <= 128
    with pytest.raises(BadInput):
        idempotency_key(digest, -1)
