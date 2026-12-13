from pathlib import Path
import random
import pandas as pd

# Load image IDs
rgb_path = Path("FruitBin_200/RGB")
image_ids = sorted([img.stem for img in rgb_path.glob("*.png")])

# Shuffle images
random.seed(42)
random.shuffle(image_ids)

# Split the dataset
total = len(image_ids)
train_end = int(total * 0.7)
val_end = train_end + int(total * 0.1)
train = image_ids[:train_end]
val = image_ids[train_end:val_end]
test = image_ids[val_end:]

# Create split assignments
splits = []
for image_id in train:
    splits.append([image_id, "train"])
for image_id in val:
    splits.append([image_id, "val"])
for image_id in test:
    splits.append([image_id, "test"])

# Save split assignments
split_df = pd.DataFrame(splits, columns=["image_id", "split"])
split_df.to_csv("split_assignments.csv", index=False)

print("Total images:", total)
print("Training images:", len(train))
print("Validation images:", len(val))
print("Testing images:", len(test))