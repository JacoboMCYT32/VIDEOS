# Dirección artística y producción con Blender

Referencia de método: la carpeta privada taller-3d facilitada por el productor.
Se revisaron diez demos, guías y estructura. No se incorpora su código propio,
escenas, recursos ni historias al repositorio público. La inspiración es la
metodología, no una reproducción exacta del contenido.

## Los tres motores

- Blender (principal): historias, documentales animados, entornos detallados,
  personajes, productos, maquetas, escenas con óptica real.
- Three.js (legado externo): conserva taller-3d en su ubicación privada original.
  Puede seguir utilizándose de forma independiente para motion graphics rápidos.
  No se ha integrado ni publicado su código.
- Pillow (ligero): studio.py, storyboards y clips simples que no necesitan 3D.
- FFmpeg: montaje, comprobaciones y exportación. Audio está por implementar.

## Biblioteca de estilos que queremos desarrollar con escenas originales

| Familia | Aplicación |
|---|---|
| Maqueta o diorama | Historias, ciudades, paisajes y lugares |
| Corte de ambiente | Interior de edificios y explicación espacial |
| Boceto a modelo | Transformaciones visuales y diseño |
| Despiece | Explicar partes de objetos y mecanismos |
| Datos en volumen | Comparaciones, gráficas y documentales |
| Producto | Estudios de luz y materiales |
| Noche cinematográfica | Escenas con luces prácticas, reflejos y profundidad |
| Recorrido | Viajes, vehículos no operativos y desplazamientos |
| Personajes | Relatos con rigs, expresiones, bloqueos y continuidad |

## Puertas de aprobación

1. Brief: tema, públicos, duración, relación de aspecto, narración, restricciones,
   fuentes y activos autorizados. Dividir en escenas y planos con propósito.
2. Look development: paleta propia, materiales, escala de modelos y vestuario,
   iluminación de ambiente + práctica + recorte, focales y composición.
3. Bloqueo: crear modelos, poses, animación primaria y secundaria,
   verificar contactos, evitar interpenetraciones y obstáculos de cámara.
4. Hoja de revisión: al menos comienzo, momento medio y final de cada plano.
   Revisar luz, óptica, materiales, color, legibilidad y movimiento; puntuar
   cada criterio 0-2. Objetivo: al menos 10/12 y ningún criterio en cero.
   La puntuación es una evaluación visual humana/IA, no un resultado automático.
5. Animatic: render de bajo coste, revisar el ritmo y la continuidad entre planos.
6. Render final tras aprobación: aumentar resolución, FPS y muestras según
   presupuesto real de tiempo y cuota. Usar PNG por fotograma para reanudación.
7. Montaje: sonido autorizado, narración, subtítulos, color, export y comprobación.

No todos los planos requieren profundidad de campo intensa o cámara móvil:
el efecto debe estar justificado por la escena. La prioridad es narrar bien.

## Contrato inicial del backend Blender

El manifiesto projects/blender_demo/project.json define video y lista de planos.
La primera plantilla original es mountain_station (dolly, semilla reproducible).
Se generan archivos .blend editables y PNG por fotograma. Se conserva una carpeta
de cache por huella del plano, configuración, versión Blender y código de escena.
Una interrupción no obliga a rehacer fotogramas válidos. El motor no reemplaza
un backend que falla por otro silenciosamente. CPU es el modo inicial seguro;
GPU se activa de forma explícita si Cycles la detecta.

La plantilla es un prototipo, no una biblioteca final: las extremidades tienen
jerarquías animadas pero aún no rig de deformación, IK ni contactos refinados.
En el equipo de prueba Blender no incluye denoiser OpenImageDenoise; se usa un
fallback sin denoising, con algo de ruido visible. El notebook no se ha probado
en una cuenta Colab real. No prometer 4K ni duración de render sin medir.

## Próximas entregas

- Validar Colab y Drive; probar GPU si está asignada.
- Construir una biblioteca original de personajes riggeados, materiales,
  iluminación y entornos con referencias autorizadas.
- Ampliar el manifiesto para cámaras por claves, múltiples acciones, reutilización
  de assets y formatos. Hacer medición de renders y control de movimiento.
- Integrar narración, música, subtítulos y montaje final.

## Extensión V2

Consulta [V2](V2.md): dos escenarios originales, Atlas con rig deformable, IK de tobillos, tres cámaras y subtítulos. El contrato V1 anterior permanece como compatibilidad.
