from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

# Ubicación esperada:
# scripts/garbage_detection/analizar_garbage_detection.py
BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = BASE_DIR / "datasets" / "garbage_detection"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
LABEL_EXTENSIONS = {".txt"}


def find_yaml_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )


def find_split_dirs(root: Path) -> dict[str, Path]:
    """Localiza carpetas train/val/test sin presuponer una estructura concreta."""
    found = {}
    for split in ("train", "val", "valid", "validation", "test"):
        matches = [
            p for p in root.rglob(split)
            if p.is_dir() and p.parent != root.parent
        ]
        if matches:
            found[split] = matches[0]
    return found


def parse_names_from_yaml(path: Path) -> list[str]:
    """Lectura sencilla de 'names:' en YAML, sin depender de PyYAML."""
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    names: list[tuple[int, str]] = []
    in_names = False

    for line in lines:
        if re.match(r"^\s*names\s*:", line):
            in_names = True
            inline = line.split(":", 1)[1].strip()
            if inline.startswith("[") and inline.endswith("]"):
                return [
                    item.strip().strip("'\"")
                    for item in inline[1:-1].split(",")
                    if item.strip()
                ]
            continue

        if in_names:
            match = re.match(r"^\s*(\d+)\s*:\s*(.*?)\s*$", line)
            if match:
                names.append((int(match.group(1)), match.group(2).strip("'\" ")))
            elif line.strip() and not line.startswith((" ", "\t", "#")):
                break

    return [name for _, name in sorted(names)]


def image_files(folder: Path) -> list[Path]:
    return [
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    ]


def inspect_labels(labels_dir: Path, num_classes: int | None):
    files = sorted(labels_dir.rglob("*.txt"))
    class_counts = Counter()
    problems = []
    total_boxes = 0

    for label_file in files:
        try:
            lines = label_file.read_text(encoding="utf-8-sig").splitlines()
        except OSError as exc:
            problems.append(f"{label_file}: no se pudo leer ({exc})")
            continue

        for line_number, raw in enumerate(lines, start=1):
            line = raw.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 5:
                problems.append(
                    f"{label_file.name}:{line_number}: se esperaban 5 campos, hay {len(parts)}"
                )
                continue
            try:
                class_id = int(parts[0])
                coords = [float(value) for value in parts[1:]]
            except ValueError:
                problems.append(f"{label_file.name}:{line_number}: valores no numéricos")
                continue

            if class_id < 0:
                problems.append(f"{label_file.name}:{line_number}: class_id negativo")
            if num_classes is not None and class_id >= num_classes:
                problems.append(
                    f"{label_file.name}:{line_number}: clase {class_id} fuera de rango "
                    f"(0-{num_classes - 1})"
                )
            if any(value < 0 or value > 1 for value in coords):
                problems.append(
                    f"{label_file.name}:{line_number}: coordenadas fuera del rango 0-1"
                )

            class_counts[class_id] += 1
            total_boxes += 1

    return files, class_counts, total_boxes, problems


def main():
    print("=" * 72)
    print("ANÁLISIS DEL DATASET: GARBAGE DETECTION")
    print("=" * 72)
    print(f"Proyecto : {BASE_DIR}")
    print(f"Dataset  : {DATASET_DIR}")

    if not DATASET_DIR.is_dir():
        raise FileNotFoundError(
            f"No existe la carpeta del dataset:\n{DATASET_DIR}\n"
            "Comprueba la ruta o ajusta DATASET_DIR en este script."
        )

    yaml_files = find_yaml_files(DATASET_DIR)
    print("\n[1] Archivos YAML")
    if yaml_files:
        for path in yaml_files:
            print(f"- {path.relative_to(DATASET_DIR)}")
    else:
        print("- No se encontraron archivos YAML.")

    class_names: list[str] = []
    yaml_with_names = None
    for path in yaml_files:
        parsed = parse_names_from_yaml(path)
        if parsed:
            class_names = parsed
            yaml_with_names = path
            break

    print("\n[2] Clases declaradas")
    if class_names:
        print(f"Fuente: {yaml_with_names.relative_to(DATASET_DIR)}")
        for index, name in enumerate(class_names):
            print(f"  {index}: {name}")
    else:
        print("- No se pudo extraer 'names' de ningún YAML.")

    print("\n[3] Estructura de imágenes y etiquetas")
    all_images = image_files(DATASET_DIR)
    all_labels = [
        p for p in DATASET_DIR.rglob("*.txt")
        if p.is_file()
    ]
    print(f"Imágenes encontradas : {len(all_images)}")
    print(f"TXT encontrados      : {len(all_labels)}")

    for folder in sorted(p for p in DATASET_DIR.iterdir() if p.is_dir()):
        imgs = image_files(folder)
        labels = [p for p in folder.rglob("*.txt") if p.is_file()]
        print(
            f"- {folder.name}: {len(imgs)} imágenes, {len(labels)} TXT"
        )

    print("\n[4] Particiones detectadas")
    split_dirs = find_split_dirs(DATASET_DIR)
    if split_dirs:
        for split, folder in split_dirs.items():
            imgs = image_files(folder)
            print(f"- {split}: {folder.relative_to(DATASET_DIR)} ({len(imgs)} imágenes)")
    else:
        print("- No se identificaron carpetas train/val/test.")

    print("\n[5] Validación de etiquetas YOLO")
    label_dirs = [
        p for p in DATASET_DIR.rglob("*")
        if p.is_dir() and p.name.lower() in {"labels", "label"}
    ]

    if not label_dirs:
        print("- No se encontraron carpetas labels/label.")
    else:
        for labels_dir in label_dirs:
            files, counts, total_boxes, problems = inspect_labels(
                labels_dir, len(class_names) if class_names else None
            )
            print(f"\nCarpeta: {labels_dir.relative_to(DATASET_DIR)}")
            print(f"Archivos de etiquetas: {len(files)}")
            print(f"Cajas anotadas       : {total_boxes}")
            for class_id, count in sorted(counts.items()):
                class_name = (
                    class_names[class_id]
                    if class_names and class_id < len(class_names)
                    else f"class_{class_id}"
                )
                print(f"  {class_id} - {class_name}: {count}")

            print(f"Incidencias: {len(problems)}")
            for problem in problems[:20]:
                print(f"  ! {problem}")
            if len(problems) > 20:
                print(f"  ... y {len(problems) - 20} incidencias más.")

    print("\n[6] Muestra de archivos")
    for path in all_images[:5]:
        print(f"- {path.relative_to(DATASET_DIR)}")
    for path in all_labels[:5]:
        print(f"- {path.relative_to(DATASET_DIR)}")

    print("\nAnálisis terminado. Este script solo lee el dataset; no modifica archivos.")


if __name__ == "__main__":
    main()
