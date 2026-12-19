# Riesgos y decisiones pendientes

**Estado:** evaluación de proyecto basada en dossier y documentación consultada; no son hallazgos de auditoría de código. | **Fecha:** 2026-12-19.

## 1. Registro de riesgos

| ID | Riesgo | Probabilidad / impacto | Respuesta | Estado |
|---|---|---|---|---|
| R-01 | Ultralytics AGPL-3.0 no encaja con la distribución deseada | Media / Alto | Confirmar publicación del código bajo AGPL o revisar licencia Enterprise/alternativa antes de seleccionar pesos | Pendiente |
| R-02 | Clases genéricas no permiten asociar material/destino correcto | Alta / Alto | Reducir clases; no inferir material; medir por clase; mantener sinónimos/manual fallback | Pendiente de evaluación |
| R-03 | Dataset con licencia incompleta o clases insuficientes | Media / Alto | Revisar licencias por imagen, atribución, cajas y proporción; no redistribuir sin permiso | Pendiente |
| R-04 | CPU/memoria del Ubuntu no soportan inferencia/vídeo aceptables | Desconocida / Alto | Recopilar especificaciones y medir p50/p95 y RAM antes de aceptar foto/vídeo | Pendiente |
| R-05 | CGNAT, mala conectividad o cortes del servidor doméstico | Desconocida / Alto | Elegir y validar una ruta HTTPS compatible con la red, ISP, DNS y uptime; definir aviso de indisponibilidad o alternativa de hosting | Pendiente |
| R-06 | Upload/procesamiento de vídeo supera timeout o límites de proxy | Media / Alto | Probar end-to-end con límites bajos; ajustar duración, resolución y muestreo y reestimar sin retirar la función confirmada | Pendiente |
| R-07 | Instrucción territorial incompleta, errónea o caducada | Media / Alto | Curador, fuente oficial por municipio, fecha y estado de verificación; no mostrar pendiente como hecho | Pendiente |
| R-08 | Cohere trial/prod cuesta o maneja datos de forma no aprobada | Media / Medio-Alto | Cohere es requisito del MVP; no enviar imágenes/vídeos y aprobar precio, clave, privacidad y política antes de integrar/publicar | Pendiente |
| R-09 | API sin autenticación recibe abuso de recursos | Media / Alto | Rate limit, límites duros, concurrencia, logs y disponibilidad; CORS no basta | Diseño requerido |
| R-10 | Plazo 40–50h insuficiente para entrenamiento/dataset/operación | Alta / Medio-Alto | No entrenar desde cero; reducir clases y complejidad técnica sin retirar funciones confirmadas; revisar plazo/esfuerzo | Pendiente |
| R-11 | Datos de prueba contienen personas/datos personales o no tienen consentimiento | Media / Alto | Dataset de prueba autorizado, minimizar captura y retención, revisión de privacidad | Pendiente |
| R-12 | Versiones incompatibles entre Python, PyTorch, YOLO, OpenCV y Ubuntu | Media / Medio | Matriz de compatibilidad y build reproducible antes de fijar versiones | Pendiente |

Probabilidad/impacto son valoraciones de planificación, no mediciones cuantitativas.

## 2. Decisiones con aprobación necesaria

| ID | Decisión | Recomendación | Si queda pendiente |
|---|---|---|---|
| D-01 | Licencia y publicación completa | No seleccionar Ultralytics hasta que el propietario confirme si acepta publicar el conjunto bajo AGPL-3.0 o prefiere otra vía | Bloquear distribución con Ultralytics |
| D-02 | Clases del MVP | Elegir 3–5 categorías con evidencia visual y utilidad; permitir `unmapped`/`ambiguous` | No asociar clases no aprobadas; conservar foto/vídeo y mostrar la incertidumbre |
| D-03 | Vídeo dentro del MVP | Confirmado por el propietario; probar síncrono con 15 s/30 MB/≤15 frames inicialmente y ajustar según evidencia | No retirar la función; ajustar límites/implementación, reestimar y solicitar aprobación antes de cualquier cambio de alcance |
| D-04 | Cohere | Confirmado por el propietario; definir modelo, modalidad de clave, presupuesto y privacidad antes de la integración y publicación | Mantener la integración en el plan; no exponer una llamada sin credenciales/configuración y aprobación adecuadas |
| D-05 | Datos territoriales | Tenerife primero; aprobar fuentes y responsable por municipio | Solo mostrar orientación general verificada |
| D-06 | Thresholds/aceptación IA | Definir métrica mínima y set de pruebas antes de medir | No afirmar calidad/fiabilidad |
| D-07 | Infraestructura | Confirmar CPU, versión Ubuntu, almacenamiento libre, red y dominio | No estimar rendimiento ni desplegar |
| D-08 | Política de archivos | Aprobar tipos/formats y límites de bytes/píxeles/duración/frames | Rechazar formatos no verificados |
| D-09 | Privacidad | Aprobar aviso, retención y tratamiento antes de público externo | No recoger fotos de usuarios reales |
| D-10 | Disponibilidad | Aceptar limitación doméstica o elegir hosting distinto | No prometer disponibilidad |

## 3. Puertas de decisión

- **G0 — Licencia:** confirmar licencias del modelo/pesos y datasets.
- **G1 — Host:** confirmar CPU/OS/recursos y conectividad sin acceder a secretos.
- **G2 — Imagen:** baseline medido; aprobar clases y umbrales.
- **G3 — Vídeo:** probar límites y timeout por el camino local y, cuando se elija, Vercel/entrada HTTPS/Ubuntu; si falla, ajustar límites/implementación y reestimar. Es una puerta de validación, no una decisión sobre si la función forma parte del MVP.
- **G4 — Cohere:** aprobar modelo/clave/coste/privacidad e integrar el asistente; la clave debe aprovisionarse de forma segura. Es requisito confirmado del MVP.
- **G5 — Publicación:** revisar avisos, fuentes territoriales, logging, minimización de datos y plan de recuperación.

No avanzar a una puerta dependiente hasta tener evidencia de la anterior. La presencia de una configuración no equivale a control verificado.

## 4. Cuestiones priorizadas para el propietario

1. ¿Se acepta publicar el proyecto completo bajo AGPL-3.0 si se usa Ultralytics?
2. ¿Qué límites iniciales de duración, tamaño, resolución y muestreo se prefieren para vídeo?
3. ¿Qué 3–5 objetos tienen prioridad y cuál es el significado práctico de “correcto”?
4. ¿Qué umbral por clase se considera suficiente para orientación académica?
5. ¿Quién mantiene las fuentes municipales y cada cuánto se revisan?
6. ¿Qué entrada HTTPS se elegirá para conectar Vercel con Ubuntu, y qué disponibilidad/red del host se aprueba? No compartir secretos ni IP públicas en el chat.
7. ¿Qué modelo, modalidad de clave y presupuesto de Cohere se autorizan, y debe la explicación generarse bajo demanda del usuario?
8. ¿Se usarán fotos propias autorizadas, imágenes públicas con licencia verificada o solo sets existentes?

## 5. Estado de evidencia

- **Confirmado por dossier:** intención académica, stack propuesto, primeras funciones y restricciones.
- **Confirmado por documentación pública consultada:** características descritas de servicios/tecnologías y licencias citadas en sus páginas.
- **No verificado:** estado técnico real del servidor, conectividad, calidad del modelo, costes futuros, licencias por cada imagen y calidad de instrucciones para todos los municipios.
- **No ejecutado:** pruebas de reconocimiento, carga, integración, seguridad, instalación o despliegue.

## Fuentes

Fuentes principales consultadas el 2026-12-19: [licencia Ultralytics](https://www.ultralytics.com/license), [TACO](https://github.com/pedropro/TACO), [TrashNet](https://github.com/garythung/trashnet), [Open Images](https://github.com/openimages/dataset/blob/main/READMEV1.md), [Cohere precios](https://docs.cohere.com/docs/how-does-cohere-pricing-work), [privacidad Cohere](https://cohere.com/privacy), [Cloudflare límites](https://developers.cloudflare.com/fundamentals/reference/connection-limits/) y fuentes del Cabildo listadas en [04-catalogo-y-datos.md](./04-catalogo-y-datos.md).
