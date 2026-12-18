# AI Film Studio | Encargo compartido de V3.3 a V4.0

Repositorio JacoboMCYT32/VIDEOS · Rama de integración inicial `ai-film-studio-realtime-v3.3` · PR #9 en borrador.

## Instrucción para el agente que recibe el proyecto

Actúa como implementador si el productor te asigna la ejecución. Empieza por la primera tarea pendiente que puedas verificar. Lee el código, reproduce el problema, implementa un cambio acotado, prueba y deja evidencia. Continúa con el siguiente trabajo autorizado y compatible. Si falta una ejecución externa, avanza en pruebas independientes y especifica qué sigue sin validar. Quien reciba un encargo de auditoría solo revisa el cambio indicado.

**Resultado buscado.** Producir un Short original de 30–60 segundos con personajes coherentes, acción comprensible, voz en español, subtítulos legibles y exportación vertical. Después, repetir el proceso con otra historia sin reescribir el motor. El productor decide la dirección artística, las fusiones, los renders largos y la publicación.

## Inicio y coordinación

1. Lee AGENTS.md, docs/COMUNICACION_IA.md, ops/tasks.json y docs/REALTIME.md. Consulta ROADMAP.md y las notas artísticas. Las referencias antiguas a Blender como principal son históricas. Three.js/WebGL es la prioridad experimental actual. Conserva Blender para escenas especiales y Pillow para piezas sencillas.
2. Comprueba `git status --short --branch`, `git remote -v` y `git rev-parse HEAD`. Anota el SHA completo, revisa los PR activos y los cambios locales. Respeta archivos ajenos. Si recibiste un SHA específico, comprueba que coincide con el encargo. La rama de trabajo parte de la base vigente que incluya las dependencias.
3. Usa ops/tasks.json como única cola. Busca el ID antes de crear tareas. Registra responsable, rama, SHA base, estado y criterio de cierre. Coordina la reserva en el PR o issue compartido si tienes permiso. Las ramas aisladas no sincronizan por sí solas. Si ya hay responsable activo, evita editar sus archivos en paralelo.
4. Usa una rama propia por tarea, por ejemplo `copilot/afs-020-actuacion`. Haz commits pequeños y abre un PR hacia la base acordada. Sin escritura, entrega un diff y comandos reproducibles. No fuerces pushes, fusiones ni publicaciones. Deja los cambios verificables en review_ready. Solo usa done tras validar y recibir aceptación.
5. Si se agota la cuota, deja el último commit, archivos pendientes, prueba fallida y siguiente comando. La siguiente IA debe poder retomar el trabajo sin releer el chat. No hace falta esperar a que ChatGPT esté disponible para ejecutar pruebas o enviar un PR autorizado.

| Participante | Responsabilidad propuesta |
|---|---|
| Copilot | Implementación en VS Code, pruebas y correcciones pequeñas |
| Antigravity | Escenas, recursos autorizados o pruebas independientes en rama separada |
| Claude | Revisión puntual del diff y sus riesgos cuando tenga cuota |
| ChatGPT u otro coordinador | Prioridades, comparación visual, integración y traspaso |
| Productor | Ejecutar sesiones privadas, elegir propuestas y aprobar entregas |

## V3.3 · AFS-019 · Validar el motor antes de ampliarlo

El adaptador existe. Falta confirmar visualmente su funcionamiento en el entorno del productor. Busca primero resultados recientes de Colab. No repitas una medición válida. La referencia de Blender m001 tiene 79 cuadros a 24 FPS. Un dato aislado de 27,538 s no demuestra el tiempo medio por cuadro.

- Inspecciona realtime_studio.py, engines/realtime/watermill.js y notebooks/render_realtime.ipynb. Revisa instalación limpia, compatibilidad del navegador, carga de fuentes y captura. Si una dependencia fijada no está disponible, comprueba una versión instalable y registra el cambio.
- Con el ZIP privado autorizado, ejecuta las tres primeras celdas en CPU con review, calidad final, m001 y 6 cuadros. Repite m004. Conserva cada informe antes de la siguiente prueba porque probe_status.json se reutiliza. Mantén APPROVE_RENDER=False durante el diagnóstico.
- Registra renderer real, escala interna, resolución, FPS, arranque, cuadros nuevos, caché y tiempos. Separa arranque de captura. Extrapola por plano solo si hay cuadros nuevos y etiqueta el cálculo como estimación. El perfil CPU final usa escala 0,67. Una salida de 1080×1920 por sí sola no demuestra detalle nativo.
- Compara exterior, engranajes y rostro a tamaño real. Comprueba una segunda ejecución con caché y una prueba de recuperación en una copia temporal. Si el perfil se ve borroso, compara escala nativa cuando sea compatible, sin modificar el ZIP privado. Mide el coste antes de cambiar el valor predeterminado.
- Cierre técnico con capturas válidas de ambos planos, tiempos reproducibles, reanudación y una prueba corta de montaje con audio y subtítulos. Si no hay Chromium o ZIP, documenta el bloqueo y usa datos sintéticos solo para las pruebas que lo permitan.

## V3.4 · AFS-020 · Personajes, movimiento y dirección

Separa personaje, cámara y movimiento de la construcción del molino. Conserva las interfaces del guion y añade valores por defecto para proyectos antiguos. Implementa articulaciones de codos y rodillas, contacto de pies, parpadeo, mirada dirigida y poses diferenciadas para caminar, explicar, trabajar y reaccionar. Usa la energía de voz como aproximación y documenta sus límites.

Revisa m001, m003, m004 y m005 al inicio, mitad y final. Verifica apoyo, manos, silueta, dientes de engranajes, dirección de giro, iluminación y continuidad. En una caminata corta comprueba que el pie apoyado no resbala. Entrega comparativa bajo la misma cámara y coste por cuadro. Evita subir el detalle global si solo mejora un primer plano.

## V3.5 · AFS-021 · Biblioteca y primer Short

Extrae un catálogo de actores, decorados, utilería y acciones con identificadores estables, semilla, origen y licencia. Migra el molino sin romper sus cinco planos. Crea un segundo entorno original y una prueba que rechace IDs desconocidos con un mensaje útil. Prepara una historia de 30–60 s con gancho, desarrollo y desenlace. Entrega guion, lista de planos, duración calculada desde la voz y un montaje ligero antes del render largo.

Cierra con una primera pieza revisable, recursos autorizados, subtítulos dentro del encuadre, QA técnica y revisión humana. Ofrece una salida 1080×1920 y declara la escala real. Usa previsualización si falta presupuesto de cómputo. El productor publica manualmente cuando esté satisfecho.

## V3.6 · AFS-022 · Voz y posproducción

Amplía audio_pipeline.py y captioning.py sin romper eSpeak ni las voces grabadas. Añade ajuste de niveles, atenuación de música bajo voz y subtítulos por frase. Conserva SRT y ASS. Exige procedencia de música y efectos. Prueba silencio, narración larga, tildes y música ausente. Comprueba que el diálogo se entiende, que no hay saturación y que el desfase total no supera los 0,12 s de la QA actual.

## V3.7 · AFS-023 · Continuidad y recuperación

Guarda por plano la posición de actores, vestuario, objetos, fase de mecanismos y eje de cámara. Genera avisos de discontinuidad. Distingue dependencias visuales, de audio y de montaje. Un cambio exclusivo de subtítulos debe conservar las imágenes. Un cambio de voz que altere gestos o duración sí debe invalidar las imágenes afectadas. Prueba una secuencia de diez planos ligeros, una interrupción y un cuadro dañado en una copia. Compara duración y orden con una ejecución limpia.

## V4.0 · AFS-024 · Estudio integrado

Unifica el recorrido en un cuaderno de Colab y una CLI documentada. Permite elegir guion, perfil, motor compatible y voz. Valida recursos antes de preparar el audio. Muestra storyboard, muestra de movimiento, estimación y espacio requerido. Incluye aprobación explícita del render completo, progreso por plano, reanudación y exportación de MP4, SRT, informe QA y créditos. Separa resultados por proyecto y ejecución. Una entrega fallida nunca debe mostrar un video antiguo como aprobado.

Prueba desde un entorno limpio con el molino y una segunda historia. Comprueba ausencia de ZIP, error del navegador, audio inválido, recuperación y entrega. El productor debe poder repetir el proceso siguiendo la guía sin editar el motor. Cierra V4.0 tras demostrar ambos recorridos, documentar límites y revisar al menos un Short completo. No prometas generación arbitraria de escenas ni publicación automática.

## Pruebas y entrega de cada versión

Desde la raíz del repositorio ejecuta las comprobaciones aplicables. Usa Python y Node disponibles en el entorno. La segunda orden usa Bash o la terminal de Colab.

```bash
python -m unittest discover -s tests -v
node --check --input-type=module < engines/realtime/watermill.js
python -m json.tool ops/tasks.json > /dev/null
```

En PowerShell puedes comprobar JavaScript con `Get-Content -Raw engines/realtime/watermill.js | node --check --input-type=module`. La sintaxis válida no prueba que WebGL dibuje correctamente. Incluye casos de regresión y revisión visual para cambios gráficos. No inventes métricas ni informes de otros agentes.

Mantén el ZIP en Mi unidad/AI_Film_Studio/taller-3d.zip. Excluye del repositorio credenciales, sesiones, ZIP, voces privadas, material de referencia y renders. Usa recursos propios o autorizados. Trabaja sin APIs de pago. No cambies ajustes de facturación. GitHub transmite documentos, no inicia sesiones autónomas de otras IA.

### Plantilla de relevo para el PR o el canal acordado

```text
Tarea y versión =
Agente y estado =
Rama base y SHA verificado =
Rama de trabajo, último commit y PR =
Cambio realizado y archivos =
Pruebas ejecutadas, resultados y omisiones =
Muestra, tiempo, resolución y escala real =
Limitación o bloqueo reproducible =
Siguiente acción y comando exacto =
Decisión pendiente del productor =
```
