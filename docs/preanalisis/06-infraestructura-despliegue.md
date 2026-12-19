# Infraestructura y despliegue

**Estado:** topología reflejada según aclaración del propietario; la entrada HTTPS sigue pendiente. No se accedió ni modificó el servidor. | **Fecha de consulta de fuentes:** 2026-12-19.

## 1. Topología propuesta

```mermaid
flowchart LR
    Browser[Usuario / navegador] -->|descarga de SPA| Vercel[Frontend React + Vite<br/>Vercel]
    Browser -->|VITE_API_URL| API_URL[API URL<br/>localhost en desarrollo / HTTPS en producción]
    API_URL -->|entrada futura por decidir| API[FastAPI<br/>Ubuntu Server]
    API --> Vision[YOLO + OpenCV<br/>foto/vídeo en backend]
    API --> Catalogo[Catálogo JSON<br/>backend]
    API -->|texto acotado| Cohere[Cohere API<br/>solicitud desde backend]
```

**Arquitectura confirmada:** Vercel publica solo los activos estáticos del frontend; el navegador llama a FastAPI en Ubuntu usando `VITE_API_URL`. El backend alojará el catálogo JSON, YOLO/OpenCV, el procesamiento futuro de foto/vídeo y las llamadas a Cohere. No se usarán funciones de Vercel para el backend.

La entrada HTTPS pública al backend aún no está seleccionada. Un reverse proxy, túnel u otra solución son alternativas por evaluar; no se ha creado ni configurado ninguna.

## 2. Estado real del servidor

**Dato reportado en el dossier, no comprobado en el host:** Ubuntu Server, 16 GB de RAM y aproximadamente 5 TB de almacenamiento. **Desconocido:** CPU/modelo y núcleos, versión de Ubuntu, espacio libre, uso actual, memoria disponible, arquitectura, temperaturas, dependencias, codecs, conectividad, CGNAT, IP/DNS, uptime, permisos y si el servidor está encendido de manera continua.

No usar el PC con RTX 4070 para dimensionar o validar la API del servidor.

Comprobaciones locales no destructivas propuestas:

```bash
lscpu
free -h
lsblk
df -h
```

Anotar solo resumen de CPU/OS/RAM/espacio disponible; no publicar IP pública, credenciales, hostname privado ni identificadores personales. Verificar con ISP/router si la conexión está bajo CGNAT y si el host puede mantener salida HTTPS/DNS. No pedir claves ni acceso remoto para este preanálisis.

## 3. Matriz de tecnologías y operación

| Tecnología | Función y ventaja | Limitación / alternativa | Licencia/coste a verificar |
|---|---|---|---|
| React | UI por componentes, catálogo y estado de resultados | Añade build de JavaScript frente a HTML mínimo | MIT; sin coste de licencia |
| Vite | Dev server y build de activos estáticos | Versión actual requiere Node.js compatible (docs consultadas: 20.19+ o 22.12+ para versión documentada); fijar Node junto a Vite | MIT; sin coste de licencia |
| Vercel | Hosting del frontend y previews | Hobby tiene cuotas y términos; upload/modelo no se debe alojar aquí | Hobby gratuito según docs actuales, con límites mensuales; revisar elegibilidad |
| Python | Ecosistema de visión y backend | Compatibilidad entre Python/PyTorch/OpenCV/Ultralytics debe probarse | PSF; sin coste de licencia |
| FastAPI | Contratos tipados, API y validación | Requiere servidor ASGI y límites de upload; Flask es alternativa más mínima, no necesaria con el stack acordado | MIT; `python-multipart` necesario para formularios de archivos |
| Ultralytics YOLO | Detección rápida y pipeline preentrenado/fine-tuning | Cobertura de clases no equivale a reciclaje; licencia AGPL/Enterprise puede definir distribución | AGPL-3.0/Enterprise según uso; costes de hardware/operación y legal |
| OpenCV | Lectura, decodificación y muestreo de fotogramas | Códecs y uso en CPU deben medirse; limitar formatos | OpenCV 4.x consultado: Apache-2.0; verificar build y módulos |
| JSON | Catálogo de tamaño pequeño, revisable por Git | No proporciona editor, concurrencia ni historial fuera de Git | Sin servicio; coste de mantenimiento editorial |
| Cohere | Asistente del MVP: explica detecciones con contexto del catálogo | SaaS, dependencia externa, privacidad y disponibilidad | Trial gratis y limitado/no producción; clave de producción facturable por modelo/uso |
| Ubuntu Server + systemd | Ejecutar API como servicio en el host existente | Disponibilidad doméstica, CPU y mantenimiento desconocidos | Ubuntu libre; coste de energía/Internet/administración no cuantificado |
| Entrada HTTPS a la API | Conectar el frontend publicado con FastAPI en Ubuntu | Requiere elegir proxy, túnel u otra ruta; disponibilidad, límites y red pendientes | No seleccionada ni configurada |

Alternativas relevantes: cualquier hosting estático compatible con Vite; reverse proxy/VPS gestionado en vez de túnel doméstico; modelo open-weight con licencia permisiva tras evaluar calidad y soporte. No se recomienda cambiar la stack sin un requisito que lo justifique.

## 4. Frontend y configuración

- Configurar proyecto Vercel con raíz `frontend/`, build de Vite y carpeta de salida según plantilla.
- Para SPA con rutas profundas, comprobar rewrite a `index.html`; no configurar API rewrite si la API se sirve desde otro host salvo decisión explícita.
- `VITE_API_URL` identifica el endpoint público de la API. Vite expone variables con prefijo `VITE_` dentro del bundle; no poner ahí la clave Cohere ni credenciales.
- Mantener dominios separados si procede y añadir a CORS exactamente producción y localhost de desarrollo.
- La URL pública de FastAPI debe ser una variable de entorno de Vercel, no una dependencia del backend ni una URL hardcodeada en el código.
- La cuenta Hobby aparece como gratuita con cuotas mensuales documentadas; monitorizar cuotas y condiciones vigentes. No estimar consumo sin tráfico esperado.

## 5. Backend y servicio Linux

- Crear entorno aislado para dependencias, con versiones fijadas tras validar el hardware; no instalar paquetes globales para la aplicación.
- Para desarrollo local, ejecutar FastAPI desde el entorno virtual del backend. La futura operación persistente en Ubuntu puede usar `systemd` y un usuario sin privilegios, con `WorkingDirectory`, reinicio controlado y logs acotados; no se ha creado ni instalado este servicio.
- Restringir permisos y directorios: código y catálogo de solo lectura para el usuario runtime cuando sea posible; ruta separada de temporales con cuota/limpieza; pesos solo lectura; logs rotados.
- Mantener FastAPI en loopback si la entrada que se elija será un proxy/túnel local. No abrir el puerto API al router/Internet sin decisión y revisión de seguridad. Mantener el firewall restrictivo; no tocar SSH/configuración existente en este preanálisis.
- Los secretos futuros, incluida la clave Cohere y cualquier credencial de ingress, deben provisionarse solo en el backend mediante el mecanismo operativo aprobado; nunca en Git ni en variables `VITE_*`.
- Configuración por entorno: `COHERE_API_KEY`, `COHERE_MODEL` y límites del servicio como valores server-side; solo nombres, no valores, en documentación. No crear configuración productiva en esta fase; para desarrollo local, usar los ejemplos por componente y no incluir credenciales reales.

## 6. Entrada HTTPS, CORS y red

La entrada HTTPS de producción está pendiente de elegir. Hasta entonces, desarrollo usa `localhost`; no hay túnel, proxy, DNS ni firewall configurados. Cuando se elija la ruta, revisar sus límites de tamaño y timeout y medirlos de extremo a extremo; no asumir que las cuotas del proxy garantizan el comportamiento de la aplicación.

Probar con archivos de tamaño/duración dentro del máximo, red local y acceso externo aprobado. Confirmar:

- Dominio/hostname, control DNS y solución de ingress aprobada.
- La entrada HTTPS llega al servicio backend en Ubuntu y se inicia según el plan operativo aprobado.
- El origen no es accesible por rutas que eviten los controles de entrada aprobados.
- HTTPS en navegador y API, sin contenido mixto.
- Preflight CORS funciona desde el origen Vercel productivo y localhost aprobado.
- Upload, inferencia y respuesta completa de foto y vídeo concluyen bajo los límites de la ruta elegida; si vídeo no cumple, ajustar límites/procesamiento y reestimar, sin eliminar la función confirmada.

No afirmar compatibilidad de una ruta de red antes de comprobarla en el host. No abrir puertos entrantes hasta que la solución de ingress y los controles estén aprobados.

## 7. Costes

No se dispone de moneda/presupuesto aprobado, cuota de Cohere, tráfico esperado, dominio ni coste de energía. La integración Cohere está en el MVP, pero requiere elegir modelo, modalidad de clave y presupuesto. Costes a presupuestar: dominio/DNS si aplica, hosting/uso del proveedor, consumo API, electricidad, ancho de banda, almacenamiento de modelos y soporte humano. El trial gratuito de Cohere es solo evaluación; no fundamentar un servicio público en una clave trial. Vercel Hobby y cualquier servicio de ingress pueden tener límites/cuotas y no equivalen a coste total cero.

## Fuentes consultadas

Consultadas el 2026-12-19: [Vite: requisitos y creación](https://vite.dev/guide/), [licencia de Vite](https://github.com/vitejs/vite/blob/main/LICENSE), [React: licencia](https://github.com/facebook/react/blob/main/LICENSE), [FastAPI: licencia](https://github.com/fastapi/fastapi/blob/master/LICENSE), [Python: licencia PSF](https://docs.python.org/3/license.html), [OpenCV 4.x: licencia Apache-2.0](https://github.com/opencv/opencv/blob/4.x/LICENSE), [Vercel + Vite](https://vercel.com/docs/frameworks/frontend/vite), [plan Hobby](https://vercel.com/docs/plans/hobby), [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/), [límites de conexión](https://developers.cloudflare.com/fundamentals/reference/connection-limits/), [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html), [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) y [Ubuntu Firewall](https://ubuntu.com/server/docs/how-to/security/firewalls/). Para modelos y Cohere, consultar [licencia Ultralytics](https://www.ultralytics.com/license), [pricing Cohere](https://docs.cohere.com/docs/how-does-cohere-pricing-work) y [límites Cohere](https://docs.cohere.com/docs/rate-limits).
