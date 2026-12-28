# Bajar videos de X y TikTok tú mismo (sin gastar tokens)

Tres formas, de la más rápida a la más completa. Todas son gratis y de código abierto. No uses webs con anuncios (ssstwitter, savetwitter y parecidas): no se sabe qué hacen con lo que pegas.

## 1. Atajo sin instalar nada (solo X)
En el enlace del post cambia `x.com` por `d.fxtwitter.com` (o `d.fixupx.com`):

`https://x.com/usuario/status/123` → `https://d.fxtwitter.com/usuario/status/123`

El navegador abre el video original. En el celular: mantén pulsado el video y elige Descargar. En la laptop: clic derecho, "Guardar video como".

## 2. Android: Seal (X, TikTok y muchos sitios más)
Seal es una app de código abierto (GPL-3.0, cambios esta semana) que usa yt-dlp por dentro. No necesitas F-Droid.

**Instalar (una vez):**
1. En el celular abre la página oficial de versiones: https://github.com/JunkFood02/Seal/releases/latest
   (bájala solo de ahí; ignora otras webs que ofrecen "Seal APK").
2. En "Assets" toca el archivo que termina en **`arm64-v8a-release.apk`** (sirve para casi todos los celulares). Si al instalar dice que no es compatible, usa el que dice **`universal`**.
3. Abre el APK. Android te pedirá permitir "instalar apps desconocidas" para tu navegador: permítelo solo para esta instalación y luego apágalo en Ajustes → Apps → tu navegador → Instalar apps desconocidas.
4. Abre Seal una vez. En sus Ajustes busca la opción de actualizar yt-dlp y actívala (así no deja de funcionar cuando X o TikTok cambian).

**Que guarde en Descargas, en "Videos X" y "Videos TikTok" (una vez):**
Seal por sí solo puede separar por red, pero llama a las carpetas "Twitter" y "TikTok". Para que se llamen como quieres, se usa una plantilla de comando (es lo que Seal llama "Comandos personalizados"):
1. Abre Seal → **Ajustes** → **Descargar** (en inglés: Settings → Download).
2. Entra a **Comandos personalizados** (Custom command) y actívalo.
3. Entra a **Modelo de comando** (Command template) → **Nueva plantilla**. Ponle de nombre `Videos por red` y pega exactamente estas 4 líneas:

```
-f "bv*+ba/b"
--merge-output-format mp4
--replace-in-metadata extractor_key "\ATwitter\Z" "X"
-o "Videos %(extractor_key)s/%(title).80B [%(id)s].%(ext)s"
```

4. Guárdala y elígela como plantilla en uso (**Selección de plantillas**).
5. En **Directorio de comandos personalizado** (Custom command directory) elige la carpeta **Download** (Descargas) del celular.

Así cada video queda en `Download/Videos X` o `Download/Videos TikTok`; Seal crea la carpeta la primera vez. Si bajas de otro sitio, crea su propia carpeta (por ejemplo `Videos Youtube`).

Si prefieres no usar plantilla: en **Ajustes → Descargar → Directorios de descargas** activa **Guardar en subdirectorio → Sitio web**; las carpetas se llamarán `Twitter` y `TikTok`.

**Usar:**
1. En X o TikTok toca **Compartir** en el post.
2. Elige **Seal** en la lista (si no aparece, toca "Copiar enlace", abre Seal y pégalo).
3. Toca **Descargar**. El video queda en `Download/Videos X` o `Download/Videos TikTok`.

Si un video no baja: actualiza yt-dlp desde los Ajustes de Seal y prueba otra vez. Los posts privados o que piden iniciar sesión no bajan sin cuenta.

## 3. Windows: `descargar.bat` (doble clic)
**Instalar (una vez):** abre "Terminal" (o "Símbolo del sistema") y escribe:

```
winget install yt-dlp.yt-dlp
```

Eso instala yt-dlp y ffmpeg (para la mejor calidad con audio). Si no tienes winget, baja `yt-dlp.exe` solo de https://github.com/yt-dlp/yt-dlp/releases/latest y ponlo en la misma carpeta que `descargar.bat`.

**Usar:**
1. Doble clic en `descargar.bat`.
2. Pega el enlace de X o TikTok (clic derecho pega) y Enter.
3. El video queda en **Descargas\\Videos X** o **Descargas\\Videos TikTok** (se crean solas). Puedes pegar otro enlace; Enter vacío para salir.

Si falla: `winget upgrade yt-dlp.yt-dlp` y vuelve a probar.

**Por qué es seguro:** el enlace que pegas nunca se ejecuta como comando (solo acepta enlaces `https://` sin comillas), yt-dlp corre sin archivos de configuración ajenos y solo guarda dentro de tu carpeta Descargas.

## Después
Sube el video a Claude y pídele que lo vea: la skill ver-video lo pasa a texto y mira solo las escenas que cambian.
