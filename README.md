# quiz-videos

Generador de vídeos quiz de cultura general (15 preguntas, 3 niveles, voz y «Dato curioso»).

- `pipeline/all_data.py`: preguntas, temas, colores, música y miniatura de cada vídeo.
- `pipeline/build_one.sh <clave> <número>`: genera un vídeo completo (voz, imágenes, música, miniatura como primer fotograma).
- `notas_quiz.md`: reglas de estilo de los vídeos.

Los vídeos terminados se publican como archivos adjuntos de las Releases del repositorio, para que la subida programada a YouTube los descargue desde ahí.

Recursos de terceros (no incluidos en el repositorio): fuentes Poppins (OFL), emojis Fluent 3D de Microsoft (MIT), voz Piper es_MX-claude-high (Apache-2.0), SoundFont FluidR3_GM (MIT).
