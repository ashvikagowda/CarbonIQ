import json
import random
import shutil
from pathlib import Path
from collections import defaultdict

BASE = Path("datasets/raw/taco")
OUT = Path("datasets/processed/taco_yolo")
SEED = 42

random.seed(SEED)

with open(BASE / "annotations.json") as f:
    data = json.load(f)

categories = sorted(data["categories"], key=lambda x: x["id"])
category_map = {c["id"]: i for i, c in enumerate(categories)}
names = [c["name"] for c in categories]

images = data["images"]
annotations = defaultdict(list)

for ann in data["annotations"]:
    annotations[ann["image_id"]].append(ann)

random.shuffle(images)

n = len(images)
train_end = int(n * 0.8)
val_end = int(n * 0.9)

splits = {
    "train": images[:train_end],
    "val": images[train_end:val_end],
    "test": images[val_end:]
}

for split, split_images in splits.items():
    image_dir = OUT / "images" / split
    label_dir = OUT / "labels" / split

    image_dir.mkdir(parents=True, exist_ok=True)
    label_dir.mkdir(parents=True, exist_ok=True)

    for img in split_images:
        source = BASE / img["file_name"]

        if not source.exists():
            raise FileNotFoundError(source)

        # Unique filename prevents collisions across TACO batches
        filename = f'{img["id"]:06d}_{source.name}'
        shutil.copy2(source, image_dir / filename)

        width = img["width"]
        height = img["height"]
        lines = []

        for ann in annotations[img["id"]]:
            x, y, w, h = ann["bbox"]

            # Clip bounding boxes to image boundaries
            x1 = max(0, min(x, width))
            y1 = max(0, min(y, height))
            x2 = max(0, min(x + w, width))
            y2 = max(0, min(y + h, height))

            bw = x2 - x1
            bh = y2 - y1

            if bw <= 0 or bh <= 0:
                continue

            cx = (x1 + x2) / 2 / width
            cy = (y1 + y2) / 2 / height
            nw = bw / width
            nh = bh / height

            class_id = category_map[ann["category_id"]]

            lines.append(
                f"{class_id} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}"
            )

        (label_dir / f"{Path(filename).stem}.txt").write_text(
            "\n".join(lines)
        )

# JSON is also valid YAML
config = {
    "path": str(OUT.resolve()),
    "train": "images/train",
    "val": "images/val",
    "test": "images/test",
    "nc": len(names),
    "names": names
}

with open(OUT / "data.yaml", "w") as f:
    json.dump(config, f, indent=2)

print("\n========== YOLO DATASET READY ==========")
for split, split_images in splits.items():
    print(f"{split}: {len(split_images)} images")

print("Classes:", len(names))
print("Output:", OUT.resolve())
print("Configuration:", OUT / "data.yaml")
