"""Sort files in a folder into category subfolders, with preview as the default."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


CATEGORIES = {
    "Images": {".avif", ".bmp", ".gif", ".heic", ".jpeg", ".jpg", ".png", ".svg", ".tif", ".tiff", ".webp"},
    "Documents": {
        ".csv", ".doc", ".docx", ".md", ".odt", ".pdf", ".ppt", ".pptx", ".rtf",
        ".txt", ".xls", ".xlsx",
    },
    "Audio": {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav", ".wma"},
    "Video": {".avi", ".m4v", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm", ".wmv"},
    "Archives": {".7z", ".bz2", ".gz", ".rar", ".tar", ".tgz", ".xz", ".zip", ".zst"},
}


def category_for(path: Path) -> str | None:
    """Return the category for a file, or None when it has no extension."""
    suffix = path.suffix.lower()
    if not suffix:
        return None
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Other"


def available_destination(path: Path, reserved: set[str]) -> Path:
    """Choose a destination that does not overwrite an existing or planned file."""
    candidate = path
    index = 2
    while candidate.exists() or str(candidate).casefold() in reserved:
        candidate = path.with_name(f"{path.stem}_{index}{path.suffix}")
        index += 1
    reserved.add(str(candidate).casefold())
    return candidate


def plan_moves(folder: Path) -> list[tuple[Path, Path]]:
    """Build a stable move plan for regular files directly inside folder."""
    reserved: set[str] = set()
    plan = []
    for source in sorted(folder.iterdir(), key=lambda item: item.name.casefold()):
        if source.is_symlink() or not source.is_file():
            continue
        category = category_for(source)
        if category is None:
            continue
        destination = available_destination(folder / category / source.name, reserved)
        plan.append((source, destination))
    return plan


def organize(folder: Path, apply: bool) -> int:
    """Print the plan and optionally move files. Return the number of failures."""
    if not folder.exists() or not folder.is_dir():
        print(f"Error: folder does not exist or is not a directory: {folder}", file=sys.stderr)
        return 1

    unsafe_categories = [
        folder / category
        for category in [*CATEGORIES, "Other"]
        if (folder / category).is_symlink()
        or ((folder / category).exists() and not (folder / category).is_dir())
    ]
    if unsafe_categories:
        names = ", ".join(path.name for path in unsafe_categories)
        print(f"Error: category path is not a normal directory: {names}", file=sys.stderr)
        return 1

    plan = plan_moves(folder)
    if not plan:
        print("No files with extensions to organize.")
        return 0

    for source, destination in plan:
        print(f"{source.name} -> {destination.parent.name}/{destination.name}")

    if not apply:
        print(f"\nPreview only: {len(plan)} move(s). Re-run with --apply to make these changes.")
        return 0

    failures = 0
    for source, destination in plan:
        try:
            destination.parent.mkdir(exist_ok=True)
            if destination.parent.is_symlink():
                raise OSError(f"category folder is a symbolic link: {destination.parent}")
            # Recheck at move time in case another process created the name after planning.
            destination = available_destination(destination, set())
            shutil.move(str(source), str(destination))
        except OSError as error:
            failures += 1
            print(f"Could not move {source.name}: {error}", file=sys.stderr)

    moved = len(plan) - failures
    print(f"\nFinished: {moved} moved, {failures} failed.")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Sort files into folders by file extension.")
    parser.add_argument("folder", type=Path, help="folder whose immediate files should be sorted")
    parser.add_argument("--apply", action="store_true", help="perform the moves; without this, only preview them")
    arguments = parser.parse_args()
    return organize(arguments.folder.expanduser(), arguments.apply)


if __name__ == "__main__":
    raise SystemExit(main())
