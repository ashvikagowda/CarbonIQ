from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models/vision/taco_waste_best.pt"

model = YOLO(str(MODEL_PATH))


def detect_waste(image_path, confidence=0.25):
    results = model.predict(
        source=str(image_path),
        conf=confidence,
        verbose=False
    )

    detections = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])

            detections.append({
                "waste_type": result.names[class_id],
                "confidence": round(float(box.conf[0]), 3),
                "bounding_box": [
                    round(float(x), 2)
                    for x in box.xyxy[0].tolist()
                ]
            })

    return detections
