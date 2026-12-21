import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

# ---------------------------------------------------------------------
# Rutas y configuración
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

MODELS = {
    "TACO": {
        "path": BASE_DIR / "runs" / "recicla" / "taco_5_clases_finetuning" / "weights" / "best.pt",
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
        "path": BASE_DIR / "runs" / "recicla" / "garbage_detection_prueba" / "weights" / "best.pt",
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
CONTAINER_IMAGE_PATH = BASE_DIR / "assets" / "contenedores" / "contenedores_selectivos.jpg"
CONTAINER_IMAGE_URL = ("https://upload.wikimedia.org/wikipedia/commons/1/1f/"
                       "Contenedores_de_reciclaje_selectivo%2C_Contenedores_de_Superficie%2C_Fabrez_Group.jpg")
CONTAINER_PHOTO = None
WINDOW_NAME = "Canarias Recicla | AI Vision"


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



# Colores de interfaz en BGR.
UI_BG = (32, 37, 32)
UI_PANEL = (43, 50, 44)
UI_CARD = (53, 63, 55)
UI_TEXT = (230, 237, 230)
UI_MUTED = (165, 180, 168)
UI_GREEN = (107, 185, 131)
UI_TURQUOISE = (110, 190, 185)
UI_WARNING = (80, 175, 235)

# Orientación general. Las indicaciones se mantienen prudentes porque
# la clase visual no siempre permite saber si un objeto es un envase.
RECYCLING_GUIDE = {
    "plastic": ("AMARILLO", "Solo envases de plástico."),
    "glass": ("IGLU VERDE", "Botellas y tarros de vidrio; sin tapas."),
    "metal": ("AMARILLO", "Envases metálicos y latas."),
    "paper_cardboard": ("AZUL", "Papel y cartón limpios."),
    "flexible_packaging": ("AMARILLO", "Envases y envoltorios ligeros."),
    "BIODEGRADABLE": ("MARRÓN", "Restos orgánicos, si son residuos compostables."),
    "CARDBOARD": ("AZUL", "Cartón limpio y plegado."),
    "GLASS": ("IGLU VERDE", "Envases de vidrio; no cristal, espejos ni cerámica."),
    "METAL": ("AMARILLO", "Latas y envases metálicos."),
    "PAPER": ("AZUL", "Papel limpio y seco."),
    "PLASTIC": ("AMARILLO", "Solo envases; otros objetos plásticos requieren consulta."),
}


def draw_text(image, text, position, scale=0.48,
              color=UI_TEXT, thickness=1):
    cv2.putText(
        image, str(text), position, cv2.FONT_HERSHEY_SIMPLEX,
        scale, color, thickness, cv2.LINE_AA
    )


def rounded_card(image, p1, p2, color=UI_CARD, radius=12):
    x1, y1 = p1
    x2, y2 = p2
    cv2.rectangle(image, (x1 + radius, y1), (x2 - radius, y2), color, -1)
    cv2.rectangle(image, (x1, y1 + radius), (x2, y2 - radius), color, -1)
    for center in ((x1 + radius, y1 + radius), (x2 - radius, y1 + radius),
                   (x1 + radius, y2 - radius), (x2 - radius, y2 - radius)):
        cv2.circle(image, center, radius, color, -1)


def load_container_photo():
    """Carga una fotografía de contenedores; si falta, intenta descargarla una vez."""
    global CONTAINER_PHOTO
    CONTAINER_IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not CONTAINER_IMAGE_PATH.exists():
        try:
            request = urllib.request.Request(
                CONTAINER_IMAGE_URL,
                headers={"User-Agent": "CanariasReciclaAIVision/1.0"},
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                CONTAINER_IMAGE_PATH.write_bytes(response.read())
            print(f"Imagen de contenedores descargada: {CONTAINER_IMAGE_PATH}")
        except Exception as exc:
            print(f"Aviso: no se pudo descargar la fotografía de contenedores: {exc}")
            print("Se utilizará el icono vectorial integrado.")

    if CONTAINER_IMAGE_PATH.exists():
        CONTAINER_PHOTO = cv2.imread(str(CONTAINER_IMAGE_PATH))
        if CONTAINER_PHOTO is None:
            print("Aviso: la imagen de contenedores no se pudo leer.")
    return CONTAINER_PHOTO


def fit_text_lines(text, max_width, scale=0.31, thickness=1):
    """Divide un texto en líneas que caben en el ancho disponible."""
    words = str(text).split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        width = cv2.getTextSize(
            candidate, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness
        )[0][0]
        if width <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_bin_icon(image, x, y, color):
    """Icono vectorial de contenedor para usar como alternativa a la foto."""
    cv2.rectangle(image, (x + 8, y + 15), (x + 76, y + 82), color, -1)
    cv2.rectangle(image, (x + 3, y + 8), (x + 81, y + 19), color, -1)
    cv2.rectangle(image, (x + 19, y + 27), (x + 65, y + 70), (28, 35, 29), 2)
    # Símbolo geométrico de reciclaje (tres flechas).
    white = (245, 245, 245)
    cv2.arrowedLine(image, (x + 25, y + 34), (x + 57, y + 34), white, 2,
                    cv2.LINE_AA, tipLength=0.28)
    cv2.arrowedLine(image, (x + 57, y + 39), (x + 42, y + 64), white, 2,
                    cv2.LINE_AA, tipLength=0.28)
    cv2.arrowedLine(image, (x + 36, y + 64), (x + 21, y + 39), white, 2,
                    cv2.LINE_AA, tipLength=0.28)


def build_panel(height, width, model_name, counts, detections,
                fps, inference_ms, paused):
    panel = np.full((height, width, 3), UI_BG, dtype=np.uint8)
    config = MODELS[model_name]
    margin = 16
    inner_w = width - margin * 2

    # Cabecera
    draw_text(panel, "CANARIAS RECICLA", (margin, 27), 0.57, UI_TEXT, 2)
    draw_text(panel, "| AI VISION", (margin, 49), 0.43, UI_GREEN, 2)
    cv2.circle(panel, (width - 25, 26), 5,
               UI_GREEN if not paused else UI_WARNING, -1)
    draw_text(panel, "EN DIRECTO" if not paused else "PAUSADO",
              (width - 112, 49), 0.31, UI_MUTED, 1)
    cv2.line(panel, (margin, 61), (width - margin, 61), (68, 82, 70), 1)

    # Selector de modelo
    draw_text(panel, "MODELO DE DETECCION", (margin, 83), 0.34, UI_MUTED, 1)
    button_y1, button_y2 = 94, 130
    gap = 8
    button_w = (inner_w - gap) // 2
    for label, x1 in (("1  TACO", margin), ("2  GARBAGE", margin + button_w + gap)):
        active = (label.endswith("TACO") and model_name == "TACO") or (
            label.endswith("GARBAGE") and model_name == "GARBAGE")
        rounded_card(panel, (x1, button_y1), (x1 + button_w, button_y2),
                     (57, 91, 66) if active else UI_CARD, 8)
        draw_text(panel, label, (x1 + 10, 117), 0.39,
                  (190, 235, 190) if active else UI_TEXT, 1)

    # Indicadores
    total = sum(counts.values())
    top = 140
    card_gap = 8
    card_w = (inner_w - card_gap) // 2
    rounded_card(panel, (margin, top), (margin + card_w, top + 67))
    rounded_card(panel, (margin + card_w + card_gap, top),
                 (width - margin, top + 67))
    draw_text(panel, "OBJETOS", (margin + 10, top + 20), 0.31, UI_MUTED)
    draw_text(panel, total, (margin + 10, top + 54), 0.85, UI_GREEN, 2)
    x2 = margin + card_w + card_gap
    draw_text(panel, "RENDIMIENTO", (x2 + 10, top + 20), 0.31, UI_MUTED)
    draw_text(panel, f"{fps:.1f} FPS", (x2 + 10, top + 43), 0.45, UI_TURQUOISE, 1)
    draw_text(panel, f"{inference_ms:.1f} ms", (x2 + 10, top + 59), 0.30, UI_TEXT)

    # Clasificación: filas compactas y alineadas.
    draw_text(panel, "CLASIFICACION EN TIEMPO REAL",
              (margin, 231), 0.36, UI_MUTED)
    y = 255
    row_step = 21 if len(config["labels"]) == 6 else 23
    for class_name, display_name in config["labels"].items():
        color = config["colors"][class_name]
        count = counts[class_name]
        cv2.circle(panel, (margin + 6, y - 4), 4, color, -1)
        draw_text(panel, display_name, (margin + 19, y), 0.36, UI_TEXT)
        draw_text(panel, count, (width - margin - 12, y), 0.39, color, 2)
        y += row_step

    # Detección principal
    separator_y = 390 if len(config["labels"]) == 6 else 382
    cv2.line(panel, (margin, separator_y), (width - margin, separator_y),
             (68, 82, 70), 1)
    draw_text(panel, "DETECCION PRINCIPAL", (margin, separator_y + 20),
              0.33, UI_MUTED)

    # Tarjeta de orientación: foto real a la izquierda, información a la derecha.
    card_top, card_bottom = 448, 558
    rounded_card(panel, (margin, card_top), (width - margin, card_bottom),
                 (43, 61, 48), 9)

    if detections:
        label, confidence = max(detections, key=lambda item: item[1])
        internal = next(
            (key for key, value in config["labels"].items() if value == label), None
        )
        draw_text(panel, label, (margin, separator_y + 43), 0.43, UI_TEXT, 1)
        draw_text(panel, f"{confidence * 100:.0f}%", (width - 59, separator_y + 43),
                  0.42, UI_GREEN, 2)

        if internal in RECYCLING_GUIDE:
            container, advice = RECYCLING_GUIDE[internal]
            # Fotografía ilustrativa descargada de Wikimedia Commons (CC BY-SA 4.0).
            photo_x, photo_y = margin + 9, card_top + 20
            photo_w, photo_h = 105, 82
            if CONTAINER_PHOTO is not None:
                thumb = cv2.resize(CONTAINER_PHOTO, (photo_w, photo_h),
                                   interpolation=cv2.INTER_AREA)
                panel[photo_y:photo_y + photo_h, photo_x:photo_x + photo_w] = thumb
                cv2.rectangle(panel, (photo_x, photo_y),
                              (photo_x + photo_w, photo_y + photo_h),
                              (105, 125, 108), 1)
            else:
                bin_color = {
                    "AMARILLO": (0, 205, 235), "AZUL": (220, 125, 35),
                    "IGLU VERDE": (65, 165, 70), "MARRÓN": (55, 105, 145),
                    "GRIS": (125, 130, 130),
                }.get(container, UI_GREEN)
                draw_bin_icon(panel, photo_x + 9, photo_y - 1, bin_color)

            text_x = photo_x + photo_w + 10
            text_w = width - margin - text_x - 8
            draw_text(panel, "ORIENTACION", (text_x, card_top + 18),
                      0.29, UI_GREEN, 1)
            container_scale = 0.39
            container_text = f"CONTENEDOR {container}"
            while cv2.getTextSize(container_text, cv2.FONT_HERSHEY_SIMPLEX,
                                  container_scale, 1)[0][0] > text_w and container_scale > 0.27:
                container_scale -= 0.02
            draw_text(panel, container_text, (text_x, card_top + 42),
                      container_scale, UI_TEXT, 1)
            lines = fit_text_lines(advice, text_w, 0.29, 1)
            for i, line in enumerate(lines[:3]):
                draw_text(panel, line, (text_x, card_top + 63 + i * 14),
                          0.29, UI_MUTED, 1)
    else:
        draw_text(panel, "Acerca un residuo a la camara",
                  (margin + 12, card_top + 42), 0.35, UI_MUTED)
        draw_text(panel, "para obtener una orientacion.",
                  (margin + 12, card_top + 64), 0.32, UI_MUTED)

    # Controles siempre separados de la tarjeta de orientación.
    draw_text(panel, f"Confianza minima: {CONFIDENCE:.2f}",
              (margin, 574), 0.29, UI_MUTED)
    controls = [
        ("PAUSAR" if not paused else "REANUDAR", "pause"),
        ("CAPTURAR", "capture"), ("REINICIAR", "reset"), ("SALIR", "quit"),
    ]
    btn_gap = 6
    btn_w = (inner_w - btn_gap * 3) // 4
    for i, (label, _) in enumerate(controls):
        x1 = margin + i * (btn_w + btn_gap)
        rounded_card(panel, (x1, 583), (x1 + btn_w, 611),
                     (57, 91, 66) if i == 0 else UI_CARD, 6)
        scale = 0.27 if len(label) > 7 else 0.30
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 1)[0][0]
        draw_text(panel, label, (x1 + max(3, (btn_w - text_size) // 2), 601),
                  scale, UI_TEXT, 1)
    return panel


def compose_view(frame, panel, target_width=1180, target_height=680):
    """Compone la vista y la adapta al tamaño actual de la ventana."""
    margin = 16
    footer_h = 32
    available_h = target_height - margin * 2 - footer_h
    panel_w = max(340, int(target_width * 0.34))
    video_w = target_width - panel_w - margin * 3
    video_h = available_h
    video = cv2.resize(frame, (video_w, video_h), interpolation=cv2.INTER_AREA)
    side = cv2.resize(panel, (panel_w, video_h), interpolation=cv2.INTER_AREA)
    canvas = np.full((target_height, target_width, 3), UI_BG, dtype=np.uint8)
    canvas[margin:margin + video_h, margin:margin + video_w] = video
    canvas[margin:margin + video_h, margin * 2 + video_w:margin * 2 + video_w + panel_w] = side
    draw_text(canvas, "Canarias Recicla | AI Vision  ·  ESC para salir",
              (margin, target_height - 10), 0.38, UI_MUTED)
    return canvas


def mouse_handler(event, x, y, flags, state):
    if event != cv2.EVENT_LBUTTONDOWN:
        return
    scale_x = state["logical_width"] / max(1, state["display_width"])
    scale_y = state["logical_height"] / max(1, state["display_height"])
    lx, ly = int(x * scale_x), int(y * scale_y)
    margin = 16
    panel_w = int(state["logical_width"] * 0.34)
    video_w = state["logical_width"] - panel_w - margin * 3
    panel_x = margin * 2 + video_w
    panel_y = margin
    px, py = lx - panel_x, ly - panel_y
    pw, ph = panel_w, state["logical_height"] - margin * 2 - 32
    if px < 0 or py < 0 or px >= pw or py >= ph:
        return
    inner_margin = 18
    inner_w = pw - inner_margin * 2
    # Selector de modelo
    if 94 <= py <= 130:
        half = (inner_w - 10) // 2
        if inner_margin <= px <= inner_margin + half:
            state["action"] = "taco"
        elif inner_margin + half + 10 <= px <= inner_margin + half * 2 + 10:
            state["action"] = "garbage"
    # Botones inferiores
    if 583 <= py <= 611:
        gap = 7
        btn_w = (inner_w - gap * 3) // 4
        index = min(3, max(0, (px - inner_margin) // (btn_w + gap)))
        if 0 <= px - inner_margin < inner_w:
            state["action"] = ("pause", "capture", "reset", "quit")[index]


# ---------------------------------------------------------------------
# Aplicación principal
# ---------------------------------------------------------------------


def main():
    global CONFIDENCE

    models = load_models()
    load_container_photo()
    camera, first_frame = open_camera()

    logical_width, logical_height = 1180, 680
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, logical_width, logical_height)

    state = {
        "logical_width": logical_width,
        "logical_height": logical_height,
        "display_width": logical_width,
        "display_height": logical_height,
        "action": None,
    }
    cv2.setMouseCallback(WINDOW_NAME, mouse_handler, state)

    selected_model = "TACO"
    paused = False
    last_result = None
    fps = 0.0
    previous_time = time.perf_counter()
    inference_ms = 0.0

    print("\\nCanarias Recicla | AI Vision iniciado.")
    print("Teclas: 1 TACO | 2 GARBAGE | Espacio pausa | +/- confianza")
    print("R restablecer confianza | C capturar | Q/Esc salir")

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
                    models[selected_model], selected_model, frame
                )
                now = time.perf_counter()
                elapsed = now - previous_time
                previous_time = now
                instant_fps = 1.0 / elapsed if elapsed > 0 else 0.0
                fps = instant_fps if fps == 0 else 0.85 * fps + 0.15 * instant_fps
                last_result = (annotated, counts, detections)

            annotated, counts, detections = last_result
            panel = build_panel(
                616, 400, selected_model, counts, detections,
                fps, inference_ms, paused
            )
            canvas = compose_view(annotated, panel, logical_width, logical_height)

            try:
                rect = cv2.getWindowImageRect(WINDOW_NAME)
                display_w, display_h = max(1, rect[2]), max(1, rect[3])
            except Exception:
                display_w, display_h = logical_width, logical_height
            state["display_width"] = display_w
            state["display_height"] = display_h
            shown = cv2.resize(canvas, (display_w, display_h),
                               interpolation=cv2.INTER_AREA if display_w < logical_width else cv2.INTER_LINEAR)
            cv2.imshow(WINDOW_NAME, shown)

            key = cv2.waitKey(1) & 0xFF
            action = state["action"]
            state["action"] = None

            if key in (ord("q"), 27) or action == "quit":
                break
            if key == ord("c") or action == "capture":
                filename = f"captura_recicla_{time.strftime('%Y%m%d_%H%M%S')}.jpg"
                capture_panel = cv2.resize(panel, (400, annotated.shape[0]))
                cv2.imwrite(filename, np.hstack((annotated, capture_panel)))
                print(f"Captura guardada: {filename}")
            if key == ord(" " ) or action == "pause":
                paused = not paused
            if key == ord("1") or action == "taco":
                if selected_model != "TACO":
                    selected_model, last_result, fps = "TACO", None, 0.0
            elif key == ord("2") or action == "garbage":
                if selected_model != "GARBAGE":
                    selected_model, last_result, fps = "GARBAGE", None, 0.0
            if key in (ord("+"), ord("=")):
                CONFIDENCE = min(0.95, CONFIDENCE + 0.05)
                last_result = None
            elif key in (ord("-"), ord("_")):
                CONFIDENCE = max(0.05, CONFIDENCE - 0.05)
                last_result = None
            elif key in (ord("r"), ord("R")) or action == "reset":
                CONFIDENCE = 0.25
                last_result = None

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("Webcam cerrada. Canarias Recicla | AI Vision finalizado.")


if __name__ == "__main__":
    main()
