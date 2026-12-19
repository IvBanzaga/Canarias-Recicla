# Recicla Canarias — resumen ejecutivo

**Versión:** 1.0 | **Fecha de consulta:** 2026-12-19 | **Estado:** Preanálisis documental; no es una implementación ni una prueba de rendimiento.

## Identificación

Recicla Canarias es una aplicación web académica y demostrativa para orientar al público en la identificación y separación de residuos. El alcance inicial se centra en Tenerife, con posible ampliación posterior a otras islas y municipios. La definición de partida y las instrucciones de análisis están en [Prompt.md](../Proyectos/Reciclado/Prompt.md) y [el dossier v2](../Proyectos/Reciclado/Recicla_Canarias_Dossier_Preanalisis_OpenCode_v2.md).

El propietario confirma para el MVP el buscador, reconocimiento por fotografía, análisis de vídeo, asistente Cohere y catálogo JSON para Tenerife. La detección debe presentarse como una hipótesis visual, no como identificación de la composición del material ni como una instrucción municipal. Las recomendaciones locales requieren fuente oficial, ámbito territorial y fecha de revisión. Se prioriza una aplicación funcional y sencilla, no una plataforma empresarial.

## Valoración ejecutiva

**Viabilidad: condicionada y adecuada para una demostración académica**, si se limita el reconocimiento a clases evaluadas y se conserva la búsqueda manual del catálogo como funcionalidad fiable independiente.

El repositorio inspeccionado contiene materiales de RUEDA DE COLORES y el dossier del proyecto; no se encontraron manifiestos de una aplicación React/Vite o FastAPI. Por tanto, este preanálisis no acredita código existente, despliegue, características del servidor ni rendimiento.

La arquitectura confirmada mantiene el alcance pequeño: React + Vite como frontend estático en Vercel; FastAPI, modelo, OpenCV, catálogo JSON y futura integración Cohere en Ubuntu. El método para exponer la API por HTTPS sigue pendiente; no se ha seleccionado ni configurado proxy, túnel, dominio o servicio de producción. No se recomienda añadir una base de datos, cola, Redis, autenticación de usuarios ni microservicios sin necesidad demostrada.

**Riesgo principal:** los pesos COCO preentrenados de YOLO reconocen objetos comunes (por ejemplo, `bottle`), pero no determinan por sí mismos si un envase es de plástico o vidrio, ni cubren todas las clases candidatas del dossier. La precisión local y la viabilidad de vídeo no están verificadas.

## Recomendación

1. Construir búsqueda y catálogo como base de la aplicación; deben seguir disponibles aunque un servicio externo falle.
2. Evaluar YOLO26n preentrenado en un conjunto de prueba propio antes de asociar clases con instrucciones de reciclaje.
3. Mantener el detector separado de la decisión territorial. Si no hay asociación inequívoca y fuente verificada, mostrar incertidumbre y no recomendar un contenedor concreto.
4. Mantener vídeo dentro del MVP. Validar límites de archivo, memoria, CPU y timeout de extremo a extremo; si hace falta, ajustar duración, muestreo o implementación y reestimar, sin retirar la función por defecto.
5. Incluir Cohere como asistente del MVP, limitado a explicar resultados y orientaciones ya respaldadas por el catálogo. No enviar imágenes ni vídeos ni permitir que el modelo invente o decida instrucciones.
6. Resolver la licencia de Ultralytics antes de distribuir: la opción comunitaria es AGPL-3.0; la documentación del proveedor contempla Enterprise cuando no se quiere publicar el proyecto bajo AGPL.

## Matriz de tecnología propuesta

| Componente | Propuesta | Licencia/coste observado | Decisión |
|---|---|---|---|
| Interfaz | React + Vite | React y Vite: MIT; Vite requiere una versión compatible de Node.js | Mantener |
| Hosting estático | Vercel | Hobby se publica como gratuito con límites; revisar términos y cuotas al desplegar | Mantener como propuesta |
| API | Python + FastAPI | FastAPI: MIT; subida multipart requiere `python-multipart` | Mantener |
| Detección | Ultralytics YOLO26n preentrenado | AGPL-3.0 o licencia Enterprise según modalidad; los pesos/datos tienen licencias propias | Evaluar antes de elegir |
| Visión | OpenCV | Código OpenCV 4.x bajo Apache-2.0; verificar componentes y paquetes concretos | Mantener si la prueba lo justifica |
| Catálogo | JSON | Sin coste de servicio; requiere revisión editorial y validación de esquema | Mantener para MVP |
| Asistente | Cohere Chat API, incluido en MVP | SaaS con coste por uso para claves de producción; clave trial limitada y no apta para producción | Integrar desde backend; aprobar modelo, clave, privacidad y presupuesto |
| Entrada HTTPS a la API | Pendiente de decisión | Elegir ruta segura y medir conectividad, límites y disponibilidad cuando se autorice el despliegue | No seleccionada ni configurada |

Las versiones, disponibilidad, precios, cuotas y compatibilidad se deben volver a verificar al iniciar la implementación. La licencia de una biblioteca no resuelve automáticamente las condiciones de sus pesos, datasets, imágenes ni dependencias transitivas.

## Viabilidad temporal

El objetivo del dossier de **10–12 días laborables y 40–50 horas** es una estimación de planificación, no un compromiso ni un resultado medido. Mantener vídeo y Cohere dentro del MVP lo hace más ajustado; puede ser alcanzable si el servidor y los dominios están disponibles, no se entrena un modelo desde cero, las clases son pocas y los problemas de despliegue son menores. La obtención de datos licenciados, fine-tuning, problemas de CGNAT o vídeo lento pueden ampliar el plazo.

**Criterio de simplificación:** conservar buscador, catálogo, foto, vídeo y Cohere. Reducir clases, muestreo/frecuencia de fotogramas o complejidad interna antes de retirar una función confirmada; un cambio de alcance requiere nueva aprobación.

## Decisiones que requieren aprobación

- Si el código completo se publicará bajo AGPL-3.0 o si se buscará otra licencia para Ultralytics.
- Número y nombres de las clases demostrables; el material visual no acredita el material del objeto.
- Límites de vídeo (bytes, duración, resolución y fotogramas) según el servidor y la ruta real.
- Fuentes oficiales y responsable de mantener los datos territoriales.
- Dominio, titularidad del servidor y acceso/estabilidad de red; no conocidos ni verificados.
- Modelo, clave, coste, privacidad y política de datos para Cohere, cuya integración sí forma parte del MVP.
- Métrica mínima de aceptación del detector y tamaño del conjunto de prueba.

## Estado de evidencia

- **CONFIRMADO:** el propietario mantiene buscador, foto, vídeo, Cohere y catálogo JSON dentro del MVP; la aplicación debe ser sencilla. React/Vite se publicará en Vercel y FastAPI, YOLO/OpenCV, procesamiento de medios, catálogo y Cohere residirán en Ubuntu. El método de exposición HTTPS de la API queda pendiente; no se han configurado servicios de producción.
- **HIPÓTESIS:** CPU suficiente para inferencia/vídeo, experiencia de subida aceptable y coste total bajo.
- **RECOMENDACIÓN:** JSON de solo lectura, diseño degradable, límites estrictos y evaluación antes de asociación.
- **PENDIENTE:** CPU/Ubuntu exactos, conectividad, licencias aprobadas, resultados de evaluación y datos municipales completos.

## Fuentes consultadas

Consultadas el 2026-12-19: [Ultralytics YOLO26](https://docs.ultralytics.com/models/yolo26/), [COCO para detección](https://docs.ultralytics.com/datasets/detect/coco/), [licencia Ultralytics](https://www.ultralytics.com/license), [Vercel + Vite](https://vercel.com/docs/frameworks/frontend/vite), [plan Hobby de Vercel](https://vercel.com/docs/plans/hobby), [FastAPI: archivos](https://fastapi.tiangolo.com/tutorial/request-files/), [Cohere: precios](https://docs.cohere.com/docs/how-does-cohere-pricing-work), [privacidad de Cohere](https://cohere.com/privacy), [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/) y [orientación del Cabildo sobre contenedores](https://tenerifemassostenible.tenerife.es/ambitos-tematicos/gestion-de-residuos/tipos-de-contenedores-de-reciclaje/). Las referencias de licencias de cada proyecto se encuentran en [06-infraestructura-despliegue.md](./06-infraestructura-despliegue.md).
