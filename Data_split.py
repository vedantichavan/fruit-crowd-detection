from pathlib import Path
import shutil

MASTER = Path(r"A:\Masters\Semester - 3 Materials\Seminar\FruitBin Dataset")
DESTINATION = MASTER / "FruitBin_200"

folders = {
    "Bbox": ".json",
    "Instance_Segmentation": ".png",
    "Semantic_Segmentation": ".png",
    "Occlusion": ".json" }

# To get the IDs of the existing RGB images
image_ids = [
    image.stem
    for image in (DESTINATION / "RGB").glob("*.png") ]
print("Total RGB images:", len(image_ids))

if len(image_ids) != 200:
    raise ValueError("Expected 200 RGB images.")

# Copy the matching annotations
for folder, extension in folders.items():
    source = MASTER / folder
    output = DESTINATION / folder
    output.mkdir(exist_ok=True)
    copied = 0
    missing = 0

    for image_id in image_ids:
        filename = image_id + extension
        source_file = source / filename
        if source_file.is_file():
            shutil.copy2(source_file, output / filename)
            copied += 1
        else:
            print("Missing:", folder, filename)
            missing += 1

    print(f"\n{folder}")
    print("Copied:", copied)
    print("Missing:", missing)

# Final summary
print("\nFinal dataset summary")
print("-" * 40)
print("RGB:", len(image_ids))
complete = True

for folder, extension in folders.items():
    count = sum(
        (DESTINATION / folder / (image_id + extension)).is_file()
        for image_id in image_ids 
        )
    print(f"{folder}: {count}")

    if count != 200:
        complete = False

if complete:
    print("\nAll matching annotations are available.")
else:
    print("\nSome annotations are missing.")

print("Dataset location:", DESTINATION)