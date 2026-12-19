import json
from pathlib import Path
from collections import Counter

BASE = Path("datasets/raw/taco")

with open(BASE / "annotations.json", "r") as f:
    data = json.load(f)

images = {img["id"]: img for img in data["images"]}
categories = {cat["id"]: cat["name"] for cat in data["categories"]}

missing_images = []
invalid_boxes = []
category_counts = Counter()

for img in data["images"]:
    image_path = BASE / img["file_name"]
    if not image_path.exists():
        missing_images.append(img["file_name"])

for ann in data["annotations"]:
    bbox = ann.get("bbox", [])
    category_id = ann.get("category_id")

    if len(bbox) != 4 or bbox[2] <= 0 or bbox[3] <= 0:
        invalid_boxes.append(ann["id"])
        continue

    category_counts[category_id] += 1

print("\n========== TACO VALIDATION ==========")
print("Images in annotations:", len(images))
print("Images missing from disk:", len(missing_images))
print("Total annotations:", len(data["annotations"]))
print("Invalid bounding boxes:", len(invalid_boxes))
print("Categories represented:", len(category_counts))

print("\nTop 10 most frequent categories:")
for category_id, count in category_counts.most_common(10):
    print(categories.get(category_id, "Unknown"), ":", count)

if missing_images:
    print("\nFirst missing image paths:")
    for path in missing_images[:10]:
        print(path)

print("\nValidation complete.")
