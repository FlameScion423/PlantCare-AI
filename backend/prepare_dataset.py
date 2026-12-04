
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict, Counter
from huggingface_hub import hf_hub_download
import json
import random
import shutil

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

ARCHIVE_PATH = Path("dataset_source/data.zip")
SOURCE_DIR = Path("dataset_source")

OUTPUT_DIR = Path("dataset")

TRAIN_SPLIT = SOURCE_DIR / "splits/color_train.txt"
TEST_SPLIT = SOURCE_DIR / "splits/color_test.txt"

LEAF_MAP_PATH = SOURCE_DIR / "leaf_grouping/leaf-map.json"

VALIDATION_RATIO = 0.10
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

# --------------------------------------------------
# 2. Verify required files
# --------------------------------------------------

required_files = [
    ARCHIVE_PATH,
    TRAIN_SPLIT,
    TEST_SPLIT,
    LEAF_MAP_PATH
]

for file_path in required_files:
    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

# --------------------------------------------------
# 3. Read official split files
# --------------------------------------------------

def read_split(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip() and "Tomato___" in line
        ]


train_paths = read_split(TRAIN_SPLIT)
test_paths = read_split(TEST_SPLIT)

print("Official tomato training images:", len(train_paths))
print("Official tomato testing images:", len(test_paths))

# --------------------------------------------------
# 4. Read leaf grouping metadata
# --------------------------------------------------

with open(LEAF_MAP_PATH, "r", encoding="utf-8") as file:
    leaf_map = json.load(file)


def get_class_name(image_path):
    return Path(image_path).parts[2]


def get_leaf_group(image_path):
    filename = Path(image_path).name

    # Follow the identifier extraction logic
    # used by the repository's dataset loader.
    identifier = filename.replace("_final_masked", "")

    if "___" in identifier:
        identifier = identifier.split("___")[-1]

    identifier = identifier.split("copy")[0]

    for extension in [".jpg", ".JPG", ".png", ".PNG"]:
        identifier = identifier.replace(extension, "")

    identifier = identifier.strip()

    lookup_key = identifier.lower().strip()
    class_name = get_class_name(image_path)

    suggestions = leaf_map.get(lookup_key, [])

    for suggestion in suggestions:
        if class_name in suggestion:
            return f"{class_name}::{suggestion}"

    # No reliable mapping: treat this image individually.
    return f"unmapped::{image_path}"


# --------------------------------------------------
# 5. Group official training images by leaf
# --------------------------------------------------

groups_by_class = defaultdict(lambda: defaultdict(list))

for image_path in train_paths:
    class_name = get_class_name(image_path)
    leaf_group = get_leaf_group(image_path)

    groups_by_class[class_name][leaf_group].append(image_path)

# --------------------------------------------------
# 6. Create a group-aware validation split
# --------------------------------------------------

train_output = []
validation_output = []

for class_name, groups in sorted(groups_by_class.items()):

    group_items = list(groups.items())
    random.shuffle(group_items)

    total_images = sum(
        len(images) for _, images in group_items
    )

    target_validation = round(
        total_images * VALIDATION_RATIO
    )

    selected_validation = 0

    for group_id, images in group_items:

        if selected_validation < target_validation:
            validation_output.extend(images)
            selected_validation += len(images)
        else:
            train_output.extend(images)

    print(
        f"{class_name}: "
        f"{total_images} total, "
        f"{selected_validation} validation"
    )

# --------------------------------------------------
# 7. Extract images into their folders
# --------------------------------------------------

def extract_images(archive, image_paths, split_name):
    counts = Counter()

    for image_path in image_paths:

        class_name = get_class_name(image_path)

        destination_folder = (
            OUTPUT_DIR / split_name / class_name
        )

        destination_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        destination_file = (
            destination_folder / Path(image_path).name
        )

        if destination_file.exists():
            counts[class_name] += 1
            continue

        with archive.open(image_path) as source:
            with open(destination_file, "wb") as target:
                shutil.copyfileobj(source, target)

        counts[class_name] += 1

    return counts


print("\nExtracting images...")

with ZipFile(ARCHIVE_PATH, "r") as archive:

    archive_names = set(archive.namelist())

    all_paths = (
        train_output
        + validation_output
        + test_paths
    )

    missing_paths = [
        path for path in all_paths
        if path not in archive_names
    ]

    if missing_paths:
        raise RuntimeError(
            f"{len(missing_paths)} images are missing from the archive."
        )

    train_counts = extract_images(
        archive, train_output, "train"
    )

    validation_counts = extract_images(
        archive, validation_output, "validation"
    )

    test_counts = extract_images(
        archive, test_paths, "test"
    )

# --------------------------------------------------
# 8. Display final dataset statistics
# --------------------------------------------------

print("\n" + "=" * 55)
print("DATASET PREPARATION COMPLETED")
print("=" * 55)

for split_name, counts in [
    ("Training", train_counts),
    ("Validation", validation_counts),
    ("Testing", test_counts)
]:

    print(f"\n{split_name}:")

    for class_name, count in sorted(counts.items()):
        print(f"  {class_name}: {count}")

    print("  TOTAL:", sum(counts.values()))

print("\nDataset location:", OUTPUT_DIR.resolve())
