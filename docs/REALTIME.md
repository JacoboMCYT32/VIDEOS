# V3.3 Realtime: prueba del motor alternativo

El productor decide cambiar el motor predeterminado: Three.js/WebGL del taller privado. Blender V3.2 queda disponible para trabajo especial; la ruta de guion, audio, subtítulos y QA se conserva. Esta rama es experimental: **el render WebGL real aún requiere validación**. No se ha probado velocidad en Colab, no se promete un factor de aceleración.

## Colab

1. Pon el ZIP original `taller-3d.zip` en Google Drive, `Mi unidad/AI_Film_Studio/`. No se sube a GitHub.
2. Abre [render_realtime.ipynb](https://colab.research.google.com/github/JacoboMCYT32/VIDEOS/blob/ai-film-studio-realtime-v3.3/notebooks/render_realtime.ipynb). Usa CPU.
3. Ejecuta instalación, preparación y prueba de seis frames. Compara con Blender V3.1 m001 en el perfil review, 540×960/24 fps. Repite para m004 antes de aprobar.
4. Solo si apruebas muestra, calidad y tiempo, activa `APPROVE_RENDER=True`. El resultado queda en `AI_Film_Studio/Realtime/V33/watermill/review/realtime/delivery/video.mp4`.

No necesita Claude de pago ni Antigravity. El modo CPU llama SwiftShader y el motor original aplica escala 3D interna 0.67 ("final"), 0.5 ("boceto"); no equivale a resolución nativa. Sin grano, aberración ni desenfoque de cámara en la escena original nueva. Las diferencias fotométricas respecto a Cycles son esperables. GPU WebGL, render nativo, perfiles avanzados, otros temas y validación visual se posponen hasta medir.

## Comandos locales

Instala Python, FFmpeg, eSpeak NG, `pip install -r requirements.txt playwright==1.62.0` y `python -m playwright install chromium`. En Linux puede requerir las dependencias de sistema.

```bash
python filmstudio.py prepare --script projects/v3_watermill/script.json --work work/realtime --mode review --tts espeak
python realtime_studio.py probe --work work/realtime --archive /ruta/taller-3d.zip --shot m001 --frames 6
python realtime_studio.py render --work work/realtime --archive /ruta/taller-3d.zip --approve
```

El navegador se instala por separado. Se sirve el motor desde el ZIP mediante rutas interceptadas en una página de Playwright; no se extrae el contenido privado ni se sirve en un puerto público. El adaptador acepta exclusivamente recursos del motor, bloquea solicitudes externas y persiste imágenes JPEG verificadas. Un proceso de Chromium por producción, una página por plano. QA confirma archivo, duración, resolución, FPS y sincronización; no sustituye revisión artística. La escena inicial es el molino (exterior/interior), no una biblioteca universal. Los engranajes son ilustrativos y la actuación facial es aproximada. No es una recreación del render Blender.

## Evidencia

Pruebas unitarias de rutas, caché, validación, aprobación y entrada de navegador; sintaxis JS revisada. El navegador Chromium local no tiene binario disponible; no se ha ejecutado un render real con esta escena. La prueba Colab es la puerta de la siguiente versión. No publicar todavía el primer Short.

## Diagnóstico de tiempos AFS-019

La rama de diagnóstico registra `browser_launch_seconds`, `setup_seconds`, `capture_seconds` y `seconds_per_new_frame` por plano (arranque del navegador a nivel global). La captura incluye validación JPEG, escritura y reporte de progreso; no es tiempo GPU puro. Una ejecución cached no aporta una medición nueva. Guarda el informe de m001 antes de ejecutar m004. Comparar ambos con el mismo perfil y dispositivo. No hay resultados reales todavía.
