# API y contratos

**Estado:** contrato propuesto para aprobación; no implementado ni probado. | **Fecha:** 2026-12-19.

## 1. Convenciones

- Prefijo recomendado: `/api/v1`.
- JSON UTF-8 para lecturas/respuestas; `multipart/form-data` para archivos.
- HTTPS en producción; el backend puede escuchar en loopback si se elige un proxy/túnel local como entrada. El método de publicación aún no está seleccionado ni configurado.
- Ninguna ruta devuelve ruta local, excepción, stack trace, nombre original del archivo o secreto.
- `request_id` correlaciona logs sin incluir contenido del archivo.
- Cada límite numérico de archivo, dimensiones, duración, fotogramas, concurrencia y timeout queda configurado por servidor y documentado; cliente no puede aumentarlo.

## 2. Endpoints candidatos

| Método | Ruta | Entrada | Salida/uso |
|---|---|---|---|
| GET | `/api/v1/health/live` | — | Proceso vivo, sin detalles de host |
| GET | `/api/v1/health/ready` | — | Preparación de API/modelo; no expone secretos |
| GET | `/api/v1/residuos` | `q`, `category`, `island_id`, `municipality_id` opcionales | Lista filtrada de fichas |
| GET | `/api/v1/residuos/{id}` | ID de catálogo | Ficha individual |
| GET | `/api/v1/territories` | — | Territorios efectivamente disponibles |
| POST | `/api/v1/detect/image` | `file`, `island_id?`, `municipality_id?` multipart | Detecciones, asociaciones, orientación y advertencias |
| POST | `/api/v1/detect/video` | `file`, territorio opcional multipart | Resumen y detecciones consolidadas; requisito del MVP con límites validados antes de publicar |
| POST | `/api/v1/explain` | IDs de detección/fichas y territorio | Explicación del asistente Cohere, basada solo en contexto reobtenido por servidor |

`/explain` forma parte del MVP. La UI puede invocarlo mediante una acción explícita del usuario para controlar coste y evitar llamadas innecesarias. Debe rechazar texto libre como fuente de instrucciones y no aceptar medios. La explicación determinista del catálogo puede acompañar la respuesta, pero no sustituye la integración Cohere confirmada.

## 3. Esquema de detección

Ejemplo orientativo:

```json
{
  "request_id": "id-no-secreto",
  "input_type": "image",
  "model": {
    "id": "modelo-aprobado",
    "version": "version-fijada"
  },
  "detections": [
    {
      "class_id": 39,
      "label": "bottle",
      "confidence": 0.0,
      "bbox_xyxy_normalized": [0.0, 0.0, 1.0, 1.0],
      "catalog_item_id": null,
      "association_status": "ambiguous",
      "guidance": null,
      "warnings": ["No se puede determinar el material solo con esta clase."]
    }
  ],
  "explanation": {
    "status": "not_requested",
    "text": null
  },
  "processing": {
    "frame_count": 1,
    "duration_ms": 0
  },
  "warnings": []
}
```

Los números del ejemplo son placeholders, no mediciones. `bbox_xyxy_normalized` propone coordenadas entre 0 y 1 en orden x1/y1/x2/y2; validar el contrato antes de exponerlo. `confidence` va entre 0 y 1. No devolver caja si no existe.

`association_status`: `matched`, `unmapped` o `ambiguous`. La `guidance` incluye tipo de alcance, estado de verificación y referencias de fuente; solo instrucciones verificadas pueden usarse como orientación local.

## 4. Contrato de carga

La documentación de FastAPI requiere `python-multipart` para formularios de archivo. Preferir `UploadFile` en vez de leer bytes ilimitados en memoria, pero ello **no sustituye** límites de request, decoder y espacio temporal.

Validaciones server-side:

1. Allowlist de extensión y formatos soportados (propuesta inicial imagen JPEG/PNG; vídeo MP4 con códec validado).
2. Comprobar firma/contenido y decodificar con librería actualizada; no confiar en `Content-Type` o filename.
3. Cotas de bytes y dimensiones/píxeles para imagen.
4. Cotas de bytes, duración real, resolución, fotogramas y tiempo para vídeo.
5. Nombre temporal aleatorio; almacenamiento fuera del webroot, permisos mínimos; cerrar y eliminar en `finally`.
6. Limitar concurrencia para no agotar RAM/CPU; responder explícitamente al exceso.

Límites del dossier (MP4 15–20 s, 30–50 MB, ~1 fps) son propuestas iniciales no validadas. Recomendación de primera prueba: empezar por la cota baja, 15 s/30 MB/≤15 fotogramas, y medir primero localmente; antes de publicar, medir además el camino navegador/Vercel → entrada HTTPS seleccionada → Ubuntu. Vídeo permanece en el alcance; si no cumple, ajustar límites o reestimar la implementación en lugar de omitirlo automáticamente. Límite de imagen queda pendiente.

## 5. Errores estables

| HTTP | Código sugerido | Caso |
|---:|---|---|
| 400 | `invalid_request` | Parámetros incompatibles |
| 404 | `not_found` | ID de catálogo no existente |
| 413 | `file_too_large` | Supera bytes/duración/fotogramas configurados |
| 415 | `unsupported_media_type` | Tipo/contenedor no admitido |
| 422 | `invalid_media` | Decodificación o validación semántica falla |
| 429 | `rate_limited` | Límite de peticiones/concurrencia |
| 503 | `model_unavailable` | Detector no listo |
| 502/503 | `explanation_unavailable` | Cohere no disponible; detección no se pierde |
| 504 | `processing_timeout` | Tiempo máximo alcanzado |

Formato:

```json
{
  "error": {
    "code": "unsupported_media_type",
    "message": "El formato no está admitido.",
    "request_id": "id-no-secreto"
  }
}
```

## 6. Cohere y respuesta degradada

La API del servidor recupera ficha/fuente desde JSON, envía solo el contexto de texto permitido a Cohere y valida la respuesta antes de devolverla. No envía imagen/vídeo, claves o datos personales. Ante error del proveedor, responde con `explanation.status = unavailable`, registra solo código y latencia sin prompt sensible y conserva los datos de detección.

La integración Cohere es un requisito del MVP; las claves trial tienen límite y no son aptas para producción. La modalidad de producción es facturable, con precio por modelo/uso sujeto a consulta actual. Antes de aceptación se requiere una prueba positiva con una clave provisionada de forma segura, además del caso degradado. No codificar un modelo de forma rígida sin comprobar disponibilidad y contrato.

## Fuentes consultadas

Consultadas el 2026-12-19: [FastAPI: subida de archivos](https://fastapi.tiangolo.com/tutorial/request-files/), [FastAPI: CORS](https://fastapi.tiangolo.com/tutorial/cors/), [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [Cohere Chat API v2](https://docs.cohere.com/v2/reference/chat), [precios Cohere](https://docs.cohere.com/docs/how-does-cohere-pricing-work) y [límites de Cohere](https://docs.cohere.com/docs/rate-limits).
