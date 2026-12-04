
from huggingface_hub import hf_hub_download
from zipfile import ZipFile
from pathlib import Path

REPO_ID = "mohanty/PlantVillage"

print("Downloading PlantVillage dataset...")
print("This may take some time.")

# Download the original image archive
archive_path = hf_hub_download(
    repo_id=REPO_ID,
    filename="data.zip",
    repo_type="dataset",
    local_dir="dataset_source"
)

print("\nDownload completed!")
print("Archive:", archive_path)

# Inspect the archive without extracting it
print("\nInspecting archive structure...")

with ZipFile(archive_path, "r") as archive:
    files = archive.namelist()

    print("Total files in archive:", len(files))
    print("\nFirst 20 entries:")

    for file in files[:20]:
        print(file)

print("\nArchive inspection completed!")
