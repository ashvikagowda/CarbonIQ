import torch
from ultralytics import YOLO

device = "mps" if torch.backends.mps.is_available() else "cpu"
print("Training device:", device)

model = YOLO("yolo11n.pt")

model.train(
    data="datasets/processed/taco_yolo/data.yaml",
    epochs=30,
    imgsz=640,
    batch=8,
    device=device,
    workers=0,
    patience=8,
    project="runs/carboniq",
    name="taco_waste_detector"
)

print("Training completed!")
