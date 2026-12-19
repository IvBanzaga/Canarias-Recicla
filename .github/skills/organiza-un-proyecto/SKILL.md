---
name: organiza-un-proyecto
description: Organiza un proyecto
disable-model-invocation: true
---
Organiza un proyecto web creando una estructura de carpetas clara para separar archivos según su función (por ejemplo: HTML, CSS, JavaScript, imágenes, etc.). Ubica los archivos CSS en una carpeta específica (por ejemplo, /css), y ajusta las rutas en los archivos HTML para asegurar que los enlaces a los estilos funcionen correctamente. Antes de finalizar, verifica que cada archivo HTML conecta correctamente con el CSS tras reorganizar las carpetas.

Sigue estos pasos:

- Identifica todos los archivos del proyecto y agrúpalos por tipo: HTML, CSS, JavaScript, imágenes, etc.
- Crea una estructura de carpetas adecuada (por ejemplo: /css, /js, /img).
- Mueve cada archivo a su carpeta correspondiente.
- Actualiza las rutas en los archivos HTML (etiquetas <link>, <script>, <img>, etc.) para que apunten correctamente a la nueva ubicación de los archivos.
- Comprueba que todas las páginas del proyecto cargan sus recursos (CSS, JS, imágenes) sin errores.

Formato de salida:

- Muestra la estructura en árbol de carpetas y archivos después de organizar el proyecto.
- Por cada archivo HTML, muestra la ruta actualizada al CSS (fragmento de código de la etiqueta <link>).
- Incluye notas si realizas algún cambio relevante en rutas.

Ejemplo:

Entrada:  
[Un proyecto con archivos index.html, style.css, app.js, logo.png todos en la misma carpeta.]

Salida esperada:

Estructura del proyecto:
- /index.html  
- /css/style.css  
- /js/app.js  
- /img/logo.png  

Archivo index.html – Ruta actualizada al CSS:
<link rel="stylesheet" href="css/style.css">

(Para proyectos más grandes, muestra la estructura y fragmentos relevantes de cada carpeta/archivo. Usa [nombre_del_archivo] como marcador si hay muchos archivos similares.)

Recuerda:  
Organiza en carpetas por tipo, actualiza las rutas internas, y muestra tanto la nueva estructura como los cambios en los enlaces CSS.

Recordatorio:  
El objetivo es organizar el proyecto web en carpetas bien definidas, mover correctamente los archivos CSS, comprobar todas las rutas y mostrar la estructura de directorios final y enlaces CSS corregidos.