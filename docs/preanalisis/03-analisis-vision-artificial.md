# Análisis de visión artificial

**Estado:** evaluación documental de candidatos; ningún modelo, dataset o benchmark se descargó o ejecutó. | **Fecha de consulta:** 2026-12-19.

## 1. Qué puede y qué no puede inferir el sistema

La detección de objetos localiza categorías visuales. No determina composición química, reciclabilidad, limpieza del envase, condición de residuo ni norma municipal. `bottle` no es equivalente a botella plástica o de vidrio; detectar alimento no demuestra que sea residuo orgánico.

La asociación al catálogo solo se permite cuando la relación entre clase visual y ficha tenga evidencia suficiente. El modelo, catálogo y guía territorial son etapas distintas.

## 2. Candidatos

| Candidato | Tarea/datos | Utilidad posible | Limitaciones y decisión |
|---|---|---|---|
| Ultralytics YOLO26n COCO | Detección de objetos; peso preentrenado COCO | Baseline rápido para probar botellas u objetos comunes | COCO ofrece 80 clases genéricas: incluye `bottle`, `wine glass`, `cup`, ciertos alimentos; no separa plástico/vidrio y no ofrece `can`, papel, cartón, batería o envase como clases de reciclaje. No es el detector final de todas las clases candidatas |
| TACO | Detección/segmentación de basura en contexto; anotaciones COCO | Mejor correspondencia con residuos en escenas reales; puede servir para validar clases y eventual fine-tuning | Dataset relativamente pequeño y de cola larga; clases originales escasas, agrupación necesaria; licencia de código no determina licencia de cada foto |
| TrashNet | Clasificación de imágenes aisladas en 6 categorías: glass, paper, cardboard, plastic, metal, trash; 2,527 imágenes informadas por el repositorio | Referencia para clasificación de material en condiciones controladas; comparación exploratoria | No es un conjunto de bounding boxes/detección de objetos; fondo blanco y objeto aislado limitan generalización a fotos de casa/calle; no entrenar detector YOLO directamente sin anotación/proceso adecuado |
| Open Images V7 | Dataset amplio, con anotaciones de cajas y muchas categorías | Buscar clases concretas si se verifican etiquetas y derechos | No es dataset de reciclaje; licencias por imagen deben revisarse; repositorio de datos fue archivado el 2026-12-08 según GitHub; tamaño/descargas innecesarios hasta decidir clases |
| Dataset propio anotado | Fotos de prueba/detección con consentimiento y licencias claras | Ajuste representativo a la cámara y entorno objetivo | Requiere obtener permiso, etiquetar, separar entrenamiento/prueba y revisar privacidad; esfuerzo fuera de la estimación base |

## 3. Licencias y procedencia

- **Ultralytics:** la licencia del software y de modelos/pesos del ecosistema no debe confundirse con la licencia de COCO. La página actual del proveedor describe AGPL-3.0 como opción comunitaria y Enterprise si no se desea publicar el proyecto completo bajo AGPL. Aunque el uso previsto sea académico, se necesita decisión del propietario sobre publicar código y revisión jurídica de las condiciones exactas.
- **COCO:** documentación de Ultralytics identifica la licencia del dataset COCO como CC BY 4.0. Esto no sustituye la licencia aplicable al código, los pesos ni a otras fuentes.
- **TACO:** el repositorio distribuye el código bajo MIT; el proyecto indica anotaciones bajo CC BY 4.0 y licencias individuales para imágenes, con URL/licencia en anotaciones. Debe conservarse atribución y comprobar cada imagen antes de redistribuirla o incluirla en un modelo/dataset derivado.
- **TrashNet:** GitHub muestra licencia MIT en el repositorio. Antes de redistribuir imágenes o pesos derivados, confirmar que los términos cubren las imágenes, no asumir que la licencia del código resuelve derechos de fotografía.
- **Open Images:** las anotaciones se identifican como CC BY 4.0 y las imágenes aparecen con CC BY 2.0; su documentación advierte que no garantiza el estado de licencia de cada imagen y pide verificarlo. Conservar URL original, autor y licencia por archivo. El repositorio de datos aparece archivado en diciembre de 2026.

Mantener un inventario `componente → versión → licencia → URL → uso → atribución`, incluyendo librerías transitivas, pesos, datasets y muestras.

## 4. Estrategia recomendada

1. **Antes del modelo:** aprobar de 3 a 5 clases útiles y visualmente distinguibles; resolver qué se hace con botellas de material incierto y con objetos que no sean residuos.
2. **Baseline:** evaluar YOLO26n COCO sin fine-tuning. Su resultado sirve para decidir cobertura, no para declarar cobertura universal.
3. **Datos de prueba:** crear conjunto pequeño, documentado y separado de entrenamiento, con escenas representativas (luz, fondo, distancia, oclusión, objetos no admitidos y fotos sin objeto objetivo). Registrar fuente/consentimiento y no subir medios personales al repositorio.
4. **Métricas:** precisión, recall y AP por clase; mAP50 y mAP50-95; tasa de falsos positivos en “sin objeto”; matriz de confusión; latencia p50/p95 y RAM pico en el servidor exacto. Los benchmarks del fabricante son de su propio entorno, no evidencia del servidor doméstico.
5. **Ajuste:** solo si el baseline no cubre clases prioritarias y existe dataset permitido con cajas. Empezar de pesos preentrenados; no entrenar desde cero. El uso de TACO puede requerir mapeo de categorías y revisar licencias. No recomendar entrenamiento hasta medir disponibilidad de cómputo y horas.
6. **Calibración:** fijar umbrales por clase con validación y definir bandas “probable / baja confianza / ambigua”. La confianza del modelo no equivale automáticamente a probabilidad calibrada.
7. **Despliegue:** congelar modelo, checksum, licencia, versión y métrica; si una clase no pasa criterio aprobado, no asociarla a una recomendación categórica, pero mantener fotografía/vídeo y catálogo en el MVP.

Los valores de aceptación numéricos **no están confirmados**. La recomendación es acordar umbral mínimo por clase antes de validar y publicar las métricas obtenidas, no seleccionar un número después de ver resultados.

## 5. Vídeo

El propietario confirma que el análisis de vídeo está dentro del MVP. El dossier propone MP4, 15–20 segundos, 30–50 MB y muestreo aproximado de 1 fotograma/segundo. Son límites candidatos, no probados. Recomiendo comenzar con el extremo bajo (15 s, 30 MB y no más de 15 fotogramas) como hipótesis de prueba; confirmar resolución, códec, RAM/CPU y tiempo completo por la ruta local y, cuando se decida, por la entrada HTTPS de producción. Decodificar secuencialmente, limitar fotogramas, consolidar por clase y ventana temporal, y eliminar el temporal siempre. Si el flujo no cumple los límites, ajustar el muestreo/límites o reestimar la solución; no retirar vídeo sin autorización.

IoU puede ayudar a agrupar cajas entre fotogramas próximos; ByteTrack queda aplazado. La consolidación no debe contabilizar detecciones repetidas como objetos distintos sin advertirlo. Si la ruta síncrona supera los timeouts, primero ajustar límites y procesamiento; solo evaluar una alternativa sencilla si las mediciones lo exigen.

## 6. Plan de evaluación, aún no ejecutado

| Prueba | Evidencia a conservar |
|---|---|
| Matriz de clases cubiertas y faltantes | Versión del modelo y mapeo completo |
| Test etiquetado por clase y “desconocido” | Origen autorizado, etiquetas y partición sin fuga |
| Evaluación de detección | P/R, AP, mAP, falsos positivos/negativos por clase |
| Rechazo de entrada/out-of-domain | Casos no admitidos y mensajes mostrados |
| CPU en Ubuntu objetivo | CPU/OS/modelo, p50/p95, RAM pico, temperatura si disponible |
| Vídeo | Contenedor/códec/duración/bytes/fotogramas, tiempo total y memoria |
| Revisión de resultados | Fecha, responsable y decisión de habilitar/aplazar cada clase |

**Resultado verificado actual:** ninguno; no se ejecutaron modelos ni pruebas.

## Fuentes consultadas

Consultadas el 2026-12-19: [Ultralytics YOLO26](https://docs.ultralytics.com/models/yolo26/), [clases COCO para detección](https://docs.ultralytics.com/datasets/detect/coco/), [guía de métricas](https://docs.ultralytics.com/guides/yolo-performance-metrics/), [licencia Ultralytics](https://www.ultralytics.com/license), [TACO](https://github.com/pedropro/TACO), [licencia del código TACO](https://github.com/pedropro/TACO/blob/master/LICENSE) y [página del dataset TACO](http://tacodataset.org/index), [TrashNet](https://github.com/garythung/trashnet) y [su licencia de repositorio](https://github.com/garythung/trashnet/blob/master/LICENSE), [Open Images V7](https://storage.googleapis.com/openimages/web/index.html), [README/licencias Open Images](https://github.com/openimages/dataset/blob/main/READMEV1.md).
