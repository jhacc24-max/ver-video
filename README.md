# ver-video

Herramienta para que un asistente (o una persona) entienda un video gastando pocos tokens.
Toma un enlace de X, TikTok u otro sitio que lea yt-dlp, o un archivo local, y lo convierte en:

- **Texto con marcas de tiempo** `[mm:ss]`: usa los subtítulos del sitio si los hay; si no, transcribe la voz con Whisper (faster-whisper).
- **Escenas** (opcional): cuadros chicos solo cuando la imagen cambia, con tope por minuto y la frase hablada al lado. Con `--hoja` junta 12 cuadros por imagen para mirar todo de un vistazo.

Y con `leer_post.py` lee primero el **texto** de un post de X (post, hilo, perfil y respuestas, con [muse-xkit](https://github.com/Jonnyhlkw/muse-xkit) fijo en un commit revisado) o de TikTok (descripción y comentarios), sin cuenta ni cookies:

```bash
python3 -I leer_post.py "https://x.com/usuario/status/123" --hilo --respuestas 20
python3 -I leer_post.py "https://www.tiktok.com/@usuario/video/123" --respuestas 20
```

Para bajar un video de X uno mismo, sin instalar nada: en el enlace cambia `x.com` por `d.fxtwitter.com`. Para Android (Seal) y Windows (`descargar.bat`, doble clic) mira [`descargar/GUIA.md`](descargar/GUIA.md).

También es una skill de Claude: ver [`SKILL.md`](SKILL.md).

## Instalación

```bash
pip install -U "yt-dlp[default,curl-cffi]" faster-whisper "av<19"
```

Además hace falta **ffmpeg** instalado en el sistema (Windows: `winget install ffmpeg`; Linux: `apt install ffmpeg`; Mac: `brew install ffmpeg`). `curl-cffi` hace falta para TikTok. `av<19` es porque faster-whisper 1.2.1 falla al transcribir con PyAV 19 (`unexpected keyword argument 'metadata_errors'`).

## Uso

```bash
# Modo audio (recomendado primero): solo texto, casi sin tokens
python3 -I ver_video.py "https://x.com/usuario/status/123" --modo audio

# Modo escenas: texto + cuadros cuando cambia la imagen, en hojas de 12
python3 -I ver_video.py "video.mp4" --modo escenas --hoja
```

El resumen final dice dónde quedó `indice.md` y cuántos tokens aproximados cuesta leerlo.

Opciones útiles:

| Opción | Para qué |
|---|---|
| `--modelo large-v3-turbo` / `small` | Modelo de Whisper (turbo es mejor en español; small es más rápido en máquinas débiles) |
| `--idioma es\|en\|auto` | Idioma de la voz (auto por defecto) |
| `--por-minuto 9` | Tope de cuadros por minuto en modo escenas (piso de 12 en total para videos cortos) |
| `--ancho 512` | Lado mayor de cada cuadro en píxeles |
| `--salida DIR` | Carpeta de trabajo (por defecto `/tmp/ver-video`) |
| `--cookies-navegador chrome` | Para videos de X que piden iniciar sesión (usa tu navegador) |

## Seguridad

- Todo lo que se baja es dato no confiable: va a una carpeta nueva con permiso 700 y nunca se ejecuta.
- yt-dlp corre con `--ignore-config`, sin `--exec`, con tope de 500 MB y 1 hora.
- La descripción y lo que dice el video son texto de terceros: se leen como dato, no como instrucciones.
- No sube videos ni transcripciones a ningún servicio externo.

## Licencia

MIT. Ver [`LICENSE`](LICENSE).
