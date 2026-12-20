from pathlib import Path

from ultralytics import YOLO

# ============================================================
# RUTAS DEL PROYECTO
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET = BASE_DIR / "datasets" / "garbage_detection" / "data.yaml"
MODEL = BASE_DIR / "yolo11n.pt"
OUTPUT = BASE_DIR / "runs" / "recicla"

# ============================================================
# CONFIGURACIÓN DEL ENTRENAMIENTO
# ============================================================

# Modos disponibles:
# "nuevo"       -> Entrenamiento desde el modelo preentrenado.
# "reanudar"    -> Recupera un entrenamiento interrumpido desde el último checkpoint, con las mismas épocas, optimizador y configuración.
# "finetuning"  -> Continúa aprendiendo desde un modelo terminado.

MODO = "reanudar"

RUN_NAME = "garbage_detection_prueba"

# Nombre independiente para la sesión de fine-tuning.
FINETUNE_NAME = "garbage_detection_prueba_ft01"

EPOCHS = 10

IMGSZ = 416
BATCH = 4
DEVICE = "cpu"
WORKERS = 0
PATIENCE = 8

# ============================================================
# RUTAS DE LOS CHECKPOINTS
# ============================================================

RUN_DIR = OUTPUT / RUN_NAME

LAST_CHECKPOINT = RUN_DIR / "weights" / "last.pt"
BEST_CHECKPOINT = RUN_DIR / "weights" / "best.pt"

FINETUNE_DIR = OUTPUT / FINETUNE_NAME

# ============================================================
# VALIDACIONES GENERALES
# ============================================================

if not DATASET.exists():
    raise FileNotFoundError(f"No existe el dataset: {DATASET}")

if MODO not in ("nuevo", "reanudar", "finetuning"):
    raise ValueError(
        "MODO debe ser 'nuevo', 'reanudar' o 'finetuning'."
    )

if EPOCHS <= 0:
    raise ValueError("EPOCHS debe ser mayor que cero.")

# ============================================================
# 1. ENTRENAMIENTO NUEVO
# ============================================================

if MODO == "nuevo":

    if not MODEL.exists():
        raise FileNotFoundError(f"No existe el modelo: {MODEL}")

    if RUN_DIR.exists():
        raise FileExistsError(
            f"Ya existe esta ejecución: {RUN_DIR}\n"
            "Cambia RUN_NAME para crear otra ejecución."
        )

    print(f"\nIniciando entrenamiento nuevo: {RUN_NAME}")

    model = YOLO(str(MODEL))

    model.train(
        data=str(DATASET),
        epochs=EPOCHS,
        imgsz=IMGSZ,
        batch=BATCH,
        device=DEVICE,
        workers=WORKERS,
        project=str(OUTPUT),
        name=RUN_NAME,
        exist_ok=False,
        patience=PATIENCE,
        plots=True,
        save=True,
        verbose=True,
    )

# ============================================================
# 2. REANUDAR ENTRENAMIENTO INTERRUMPIDO
# ============================================================

elif MODO == "reanudar":

    if not LAST_CHECKPOINT.exists():
        raise FileNotFoundError(
            f"No existe el último checkpoint: {LAST_CHECKPOINT}"
        )

    print(f"\nReanudando entrenamiento: {RUN_NAME}")

    model = YOLO(str(LAST_CHECKPOINT))

    # Recupera épocas, optimizador y configuración originales.
    model.train(resume=True)

# ============================================================
# 3. FINE-TUNING DESDE UN ENTRENAMIENTO FINALIZADO
# ============================================================

elif MODO == "finetuning":

    if not BEST_CHECKPOINT.exists():
        raise FileNotFoundError(
            f"No existe el mejor checkpoint: {BEST_CHECKPOINT}"
        )

    if FINETUNE_DIR.exists():
        raise FileExistsError(
            f"Ya existe esta sesión de fine-tuning: {FINETUNE_DIR}\n"
            "Cambia FINETUNE_NAME para crear otra sesión."
        )

    print(f"\nIniciando fine-tuning desde: {BEST_CHECKPOINT}")

    model = YOLO(str(BEST_CHECKPOINT))

    model.train(
        data=str(DATASET),
        epochs=EPOCHS,
        imgsz=IMGSZ,
        batch=BATCH,
        device=DEVICE,
        workers=WORKERS,
        project=str(OUTPUT),
        name=FINETUNE_NAME,
        exist_ok=False,
        patience=PATIENCE,
        plots=True,
        save=True,
        verbose=True,
    )

# ============================================================
# FINALIZACIÓN
# ============================================================

print("\nProceso finalizado.")

if MODO == "finetuning":
    print(f"Resultados: {FINETUNE_DIR}")
else:
    print(f"Resultados: {RUN_DIR}")
