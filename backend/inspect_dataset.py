
from huggingface_hub import HfApi

# Official PlantVillage dataset repository
REPO_ID = "mohanty/PlantVillage"

print("Connecting to Hugging Face...")

api = HfApi()

try:
    files = api.list_repo_files(
        repo_id=REPO_ID,
        repo_type="dataset"
    )

    print("\nRepository files:")
    for file in files:
        print(file)

    print("\nRepository inspection completed!")

except Exception as error:
    print("\nAn error occurred:")
    print(error)
