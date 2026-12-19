# Catálogo y datos

**Estado:** esquema conceptual recomendado; no contiene instrucciones municipales nuevas. | **Fecha:** 2026-12-19.

## 1. Persistencia

Usar JSON versionado dentro del backend para el MVP. El catálogo es pequeño, de solo lectura en ejecución, revisable por Git y no necesita PostgreSQL/Redis. Validar estructura y relaciones al iniciar la API; un registro inválido debe producir un error de arranque visible, no descartarse silenciosamente.

El catálogo no es un sistema de gestión editorial. Definir responsable y proceso de revisión antes de aceptar instrucciones territoriales.

## 2. Modelo conceptual

| Entidad | Campos principales | Invariante |
|---|---|---|
| Residuo | `id`, `name`, `synonyms`, `category`, `visual_classes` | ID estable; los alias no afirman material sin evidencia |
| Orientación | `territory`, `guidance_type`, `instructions`, `verification_status`, `sources` | Una orientación municipal exige fuente para ese municipio |
| Fuente | `institution`, `title`, `url`, `consulted_at`, `reviewed_at` | URL y fecha identificables; no extrapolar alcance |
| Clase visual | `model_id`, `class_id`, `label` | Dependencia versionada con modelo/mapeo |
| Territorio | `island_id`, `municipality_id` | IDs de catálogo controlado, no cadenas libres del navegador |

Categorías ejemplo: envase, papel/cartón, vidrio, orgánico, resto, peligroso, otros. La lista definitiva necesita validación editorial y correspondencia con fuente oficial.

## 3. Ejemplo de registro pendiente

Este JSON ilustra la estructura, **no** declara un destino real ni una asociación de clase:

```json
{
  "id": "ejemplo-pendiente",
  "name": "Residuo pendiente de validar",
  "synonyms": [],
  "category": "other",
  "visual_classes": [],
  "guidance": [
    {
      "territory": {
        "island_id": "tenerife",
        "municipality_id": null
      },
      "guidance_type": "general",
      "instructions": null,
      "verification_status": "pending",
      "sources": [],
      "reviewed_at": null
    }
  ]
}
```

Valores recomendados de `verification_status`: `verified`, `pending`, `expired`. `guidance_type`: `municipal`, `island`, `regional_general`. Si el estado no es `verified`, la interfaz no debe presentar `instructions` como consejo territorial confirmado.

## 4. Jerarquía y publicación de información

1. Instrucción oficial del municipio para ese residuo.
2. Información oficial insular que indique su ámbito.
3. Orientación autonómica general, rotulada como general y no municipal.
4. Sin dato verificable: decirlo y enlazar al servicio oficial; no inventar horario, dirección, ubicación ni destino.

El Cabildo publica orientaciones para al menos cuatro fracciones de contenedores y puntos limpios de Tenerife. La frase “al menos” y las diferencias por municipio impiden codificarla como catálogo exhaustivo de todas las localidades. Horarios y cantidades admisibles deben tratarse como datos volátiles, con fecha de revisión.

## 5. Búsqueda y asociación

- Normalizar para búsqueda nombre/sinónimos (espacios, mayúsculas y diacríticos) sin perder el texto de presentación.
- Búsqueda inicial en memoria sobre JSON; sin motor externo.
- La asociación de clase a ficha debe usar tabla explícita con 0, 1 o varias coincidencias y reglas de ambigüedad.
- No inferir el material de una etiqueta genérica ni asignar automáticamente un contenedor.
- Si la ficha no tiene regla territorial verificada, devolver ficha informativa con estado pendiente, no una recomendación específica.

## 6. Control editorial y trazabilidad

Cada cambio en datos debe incluir fuente, fecha de comprobación, alcance geográfico, cambio de contenido y persona revisora. Una revisión debe marcar datos caducados y suprimir instrucciones que ya no estén respaldadas. Guardar enlaces y atribuciones; no copiar imágenes de fuentes sin revisar derechos.

Campos opcionales a valorar más adelante: `valid_from`, `valid_until`, `catalog_version`, `source_license`, `last_checked_by`. No requieren base de datos para el MVP.

## 7. Datos, privacidad y conservación

No guardar fotos ni vídeos después de procesarlos. No registrar filename, EXIF, contenido, coordenadas ni salida completa de Cohere. La imagen puede contener personas, matrículas, interiores u otros datos personales incidentales; mostrar un aviso de uso y pedir al usuario que enfoque el residuo. Eliminar metadatos cuando se normalice la imagen.

**Pendiente:** responsable del tratamiento, base jurídica, texto de privacidad, retención técnica, transferencias a Cohere y revisión aplicable a la distribución pública. No constituye asesoramiento legal.

## Fuentes

Consultadas el 2026-12-19: [Cabildo de Tenerife: contenedores](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/tipos-de-contenedores-de-reciclaje/) y [puntos limpios](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/puntos-limpios/); [Portal del Cabildo](https://www.tenerife.es/cada-residuo-a-su-contenedor). Esas fuentes acreditan las orientaciones que contienen, no un catálogo completo ni actualizaciones futuras.
