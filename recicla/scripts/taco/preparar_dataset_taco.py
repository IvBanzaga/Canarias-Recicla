
import json
import random
import shutil
from collections import Counter
from pathlib import Path

# ============================================================
# RUTAS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "datasets" / "taco" / "data"
ANNOTATIONS_FILE = DATA_DIR / "annotations.json"
OUTPUT_DIR = BASE_DIR / "datasets" / "taco_yolo"


# ============================================================
# CONFIGURACIÓN
# ============================================================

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


# ============================================================
# CARGA DE DATOS
# ============================================================

def cargar_datos():
    """Carga las anotaciones originales de TACO."""

    if not ANNOTATIONS_FILE.is_file():
        raise FileNotFoundError(
            f"No se encuentra el archivo: {ANNOTATIONS_FILE}"
        )

    with ANNOTATIONS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


# ============================================================
# CONVERSIÓN DE CAJAS
# ============================================================

def convertir_caja(bbox, image_width, image_height):
    """Convierte una caja COCO a coordenadas normalizadas YOLO."""

    x, y, width, height = bbox

    if image_width <= 0 or image_height <= 0:
        return None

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


# ============================================================
# PREPARACIÓN DEL DATASET
# ============================================================

def preparar():

    datos = cargar_datos()

    # --------------------------------------------------------
    # Categorías y clases
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Agrupar anotaciones por imagen
    # --------------------------------------------------------

    anotaciones_por_imagen = {}

    for annotation in datos["annotations"]:

        image_id = annotation["image_id"]

        category_name = categorias.get(
            annotation["category_id"]
        )

        if category_name not in nombre_a_id:
            continue

        anotaciones_por_imagen.setdefault(
            image_id, []
        ).append(annotation)

    # --------------------------------------------------------
    # Seleccionar imágenes con clases reconocidas
    # --------------------------------------------------------

    imagenes_validas = [
        image_id
        for image_id, annotations in anotaciones_por_imagen.items()
        if annotations
    ]

    random.shuffle(imagenes_validas)

    split_index = int(
        len(imagenes_validas) * TRAIN_RATIO
    )

    conjuntos = {
        "train": imagenes_validas[:split_index],
        "val": imagenes_validas[split_index:],
    }

    # --------------------------------------------------------
    # Preparar carpetas de salida
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Contadores
    # --------------------------------------------------------

    conteo_clases = Counter()
    imagenes_copiadas_por_split = Counter()

    cajas_descartadas = 0
    imagenes_no_encontradas = 0
    imagenes_sin_etiquetas = 0
    nombres_generados = set()

    # --------------------------------------------------------
    # Conversión y copia de imágenes
    # --------------------------------------------------------

    for split, image_ids in conjuntos.items():

        for image_id in image_ids:

            image = imagenes[image_id]

            image_path = DATA_DIR / image["file_name"]

            if not image_path.is_file():

                print(
                    f"Imagen no encontrada: {image_path}"
                )

                imagenes_no_encontradas += 1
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

                etiqueta = (
                    f"{class_id} "
                    + " ".join(
                        f"{value:.6f}" for value in caja
                    )
                )

                etiquetas.append(etiqueta)
                conteo_clases[class_id] += 1

            if not etiquetas:

                imagenes_sin_etiquetas += 1
                continue

            # ------------------------------------------------
            # Nombre único: lote + nombre original
            # ------------------------------------------------

            relative_path = Path(image["file_name"])

            filename = (
                f"{relative_path.parent.name}_"
                f"{relative_path.stem}"
            )

            if filename in nombres_generados:
                raise ValueError(
                    f"Nombre de archivo duplicado: {filename}"
                )

            nombres_generados.add(filename)

            destination_image = (
                OUTPUT_DIR / "images" / split
                / f"{filename}{relative_path.suffix.lower()}"
            )

            destination_label = (
                OUTPUT_DIR / "labels" / split
                / f"{filename}.txt"
            )

            # Copiar imagen
            shutil.copy2(
                image_path,
                destination_image,
            )

            # Crear etiqueta YOLO
            destination_label.write_text(
                "\n".join(etiquetas),
                encoding="utf-8",
            )

            imagenes_copiadas_por_split[split] += 1

    # ========================================================
    # GENERAR CONFIGURACIÓN YOLO
    # ========================================================

    yaml_content = [
        f"path: {OUTPUT_DIR.as_posix()}",
        "train: images/train",
        "val: images/val",
        "names:",
    ]

    for class_id, name in enumerate(CLASES):
        yaml_content.append(
            f"  {class_id}: {name}"
        )

    (OUTPUT_DIR / "data.yaml").write_text(
        "\n".join(yaml_content) + "\n",
        encoding="utf-8",
    )

    # ========================================================
    # RESUMEN Y VALIDACIÓN
    # ========================================================

    total_copiadas = sum(
        imagenes_copiadas_por_split.values()
    )

    total_seleccionadas = len(imagenes_validas)

    print("\n" + "=" * 50)
    print("       DATASET TACO - CONVERSIÓN YOLO")
    print("=" * 50)

    print("\nIMÁGENES")

    print(f"Imágenes originales:       {len(datos['images'])}")
    print(f"Imágenes seleccionadas:     {total_seleccionadas}")
    print(f"Imágenes copiadas:          {total_copiadas}")

    print(
        f"Entrenamiento:              "
        f"{imagenes_copiadas_por_split['train']}"
    )

    print(
        f"Validación:                 "
        f"{imagenes_copiadas_por_split['val']}"
    )

    print(f"Imágenes no encontradas:    {imagenes_no_encontradas}")
    print(f"Imágenes sin etiquetas:     {imagenes_sin_etiquetas}")
    print(f"Cajas descartadas:          {cajas_descartadas}")

    print("\nANOTACIONES POR CLASE")

    for class_id, name in enumerate(CLASES):

        print(
            f"{class_id} - {name}: "
            f"{conteo_clases[class_id]}"
        )

    print("\nVALIDACIÓN DE ARCHIVOS")

    errores = []

    for split in conjuntos:

        images_dir = OUTPUT_DIR / "images" / split
        labels_dir = OUTPUT_DIR / "labels" / split

        imagenes_split = {
            image.stem
            for image in images_dir.iterdir()
            if image.is_file()
        }

        etiquetas_split = {
            label.stem
            for label in labels_dir.glob("*.txt")
        }

        if imagenes_split != etiquetas_split:

            errores.append(
                f"Desajuste entre imágenes y etiquetas en {split}"
            )

        print(f"{split}:")
        print(f"  Imágenes: {len(imagenes_split)}")
        print(f"  Etiquetas: {len(etiquetas_split)}")

    if errores:

        print("\nERRORES DETECTADOS")

        for error in errores:
            print(f"- {error}")

        raise RuntimeError(
            "El dataset generado presenta inconsistencias."
        )

    print("\n" + "=" * 50)
    print(f"Dataset generado en: {OUTPUT_DIR}")
    print("Comprobación de imágenes y etiquetas: CORRECTA")
    print("=" * 50)


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    preparar()
