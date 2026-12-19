# Seguridad mínima del MVP

**Estado:** diseño recomendado; no es una auditoría de código ni controles implementados. | **Fecha:** 2026-12-19.

## 1. Límites de confianza

1. Navegador y archivos subidos son no confiables.
2. FastAPI valida formato/semántica antes de invocar parsers/modelo.
3. Modelo puede producir falsos positivos, falsos negativos y clases ambiguas.
4. Catálogo es información editorial: las instrucciones solo son confiables dentro de su fuente/territorio/vigencia.
5. Cohere es un componente requerido del MVP y proveedor externo; solo recibe datos de texto aprobados, nunca medios en este diseño.
6. La ruta de ingress pública está pendiente de decisión; el backend no debe confiar en cabeceras de proxy salvo que lleguen por un intermediario elegido y confiable.

## 2. Riesgos y controles mínimos

| Riesgo | Controles propuestos | Evidencia necesaria antes de declarar verificado |
|---|---|---|
| Archivo malicioso o formato falsificado | Allowlist; validar firma y decodificar; reescribir imagen a formato aceptado; nombre aleatorio; no usar ruta/filename del cliente | Casos válidos y negativos, tipo falso y archivo corrupto |
| Agotamiento de RAM/disco/CPU | Límites de bytes, píxeles, duración, fotogramas, tiempo, concurrencia y temporales; procesar vídeo secuencialmente; controlar temporales | Carga máxima simultánea y monitorización de memoria/espacio en servidor |
| Abuso de API pública | Rate limit y backoff; limitar operaciones costosas; origen escuchando en loopback detrás del ingress aprobado | Prueba de límites autorizada y evidencia de que no se puede eludir la entrada aprobada |
| Error de recomendación | Clases no son material; catálogo versionado; solo reglas con fuente; mostrar confianza/ambigüedad y servicio oficial | Casos de botella/material ambiguo y ficha pendiente |
| Exposición de datos | Retención cero de medios tras procesar; no loggear contenido, EXIF, filename ni datos personales; aviso al usuario; Cohere solo con texto mínimo | Inspección de logs/temporales y revisión de aviso |
| Fuga de clave Cohere | Clave solo en backend/gestor de secretos; nunca `VITE_`, Git, logs o respuesta HTTP | Búsqueda autorizada de nombres/config y verificación de panel sin revelar valor |
| CORS mal configurado | Allowlist exacta; métodos/cabeceras mínimos; sin comodín con credenciales | Preflight de orígenes permitidos y rechazados |
| Exposición del host | Cuenta Linux sin privilegios, firewall mínimo, API local, dependencias actualizadas, systemd y permisos separados | Revisión de configuración real del servidor antes de desplegar |
| Filtración por errores | Contrato de error fijo con request ID; no stack traces, rutas o internos | Tests para excepciones y error provider |
| LLM inventa reglas | Contexto acotado y obtenido de catálogo; el LLM solo redacta; fuente y estado se generan desde backend; modo degradado explícito | Pruebas adversariales de contradicción y proveedor caído |

`CORS` no es autenticación. Aunque no existan cuentas, una API pública puede recibir llamadas directas; límites y presupuesto son necesarios.

## 3. Validación de imágenes y vídeos

- No confiar en extensión, nombre, MIME o metadata proporcionada por el navegador.
- Aceptar solo formatos probados; rechazar archivos truncados/ilegibles.
- Establecer máximo de bytes antes de almacenar/procesar y límites de imagen decodificada.
- Para vídeo, validar duración mediante lectura, códec/contenedor, resolución, fotogramas y tiempo; no aceptar stream en vivo.
- Nombres de temporales generados por servidor; permisos restrictivos; nunca servir el archivo; eliminarlo tras éxito o error.
- Añadir timeout explícito al parser y al detector; concurrencia máxima baja y verificable.
- Respuestas 413/415/422/429/503/504 estables; no convertir timeout en resultado aparentemente correcto.
- Mantener dependencias de parsers y codecs soportadas y con parches.

OWASP advierte que MIME puede falsificarse, que firma no basta sola y recomienda allowlist, límites, nombres generados, almacenamiento fuera del webroot y defensa en profundidad.

## 4. CORS, transporte y red

- Frontend/API solo por HTTPS en producción.
- CORS limitado a los dominios reales del frontend y al origen localhost de desarrollo; no agregar comodines por conveniencia.
- Backend ligado a loopback si la futura entrada HTTPS funciona mediante un intermediario local.
- No abrir puertos entrantes del router para el MVP; no alterar SSH/Firewall remoto sin autorización y plan de cambio.
- Obtener IP cliente para rate limit únicamente desde cabeceras de proxy si la petición procede de la ruta confiable; ignorar `X-Forwarded-For` arbitrario.
- Ninguna solución de ingress resuelve por sí sola disponibilidad, timeout, configuración CORS ni abuso.

## 5. Cohere, privacidad y fallos

Cohere publica que la entrada/salida de usuarios de prueba puede recopilarse y utilizarse para investigación y desarrollo; entornos trial/investigación no están destinados a información personal. Por tanto:

- No enviar foto, vídeo, EXIF, nombre, ubicación ni texto libre personal.
- Enviar solo detecciones y fragmentos de catálogo mínimos, idealmente sin datos de usuario.
- Integrar el asistente Cohere en el MVP. Antes de producción, aprobar política, modelo, tipo de clave, precio y obligaciones de privacidad; provisionar credenciales solo por un mecanismo seguro.
- Proveedor caído → conservar detección, marcar explicación `unavailable` y no afirmar que generó texto.
- No incluir prompts/respuestas completos en logs de producción.

## 6. Registros y respuesta

Registrar timestamp, request ID, endpoint, resultado/código, bytes/fotogramas y duración acotados, versión del modelo y error técnico sanitizado. No registrar contenido de archivo, nombre, dirección IP completa de forma innecesaria, clave, prompt ni salida personal. Definir retención y acceso a logs antes de publicar. Mantener campos que en el futuro puedan alimentar Wazuh/Suricata, pero no instalar esos productos en el MVP.

## 7. Plan de verificación (diseñado, no ejecutado)

| ID | Diseño de prueba | Criterio |
|---|---|---|
| TEST-01 | Archivo válido JPEG/PNG y MP4 aprobado | Procesa y elimina temporal |
| TEST-02 | Extensión/MIME falseados y bytes no decodificables | Rechazo 415/422 sin stack trace |
| TEST-03 | Tamaño, dimensiones, duración, frames o concurrencia por encima del límite | Rechazo controlado; recursos se recuperan |
| TEST-04 | Cohere desconectado/timeout | Detección permanece; explicación marcada no disponible |
| TEST-05 | Hostname permitido y origen no autorizado | CORS correcto; CORS no se trata como control de acceso |
| TEST-06 | Guía municipal pendiente/ambigua | No se emite instrucción categórica |
| TEST-07 | Errores de decoder/modelo | Respuesta controlada, correlacionable y sin rutas/secretos |
| TEST-08 | Auditoría posterior de temporales y logs | Sin foto/video/EXIF/secreto/contenido personal |
| TEST-09 | Solicitud válida del asistente con clave de prueba autorizada | Explicación se apoya en ficha/fuente recuperada por servidor; no inventa instrucciones ni recibe medios |

Los TEST-01…TEST-09 son **diseños**, no ejecuciones. La prueba positiva de Cohere y la prueba de fallo son ambas necesarias. No se generaron hallazgos H-XX porque no se auditó una aplicación implementada.

## Fuentes consultadas

Consultadas el 2026-12-19: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/), [Cohere Privacy Policy](https://cohere.com/privacy), [Cohere API rate limits](https://docs.cohere.com/docs/rate-limits), [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/) y [Cloudflare connection limits](https://developers.cloudflare.com/fundamentals/reference/connection-limits/).
