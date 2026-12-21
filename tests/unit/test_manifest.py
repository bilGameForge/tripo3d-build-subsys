"""M1 (shape) and M2 (order rules) from spec/06-test-matrix.md."""

import json
from pathlib import Path
from typing import Any

import pytest

from tripo3d_build.core.manifest import load_manifest, parse_manifest
from tripo3d_build.errors import BadInput, NotFound

ROOT = Path(__file__).resolve().parents[2]
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 16
GLB = b"glTF" + b"0" * 16


@pytest.fixture
def base(tmp_path: Path) -> Path:
    (tmp_path / "ref.png").write_bytes(PNG)
    (tmp_path / "in.glb").write_bytes(GLB)
    (tmp_path / "fake.png").write_bytes(b"not an image")
    return tmp_path


def data(*assets: dict[str, Any], **top: Any) -> dict[str, Any]:
    default = [{"id": "crate", "prompt": "a crate"}]
    return {"schema": 1, "output_root": "out", "asset": list(assets) or default, **top}


def asset(**keys: Any) -> dict[str, Any]:
    out = {"id": "a", "prompt": "p", **keys}
    if {"image", "views", "import"} & keys.keys():
        out.pop("prompt")
    return out


def test_example_loads() -> None:
    manifest = load_manifest(ROOT / "examples/models.toml")
    assert [a.id for a in manifest.assets] == ["crate", "scout"]
    scout = manifest.assets[1]
    assert scout.source.kind == "image"
    assert scout.source.files["image"].path == ROOT / "examples/refs/scout.png"
    assert len(scout.source.files["image"].sha256) == 64
    assert scout.formats == ("glb", "fbx")
    assert manifest.output_root == ROOT / "examples/output"
    assert manifest.max_credits == 200


def test_defaults_resolve_to_explicit_model_version(base: Path) -> None:
    manifest = parse_manifest(
        data(
            asset(id="a"),
            asset(id="b", family="smart_mesh"),
            asset(id="c", model_version="default"),
            defaults={"family": "hd", "model_version": "v2.5-20250123"},
        ),
        base,
    )
    a, b, c = manifest.assets
    assert (a.provider, a.family, a.model_version) == ("studio", "hd", "v2.5-20250123")
    assert b.model_version == "Nexus-v1.0-20260214"  # an hd default must not leak across families
    assert c.model_version == "v3.1-20260211"


@pytest.mark.parametrize(
    "bad",
    [
        data(asset(surprise=1)),
        data(asset(id="../x")),
        data(asset(id="A")),
        data(asset(image="ref.png") | {"prompt": "p"}),
        data({"id": "a"}),
        data(*[asset(id=f"a{i}") for i in range(501)]),
        data(asset(), asset()),
        data(asset(), schema=2),
    ],
    ids=[
        "unknown-key",
        "traversal-id",
        "upper-id",
        "two-sources",
        "no-source",
        "too-many",
        "duplicate-id",
        "schema-version",
    ],
)
def test_bad_shape_is_rejected(base: Path, bad: dict[str, Any]) -> None:
    with pytest.raises(BadInput):
        parse_manifest(bad, base)


TEX = {"quality": "standard"}
RIG = {"topology": "biped"}


@pytest.mark.parametrize(
    ("keys", "needle"),
    [
        ({"remesh": {"faces": 1000}, "texture": TEX}, "untextured"),
        ({"remesh": {"faces": 1000}, "segment": {"granularity": "simple"}}, "unsegmented"),
        ({"remesh": {"faces": 1000}, "lowpoly": {"faces": 1000}}, "not both"),
        ({"parts": {"granularity": "simple"}, "texture": TEX}, "untextured"),
        ({"parts": {"granularity": "simple"}, "family": "smart_mesh"}, "hd"),
        ({"parts": {"granularity": "simple"}, "import": "in.glb"}, "generated"),
        ({"complete": True}, "segment"),
        ({"animations": ["preset:biped:walk"]}, "rig"),
        ({"animations": ["preset:biped:walk"], "rig": RIG, "formats": ["obj"]}, "glb, fbx or usdz"),
        ({"texture": {"mode": "native", "quality": "detailed"}}, "native"),
        ({"texture": {"mode": "native", "upscale": "extreme"}}, "native"),
        ({"texture": {"mode": "native"}, "family": "smart_mesh"}, "hd"),
        ({"texture": {"quality": "extreme", "upscale": "detailed"}}, "upscale"),
        ({"gates": ["texture"]}, "texture"),
        ({"lowpoly": {"faces": 20001}}, "20000"),
        ({"lowpoly": {"faces": 10001, "quad": True}}, "10000"),
        ({"family": "smart_mesh", "model_version": "v3.1-20260211"}, "family"),
        ({"model_version": "Nexus-v1.0-20260214"}, "family"),
    ],
)
def test_order_rules(base: Path, keys: dict[str, Any], needle: str) -> None:
    with pytest.raises(BadInput, match=needle):
        parse_manifest(data(asset(**keys)), base)


@pytest.mark.parametrize(
    "keys",
    [
        {"remesh": {"faces": 1000, "quad": True}, "rig": RIG},
        {"segment": {"granularity": "simple"}, "complete": True, "texture": TEX, "uv": True},
        {"parts": {"granularity": "detailed"}, "complete": True},
        {"rig": RIG, "animations": ["preset:biped:walk", {"text": "waves", "seconds": 3}]},
        {"texture": {"mode": "traditional", "quality": "standard", "upscale": "detailed"}},
        {"import": "in.glb", "texture": TEX},
        {"views": {"front": "ref.png", "back": "ref.png"}},
    ],
)
def test_allowed_combinations(base: Path, keys: dict[str, Any]) -> None:
    parse_manifest(data(asset(**keys)), base)


@pytest.mark.parametrize(
    ("keys", "error"),
    [
        ({"image": "missing.png"}, NotFound),
        ({"image": "../ref.png"}, BadInput),
        ({"image": "/etc/hosts"}, BadInput),
        ({"image": "fake.png"}, BadInput),
        ({"image": "in.glb"}, BadInput),
        ({"import": "ref.png"}, BadInput),
    ],
)
def test_input_files(base: Path, keys: dict[str, Any], error: type[Exception]) -> None:
    with pytest.raises(error):
        parse_manifest(data(asset(**keys)), base)


def test_symlink_out_of_manifest_dir_is_rejected(base: Path, tmp_path_factory: Any) -> None:
    outside = tmp_path_factory.mktemp("outside") / "secret.png"
    outside.write_bytes(PNG)
    (base / "link.png").symlink_to(outside)
    with pytest.raises(BadInput):
        parse_manifest(data(asset(image="link.png")), base)


@pytest.mark.parametrize("text", ["schema = ", "\x00"])
def test_broken_toml(tmp_path: Path, text: str) -> None:
    path = tmp_path / "m.toml"
    path.write_text(text)
    with pytest.raises(BadInput):
        load_manifest(path)


def test_errors_carry_a_code_and_exit_status(tmp_path: Path) -> None:
    with pytest.raises(NotFound) as caught:
        load_manifest(tmp_path / "none.toml")
    assert (caught.value.code, caught.value.exit_code) == ("NOT_FOUND", 3)
    assert json.dumps(caught.value.as_dict())
