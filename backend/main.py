from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.computer_vision.waste_detector import detect_waste
from src.carbon_engine.carbon_calculator import calculate_emissions

ROOT = Path(__file__).resolve().parents[1]

app = FastAPI(title="CarbonIQ API", version="1.0.0")


@app.get("/")
def dashboard():
    return FileResponse(ROOT / "frontend" / "index.html")


@app.get("/health")
def health():
    return {"status": "healthy"}


class CarbonRequest(BaseModel):
    activity: str
    quantity: float = Field(gt=0)


@app.post("/api/carbon/calculate")
def carbon_calculation(request: CarbonRequest):
    return calculate_emissions(request.activity, request.quantity)


@app.post("/api/waste/detect")
async def waste_detection(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=400, detail="Upload JPG, PNG or WEBP.")

    content = await file.read()

    if not content or len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Empty image or file over 10 MB.")

    with NamedTemporaryFile(suffix=extension) as temp:
        temp.write(content)
        temp.flush()
        detections = detect_waste(temp.name)

    return {
        "filename": file.filename,
        "detections": detections,
        "detection_count": len(detections)
    }
