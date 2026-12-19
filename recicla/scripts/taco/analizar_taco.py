
import json
from collections import Counter
from pathlib import Path

# Directorio raíz del proyecto
BASE_DIR = Path(__file__).resolve().parents[2]

# Rutas del dataset
DATASET = Path("datasets/taco/data")
ANNOTATIONS = DATASET / "annotations.json"

# Cargar anotaciones
with ANNOTATIONS.open("r", encoding="utf-8") as file:
    taco = json.load(file)

images = taco["images"]
annotations = taco["annotations"]
categories = taco["categories"]

# Resumen general
print("\n===== RESUMEN TACO =====")
print(f"Imágenes registradas: {len(images)}")
print(f"Anotaciones: {len(annotations)}")
print(f"Categorías: {len(categories)}")

# Contar anotaciones por categoría
counts = Counter(
    annotation["category_id"]
    for annotation in annotations
)

category_names = {
    category["id"]: category["name"]
    for category in categories
}

print("\n===== CATEGORÍAS Y ANOTACIONES =====")

for category in categories:
    category_id = category["id"]
    name = category["name"]
    total = counts.get(category_id, 0)

    print(f"{category_id:3} | {name:40} | {total:5} objetos")

# Comprobar fotografías existentes
existing = 0
missing = 0

for image in images:
    image_path = DATASET / image["file_name"]

    if image_path.exists():
        existing += 1
    else:
        missing += 1

print("\n===== ARCHIVOS =====")
print(f"Fotografías encontradas: {existing}")
print(f"Fotografías ausentes: {missing}")
