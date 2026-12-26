---
markmap:
  colorFreezeLevel: 2
  initialExpandLevel: 2
---
# Skill ver-video
## Siguiente paso
- ⏳ Probar con video real de X y TikTok
## Descarga
- ✅ yt-dlp 2026.12.12 instalado
- ✅ Archivo subido directo
- ❓ x.com bloqueado en Duet
- ❓ tiktok.com bloqueado en Duet
- ⏳ curl-cffi para TikTok
## Audio a texto
- ✅ Subtítulos del sitio primero
- ✅ Usa audio.py de lector-datos
- ❓ huggingface.co bloqueado (modelo)
- ⏳ Comparar turbo contra small
## Escenas
- ✅ Detección de cambio ffmpeg
- ✅ Tope 9 cuadros por minuto
- ✅ Quita cuadros repetidos
- ✅ Hojas de 12 cuadros
## Tokens
- ✅ Cuadros ~200, hoja ~85 c/u
- ⏳ Medir audio con voz real
## Entrega
- ✅ SKILL.md en ver-video/
- ✅ Revisión de seguridad básica
- ⏳ Guardar skill (tarjeta)
- ✅ Subir script a repo público
## Relaciones
- x.com bloqueado en Duet -> Probar con video real de X y TikTok : bloquea
- tiktok.com bloqueado en Duet -> Probar con video real de X y TikTok : bloquea
- huggingface.co bloqueado (modelo) -> Comparar turbo contra small : bloquea
- Comparar turbo contra small -> Medir audio con voz real : alimenta
- Usa audio.py de lector-datos -> Comparar turbo contra small : usa
- Hojas de 12 cuadros -> Cuadros ~200, hoja ~85 c/u : alimenta
- Subir script a repo público -> Guardar skill (tarjeta) : alimenta
- curl-cffi para TikTok -> tiktok.com bloqueado en Duet : depende de
## Resúmenes
- Detección de cambio ffmpeg + Tope 9 cuadros por minuto + Quita cuadros repetidos : modo escenas
