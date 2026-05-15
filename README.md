<div align="center">

# Similar Duplicate Image Finder

### A colorful, beginner-friendly macOS Python tool for cleaning messy image folders.

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![macOS](https://img.shields.io/badge/macOS-Friendly-111111?style=for-the-badge&logo=apple&logoColor=white)](https://www.apple.com/macos/)
[![Safe](https://img.shields.io/badge/Never-Deletes-2EA44F?style=for-the-badge)](#safety-first)
[![Made By](https://img.shields.io/badge/Made%20by-Ujjwal%20Kumar-FF6B6B?style=for-the-badge)](#author)

Find similar-looking duplicate images, keep the first copy, and move the extras into a folder you choose.

</div>

---

## The Idea

Image folders get messy fast. Phone backups, downloaded assets, client files, design references, and social media folders often end up with the same image saved again and again.

This tool is built for that exact cleanup job. It asks for two folders, lets you choose how strict the matching should be, then moves duplicate-looking images into a safe destination folder.

No complicated setup. No deleting. No guessing where files went.

## Features

| Feature | Details |
| --- | --- |
| Simple prompts | Drag and drop folders directly into macOS Terminal |
| Similar image detection | Uses perceptual hashing instead of only filenames |
| Six matching levels | From almost-exact duplicates to aggressive visual matching |
| Safe file handling | Moves duplicates, never deletes them |
| No overwrites | Renames moved files like `photo (1).jpg` when needed |
| Progress bar | Shows live progress while scanning |
| Beginner friendly | Clear messages, errors, and final summary |

## Quick Start

Install the required packages:

```bash
pip3 install pillow imagehash tqdm
```

Run the script:

```bash
python3 find_similar_duplicate_images.py
```

Or run it directly:

```bash
./find_similar_duplicate_images.py
```

## What It Looks Like

```text
==========================================================
  Similar Duplicate Image Finder
  Clean image folders without deleting anything
==========================================================

[1] Pick the folder to scan
Enter or drag-and-drop the SOURCE folder path:

[2] Pick where duplicates should be moved
Enter or drag-and-drop the DUPLICATES destination folder path:

[3] Choose how strict the matching should be
+-------+---------------------------------------------------+
| Scale | Meaning                                           |
+-------+---------------------------------------------------+
|   1   | very strict, almost exact duplicates only         |
|   2   | strict similar images                             |
|   3   | moderately similar                                |
|   4   | similar-looking                                   |
|   5   | aggressive similar detection                      |
|   6   | very aggressive, may catch different images too   |
+-------+---------------------------------------------------+
```

## Similarity Scale

| Scale | Best For | Behavior |
| --- | --- | --- |
| `1` | Careful cleanup | Almost exact duplicates only |
| `2` | Normal duplicate cleanup | Strict similar image detection |
| `3` | Photo folders | Moderately similar images |
| `4` | Design and asset folders | Similar-looking files |
| `5` | Heavy cleanup | Aggressive detection |
| `6` | Manual review workflows | Very aggressive, may catch different images too |

For important work, start with `1` or `2`. For messy folders where you plan to review the moved files, try `4` or `5`.

## Supported Files

```text
.jpg
.jpeg
.png
.webp
```

## How It Works

The script uses perceptual hashing, which compares how images look instead of only checking filenames or file sizes.

It combines:

- `pHash` for structure and visual layout.
- `colorhash` for color similarity.
- average color distance as an extra safety check.

That makes it useful for images that were resized, recompressed, downloaded twice, or slightly edited.

## Safety First

This project is designed to be safe for everyday use:

- It never deletes images.
- It keeps the first matching image in place.
- It moves later similar images into your duplicate folder.
- It blocks using a duplicate folder inside the source folder.
- It avoids overwriting files with the same name.

You stay in control. After the script finishes, review the duplicate folder before manually deleting anything.

## Good Use Cases

- Cleaning old phone backups.
- Organizing image downloads.
- Preparing freelance or client image folders.
- Sorting design references.
- Cleaning image datasets.
- Building a useful portfolio project for job or side hustle work.

## Project Files

```text
similar-duplicate-image-finder/
├── find_similar_duplicate_images.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Author

Built and maintained by **Ujjwal Kumar**.

This is a practical utility project made for real cleanup work, portfolio building, and everyday file organization.
