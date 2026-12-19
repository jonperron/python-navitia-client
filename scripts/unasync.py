"""Generate the sync clients from their async sources in navitia_client/client/aio.

Each aio/<path>.py module (__init__.py excepted) is rewritten to
navitia_client/client/<path>.py. Edit the aio sources, never the generated files.

Usage: python3 scripts/unasync.py [--check]
--check writes nothing and exits 1, printing the diff, if a generated file differs.

The output is not reformatted: dropping "async"/"await " shortens lines, so if
ruff-format wants to join a wrapped call in a generated file, add a magic
trailing comma to that call in the aio source.
"""

import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENT_DIR = ROOT / "navitia_client" / "client"
AIO_DIR = CLIENT_DIR / "aio"

REPLACEMENTS = [
    (r"\basync def\b", "def"),
    (r"\bawait ", ""),
    (r"\basync with\b", "with"),
    (r"\bAsync([A-Z]\w*)", r"\1"),  # AsyncClient, AsyncApiBaseClient...
    (r"\b__aenter__\b", "__enter__"),
    (r"\b__aexit__\b", "__exit__"),
    (r"\baclose\b", "close"),
    (r"\bnavitia_client\.client\.aio\.", "navitia_client.client."),
]


def unasync(source: str) -> str:
    for pattern, replacement in REPLACEMENTS:
        source = re.sub(pattern, replacement, source)
    return source


def main(check: bool) -> int:
    stale = 0
    for aio_path in sorted(AIO_DIR.rglob("*.py")):
        if aio_path.name == "__init__.py":
            continue
        sync_path = CLIENT_DIR / aio_path.relative_to(AIO_DIR)
        expected = unasync(aio_path.read_text())
        current = sync_path.read_text() if sync_path.exists() else ""
        if expected == current:
            continue
        stale += 1
        if check:
            sys.stdout.writelines(
                difflib.unified_diff(
                    current.splitlines(keepends=True),
                    expected.splitlines(keepends=True),
                    str(sync_path.relative_to(ROOT)),
                    f"generated from {aio_path.relative_to(ROOT)}",
                )
            )
        else:
            sync_path.parent.mkdir(parents=True, exist_ok=True)
            sync_path.write_text(expected)
            print(f"wrote {sync_path}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:] == ["--check"]))
