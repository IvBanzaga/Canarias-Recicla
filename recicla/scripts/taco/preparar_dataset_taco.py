
import json
import random
import shutil
from collections import Counter
from pathlib import Path

# Rutas
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "taco" / "data"
ANNOTATIONS_FILE = DATA_DIR / "annotations.json"
OUTPUT_DIR = BASE_DIR / "datasets" / "taco_yolo"

# Configuración
SEED = 42
TRAIN_RATIO = 0.8

CLASES = {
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

random.seed(SEED)


def cargar_datos():
    with ANNOTATIONS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def convertir_caja(bbox, image_width, image_height):
    x, y, width, height = bbox

    if width <= 0 or height <= 0:
        return None

    if x < 0 or y < 0:
        return None

    if x + width > image_width or y + height > image_height:
        return None

    center_x = (x + width / 2) / image_width
    center_y = (y + height / 2) / image_height

    normalized_width = width / image_width
    normalized_height = height / image_height

    return (
        center_x,
        center_y,
        normalized_width,
        normalized_height,
    )


def preparar():
    datos = cargar_datos()

    categorias = {
        category["id"]: category["name"]
        for category in datos["categories"]
    }

    nombre_a_id = {
        nombre: class_id
        for class_id, nombres in enumerate(CLASES.values())
        for nombre in nombres
    }

    imagenes = {
        image["id"]: image
        for image in datos["images"]
    }

    anotaciones_por_imagen = {}

    for annotation in datos["annotations"]:
        image_id = annotation["image_id"]
        category_name = categorias.get(annotation["category_id"])

        if category_name not in nombre_a_id:
            continue

        anotaciones_por_imagen.setdefault(image_id, []).append(
            annotation
        )

    imagenes_validas = [
        image_id
        for image_id, annotations in anotaciones_por_imagen.items()
        if annotations
    ]

    random.shuffle(imagenes_validas)

    split_index = int(len(imagenes_validas) * TRAIN_RATIO)

    conjuntos = {
        "train": imagenes_validas[:split_index],
        "val": imagenes_validas[split_index:],
    }

    # Preparar carpetas
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)

    for split in conjuntos:
        (OUTPUT_DIR / "images" / split).mkdir(
            parents=True,
            exist_ok=True,
        )
        (OUTPUT_DIR / "labels" / split).mkdir(
            parents=True,
            exist_ok=True,
        )

    conteo_clases = Counter()
    cajas_descartadas = 0
    imagenes_copiadas = 0

    for split, image_ids in conjuntos.items():
        for image_id in image_ids:
            image = imagenes[image_id]
            image_path = DATA_DIR / image["file_name"]

            if not image_path.is_file():
                print(f"Imagen no encontrada: {image_path}")
                continue

            width = image["width"]
            height = image["height"]

            etiquetas = []

            for annotation in anotaciones_por_imagen[image_id]:
                category_name = categorias[
                    annotation["category_id"]
                ]

                class_id = nombre_a_id[category_name]

                caja = convertir_caja(
                    annotation["bbox"],
                    width,
                    height,
                )

                if caja is None:
                    cajas_descartadas += 1
                    continue

                etiquetas.append(
                    f"{class_id} "
                    + " ".join(f"{value:.6f}" for value in caja)
                )

                conteo_clases[class_id] += 1

            if not etiquetas:
                continue

            filename = Path(image["file_name"]).stem

            destination_image = (
                OUTPUT_DIR / "images" / split
                / f"{filename}.jpg"
            )

            destination_label = (
                OUTPUT_DIR / "labels" / split
                / f"{filename}.txt"
            )

            shutil.copy2(image_path, destination_image)

            destination_label.write_text(
                "\n".join(etiquetas),
                encoding="utf-8",
            )

            imagenes_copiadas += 1

    # Generar configuración YOLO
    yaml_content = [
        f"path: {OUTPUT_DIR.as_posix()}",
        "train: images/train",
        "val: images/val",
        "names:",
    ]

    for class_id, name in enumerate(CLASES):
        yaml_content.append(f"  {class_id}: {name}")

    (OUTPUT_DIR / "data.yaml").write_text(
        "\n".join(yaml_content) + "\n",
        encoding="utf-8",
    )

    print("\n========== DATASET YOLO ==========")
    print(f"Imágenes copiadas: {imagenes_copiadas}")
    print(f"Entrenamiento: {len(conjuntos['train'])}")
    print(f"Validación: {len(conjuntos['val'])}")
    print(f"Cajas descartadas: {cajas_descartadas}")

    print("\nAnotaciones por clase:")

    for class_id, name in enumerate(CLASES):
        print(f"{class_id} - {name}: {conteo_clases[class_id]}")

    print(f"\nDataset generado en: {OUTPUT_DIR}")


if __name__ == "__main__":
    preparar()
