# Plan de trabajo propuesto

**Estimación de partida:** 10–12 días laborables / 40–50 horas, conforme al dossier; no es compromiso ni resultado medido. La suma de tareas actual es 43–54 horas y todo el alcance confirmado —incluidos vídeo y Cohere— se mantiene. | **Plan:** después de aprobar decisiones pendientes y disponer de acceso autorizado al servidor. | **Fecha:** 2026-12-19.

## 1. Fases, esfuerzo y dependencias

| Periodo | Tareas | Esfuerzo estimado | Dependencia / hito |
|---|---|---:|---|
| Días 1–2 | Aprobar licencias, clases, privacidad y criterios; obtener especificaciones del host; scaffold frontend/backend; contratos y catálogo inicial | 6–8 h | Hito H1: alcance/stack/licencia aprobados |
| Días 3–4 | Catálogo JSON validado, búsqueda, fichas, selección territorial y primera integración API | 8–9 h | Hito H2: consulta manual operativa |
| Días 5–6 | Carga segura de imagen, baseline YOLO, respuesta estructurada, mapeo inicial y set de evaluación | 8–10 h | G0/G1; Hito H3: evaluación de imagen |
| Día 7 | UI de resultados, incertidumbre, errores y pruebas API/UX básicas | 4–5 h | H3 |
| Día 8 | Vídeo acotado: lectura secuencial, muestreo, consolidación, límites y prueba de proxy | 5–6 h | G3; si falla, ajustar/reestimar |
| Día 9 | Asistente Cohere, límites de coste, revisión de privacidad y modo degradado | 3–4 h | G4; modelo, clave y presupuesto aprobados |
| Días 10–11 | Vercel, API Ubuntu/systemd, selección de entrada HTTPS/CORS, protección del host y prueba de extremo a extremo | 6–8 h | G1; ingress, DNS y host aprobados |
| Día 12 | Regresión, métricas finales, correcciones y guía de instalación/uso | 3–4 h | Hito H7: aceptación y traspaso |

Suma estimada: **43–54 h** según dependencias y trabajo correctivo. El objetivo original de 40–50 h es **posible pero optimista**; si la estimación validada supera 50 h, ajustar el calendario o reducir complejidad/clases sin eliminar buscador, foto, vídeo, Cohere o catálogo. No incluir instalación de Security Center.

La fase de preanálisis está comprendida en los días 1–2 del calendario original del dossier. Si el trabajo de preanálisis consume más de ese margen o se demora la confirmación de servidor/licencia, debe revisarse la fecha final.

## 2. Camino crítico

```mermaid
flowchart LR
    A[Aprobar licencia y alcance] --> B[Confirmar host y conectividad]
    A --> C[Definir clases y test set]
    B --> D[API y ejecución local]
    C --> E[Baseline de detección]
    D --> E
    E --> F[Integración UI e incertidumbre]
    F --> G[Vídeo: prueba de límites]
    F --> K[Integración Cohere]
    G --> H[Publicación futura: Vercel + API HTTPS]
    K --> H
    H --> I[Verificación final]
    C -. paralelo .-> J[Curar fuentes de catálogo]
    J --> F
```

La revisión de fuentes del catálogo puede ir en paralelo con el scaffold. La integración Cohere puede desarrollarse en paralelo con la validación del detector, pero su prueba de aceptación requiere el contrato de detecciones y catálogo. El vídeo depende de una ruta de imagen estable y prueba de capacidad.

## 3. Hitos y criterios

- **H1 Alcance:** licencia, clases, privacidad, límites y responsables aprobados.
- **H2 Catálogo:** búsqueda por nombre/sinónimo y ficha con territorio/fuente/estado.
- **H3 Imagen:** entrada validada, detecciones estructuradas, métricas por clase y estados de ambigüedad visibles.
- **H4 Vídeo:** máximo de duración/bytes/frames probado; sin timeout ni fuga de temporales. Si falla, ajustar límites/solución y reestimar; no retirar la función confirmada sin nueva aprobación.
- **H5 Cohere:** prueba positiva con credencial provisionada de forma segura; explicación basada en texto y fuentes de catálogo; fallo del proveedor reportado explícitamente.
- **H6 Despliegue:** frontend y API accesibles por HTTPS; origen solo por ruta prevista; CORS explícito.
- **H7 Aceptación:** tests definidos ejecutados y resultados reportados como aprobados/fallidos/inconclusos.

El umbral de calidad del modelo debe fijarse antes de ejecutar la validación. No se declara éxito por un HTTP 200 ni por la mera aparición de una caja.

## 4. Recorte si el plazo disminuye

1. Reducir el número de clases iniciales y evitar entrenamiento desde cero; conservar búsqueda y fichas para el resto.
2. Simplificar interfaz, muestreo y explicación bajo demanda para contener complejidad/coste, sin retirar vídeo ni Cohere del alcance.
3. Si vídeo no cumple los límites medidos, ajustar límites/implementación y reestimar; no retirar la función confirmada.
4. No recortar validación de archivos, incertidumbre, licencia, HTTPS o eliminación de temporales.
5. Si el servidor no ofrece disponibilidad adecuada, decidir alternativa de hosting y reestimar; no desplegar en el host sin autorización.

## 5. Riesgos de calendario

No hay CPU comprobada, licencia aprobada, dataset curado, dominio ni conectividad confirmada. La transferencia de aprendizaje, adjudicación de derechos de imagen, prueba de múltiples codecs o cambios de arquitectura pueden añadir trabajo no representado. El periodo de 10–12 días supone decisiones rápidas, una persona ejecutora y alcance estable.

## 6. Evidencia y pruebas

El presente documento diseña hitos/pruebas; no afirma que estén ejecutados. Al implementar, asociar evidencia a commit/versiones, test ID, configuración no secreta, comandos ejecutados y salida resumida. Guardar datasets de evaluación de manera controlada y no versionar fotos/temporales no autorizados.

## Fuentes

Plan derivado del [dossier v2](../Proyectos/Reciclado/Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md), contrastado con [Cloudflare connection limits](https://developers.cloudflare.com/fundamentals/reference/connection-limits/) y [métricas Ultralytics](https://docs.ultralytics.com/guides/yolo-performance-metrics/), consultadas el 2026-12-19.
