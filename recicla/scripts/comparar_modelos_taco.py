from pathlib import Path

from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET = BASE_DIR / "datasets" / "taco_yolo" / "data.yaml"

MODELOS = {
    "original": (
        BASE_DIR / "runs" / "recicla" /
        "taco_5_clases-4" / "weights" / "best.pt"
    ),
    "finetuning": (
        BASE_DIR / "runs" / "recicla" /
        "taco_5_clases_finetuning" / "weights" / "best.pt"
    ),
}

for nombre, ruta in MODELOS.items():
    if not ruta.is_file():
        raise FileNotFoundError(f"No existe el modelo: {ruta}")

    print(f"\nValidando modelo: {nombre}")

    model = YOLO(str(ruta))

    metrics = model.val(
        data=str(DATASET),
        split="val",
        imgsz=416,
        batch=4,
        device="cpu",
        workers=0,
        project=str(BASE_DIR / "runs" / "recicla" / "comparacion"),
        name=nombre,
        plots=True,
        verbose=True,
    )

    print(f"\nResultados de {nombre}")
    print(f"Precision: {metrics.box.mp:.4f}")
    print(f"Recall: {metrics.box.mr:.4f}")
    print(f"mAP50: {metrics.box.map50:.4f}")
    print(f"mAP50-95: {metrics.box.map:.4f}")