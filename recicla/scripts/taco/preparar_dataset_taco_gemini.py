import json
import math
import random
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "taco" / "data"
ANNOTATIONS_FILE = DATA_DIR / "annotations.json"
OUTPUT_DIR = BASE_DIR / "datasets" / "taco_yolo"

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


def cargar_datos():
    if not ANNOTATIONS_FILE.is_file():
        raise FileNotFoundError(f"No se encuentra: {ANNOTATIONS_FILE}")

    with ANNOTATIONS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def convertir_caja(bbox, img_w, img_h):
    """Convierte una caja COCO [x, y, w, h] a coordenadas normalizadas YOLO."""
    if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
        return None

    try:
        x, y, w, h = map(float, bbox)
    except (TypeError, ValueError):
        return None

    if not all(math.isfinite(v) for v in (x, y, w, h)) or w <= 0 or h <= 0:
        return None

    x1 = max(0.0, min(x, img_w))
    y1 = max(0.0, min(y, img_h))
    x2 = max(0.0, min(x + w, img_w))
    y2 = max(0.0, min(y + h, img_h))

    bw = x2 - x1
    bh = y2 - y1
    if bw <= 0 or bh <= 0:
        return None

    cx = (x1 + bw / 2) / img_w
    cy = (y1 + bh / 2) / img_h
    return cx, cy, bw / img_w, bh / img_h


def recolectar_registros(datos):
    categorias = {cat["id"]: cat["name"] for cat in datos["categories"]}
    nombre_a_id = {
        nombre: class_id
        for class_id, nombres in enumerate(CLASES.values())
        for nombre in nombres
    }
    imagenes = {img["id"]: img for img in datos["images"]}

    anotaciones_por_imagen = defaultdict(list)
    for ann in datos["annotations"]:
        class_id = nombre_a_id.get(categorias.get(ann.get("category_id")))
        if class_id is not None:
            anotaciones_por_imagen[ann.get("image_id")].append((class_id, ann))

    registros = []
    nombres_usados = set()
    stats = {
        "imagenes_originales": len(imagenes),
        "imagenes_seleccionadas": 0,
        "imagenes_no_encontradas": 0,
        "imagenes_invalidas": 0,
        "imagenes_sin_etiquetas": 0,
        "cajas_descartadas": 0,
        "anotaciones_por_clase": Counter(),
    }

    for image_id, items in anotaciones_por_imagen.items():
        image = imagenes.get(image_id)
        if image is None:
            continue

        stats["imagenes_seleccionadas"] += 1
        image_path = DATA_DIR / image["file_name"]

        if not image_path.is_file():
            print(f"Imagen no encontrada: {image_path}")
            stats["imagenes_no_encontradas"] += 1
            continue

        w, h = image.get("width"), image.get("height")
        rel = Path(image["file_name"])
        ext = rel.suffix.lower()

        if (
            not isinstance(w, (int, float))
            or not isinstance(h, (int, float))
            or w <= 0
            or h <= 0
            or not ext
            or image_path.stat().st_size == 0
        ):
            stats["imagenes_invalidas"] += 1
            continue

        etiquetas = []
        conteo = Counter()
        for class_id, ann in items:
            caja = convertir_caja(ann.get("bbox"), w, h)
            if caja is None:
                stats["cajas_descartadas"] += 1
                continue
            etiquetas.append(
                f"{class_id} " + " ".join(f"{v:.8f}" for v in caja)
            )
            conteo[class_id] += 1

        if not etiquetas:
            stats["imagenes_sin_etiquetas"] += 1
            continue

        filename = f"{rel.parent.name}_{rel.stem}"
        if filename in nombres_usados:
            raise ValueError(f"Nombre de archivo duplicado: {filename}")
        nombres_usados.add(filename)

        registros.append({
            "src_path": image_path,
            "filename": filename,
            "image_name": f"{filename}{ext}",
            "labels": etiquetas,
        })
        stats["anotaciones_por_clase"].update(conteo)

    return registros, stats


def dividir_dataset(registros):
    if len(registros) < 2:
        raise ValueError("Se necesitan al menos 2 imágenes válidas.")

    mezclados = list(registros)
    random.Random(SEED).shuffle(mezclados)

    corte = max(1, min(int(len(mezclados) * TRAIN_RATIO), len(mezclados) - 1))
    return {"train": mezclados[:corte], "val": mezclados[corte:]}


def escribir_dataset(conjuntos, temp_dir):
    for split, registros in conjuntos.items():
        images_dir = temp_dir / "images" / split
        labels_dir = temp_dir / "labels" / split
        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)

        for reg in registros:
            shutil.copy2(reg["src_path"], images_dir / reg["image_name"])
            (labels_dir / f"{reg['filename']}.txt").write_text(
                "\n".join(reg["labels"]) + "\n",
                encoding="utf-8",
            )

    lineas_yaml = [
        "path: .",
        "train: images/train",
        "val: images/val",
        "names:",
        *(f'  {cid}: "{name}"' for cid, name in enumerate(CLASES)),
    ]
    (temp_dir / "data.yaml").write_text(
        "\n".join(lineas_yaml) + "\n",
        encoding="utf-8",
    )


def mostrar_resumen(stats, conjuntos):
    total_etiquetas = sum(stats["anotaciones_por_clase"].values())

    print("\n" + "=" * 50)
    print("       DATASET TACO - CONVERSIÓN YOLO")
    print("=" * 50)
    print(f"Imágenes originales:       {stats['imagenes_originales']}")
    print(f"Imágenes seleccionadas:    {stats['imagenes_seleccionadas']}")
    print(f"Entrenamiento (train):     {len(conjuntos['train'])}")
    print(f"Validación (val):          {len(conjuntos['val'])}")
    print(f"No encontradas:            {stats['imagenes_no_encontradas']}")
    print(f"Inválidas:                 {stats['imagenes_invalidas']}")
    print(f"Sin etiquetas válidas:     {stats['imagenes_sin_etiquetas']}")
    print(f"Cajas descartadas:         {stats['cajas_descartadas']}")

    print("\nANOTACIONES POR CLASE")
    for class_id, name in enumerate(CLASES):
        print(f"  {class_id} - {name:20}: {stats['anotaciones_por_clase'][class_id]}")

    print(f"\nTotal de etiquetas: {total_etiquetas}")
    print(f"Dataset generado en: {OUTPUT_DIR}")
    print("=" * 50)


def preparar():
    if OUTPUT_DIR.exists():
        raise FileExistsError(
            f"La carpeta de salida ya existe: {OUTPUT_DIR}\n"
            "Renómbrala o bórrala manualmente si quieres regenerarla."
        )

    datos = cargar_datos()
    registros, stats = recolectar_registros(datos)

    if not registros:
        raise RuntimeError("No se encontraron imágenes válidas.")

    conjuntos = dividir_dataset(registros)

    OUTPUT_DIR.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(
        tempfile.mkdtemp(prefix=".taco_yolo_tmp_", dir=OUTPUT_DIR.parent)
    )
    try:
        escribir_dataset(conjuntos, temp_dir)
        temp_dir.rename(OUTPUT_DIR)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    mostrar_resumen(stats, conjuntos)


if __name__ == "__main__":
    preparar()
