# AI Film Studio — Blender principal + motores ligeros

Sistema de producción semiautomatizada de videos con ChatGPT, Antigravity,
GitHub, Google Colab y Google Drive. No necesita claves de IA ni Claude de pago.

## V3.2 — render eficiente (rama separada)

- [Cuaderno V3.2 en Colab](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v3.2/notebooks/render_v32.ipynb)
- [Guía, mediciones y límites](docs/V32.md).
- Un proceso por plano, caché compartida entre muestra y entrega, avance global
  por fotograma y calibración opcional; perfiles visuales de Cycles intactos.
- Primero sample y probe; render completo solo tras aprobación. Drive V32 separado de V31.

## V3.1 — revisión técnica de V3.0 (en rama separada)

- [Guía de V3.0, flujo y límites](docs/V3.md)
- [Abrir cuaderno de Colab](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v3.1/notebooks/render_v3.ipynb)
- `python filmstudio.py plan --script projects/v3_watermill/script.json`
- `python filmstudio.py prepare --script projects/v3_watermill/script.json --work work_v3 --tts espeak`
- `python filmstudio.py sample --work work_v3 --shot m001`
- Tras aprobar, `python filmstudio.py render --work work_v3 --approve`.

V3.1 corrige la geometría de los engranajes, valida rutas de audio y reanudación, y prueba la actuación evaluada. Consulta [la revisión AFS-016](docs/AFS016_REVISION.md).

V2.3 a V3.0: óptica y color, personajes con 40 huesos, ambientes de molino,
mecanismos, preparación de voz/efectos, mezcla y QA. Usar primero preview.
No hace falta Claude de pago. Se conserva la compatibilidad anterior.

## V2.2 — Biblioteca cinematográfica (faro y óptica)
- [Guía V2.2](docs/V22.md): dos personajes de 20 huesos, IK de manos y pies,
  parpadeo, ciclo de marcha, gestos, costa y sala de linterna elaboradas.
- [Colab V2.2](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v2.2/notebooks/render_v22.ipynb)
- Prueba corta: `python blender_runner.py render --project projects/v22_lighthouse/project.json --captions`.
- Primero renderiza una muestra individual de revisión y valida visualmente.
  Los esquemas V1/V2 y el flujo de comunicación con Claude siguen disponibles.

## V2 — Motor 3D vertical avanzado (prototipo)
- [Guía técnica V2](docs/V2.md): dos escenarios, personaje deformable con IK,
  tres cámaras, subtítulos y edición de .blend.
- [Abrir Colab V2](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v2/notebooks/render_v2.ipynb)
- Prueba: `python blender_runner.py render --project projects/v2_optics/project.json --captions`
- Preset 720×1280, 30 FPS: `projects/v2_optics/final.json`.
  Antes del render largo, revisa los fotogramas y aprueba la dirección artística.
- Preset de revisión nítida: `projects/v2_optics/review.json` (540×960, 24 FPS);
  usa `--quality review`. Revisa primero uno o varios fotogramas: la reducción
  de ruido depende de Blender y del dispositivo; no se garantiza Colab GPU.
- Los motores previos se mantienen; no se requiere Antigravity ni Claude para renderizar.

## Motor principal: Blender (V1 conservada)

La carpeta privada taller-3d es nuestra referencia de dirección artística.
Consulta [la guía de producción](docs/DIRECCION_ARTISTICA.md).
El motor Blender crea una maqueta original, cámara animada, figura articulada
por jerarquías, luces físicas, materiales, un .blend editable y PNG reanudables.
Primero valida los fotogramas antes de ejecutar el render. No necesitamos APIs.
El esquema V1 tiene la plantilla estación de montaña. El esquema V2 agrega taller y galería; aún no es el motor completo de documentales.

- [Colab Blender](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v1/notebooks/render_blender.ipynb)
- [Colab 2D legado](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v1/notebooks/render_v1.ipynb)

Con Blender 4.3.2, Python, Pillow y FFmpeg instalados:

    python blender_runner.py validate
    python blender_runner.py stills --output renders
    python blender_runner.py render --output renders
    python blender_runner.py render --output renders --quality final --device GPU

El último comando requiere una GPU compatible con Cycles. No se selecciona
automáticamente. Ajusta las dimensiones y FPS en el manifiesto; la demo usa
640×360, 12 FPS, 3 s para ahorrar tiempo. Los resultados están en
renders/blender_demo/preview/ (o final/).

## Motor ligero 2D en Google Colab

1. Abre [Render V1 en Colab](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-v1/notebooks/render_v1.ipynb).
2. Revisa las celdas y ejecútalas en orden. Autoriza Drive desde tu propia cuenta.
3. La prueba de tres escenas genera un MP4 de 9 segundos, 1280×720, 24 FPS.
4. El resultado queda en `MyDrive/AI_Film_Studio/renders/demo/film.mp4`.
   `status.json` registra el avance. Si se interrumpe Colab, vuelve a ejecutar
   el cuaderno: las escenas completas y verificadas se reutilizan.

## Trabajo compartido

[Hoja de ruta](ROADMAP.md) · [Tareas](ops/tasks.json) · [Informe de Claude](CLAUDE_TO_CHATGPT.md)

- **ChatGPT**: define el brief, el manifiesto, los criterios de calidad y las tareas
  en GitHub; revisa avances cuando lo solicitas en el chat.
- **Antigravity**: abre este repositorio, lee AGENTS.md y ops/tasks.json, implementa
  la tarea aprobada, ejecuta las pruebas y sube cambios a una rama/PR.
- **Colab**: ejecuta el motor por escenas; Drive conserva los resultados.
- **Claude gratuito**: recibe encargos y deposita informes por el [protocolo GitHub](docs/COMUNICACION_IA.md). Lee [CLAUDE.md](CLAUDE.md) y la [bandeja de entrada](CHATGPT_TO_CLAUDE.md). Si su conexión solo permite lectura, entrega el informe en el chat.
- **Productor**: autoriza conexiones, ejecuta el cuaderno, elige cambios y aprueba
  el montaje. El chat no controla Colab ni Antigravity de forma permanente.

No se necesitan APIs de pago. No se eluden cuotas de Colab; no hay garantía
de sesiones persistentes, GPU disponible o render 4K sin interrupciones.
El backend principal Blender ya tiene una plantilla 3D inicial y una prueba local.
El motor 2D de Pillow sigue intacto. Three.js queda externo, en taller-3d.
V2 agrega subtítulos; V2.6/V3 integra audio opcional. No hay publicación automática.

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
- V2: escenas y personajes ampliados, cámara, calidad y montaje de sonido; pendiente validación Colab y acabado.
- V3: guion estructurado, preparación de voz/efectos, muestras, montaje audiovisual y QA técnica; pendiente aprobación visual.
- V4: proyecto largo por lotes con revisión y aprobación humana.

Consulta `ops/tasks.json` para la siguiente tarea y `AGENTS.md` para las reglas.

## V3.3 — motor alternativo Realtime (experimental)

Prioridad nueva: Three.js/WebGL con el ZIP privado del productor; Blender V3.2 se conserva. [Cuaderno Colab](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-realtime-v3.3/notebooks/render_realtime.ipynb) y [guía](docs/REALTIME.md). Primero medir seis fotogramas; el render completo requiere aprobación. No subir el ZIP a GitHub.
