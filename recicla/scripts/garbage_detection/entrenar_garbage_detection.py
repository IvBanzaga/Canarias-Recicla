from pathlib import Path

from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET = BASE_DIR / "datasets" / "garbage_detection" / "data.yaml"
MODEL = BASE_DIR / "yolo11n.pt"
OUTPUT = BASE_DIR / "runs" / "recicla"

# Configuración
RUN_NAME = "garbage_detection_prueba"

# Si CONTINUAR es True, se reanudará el entrenamiento desde el último checkpoint. Si es False, se iniciará un nuevo entrenamiento.
CONTINUAR = True 
EPOCHS = 5

CHECKPOINT = OUTPUT / RUN_NAME / "weights" / "last.pt"

if not DATASET.exists():
    raise FileNotFoundError(f"No existe el dataset: {DATASET}")

if CONTINUAR:
    if not CHECKPOINT.exists():
        raise FileNotFoundError(f"No existe el checkpoint: {CHECKPOINT}")

    print(f"Reanudando entrenamiento: {RUN_NAME}")

    model = YOLO(str(CHECKPOINT))
    model.train(resume=True)

else:
    if (OUTPUT / RUN_NAME).exists():
        raise FileExistsError(
            f"Ya existe la ejecución: {OUTPUT / RUN_NAME}. "
            "Cambia RUN_NAME para iniciar otra."
        )

    print(f"Iniciando entrenamiento: {RUN_NAME}")

    model = YOLO(str(MODEL))

    model.train(
        data=str(DATASET),
        epochs=EPOCHS,
        imgsz=416,
        batch=4,
        device="cpu",
        workers=0,
        project=str(OUTPUT),
        name=RUN_NAME,
        exist_ok=False,
        patience=8,
        plots=True,
        save=True,
        verbose=True,
    )

print(f"\nResultados: {OUTPUT / RUN_NAME}")
