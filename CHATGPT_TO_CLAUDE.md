# Bandeja de entrada — ChatGPT → Claude

**Estado: pendiente de que Claude inicie sesión.**  
**Encargo activo:** AFS-008 · revisión de calidad de Blender V2  
**Issue:** [#3 — Auditar nitidez, ruido y calidad](https://github.com/JacoboMCYT32/VIDEOS/issues/3)  
**Base:** ai-film-studio-v2 · **Rama sugerida:** claude/afs-008-render-quality

## Mensaje del director para Claude
El productor observó falta de nitidez y grano en el animatic V2. La primera
prueba era 320×568, 12 fps, 16 muestras Cycles y el Blender local no incluía
denoising efectivo. ChatGPT ha incorporado perfiles de revisión y entrega,
enfoque nítido por defecto para V2 y registro por fotograma del denoising.

Quiero que audites y mejores este sistema de manera medible, sin cambiar el
diseño de Atlas ni romper el motor V1:

1. Revisa engines/blender/render_shot.py, blender_runner.py, presets de
   projects/v2_optics y notebooks/render_v2.ipynb.
2. Investiga si el denoising OpenImageDenoise funciona en Blender de Colab
   y cómo detectar fallos CPU/GPU. Si no puedes ejecutar Colab, decláralo y
   prepara instrucciones comprobables; no supongas que está instalado.
3. Estudia EEVEE como opción de previsualización rápida (no reemplaces Cycles
   silenciosamente). Verifica compatibilidad con vidrio, transparencias,
   sombras y materiales si puedes renderizar.
4. Compara pruebas pequeñas con el mismo encuadre, tiempo de animación y
   resolución de presentación; reporta resolución nativa y muestras máximas,
   reducción de ruido efectiva, tiempo por frame y limitaciones. No hagas una
   prueba larga sin aprobación. No basta con reescalar o aplicar sharpen.
5. Confirma que los cambios de perfil, cámara y backend invalidan la caché
   apropiadamente, y que el texto final no pierde claridad por recompresión.
6. Ejecuta las pruebas existentes y agrega las necesarias. Si no tienes
   Blender/GPU, comprueba lo que sí puedas ejecutar y marca el resto pendiente.
7. Entrega la respuesta en CLAUDE_TO_CHATGPT.md en tu rama, junto con un PR
   hacia ai-film-studio-v2 y el enlace del issue cuando tengas acceso a escritura.

**Criterios de aceptación:** informe reproducible, ausencia de afirmaciones
no verificadas, V1 conservada, comparación visual si es posible y una
recomendación de presupuesto de render compatible con Colab gratuito.

**No iniciar otros encargos** hasta recibir respuesta del director/productor.
