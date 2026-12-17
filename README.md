# AI Film Studio — V1

Sistema de producción semiautomatizada de videos con ChatGPT, Antigravity,
GitHub, Google Colab y Google Drive. No necesita claves de IA ni Claude de pago.

## Comenzar en Google Colab

1. Abre [Render V1 en Colab](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v1/notebooks/render_v1.ipynb).
2. Revisa las celdas y ejecútalas en orden. Autoriza Drive desde tu propia cuenta.
3. La prueba de tres escenas genera un MP4 de 9 segundos, 1280×720, 24 FPS.
4. El resultado queda en `MyDrive/AI_Film_Studio/renders/demo/film.mp4`.
   `status.json` registra el avance. Si se interrumpe Colab, vuelve a ejecutar
   el cuaderno: las escenas completas y verificadas se reutilizan.

## Trabajo compartido

- **ChatGPT**: define el brief, el manifiesto, los criterios de calidad y las tareas
  en GitHub; revisa avances cuando lo solicitas en el chat.
- **Antigravity**: abre este repositorio, lee AGENTS.md y ops/tasks.json, implementa
  la tarea aprobada, ejecuta las pruebas y sube cambios a una rama/PR.
- **Colab**: ejecuta el motor por escenas; Drive conserva los resultados.
- **Claude gratuito**: revisión opcional de código o informes, con intercambio manual.
- **Productor**: autoriza conexiones, ejecuta el cuaderno, elige cambios y aprueba
  el montaje. El chat no controla Colab ni Antigravity de forma permanente.

No se necesitan APIs de pago. No se eluden cuotas de Colab; no hay garantía
de sesiones persistentes, GPU disponible o render 4K sin interrupciones.
El motor inicial usa CPU y Pillow (2D); Blender, audio, gráficos 3D y publicación
no están implementados todavía.

## Ejecución local (Python 3.10+, Git y FFmpeg con ffprobe)

    git clone -b ai-film-studio-v1 https://github.com/JacoboMCYT32/VIDEOS.git
    cd VIDEOS
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python studio.py validate
    python studio.py render --output renders
    python studio.py status --output renders

Para añadir un proyecto, copia `projects/demo/project.json` a su propia carpeta,
elige un ID único y modifica los parámetros y planos según los tipos admitidos.
Usa `--project projects/mi_proyecto/project.json` para validarlo y renderizarlo.
Cada escena dura hasta 120 segundos y tiene un ID único. Los tipos iniciales son:
- ambiente: dawn, hills, dusk
- acción: walk, look
- cámara: wide, push, track

El motor escribe un MP4 y un hash por escena. Los cambios en el manifiesto o
en el código del motor invalidan las escenas pertinentes. Ejecuta un único
render por proyecto a la vez; no se admiten escritores concurrentes.

## Seguridad y privacidad

El repositorio es público. No guardes claves, credenciales, audios privados,
material inédito ni datos personales aquí. Usa Drive privado para activos y
videos. Los archivos de vídeo se excluyen de Git. No se publica automáticamente
en YouTube ni se contratan servicios de pago.

## Estado y próximos pasos

- V1: render 2D, validación de manifiesto, reanudación y ensamble MP4.
- V2: backend Blender, rigs, luces y cámaras; validación con un plano corto.
- V3: sincronización de audio y subtítulos; control de calidad audiovisual.
- V4: proyecto largo por lotes con revisión y aprobación humana.

Consulta `ops/tasks.json` para la siguiente tarea y `AGENTS.md` para las reglas.
