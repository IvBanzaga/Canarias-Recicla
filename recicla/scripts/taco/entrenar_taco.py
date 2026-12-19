
from pathlib import Path

from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET = BASE_DIR / "datasets" / "taco_yolo" / "data.yaml"
MODEL = BASE_DIR / "yolo11n.pt"
OUTPUT = BASE_DIR / "runs" / "recicla"

if not DATASET.exists():
    raise FileNotFoundError(f"No existe el dataset: {DATASET}")

if not MODEL.exists():
    raise FileNotFoundError(f"No se encuentra el modelo: {MODEL}")

model = YOLO(str(MODEL))

results = model.train(
    data=str(DATASET),
    epochs=20,
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    project=str(OUTPUT),
    name="taco_5_clases",
    patience=8,
    plots=True,
    save=True,
    verbose=True,
)

print("\nEntrenamiento finalizado.")
print(f"Resultados: {OUTPUT / 'taco_5_clases'}")
