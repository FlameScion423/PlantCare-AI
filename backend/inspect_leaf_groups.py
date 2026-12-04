
import json
from pathlib import Path
from collections import Counter

metadata_path = Path(
    "dataset_source/leaf_grouping/leaf-map.json"
)

with open(metadata_path, "r", encoding="utf-8") as file:
    leaf_map = json.load(file)

print("Total metadata entries:", len(leaf_map))

# Keep metadata entries associated with tomato classes
tomato_entries = {}

for key, values in leaf_map.items():
    for value in values:
        if value.startswith("Tomato___"):
            tomato_entries[key] = value

print("Tomato metadata entries:", len(tomato_entries))

print("\nFirst 20 tomato metadata entries:")

for key, value in list(tomato_entries.items())[:20]:
    print(f"{key} -> {value}")

# Count unique leaf groups
groups = Counter(tomato_entries.values())

print("\nUnique tomato leaf groups:", len(groups))

print("\nEntries per tomato class:")

class_counts = Counter()

for value in tomato_entries.values():
    class_name = value.split(":::")[0]
    class_counts[class_name] += 1

for class_name, count in sorted(class_counts.items()):
    print(f"{class_name}: {count}")

print("\nInspection completed!")
