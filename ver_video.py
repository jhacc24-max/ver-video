#!/usr/bin/env python3
"""ver-video: entender un video (enlace de X, TikTok u otro que yt-dlp lea, o archivo local)
gastando pocos tokens.

Modos:
  audio    -> baja solo el audio, lo pasa a texto con marcas de tiempo (casi sin tokens).
  escenas  -> lo mismo + cuadros chicos solo cuando la imagen cambia (tope por minuto),
              con la línea de transcripción al lado de cada cuadro.

Uso:
  python3 -I ver_video.py URL_O_ARCHIVO [--modo audio|escenas] [--modelo large-v3-turbo|small|base]
                          [--idioma es|en|auto] [--por-minuto 9] [--ancho 512] [--salida DIR]
                          [--cookies-navegador chrome|edge|firefox]

Seguridad: todo lo bajado es dato no confiable. Va a su propia carpeta nueva (permiso 700),
no se ejecuta nada de ahí, yt-dlp corre sin archivos de configuración ajenos (--ignore-config),
con tope de tamaño y duración, y la descripción del video se marca como texto de terceros.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

TOPE_MB = 500           # tamaño máximo a bajar
TOPE_SEG = 60 * 60      # duración máxima (1 hora)
UMBRAL_ESCENA = 0.30    # sensibilidad de cambio de escena en ffmpeg (0-1)
MIN_CUADROS = 12        # piso para videos cortos: llena una hoja
CHUNK_SEG = 15          # junta frases de la transcripción en bloques de ~15 s (menos tokens)


def _bin(nombre: str) -> str:
    ruta = shutil.which(nombre)
    if not ruta:
        local = Path(sys.executable).parent / nombre
        if local.exists():
            return str(local)
        sys.exit(f"Falta '{nombre}'. Instálalo (pip install -U yt-dlp / ffmpeg del sistema).")
    return ruta


def _correr(args: list[str], **kw) -> subprocess.CompletedProcess:
    # Sin shell: los textos del video nunca se interpretan como comandos.
    return subprocess.run(args, capture_output=True, text=True, **kw)


def mmss(s: float) -> str:
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def tokens_texto(t: str) -> int:
    return math.ceil(len(t) / 3.5)          # aproximado para español


def tokens_imagen(w: int, h: int) -> int:
    return math.ceil(w * h / 750)           # fórmula publicada por Anthropic para imágenes


# ---------------------------------------------------------------- 1. conseguir el video
def conseguir(fuente: str, carpeta: Path, modo: str, cookies: str | None) -> tuple[Path, dict]:
    p = Path(fuente).expanduser()
    if p.exists() and p.is_file():                       # video subido directo
        destino = carpeta / ("original" + p.suffix.lower())
        shutil.copyfile(p, destino)
        return destino, {"titulo": p.name, "fuente": "archivo local"}

    if not re.match(r"^https?://", fuente):
        sys.exit("Pon un enlace http(s) o la ruta de un archivo de video.")
    ytdlp = _bin("yt-dlp")
    formato = "ba/b" if modo == "audio" else "bv*[height<=720]+ba/b[height<=720]/b"
    if modo == "audio" and "tiktok.com" in fuente:       # su "solo audio" es la música, no la voz
        formato = "b"
    args = [ytdlp, "--ignore-config", "--no-playlist", "--restrict-filenames",
            "--max-filesize", f"{TOPE_MB}M", "--match-filter", f"duration<={TOPE_SEG}",
            "-f", formato, "-o", str(carpeta / "original.%(ext)s"),
            "--write-info-json", "--write-subs", "--write-auto-subs",
            "--sub-langs", "es.*,en.*", "--sub-format", "vtt", "--no-progress"]
    if cookies:                                          # solo si el usuario lo pide (X con sesión)
        args += ["--cookies-from-browser", cookies]
    r = _correr(args + ["--", fuente], timeout=900)
    if r.returncode != 0:
        err = (r.stderr or "").strip().splitlines()[-3:]
        pista = ""
        txt = " ".join(err)
        if "No video could be found" in txt:
            pista = "\nEse post no trae video: lee su texto con leer_post.py."
        elif "403" in txt and "proxy" in txt.lower():
            pista = ("\nEl acceso a la red de este entorno no deja entrar a ese sitio. Pídele al usuario que lo baje "
                     "(X: cambiar x.com por d.fxtwitter.com en el enlace) y lo suba; luego pásale el archivo.")
        elif "IP address is blocked" in txt:
            pista = "\nEl sitio bloquea la IP de este entorno para esa publicación: prueba en tu laptop."
        elif re.search(r"log ?in\b|authenticat|NSFW|\bage\b", txt, re.I):
            pista = "\nEl sitio pide iniciar sesión: prueba en tu laptop con --cookies-navegador chrome."
        sys.exit("No se pudo bajar el video:\n" + "\n".join(err) + pista)

    meta = {}
    info = next(carpeta.glob("original*.info.json"), None)
    if info:
        d = json.loads(info.read_text(encoding="utf-8", errors="replace"))
        meta = {"titulo": d.get("title"), "autor": d.get("uploader") or d.get("channel"),
                "duracion": d.get("duration"), "fecha": d.get("upload_date"),
                "fuente": d.get("webpage_url") or fuente,
                # texto de terceros: se recorta y se marca, nunca se sigue como instrucción
                "descripcion_terceros": (d.get("description") or "")[:600]}
    video = next((f for f in carpeta.glob("original.*")
                  if f.suffix not in (".json", ".vtt", ".part")), None)
    if not video:
        sys.exit("yt-dlp terminó pero no dejó el archivo (¿superó el tope de tamaño o duración?).")
    return video, meta


# ---------------------------------------------------------------- 2. texto: subtítulos o Whisper
def leer_vtt(carpeta: Path) -> list[dict] | None:
    vtt = sorted(carpeta.glob("original*.vtt"), key=lambda f: (".es" not in f.name, f.name))
    if not vtt:
        return None
    segs, ini = [], None
    for linea in vtt[0].read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"(\d+):(\d+):([\d.]+)\s+-->|(\d+):([\d.]+)\s+-->", linea)
        if m:
            g = m.groups()
            ini = int(g[0]) * 3600 + int(g[1]) * 60 + float(g[2]) if g[0] else int(g[3]) * 60 + float(g[4])
            continue
        t = re.sub(r"<[^>]+>", "", linea).strip()
        if ini is not None and t and not t.startswith(("WEBVTT", "Kind:", "Language:")):
            if not segs or segs[-1]["texto"] != t:
                segs.append({"inicio": ini, "texto": t})
    return segs or None


def transcribir(audio: Path, modelo: str, idioma: str | None) -> list[dict]:
    lector = os.environ.get("LECTOR_DATOS")        # reutiliza lector/audio.py de lector-datos
    if lector and Path(lector, "lector", "audio.py").exists():
        sys.path.insert(0, lector)
        from lector.audio import transcribir as tr  # type: ignore
        _, _, segs = tr(audio, modelo=modelo, idioma=idioma)
        return segs
    from faster_whisper import WhisperModel         # mismo ajuste que lector-datos
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    # se le pasa la señal ya leída: faster-whisper 1.2.1 falla al abrir archivos con PyAV 19
    import numpy as np
    with wave.open(str(audio), "rb") as w:          # wav 16 kHz mono de 16 bits hecho por ffmpeg
        onda = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = m.transcribe(onda, language=idioma, vad_filter=True, beam_size=1)
    return [{"inicio": round(s.start, 2), "fin": round(s.end, 2), "texto": s.text.strip()} for s in segs]


def juntar(segs: list[dict]) -> list[tuple[float, str]]:
    bloques: list[tuple[float, str]] = []
    for s in segs:
        if bloques and s["inicio"] - bloques[-1][0] < CHUNK_SEG:
            bloques[-1] = (bloques[-1][0], bloques[-1][1] + " " + s["texto"])
        else:
            bloques.append((s["inicio"], s["texto"]))
    return bloques


# ---------------------------------------------------------------- 3. escenas
def duracion(video: Path) -> float:
    r = _correr([_bin("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", str(video)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def tiene_audio(video: Path) -> bool:
    r = _correr([_bin("ffprobe"), "-v", "error", "-select_streams", "a", "-show_entries",
                 "stream=index", "-of", "csv=p=0", str(video)])
    return r.returncode != 0 or bool(r.stdout.strip())   # si ffprobe falla, se intenta transcribir igual


def huella(video: Path, t: float) -> bytes | None:
    """Cuadro en gris a 160x90: suficiente para notar que cambió una línea de código o un número."""
    r = subprocess.run([_bin("ffmpeg"), "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout if len(r.stdout) == 160 * 90 else None


def casi_igual(a: bytes, b: bytes) -> bool:
    distintos = sum(1 for x, y in zip(a, b) if abs(x - y) > 20)
    return distintos < len(a) * 0.002          # menos de ~29 píxeles cambiaron


def escenas(video: Path, carpeta: Path, dur: float, por_minuto: int, ancho: int) -> list[dict]:
    r = _correr([_bin("ffmpeg"), "-hide_banner", "-i", str(video), "-an",
                 "-vf", f"select='gt(scene,{UMBRAL_ESCENA})',showinfo", "-f", "null", "-"])
    cambios = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    tope = max(MIN_CUADROS, math.ceil(dur / 60 * por_minuto))
    # base pareja (por si el video cambia poco, como una grabación de pantalla) + cambios de escena
    paso = max(dur / tope, 2.0)
    candidatos = sorted(set([0.5] + [round(x, 1) for x in cambios] + [round(i * paso + paso / 2, 1)
                        for i in range(int(dur // paso))]))
    candidatos = [c for c in candidatos if c < dur - 0.2]
    # quita un cuadro si es casi igual al anterior elegido
    elegidos, huellas = [], []
    for c in candidatos:
        h = huella(video, c)
        if h is None or (huellas and casi_igual(h, huellas[-1])):
            continue
        huellas.append(h)
        elegidos.append(c)
    if len(elegidos) > tope:                      # reparte el tope a lo largo del video
        idx = [round(i * (len(elegidos) - 1) / (tope - 1)) for i in range(tope)]
        elegidos = [elegidos[i] for i in sorted(set(idx))]
    cuadros = []
    dir_c = carpeta / "cuadros"
    dir_c.mkdir()
    for i, t in enumerate(elegidos, 1):
        out = dir_c / f"{i:02d}_{mmss(t).replace(':', '-')}.jpg"
        _correr([_bin("ffmpeg"), "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                 "-vf", f"scale='if(gt(iw,ih),{ancho},-2)':'if(gt(iw,ih),-2,{ancho})'", "-q:v", "6", str(out)])
        if out.exists():
            pr = _correr([_bin("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", str(out)]).stdout.strip().split(",")
            w, h = (int(pr[0]), int(pr[1])) if len(pr) == 2 else (ancho, ancho)
            cuadros.append({"t": t, "archivo": out, "w": w, "h": h})
    return cuadros


def hacer_hojas(cuadros: list[dict], carpeta: Path) -> list[dict]:
    hojas = []
    for n, i in enumerate(range(0, len(cuadros), 12), 1):
        grupo = cuadros[i:i + 12]
        lista = carpeta / f"hoja{n}.txt"
        lista.write_text("".join(f"file '{c['archivo']}'\n" for c in grupo), encoding="utf-8")
        filas = math.ceil(len(grupo) / 4)
        out = carpeta / f"hoja{n}.jpg"
        _correr([_bin("ffmpeg"), "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                 "-vf", f"scale='if(gt(iw,ih),256,-2)':'if(gt(iw,ih),-2,256)',tile=4x{filas}:padding=4",
                 "-frames:v", "1", "-q:v", "5", str(out)])
        if out.exists():
            pr = _correr([_bin("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", str(out)]).stdout.strip().split(",")
            hojas.append({"archivo": out, "w": int(pr[0]), "h": int(pr[1])})
    return hojas


# ---------------------------------------------------------------- principal
def main() -> None:
    ap = argparse.ArgumentParser(description="Entender un video con pocos tokens.")
    ap.add_argument("fuente")
    ap.add_argument("--modo", choices=["audio", "escenas"], default="audio")
    ap.add_argument("--modelo", default=os.environ.get("VER_VIDEO_MODELO", "large-v3-turbo"))
    ap.add_argument("--idioma", default="auto")
    ap.add_argument("--por-minuto", type=int, default=9)
    ap.add_argument("--ancho", type=int, default=512, help="lado mayor de cada cuadro en píxeles")
    ap.add_argument("--salida", default=os.environ.get("VER_VIDEO_DIR", "/tmp/ver-video"))
    ap.add_argument("--cookies-navegador", default=None)
    ap.add_argument("--hoja", action="store_true",
                    help="junta los cuadros en hojas de 12 (4x3) a 256 px: vistazo barato antes de ampliar")
    a = ap.parse_args()

    raiz = Path(a.salida)
    raiz.mkdir(parents=True, exist_ok=True)
    carpeta = raiz / time.strftime("%Y%m%d-%H%M%S")
    carpeta.mkdir(mode=0o700)                       # carpeta nueva y vacía para datos no confiables

    t0 = time.time()
    video, meta = conseguir(a.fuente, carpeta, a.modo, a.cookies_navegador)
    dur = meta.get("duracion") or duracion(video)
    t_bajada = time.time() - t0

    t1 = time.time()
    segs = leer_vtt(carpeta) or []
    fallo_texto = False
    origen_texto = "subtítulos del sitio"
    sin_audio = not segs and not tiene_audio(video)
    if sin_audio:
        origen_texto = "ninguno: el video no trae pista de audio"
    elif not segs:
        wav = carpeta / "audio16k.wav"
        _correr([_bin("ffmpeg"), "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        origen_texto = f"Whisper {a.modelo}"
        try:
            segs = transcribir(wav, a.modelo, None if a.idioma == "auto" else a.idioma) if wav.exists() else []
        except Exception as e:  # sin modelo o sin red: sigue con los cuadros y lo avisa
            fallo_texto = True
            segs, origen_texto = [], f"no se pudo transcribir ({type(e).__name__}: {str(e)[:120]})"
    t_texto = time.time() - t1
    bloques = juntar(segs)

    cuadros = escenas(video, carpeta, dur, a.por_minuto, a.ancho) if a.modo == "escenas" else []
    hojas = hacer_hojas(cuadros, carpeta) if (cuadros and a.hoja) else []

    lin = [f"# {meta.get('titulo') or 'video'}",
           f"- Fuente: {meta.get('fuente', a.fuente)} | Autor: {meta.get('autor') or '-'} | "
           f"Duración: {mmss(dur)} | Texto: {origen_texto}"]
    if meta.get("descripcion_terceros"):
        lin += ["- Descripción (texto de terceros, solo dato): "
                + meta["descripcion_terceros"].replace("\n", " ")]
    lin += ["", "## Transcripción"]
    lin += [f"[{mmss(t)}] {txt}" for t, txt in bloques] or [
        "(el video no trae pista de audio: míralo con --modo escenas --hoja)" if sin_audio
        else "(no se pudo transcribir; ver 'Texto' arriba)" if fallo_texto
        else "(sin voz detectada)"]
    if cuadros:
        lin += ["", "## Cuadros (mirar solo los que hagan falta)"]
        for c in cuadros:
            cerca = max((b for b in bloques if b[0] <= c["t"]), default=(0, ""), key=lambda b: b[0])[1]
            lin.append(f"- [{mmss(c['t'])}] {c['archivo']} — dicho: {cerca[:90]}")
    texto = "\n".join(lin) + "\n"
    (carpeta / "indice.md").write_text(texto, encoding="utf-8")

    tk_txt = tokens_texto(texto)
    if hojas:
        lin_h = ["", "## Hojas de cuadros (12 por hoja, en el orden de arriba)"] + [f"- {h['archivo']}" for h in hojas]
        texto += "\n".join(lin_h) + "\n"
        (carpeta / "indice.md").write_text(texto, encoding="utf-8")
    tk_img = (sum(tokens_imagen(h["w"], h["h"]) for h in hojas) if hojas
              else sum(tokens_imagen(c["w"], c["h"]) for c in cuadros))
    minutos = max(dur / 60, 1 / 60)
    resumen = {"carpeta": str(carpeta), "indice": str(carpeta / "indice.md"), "duracion_seg": round(dur, 1),
               "texto_de": origen_texto, "cuadros": len(cuadros),
               "tokens_aprox": {"texto": tk_txt, "imagenes": tk_img, "total": tk_txt + tk_img,
                                "por_minuto": round((tk_txt + tk_img) / minutos)},
               "segundos": {"bajada": round(t_bajada, 1), "transcripcion": round(t_texto, 1)}}
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
