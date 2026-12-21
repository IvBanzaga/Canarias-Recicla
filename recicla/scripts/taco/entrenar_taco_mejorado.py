from pathlib import Path

from ultralytics import YOLO

# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET = BASE_DIR / "datasets" / "taco_yolo" / "data.yaml"
MODEL_BASE = BASE_DIR / "yolo11n.pt"
OUTPUT = BASE_DIR / "runs" / "recicla"

# Modos disponibles:
#   "nuevo"      -> entrenamiento desde yolo11n.pt
#   "reanudar"   -> continuar una ejecución interrumpida desde last.pt
#   "finetuning" -> iniciar una nueva sesión desde best.pt de una ejecución terminada
MODO = "finetuning"

# Nombre de la nueva ejecución para los modos "nuevo" y "reanudar".
RUN_NAME = "taco_5_clases_mejorado"

# Ejecución terminada que se utilizará como origen del fine-tuning.
FINETUNE_SOURCE_RUN = OUTPUT / "taco_5_clases-4"
FINETUNE_WEIGHTS = FINETUNE_SOURCE_RUN / "weights" / "best.pt"

# Nombre de la nueva ejecución de fine-tuning.
FINETUNE_RUN_NAME = "taco_5_clases_finetuning"

# Parámetros de entrenamiento.
EPOCHS = 20
IMAGE_SIZE = 416
BATCH_SIZE = 4
DEVICE = "cpu"
WORKERS = 0
PATIENCE = 8


# ============================================================
# VALIDACIONES
# ============================================================

if MODO not in {"nuevo", "reanudar", "finetuning"}:
    raise ValueError(
        "MODO no válido. Utiliza 'nuevo', 'reanudar' o 'finetuning'."
    )

if EPOCHS <= 0:
    raise ValueError("EPOCHS debe ser un número entero positivo.")

if not DATASET.is_file():
    raise FileNotFoundError(f"No existe el archivo del dataset: {DATASET}")

OUTPUT.mkdir(parents=True, exist_ok=True)


# ============================================================
# MODO 1: ENTRENAMIENTO NUEVO
# ============================================================

if MODO == "nuevo":
    if not MODEL_BASE.is_file():
        raise FileNotFoundError(
            f"No se encuentra el modelo base: {MODEL_BASE}"
        )

    run_dir = OUTPUT / RUN_NAME

    if run_dir.exists():
        raise FileExistsError(
            f"Ya existe la carpeta de resultados: {run_dir}\n"
            "Cambia RUN_NAME para crear una ejecución nueva."
        )

    print("\nMODO: ENTRENAMIENTO NUEVO")
    print(f"Modelo inicial: {MODEL_BASE}")
    print(f"Dataset: {DATASET}")
    print(f"Resultados: {run_dir}")

    model = YOLO(str(MODEL_BASE))

    model.train(
        data=str(DATASET),
        epochs=EPOCHS,
        imgsz=IMAGE_SIZE,
        batch=BATCH_SIZE,
        device=DEVICE,
        workers=WORKERS,
        project=str(OUTPUT),
        name=RUN_NAME,
        patience=PATIENCE,
        plots=True,
        save=True,
        verbose=True,
    )


# ============================================================
# MODO 2: REANUDAR ENTRENAMIENTO INTERRUMPIDO
# ============================================================

elif MODO == "reanudar":
    run_dir = OUTPUT / RUN_NAME
    last_weights = run_dir / "weights" / "last.pt"

    if not last_weights.is_file():
        raise FileNotFoundError(
            "No se encuentra el checkpoint para reanudar:\n"
            f"{last_weights}\n"
            "Comprueba RUN_NAME y que la ejecución se interrumpiera "
            "conservando el estado del optimizador."
        )

    print("\nMODO: REANUDAR ENTRENAMIENTO")
    print(f"Checkpoint: {last_weights}")
    print(
        "Ultralytics recuperará la configuración original del checkpoint, "
        "incluido el número total de épocas."
    )

    model = YOLO(str(last_weights))
    model.train(resume=True)


# ============================================================
# MODO 3: FINE-TUNING DESDE UN ENTRENAMIENTO TERMINADO
# ============================================================

elif MODO == "finetuning":
    if not FINETUNE_WEIGHTS.is_file():
        raise FileNotFoundError(
            "No se encuentra el modelo indicado para fine-tuning:\n"
            f"{FINETUNE_WEIGHTS}\n"
            "Comprueba que la ejecución de origen existe y que contiene "
            "weights/best.pt."
        )

    run_dir = OUTPUT / FINETUNE_RUN_NAME

    if run_dir.exists():
        raise FileExistsError(
            f"Ya existe la carpeta de resultados: {run_dir}\n"
            "Cambia FINETUNE_RUN_NAME para crear otra ejecución."
        )

    print("\nMODO: FINE-TUNING")
    print(f"Modelo aprendido de origen: {FINETUNE_WEIGHTS}")
    print(f"Dataset: {DATASET}")
    print(f"Nueva ejecución: {run_dir}")
    print(
        "Se conservarán los pesos aprendidos, pero se iniciará "
        "un optimizador nuevo."
    )

    model = YOLO(str(FINETUNE_WEIGHTS))

    model.train(
        data=str(DATASET),
        epochs=EPOCHS,
        imgsz=IMAGE_SIZE,
        batch=BATCH_SIZE,
        device=DEVICE,
        workers=WORKERS,
        project=str(OUTPUT),
        name=FINETUNE_RUN_NAME,
        patience=PATIENCE,
        plots=True,
        save=True,
        verbose=True,
    )


print("\nProceso finalizado.")
