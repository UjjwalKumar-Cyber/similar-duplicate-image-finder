#!/usr/bin/env python3
"""
Find similar-looking duplicate images on macOS and move duplicates safely.

Author/Maker:
    Ujjwal Kumar

Installation:
    pip3 install pillow imagehash tqdm

Run:
    python3 find_similar_duplicate_images.py

What it does:
    - Asks for a source folder.
    - Asks for a destination folder for duplicates.
    - Asks for a similarity scale from 1 to 6.
    - Scans JPG, JPEG, PNG, and WEBP files in the source folder.
    - Keeps the first image it sees and moves later similar images.
    - Never deletes files.
    - Avoids overwriting files in the duplicates folder.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Optional

try:
    from PIL import Image, ImageFile, ImageStat, UnidentifiedImageError
    import imagehash
    from tqdm import tqdm
except ImportError as exc:
    print("\nMissing required package:", exc.name)
    print("\nPlease install the required packages with:")
    print("    pip3 install pillow imagehash tqdm\n")
    sys.exit(1)


ImageFile.LOAD_TRUNCATED_IMAGES = True

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

USE_COLOR = sys.stdout.isatty()
COLORS = {
    "cyan": "\033[96m",
    "blue": "\033[94m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "red": "\033[91m",
    "magenta": "\033[95m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "reset": "\033[0m",
}

# imagehash.phash returns a 64-bit hash by default. A lower threshold is stricter.
# colorhash adds a second perceptual check so flat images with different colors
# are not treated as duplicates just because their structure is identical.
SIMILARITY_THRESHOLDS = {
    1: {"phash": 2, "colorhash": 0, "color_distance": 8},
    2: {"phash": 5, "colorhash": 1, "color_distance": 18},
    3: {"phash": 8, "colorhash": 2, "color_distance": 35},
    4: {"phash": 12, "colorhash": 3, "color_distance": 55},
    5: {"phash": 16, "colorhash": 4, "color_distance": 85},
    6: {"phash": 22, "colorhash": 6, "color_distance": 130},
}

SCALE_LABELS = {
    1: "very strict, almost exact duplicates only",
    2: "strict similar images",
    3: "moderately similar",
    4: "similar-looking",
    5: "aggressive similar detection",
    6: "very aggressive, may catch different images too",
}


def colorize(text: str, color: str) -> str:
    if not USE_COLOR:
        return text
    return f"{COLORS[color]}{text}{COLORS['reset']}"


def print_header() -> None:
    line = "=" * 58
    print()
    print(colorize(line, "cyan"))
    print(colorize("  Similar Duplicate Image Finder", "bold"))
    print(colorize("  Clean image folders without deleting anything", "green"))
    print(colorize(line, "cyan"))


def print_step(number: int, text: str) -> None:
    print()
    print(colorize(f"[{number}] {text}", "cyan"))


def print_success(text: str) -> None:
    print(colorize(text, "green"))


def print_warning(text: str) -> None:
    print(colorize(text, "yellow"))


def print_error(text: str) -> None:
    print(colorize(text, "red"))


def clean_dragged_path(raw_path: str) -> Optional[Path]:
    """Clean a path pasted or drag-and-dropped into macOS Terminal."""
    path = raw_path.strip()

    if not path:
        return None

    # Terminal drag-and-drop often adds quotes or backslash-escaped spaces.
    if (path.startswith('"') and path.endswith('"')) or (
        path.startswith("'") and path.endswith("'")
    ):
        path = path[1:-1]

    path = path.replace("\\ ", " ")
    path = path.replace("\\(", "(").replace("\\)", ")")
    path = path.replace("\\[", "[").replace("\\]", "]")
    path = path.replace("\\&", "&")

    return Path(path).expanduser().resolve()


def ask_for_folder(prompt: str, must_exist: bool) -> Path:
    while True:
        print()
        folder = clean_dragged_path(input(prompt))

        if folder is None:
            print_warning("Please enter or drag-and-drop a folder path.")
            continue

        if must_exist:
            if folder.is_dir():
                return folder
            print_error(f"That folder does not exist:\n{folder}")
            continue

        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print_error(f"Could not create or access that folder:\n{folder}\nReason: {exc}")
            continue

        if folder.is_dir():
            return folder

        print_error(f"That path is not a folder:\n{folder}")


def ask_for_similarity_scale() -> tuple[int, dict[str, int]]:
    print_step(3, "Choose how strict the matching should be")
    print(colorize("+-------+---------------------------------------------------+", "magenta"))
    print(colorize("| Scale | Meaning                                           |", "magenta"))
    print(colorize("+-------+---------------------------------------------------+", "magenta"))
    for scale, label in SCALE_LABELS.items():
        print(f"|   {scale}   | {label:<49} |")
    print(colorize("+-------+---------------------------------------------------+", "magenta"))

    while True:
        choice = input("\nType a number from 1 to 6: ").strip()
        try:
            scale = int(choice)
        except ValueError:
            print_warning("Please type a whole number from 1 to 6.")
            continue

        thresholds = SIMILARITY_THRESHOLDS.get(scale)
        if thresholds is None:
            print_warning("Please choose a number from 1 to 6.")
            continue

        print_success(f"Selected scale {scale}: {SCALE_LABELS[scale]}")
        print(colorize("Using perceptual hash thresholds:", "dim"))
        print(f"  pHash structure threshold: {thresholds['phash']}")
        print(f"  color hash threshold: {thresholds['colorhash']}")
        return scale, thresholds


def find_images(source_folder: Path) -> list[Path]:
    images = [
        path
        for path in source_folder.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    return sorted(images, key=lambda path: str(path).lower())


def safe_destination_path(destination_folder: Path, original_path: Path) -> Path:
    candidate = destination_folder / original_path.name

    if not candidate.exists():
        return candidate

    stem = original_path.stem
    suffix = original_path.suffix
    counter = 1

    while True:
        candidate = destination_folder / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def calculate_image_signature(image_path: Path):
    with Image.open(image_path) as image:
        image = image.convert("RGB")
        small_image = image.resize((1, 1))
        average_color = ImageStat.Stat(small_image).mean
        return imagehash.phash(image), imagehash.colorhash(image), average_color


def color_distance(first_color: list[float], second_color: list[float]) -> float:
    return sum(
        (first_channel - second_channel) ** 2
        for first_channel, second_channel in zip(first_color, second_color)
    ) ** 0.5


def move_similar_images(
    image_paths: list[Path],
    duplicates_folder: Path,
    thresholds: dict[str, int],
) -> tuple[int, int]:
    kept_images: list[
        tuple[Path, imagehash.ImageHash, imagehash.ImageHash, list[float]]
    ] = []
    moved_count = 0
    unreadable_count = 0

    for image_path in tqdm(image_paths, desc="Processing images", unit="image"):
        try:
            current_phash, current_colorhash, current_average_color = (
                calculate_image_signature(image_path)
            )
        except (OSError, UnidentifiedImageError, ValueError) as exc:
            unreadable_count += 1
            tqdm.write(colorize(f"Skipping unreadable image: {image_path} ({exc})", "yellow"))
            continue

        match = None
        for kept_path, kept_phash, kept_colorhash, kept_average_color in kept_images:
            phash_distance = current_phash - kept_phash
            colorhash_distance = current_colorhash - kept_colorhash
            average_color_distance = color_distance(
                current_average_color,
                kept_average_color,
            )

            if (
                phash_distance <= thresholds["phash"]
                and colorhash_distance <= thresholds["colorhash"]
                and average_color_distance <= thresholds["color_distance"]
            ):
                match = kept_path
                break

        if match is None:
            kept_images.append(
                (image_path, current_phash, current_colorhash, current_average_color)
            )
            continue

        destination_path = safe_destination_path(duplicates_folder, image_path)
        try:
            shutil.move(str(image_path), str(destination_path))
            moved_count += 1
            tqdm.write(
                colorize(f"Moved duplicate: {image_path.name} -> {destination_path}", "green")
            )
        except OSError as exc:
            tqdm.write(colorize(f"Could not move {image_path}: {exc}", "red"))

    if unreadable_count:
        print_warning(f"\nSkipped unreadable images: {unreadable_count}")

    return len(image_paths), moved_count


def main() -> int:
    print_header()
    print(colorize("Install requirements first if needed:", "bold"))
    print("    pip3 install pillow imagehash tqdm")
    print(colorize("\nTip: On macOS, drag a folder into Terminal to paste its path.", "dim"))

    print_step(1, "Pick the folder to scan")
    source_folder = ask_for_folder(
        "Enter or drag-and-drop the SOURCE folder path: ",
        must_exist=True,
    )
    print_success(f"Source folder: {source_folder}")

    print_step(2, "Pick where duplicates should be moved")
    duplicates_folder = ask_for_folder(
        "Enter or drag-and-drop the DUPLICATES destination folder path: ",
        must_exist=False,
    )
    print_success(f"Duplicates folder: {duplicates_folder}")

    if source_folder == duplicates_folder:
        print_error("\nThe source folder and duplicates folder must be different.")
        return 1

    if duplicates_folder in source_folder.parents:
        print_error("\nThe duplicates folder cannot be a parent of the source folder.")
        print_warning("Please choose a separate destination folder.")
        return 1

    if duplicates_folder == source_folder or source_folder in duplicates_folder.parents:
        print_error("\nThe duplicates folder cannot be inside the source folder.")
        print_warning("Please choose a separate destination folder so moved files are not rescanned.")
        return 1

    _, thresholds = ask_for_similarity_scale()

    print_step(4, "Scan and compare images")
    print("Looking for JPG, JPEG, PNG, and WEBP files...")
    image_paths = find_images(source_folder)

    if not image_paths:
        print_warning("\nNo supported images found in the source folder.")
        print(f"Source folder: {source_folder}")
        return 0

    print_success(f"Found {len(image_paths)} image(s). Starting comparison...\n")
    total_scanned, total_moved = move_similar_images(
        image_paths=image_paths,
        duplicates_folder=duplicates_folder,
        thresholds=thresholds,
    )

    print()
    print(colorize("=" * 58, "cyan"))
    print_success("Done.")
    print(f"Total images scanned: {colorize(str(total_scanned), 'bold')}")
    print(f"Total images moved: {colorize(str(total_moved), 'bold')}")
    print(f"Duplicate destination folder: {duplicates_folder}")
    print_success("No files were deleted.")
    print(colorize("=" * 58, "cyan"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
