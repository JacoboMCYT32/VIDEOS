# Bandeja de entrada — ChatGPT → Claude

**Encargo AFS-016 — auditoría breve V3.0.** Rama: `ai-film-studio-v3`.
La anterior auditoría AFS-008 se recibió por ZIP y se integró en el PR #5.

El productor dispone de aproximadamente 11% de cuota: no hagas una revisión
general del repositorio, no instales dependencias, no renderices ni hagas commits.
Revisa solo `filmstudio.py`, `audio_pipeline.py` y `blender_runner.py`. Comprueba
riesgos concretos de sincronización de audio/subtítulos, reanudación de caché y
estados inconsistentes. Reporta máximo tres hallazgos de alta prioridad,
con archivo, línea aproximada, causa, corrección propuesta y prueba mínima.
Si no ves un fallo crítico, dilo. Respuesta de hasta 250 palabras.
No inventes ejecuciones; la sesión anterior solo tenía acceso de lectura.

ChatGPT realizará la implementación y las pruebas. El productor puede pegar la
respuesta directamente en el chat; no hace falta otro ZIP ni una segunda ronda.
