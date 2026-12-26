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

**Usar:**
1. En X o TikTok toca **Compartir** en el post.
2. Elige **Seal** en la lista (si no aparece, toca "Copiar enlace", abre Seal y pégalo).
3. Toca **Descargar**. El video queda en la carpeta de descargas del celular (normalmente `Download/Seal`).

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
3. El video queda en tu carpeta **Descargas**. Puedes pegar otro enlace; Enter vacío para salir.

Si falla: `winget upgrade yt-dlp.yt-dlp` y vuelve a probar.

**Por qué es seguro:** el enlace que pegas nunca se ejecuta como comando (solo acepta enlaces `https://` sin comillas), yt-dlp corre sin archivos de configuración ajenos y solo guarda en tu carpeta Descargas.

## Después
Sube el video a Claude y pídele que lo vea: la skill ver-video lo pasa a texto y mira solo las escenas que cambian.
