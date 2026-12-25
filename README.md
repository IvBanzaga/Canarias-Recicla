# Canarias Recicla --- AI Vision

Sistema experimental de visión artificial para identificar residuos
mediante una cámara y orientar sobre su separación en los contenedores
de reciclaje.

El proyecto utiliza modelos de detección de objetos basados en
**YOLO11n** y una interfaz local desarrollada con **Python y OpenCV**.
Está planteado como prototipo de aprendizaje y demostración; sus
predicciones son orientativas y no sustituyen las indicaciones oficiales
de gestión de residuos.

## Índice

1.  [Objetivo](#objetivo)
2.  [Funcionamiento actual](#funcionamiento-actual)
3.  [Modelos](#modelos)
4.  [Datasets](#datasets)
5.  [Estructura del proyecto](#estructura-del-proyecto)
6.  [Requisitos](#requisitos)
7.  [Instalación y ejecución](#instalación-y-ejecución)
8.  [Controles de la aplicación](#controles-de-la-aplicación)
9.  [Orientación de reciclaje](#orientación-de-reciclaje)
10. [Evaluación y mejora de modelos](#evaluación-y-mejora-de-modelos)
11. [Limitaciones conocidas](#limitaciones-conocidas)
12. [Licencias y atribuciones](#licencias-y-atribuciones)

## Objetivo

Canarias Recicla busca explorar cómo la visión artificial puede ayudar a
reconocer residuos y mostrar una orientación visual sobre su separación.

Los objetivos de esta fase son:

-   Detectar objetos en tiempo real mediante una webcam.
-   Comparar distintos modelos y conjuntos de datos.
-   Mostrar la clase detectada, su confianza y el número de objetos por
    categoría.
-   Relacionar las categorías visuales con una orientación de reciclaje
    prudente.
-   Mejorar progresivamente la calidad de las detecciones mediante
    evaluación y entrenamiento controlados.

## Funcionamiento actual

La aplicación captura imágenes de una cámara y las procesa con el modelo
seleccionado. La interfaz muestra el vídeo anotado y un panel lateral
con:

-   Selector entre los modelos TACO y GARBAGE.
-   Recuentos por clase.
-   Número total de objetos detectados.
-   FPS y tiempo de inferencia.
-   Detección principal y confianza.
-   Orientación de reciclaje asociada a la clase.
-   Controles para pausar, capturar, reiniciar y salir.

La inferencia se ejecuta localmente en CPU. No se requiere una cuenta de
usuario ni un servicio remoto para ejecutar el prototipo.

## Galería de la aplicación

### Detección con el modelo TACO

La interfaz muestra las detecciones sobre la imagen de la cámara, junto con
el recuento por categorías, el rendimiento y una orientación de reciclaje.

![Canarias Recicla AI Vision con el modelo TACO](assets/interfaz-taco.jpg)

### Panel de clasificación Garbage Detection

Vista del panel lateral con el recuento de objetos y las seis categorías
del modelo Garbage Detection.

![Panel de clasificación Garbage Detection](assets/panel-garbage-detection.jpg)

### Selector de modelos

La aplicación permite alternar entre los modelos TACO y Garbage Detection
desde la propia interfaz.

![Selector de modelos TACO y Garbage Detection](assets/selector-modelo-taco.jpg)

### Análisis en directo

Panel de seguimiento durante la ejecución, con el contador de objetos,
las categorías, los FPS y el tiempo de inferencia.

![Panel de análisis en directo](assets/analisis-en-directo.jpg)

## Modelos

La aplicación actual combina dos modelos independientes. El usuario
puede cambiar entre ellos durante la ejecución; no se fusionan sus
predicciones en una única inferencia.

  -----------------------------------------------------------------------
  Selector                Modelo                  Clases
  ----------------------- ----------------------- -----------------------
  TACO                    YOLO11n entrenado con   `plastic`, `glass`,
                          la conversión YOLO de   `metal`,
                          TACO                    `paper_cardboard`,
                                                  `flexible_packaging`

  GARBAGE                 YOLO11n entrenado con   `BIODEGRADABLE`,
                          Garbage Detection       `CARDBOARD`, `GLASS`,
                                                  `METAL`, `PAPER`,
                                                  `PLASTIC`
  -----------------------------------------------------------------------

Rutas de pesos configuradas actualmente en el script:

``` text
runs/recicla/
├── taco_5_clases_finetuning/
│   └── weights/best.pt
└── garbage_detection_prueba/
    └── weights/best.pt
```

Los nombres de las carpetas deben coincidir con las ejecuciones
existentes en el entorno local. Si se cambian los nombres o la ubicación
de los pesos, hay que actualizar las rutas en la configuración del
script.

### Parámetros actuales de inferencia

  Parámetro                                       Valor
  ----------------------------------------- -----------
  Tamaño de imagen (`IMAGE_SIZE`)                   416
  Confianza mínima inicial (`CONFIDENCE`)          0.25
  Dispositivo                                       CPU
  Índice de cámara                                    0
  Resolución solicitada a la cámara           640 × 480

## Datasets

### TACO

TACO es el conjunto utilizado para el modelo de cinco clases. En este
proyecto se conserva el dataset original y una conversión preparada para
YOLO:

``` text
datasets/
├── taco/       # Datos originales
└── taco_yolo/  # Conversión para entrenamiento YOLO
```

La conversión utilizada contiene 1.351 imágenes: 1.080 para
entrenamiento y 271 para validación. La taxonomía de cinco clases agrupa
categorías del conjunto original.

### Garbage Detection

Este conjunto ya está organizado para YOLO y contiene seis clases:

``` text
datasets/
└── garbage_detection/
    ├── train/
    │   ├── images/
    │   └── labels/
    ├── valid/
    │   ├── images/
    │   └── labels/
    ├── test/
    │   ├── images/
    │   └── labels/
    └── data.yaml
```

Se mantienen las particiones originales `train`, `valid` y `test`.

### Posibles ampliaciones

Se están estudiando otros conjuntos de datos, entre ellos NAVER Recycle
Trash Dataset, SALSA, SortWaste y ZeroWaste. Son candidatos de
investigación, no fuentes integradas todavía en el entrenamiento actual.

Antes de incorporar cualquier dataset se deben revisar:

-   Licencia y condiciones de uso.
-   Categorías y correspondencia con la taxonomía del proyecto.
-   Calidad de las anotaciones.
-   Duplicados y posibles imágenes compartidas entre conjuntos.
-   Compatibilidad de formato y distribución de clases.
-   Separación de entrenamiento, validación y prueba para evitar
    contaminación entre particiones.

No se deben mezclar datasets sin armonizar previamente sus etiquetas.

## Estructura del proyecto

Estructura de referencia de los componentes principales:

``` text
recicla/
├── datasets/
│   ├── taco/
│   ├── taco_yolo/
│   └── garbage_detection/
├── runs/
│   └── recicla/
│       ├── taco_5_clases-4/
│       ├── taco_5_clases_finetuning/
│       └── garbage_detection_prueba/
├── scripts/
│   ├── taco/
│   ├── garbage_detection/
│   └── comparar_modelos_taco.py
├── .venv-vision/
└── README.md
```

La estructura puede variar según los experimentos realizados. Los
directorios de resultados de Ultralytics guardan pesos, métricas,
gráficas y registros de cada ejecución.

## Requisitos

Entorno utilizado durante el desarrollo y las pruebas:

-   Windows 11 y PowerShell.
-   Python 3.14.0.
-   Ultralytics 8.4.250.
-   PyTorch 2.16.0+cpu.
-   OpenCV (`cv2`).
-   NumPy.
-   Webcam compatible con OpenCV.

El entrenamiento y la inferencia de referencia se realizan en CPU. No se
presupone disponibilidad de GPU.

## Instalación y ejecución

Los comandos siguientes están pensados para ejecutarse desde la raíz del
proyecto.

### 1. Crear o activar el entorno virtual

Si el entorno ya existe:

``` powershell
.\.venv-vision\Scripts\Activate.ps1
```

También se puede ejecutar Python sin activar el entorno:

``` powershell
.\.venv-vision\Scripts\python.exe --version
```

### 2. Instalar dependencias

Instala las dependencias definidas para el proyecto en su entorno
virtual. Como referencia, las bibliotecas principales utilizadas son:

``` text
ultralytics
opencv-python
numpy
```

No instales versiones adicionales o actualizaciones de forma automática
si el objetivo es reproducir un experimento ya realizado. Comprueba
primero las versiones del entorno.

### 3. Ejecutar la aplicación de visión

La aplicación actual se encuentra en el script de visión configurado en
el proyecto. Por ejemplo, si está guardado en `scripts`:

``` powershell
.\.venv-vision\Scripts\python.exe .\scripts\canarias_recicla_ai_vision.py
```

Comprueba que existen los dos archivos `best.pt` en las rutas indicadas
en la configuración del script y que la webcam está disponible.

## Controles de la aplicación

  Control       Acción
  ------------- ----------------------------------------
  `1`           Seleccionar modelo TACO
  `2`           Seleccionar modelo GARBAGE
  `Espacio`     Pausar o reanudar
  `+` / `-`     Aumentar o reducir la confianza mínima
  `R`           Restablecer la confianza a 0.25
  `C`           Guardar una captura
  `Q` / `Esc`   Cerrar la aplicación

Los botones del panel también permiten realizar las acciones
disponibles.

## Orientación de reciclaje

La aplicación relaciona las clases visuales con indicaciones generales:

  Clase detectada   Orientación mostrada
  ----------------- -----------------------------------------
  Plástico          Amarillo: solo envases de plástico
  Metal             Amarillo: envases metálicos y latas
  Envase flexible   Amarillo: envases y envoltorios ligeros
  Vidrio            Iglú verde: botellas y tarros de vidrio
  Papel / cartón    Azul: papel y cartón limpios
  Biodegradable     Marrón: residuos orgánicos compostables

**La clase detectada no siempre permite conocer el objeto ni su uso.**
Por ejemplo, detectar plástico no demuestra que sea un envase; tampoco
todo objeto de vidrio, metal o plástico debe depositarse en el
contenedor asociado a los envases.

La recomendación debe interpretarse como una ayuda orientativa y
contrastarse con las normas municipales y las indicaciones oficiales
vigentes en Canarias. Los residuos especiales, voluminosos, peligrosos o
no identificables pueden requerir un punto limpio u otro circuito
específico.

## Evaluación y mejora de modelos

Los modelos se comparan usando el mismo conjunto de validación y los
mismos parámetros. Las métricas principales son:

-   **Precisión:** proporción de predicciones positivas que son
    correctas.
-   **Recall:** proporción de objetos reales que el modelo consigue
    detectar.
-   **mAP50:** precisión media con umbral IoU de 0,50.
-   **mAP50-95:** media de mAP en varios umbrales IoU.

Los resultados de entrenamiento no bastan por sí solos para elegir el
modelo de la aplicación. Antes de sustituir unos pesos por otros:

1.  Validar ambos modelos sobre las mismas imágenes y etiquetas.
2.  Comparar resultados por clase, no solo la métrica global.
3.  Probar ambos modelos con los mismos objetos y condiciones de cámara.
4.  Revisar falsos positivos y objetos no detectados.
5.  Conservar los pesos anteriores para poder volver atrás.

No se deben sobrescribir los pesos de experimentos anteriores. Cada
entrenamiento debe guardar sus resultados en una carpeta identificable.

## Limitaciones conocidas

-   El rendimiento depende de la iluminación, distancia, orientación,
    oclusiones y calidad de la cámara.
-   Las clases de los datasets no describen necesariamente el destino de
    reciclaje de cada objeto.
-   Las categorías con pocas muestras, como vidrio en la validación
    actual de TACO, pueden presentar métricas inestables.
-   El prototipo no identifica de forma fiable todos los objetos ni
    sustituye una clasificación humana.
-   La inferencia en CPU puede limitar los FPS.
-   Los resultados obtenidos con los datasets de entrenamiento no
    garantizan el mismo rendimiento en escenarios reales.

## Licencias y atribuciones

Antes de redistribuir datasets, imágenes, pesos o modelos, revisa las
licencias y condiciones de cada fuente. La licencia del código del
proyecto no concede automáticamente derechos sobre los datasets ni sobre
los modelos preentrenados.

Documenta en el repositorio la procedencia, versión, licencia y
transformaciones aplicadas a cada conjunto de datos incorporado.

------------------------------------------------------------------------

**Estado del proyecto:** prototipo experimental de visión artificial.
Los modelos y datasets descritos corresponden a la configuración de
desarrollo documentada; las nuevas fuentes de datos se consideran
candidatas hasta que hayan sido revisadas e integradas.
