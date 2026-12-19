# RECICLA CANARIAS
## Dossier técnico de definición y preanálisis del proyecto
**Versión:** 2.0 · **Estado:** Documento de partida para OpenCode  
**Alcance:** Primera fase — aplicación web de reconocimiento y orientación sobre residuos.  
**Fase posterior:** Security Center y ciberseguridad.

---

## 1. Propósito

Este documento reúne la definición actual de Recicla Canarias y proporciona a OpenCode instrucciones para realizar un preanálisis técnico antes de desarrollar la aplicación.

OpenCode debe estudiar la viabilidad, identificar decisiones pendientes, proponer una arquitectura proporcionada, revisar tecnologías, modelos, datasets, licencias y riesgos, y elaborar un plan de trabajo. **No debe comenzar a implementar, instalar dependencias, descargar modelos ni modificar el repositorio durante este preanálisis**, salvo autorización expresa posterior.

El resultado debe permitir decidir qué construir, con qué tecnologías, en qué orden y con qué criterios de aceptación.

## 2. Identificación del proyecto

| Campo | Definición |
|---|---|
| Nombre provisional | Recicla Canarias |
| Tipo | Aplicación web informativa con reconocimiento visual asistido por IA |
| Contexto | Proyecto académico y demostrativo, no comercial |
| Ámbito inicial | Tenerife |
| Ampliación prevista | Otras islas y municipios de Canarias |
| Usuarios | Público general, sin cuentas ni perfiles |
| Objetivo | Ayudar a identificar residuos y consultar orientaciones para separarlos y gestionarlos |
| Acceso | Aplicación web responsive |
| Primera entrega | MVP funcional |
| Desarrollo | Asistido por IA, incluida OpenCode |

### 2.1 Problema y objetivos

Las personas pueden tener dudas al clasificar residuos domésticos y conocer cómo prepararlos o dónde depositarlos. La aplicación permitirá consultar un catálogo y utilizar reconocimiento visual como ayuda orientativa.

Objetivos:
1. Buscar residuos por nombre y sinónimos.
2. Mostrar fichas informativas.
3. Seleccionar isla y municipio.
4. Reconocer objetos en fotografías.
5. Procesar vídeos cortos mediante extracción de fotogramas.
6. Relacionar detecciones con fichas del catálogo.
7. Ofrecer explicaciones legibles mediante Cohere, opcionalmente.
8. Comunicar incertidumbre y limitaciones.
9. Mantener una arquitectura sencilla, mantenible y de bajo coste.

## 3. Alcance de la primera fase

### 3.1 Funcionalidades MVP

| ID | Funcionalidad | Descripción |
|---|---|---|
| F-01 | Catálogo | Consultar fichas desde JSON. |
| F-02 | Búsqueda | Buscar por nombre, categoría y sinónimos. |
| F-03 | Territorio | Seleccionar isla y municipio. |
| F-04 | Fotografía | Cargar o capturar una imagen. |
| F-05 | Detección | Ejecutar YOLO sobre la imagen. |
| F-06 | Resultado visual | Mostrar etiquetas, confianza y cajas delimitadoras cuando existan. |
| F-07 | Asociación | Relacionar clases detectadas con entradas del catálogo. |
| F-08 | Vídeo | Aceptar vídeos cortos. |
| F-09 | Muestreo | Extraer fotogramas con OpenCV. |
| F-10 | Consolidación | Agrupar detecciones repetidas entre fotogramas. |
| F-11 | Explicación | Solicitar a Cohere una explicación basada en detecciones y catálogo. |
| F-12 | Incertidumbre | Advertir cuando no haya evidencia suficiente. |

### 3.2 Fuera del alcance

- Registro, inicio de sesión, perfiles o roles.
- Base de datos de usuarios.
- PostgreSQL, Redis u otros servicios de persistencia innecesarios.
- Panel de administración complejo.
- Aplicación móvil nativa.
- Vídeo en directo o streaming.
- Identificación química o composición exacta de materiales.
- Clasificación universal de cualquier residuo.
- Entrenamiento desde cero.
- Pagos o comercialización.
- Dashboard de ciberseguridad integrado en la interfaz pública.
- Instalación inicial de Wazuh, Suricata o Zeek.

### 3.3 Reglas de comportamiento

- El detector identifica clases visuales aprendidas; no determina la composición real del objeto.
- Una detección no implica que exista una instrucción municipal específica.
- Las instrucciones territoriales deben estar respaldadas por fuentes oficiales y tener estado de verificación.
- Si no existe información municipal comprobada, se mostrará una orientación general claramente identificada o se recomendará consultar el servicio municipal.
- No inventar horarios, direcciones, puntos de recogida ni destinos.
- Con confianza baja, no presentar una identificación concluyente.
- Cohere no analizará directamente vídeos ni sustituirá al detector. Recibirá datos estructurados de detecciones y catálogo.

## 4. Usuarios y recorridos

No se requiere identificación. La aplicación será de acceso público.

**Consulta manual:** abrir catálogo → buscar residuo → abrir ficha → seleccionar territorio si procede → consultar preparación, destino y fuente.

**Fotografía:** cargar/capturar → validar archivo → ejecutar YOLO → asociar clases con catálogo → mostrar etiquetas, confianza, advertencias y explicación opcional.

**Vídeo:** cargar → validar formato, tamaño y duración → extraer fotogramas → ejecutar YOLO → consolidar detecciones → asociar catálogo → mostrar resumen y explicación opcional.

## 5. Arquitectura tecnológica propuesta

| Componente | Tecnología propuesta | Responsabilidad |
|---|---|---|
| Frontend | React + Vite | Interfaz web responsive |
| Hosting frontend | Vercel | Construcción y publicación |
| Backend | Python + FastAPI | API REST y coordinación |
| Detección | Ultralytics YOLO | Detección de objetos |
| Imagen/vídeo | OpenCV | Lectura y extracción de fotogramas |
| Catálogo | JSON | Información de residuos y referencias territoriales |
| LLM | Cohere API | Explicaciones opcionales |
| Servidor | Ubuntu Server doméstico | Backend y modelo |
| Publicación API | Cloudflare Tunnel, opción preferida | Acceso HTTPS sin abrir puertos entrantes en el router |
| Control de versiones | Git | Código y documentación |

Las versiones concretas deben verificarse durante el preanálisis. No fijar versiones arbitrarias sin comprobar compatibilidad y mantenimiento.

### 5.1 Diagrama lógico

```mermaid
flowchart TD
    U[Usuario] --> V[Vercel: React + Vite]
    V -->|HTTPS / API REST| T[Cloudflare Tunnel]
    T --> F[FastAPI en Ubuntu Server]
    F --> VAL[Validación de entradas y archivos]
    VAL --> D[YOLO: detección]
    VAL --> CV[OpenCV: muestreo de vídeo]
    CV --> D
    D --> M[Normalización y consolidación]
    M --> C[Catálogo JSON]
    C --> R[Respuesta estructurada]
    R --> CO[Cohere opcional]
    CO --> V
    R --> V
```

### 5.2 Responsabilidades

**Frontend:** catálogo, fichas, selección territorial, captura/carga, llamadas a API, estados de carga, errores y resultados. No contiene claves privadas ni ejecuta el modelo.

**Backend:** validar peticiones y archivos, ejecutar YOLO/OpenCV, normalizar detecciones, consultar catálogo, aplicar reglas de incertidumbre, invocar Cohere opcionalmente y registrar eventos técnicos sin datos personales innecesarios.

**Catálogo:** relacionar clases visuales con residuos, distinguir orientación general de instrucciones territoriales verificadas y registrar fuentes y fechas de revisión.

## 6. Reconocimiento visual

No se entrenará un modelo desde cero. Se evaluará un modelo YOLO preentrenado y la posibilidad de transferencia de aprendizaje si las pruebas demuestran que las clases necesarias no se reconocen adecuadamente.

El preanálisis debe determinar:
- Modelo y variante compatibles con el Ubuntu Server.
- Clases reconocidas por el modelo elegido.
- Correspondencia con los residuos del MVP.
- Rendimiento en CPU.
- Necesidad de ajustar o entrenar el modelo.
- Licencia del código, pesos y uso previsto.

### 6.1 Clases candidatas

Lista provisional, no comprometida. OpenCode debe comprobar cobertura real y reducirla si no hay datos suficientes.

| Clase | Identificador orientativo |
|---|---|
| Botella de plástico | `plastic_bottle` |
| Lata | `can` |
| Cartón | `cardboard` |
| Papel | `paper` |
| Botella de vidrio | `glass_bottle` |
| Restos orgánicos | `food_waste` |
| Envase de plástico | `plastic_packaging` |
| Pila o batería | `battery` |

### 6.2 Datasets a evaluar

- TACO: https://github.com/pedropro/TACO
- TrashNet: https://github.com/garythung/trashnet
- Open Images: https://storage.googleapis.com/openimages/web/index.html

Consideraciones:
- TACO incluye anotaciones orientadas a detección; revisar categorías, cobertura y licencia.
- TrashNet se orienta a clasificación; no asumir que contiene cajas delimitadoras válidas para entrenar YOLO directamente.
- Open Images requiere revisar clases, anotaciones, descarga y condiciones de uso.
- Revisar por separado las licencias de datasets, código, pesos y modelos derivados.
- No incorporar datasets grandes al repositorio sin justificación.

### 6.3 Confianza e incertidumbre

OpenCode propondrá umbrales configurables, que deberán validarse con imágenes de prueba. Confianza alta: resultado probable. Intermedia: resultado con advertencia. Baja: no presentar identificación concluyente. Clase desconocida: comunicar que no se puede identificar. Varias clases plausibles: mostrar ambigüedad.

No tratar los umbrales como valores universales ni afirmar fiabilidad sin mediciones.

## 7. Procesamiento de vídeo

No habrá streaming en tiempo real en el MVP.

Parámetros iniciales orientativos que deben validarse:
- MP4 como formato inicial.
- Duración máxima: 15-20 segundos.
- Tamaño máximo: 30-50 MB.
- Aproximadamente un fotograma por segundo.
- Límite máximo de fotogramas.
- Procesamiento secuencial para controlar memoria.
- Eliminación de archivos temporales al finalizar o ante errores.

La consolidación puede comenzar con reglas sencillas basadas en clase, proximidad temporal e IoU. ByteTrack queda como mejora opcional si las pruebas demuestran que hace falta.

OpenCode debe valorar si el procesamiento síncrono es viable. No introducir colas, Redis o infraestructura adicional salvo necesidad demostrada.

## 8. Catálogo y territorio

El catálogo se mantendrá inicialmente en JSON; no se necesita base de datos para el MVP.

Esquema conceptual:

```json
{
  "id": "envase-ejemplo",
  "name": "Nombre del residuo",
  "synonyms": [],
  "visual_classes": [],
  "category": "categoría",
  "preparation": "instrucciones de preparación",
  "destination": "destino o contenedor",
  "territory": {
    "island": "Tenerife",
    "municipality": null
  },
  "guidance_type": "general",
  "verification_status": "pending",
  "source": {
    "name": null,
    "url": null,
    "reviewed_at": null
  }
}
```

Jerarquía de fuentes:
1. Instrucción oficial municipal.
2. Información oficial insular.
3. Orientación autonómica general.
4. Si no hay fuente comprobada, indicar que debe consultarse el servicio municipal.

Fuentes iniciales:
- Gobierno de Canarias: https://www.gobiernodecanarias.org/
- Cabildo de Tenerife: https://www.tenerife.es/
- Ayuntamiento correspondiente.

No inventar instrucciones, horarios, direcciones ni destinos. Las recomendaciones generales deben identificarse como tales.

## 9. Cohere

Cohere será un componente opcional de explicación, no el motor de detección.

Flujo: YOLO devuelve detecciones → backend obtiene fichas → prepara contexto limitado → Cohere redacta explicación → backend devuelve explicación y datos verificables.

Condiciones:
- Clave API en variable de entorno privada del backend.
- Nunca guardar secretos en variables `VITE_`.
- No enviar imágenes ni vídeos a Cohere en este diseño.
- El modelo no puede inventar instrucciones territoriales.
- Si no hay datos verificados, debe indicarlo.
- La aplicación debe funcionar aunque Cohere no esté disponible.
- Revisar modelo disponible, límites, privacidad y costes actuales.

## 10. Despliegue e infraestructura

### 10.1 Vercel
- React + Vite desde `frontend/`.
- `VITE_API_URL` contiene la URL pública de la API; no es un secreto.
- Configurar rewrites SPA si se necesitan rutas profundas.
- No incluir claves privadas en el bundle.

### 10.2 Ubuntu Server
- Python y entorno virtual.
- FastAPI servido mediante un servidor ASGI adecuado.
- Servicio gestionado por `systemd`.
- Usuario de sistema sin privilegios administrativos.
- Directorios separados para aplicación, modelos, temporales y registros.
- Firewall UFW con reglas mínimas.
- Actualizaciones y permisos controlados.
- Cloudflare Tunnel como opción inicial.
- No abrir SSH ni servicios administrativos a Internet sin necesidad y controles adecuados.

### 10.3 Recursos y conectividad

El servidor doméstico dispone, según la información conocida, de Ubuntu Server, 16 GB de RAM y aproximadamente 5 TB de almacenamiento. Falta confirmar procesador y rendimiento de CPU.

No usar el equipo con RTX 4070 como requisito ni como base de dimensionamiento.

Comprobaciones no destructivas:

```bash
lscpu
free -h
lsblk
df -h
```

No asumir que el servidor está expuesto a Internet ni que tiene IP pública fija. Evaluar CGNAT, disponibilidad, DNS y estabilidad antes de cerrar la estrategia de publicación.

## 11. Seguridad mínima de la primera fase

La fase de ciberseguridad completa se pospone, pero el MVP debe incluir:
- HTTPS entre frontend y backend.
- CORS limitado al dominio de Vercel.
- Validación de extensión, MIME y contenido real de los archivos.
- Límites de tamaño, duración, fotogramas y concurrencia.
- Nombres temporales seguros y almacenamiento temporal controlado.
- Eliminación de archivos temporales.
- Límites de tiempo de procesamiento.
- Protección de secretos.
- Usuario Linux sin privilegios para ejecutar la API.
- Firewall y servicios mínimos.
- Registro de errores y eventos técnicos.
- No registrar claves ni información personal innecesaria.

Los registros deben permitir una futura integración con Wazuh y Suricata sin rehacer el backend.

## 12. Segunda fase futura: Security Center

Queda fuera del MVP y no debe retrasar su entrega.

Candidatos:
- Wazuh: monitorización del host, integridad, vulnerabilidades y alertas.
- Suricata: detección de actividad de red mediante reglas IDS/IPS.
- Zeek: análisis de metadatos de red, solo si se justifica.
- Dashboard privado de eventos y alertas.
- Pruebas de seguridad de API y aplicación.
- Documentación de hardening y respuesta a incidentes.

Un sensor instalado únicamente en Ubuntu observará el tráfico que atraviese o llegue al servidor, no automáticamente todo el tráfico doméstico. La visibilidad de toda la red requeriría una topología apropiada, como port mirroring o un punto de captura adecuado.

Wazuh y sus componentes pueden consumir recursos importantes. Dimensionar antes de desplegar. No instalar ahora Wazuh, Suricata ni Zeek.

## 13. Estructura de repositorio propuesta

OpenCode debe evaluarla y ajustarla. No crear carpetas vacías sin función real.

```text
recicla-canarias/
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       ├── hooks/
│       ├── data/
│       └── App.jsx
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── data/
│   │   └── main.py
│   ├── tests/
│   └── pyproject.toml
├── docs/
│   ├── arquitectura/
│   ├── decisiones/
│   └── seguridad/
├── .gitignore
└── README.md
```

No subir pesos, datasets, vídeos de prueba ni temporales al repositorio por defecto. Documentar cómo obtener los recursos y definir `.gitignore`.

## 14. API: endpoints candidatos

No son un contrato cerrado; OpenCode debe proponer la alternativa más sencilla y coherente.

| Método | Ruta | Propósito |
|---|---|---|
| GET | `/api/health` | Disponibilidad de API |
| GET | `/api/residuos` | Listar y filtrar residuos |
| GET | `/api/residuos/{id}` | Obtener ficha |
| POST | `/api/detect/image` | Analizar fotografía |
| POST | `/api/detect/video` | Analizar vídeo corto |
| POST | `/api/explain` | Explicación opcional |
| GET | `/api/territories` | Islas y municipios disponibles |

Valorar si `/api/explain` debe ser independiente o una opción de las rutas de detección.

Las respuestas de detección deberían incluir: identificador de clase, etiqueta legible, confianza, coordenadas de caja si existen, ficha asociada si existe, estado de asociación, advertencias e información básica del procesamiento. No devolver rutas locales ni detalles internos del servidor.

## 15. Criterios de aceptación del MVP

1. Frontend publicado en Vercel.
2. Backend ejecutándose en Ubuntu y accesible por HTTPS.
3. Catálogo consultable.
4. Búsqueda por nombre y sinónimos.
5. Carga de fotografía válida.
6. API devuelve detecciones estructuradas.
7. Interfaz muestra etiquetas y confianza.
8. Asociación con catálogo cuando exista correspondencia.
9. Procesamiento de vídeo corto dentro de límites.
10. Consolidación razonable de detecciones repetidas.
11. Cohere genera explicaciones sin ser imprescindible.
12. Se comunican incertidumbre y clases no reconocidas.
13. Archivos temporales gestionados de forma segura.
14. Pruebas básicas de backend y comprobación funcional del frontend.
15. Documentación suficiente para instalar y ejecutar ambos componentes.

La calidad del reconocimiento debe medirse con imágenes de prueba. No declarar que se reconocen correctamente todas las clases sin métricas.

## 16. Calendario objetivo

Meta acordada: **10-12 días laborables, aproximadamente 40-50 horas**, con asistencia de IA para acelerar scaffolding, código, pruebas y documentación.

| Periodo | Objetivo |
|---|---|
| Días 1-2 | Preanálisis, estructura, entorno y conexión frontend-backend |
| Días 3-4 | Catálogo, búsqueda y fichas |
| Días 5-6 | YOLO y reconocimiento de imágenes |
| Días 7-8 | Vídeo y consolidación |
| Día 9 | Cohere |
| Días 10-11 | Despliegue y configuración |
| Día 12 | Pruebas, correcciones y documentación |

Es un objetivo de planificación, no una garantía. Si el modelo no cubre las clases, reducir el conjunto o revisar alcance antes de comprometer fechas.

## 17. Riesgos y decisiones pendientes

| Riesgo/incógnita | Comprobación |
|---|---|
| Cobertura del modelo | Evaluar clases y resultados reales |
| Rendimiento CPU | Pruebas en Ubuntu Server |
| Memoria | Medir consumo durante inferencia |
| Datasets | Revisar anotaciones y licencias |
| Vídeo | Probar códecs, duración y tamaño |
| Conectividad doméstica | Comprobar IP pública, CGNAT y estabilidad |
| HTTPS | Validar Tunnel y dominio |
| Cohere | Revisar modelo, límites y saldo |
| Datos territoriales | Localizar fuentes oficiales |
| Licencias | Revisar código, pesos, datasets y dependencias |

Decisiones abiertas: procesador exacto, modelo YOLO, número definitivo de clases, datasets, umbrales, límites de vídeo, dominio de API, modelo Cohere y alcance territorial inicial.

## 18. Licencias y cumplimiento

Verificar antes de distribuir:
- Ultralytics YOLO: AGPL-3.0 o alternativa comercial; revisar por separado las condiciones de los pesos.
- OpenCV: licencia de la versión elegida.
- FastAPI, React y Vite: licencias y avisos de versiones seleccionadas.
- Datasets: licencia, atribución, restricciones y redistribución.
- Cohere: términos de API, privacidad y facturación.
- No incluir secretos ni datos personales en Git.

Referencias iniciales:
- Ultralytics: https://docs.ultralytics.com/
- Licencia Ultralytics: https://www.ultralytics.com/es/license
- OpenCV: https://opencv.org/license/
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Vite: https://vite.dev/
- Cohere: https://docs.cohere.com/
- Vercel Vite: https://vercel.com/docs/frameworks/frontend/vite
- Vercel Functions: https://vercel.com/docs/functions
- Cloudflare Tunnel: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/

Son puntos de partida; verificar documentación y condiciones vigentes durante el análisis.

---

# 19. INSTRUCCIONES PARA OPENCODE: PREANÁLISIS

## 19.1 Rol

Actúa como arquitecto de software, desarrollador full-stack Python/React, especialista en visión artificial aplicada y administrador de sistemas Linux con conocimientos de seguridad.

Realiza un preanálisis técnico completo a partir de este dossier.

## 19.2 Restricción principal

**No implementes todavía el proyecto. No generes código de aplicación, no instales dependencias, no descargues modelos o datasets y no modifiques archivos existentes.**

Si existe un repositorio, inspecciona su estado sin modificarlo. Si no existe, trabaja únicamente sobre la propuesta documental. No ejecutes comandos destructivos ni cambies la configuración del servidor.

## 19.3 Tareas

### A. Identificación y requisitos
1. Resume problema, propósito y usuarios.
2. Define alcance exacto del MVP.
3. Separa requisitos funcionales y no funcionales.
4. Identifica exclusiones y ampliaciones futuras.
5. Detecta contradicciones, ambigüedades y requisitos incompletos.

### B. IA y datasets
1. Compara YOLO y alternativas razonables para detección de residuos.
2. Comprueba las clases disponibles en modelos preentrenados.
3. Evalúa TACO, TrashNet y Open Images; no equiparar clasificación con detección.
4. Revisa licencias y condiciones de uso.
5. Propón un conjunto inicial realista de clases.
6. Estima rendimiento en CPU e indica qué datos faltan.
7. Propón protocolo de evaluación y métricas.
8. Determina si basta un modelo preentrenado o hace falta ajustar pesos.

### C. Arquitectura
1. Valida React + Vite en Vercel y FastAPI en Ubuntu.
2. Define comunicación frontend-backend.
3. Propón módulos mínimos.
4. Evalúa suficiencia del catálogo JSON.
5. Propón contratos API y esquemas.
6. Diseña tratamiento de imágenes y vídeos.
7. Integra Cohere como servicio opcional.
8. Identifica componentes aplazables.

### D. Infraestructura
1. Identifica datos que faltan del Ubuntu Server.
2. Propón comprobaciones no destructivas.
3. Evalúa Cloudflare Tunnel y alternativas.
4. Comprueba CGNAT, IP pública, DNS y conectividad.
5. Propón ejecución con `systemd`.
6. Define usuarios, permisos, temporales, modelos y logs.
7. Estima CPU, RAM y disco, declarando supuestos.

### E. Seguridad del MVP
1. Define controles mínimos de API, archivos y secretos.
2. Propón CORS, límites de carga, tiempos y concurrencia.
3. Define eventos que debe registrar FastAPI.
4. Evita registrar secretos o información personal innecesaria.
5. Prepara futura integración Wazuh/Suricata sin instalarlos ahora.

### F. Planificación
1. Contrasta el objetivo de 40-50 horas y 10-12 días.
2. Señala tareas paralelizables y dependencias.
3. Identifica el camino crítico.
4. Propón una versión mínima si se reduce el calendario.
5. Establece hitos y criterios verificables.

## 19.4 Entregables del preanálisis

Guardar en `docs/preanalisis/`, sin alterar el resto del proyecto:

1. `00-resumen-ejecutivo.md` — síntesis, viabilidad y recomendación.
2. `01-identificacion-y-requisitos.md` — identificación, objetivos, usuarios, requisitos y exclusiones.
3. `02-arquitectura-propuesta.md` — componentes, responsabilidades, diagramas Mermaid y flujos.
4. `03-analisis-vision-artificial.md` — modelos, clases, datasets, licencias y evaluación.
5. `04-catalogo-y-datos.md` — esquema JSON, territorio y trazabilidad.
6. `05-api-y-contratos.md` — endpoints, esquemas y ejemplos.
7. `06-infraestructura-despliegue.md` — Vercel, Ubuntu, Tunnel y operación.
8. `07-seguridad-mvp.md` — amenazas y controles mínimos.
9. `08-riesgos-y-decisiones.md` — matriz de riesgos e incógnitas.
10. `09-plan-de-trabajo.md` — tareas, dependencias, estimación y aceptación.
11. `10-recomendacion-final.md` — arquitectura y decisiones que debe aprobar el usuario.

Incluir además:
- Diagrama Mermaid de arquitectura.
- Diagrama Mermaid de secuencia para imagen.
- Diagrama Mermaid de secuencia para vídeo.
- Tabla tecnológica con justificación, coste, licencia y complejidad.
- Matriz de requisitos y criterios de aceptación.
- Preguntas priorizadas que requieren respuesta del usuario.

## 19.5 Reglas de calidad

- No inventes datos del servidor, rendimiento, datasets, licencias, precios ni disponibilidad.
- Distingue información confirmada, hipótesis y recomendación.
- Verifica documentación oficial si tienes acceso a Internet; incluye enlaces y fecha de consulta.
- Si no puedes verificar un dato, márcalo como pendiente.
- Prioriza soluciones gratuitas y open source, excepto Cohere, cuyo saldo disponible debe confirmarse.
- No añadas tecnologías por moda.
- No introduzcas Docker, PostgreSQL, Redis, autenticación, colas o microservicios sin necesidad demostrada.
- No uses el equipo con RTX 4070 para dimensionar el proyecto.
- Mantén la primera fase separada de la futura ciberseguridad.
- No conviertas una detección en instrucción municipal si el catálogo no tiene fuente verificada.
- No declares fiable el reconocimiento sin pruebas.
- Compara alternativas y recomienda una opción con sus ventajas, inconvenientes y coste operativo.

## 19.6 Resultado esperado

Presenta primero un resumen de viabilidad, arquitectura recomendada, estrategia de visión artificial, riesgos, ajustes de alcance y viabilidad del plazo de 10-12 días.

Después genera los documentos de análisis y la lista de decisiones que requieren aprobación del usuario.

**No comiences la implementación hasta recibir autorización expresa.**

## 20. Glosario

| Término | Significado |
|---|---|
| Detección de objetos | Localizar y clasificar objetos en una imagen. |
| Bounding box | Rectángulo que delimita un objeto detectado. |
| Confianza | Puntuación estimada por el modelo para una detección. |
| IoU | Medida de solapamiento entre cajas delimitadoras. |
| Transfer learning | Adaptar un modelo preentrenado a una tarea o clases. |
| API REST | Interfaz para intercambiar datos mediante HTTP. |
| CORS | Control de orígenes autorizados para solicitudes desde navegador. |
| IDS | Sistema de detección de intrusiones. |
| Hardening | Medidas para reducir la superficie de ataque. |
| MVP | Primera versión con el conjunto mínimo de funciones útiles. |

---

**Fin del dossier — Recicla Canarias v2.0**
