
from huggingface_hub import hf_hub_download
from pathlib import Path
from zipfile import ZipFile
import json

REPO_ID = "mohanty/PlantVillage"

print("Downloading leaf grouping information...")

leaf_map_path = hf_hub_download(
    repo_id=REPO_ID,
    filename="leaf_grouping/leaf-map.json",
    repo_type="dataset",
    local_dir="dataset_source"
)

print("\nReading leaf grouping information...")

with open(leaf_map_path, "r", encoding="utf-8") as file:
    leaf_map = json.load(file)

print("JSON type:", type(leaf_map).__name__)

if isinstance(leaf_map, dict):
    print("Number of entries:", len(leaf_map))
    print("First 5 entries:")

    for key, value in list(leaf_map.items())[:5]:
        print(key, ":", value)

elif isinstance(leaf_map, list):
    print("Number of entries:", len(leaf_map))
    print("First 5 entries:", leaf_map[:5])

print("\nChecking image paths inside the ZIP...")

with open(
    "dataset_source/splits/color_train.txt",
    "r",
    encoding="utf-8"
) as file:
    paths = [
        line.strip()
        for line in file
        if "Tomato___" in line
    ]

with ZipFile("dataset_source/data.zip", "r") as archive:
    archive_names = set(archive.namelist())

    existing = sum(path in archive_names for path in paths)

print("Tomato training paths:", len(paths))
print("Paths found in ZIP:", existing)
print("Paths missing from ZIP:", len(paths) - existing)

print("\nMetadata inspection completed!")
