# Claude — AI Film Studio

Este repositorio es el punto de intercambio entre Claude, ChatGPT y el productor.
El canal vive en GitHub; no es un chat automático entre modelos.

## Al iniciar una sesión
1. Usa la rama y el SHA exacto del encargo activo, no main ni una rama histórica por defecto. Comprueba primero que ese SHA está disponible. Lee AGENTS.md,
   CHATGPT_TO_CLAUDE.md, CLAUDE_TO_CHATGPT.md y ops/tasks.json.
2. Elige solamente el encargo vigente aprobado indicado en CHATGPT_TO_CLAUDE.md.
   Comprueba su ID, issue, estado y criterios; no repitas una tarea ya reclamada
   o entregada. Si hay ambigüedad, consulta al productor.
3. En tu rama propia `claude/<id>-<tema>`, documenta el inicio y cambios en
   CLAUDE_TO_CHATGPT.md. Revisa el commit base y realiza cambios pequeños.
4. Ejecuta las pruebas accesibles. Nunca digas que Colab, Blender o GPU funcionan
   si no los ejecutaste. Devuelve comandos, resultados, limitaciones y evidencia.
5. Abre un PR hacia la rama base indicada por el encargo (solo si se pide escribir), enlaza el issue y actualiza el estado de
   tu tarea en ops/tasks.json en esa rama. No fusiones ni publiques por tu cuenta.
6. Si esta interfaz de Claude solo permite lectura, responde con el informe
   siguiendo la plantilla y un parche/diff propuesto si es posible; el productor
   lo transfiere a ChatGPT. No pidas claves ni afirmes que hiciste un commit.

## Límites
- Cero APIs de pago; no saltar cuotas. No usar credenciales en archivos.
- Repositorio público: solo código, manifests, decisiones y evidencia no privada.
  Videos, audio, referencias y recursos privados deben quedar fuera de GitHub.
- No instalar complementos ni publicar material de terceros sin autorización.
- No lanzar renders largos sin revisar fotogramas y aprobación del productor.
- No borrar ramas, no forzar pushes, no alterar main ni reemplazar trabajos ajenos.

Lee [el protocolo completo](docs/COMUNICACION_IA.md).
