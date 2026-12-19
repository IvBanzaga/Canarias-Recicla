# Librerías estándar
import sys

# Librerías externas
import cv2
from ultralytics import YOLO

# Cargar modelo YOLO preentrenado
model = YOLO("yolo11n.pt")

# Abrir webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("No se pudo abrir la webcam.")
    sys.exit()

print("Detector iniciado. Pulsa Q para salir.")

while True:
    success, frame = camera.read()

    if not success:
        print("Error al capturar imagen.")
        break

    # Analizar imagen
    results = model(frame, conf=0.35, verbose=False)

    # Dibujar detecciones
    annotated_frame = results[0].plot()

    cv2.imshow("Recicla Canarias - YOLO", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
