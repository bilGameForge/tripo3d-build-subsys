"""Command line entry. A stub until spec/07-plan.md T5."""

import json
import sys

from tripo3d_build import __version__


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--version"]:
        print(__version__)
        return 0
    message = "tripo3d-build is not implemented yet; see spec/07-plan.md"
    if "--json" in args:
        error = {"code": "NOT_IMPLEMENTED", "message": message}
        print(json.dumps({"ok": False, "data": None, "error": error, "next": []}))
    else:
        print(message, file=sys.stderr)
    return 1
