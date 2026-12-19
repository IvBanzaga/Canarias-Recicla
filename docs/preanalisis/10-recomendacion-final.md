# Recomendación final

**Estado:** propuesta para aprobación del propietario. | **Fecha:** 2026-12-19. | **No autoriza:** implementación, instalación, descarga, despliegue ni acceso al servidor.

## 1. Decisión recomendada

Continuar con un MVP progresivo, pequeño y verificable:

1. React + Vite para interfaz; Vercel como hosting estático.
2. FastAPI en Ubuntu para API y coordinación.
3. JSON validado, de solo lectura, para catálogo y territorios inicialmente.
4. YOLO26n COCO como **baseline experimental**, no como detector aprobado para reciclaje.
5. OpenCV si la prueba requiere decodificación/muestreo de vídeo.
6. Dejar pendiente la elección de la entrada HTTPS para conectar Vercel con la API Ubuntu; evaluar opciones cuando se autorice el despliegue.
7. Cohere como asistente requerido del MVP, limitado a explicar resultados y orientaciones respaldadas por el catálogo/detecciones. La UI puede invocarlo bajo demanda para controlar coste. No enviar medios.
8. Sin cuentas, base de datos, colas, Redis, Docker, microservicios ni Security Center en la primera fase.

## 2. Viabilidad

**Técnica:** viable como proyecto académico si las clases se reducen y la detección se comunica como asistencia con incertidumbre. No se acredita que el YOLO preentrenado cubra las clases propuestas, ni que el servidor procese vídeo dentro de los límites.

**Operativa:** viable de forma condicionada al CPU, disponibilidad eléctrica/Internet, CGNAT, DNS, políticas del hosting y posibilidad de mantener el servidor. Estas condiciones están pendientes.

**Licencias:** bloqueador de decisión antes de distribuir pesos/código: Ultralytics publica AGPL-3.0 para comunidad y contempla Enterprise si se desea mantener privado/cerrado. Confirmar modalidad y revisar licencia de pesos y cada dataset por separado.

**Plazo:** 10–12 días/40–50 h es una meta optimista, razonable solo con alcance estable, sin entrenamiento desde cero, servidor listo y pocos problemas de integración. El plan estima 43–54 h en bruto. Si la incertidumbre consume margen, reducir clases o complejidad y ajustar el calendario; no quitar vídeo ni Cohere, confirmados por el propietario como parte del MVP.

## 3. Fases de aceptación recomendadas

### Fase A — Catálogo sin IA

Catálogo JSON, búsqueda, fichas, selección territorial e instrucciones citadas. Debe funcionar independientemente del detector y de Cohere.

### Fase B — Foto y baseline

Subida segura de formatos admitidos, YOLO con versión identificada, resultados de detección y asociación no forzada. Habilitar solo las clases que pasen criterios definidos y acordados.

### Fase C — Vídeo

Procesamiento secuencial de MP4 corto y consolidación sencilla. Medir bytes, duración, códec, RAM/CPU y timeout en local y, más adelante, en la entrada HTTPS seleccionada. Si no cumple, ajustar límites/procesamiento y reestimar; no retirar la función confirmada ni añadir una cola sin demostrar necesidad.

### Fase D — Asistente Cohere

Integración requerida en el MVP, después de aprobar modelo, modalidad de clave, coste y privacidad. La salida debe ser explicativa, no normativa; conservar fuentes y texto estructurado del catálogo como autoridad, no enviar medios y comunicar explícitamente los errores del proveedor. Preferir una acción bajo demanda para controlar uso.

## 4. Criterios de aceptación a cerrar

Los criterios funcionales del dossier se mantienen. Antes de declarar el MVP listo, definir y comprobar:

- Cobertura de clases y límite de uso de cada clase.
- Métrica mínima por clase (precisión, recall y AP) y tamaño/procedencia del set.
- p50/p95 de inferencia de imagen y vídeo en el Ubuntu exacto; RAM pico.
- Tamaño/duración/fotogramas máximos y resultado al exceder límites.
- Cero persistencia intencional de fotos/vídeos tras procesar y revisión de logs.
- Fuentes territoriales y vigencia explícitas; pendientes no se presentan como verificados.
- Modo degradado si YOLO, la entrada HTTPS elegida o Cohere no están disponibles.
- Pruebas de API, UI y flujos completos ejecutadas con resultados registrados.

**No hay métricas de calidad, rendimiento o seguridad verificadas en este preanálisis.**

## 5. Aprobaciones solicitadas

| Prioridad | Aprobación |
|---|---|
| Bloqueante | ¿Se acepta publicar el proyecto completo bajo AGPL-3.0 o se buscará otra licencia/modelo? |
| Alta | ¿Cuáles son las 3–5 clases iniciales y qué asociaciones se consideran suficientemente seguras? |
| Alta | ¿Qué límites iniciales de duración, tamaño, resolución y muestreo se aplicarán al vídeo? |
| Alta | ¿Quién valida fuentes/guías por municipio y se responsabiliza de su revisión? |
| Alta | Confirmar las condiciones de red del host y elegir la futura entrada HTTPS sin compartir secretos ni IP públicas en el chat |
| Media | ¿Qué modelo, modalidad de clave y presupuesto se autorizan para el asistente Cohere requerido? |
| Media | ¿Qué umbral de precisión/recall por clase acepta el proyecto como demostración? |
| Media | ¿Qué conjunto de fotos autorizado se usará y quién confirma sus derechos/consentimiento? |

## 6. Resultado de este preanálisis

Se generaron once documentos en `docs/preanalisis/`. La investigación fue documental; no se inspeccionó el host, no se instalaron dependencias, no se descargaron pesos/datasets, no se ejecutó código de la aplicación y no se desplegó nada.

**Próximo paso:** revisar y aprobar (o corregir) las decisiones de la tabla anterior. Solo después iniciar el scaffold, manteniéndolo en el rol y alcance autorizados.

## 7. Fuentes principales

Referencias consultadas el 2026-12-19:

- Stack y servicios: [React](https://react.dev/learn), [Vite](https://vite.dev/guide/), [Vercel + Vite](https://vercel.com/docs/frameworks/frontend/vite), [FastAPI uploads](https://fastapi.tiangolo.com/tutorial/request-files/), [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/).
- IA/licencias: [YOLO26](https://docs.ultralytics.com/models/yolo26/), [COCO](https://docs.ultralytics.com/datasets/detect/coco/), [licencia Ultralytics](https://www.ultralytics.com/license), [TACO](https://github.com/pedropro/TACO), [TrashNet](https://github.com/garythung/trashnet), [Open Images](https://github.com/openimages/dataset/blob/main/READMEV1.md).
- Cohere: [API Chat v2](https://docs.cohere.com/v2/reference/chat), [pricing](https://docs.cohere.com/docs/how-does-cohere-pricing-work), [rate limits](https://docs.cohere.com/docs/rate-limits), [privacy](https://cohere.com/privacy).
- Seguridad y territorio: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [Cabildo: contenedores](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/tipos-de-contenedores-de-reciclaje/), [puntos limpios](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/puntos-limpios/).
- Referencia de partida: [Prompt.md](../Proyectos/Reciclado/Prompt.md) y [dossier Recicla Canarias v2](../Proyectos/Reciclado/Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md).
