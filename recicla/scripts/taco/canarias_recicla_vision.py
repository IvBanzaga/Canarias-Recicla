import time
from pathlib import Path

import cv2
from ultralytics import YOLO

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "runs" / "recicla" / "taco_5_clases-4" / "weights" / "best.pt"

# Configuración de la prueba
CAMERA_INDEX = 0
IMAGE_SIZE = 416
CONFIDENCE = 0.25
DEVICE = "cpu"

# Colores BGR por clase
CLASS_COLORS = {
    "plastic": (235, 160, 45),
    "glass": (70, 190, 90),
    "metal": (40, 165, 240),
    "paper_cardboard": (190, 190, 190),
    "flexible_packaging": (190, 90, 190),
}

CLASS_LABELS = {
    "plastic": "Plastico",
    "glass": "Vidrio",
    "metal": "Metal",
    "paper_cardboard": "Papel / carton",
    "flexible_packaging": "Envase flexible",
}

PANEL_WIDTH = 360
WINDOW_NAME = "Canarias-Recicla Vision"


def draw_text(image, text, position, scale=0.6, color=(235, 235, 235), thickness=1):
    cv2.putText(
        image, text, position, cv2.FONT_HERSHEY_SIMPLEX,
        scale, color, thickness, cv2.LINE_AA
    )


def main():
    global CONFIDENCE
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"No se encuentra el modelo: {MODEL_PATH}")

    print(f"Cargando modelo: {MODEL_PATH}")
    model = YOLO(str(MODEL_PATH))

    camera = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)

    if not camera.isOpened():
        camera.release()
        raise RuntimeError(f"No se pudo abrir la webcam {CAMERA_INDEX}")

    # Resolución nativa comprobada de la webcam.
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 1280, 720)

    paused = False
    last_frame = None
    fps = 0.0
    previous_time = time.perf_counter()
    inference_ms = 0.0

    print("\nCanarias-Recicla Vision iniciado.")
    print("Controles: Q/Esc salir | Espacio pausar | +/- ajustar confianza | R restablecer confianza")

    try:
        while True:
            if not paused or last_frame is None:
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
                        class_name = model.names.get(class_id, str(class_id))
                        if class_name not in counts:
                            continue

                        counts[class_name] += 1
                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        color = CLASS_COLORS.get(class_name, (220, 220, 220))
                        label = f"{CLASS_LABELS[class_name]} {confidence * 100:.0f}%"

                        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                        (text_w, text_h), baseline = cv2.getTextSize(
                            label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2
                        )
                        top = max(0, y1 - text_h - baseline - 8)
                        cv2.rectangle(
                            annotated, (x1, top),
                            (x1 + text_w + 8, top + text_h + baseline + 8),
                            color, -1
                        )
                        cv2.putText(
                            annotated, label, (x1 + 4, top + text_h + 2),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 2,
                            cv2.LINE_AA
                        )
                        detections.append((CLASS_LABELS[class_name], confidence))

                now = time.perf_counter()
                elapsed = now - previous_time
                previous_time = now
                instant_fps = 1.0 / elapsed if elapsed > 0 else 0.0
                fps = instant_fps if fps == 0 else (0.85 * fps + 0.15 * instant_fps)
                last_frame = (annotated, counts, detections)

            annotated, counts, detections = last_frame

            
            # Composición: vídeo a la izquierda y panel de resultados a la derecha.
            video_h, video_w = annotated.shape[:2]
            panel_h = video_h
            np = __import__("numpy")
            panel = np.full(
                (panel_h, PANEL_WIDTH, 3),
                (30, 34, 39),
                dtype="uint8"
            )

            # Cabecera
            cv2.rectangle(panel, (0, 0), (PANEL_WIDTH, 65), (43, 51, 59), -1)
            draw_text(panel, "CANARIAS-RECICLA", (18, 27), 0.65, (245, 245, 245), 2)
            draw_text(panel, "VISION | YOLO11n", (18, 49), 0.45, (170, 190, 180), 1)

            # Resumen de detecciones
            total = sum(counts.values())
            draw_text(panel, "ANALISIS EN DIRECTO", (18, 91), 0.50, (190, 205, 195), 1)

            cv2.rectangle(panel, (18, 105), (PANEL_WIDTH - 18, 157), (45, 55, 51), -1)
            draw_text(panel, str(total), (30, 145), 1.35, (100, 220, 140), 2)
            draw_text(panel, "objetos detectados", (105, 137), 0.43, (215, 220, 215), 1)

            # Clasificación por materiales
            draw_text(panel, "CLASIFICACION", (18, 188), 0.50, (190, 205, 195), 1)

            y = 220
            for class_name, label in CLASS_LABELS.items():
                color = CLASS_COLORS[class_name]
                cv2.circle(panel, (27, y - 5), 6, color, -1)
                draw_text(panel, label, (43, y), 0.45, (235, 235, 235), 1)
                draw_text(panel, str(counts[class_name]), (PANEL_WIDTH - 38, y), 0.52, color, 2)
                y += 29

            # Última detección
            draw_text(panel, "DETECCIONES", (18, 369), 0.48, (190, 205, 195), 1)

            if detections:
                label, confidence = detections[0]
                draw_text(panel, label, (20, 393), 0.43, (235, 235, 235), 1)
                draw_text(
                    panel,
                    f"{confidence * 100:.0f}%",
                    (PANEL_WIDTH - 48, 393),
                    0.45,
                    (100, 220, 140),
                    2
                )
            else:
                draw_text(panel, "Sin detecciones", (20, 393), 0.43, (155, 165, 160), 1)

            # Métricas inferiores
            separator_y = panel_h - 66
            cv2.line(
                panel,
                (18, separator_y),
                (PANEL_WIDTH - 18, separator_y),
                (75, 85, 82),
                1
            )

            draw_text(panel, f"FPS: {fps:.1f}", (20, panel_h - 47), 0.43, (235, 235, 235), 1)
            draw_text(panel, f"Inferencia: {inference_ms:.1f} ms", (20, panel_h - 29), 0.43, (235, 235, 235), 1)
            draw_text(panel, f"Confianza: {CONFIDENCE:.2f}", (20, panel_h - 11), 0.43, (235, 235, 235), 1)

            if paused:
                draw_text(panel, "PAUSADO", (PANEL_WIDTH - 105, panel_h - 47), 0.42, (80, 190, 245), 2)


            # Ajustar ambas zonas a una altura común sin deformar la imagen.
            composed = cv2.hconcat([annotated, panel])
            cv2.imshow(WINDOW_NAME, composed)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            elif key == ord(" "):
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
