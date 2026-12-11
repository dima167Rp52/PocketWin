#!/usr/bin/env python3
"""Brand the Winlator engine as PocketWin and expose larger GPU memory limits.

The upstream Java namespace intentionally remains com.winlator. The Android
application ID and runtime-private paths use com.pocketwin.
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


def extend_memory_choices(arrays_file: Path) -> None:
    """Add optional 16/20 GB values to GPU memory settings."""
    if not arrays_file.is_file():
        raise SystemExit(f"Android arrays resource not found: {arrays_file}")

    content = arrays_file.read_text(encoding="utf-8")
    for array_name in ("max_device_memory_entries", "video_memory_size_entries"):
        pattern = re.compile(
            rf'(<string-array\s+name="{re.escape(array_name)}"[^>]*>)(.*?)(</string-array>)',
            flags=re.DOTALL,
        )
        match = pattern.search(content)
        if not match:
            raise SystemExit(f"Could not find string-array {array_name!r}")

        body = match.group(2)
        additions = []
        for size in ("16 GB", "20 GB"):
            if f"<item>{size}</item>" not in body:
                additions.append(f"        <item>{size}</item>")

        if additions:
            new_body = body.rstrip() + "\\n" + "\\n".join(additions) + "\\n    "
            content = content[:match.start(2)] + new_body + content[match.end(2):]

    arrays_file.write_text(content, encoding="utf-8")
    print("Added optional 16 GB and 20 GB GPU memory values.")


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
    main_dir = module_dir / "src" / "main"
    resources_dir = main_dir / "res"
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

    # Increase available GPU memory limit choices, not physical Android RAM.
    extend_memory_choices(resources_dir / "values" / "arrays.xml")

    # Give PocketWin its own Android package identity while keeping the Java
    # namespace com.winlator so existing imports and generated R references work.
    replace_once(
        module_dir / "build.gradle",
        "applicationId 'com.winlator'",
        "applicationId 'com.pocketwin'",
    )

    replace_once(
        main_dir / "AndroidManifest.xml",
        'android:authorities="com.winlator.FileProvider"',
        'android:authorities="com.pocketwin.FileProvider"',
    )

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
    print("20 GB is an optional GPU-memory setting, not extra physical RAM.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
