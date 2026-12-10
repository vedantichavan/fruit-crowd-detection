from __future__ import annotations

import argparse
import csv
import math
import random
import shutil
from pathlib import Path

SEED = 42
FRACTION = 0.10
DEFAULT_SOURCE = Path(r"C:\dataset\FruitBin_1_instance_occ0.0_0.9_peach\peach1")
DEFAULT_OUTPUT = Path("data/fruitbin_peach_sample_10pct_rebuilt")
SPLITS = ("train", "eval", "test")
SPLIT_FILES = {
    "train": "train_peach_camera_occ_01.txt",
    "eval": "eval_peach_camera_occ_01.txt",
    "test": "test_peach_camera_occ_01.txt",
}


def read_names(path: Path) -> list[str]:
    return [
        Path(line.strip()).name
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def allocate_counts(sizes: dict[str, int]) -> dict[str, int]:
    total_target = round(sum(sizes.values()) * FRACTION)
    exact = {s: sizes[s] * FRACTION for s in SPLITS}
    counts = {s: math.floor(exact[s]) for s in SPLITS}
    remainder = total_target - sum(counts.values())
    ranked = sorted(SPLITS, key=lambda s: exact[s] - counts[s], reverse=True)
    for split in ranked[:remainder]:
        counts[split] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducibly sample Peach images within official camera_occ_01 splits."
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    source, output = args.source.resolve(), args.output.resolve()
    if not source.is_dir():
        raise SystemExit(f"Source folder not found: {source}")
    if output.exists():
        raise SystemExit(
            f"Output already exists; refusing to overwrite it: {output}\n"
            "Choose another --output folder."
        )

    split_root = source / "Splitting"
    names_by_split, source_split_paths = {}, {}
    for split, filename in SPLIT_FILES.items():
        matches = list(split_root.rglob(filename))
        if len(matches) != 1:
            raise SystemExit(f"Expected one {filename}; found {len(matches)}.")
        source_split_paths[split] = matches[0]
        names_by_split[split] = read_names(matches[0])

    all_names = [n for s in SPLITS for n in names_by_split[s]]
    if len(all_names) != len(set(all_names)):
        raise SystemExit("Duplicate image names found across official splits.")

    rgb = source / "RGB_resized"
    masks = source / "Instance_Mask_resized"
    bbox = source / "Bbox"
    labels = source / "Labels"
    for folder in (rgb, masks, bbox):
        if not folder.is_dir():
            raise SystemExit(f"Required folder missing: {folder}")

    # Validate required RGB, mask and bbox files before creating output.
    for split in SPLITS:
        for name in names_by_split[split]:
            stem = Path(name).stem
            required = (rgb / f"{stem}.png", masks / f"{stem}.png", bbox / f"{stem}.txt")
            missing = [str(p) for p in required if not p.is_file()]
            if missing:
                raise SystemExit(f"Missing required files for {name}: {missing}")

    sizes = {s: len(names_by_split[s]) for s in SPLITS}
    counts = allocate_counts(sizes)
    rng = random.Random(SEED)
    selected = {
        s: sorted(rng.sample(names_by_split[s], counts[s]))
        for s in SPLITS
    }

    for folder in ("RGB", "Masks", "Bbox", "Labels", "Splitting"):
        (output / folder).mkdir(parents=True, exist_ok=True)

    missing_labels = 0
    with (output / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "image_id", "split", "rgb_file", "mask_file",
            "bbox_file", "label_file", "label_present"
        ])
        for split in SPLITS:
            split_lines = []
            for name in selected[split]:
                stem = Path(name).stem
                image_name, bbox_name = f"{stem}.png", f"{stem}.txt"
                shutil.copy2(rgb / image_name, output / "RGB" / image_name)
                shutil.copy2(masks / image_name, output / "Masks" / image_name)
                shutil.copy2(bbox / bbox_name, output / "Bbox" / bbox_name)

                label_source = labels / bbox_name
                label_present = label_source.is_file()
                if label_present:
                    shutil.copy2(label_source, output / "Labels" / bbox_name)
                else:
                    missing_labels += 1

                writer.writerow([
                    stem, split, image_name, image_name, bbox_name,
                    bbox_name if label_present else "", label_present
                ])
                split_lines.append(image_name)

            (output / "Splitting" / f"{split}_peach_camera_occ_01.txt").write_text(
                "\n".join(split_lines) + "\n", encoding="utf-8"
            )

    for split, path in source_split_paths.items():
        shutil.copy2(path, output / "Splitting" / path.name)

    total = sum(counts.values())
    readme = f"""FruitBin Peach 10% sample
========================

Source subset: FruitBin 1, Peach, instance occurrence 0.0-0.9
Official split: camera_occ_01
Sampling fraction: {FRACTION:.0%}
Random seed: {SEED}
Source images in official splits: {sum(sizes.values())}
Sampled images: {total}

Allocation:
- Train: {counts['train']} / {sizes['train']}
- Eval: {counts['eval']} / {sizes['eval']}
- Test: {counts['test']} / {sizes['test']}

Folders: RGB, Masks, Bbox, Labels, Splitting.
Labels are copied when available. Images with missing Labels files are
retained and recorded in manifest.csv.
Missing Labels files in this sample: {missing_labels}

Annotation coordinate conventions and mask semantics have not been
validated by this script. Verify them before model training.

Dataset source: https://datasets.liris.cnrs.fr/fruitbin-version1
Check the CC BY-NC-SA licence and attribution requirements before
redistributing this sample.
"""
    (output / "README.txt").write_text(readme, encoding="utf-8")

    print(f"Sampling completed: {output}")
    print(f"Total: {total}; missing labels retained: {missing_labels}")
    for split in SPLITS:
        print(f"{split}: {counts[split]} / {sizes[split]}")


if __name__ == "__main__":
    main()
