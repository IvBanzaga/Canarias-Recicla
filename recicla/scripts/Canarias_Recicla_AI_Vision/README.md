# Canarias Recicla | AI Vision

## Cambios de interfaz

- Reorganización del panel lateral para separar cabecera, selector, métricas, clasificación, detección principal y orientación.
- Tarjeta de orientación más amplia, con imagen de referencia de contenedores y texto ajustado al espacio disponible.
- Icono vectorial de contenedor como alternativa si no hay conexión a Internet o no se puede descargar la fotografía.
- Controles inferiores separados de la recomendación.
- Se conservan los dos modelos, la cámara, las detecciones, las teclas y la lógica de selección del modelo.

## Instalación

1. Sustituye tu script actual por `canarias_recicla_ai_vision.py` o guárdalo como una copia para probarlo.
2. Mantén la ubicación dentro de `recicla/scripts/` para que `BASE_DIR` siga apuntando a la raíz del proyecto.
3. Ejecuta con el mismo entorno virtual:

   ```powershell
   .\.venv-vision\Scripts\python.exe .\scripts\canarias_recicla_ai_vision.py
   ```

4. En el primer inicio, el programa intenta descargar una fotografía de contenedores desde Wikimedia Commons. La guarda en `assets/contenedores/contenedores_selectivos.jpg` dentro de la raíz del proyecto. Si no hay conexión, utiliza un icono vectorial integrado.

## Fotografía y licencia

Fotografía: “Contenedores de reciclaje selectivo, Contenedores de Superficie, Fabrez Group.jpg”.
Autor: Wiki-Script Solutions.
Fuente: https://commons.wikimedia.org/wiki/File:Contenedores_de_reciclaje_selectivo,_Contenedores_de_Superficie,_Fabrez_Group.jpg
Licencia: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).

La fotografía se usa como referencia visual general de los contenedores. No sustituye la identificación del contenedor aplicable ni las reglas locales de separación.
