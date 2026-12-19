# Identificación y requisitos

**Estado:** definición documental derivada del dossier; decisiones nuevas marcadas como recomendación o pendiente. | **Fecha:** 2026-12-19.

**Aclaración confirmada por el propietario (2026-12-19):** buscador, fotografía, vídeo, asistente Cohere y catálogo JSON para Tenerife forman parte del MVP. Esta confirmación precisa el dossier original, que describía la explicación Cohere como opcional.

## 1. Identificación del proyecto

| Campo | Definición |
|---|---|
| Nombre | Recicla Canarias (provisional) |
| Tipo | Aplicación web responsive, informativa y demostrativa, con asistencia de visión artificial |
| Propósito | Ayudar a buscar residuos y consultar orientaciones para separarlos/gestionarlos |
| Usuarios | Público general, sin cuentas ni perfiles |
| Territorio inicial | Tenerife; ampliación a Canarias queda para una fase posterior |
| Uso declarado | Académico y demostrativo, no comercial |
| Estado observado | Hay dossier y prompt de análisis; no se encontraron fuentes de aplicación ni manifiestos frontend/backend en el repositorio inspeccionado |

Fuentes internas: [Prompt.md](../Proyectos/Reciclado/Prompt.md) y [dossier v2](../Proyectos/Reciclado/Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md).

## 2. Problema y límites del producto

Las personas pueden desconocer cómo separar determinados residuos y dónde depositarlos. El producto ofrece consulta manual y reconocimiento visual asistido. El sistema **no** puede inferir con certeza la composición química/material a partir de una detección genérica, ni garantizar que una regla general aplique a cada municipio.

Principios de resultado:

- Mostrar qué clase visual detectó el modelo, su confianza y, cuando exista, su caja.
- Separar la detección de la entrada del catálogo y de la instrucción territorial.
- Si no hay asociación clara, mostrar “sin correspondencia” o alternativas con incertidumbre.
- Solo una orientación local verificada puede presentarse como instrucción municipal; si falta, remitir a la fuente o servicio oficial.
- La explicación generada no es fuente de verdad ni autoridad de clasificación.

## 3. Requisitos funcionales

Se conservan los identificadores F-01…F-12 del dossier.

| ID | Requisito | Criterio observable propuesto |
|---|---|---|
| F-01 | Catálogo en JSON | API devuelve fichas válidas del catálogo sin depender de una base de datos |
| F-02 | Búsqueda | Filtra por nombre, sinónimo y categoría; vacío devuelve una lista vacía |
| F-03 | Territorio | Permite seleccionar isla y municipio solo si están en datos cargados; Tenerife es el alcance inicial |
| F-04 | Fotografía | Permite cargar/capturar únicamente formatos aprobados y explica errores de tipo/tamaño |
| F-05 | Detección | Ejecuta el modelo instalado sobre la entrada validada; versión/modelo identificables en evidencia técnica |
| F-06 | Resultado visual | Devuelve etiqueta, confianza y caja si la tarea/modelo la produce |
| F-07 | Asociación | Devuelve ficha asociada o estado explícito `unmapped`/`ambiguous`; no fuerza coincidencia |
| F-08 | Vídeo corto | Analiza vídeo dentro de límites aprobados; los límites se miden y validan antes de publicar |
| F-09 | Muestreo | Extrae un máximo acotado de fotogramas, secuencialmente |
| F-10 | Consolidación | Agrupa duplicados de fotogramas de modo determinista; conserva recuento y advertencias |
| F-11 | Asistente Cohere | Explica resultados y orienta usando detecciones y catálogo recuperados en backend; nunca recibe los medios ni inventa reglas |
| F-12 | Incertidumbre | Resultado de baja confianza, desconocido o ambiguo no se presenta como conclusión cierta |

Los umbrales de confianza son **pendientes**: deben calibrarse con datos de prueba representativos y no son universales.

## 4. Requisitos no funcionales

| ID | Requisito | Verificación propuesta |
|---|---|---|
| NFR-01 | Seguridad de carga | Casos válidos, MIME/extensión falsos, contenido corrupto, exceso de tamaño y dimensiones |
| NFR-02 | Límites de recursos | Medir RAM/CPU/tiempo; validar límites de bytes, duración y fotogramas |
| NFR-03 | Privacidad | No conservar medios tras la petición; no registrar contenidos, nombres originales ni secretos |
| NFR-04 | Degradación | Con Cohere disponible, la explicación forma parte del flujo MVP; si el proveedor falla, detección/catálogo siguen utilizables y el error del asistente se comunica explícitamente |
| NFR-05 | Trazabilidad | Modelo, versión, catálogo/fuente y fecha de revisión identificables sin exponer rutas locales |
| NFR-06 | Compatibilidad | Versiones fijadas tras validar Python, PyTorch/Ultralytics, OpenCV, Node y Vite juntos |
| NFR-07 | Operabilidad | Backend como servicio systemd con usuario dedicado y logs técnicos acotados |
| NFR-08 | Accesibilidad/UX | Resultados comunicados sin depender solo de color; controles de carga y error comprensibles |
| NFR-09 | Coste | No introducir servicios persistentes; coste de terceros revisado antes de publicar |
| NFR-10 | Veracidad | Métricas locales publicadas junto a límites; no usar benchmarks externos como rendimiento del servidor |

## 5. Incluido y excluido

**Incluido en el objetivo funcional:** catálogo JSON para Tenerife, búsqueda, selección territorial, fotografía, detección, asociación, incertidumbre, análisis de vídeo por fotogramas y asistente Cohere.

**Fuera de alcance:** cuentas, roles de usuario, base de datos, panel administrativo complejo, aplicación móvil nativa, streaming, identificación química, clasificación universal, entrenamiento desde cero, pagos, y Security Center. Wazuh, Suricata y Zeek pertenecen a una fase futura.

**Recomendación de secuenciación:** catálogo/búsqueda, foto, vídeo y Cohere son funcionalidades del MVP y deben tener criterios de aceptación. Si un límite técnico no se cumple, ajustar límites o solución y reestimar; no retirar una función confirmada sin nueva aprobación.

## 6. Requisitos territoriales

El Cabildo de Tenerife describe, con la salvedad “al menos”, contenedor amarillo para envases ligeros, azul para papel/cartón, verde para vidrio y gris/verde oscuro para resto. Su portal también publica orientación sobre qué depositar y puntos limpios. No se debe inferir de ello que todas las normas, horarios o instalaciones sean idénticos entre municipios o estén siempre actualizados. La aplicación debe almacenar fuente, ámbito, fecha de consulta/revisión y estado de verificación.

**PENDIENTE:** listado maestro fiable de municipios/IDs, diferencias municipales, reglas para materia orgánica y titular responsable de actualizar el catálogo.

## 7. Decisiones y ambigüedades detectadas

1. **Material frente a objeto:** “botella” no distingue plástico/vidrio. Resolver con clase específica validada, pregunta al usuario o estado ambiguo; no inferir por el recipiente genérico.
2. **Residuos orgánicos:** un detector de objetos cotidianos no determina que algo sea residuo ni que el municipio disponga de la misma fracción. Requiere entrada/contexto adicional y fuente territorial.
3. **Vídeo:** está confirmado dentro del MVP; duración/tamaño del dossier son valores orientativos y faltan límites de fotogramas, resolución y tiempos medidos.
4. **Cohere:** está confirmado dentro del MVP; faltan modelo, modalidad de clave, política de datos y presupuesto. Trial es limitado/no producción; su política de privacidad declara que el contenido de usuarios trial puede usarse para I+D.
5. **Licencia:** confirmar publicación del proyecto completo y licencias de pesos/datasets antes de seleccionar YOLO.
6. **Servidor:** CPU, versión de Ubuntu, acceso, red, CGNAT, IP/DNS, disponibilidad y espacio libre real no comprobados.
7. **Aceptación del detector:** no hay umbrales ni conjunto de prueba acordados.

## Fuentes

Fuentes internas: [dossier v2](../Proyectos/Reciclado/Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md). Fuentes consultadas el 2026-12-19: [Cabildo: contenedores](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/tipos-de-contenedores-de-reciclaje/), [COCO: clases del detector](https://docs.ultralytics.com/datasets/detect/coco/), [Cohere: privacidad](https://cohere.com/privacy) y [límites de API](https://docs.cohere.com/docs/rate-limits).
