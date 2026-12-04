
from huggingface_hub import hf_hub_download
from pathlib import Path
import shutil

REPO_ID = "mohanty/PlantVillage"

# Create the destination folder
destination = Path("dataset_source/splits")
destination.mkdir(parents=True, exist_ok=True)

files = [
    "splits/color_train.txt",
    "splits/color_test.txt"
]

for filename in files:
    print(f"\nDownloading {filename}...")

    downloaded_file = hf_hub_download(
        repo_id=REPO_ID,
        filename=filename,
        repo_type="dataset",
        local_dir="dataset_source"
    )

    print("Downloaded:", downloaded_file)

print("\nBoth split files are ready!")
