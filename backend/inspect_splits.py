
from pathlib import Path
from collections import Counter

# Location of the downloaded repository files
source = Path("dataset_source")

split_files = {
    "Training": source / "splits" / "color_train.txt",
    "Testing": source / "splits" / "color_test.txt",
}

for split_name, file_path in split_files.items():

    print(f"\n{'=' * 50}")
    print(f"{split_name} split")
    print(f"{'=' * 50}")

    if not file_path.exists():
        print("File not found:", file_path)
        continue

    lines = [
        line.strip()
        for line in file_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    print("Total entries:", len(lines))

    # Keep only paths referring to tomato categories
    tomato_lines = [
        line for line in lines
        if "Tomato___" in line
    ]

    print("Tomato entries:", len(tomato_lines))

    # Count images in each tomato category
    class_counts = Counter()

    for line in tomato_lines:
        parts = Path(line.replace("\\", "/")).parts

        for part in parts:
            if part.startswith("Tomato___"):
                class_counts[part] += 1
                break

    print("\nTomato categories:")

    for class_name, count in sorted(class_counts.items()):
        print(f"{class_name}: {count}")

    print("\nFirst 10 tomato paths:")

    for line in tomato_lines[:10]:
        print(line)

print("\nInspection completed!")
