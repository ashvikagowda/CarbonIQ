from pathlib import Path
from functools import lru_cache

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "vision" / "taco_waste_best.pt"


@lru_cache(maxsize=1)
def load_model():
    """Load the trained model once per app process."""
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained waste-detection model was not found: {MODEL_PATH}"
        )
    return YOLO(str(MODEL_PATH))


def detect_waste(image_path, confidence=0.25):
    image_path = Path(image_path)
    if not image_path.is_file():
        raise FileNotFoundError(f"Input image was not found: {image_path}")

    model = load_model()
    results = model.predict(
        source=str(image_path),
        conf=float(confidence),
        verbose=False,
        device="cpu"
    )

    detections = []
    for result in results:
        if result.boxes is None:
            continue
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            detections.append({
                "waste_type": result.names[class_id],
                "confidence": round(float(box.conf[0].item()), 3),
                "bounding_box": [
                    round(float(value), 2)
                    for value in box.xyxy[0].tolist()
                ]
            })

    return detections
