#!/usr/bin/env python3
"""Apply PocketWin's display name to all Winlator Android string resources.

The upstream Java namespace and application ID are intentionally kept as
com.winlator for this first build: native code contains fixed internal paths
that use that package name. Changing only the visible app label is safe.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


APP_NAME_PATTERN = re.compile(
    r'(<string\\s+name="app_name">).*?(</string>)',
    flags=re.DOTALL,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--engine-dir",
        type=Path,
        default=Path("engine"),
        help="Path to the checked-out Winlator repository",
    )
    args = parser.parse_args()

    resources_dir = args.engine_dir / "app" / "app" / "src" / "main" / "res"
    if not resources_dir.is_dir():
        raise SystemExit(f"Android resources directory not found: {resources_dir}")

    patched_files = []
    for strings_file in sorted(resources_dir.glob("values*/strings.xml")):
        source = strings_file.read_text(encoding="utf-8")
        updated, count = APP_NAME_PATTERN.subn(
            r"\\1PocketWin\\2",
            source,
            count=1,
        )
        if count:
            strings_file.write_text(updated, encoding="utf-8")
            patched_files.append(strings_file)

    if not patched_files:
        raise SystemExit(
            "No app_name string was found in Android values*/strings.xml files"
        )

    for path in patched_files:
        print(f"Application label changed to PocketWin: {path}")
    print("Native package paths were left unchanged for engine compatibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
