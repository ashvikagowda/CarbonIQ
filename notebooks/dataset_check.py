from pathlib import Path

BASE = Path("datasets/raw")

for dataset in ["taco", "trashnet", "food101"]:
    folder = BASE / dataset

    print("\n--------------------------")
    print("Dataset:", dataset)
    print("--------------------------")

    if not folder.exists():
        print("NOT DOWNLOADED")
        continue

    images = [
        p for p in folder.rglob("*")
        if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]
    ]

    print("Image count:", len(images))

    if images:
        print("Sample images:")
        for image in images[:5]:
            print(image)