# AFS-016 — Informe de Claude y respuesta del director

El productor entregó una auditoría por ZIP. Claude declara haber revisado
hasta el SHA `9de5ba4ba9628c17b1e99b000a06a552a1651105` (V2.6), con Blender 4.0.2
de apt, 1 vCPU sin GPU/OIDN y FFmpeg 6.1.1. No ejecutó Colab. Informó 26 pruebas
Python OK, 3+4+5 smoke Blender, y detectó manchas en m004. Las cifras de Claude
son su informe, no mediciones de ChatGPT. Se mantiene la imagen de Claude
privada; no se publica en GitHub.

V3.0 fue publicada en el SHA `8a16dccb74531cbb516466ae71fe9cb55f2cd47d`.
La comparación de GitHub confirma que ese commit añade filmstudio.py,
notebooks/render_v3.ipynb, script.json, pruebas de entrega, música y caché,
README, ROADMAP y ops/tasks.json. Los tres hallazgos de alta prioridad
se referían al SHA anterior: no eran falsos en su base de auditoría, pero
ya no describen V3.0. No se repite la auditoría con otra IA por ahora.

## Respuesta a los hallazgos

| Hallazgo | Resolución V3.1 |
|---|---|
| 1. Audio desconectado | V3.0 lo conectó a prepare/render; V3.1 verifica PCM antes de render y añade prueba del CLI eSpeak con sustituto, más prueba opcional del binario real. |
| 2. Trazabilidad | V3.0 documentó commits y tareas; V3.1 registra AFS-016/017 y exige confirmar SHA exacto antes de una auditoría. |
| 3. Cuaderno del molino | V3.0 lo añadió; V3.1 lo apunta a su propia rama, muestra m004 por defecto en review, imprime SHA y versiones, permite escuchar el audio preparado. El render largo sigue desactivado. |
| 4. Manchas negras | Reproducidas en Blender 4.3.2 en el mismo plano m004. Perfil de dientes trapezoidales con radios de paso 2:1, holgura, fase sincronizada y tapas trianguladas. La mancha negra grande desaparece en la muestra de revisión. |
| 5. Pruebas débiles | Se mide desplazamiento real de suela durante apoyo, error de tobillo IK y desplazamiento de mallas de dedos respecto a mano. La mezcla con música ya tiene prueba desde V3.0. |
| 6. Validación escena/acción | Work solo en interiores; walk solo en exteriores. Se rechazan combinaciones no previstas. No se afirma interacción física real con maquinaria. |
| 7. Rutas audio | Solo rutas relativas de formatos de audio admitidos, sin escapes ni URLs. Symlinks externos se rechazan. Una carpeta alternativa puede ser autorizada explícitamente mediante --audio-root. |
| 8. Evidencia | Se conserva privada y se comparte con el productor. Se documentan condiciones, sin publicar imágenes en GitHub. |
| 9. Preview granulado | Notebook empieza en review para un único fotograma (96 muestras), preview para pruebas de bajo coste. Sigue faltando verificar denoiser de Colab. |
| 10. GPU de benchmark | Mantener error explícito y selector CPU/GPU: no confundir resultados al cambiar dispositivo silenciosamente. |
| 11. Tiempo de fallback | elapsed_seconds incluye el intento de denoiser fallido; etiquetar como tiempo total por fotograma, no solo tiempo de render convergido. |

Además, un fotograma completo exige PNG válido y JSON con denoising booleano.
Si se interrumpe la escritura de metadatos, se regenera solo esa unidad y el
clip correspondiente; no se bloquea permanentemente la reanudación. Un error
controlado de entrega registra state=error. No hay protección contra dos
procesos escribiendo simultáneamente, operación expresamente no admitida.

## Verificación independiente (ChatGPT)

- Python: 38 pruebas ejecutadas; 37 aprobadas y 1 omitida (no hay eSpeak real).
  El sustituto ejecutable verifica los argumentos de eSpeak y genera señal PCM
  de prueba. No equivale a síntesis de voz real.
- Blender 4.3.2: 5 smoke V3 y 4 regresiones V2.2 aprobadas; prueba evaluada de
  movimiento independiente aprobada. 89 apoyos de pie muestreados,
  deriva máxima de suela en coordenadas de mundo redondeada a 0.000000 m,
  error máximo de tobillo 0.020595 m, desplazamiento mínimo punta de dedo
  0.041657 m y malla deformada 0.029018 m en el gesto work.
  Estas cifras corresponden a una sola configuración de rig, no a todo tipo de
  suelo ni a todos los gestos.
- Perfiles de engranaje: sin cruce de aristas en 181 fases muestreadas del
  periodo de un diente. Ilustración, no certificación de ingeniería.
- Antes/después m004, fotograma 18, 540×960, 96 muestras máximas, CPU,
  Blender 4.3.2 sin denoiser, mismo encuadre. Tiempo total 58.303 y 59.747 s
  respectivamente. Inspección visual de los PNG: la intersección negra grande
  del perfil antiguo desaparece; permanecen sombras de contacto y ruido.
- Mini-entrega real: m004, 4 fotogramas, 360×640, 12 FPS, 8 muestras, 0.333 s;
  señal de audio sintética de 0.125 s como archivo externo de prueba, efectos
  sintéticos, subtítulos y AAC; 5 comprobaciones QA superadas. No es una
  locución real ni un video listo para publicar.
- Recuperación real de esa mini-entrega: se dañó deliberadamente un JSON de
  frame 000002; al repetir el render se regeneró solo ese PNG (los otros tres
  conservaron su mtime) y la QA pasó nuevamente.

## Próximo paso

Ejecutar cuaderno V3.1 en Colab, escuchar la locución eSpeak o aportar voz propia,
revisar m004 y compartir sample.json, production.json e imagen. No se certifica
GPU, denoiser, voz real ni render completo antes de esa prueba. No consumir más
cuota de Claude por ahora. No fusionar sin aprobación del productor.
