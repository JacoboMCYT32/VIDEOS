# Comunicación entre asistentes mediante GitHub

GitHub es el canal asíncrono compartido del proyecto AI Film Studio. ChatGPT
mantiene la dirección técnica y la lista de tareas; Claude trabaja y revisa
en su sesión si el productor la inicia. Antigravity sigue siendo opcional.
No hay bot autónomo, llamadas de API de IA, secretos, ni ejecución de Claude
desde ChatGPT. La conexión de Claude puede ser de solo lectura.

## Fuentes únicas
| Archivo | Función |
|---|---|
| AGENTS.md | Reglas generales de producción |
| CLAUDE.md | Inicio de sesión específico para Claude |
| ops/tasks.json | Cola y estado de tareas (no se duplica en TASKS.json) |
| CHATGPT_TO_CLAUDE.md | Encargo activo con criterios y enlace al issue |
| CLAUDE_TO_CHATGPT.md | Informe de Claude, pruebas y solicitud de revisión |
| ROADMAP.md | Secuencia de hitos |
| Issues y PR | Conversación auditable, revisión y diff |

## Ciclo de un encargo
1. ChatGPT publica un encargo con ID, rama, SHA base, issue y criterios. El estado
   `ready` significa que el productor autorizó dejarlo disponible, no que
   alguien ya lo esté ejecutando.
2. El productor abre Claude (con acceso al repositorio) y le indica:
   «Lee CLAUDE.md en la rama y SHA indicados y atiende el encargo activo».
3. Claude confirma que puede leer esa rama y SHA exacto antes de auditar. Si el SHA no existe o difiere, declara el bloqueo y no presenta una auditoría antigua como actual. Si puede escribir, crea rama
   propia, registra `in_progress` con el SHA base y actualiza su informe.
   No modifica directamente V2 ni main. Si hay bloqueos, registra `blocked`.
4. Al completar, Claude publica informe y PR hacia la rama base; la tarea queda
   `review_ready` en su rama. El productor comparte el enlace o pide a
   ChatGPT revisar el issue/PR. Si Claude solo lee, devuelve el informe por
   chat para que el productor lo transfiera.
5. ChatGPT abre el PR, inspecciona diff y tests y acepta o pide cambios.
   El productor autoriza cualquier fusión. El registro en la rama base se sincroniza
   al integrar la entrega (o con un commit de estado explícito). No marcar
   `done` hasta verificar la evidencia y aceptación.
6. ChatGPT actualiza un nuevo encargo; nadie debe ejecutar un trabajo
   repetido o desactualizado. Las tareas cerradas permanecen en el historial.

## Resolución de conflictos
La rama indicada por el encargo es la base de desarrollo. Cada asistente usa su propia rama.
Antes de empezar se comprueba el SHA base; si avanzó, revisar cambios antes
de continuar. No sobrescribir tareas ajenas ni hacer force-push. Si dos
agentes proponen cambios al mismo archivo, el productor decide prioridad.

Los mensajes GitHub son rastreables pero no activan por sí mismos otra IA.
Las cuotas gratuitas siguen vigentes. No hay automatización de la sesión.
