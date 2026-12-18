# Protocolo para ChatGPT, Claude, Antigravity y otros asistentes

## Objetivo
Crear un sistema reutilizable de producción audiovisual, no un video aislado.
Three.js/WebGL del taller privado es la prioridad de V3.3 Realtime (experimental); Blender V3.2 queda como alternativa;
Pillow queda como motor auxiliar. Antes de diseñar un plano lee docs/DIRECCION_ARTISTICA.md.
Preservar compatibilidad con Colab gratuito y no usar APIs de pago.
ChatGPT actúa como director; el productor decide cuándo ejecutar y aprobar.

## Ciclo de trabajo
1. Lee README.md, ops/tasks.json y el manifiesto del proyecto.
2. Identifica el motor apropiado; WebGL es el predeterminado experimental en esta rama.
   Escoge solo la tarea que el productor/director haya aprobado.
3. Trabaja en una rama de trabajo, nunca sobreescribas main ni fuerces pushes.
4. Implementa cambios pequeños, reproducibles y con pruebas.
5. Ejecuta `python -m unittest discover -s tests -v` y una prueba corta antes de
   un render largo. Comprueba duración, dimensiones, continuidad y resultado.
6. Actualiza la tarea con estado, commit, pruebas, limitaciones y próximo paso.
7. Abre un PR; no fusiones ni publiques por cuenta propia.
8. Guarda renderizados y recursos privados en Drive, no en GitHub público.
   Nunca incluyas credenciales ni archivos .env en commits o informes.

## Calidad
Prioriza consistencia de personajes, movimiento, continuidad espacial,
encuadre, luz y audio. No declares que un video tiene calidad final si solo
se comprobó que el archivo existe; revisa también una muestra visual.
No repitas escenas como sustituto de animación. Evita reutilizar material
protegido sin autorización. Reporta recursos o capacidades faltantes.

## Intercambio entre herramientas
GitHub es la fuente compartida del plan y código. La ejecución real de
Antigravity y Colab necesita que el productor inicie las sesiones. Colab
guarda status.json en Drive; el productor puede compartirlo con ChatGPT para
que este revise resultados. No hay un agente autónomo permanente en V1.

## Canal con Claude (V2)
Lee CLAUDE.md, CHATGPT_TO_CLAUDE.md y CLAUDE_TO_CHATGPT.md;
consulta docs/COMUNICACION_IA.md y ops/tasks.json para estado, issue y flujo de revisión.
Claude debe comprobar el SHA base del encargo activo y, cuando se autorice escritura, usar rama propia y PR hacia la base indicada. Un conector de solo lectura permite
revisar y proponer un parche, pero no afirmar que se ha escrito en GitHub.

## Desarrollo hasta V4.0

Lee [el encargo compartido](docs/PLAN_IA_V4.md) y consulta ops/tasks.json. Prioridad inicial AFS-019, validar WebGL con evidencia de Colab. Continúa con AFS-020 a AFS-024 según dependencias. Registra el relevo en el PR.
