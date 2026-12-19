import time
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    BASE_DIR
    / "runs"
    / "recicla"
    / "garbage_detection_6"
    / "weights"
    / "best.pt"
)

# Configuración
CAMERA_INDEX = 0
IMAGE_SIZE = 416
CONFIDENCE = 0.25
DEVICE = "cpu"

# Nombres originales del dataset y etiquetas para mostrar en pantalla
CLASS_LABELS = {
    "BIODEGRADABLE": "Biodegradable",
    "CARDBOARD": "Carton",
    "GLASS": "Vidrio",
    "METAL": "Metal",
    "PAPER": "Papel",
    "PLASTIC": "Plastico",
}

# Colores BGR por clase
CLASS_COLORS = {
    "BIODEGRADABLE": (70, 180, 90),
    "CARDBOARD": (40, 150, 220),
    "GLASS": (220, 180, 70),
    "METAL": (170, 175, 185),
    "PAPER": (100, 210, 230),
    "PLASTIC": (220, 100, 190),
}

PANEL_WIDTH = 370
WINDOW_NAME = "Canarias-Recicla Vision - Garbage Detection"


def draw_text(image, text, position, scale=0.55,
              color=(235, 235, 235), thickness=1):
    cv2.putText(
        image,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
        cv2.LINE_AA,
    )


def open_camera():
    black_frame_received = False

    for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
        camera = cv2.VideoCapture(CAMERA_INDEX, backend)
        if not camera.isOpened():
            camera.release()
            continue

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        for _ in range(10):
            ok, frame = camera.read()
            if ok and frame is not None and frame.size:
                if np.any(frame):
                    return camera, frame
                black_frame_received = True
            time.sleep(0.1)

        camera.release()

    if black_frame_received:
        raise RuntimeError(
            f"La webcam {CAMERA_INDEX} entrega fotogramas completamente "
            "negros. Comprueba los permisos, la tapa física y que otra "
            "aplicación no esté bloqueando la cámara."
        )

    raise RuntimeError(
        f"No se pudo abrir la webcam {CAMERA_INDEX} ni recibir fotogramas. "
        "Cierra otras aplicaciones que usen la cámara o prueba otro índice."
    )


def main():
    global CONFIDENCE

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No se encuentra el modelo entrenado: {MODEL_PATH}\n"
            "Comprueba que el entrenamiento haya generado weights/best.pt."
        )

    print(f"Cargando modelo: {MODEL_PATH}")
    model = YOLO(str(MODEL_PATH))

    camera, first_frame = open_camera()

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 1010, 480)

    paused = False
    last_frame = None
    fps = 0.0
    previous_time = time.perf_counter()
    inference_ms = 0.0

    print("\nCanarias-Recicla Vision - Garbage Detection iniciado.")
    print(
        "Controles: Q/Esc salir | Espacio pausar | "
        "+/- ajustar confianza | R restablecer confianza"
    )

    try:
        while True:
            if not paused or last_frame is None:
                if first_frame is not None:
                    frame = first_frame
                    first_frame = None
                else:
                    ok, frame = camera.read()
                    if not ok:
                        print("No se pudo leer un fotograma de la webcam.")
                        break

                result = model.predict(
                    source=frame,
                    imgsz=IMAGE_SIZE,
                    conf=CONFIDENCE,
                    device=DEVICE,
                    verbose=False,
                )[0]

                inference_ms = float(result.speed.get("inference", 0.0))
                annotated = frame.copy()

                counts = {name: 0 for name in CLASS_LABELS}
                detections = []

                if result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls[0].item())
                        confidence = float(box.conf[0].item())
                        class_name = str(
                            model.names.get(class_id, class_id)
                        ).upper()

                        if class_name not in counts:
                            continue

                        counts[class_name] += 1
                        x1, y1, x2, y2 = map(
                            int, box.xyxy[0].tolist()
                        )
                        color = CLASS_COLORS[class_name]
                        display_name = CLASS_LABELS[class_name]
                        label = f"{display_name} {confidence * 100:.0f}%"

                        cv2.rectangle(
                            annotated, (x1, y1), (x2, y2), color, 2
                        )
                        (text_w, text_h), baseline = cv2.getTextSize(
                            label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2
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
                            0.55,
                            (20, 20, 20),
                            2,
                            cv2.LINE_AA,
                        )
                        detections.append((display_name, confidence))

                now = time.perf_counter()
                elapsed = now - previous_time
                previous_time = now
                instant_fps = 1.0 / elapsed if elapsed > 0 else 0.0
                fps = (
                    instant_fps
                    if fps == 0
                    else 0.85 * fps + 0.15 * instant_fps
                )
                last_frame = (annotated, counts, detections)

            annotated, counts, detections = last_frame

            # Panel lateral adaptado a las seis clases.
            video_h = annotated.shape[0]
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
                panel, "VISION | GARBAGE DETECTION", (19, 49),
                0.43, (170, 190, 180), 1
            )

            # Total de detecciones del fotograma
            total = sum(counts.values())
            draw_text(
                panel, "ANALISIS EN DIRECTO", (18, 88),
                0.48, (190, 205, 195), 1
            )
            cv2.rectangle(
                panel, (16, 101), (PANEL_WIDTH - 16, 157),
                (45, 55, 51), -1
            )
            draw_text(
                panel, str(total), (28, 143),
                1.35, (100, 220, 140), 2
            )
            draw_text(
                panel, "objetos en este fotograma", (95, 137),
                0.42, (215, 220, 215), 1
            )

            # Recuento por clase
            draw_text(
                panel, "CLASIFICACION", (18, 190),
                0.48, (190, 205, 195), 1
            )
            y = 214
            for class_name, display_name in CLASS_LABELS.items():
                color = CLASS_COLORS[class_name]
                cv2.circle(panel, (26, y - 5), 6, color, -1)
                draw_text(
                    panel, display_name, (43, y),
                    0.46, (235, 235, 235), 1
                )
                draw_text(
                    panel, str(counts[class_name]),
                    (PANEL_WIDTH - 38, y), 0.52, color, 2
                )
                y += 23

            # Detecciones con mayor confianza.
            # Se muestran como máximo dos para reservar espacio a las métricas.
            section_y = y + 2
            draw_text(
                panel, "DETECCIONES", (18, section_y),
                0.48, (190, 205, 195), 1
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

            # Pie fijo: separado de las detecciones y anclado al borde inferior.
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

            composed = cv2.hconcat([annotated, panel])
            cv2.imshow(WINDOW_NAME, composed)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord(" "):
                paused = not paused
            elif key in (ord("+"), ord("=")):
                CONFIDENCE = min(0.95, CONFIDENCE + 0.05)
                last_frame = None
            elif key in (ord("-"), ord("_")):
                CONFIDENCE = max(0.05, CONFIDENCE - 0.05)
                last_frame = None
            elif key in (ord("r"), ord("R")):
                CONFIDENCE = 0.25
                last_frame = None

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("Webcam cerrada. Canarias-Recicla Vision finalizado.")


if __name__ == "__main__":
    main()
