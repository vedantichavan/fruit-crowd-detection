# Peach Dataset Sampling (FruitBin)

This branch contains the Peach subset sampling workflow for the **Crowd Detection of Fish** seminar project.

The purpose of this work is to prepare a manageable, reproducible subset of the FruitBin Peach benchmark for data inspection and later experiments. FruitBin is used as a preliminary dataset; it is not fish data.

## Dataset source

- Dataset: FruitBin Version 1
- Subset used: Peach, instance occurrence range `0.0–0.9`
- Official split used: `camera_occ_01`
- Dataset page: https://datasets.liris.cnrs.fr/fruitbin-version1

The original dataset is not included in this repository by default. Download it from the official source and extract the Peach subset before running the script.

## Sampling procedure

The script is:

```text
src/scripts/sample_fruitbin.py
```

It uses the official `camera_occ_01` train, evaluation, and test split lists. It samples within each split using a fixed random seed (`42`) and targets 10% of the available images.

Current run:

| Split | Available images | Sampled images |
|---|---:|---:|
| Train | 7,228 | 723 |
| Eval | 2,429 | 243 |
| Test | 2,257 | 225 |
| **Total** | **11,914** | **1,191** |

The per-split allocation uses proportional rounding so that the total sample is 1,191 images. This run's allocation is 723/243/225.

### Run the script

Run these commands from the repository root:

```powershell
python src/scripts/sample_fruitbin.py
```

The default source path in the script is:

```text
C:\dataset\FruitBin_1_instance_occ0.0_0.9_peach\peach1
```

If the dataset is stored elsewhere, pass its path explicitly:

```powershell
python src/scripts/sample_fruitbin.py --source "D:\path\to\peach1"
```

By default, the script writes to:

```text
data/fruitbin_peach_sample_10pct_rebuilt/
```

It refuses to overwrite an existing output directory. Choose a different `--output` path if you want to run it again:

```powershell
python src/scripts/sample_fruitbin.py --source "D:\path\to\peach1" --output "data\another_sample"
```

## Output structure

```text
fruitbin_peach_sample_10pct_rebuilt/
├── RGB/          # Resized colour images
├── Masks/        # Resized instance-mask images
├── Bbox/         # Bounding-box annotation text files
├── Labels/       # Label text files, copied when available
├── Splitting/    # Sample split lists and original split lists
├── manifest.csv  # One row per sampled image, including split and file availability
└── README.txt    # Sample-specific notes
```

Images are retained even when a corresponding file in `Labels/` is missing. The manifest records whether a label file was present. In the latest run, **272 sampled images had no corresponding Labels file**.

## Important annotation note

The presence of RGB images, masks, bounding boxes, or label files does not by itself establish that their annotation formats or coordinate conventions are suitable for a particular model. The annotation semantics and coordinate systems still need to be inspected and validated before training or evaluation.

The rebuilt sample was generated with the script above. Its split allocation and selected image IDs should be compared with any earlier sample before treating the two samples as identical.

## Reproducibility

- Random seed: `42`
- Sampling fraction: `10%`
- Split source: official `camera_occ_01` split lists
- Script: `src/scripts/sample_fruitbin.py`

The same source files, split lists, script version, and Python random implementation should be used to reproduce the selection.

## Licence and redistribution

The FruitBin dataset is described as **CC BY-NC-SA**. Review the dataset's current licence and attribution requirements before redistributing images, annotations, or derived files through GitHub. Do not upload the dataset sample unless the repository owner has approved it and redistribution is permitted under the applicable terms.

Dataset source: https://datasets.liris.cnrs.fr/fruitbin-version1
