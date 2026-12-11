from pathlib import Path
import shutil
import random
import csv

# ==========================================
# 1. Configuration
# ==========================================

SOURCE = Path(
    r"A:\Masters\Semester - 3 Materials\Seminar\FruitBin"
)

DESTINATION = SOURCE / "FruitBin_200"

SEED = 42

SPLIT_COUNTS = {
    "train": 140,
    "eval": 20,
    "test": 40
}

random.seed(SEED)

# Required folders and file extensions
FOLDERS = {
    "RGB": ".png",
    "Bbox": ".txt",
    "Masks": ".png",
    "Labels": ".txt"
}


# ==========================================
# 2. Validate source folders
# ==========================================

for folder in [*FOLDERS, "Splitting"]:
    folder_path = SOURCE / folder

    if not folder_path.is_dir():
        raise FileNotFoundError(
            f"Missing folder: {folder_path}"
        )

if DESTINATION.exists():
    raise FileExistsError(
        f"Output folder already exists: {DESTINATION}"
    )

print("Source folders validated.")


# ==========================================
# 3. Find complete matching samples
# ==========================================

selected_samples = {}
seen_ids = set()

for split, required_count in SPLIT_COUNTS.items():

    split_file = SOURCE / "Splitting" / f"{split}.txt"

    if not split_file.is_file():
        raise FileNotFoundError(split_file)

    # Read image IDs from the existing split
    with open(split_file, "r", encoding="utf-8-sig") as file:
        image_ids = sorted({
            Path(line.strip()).stem
            for line in file
            if line.strip()
        })

    # Check for overlapping image IDs
    overlap = seen_ids.intersection(image_ids)

    if overlap:
        raise ValueError(
            f"Overlapping image IDs in {split}: {overlap}"
        )

    seen_ids.update(image_ids)

    complete_samples = []

    for image_id in image_ids:

        # Check that all matching files exist
        all_files_present = all(
            (
                SOURCE / folder / f"{image_id}{extension}"
            ).is_file()
            and (
                SOURCE / folder / f"{image_id}{extension}"
            ).stat().st_size > 0
            for folder, extension in FOLDERS.items()
        )

        if all_files_present:
            complete_samples.append(image_id)

    print(f"\nSplit: {split}")
    print(f"Original samples: {len(image_ids)}")
    print(f"Complete samples: {len(complete_samples)}")
    print(
        f"Incomplete samples: "
        f"{len(image_ids) - len(complete_samples)}"
    )

    # Check availability
    if len(complete_samples) < required_count:
        raise ValueError(
            f"Not enough complete samples in {split}. "
            f"Required: {required_count}, "
            f"Available: {len(complete_samples)}"
        )

    # Randomly select the required samples
    selected_samples[split] = sorted(
        random.sample(
            complete_samples,
            required_count
        )
    )

    print(f"Selected samples: {required_count}")


# ==========================================
# 4. Create destination folders
# ==========================================

DESTINATION.mkdir()

for folder in [*FOLDERS, "Splitting"]:
    (DESTINATION / folder).mkdir()

print("\nDestination folders created.")


# ==========================================
# 5. Copy images and matching annotations
# ==========================================

manifest = []

for split, image_ids in selected_samples.items():

    print(f"\nCopying {split} samples...")

    for image_id in image_ids:

        for folder, extension in FOLDERS.items():

            filename = f"{image_id}{extension}"

            source_file = SOURCE / folder / filename

            destination_file = (
                DESTINATION / folder / filename
            )

            shutil.copy2(
                source_file,
                destination_file
            )

        manifest.append({
            "image_file": f"{image_id}.png",
            "image_id": image_id,
            "split": split,
            "rgb_present": True,
            "mask_present": True,
            "bbox_present": True,
            "label_present": True
        })

    print(f"Copied {len(image_ids)} complete samples.")


# ==========================================
# 6. Generate new splitting files
# ==========================================

for split, image_ids in selected_samples.items():

    split_file = (
        DESTINATION / "Splitting" / f"{split}.txt"
    )

    with open(split_file, "w", encoding="utf-8") as file:

        for image_id in image_ids:
            file.write(f"{image_id}.png\n")

print("\nNew splitting files created.")


# ==========================================
# 7. Generate manifest.csv
# ==========================================

manifest_path = DESTINATION / "manifest.csv"

with open(
    manifest_path,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "image_file",
            "image_id",
            "split",
            "rgb_present",
            "mask_present",
            "bbox_present",
            "label_present"
        ]
    )

    writer.writeheader()
    writer.writerows(manifest)

print("Manifest created.")


# ==========================================
# 8. Generate README
# ==========================================

readme = f"""FruitBin 200 Image Subset

Source: {SOURCE}
Random seed: {SEED}

Total selected images: {len(manifest)}

Dataset splits:
- Training: {SPLIT_COUNTS["train"]}
- Validation: {SPLIT_COUNTS["eval"]}
- Testing: {SPLIT_COUNTS["test"]}

Included folders:
- RGB: Input images
- Bbox: Bounding-box annotations
- Masks: Instance segmentation masks
- Labels: Segmentation polygon annotations
- Splitting: Dataset split assignments

All selected samples have matching non-empty files
in all four data folders.

Original split assignments are preserved.
Original files are not modified.

Annotation coordinates, mask encoding and scene-level
annotation completeness still require validation.
"""

(DESTINATION / "README.txt").write_text(
    readme,
    encoding="utf-8"
)


# ==========================================
# 9. Final verification
# ==========================================

expected_total = sum(SPLIT_COUNTS.values())

print("\n" + "=" * 50)
print("FINAL DATASET VERIFICATION")
print("=" * 50)

for folder, extension in FOLDERS.items():

    count = len(
        list((DESTINATION / folder).glob(f"*{extension}"))
    )

    print(f"{folder}: {count} files")

    assert count == expected_total, (
        f"Incorrect file count in {folder}"
    )

assert len(manifest) == expected_total

for split, required_count in SPLIT_COUNTS.items():
    assert len(selected_samples[split]) == required_count

print(f"\nTraining:   {SPLIT_COUNTS['train']}")
print(f"Validation: {SPLIT_COUNTS['eval']}")
print(f"Testing:    {SPLIT_COUNTS['test']}")

print(f"\nTotal images: {expected_total}")
print(f"Total annotation files: {expected_total * 3}")

print("\nDataset extraction completed successfully.")
print(f"Saved to: {DESTINATION}")