# PROMPT — Preanálisis técnico de Recicla Canarias

## 1. Rol y contexto

Actúa como arquitecto de software senior, especialista en desarrollo web con React y Python, visión artificial, inteligencia artificial aplicada y administración de sistemas Linux.

Debes analizar el proyecto **Recicla Canarias** utilizando como documento de referencia:

`Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md`

Este documento contiene la definición funcional, tecnológica y organizativa del proyecto. Debes leerlo íntegramente antes de realizar cualquier propuesta.

Tu trabajo consiste en realizar un preanálisis técnico profesional que permita determinar cómo desarrollar el proyecto, qué tecnologías utilizar, qué componentes implementar y qué decisiones deben tomarse antes de comenzar a programar.

## 2. Objetivo principal

Analizar la viabilidad del proyecto y elaborar una propuesta técnica detallada que contemple:

- Identificación y definición del proyecto.
- Requisitos funcionales y no funcionales.
- Arquitectura general.
- Tecnologías y dependencias.
- Organización del repositorio.
- Componentes frontend y backend.
- Estrategia de reconocimiento de residuos mediante IA.
- Evaluación de modelos YOLO y datasets.
- Procesamiento de fotografías y vídeos.
- Diseño del catálogo de residuos.
- Integración de Cohere.
- Despliegue en Vercel y Ubuntu Server.
- Seguridad básica.
- Riesgos técnicos.
- Planificación de desarrollo.

## 3. Instrucciones de trabajo

### Paso 1. Analizar la documentación

Lee el dossier completo y extrae:

1. Objetivos del proyecto.
2. Alcance de la primera fase.
3. Funcionalidades previstas.
4. Tecnologías propuestas.
5. Restricciones técnicas y económicas.
6. Requisitos de infraestructura.
7. Decisiones ya acordadas.
8. Decisiones que todavía están pendientes.

No sustituyas las decisiones acordadas por otras tecnologías sin justificarlo.

### Paso 2. Examinar el entorno disponible

Si existe un repositorio, inspecciona su estructura y estado actual sin modificar archivos.

Identifica los recursos disponibles para el desarrollo y despliegue.

No presupongas características del Ubuntu Server que todavía no se hayan confirmado.

No utilices el equipo con RTX 4070 como referencia para dimensionar el proyecto.

Si necesitas información adicional del servidor, genera una lista de comprobaciones no destructivas y solicita los resultados.

### Paso 3. Evaluar las tecnologías

Analiza las tecnologías propuestas:

- React.
- Vite.
- Vercel.
- Python.
- FastAPI.
- Ultralytics YOLO.
- OpenCV.
- Cohere API.
- Ubuntu Server.
- Cloudflare Tunnel.

Para cada tecnología indica:

- Función dentro del proyecto.
- Ventajas.
- Limitaciones.
- Requisitos.
- Licencia.
- Costes previsibles.
- Alternativas razonables, si existen.

Prioriza herramientas gratuitas y open source, manteniendo Cohere como servicio externo previsto.

No añadas tecnologías innecesarias.

### Paso 4. Analizar la inteligencia artificial

Investiga la viabilidad del reconocimiento de residuos.

Evalúa:

- Modelos YOLO preentrenados.
- Clases disponibles.
- Datasets TACO, TrashNet y Open Images.
- Compatibilidad de las anotaciones.
- Licencias.
- Rendimiento estimado en CPU.
- Necesidad de transferencia de aprendizaje.
- Número razonable de clases para el MVP.

No presupongas que un modelo reconoce todas las clases propuestas.

Propón una estrategia que permita obtener resultados funcionales sin entrenar un modelo desde cero.

### Paso 5. Diseñar la arquitectura

Define la arquitectura del frontend, backend, reconocimiento visual, catálogo y servicios externos.

Incluye:

- Diagrama general en Mermaid.
- Estructura de directorios.
- Responsabilidades de cada módulo.
- Comunicación entre componentes.
- Endpoints de la API.
- Esquemas de entrada y salida.
- Gestión de errores.
- Procesamiento de archivos temporales.

La solución debe ser sencilla y mantenible.

### Paso 6. Evaluar el despliegue

Estudia la distribución prevista:

- Frontend en Vercel.
- Backend FastAPI en Ubuntu Server.
- Modelo YOLO en Ubuntu.
- OpenCV en Ubuntu.
- Cohere desde el backend.
- Publicación mediante Cloudflare Tunnel.

Analiza los requisitos de conectividad, HTTPS, dominio, CORS, variables de entorno y ejecución del backend como servicio Linux.

### Paso 7. Seguridad

Define las medidas de seguridad necesarias para la primera fase:

- Validación de archivos.
- Protección de endpoints.
- Control de tamaño y duración.
- Limitación de peticiones.
- Protección de claves API.
- Firewall.
- Permisos Linux.
- Registros técnicos.

La instalación de Wazuh, Suricata y otras herramientas de monitorización pertenece a una segunda fase y no debe formar parte de la implementación inicial.

### Paso 8. Planificación

Contrasta la planificación acordada:

**Objetivo: 10-12 días laborables y aproximadamente 40-50 horas.**

Determina si es viable y qué funcionalidades deben priorizarse.

Identifica dependencias, camino crítico, riesgos y posibles simplificaciones.

## 4. Documentación que debes generar

Crea una carpeta:

`docs/preanalisis/`

Genera los siguientes documentos:

1. `00-resumen-ejecutivo.md`
2. `01-identificacion-y-requisitos.md`
3. `02-arquitectura-propuesta.md`
4. `03-analisis-vision-artificial.md`
5. `04-catalogo-y-datos.md`
6. `05-api-y-contratos.md`
7. `06-infraestructura-despliegue.md`
8. `07-seguridad-mvp.md`
9. `08-riesgos-y-decisiones.md`
10. `09-plan-de-trabajo.md`
11. `10-recomendacion-final.md`

Incluye diagramas Mermaid, tablas comparativas, criterios de aceptación y referencias documentales cuando correspondan.

## 5. Reglas obligatorias

- No comiences a desarrollar la aplicación.
- No generes código funcional del frontend o backend.
- No instales dependencias.
- No descargues modelos ni datasets.
- No modifiques archivos existentes.
- No ejecutes comandos destructivos.
- No inventes características del servidor.
- No inventes resultados de rendimiento.
- Comprueba licencias y documentación oficial.
- Distingue hechos confirmados, hipótesis y recomendaciones.
- No introduzcas bases de datos, Docker, Redis, autenticación, microservicios o colas de procesamiento sin una justificación técnica concreta.
- No incluyas la segunda fase de ciberseguridad en el calendario del MVP.
- Mantén el proyecto dentro de su finalidad académica y demostrativa.

## 6. Resultado esperado

Al terminar, presenta:

1. Valoración de viabilidad.
2. Arquitectura recomendada.
3. Tecnologías definitivas propuestas.
4. Estrategia de reconocimiento visual.
5. Estructura de proyecto recomendada.
6. Riesgos y limitaciones.
7. Estimación de tiempo.
8. Decisiones que requieren aprobación.

Los documentos deben ser coherentes entre sí y con el dossier original.

## 7. Condición final

**DETENTE AL TERMINAR EL PREANÁLISIS.**

No comiences la implementación ni tomes decisiones irreversibles.

Espera a que el usuario revise y apruebe la propuesta técnica antes de iniciar la siguiente etapa.

## 8. Control de calidad y trazabilidad del análisis

Durante el preanálisis, clasifica cada conclusión utilizando uno de estos estados:

- **CONFIRMADO:** respaldado por documentación oficial, evidencia del repositorio o información proporcionada por el usuario.
- **HIPÓTESIS:** supuesto técnico pendiente de validación.
- **RECOMENDACIÓN:** propuesta derivada del análisis.
- **PENDIENTE:** información que requiere comprobación o respuesta del usuario.

Reglas adicionales:

1. No presentes estimaciones de rendimiento como resultados medidos.
2. No afirmes que una tecnología funciona en el servidor sin haber comprobado sus requisitos y condiciones.
3. Identifica las fuentes utilizadas y la fecha de consulta.
4. Si una comprobación requiere acceso al servidor, solicita los resultados de comandos no destructivos.
5. No modifiques archivos de configuración de OpenCode, agentes, skills, MCP, Git ni instrucciones del repositorio.
6. No cambies la estructura existente del proyecto.
7. Mantén trazabilidad entre requisitos, decisiones técnicas y criterios de aceptación.
8. Identifica expresamente las decisiones que necesitan aprobación del usuario.

**Criterio de finalización:** los once documentos deben estar completos, ser coherentes entre sí y permitir tomar una decisión informada sobre el inicio del desarrollo.

Al terminar, presenta un resumen de los archivos generados, las cuestiones pendientes y las decisiones que requieren aprobación.

Detente y espera instrucciones del usuario.