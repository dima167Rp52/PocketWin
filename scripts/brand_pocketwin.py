#!/usr/bin/env python3
"""Brand the Winlator engine as PocketWin without changing its Java namespace.

Winlator's Java classes intentionally remain in com.winlator, while Android's
installed application ID and runtime-private paths use com.pocketwin. Keeping
those concepts separate avoids changing dozens of Java package declarations.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


APP_NAME_PATTERN = re.compile(
    r'(<string\s+name="app_name">).*?(</string>)',
    flags=re.DOTALL,
)


def replace_once(path: Path, old: str, new: str) -> None:
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    content = path.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise SystemExit(
            f"Expected exactly one occurrence of {old!r} in {path}, found {count}"
        )
    path.write_text(content.replace(old, new, 1), encoding="utf-8")


def replace_in_file(path: Path, old: str, new: str) -> None:
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    content = path.read_text(encoding="utf-8")
    if old not in content:
        raise SystemExit(f"Expected text {old!r} was not found in {path}")
    path.write_text(content.replace(old, new), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--engine-dir",
        type=Path,
        default=Path("engine"),
        help="Path to the checked-out Winlator repository",
    )
    args = parser.parse_args()

    module_dir = args.engine_dir / "app" / "app"
    resources_dir = module_dir / "src" / "main" / "res"
    if not resources_dir.is_dir():
        raise SystemExit(f"Android resources directory not found: {resources_dir}")

    # Change visible app labels in every translation.
    patched_locales = []
    for strings_file in sorted(resources_dir.glob("values*/strings.xml")):
        source = strings_file.read_text(encoding="utf-8")
        updated, count = APP_NAME_PATTERN.subn(
            r"\1PocketWin\2",
            source,
            count=1,
        )
        if count:
            strings_file.write_text(updated, encoding="utf-8")
            patched_locales.append(strings_file)

    if not patched_locales:
        raise SystemExit("No app_name string was found in Android string resources")

    # Give PocketWin its own Android package identity while keeping the Java
    # namespace com.winlator so existing imports and generated R references work.
    replace_once(
        module_dir / "build.gradle",
        "applicationId 'com.winlator'",
        "applicationId 'com.pocketwin'",
    )

    main_dir = module_dir / "src" / "main"
    replace_once(
        main_dir / "AndroidManifest.xml",
        'android:authorities="com.winlator.FileProvider"',
        'android:authorities="com.pocketwin.FileProvider"',
    )

    # FileProvider authority must match AndroidManifest.xml.
    replace_once(
        main_dir / "java" / "com" / "winlator" / "core" / "FileUtils.java",
        '"com.winlator.FileProvider"',
        '"com.pocketwin.FileProvider"',
    )

    # Native services and one Java helper use explicit app-private paths.
    private_path_files = [
        main_dir / "java" / "com" / "winlator" / "core" / "AppUtils.java",
        main_dir / "cpp" / "winlator" / "include" / "winlator.h",
        main_dir / "cpp" / "vortekrenderer" / "include" / "vortek.h",
        main_dir / "cpp" / "gladiorenderer" / "include" / "gladio.h",
    ]
    for path in private_path_files:
        replace_in_file(path, "/data/data/com.winlator/", "/data/data/com.pocketwin/")

    for path in patched_locales:
        print(f"Application label changed to PocketWin: {path}")
    print("Android application ID changed to com.pocketwin.")
    print("Java source namespace remains com.winlator for engine compatibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
