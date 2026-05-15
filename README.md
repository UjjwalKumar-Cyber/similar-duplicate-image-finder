# Similar Duplicate Image Finder

A beginner-friendly Python tool for macOS that helps clean up messy photo folders by finding similar-looking duplicate images and moving the extras into a separate folder.

I made this for real-life cleanup work: downloaded image collections, client folders, backup drives, social media assets, design references, and all those "same image but slightly edited" files that slowly pile up.

Made by **Ujjwal Kumar**.

## What It Does

- Asks for your source image folder.
- Asks where duplicate images should be moved.
- Lets you choose a similarity level from `1` to `6`.
- Scans `JPG`, `JPEG`, `PNG`, and `WEBP` files.
- Uses perceptual image hashing to detect images that look alike.
- Keeps the first image it finds.
- Moves similar or duplicate images into your duplicate folder.
- Never deletes anything.
- Avoids overwriting files with the same name.
- Shows progress while it works.

## Why This Is Useful

This script can help with:

- Cleaning phone or camera backup folders.
- Organizing image datasets.
- Removing repeated downloads.
- Preparing client folders before delivery.
- Sorting content for job, freelance, or side hustle projects.
- Finding similar design references without manually opening every file.

It is intentionally simple: run it, drag in folders, choose a strictness level, and let it work.

## Install

Open Terminal and run:

```bash
pip3 install pillow imagehash tqdm
```

## Run

From the project folder:

```bash
python3 find_similar_duplicate_images.py
```

You can also run it directly:

```bash
./find_similar_duplicate_images.py
```

## Similarity Scale

When the script starts, it asks you to choose a number from `1` to `6`:

| Scale | Meaning |
| --- | --- |
| `1` | Very strict, almost exact duplicates only |
| `2` | Strict similar images |
| `3` | Moderately similar |
| `4` | Similar-looking |
| `5` | Aggressive similar detection |
| `6` | Very aggressive, may catch different images too |

Start with `1` or `2` if you want to be careful. Use `4`, `5`, or `6` only when you are okay reviewing the moved files afterward.

## How It Works

The script uses perceptual hashing, which compares how images look instead of only checking file names or file sizes.

It uses:

- `pHash` for image structure.
- `colorhash` for color similarity.
- average color distance as an extra safety check.

That means it can catch images that are resized, recompressed, or slightly changed, while still trying to avoid moving completely different images.

## Safety Notes

- The script moves files. It does not delete them.
- The duplicate destination folder should not be inside the source folder.
- If a duplicate filename already exists, the script creates a safe name like `photo (1).jpg`.
- After using aggressive levels, check the duplicate folder before deleting anything yourself.

## Example

```text
Similar-Looking Duplicate Image Finder
--------------------------------------
Enter or drag-and-drop the SOURCE folder path:
Enter or drag-and-drop the DUPLICATES destination folder path:

Choose a similarity scale:
  1 = very strict, almost exact duplicates only
  2 = strict similar images
  3 = moderately similar
  4 = similar-looking
  5 = aggressive similar detection
  6 = very aggressive, may catch different images too
```

At the end, it prints:

- total images scanned
- total images moved
- duplicate destination folder

## Author

Built and maintained by **Ujjwal Kumar**.

This is a practical utility project made to save time during image cleanup, portfolio work, freelance tasks, and everyday file organization.
