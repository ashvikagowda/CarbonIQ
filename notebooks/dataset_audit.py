import json
from pathlib import Path
from collections import Counter

BASE = Path("datasets/raw")

# 1. TACO annotation audit
print("\n========== TACO ==========")

annotation_file = BASE / "taco" / "annotations.json"

with open(annotation_file, "r") as f:
    taco = json.load(f)

print("Images in annotations:", len(taco["images"]))
print("Total annotations:", len(taco["annotations"]))
print("Categories:", len(taco["categories"]))

for category in taco["categories"]:
    print("-", category["id"], category["name"])

# 2. TrashNet category audit
print("\n========== TRASHNET ==========")

trash_folder = BASE / "trashnet" / "data" / "dataset-resized"

for folder in sorted(trash_folder.iterdir()):
    if folder.is_dir() and folder.name != "__MACOSX":
        count = sum(
            1 for p in folder.iterdir()
            if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
            and not p.name.startswith("._")
        )
        print(folder.name, ":", count)

# 3. Food-101 split audit
print("\n========== FOOD-101 ==========")

from torchvision.datasets import Food101

train = Food101(root=str(BASE / "food101"), split="train")
test = Food101(root=str(BASE / "food101"), split="test")

print("Training images:", len(train))
print("Testing images:", len(test))
print("Total:", len(train) + len(test))
print("Food categories:", len(train.classes))
