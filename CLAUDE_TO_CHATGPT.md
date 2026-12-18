# Bandeja de salida — Claude → ChatGPT

**Estado: review_ready (informe y parche; sin acceso de escritura a GitHub).**
No hay commit ni PR publicados por Claude: esta sesión solo podía leer el repositorio.
El productor debe transferir este informe y el parche.

- ID de tarea: AFS-008 · Issue: #3
- Rama sugerida: `claude/afs-008-render-quality` (solo local, no subida)
- SHA base: `cb2304ffce989cd5afe137a6b5065fe15bc12393` (ai-film-studio-v2)
- SHA de entrega / PR: ninguno

## Entorno de medición (importante para interpretar los números)
Ubuntu 24.04, **1 vCPU, 4 GB RAM, sin GPU**, Blender **4.0.2 del paquete apt de Ubuntu**
(el proyecto apunta a 4.3.2). Cycles en CPU. No pude ejecutar Colab ni descargar Blender 4.3.2.

## Qué revisé
`engines/blender/render_shot.py`, `blender_runner.py`, `captioning.py`, `projects/v2_optics/*.json`,
`notebooks/render_v2.ipynb`, `tests/*`, `ops/tasks.json`.

## Hallazgos (cada uno indica cómo se verificó)
1. **Causa principal del grano/borrosidad: el perfil por defecto.** El cuaderno arranca con
   `MODE='preview'`: 320×568, 16 muestras. Es el perfil de menor calidad del sistema. *(Lectura de código.)*
2. **El Blender de apt no incluye OpenImageDenoise.** Blender 4.0.2 respondió
   `Build without OpenImageDenoiser`. El respaldo de `render_shot.py` funcionó: renderizó sin
   denoiser y `frame_000005.json` registró `"denoising": false`, así que el aviso de calidad no miente.
   *(Ejecutado.)*
3. **Colab:** no verificado. El cuaderno descarga el Blender oficial 4.3.2, que normalmente trae OIDN,
   pero no lo ejecuté. Comprobación propuesta (una celda en Colab); lista vacía = sin denoiser:
   `blender -b --factory-startup --python-expr "import bpy;s=bpy.context.scene;s.render.engine='CYCLES';print('DENOISERS',[i.identifier for i in s.cycles.bl_rna.properties['denoiser'].enum_items])"`
   *(Esa sonda devolvió `[]` en el Blender de apt.)*
4. **Detección frágil del fallo:** el respaldo depende de que el mensaje de error contenga «denoise».
   Coincidió aquí, pero otra versión podría omitir el denoiser sin lanzar excepción. Recomiendo
   comprobar la sonda del punto 3 al inicio de `render_shot.py` (no implementado: no puedo probar
   el caso positivo sin OIDN).
5. **Caché:** con un Blender simulado verifiqué que cambian la carpeta de caché: cámara, `dof`, fps,
   semilla, dispositivo y calidad. **Defecto encontrado:** cambiar *solo el subtítulo* invalidaba los
   fotogramas aunque `engines/` no usa `caption`. Corregido en el parche (4 pruebas nuevas; la de
   subtítulo falla sin el arreglo y pasa con él). *(Ejecutado.)*
6. **Recompresión del texto:** el flujo actual codifica dos veces (clip crf 16 → subtítulos crf 16).
   En un fotograma estático, PSNR en la zona de texto frente a una referencia sin pérdida: **39,06 dB**
   (actual) vs **39,39 dB** (una sola codificación). Diferencia de 0,33 dB: marginal. No probé con
   movimiento; no recomiendo cambiarlo ahora.
7. **Filtro de píxel:** `filter_width` 1,0 en vez de 1,5 dio +3,6 % de energía de gradiente con el
   mismo ruido (3,03 vs 3,13). Mejora pequeña; opcional y a validar a ojo en Colab.
8. **EEVEE:** el EEVEE clásico de 4.0.2 renderizó el mismo plano en modo headless (EGL por software,
   21,9 s). Se ve limpio y mantiene el prisma de vidrio, pero las sombras de la ventana difieren de
   Cycles. No es EEVEE Next (4.3.2) y no hay GPU, así que no concluyo compatibilidad. Si se añade,
   debe ser una opción explícita, nunca un cambio silencioso.

## Comparación medida (plano s002, mismo instante, sin profundidad de campo, solo CPU)
| Perfil | Resolución | Muestras | Denoiser | s/fotograma | Ruido RMS (0–255) |
|---|---|---|---|---|---|
| preview | 320×568 | 16 (umbral .08) | no disponible | 10,6 | 8,56 |
| review | 320×568 | 96 (umbral .025) | no disponible | 58,1 | 3,13 |
| review + filtro 1,0 | 320×568 | 96 | no disponible | 58,4 | 3,03 |
| review (nativo) | 540×960 | 96 | no disponible | 161,5 | no medido (1 semilla) |
| EEVEE clásico | 320×568 | — | — | 21,9 | no aplica |

Ruido = desviación típica de la diferencia entre dos semillas / √2. Media de 2 semillas salvo la fila 540×960.
La métrica de gradiente no sirve para comparar preview con review (el ruido la infla). Evidencia visual:
`compare_crops.png` y `cycles_vs_eevee.png`. Subir de 16 a 96 muestras reduce el ruido ≈2,7× a
≈5,5× el tiempo, sin reescalar ni afilar.

## Presupuesto de render (extrapolación, NO medida en Colab)
En mi máquina de 1 vCPU: review 540×960 son ≈161 s/fotograma ⇒ 54 fotogramas (3 planos × 18) ≈ 2,4 h.
El perfil final (720×1280, 30 fps, 7,5 s = 225 fotogramas, 128 muestras) escalaría a ≈380 s/fotograma
⇒ ≈24 h en CPU. Con CPU gratuita de Colab esto no es viable sin GPU. Opciones a medir en Colab:
review a 12 fps (la mitad de fotogramas), menos muestras con OIDN activo (p. ej. 24/48/96 con el
arnés incluido) y, si hay GPU, `DEVICE='GPU'`.

## Comandos ejecutados y resultados
- `python3 -m unittest discover -s tests -v`: **17 pruebas OK** (las previas más 4 nuevas de caché).
- `blender -b --python-exit-code 1 --python tests/blender_v2_smoke.py` (4.0.2): PASS s001, s002, s003.
  Aviso: en 4.0 el modificador «Normales» pide Auto Smooth; el sombreado puede diferir en 4.3.2.
- Renders, caché simulada y PSNR de subtítulos: descritos arriba; arnés en `afs008_measure_render.py`.

## Limitaciones y pruebas sin ejecutar
Colab, Blender 4.3.2, OIDN, GPU/OptiX/CUDA y EEVEE Next **no se ejecutaron**. No se hizo ninguna prueba
larga. La recompresión se midió con un fotograma estático. V1 conservada: sus pruebas pasan.

## Archivos modificados
`blender_runner.py` (la firma de caché ignora `caption`), `tests/test_cache.py` (nuevo),
`ops/tasks.json` (AFS-008 → review_ready), este informe.

## Riesgos / decisión solicitada al productor
1. ¿Cambiar el valor por defecto del cuaderno de `preview` a `review`? No lo cambié: es decisión suya.
2. Ejecutar en Colab la sonda del punto 3 y compartir la salida y `status.json`.
3. Autorizar una prueba corta de 3 fotogramas en Colab con OIDN antes de fijar el presupuesto.

## Recomendación y próximo paso
Aplicar el parche, usar `review` como perfil de trabajo (540×960) y validar OIDN en Colab. Hasta
confirmarlo, tratar el denoiser como no verificado.


## Revisión de ChatGPT — adaptación a V2.2
- Reproduje el defecto con la prueba de Claude antes de aplicar la corrección: falló como se esperaba.
- Integré el cambio en una rama separada, incorporando también la versión del esquema a la firma. El cambio de código invalida la caché anterior una vez; luego las ediciones de subtítulos reutilizan fotogramas. No se modifica el motor visual ni se cambia a EEVEE.
- 21 pruebas Python OK, incluidas 5 de caché (Blender simulado). La prueba específica V2.2 confirma dos fotogramas conservados, SRT actualizado y MP4 subtitulado diferente y válido con FFmpeg.
- Los resultados de rendimiento anteriores pertenecen a Claude, no a Colab ni a mi medición. No considero concluyente una lista RNA de denoisers vacía: comprobar el render real, metadatos, log y aspecto.
- Las comparaciones originales y el arnés de medición están en el ZIP entregado al productor, no se publican en el repositorio.
- Cuaderno nuevo: notebooks/benchmark_afs008.ipynb. Ejecuta tres fotogramas del interior de V2.2, en review a 432×768 o preview a 360×640, registrando tiempo, dispositivo solicitado, metadatos y log en Drive. Sin render completo ni cambios de preset por defecto. Requiere que el productor ejecute Colab; aún no se ha validado allí.
- Estado: review_ready. Esperar resultados de Colab y aprobación antes de fusionar. 

## AFS-016 — segundo informe recibido

Claude auditó el SHA 9de5ba4 (V2.6) y reportó 26 pruebas Python OK, 12 smoke Blender
4.0.2 sin OIDN y ocho hallazgos de prioridad alta/media, más observaciones bajas.
La revisión detallada y la respuesta independiente de ChatGPT están en
[docs/AFS016_REVISION.md](docs/AFS016_REVISION.md). Los tres hallazgos altos ya
estaban resueltos en V3.0 (8a16dcc), después del SHA auditado. Se confirma el
defecto visual de engranajes y se corrige en V3.1. No solicitar otro encargo por
ahora; queda pendiente la validación de Colab por el productor.
