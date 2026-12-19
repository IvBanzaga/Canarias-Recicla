
import json
from collections import Counter, defaultdict
from pathlib import Path

import cv2

# Rutas
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "taco" / "data"
ANNOTATIONS_FILE = DATA_DIR / "annotations.json"
OUTPUT_DIR = BASE_DIR / "scripts" / "taco" / "analisis_familias_taco"

# Familias iniciales
FAMILIAS = {
    "plastic": [
        "Other plastic bottle",
        "Clear plastic bottle",
        "Plastic bottle cap",
        "Other plastic",
        "Disposable plastic cup",
        "Foam cup",
        "Other plastic cup",
        "Plastic lid",
        "Spread tub",
        "Tupperware",
        "Other plastic container",
        "Plastic utensils",
    ],
    "glass": [
        "Glass bottle",
        "Broken glass",
        "Glass cup",
        "Glass jar",
    ],
    "metal": [
        "Aluminium foil",
        "Food Can",
        "Drink can",
        "Metal bottle cap",
        "Metal lid",
        "Pop tab",
        "Scrap metal",
        "Aerosol",
    ],
    "paper_cardboard": [
        "Other carton",
        "Egg carton",
        "Drink carton",
        "Corrugated carton",
        "Meal carton",
        "Pizza box",
        "Paper cup",
        "Magazine paper",
        "Normal paper",
        "Paper bag",
        "Wrapping paper",
        "Paper straw",
        "Tissues",
    ],
    "flexible_packaging": [
        "Plastic film",
        "Other plastic wrapper",
        "Single-use carrier bag",
        "Garbage bag",
        "Plastified paper bag",
        "Polypropylene bag",
        "Crisp packet",
        "Six pack rings",
    ],
}

MIN_AREA_RATIO = 0.0001
MAX_EJEMPLOS = 3


def cargar_dataset():
    with ANNOTATIONS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def analizar():
    OUTPUT_DIR.mkdir(exist_ok=True)

    taco = cargar_dataset()

    categorias = {
        category["id"]: category["name"]
        for category in taco["categories"]
    }

    categoria_a_familia = {
        nombre: familia
        for familia, nombres in FAMILIAS.items()
        for nombre in nombres
    }

    imagenes = {
        image["id"]: image
        for image in taco["images"]
    }

    conteo_objetos = Counter()
    imagenes_por_familia = defaultdict(set)
    familias_por_imagen = defaultdict(set)
    ejemplos = defaultdict(list)

    desconocidas = set()
    cajas_invalidas = 0
    cajas_pequenas = 0
    sin_familia = 0

    for annotation in taco["annotations"]:
        category_id = annotation["category_id"]
        nombre = categorias.get(category_id, "Desconocida")
        familia = categoria_a_familia.get(nombre)

        if familia is None:
            desconocidas.add(nombre)
            sin_familia += 1
            continue

        image_id = annotation["image_id"]
        image = imagenes[image_id]

        x, y, width, height = annotation["bbox"]
        image_area = image["width"] * image["height"]

        if width <= 0 or height <= 0:
            cajas_invalidas += 1
            continue

        area_ratio = (width * height) / image_area

        if area_ratio < MIN_AREA_RATIO:
            cajas_pequenas += 1

        conteo_objetos[familia] += 1
        imagenes_por_familia[familia].add(image_id)
        familias_por_imagen[image_id].add(familia)

        if len(ejemplos[familia]) < MAX_EJEMPLOS:
            ejemplos[familia].append((image, annotation))

    print("\n========== RESUMEN POR FAMILIA ==========\n")

    for familia in FAMILIAS:
        print(
            f"{familia:22} | "
            f"Objetos: {conteo_objetos[familia]:4} | "
            f"Imágenes: {len(imagenes_por_familia[familia]):4}"
        )

    imagenes_multiples = sum(
        1 for familias in familias_por_imagen.values()
        if len(familias) > 1
    )

    print("\n========== CALIDAD DE ANOTACIONES ==========")
    print(f"Cajas inválidas: {cajas_invalidas}")
    print(f"Cajas muy pequeñas: {cajas_pequenas}")
    print(f"Anotaciones sin familia: {sin_familia}")
    print(f"Imágenes con varias familias: {imagenes_multiples}")

    print("\nCategorías todavía sin clasificar:")
    for nombre in sorted(desconocidas):
        print(f" - {nombre}")

    # Generar imágenes de muestra
    print("\n========== GENERANDO MUESTRAS ==========")

    for familia, muestras in ejemplos.items():
        for index, (image_info, annotation) in enumerate(muestras):
            image_path = DATA_DIR / image_info["file_name"]

            if not image_path.exists():
                continue

            frame = cv2.imread(str(image_path))

            if frame is None:
                continue

            x, y, width, height = annotation["bbox"]

            x1, y1 = int(x), int(y)
            x2, y2 = int(x + width), int(y + height)

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2,
            )

            nombre = categorias[annotation["category_id"]]

            cv2.putText(
                frame,
                nombre,
                (x1, max(y1 - 8, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2,
            )

            output = OUTPUT_DIR / f"{familia}_{index + 1}.jpg"
            cv2.imwrite(str(output), frame)

            print(f"Generada: {output.name}")

    print(f"\nResultados guardados en: {OUTPUT_DIR}")


if __name__ == "__main__":
    analizar()
