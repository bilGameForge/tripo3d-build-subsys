import json

import pytest

from tripo3d_build.cli import main


def test_stub_says_not_implemented(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["build", "x.toml", "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["error"]["code"] == "NOT_IMPLEMENTED"
