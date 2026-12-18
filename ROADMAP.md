# AI Film Studio — hoja de ruta

| Hito | Tareas | Estado |
|---|---|---|
| V1: Blender base + motores ligeros | AFS-001, AFS-005 | Implementado y probado localmente |
| V2 Alpha y V2.1 | AFS-003, AFS-009 | Implementado; auditoría AFS-008 recibida y corrección en PR #5 |
| Comunicación ChatGPT ↔ Claude | AFS-007 | Protocolo operativo mediante entregas del productor |
| V2.2: faro, óptica, animaciones | AFS-006, AFS-010 | PR #4 pendiente de aprobación |
| V2.3: controles cinematográficos | AFS-011 | Rama V3, revisión local |
| V2.4: personajes y actuación | AFS-012 | Rama V3, revisión local |
| V2.5: nueva biblioteca de entornos/activos | AFS-013 | Rama V3, revisión local |
| V2.6: audio y montaje | AFS-004, AFS-014 | Rama V3, revisión local |
| V3.0: guion a entrega con QA | AFS-015 | Rama V3, revisión local |
| Validación Colab CPU/GPU y Drive | AFS-002, AFS-008 | Pendiente productor |
| Auditoría limitada por cuota de Claude | AFS-016 | Informe recibido; base histórica V2.6, contrastado con V3.0 |
| V3.1: correcciones técnicas y validación | AFS-017 | Revisión local; pendiente Colab y aprobación |

| V3.2: eficiencia, calibración, recuperación | AFS-018 | Revisión local; GPU/Colab pendiente |
| V3.3: personajes y entornos avanzados | AFS-019 | Planificado |
| V3.4: actuación y primer Short | AFS-020 | Planificado: puerta visual y QA 1080×1920 |
| V3.5: biblioteca reutilizable | — | Planificado |
| V3.6: postproducción, voz y sonido | — | Planificado |
| V3.7: continuidad y relatos más largos | — | Planificado |
| V4.0: estudio integrado | — | Planificado |

No se da por aprobada una versión sin revisión visual del productor. V3.2:
medir en Colab T4 antes de decidir el coste real. V3.3–V3.4: primer Short
original publicable solo tras aprobar ritmo, dirección, voz, calidad y derechos
de recursos. Evaluar EEVEE Next como opción explícita con comparación artística;
no reemplazar Cycles automáticamente. Fuente detallada: [ops/tasks.json](ops/tasks.json).
