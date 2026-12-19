import json
import random
import shutil
import tempfile
from collections import Counter, defaultdict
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

CLASE_A_ID = {
    nombre: class_id
    for class_id, nombre in enumerate(CLASES)
}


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

    if image_width <= 0 or image_height <= 0:
        return None

    if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
        return None

    try:
        x, y, width, height = map(float, bbox)
    except (TypeError, ValueError):
        return None

    if not all(map(lambda value: value == value and abs(value) != float("inf"),
                   (x, y, width, height))):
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
# PREPARACIÓN DE ANOTACIONES
# ============================================================

def preparar_anotaciones(datos):
    """Construye los mapas de categorías, imágenes y anotaciones."""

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

    anotaciones_por_imagen = defaultdict(list)

    for annotation in datos["annotations"]:
        image_id = annotation.get("image_id")
        category_name = categorias.get(annotation.get("category_id"))

        if category_name not in nombre_a_id:
            continue

        anotaciones_por_imagen[image_id].append(annotation)

    return imagenes, anotaciones_por_imagen, categorias, nombre_a_id


# ============================================================
# PREPARACIÓN DEL DATASET
# ============================================================

def preparar_registros(imagenes, anotaciones_por_imagen, categorias,
                       nombre_a_id, directorio_temporal):
    """
    Comprueba imágenes y anotaciones antes de dividir el dataset.
    Copia primero las imágenes válidas a una carpeta temporal.
    """

    registros = []
    nombres_generados = set()

    estadisticas = {
        "imagenes_originales": len(imagenes),
        "imagenes_seleccionadas": 0,
        "imagenes_copiadas": 0,
        "imagenes_no_encontradas": 0,
        "imagenes_invalidas": 0,
        "imagenes_sin_etiquetas": 0,
        "cajas_descartadas": 0,
        "anotaciones_por_clase": Counter(),
    }

    directorio_preparacion = directorio_temporal / "preparacion"
    directorio_preparacion.mkdir(parents=True, exist_ok=True)

    for image_id, anotaciones in anotaciones_por_imagen.items():
        image = imagenes.get(image_id)

        if image is None:
            continue

        estadisticas["imagenes_seleccionadas"] += 1

        image_path = DATA_DIR / image["file_name"]

        if not image_path.is_file():
            print(f"Imagen no encontrada: {image_path}")
            estadisticas["imagenes_no_encontradas"] += 1
            continue

        width = image.get("width")
        height = image.get("height")

        if (
            not isinstance(width, (int, float))
            or not isinstance(height, (int, float))
            or width <= 0
            or height <= 0
        ):
            estadisticas["imagenes_invalidas"] += 1
            continue

        etiquetas = []
        conteo_registro = Counter()
        cajas_descartadas_registro = 0

        for annotation in anotaciones:
            category_name = categorias.get(annotation.get("category_id"))

            if category_name not in nombre_a_id:
                continue

            class_id = nombre_a_id[category_name]

            caja = convertir_caja(
                annotation.get("bbox"),
                width,
                height,
            )

            if caja is None:
                cajas_descartadas_registro += 1
                continue

            etiqueta = (
                f"{class_id} "
                + " ".join(f"{value:.8f}" for value in caja)
            )

            etiquetas.append(etiqueta)
            conteo_registro[class_id] += 1

        if not etiquetas:
            estadisticas["imagenes_sin_etiquetas"] += 1
            estadisticas["cajas_descartadas"] += cajas_descartadas_registro
            continue

        relative_path = Path(image["file_name"])
        filename = (
            f"{relative_path.parent.name}_{relative_path.stem}"
        )

        if filename in nombres_generados:
            raise ValueError(
                f"Nombre de archivo duplicado: {filename}"
            )

        nombres_generados.add(filename)

        extension = relative_path.suffix.lower()
        if not extension:
            estadisticas["imagenes_invalidas"] += 1
            continue

        nombre_imagen = f"{filename}{extension}"
        ruta_temporal = directorio_preparacion / nombre_imagen

        try:
            shutil.copy2(image_path, ruta_temporal)

            if not ruta_temporal.is_file() or ruta_temporal.stat().st_size == 0:
                raise OSError("La copia no existe o está vacía.")

        except OSError as error:
            ruta_temporal.unlink(missing_ok=True)
            estadisticas["imagenes_invalidas"] += 1
            print(f"No se pudo copiar {image_path}: {error}")
            continue

        registros.append({
            "image_id": image_id,
            "filename": filename,
            "image_name": nombre_imagen,
            "image_path": ruta_temporal,
            "labels": etiquetas,
            "class_counts": conteo_registro,
            "invalid_boxes": cajas_descartadas_registro,
        })

        estadisticas["imagenes_copiadas"] += 1
        estadisticas["cajas_descartadas"] += cajas_descartadas_registro
        estadisticas["anotaciones_por_clase"].update(conteo_registro)

    return registros, estadisticas


# ============================================================
# DIVISIÓN TRAIN / VALIDACIÓN
# ============================================================

def dividir_dataset(registros):
    """Divide únicamente los registros que ya han sido validados."""

    if len(registros) < 2:
        raise ValueError(
            "No hay suficientes imágenes válidas para crear "
            "los conjuntos train y val."
        )

    registros_mezclados = list(registros)
    generador = random.Random(SEED)
    generador.shuffle(registros_mezclados)

    split_index = int(len(registros_mezclados) * TRAIN_RATIO)
    split_index = max(1, min(split_index, len(registros_mezclados) - 1))

    return {
        "train": registros_mezclados[:split_index],
        "val": registros_mezclados[split_index:],
    }


# ============================================================
# ESCRITURA DE IMÁGENES Y ETIQUETAS
# ============================================================

def escribir_conjuntos(conjuntos, directorio_temporal):
    """Crea las carpetas YOLO y escribe imágenes y etiquetas."""

    conteo_clases = Counter()
    imagenes_por_split = Counter()

    directorio_preparacion = directorio_temporal / "preparacion"

    for split, registros in conjuntos.items():
        images_dir = directorio_temporal / "images" / split
        labels_dir = directorio_temporal / "labels" / split

        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)

        for registro in registros:
            image_destination = images_dir / registro["image_name"]
            label_destination = labels_dir / f"{registro['filename']}.txt"

            shutil.move(
                str(registro["image_path"]),
                image_destination,
            )

            label_destination.write_text(
                "\n".join(registro["labels"]) + "\n",
                encoding="utf-8",
            )

            imagenes_por_split[split] += 1
            conteo_clases.update(registro["class_counts"])

    shutil.rmtree(directorio_preparacion, ignore_errors=True)

    return imagenes_por_split, conteo_clases


# ============================================================
# GENERAR CONFIGURACIÓN YOLO
# ============================================================

def generar_data_yaml(directorio_temporal):
    """Genera la configuración de clases y rutas para YOLO."""

    yaml_content = [
        "path: .",
        "train: images/train",
        "val: images/val",
        "names:",
    ]

    for class_id, name in enumerate(CLASES):
        yaml_content.append(
            f'  {class_id}: "{name}"'
        )

    (directorio_temporal / "data.yaml").write_text(
        "\n".join(yaml_content) + "\n",
        encoding="utf-8",
    )


# ============================================================
# VALIDACIÓN FINAL
# ============================================================

def validar_dataset(directorio_temporal):
    """Comprueba correspondencia y contenido de imágenes y etiquetas."""

    errores = []
    resumen = {
        "train": 0,
        "val": 0,
        "etiquetas": 0,
        "clases": Counter(),
    }

    for split in ("train", "val"):
        images_dir = directorio_temporal / "images" / split
        labels_dir = directorio_temporal / "labels" / split

        imagenes = {
            image.stem: image
            for image in images_dir.iterdir()
            if image.is_file()
        }

        etiquetas = {
            label.stem: label
            for label in labels_dir.glob("*.txt")
        }

        if set(imagenes) != set(etiquetas):
            errores.append(
                f"Desajuste entre imágenes y etiquetas en {split}"
            )

        resumen[split] = len(imagenes)

        for label_path in etiquetas.values():
            lineas = label_path.read_text(encoding="utf-8").splitlines()

            if not lineas:
                errores.append(f"Etiqueta vacía: {label_path}")
                continue

            for numero_linea, linea in enumerate(lineas, start=1):
                partes = linea.split()

                if len(partes) != 5:
                    errores.append(
                        f"Formato incorrecto: {label_path}, "
                        f"línea {numero_linea}"
                    )
                    continue

                try:
                    class_id = int(partes[0])
                    valores = [float(value) for value in partes[1:]]
                except ValueError:
                    errores.append(
                        f"Valor no numérico: {label_path}, "
                        f"línea {numero_linea}"
                    )
                    continue

                if not 0 <= class_id < len(CLASES):
                    errores.append(f"Clase fuera de rango: {label_path}")
                    continue

                if not all(0.0 <= value <= 1.0 for value in valores):
                    errores.append(
                        f"Coordenadas fuera de rango: {label_path}"
                    )
                    continue

                center_x, center_y, box_width, box_height = valores

                if box_width <= 0 or box_height <= 0:
                    errores.append(
                        f"Dimensiones de caja no válidas: {label_path}"
                    )
                    continue

                resumen["etiquetas"] += 1
                resumen["clases"][class_id] += 1

    yaml_path = directorio_temporal / "data.yaml"

    if not yaml_path.is_file():
        errores.append("No se ha generado data.yaml.")

    if resumen["train"] == 0 or resumen["val"] == 0:
        errores.append("Train y val deben contener imágenes.")

    if errores:
        raise RuntimeError(
            "El dataset generado presenta inconsistencias:\n- "
            + "\n- ".join(errores[:30])
        )

    return resumen


# ============================================================
# RESUMEN
# ============================================================

def mostrar_resumen(datos, estadisticas, conjuntos,
                    imagenes_por_split, validacion):
    """Muestra los resultados de la conversión."""

    total_seleccionadas = estadisticas["imagenes_seleccionadas"]
    total_copiadas = estadisticas["imagenes_copiadas"]

    print("\n" + "=" * 50)
    print("       DATASET TACO - CONVERSIÓN YOLO")
    print("=" * 50)

    print("\nIMÁGENES")
    print(f"Imágenes originales:       {estadisticas['imagenes_originales']}")
    print(f"Imágenes seleccionadas:     {total_seleccionadas}")
    print(f"Imágenes válidas copiadas:  {total_copiadas}")
    print(f"Entrenamiento:              {imagenes_por_split['train']}")
    print(f"Validación:                 {imagenes_por_split['val']}")
    print(f"Imágenes no encontradas:    {estadisticas['imagenes_no_encontradas']}")
    print(f"Imágenes inválidas:         {estadisticas['imagenes_invalidas']}")
    print(f"Imágenes sin etiquetas:     {estadisticas['imagenes_sin_etiquetas']}")
    print(f"Cajas descartadas:          {estadisticas['cajas_descartadas']}")

    print("\nANOTACIONES POR CLASE")

    for class_id, name in enumerate(CLASES):
        print(
            f"{class_id} - {name}: "
            f"{validacion['clases'][class_id]}"
        )

    print("\nVALIDACIÓN DE ARCHIVOS")

    for split in ("train", "val"):
        print(f"{split}:")
        print(f"  Imágenes: {validacion[split]}")
        print(f"  Etiquetas: {validacion[split]}")

    print(f"Total de etiquetas: {validacion['etiquetas']}")

    print("\n" + "=" * 50)
    print(f"Dataset generado en: {OUTPUT_DIR}")
    print("Comprobación de imágenes y etiquetas: CORRECTA")
    print("Validación del contenido YOLO: CORRECTA")
    print("=" * 50)


# ============================================================
# EJECUCIÓN
# ============================================================

def preparar():
    """
    Prepara el dataset sin modificar el original ni sobrescribir
    una carpeta de salida existente.
    """

    if OUTPUT_DIR.exists():
        raise FileExistsError(
            f"La carpeta de salida ya existe:\n{OUTPUT_DIR}\n\n"
            "No se eliminará ni sobrescribirá. "
            "Renómbrala o retírala manualmente si deseas regenerarla."
        )

    if not DATA_DIR.is_dir():
        raise FileNotFoundError(
            f"No se encuentra el directorio de datos: {DATA_DIR}"
        )

    datos = cargar_datos()

    imagenes, anotaciones_por_imagen, categorias, nombre_a_id = (
        preparar_anotaciones(datos)
    )

    directorio_temporal = Path(
        tempfile.mkdtemp(
            prefix=".taco_yolo_tmp_",
            dir=OUTPUT_DIR.parent,
        )
    )

    try:
        registros, estadisticas = preparar_registros(
            imagenes,
            anotaciones_por_imagen,
            categorias,
            nombre_a_id,
            directorio_temporal,
        )

        if not registros:
            raise RuntimeError(
                "No se han encontrado imágenes válidas para generar "
                "el dataset."
            )

        conjuntos = dividir_dataset(registros)

        imagenes_por_split, _ = escribir_conjuntos(
            conjuntos,
            directorio_temporal,
        )

        generar_data_yaml(directorio_temporal)

        validacion = validar_dataset(directorio_temporal)

        if (
            validacion["train"] != len(conjuntos["train"])
            or validacion["val"] != len(conjuntos["val"])
        ):
            raise RuntimeError(
                "El número de imágenes validado no coincide "
                "con la división calculada."
            )

        total_anotaciones = sum(
            estadisticas["anotaciones_por_clase"].values()
        )

        if validacion["etiquetas"] != total_anotaciones:
            raise RuntimeError(
                "El número de etiquetas escritas no coincide "
                "con las anotaciones procesadas."
            )

        # Publicar el dataset únicamente después de validar todo.
        if OUTPUT_DIR.exists():
            raise FileExistsError(
                f"La carpeta de salida apareció durante el proceso: "
                f"{OUTPUT_DIR}"
            )

        directorio_temporal.rename(OUTPUT_DIR)

        mostrar_resumen(
            datos,
            estadisticas,
            conjuntos,
            imagenes_por_split,
            validacion,
        )

    except Exception:
        if directorio_temporal.exists():
            shutil.rmtree(directorio_temporal, ignore_errors=True)
        raise


if __name__ == "__main__":
    try:
        preparar()
    except Exception as error:
        print(f"\nERROR: {error}")
        raise
