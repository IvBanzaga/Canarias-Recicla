# Arquitectura propuesta

**Estado:** recomendación para un MVP pequeño; no desplegada ni probada. | **Fecha:** 2026-12-19.

## 1. Decisión de arquitectura

Separar frontend estático, API y lógica de reconocimiento. El navegador no contiene claves privadas ni carga el modelo. FastAPI valida la petición y coordina detector, catálogo y el asistente Cohere requerido en el MVP. Catálogo JSON de solo lectura; sin persistencia de usuarios ni componentes empresariales.

```mermaid
flowchart LR
    U[Usuario / navegador] --> FE[React + Vite<br/>estático en Vercel]
    U -->|VITE_API_URL<br/>localhost en desarrollo / HTTPS futuro| ENTRY[URL de la API<br/>entrada por decidir]
    ENTRY --> API[FastAPI<br/>Ubuntu Server]
    API --> VAL[Validación de entrada]
    VAL --> IMG[OpenCV<br/>decode / muestreo]
    VAL --> YOLO[YOLO<br/>inferencia]
    IMG --> YOLO
    YOLO --> POST[Normalización<br/>asociación e incertidumbre]
    CAT[(Catálogo JSON<br/>solo lectura)] --> POST
    POST -->|respuesta estructurada| FE
    POST -->|texto acotado| CO[Cohere Chat API<br/>asistente MVP]
    CO -->|explicación + estado| POST
```

Vercel sirve únicamente los activos del frontend; las llamadas API las realiza el navegador a la URL configurada en `VITE_API_URL`. En desarrollo esa URL apunta a localhost. Para producción falta seleccionar y configurar una entrada HTTPS al backend Ubuntu; no se presupone Tunnel, proxy ni dominio.

## 2. Responsabilidades y límites

| Componente | Responsabilidad | No debe hacer |
|---|---|---|
| Frontend | Catálogo/búsqueda, territorio seleccionado, carga, estados de espera/error, resultados y advertencias | Guardar secretos, decidir la clase del modelo, inventar reglas |
| API FastAPI | Contratos, validación, coordinación, control de errores/límites y respuesta | Exponer rutas locales o stack traces |
| Adaptador de entrada | Validar tamaño/tipo real/decodificación y normalizar imagen | Confiar solo en nombre o `Content-Type` del cliente |
| Detector | Producir clases, confianza y cajas según modelo identificado | Inferir por sí solo destino municipal |
| Asociación | Resolver clases a uno, cero o varios items del catálogo | Forzar una asociación ambigua |
| Catálogo | Fichas y orientaciones con fuente, territorio y vigencia | Contener instrucciones sin procedencia |
| Adaptador Cohere | Enviar solo texto/datos permitidos y recuperar explicación | Recibir foto/vídeo o sustituir resultados estructurados |
| Runtime Linux | Futuro servicio del backend con privilegios reducidos | Ejecutar API como root o configurar servicios antes de su aprobación |

## 3. Secuencia de imagen

```mermaid
sequenceDiagram
    actor Usuario
    participant UI as React/Vite
    participant ENTRY as URL configurada de API
    participant API as FastAPI
    participant V as Validador
    participant D as Detector YOLO
    participant C as Catálogo JSON
    participant L as Cohere Chat API

    Usuario->>UI: Elige foto y territorio
    UI->>ENTRY: POST multipart /detect/image
    ENTRY->>API: localhost en desarrollo o entrada HTTPS futura
    API->>V: Valida bytes, firma, decode y límites
    alt entrada inválida
        V-->>API: Error de validación
        API-->>UI: Error controlado con request_id
    else entrada válida
        V->>D: Imagen decodificada/normalizada
        D-->>API: clases, confianza, cajas
        API->>C: Asocia clases y busca guía por territorio
        C-->>API: ficha, fuente y estado de verificación
        opt usuario solicita la explicación del resultado
            API->>L: Texto acotado de detecciones y fuentes
            L-->>API: Explicación o error de proveedor
        end
        API-->>UI: Detecciones, asociación, incertidumbre y estado de explicación
        API->>API: Cierra temporales y registra evento mínimo
    end
```

## 4. Secuencia de vídeo

```mermaid
sequenceDiagram
    actor Usuario
    participant UI as React/Vite
    participant ENTRY as URL configurada de API
    participant API as FastAPI
    participant V as Validador
    participant CV as OpenCV
    participant D as Detector YOLO
    participant C as Catálogo JSON
    participant L as Cohere Chat API

    Usuario->>UI: Selecciona vídeo corto
    UI->>ENTRY: POST multipart /detect/video
    ENTRY->>API: localhost en desarrollo o entrada HTTPS futura
    API->>V: Valida contenedor, decode, duración y bytes
    alt exceso o medio ilegible
        V-->>API: Rechazo explícito
        API-->>UI: 413/415/422 con código estable
    else válido
        V->>CV: Abre temporal con nombre generado
        loop hasta el límite de fotogramas
            CV->>CV: Extrae un fotograma según muestreo
            CV->>D: Inferencia secuencial
            D-->>CV: Detecciones del fotograma
        end
        CV-->>API: Detecciones por índice/tiempo
        API->>API: Consolida duplicados y marca ambigüedad
        API->>C: Asocia detecciones al catálogo
        C-->>API: Fichas y fuentes disponibles
        opt usuario solicita la explicación del resultado
            API->>L: Texto acotado de detecciones y fuentes
            L-->>API: Explicación o error de proveedor
        end
        API-->>UI: Resumen, recuento, advertencias y estado
        API->>API: Elimina temporal
    end
```

El análisis de vídeo es requisito del MVP. Empezar con procesamiento síncrono y límites estrictos; medir memoria, CPU y timeout de extremo a extremo. Si no cumple, ajustar resolución/muestreo/límites o proponer una alternativa de procesamiento sencilla y reestimar. No retirar vídeo ni introducir cola/Redis sin aprobación.

## 5. Estructura lógica recomendada

```text
recicla-canarias/
├── frontend/
│   ├── public/
│   └── src/ (pages, components, services, data)
├── backend/
│   ├── app/
│   │   ├── api/          # rutas y respuestas HTTP
│   │   ├── schemas/      # contratos de request/response
│   │   ├── services/     # detector, catálogo, medios y Cohere
│   │   ├── data/         # catálogo JSON validado
│   │   └── main.py
│   └── tests/
├── docs/
└── README.md
```

No se deben crear carpetas vacías ni almacenar pesos, datasets, uploads o vídeos de prueba en Git. La estructura real se decidirá al scaffold, después de aprobar contrato y licencia.

## 6. Comunicación, configuración y errores

- Vercel entrega una SPA React/Vite; `/api` apunta a un dominio HTTPS separado, no a una función serverless que ejecute YOLO.
- `VITE_API_URL` es configuración pública, nunca un secreto. La clave Cohere solo existe en el backend.
- CORS debe permitir únicamente orígenes productivos y de desarrollo aprobados; CORS no autentica clientes ni protege frente a llamadas no-browser.
- Respuestas de error con `code`, mensaje seguro y `request_id`; no incluir excepción, ruta, nombre del archivo ni datos internos.
- La UI expone el asistente Cohere como función del MVP; una acción explícita del usuario limita llamadas/coste. Si el proveedor falla, detección/catálogo se devuelven con `explanation.status = unavailable` y aviso visible; no representar una respuesta fabricada como éxito.
- Salud separada en liveness/readiness si se implementa. No mostrar versiones, CPU, rutas o secretos en endpoint público.

## 7. Dependencias de decisión

**Confirmado por propietario:** React/Vite, FastAPI, YOLO/OpenCV, catálogo JSON, foto, vídeo y asistente Cohere dentro del MVP; aplicación sencilla. **Pendiente:** versión Python/Node y librerías; modelo/pesos; dominio; límites; política de licencias; CPU y red del servidor.

## Fuentes consultadas

Consultadas el 2026-12-19: [Vercel + Vite](https://vercel.com/docs/frameworks/frontend/vite), [FastAPI: upload](https://fastapi.tiangolo.com/tutorial/request-files/), [FastAPI: CORS](https://fastapi.tiangolo.com/tutorial/cors/), [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/) y [límites de conexión Cloudflare](https://developers.cloudflare.com/fundamentals/reference/connection-limits/).
