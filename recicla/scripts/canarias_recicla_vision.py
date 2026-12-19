import time
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

# ---------------------------------------------------------------------
# Rutas y configuración
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

MODELS = {
    "TACO": {
        "path": BASE_DIR / "runs" / "recicla" / "taco_5_clases-4" / "weights" / "best.pt",
        "labels": {
            "plastic": "Plastico",
            "glass": "Vidrio",
            "metal": "Metal",
            "paper_cardboard": "Papel/carton",
            "flexible_packaging": "Envase flexible",
        },
        "colors": {
            "plastic": (220, 100, 190),
            "glass": (220, 180, 70),
            "metal": (170, 175, 185),
            "paper_cardboard": (100, 210, 230),
            "flexible_packaging": (70, 180, 90),
        },
    },
    "GARBAGE": {
        "path": BASE_DIR / "runs" / "recicla" / "garbage_detection_6" / "weights" / "best.pt",
        "labels": {
            "BIODEGRADABLE": "Biodegradable",
            "CARDBOARD": "Carton",
            "GLASS": "Vidrio",
            "METAL": "Metal",
            "PAPER": "Papel",
            "PLASTIC": "Plastico",
        },
        "colors": {
            "BIODEGRADABLE": (70, 180, 90),
            "CARDBOARD": (40, 150, 220),
            "GLASS": (220, 180, 70),
            "METAL": (170, 175, 185),
            "PAPER": (100, 210, 230),
            "PLASTIC": (220, 100, 190),
        },
    },
}

CAMERA_INDEX = 0
IMAGE_SIZE = 416
CONFIDENCE = 0.25
DEVICE = "cpu"

PANEL_WIDTH = 370
WINDOW_NAME = "Canarias-Recicla Vision - Multimodelo"


# ---------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------

def draw_text(image, text, position, scale=0.48,
              color=(235, 235, 235), thickness=1):
    cv2.putText(
        image,
        str(text),
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
        cv2.LINE_AA,
    )


def open_camera():
    for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
        camera = cv2.VideoCapture(CAMERA_INDEX, backend)

        if not camera.isOpened():
            camera.release()
            continue

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        for _ in range(10):
            ok, frame = camera.read()
            if ok and frame is not None and frame.size and np.any(frame):
                return camera, frame
            time.sleep(0.1)

        camera.release()

    raise RuntimeError(
        f"No se pudo abrir la webcam {CAMERA_INDEX} ni recibir una imagen. "
        "Comprueba que ninguna otra aplicación esté utilizando la cámara."
    )


def load_models():
    models = {}

    for name, config in MODELS.items():
        model_path = config["path"]

        if not model_path.exists():
            raise FileNotFoundError(
                f"No se encuentra el modelo {name}: {model_path}"
            )

        print(f"Cargando modelo {name}: {model_path}")
        models[name] = YOLO(str(model_path))

    return models


def get_class_name(model, class_id):
    names = model.names

    if isinstance(names, dict):
        return str(names.get(class_id, class_id))

    return str(names[class_id])


def detect_frame(model, model_name, frame):
    config = MODELS[model_name]

    result = model.predict(
        source=frame,
        imgsz=IMAGE_SIZE,
        conf=CONFIDENCE,
        device=DEVICE,
        verbose=False,
    )[0]

    annotated = frame.copy()
    counts = {name: 0 for name in config["labels"]}
    detections = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())
            class_name = get_class_name(model, class_id)

            # TACO utiliza nombres en minúsculas; Garbage Detection,
            # nombres en mayúsculas.
            if model_name == "TACO":
                class_name = class_name.lower()
            else:
                class_name = class_name.upper()

            if class_name not in counts:
                continue

            counts[class_name] += 1
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

            color = config["colors"][class_name]
            display_name = config["labels"][class_name]
            label = f"{display_name} {confidence * 100:.0f}%"

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            (text_w, text_h), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 2
            )
            top = max(0, y1 - text_h - baseline - 8)

            cv2.rectangle(
                annotated,
                (x1, top),
                (x1 + text_w + 8, top + text_h + baseline + 8),
                color,
                -1,
            )
            cv2.putText(
                annotated,
                label,
                (x1 + 4, top + text_h + 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.52,
                (20, 20, 20),
                2,
                cv2.LINE_AA,
            )

            detections.append((display_name, confidence))

    inference_ms = float(result.speed.get("inference", 0.0))
    return annotated, counts, detections, inference_ms


def build_panel(video_h, model_name, counts, detections,
                fps, inference_ms, paused):
    config = MODELS[model_name]
    panel = np.full(
        (video_h, PANEL_WIDTH, 3),
        (30, 34, 39),
        dtype=np.uint8,
    )

    # Cabecera
    cv2.rectangle(
        panel, (0, 0), (PANEL_WIDTH, 62), (43, 51, 59), -1
    )
    draw_text(
        panel, "CANARIAS-RECICLA", (18, 26),
        0.68, (245, 245, 245), 2
    )
    draw_text(
        panel, f"VISION | {model_name}", (19, 49),
        0.43, (170, 190, 180), 1
    )

    # Selector de modelo
    cv2.rectangle(
        panel, (16, 72), (PANEL_WIDTH - 16, 112), (45, 55, 51), -1
    )
    taco_color = (100, 220, 140) if model_name == "TACO" else (160, 165, 160)
    garbage_color = (
        (100, 220, 140) if model_name == "GARBAGE" else (160, 165, 160)
    )
    draw_text(panel, "[1] TACO", (29, 98), 0.48, taco_color, 2)
    draw_text(panel, "[2] GARBAGE", (174, 98), 0.48, garbage_color, 2)

    # Total de detecciones
    total = sum(counts.values())
    draw_text(
        panel, "ANALISIS EN DIRECTO", (18, 140),
        0.46, (190, 205, 195), 1
    )
    cv2.rectangle(
        panel, (16, 151), (PANEL_WIDTH - 16, 201),
        (45, 55, 51), -1
    )
    draw_text(
        panel, str(total), (28, 188),
        1.15, (100, 220, 140), 2
    )
    draw_text(
        panel, "objetos en este fotograma", (95, 183),
        0.40, (215, 220, 215), 1
    )

    # Recuento por clase, ajustado al número de categorías del modelo.
    draw_text(
        panel, "CLASIFICACION", (18, 228),
        0.46, (190, 205, 195), 1
    )

    y = 253
    row_step = 25 if len(config["labels"]) == 6 else 29

    for class_name, display_name in config["labels"].items():
        color = config["colors"][class_name]
        cv2.circle(panel, (26, y - 5), 6, color, -1)
        draw_text(panel, display_name, (43, y), 0.43, (235, 235, 235), 1)
        draw_text(
            panel, counts[class_name], (PANEL_WIDTH - 38, y),
            0.48, color, 2
        )
        y += row_step

    # Detecciones principales
    section_y = y + 3
    draw_text(
        panel, "DETECCIONES", (18, section_y),
        0.46, (190, 205, 195), 1
    )
    detection_y = section_y + 22

    if detections:
        for label, confidence in sorted(
            detections, key=lambda item: item[1], reverse=True
        )[:2]:
            draw_text(
                panel, label, (20, detection_y),
                0.40, (235, 235, 235), 1
            )
            draw_text(
                panel, f"{confidence * 100:.0f}%",
                (PANEL_WIDTH - 52, detection_y),
                0.42, (100, 220, 140), 2
            )
            detection_y += 20
    else:
        draw_text(
            panel, "No se detectan objetos", (20, detection_y),
            0.40, (155, 165, 160), 1
        )

    # Métricas fijas en el pie
    footer_y = video_h - 58
    cv2.line(
        panel, (16, footer_y), (PANEL_WIDTH - 16, footer_y),
        (75, 85, 82), 1
    )
    draw_text(
        panel, f"FPS: {fps:.1f}", (18, video_h - 36),
        0.40, (235, 235, 235), 1
    )
    draw_text(
        panel, f"Inferencia: {inference_ms:.1f} ms",
        (125, video_h - 36), 0.40, (235, 235, 235), 1
    )
    draw_text(
        panel, f"Confianza: {CONFIDENCE:.2f}",
        (18, video_h - 12), 0.40, (235, 235, 235), 1
    )

    if paused:
        draw_text(
            panel, "PAUSADO", (PANEL_WIDTH - 105, video_h - 12),
            0.40, (80, 190, 245), 2
        )

    return panel


# ---------------------------------------------------------------------
# Aplicación principal
# ---------------------------------------------------------------------

def main():
    global CONFIDENCE

    models = load_models()
    camera, first_frame = open_camera()

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 1010, 480)

    selected_model = "TACO"
    paused = False
    last_result = None
    fps = 0.0
    previous_time = time.perf_counter()
    inference_ms = 0.0

    print("\nCanarias-Recicla Vision Multimodelo iniciado.")
    print("Controles:")
    print("  1: seleccionar TACO")
    print("  2: seleccionar Garbage Detection")
    print("  Espacio: pausar/reanudar")
    print("  + / -: ajustar confianza")
    print("  R: restablecer confianza")
    print("  Q / Esc: salir")

    try:
        while True:
            if not paused or last_result is None:
                if first_frame is not None:
                    frame = first_frame
                    first_frame = None
                else:
                    ok, frame = camera.read()
                    if not ok:
                        print("No se pudo leer un fotograma de la webcam.")
                        break

                annotated, counts, detections, inference_ms = detect_frame(
                    models[selected_model],
                    selected_model,
                    frame,
                )

                now = time.perf_counter()
                elapsed = now - previous_time
                previous_time = now
                instant_fps = 1.0 / elapsed if elapsed > 0 else 0.0
                fps = (
                    instant_fps
                    if fps == 0
                    else 0.85 * fps + 0.15 * instant_fps
                )

                last_result = (annotated, counts, detections)

            annotated, counts, detections = last_result
            panel = build_panel(
                annotated.shape[0],
                selected_model,
                counts,
                detections,
                fps,
                inference_ms,
                paused,
            )

            cv2.imshow(WINDOW_NAME, cv2.hconcat([annotated, panel]))

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break

            if key == ord(" "):
                paused = not paused
            elif key == ord("1") and selected_model != "TACO":
                selected_model = "TACO"
                last_result = None
                fps = 0.0
            elif key == ord("2") and selected_model != "GARBAGE":
                selected_model = "GARBAGE"
                last_result = None
                fps = 0.0
            elif key in (ord("+"), ord("=")):
                CONFIDENCE = min(0.95, CONFIDENCE + 0.05)
                last_result = None
            elif key in (ord("-"), ord("_")):
                CONFIDENCE = max(0.05, CONFIDENCE - 0.05)
                last_result = None
            elif key in (ord("r"), ord("R")):
                CONFIDENCE = 0.25
                last_result = None

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("Webcam cerrada. Canarias-Recicla Vision finalizado.")


if __name__ == "__main__":
    main()
