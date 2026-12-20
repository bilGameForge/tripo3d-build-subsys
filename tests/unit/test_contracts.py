import json
import tomllib
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = sorted((ROOT / "schemas").glob("*.json"))
MANIFEST = Draft202012Validator(json.loads((ROOT / "schemas/manifest.v1.json").read_text()))


def example() -> dict:
    return tomllib.loads((ROOT / "examples/models.toml").read_text())


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.name)
def test_schema_is_valid(path: Path) -> None:
    Draft202012Validator.check_schema(json.loads(path.read_text()))


def test_example_manifest_matches_schema() -> None:
    MANIFEST.validate(example())


@pytest.mark.parametrize(
    "change",
    [{"image": "a.png"}, {"id": "../x"}, {"surprise": 1}],
    ids=["two-sources", "bad-id", "unknown-key"],
)
def test_manifest_rejects(change: dict) -> None:
    data = example()
    data["asset"][0].update(change)
    assert not MANIFEST.is_valid(data)
