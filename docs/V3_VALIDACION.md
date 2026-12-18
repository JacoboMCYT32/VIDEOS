# Validación local de la rama V3

Entorno: Blender 4.3.2, CPU, Python y FFmpeg locales. No se usó Colab, GPU ni servicios de pago. No se publican renders privados en GitHub.

- 29 pruebas Python aprobadas (incluyen anterior V1–V2.2, caché, calidad, movimiento, señal de audio sintética, música autorizada ficticia de prueba, montaje con Blender simulado y flujo V3).
- 5 smoke tests V3: escenas con 609 objetos exterior y 344 interior, Mara con 40 huesos, restricciones IK, movimiento de cámara, rueda/engranaje y configuración Cycles.
- 4 smoke tests de regresión V2.2 aprobadas.
- Dos muestras nativas de revisión de 540×960, máximo 96 muestras, inspeccionadas: exterior 29,459 s e interior (encuadre final) 63,277 s. Denoising false en ambas. Tiempos CPU del entorno local, con procesos concurrentes; no extrapolar a Colab.
- Tras inspección, se aumentó el detalle exterior, se suavizaron colinas y se reencuadró el interior incluyendo arquitectura y dos personajes. Todavía hay grano (el denoiser local no está disponible) y estilo estilizado procedural.
- Prueba de pipeline real: una versión abreviada de los planos m001/m003, 6 fotogramas cada uno, 360×640 a 12 FPS, duración 1 s, 16 muestras, subtítulos y efectos sintéticos de agua/maquinaria; no narración. QA verificó dimensiones y 12 fotogramas, FPS, pista AAC, duración de audio y contenedor. Inspección de una muestra de ambos clips. No equivale a un video final de calidad de publicación.
- Se probó ajuste de duración de audio con señal PCM de referencia y FFmpeg; eSpeak no se encontraba instalado localmente. El cuaderno de Colab instala eSpeak si se desea y conserva opción de voz propia. No se afirma que la voz real se haya renderizado.

Próximos pasos: productor abre cuaderno V3 y ejecuta solo preparación + muestra, revisa `sample.json` e imagen de cada plano, verifica timings y denoising, después aprueba un animatic. Preset final nativo 1080×1920/30 FPS configurado pero sin render final local; no activar automáticamente.
