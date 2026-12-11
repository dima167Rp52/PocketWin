#!/usr/bin/env python3
"""Apply PocketWin's display name to a checked-out Winlator source tree.

The upstream Java namespace and application ID are intentionally kept as
com.winlator for this first build: the native engine contains fixed internal
paths that use that package name. Changing only the Android label is safe.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--engine-dir",
        type=Path,
        default=Path("engine"),
        help="Path to the checked-out Winlator repository",
    )
    args = parser.parse_args()

    strings_file = (
        args.engine_dir
        / "app"
        / "app"
        / "src"
        / "main"
        / "res"
        / "values"
        / "strings.xml"
    )

    if not strings_file.is_file():
        raise SystemExit(f"Winlator strings.xml not found: {strings_file}")

    source = strings_file.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'(<string\\s+name="app_name">).*?(</string>)',
        r"\\1PocketWin\\2",
        source,
        count=1,
    )

    if count != 1:
        raise SystemExit(
            "Could not safely find exactly one app_name string in "
            f"{strings_file}"
        )

    strings_file.write_text(updated, encoding="utf-8")
    print(f"Application label changed to PocketWin: {strings_file}")
    print("Native package paths were left unchanged for engine compatibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
