"""Load a manifest: TOML -> schema check -> order rules -> typed, content-hashed Manifest.

No network. Reads only the manifest and the input files inside its directory.
"""

import hashlib
import json
import tomllib
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from tripo3d_build.errors import BadInput, NotFound
from tripo3d_build.models import (
    DEFAULT_FAMILY,
    DEFAULT_FORMATS,
    DEFAULT_MODEL_VERSIONS,
    DEFAULT_PROVIDER,
    Animation,
    Asset,
    InputFile,
    Manifest,
    Source,
)

MIB = 1024 * 1024
IMAGE_LIMIT, MODEL_LIMIT = 20 * MIB, 100 * MIB  # Studio upload grant limits


@cache
def _validator() -> Draft202012Validator:
    package = Path(__file__).resolve().parents[1]
    path = package / "schemas/manifest.v1.json"  # installed wheel
    if not path.is_file():
        path = package.parents[1] / "schemas/manifest.v1.json"  # source checkout
    return Draft202012Validator(json.loads(path.read_text()))


def load_manifest(path: str | Path) -> Manifest:
    path = Path(path)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise NotFound(f"no such manifest: {path.name}") from error
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise BadInput(f"{path.name} is not valid TOML: {error}") from error
    return parse_manifest(data, path.resolve().parent)


def parse_manifest(data: Mapping[str, Any], base: Path) -> Manifest:
    base = base.resolve()
    errors = sorted(_validator().iter_errors(dict(data)), key=lambda e: str(list(e.path)))
    if errors:
        first = errors[0]
        where = ".".join(str(part) for part in first.path) or "manifest"
        raise BadInput(f"{where}: {first.message[:300]}", problems=len(errors))

    defaults = data.get("defaults", {})
    assets: list[Asset] = []
    seen: set[str] = set()
    for raw in data["asset"]:
        if raw["id"] in seen:
            raise BadInput(f"duplicate asset id {raw['id']!r}")
        seen.add(raw["id"])
        assets.append(_asset(raw, defaults, base))
    return Manifest(
        output_root=(base / data["output_root"]).resolve(),
        assets=tuple(assets),
        max_credits=data.get("max_credits"),
    )


def _asset(raw: Mapping[str, Any], defaults: Mapping[str, Any], base: Path) -> Asset:
    name = raw["id"]
    family = raw.get("family", defaults.get("family", DEFAULT_FAMILY))
    version = raw.get("model_version")
    if version is None and defaults.get("family", DEFAULT_FAMILY) == family:
        version = defaults.get("model_version")
    if version in (None, "default"):
        version = DEFAULT_MODEL_VERSIONS[family]
    formats = tuple(raw.get("formats", defaults.get("formats", DEFAULT_FORMATS)))
    _check_order(name, raw, family, version, formats)
    return Asset(
        id=name,
        source=_source(name, raw, base),
        provider=raw.get("provider", defaults.get("provider", DEFAULT_PROVIDER)),
        family=family,
        model_version=version,
        formats=formats,
        texture=raw.get("texture"),
        parts=raw.get("parts"),
        segment=raw.get("segment"),
        complete=raw.get("complete", False),
        lowpoly=raw.get("lowpoly"),
        remesh=raw.get("remesh"),
        uv=raw.get("uv", False),
        rig=raw.get("rig"),
        animations=tuple(
            Animation(preset=a) if isinstance(a, str) else Animation(**a)
            for a in raw.get("animations", ())
        ),
        gates=tuple(raw.get("gates", ())),
    )


def _check_order(
    name: str, raw: Mapping[str, Any], family: str, version: str, formats: tuple[str, ...]
) -> None:
    """Rules from spec/01 that Tripo would otherwise reject after earlier steps were paid for."""

    def refuse(reason: str) -> None:
        raise BadInput(f"asset {name!r}: {reason}", asset=name)

    texture = raw.get("texture")
    parts, segment = raw.get("parts"), raw.get("segment")
    remesh, lowpoly = raw.get("remesh"), raw.get("lowpoly")

    if version.startswith("Nexus-") != (family == "smart_mesh"):
        refuse(f"model_version {version!r} does not belong to family {family!r}")
    if remesh is not None:
        if lowpoly is not None:
            refuse("use remesh or lowpoly, not both")
        if texture is not None:
            refuse("remesh needs an untextured model; use lowpoly")
        if parts is not None or segment is not None:
            refuse("remesh needs an unsegmented model; use lowpoly")
    if parts is not None:
        if "import" in raw:
            refuse("parts only applies to generated models; use segment")
        if family != "hd":
            refuse("parts needs family hd")
        if texture is not None:
            refuse("parts needs an untextured model")
    if raw.get("complete") and parts is None and segment is None:
        refuse("complete needs segment or parts")
    if lowpoly is not None:
        limit = 10000 if lowpoly.get("quad") else 20000
        if lowpoly["faces"] > limit:
            refuse(f"lowpoly allows at most {limit} faces here")
    if texture is not None and "mode" in texture and family != "hd":
        refuse("texture mode needs family hd")
    tex = texture or {}
    if tex.get("mode") == "native" and (
        tex.get("quality", "standard") != "standard" or "upscale" in tex
    ):
        refuse("native texture mode is 2K only and cannot be upscaled")
    if texture is not None and "upscale" in texture:
        rank = {"standard": 0, "detailed": 1, "extreme": 2}
        if rank[texture["upscale"]] <= rank[texture.get("quality", "standard")]:
            refuse("texture upscale must be higher than texture quality")
    if raw.get("animations"):
        if raw.get("rig") is None:
            refuse("animations need a rig")
        if not {"glb", "fbx", "usdz"} & set(formats):
            refuse("animations are only baked into glb, fbx or usdz; add one to formats")
    if "texture" in raw.get("gates", ()) and texture is None:
        refuse("a texture gate needs texture")


def _source(name: str, raw: Mapping[str, Any], base: Path) -> Source:
    if "prompt" in raw:
        return Source("prompt", prompt=raw["prompt"])
    if "views" in raw:
        files = {role: _input(name, value, base, "image") for role, value in raw["views"].items()}
        return Source("views", files=files)
    kind = "image" if "image" in raw else "import"
    expect = "image" if kind == "image" else "model"
    return Source(kind, files={kind: _input(name, raw[kind], base, expect)})


def _looks_right(suffix: str, head: bytes, kind: str) -> bool:
    if kind == "image":
        if suffix == ".png":
            return head.startswith(b"\x89PNG\r\n\x1a\n")
        if suffix in (".jpg", ".jpeg"):
            return head.startswith(b"\xff\xd8\xff")
        return suffix == ".webp" and head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if suffix == ".glb":
        return head.startswith(b"glTF")
    return suffix in (".fbx", ".obj", ".stl")  # no reliable magic for the text variants


def _input(name: str, value: str, base: Path, kind: str) -> InputFile:
    """R-14: inputs stay inside the manifest directory, after following symlinks."""

    def refuse(reason: str) -> None:
        raise BadInput(f"asset {name!r}: {value!r} {reason}", asset=name)

    try:
        path = (base / value).resolve()
    except (OSError, ValueError):
        refuse("is not a usable path")
    if not path.is_relative_to(base):
        refuse("is outside the manifest directory")
    if not path.is_file():
        raise NotFound(f"asset {name!r}: no such input file {value!r}", asset=name)
    limit = IMAGE_LIMIT if kind == "image" else MODEL_LIMIT
    size = path.stat().st_size
    if not 0 < size <= limit:
        refuse(f"must be 1 byte to {limit // MIB} MiB")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        head = handle.read(16)
        digest.update(head)
        while chunk := handle.read(MIB):
            digest.update(chunk)
    if not _looks_right(path.suffix.lower(), head, kind):
        refuse(f"is not a supported {kind} file")
    return InputFile(path, digest.hexdigest(), size)
