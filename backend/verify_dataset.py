
from pathlib import Path
from PIL import Image
from collections import Counter
import json

DATASET_DIR = Path("dataset")
SOURCE_DIR = Path("dataset_source")

SPLITS = ["train", "validation", "test"]

with open(
    SOURCE_DIR / "leaf_grouping/leaf-map.json",
    "r",
    encoding="utf-8"
) as file:
    leaf_map = json.load(file)


def get_leaf_group(image_path):
    filename = image_path.name

    identifier = filename.split("___")[-1]
    identifier = identifier.split("copy")[0]

    for extension in [".jpg", ".JPG", ".png", ".PNG"]:
        identifier = identifier.replace(extension, "")

    identifier = identifier.lower().strip()

    class_name = image_path.parent.name

    suggestions = leaf_map.get(identifier, [])

    for suggestion in suggestions:
        if class_name in suggestion:
            return f"{class_name}::{suggestion}"

    return f"unmapped::{image_path}"


# ------------------------------------------------
# 1. Check image files and class counts
# ------------------------------------------------

group_sets = {
    split: set() for split in SPLITS
}

total_images = 0
corrupted_images = []

for split in SPLITS:

    split_dir = DATASET_DIR / split

    print(f"\n{'=' * 50}")
    print(f"{split.upper()} DATASET")
    print("=" * 50)

    split_total = 0

    for class_dir in sorted(split_dir.iterdir()):

        if not class_dir.is_dir():
            continue

        images = [
            path for path in class_dir.iterdir()
            if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
        ]

        print(f"{class_dir.name}: {len(images)} images")

        split_total += len(images)

        for image_path in images:

            try:
                with Image.open(image_path) as image:
                    image.verify()

                group_sets[split].add(
                    get_leaf_group(image_path)
                )

            except Exception as error:
                corrupted_images.append(
                    (str(image_path), str(error))
                )

    print("Split total:", split_total)
    total_images += split_total


# ------------------------------------------------
# 2. Check group overlap
# ------------------------------------------------

train_groups = group_sets["train"]
validation_groups = group_sets["validation"]

# Ignore unique fallback identifiers when comparing
# known leaf groups.
train_known = {
    group for group in train_groups
    if not group.startswith("unmapped::")
}

validation_known = {
    group for group in validation_groups
    if not group.startswith("unmapped::")
}

overlap = train_known.intersection(validation_known)


# ------------------------------------------------
# 3. Final report
# ------------------------------------------------

print("\n" + "=" * 50)
print("FINAL VERIFICATION")
print("=" * 50)

print("Total images:", total_images)
print("Corrupted images:", len(corrupted_images))
print("Known leaf groups shared by train/validation:", len(overlap))

if corrupted_images:
    print("\nFirst corrupted images:")

    for path, error in corrupted_images[:10]:
        print(path, error)

if overlap:
    print("\nWARNING: Some known leaf groups overlap.")

else:
    print("\nNo known leaf-group overlap between training and validation.")

print("\nVerification completed!")
