"""Core data types. Plain frozen dataclasses; no I/O."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_PROVIDER = "studio"
DEFAULT_FAMILY = "hd"
DEFAULT_FORMATS = ("glb",)
# What "default" means. The lock always records the explicit version (R-13).
DEFAULT_MODEL_VERSIONS = {"hd": "v3.1-20260211", "smart_mesh": "Nexus-v1.0-20260214"}


@dataclass(frozen=True)
class InputFile:
    path: Path
    sha256: str
    bytes: int


@dataclass(frozen=True)
class Source:
    kind: str  # "prompt" | "image" | "views" | "import"
    prompt: str | None = None
    files: Mapping[str, InputFile] = field(default_factory=dict)  # by role: image, front, ...


@dataclass(frozen=True)
class Animation:
    preset: str | None = None
    text: str | None = None
    seconds: float | None = None


@dataclass(frozen=True)
class Asset:
    id: str
    source: Source
    provider: str
    family: str
    model_version: str
    formats: tuple[str, ...]
    texture: Mapping[str, Any] | None = None
    parts: Mapping[str, Any] | None = None
    segment: Mapping[str, Any] | None = None
    complete: bool = False
    lowpoly: Mapping[str, Any] | None = None
    remesh: Mapping[str, Any] | None = None
    uv: bool = False
    rig: Mapping[str, Any] | None = None
    animations: tuple[Animation, ...] = ()
    gates: tuple[str, ...] = ()


@dataclass(frozen=True)
class Manifest:
    output_root: Path
    assets: tuple[Asset, ...]
    max_credits: int | None = None


@dataclass(frozen=True)
class FileInput:
    """A local file fed to a step. Identified by content; the path is only where to read it."""

    role: str
    path: str
    sha256: str


@dataclass(frozen=True)
class StepInput:
    """The result of an earlier step, identified by that step's request hash."""

    role: str
    request_sha256: str


InputRef = FileInput | StepInput


@dataclass(frozen=True)
class StepRequest:
    op: str
    params: Mapping[str, Any]
    inputs: tuple[InputRef, ...] = ()
