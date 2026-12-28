@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion
title Descargar video de X o TikTok
rem ---------------------------------------------------------------------
rem  descargar.bat - doble clic, pega el enlace y el video queda en
rem  Descargas\Videos X  o  Descargas\Videos TikTok.
rem  Usa yt-dlp.exe (oficial) y ffmpeg si esta instalado.
rem  Seguridad: el enlace pegado nunca se ejecuta como comando; solo se
rem  acepta https:// sin comillas, y yt-dlp corre sin archivos de config.
rem ---------------------------------------------------------------------

rem 1. Buscar yt-dlp.exe: junto a este archivo o instalado en el sistema
set "YTDLP="
if exist "%~dp0yt-dlp.exe" set "YTDLP=%~dp0yt-dlp.exe"
if not defined YTDLP for /f "delims=" %%P in ('where yt-dlp.exe 2^>nul') do if not defined YTDLP set "YTDLP=%%P"
if not defined YTDLP (
  echo.
  echo  Falta yt-dlp. Instalalo de una de estas dos formas oficiales:
  echo.
  echo   A^) Recomendada: abre "Terminal" o "Simbolo del sistema" y escribe:
  echo        winget install yt-dlp.yt-dlp
  echo      ^(instala yt-dlp y tambien ffmpeg, para la mejor calidad^)
  echo.
  echo   B^) Baja yt-dlp.exe SOLO de su pagina oficial:
  echo        https://github.com/yt-dlp/yt-dlp/releases/latest
  echo      y ponlo en la misma carpeta que este archivo.
  echo.
  pause
  exit /b 1
)

rem 2. ffmpeg: une el mejor video con el mejor audio. Sin el, baja el mejor archivo que ya trae audio.
set "FORMATO=-f bv*+ba/b --merge-output-format mp4"
where ffmpeg.exe >nul 2>nul || if not exist "%~dp0ffmpeg.exe" (
  set "FORMATO=-f b[ext=mp4]/b"
  echo  Aviso: no encontre ffmpeg. Igual bajo el video con audio, pero quizas no en la maxima calidad.
  echo  Para la maxima calidad: winget install yt-dlp.FFmpeg
  echo.
)

rem 3. Carpeta Descargas real del usuario (aunque este en OneDrive u otro disco)
set "DESTINO="
for /f "usebackq delims=" %%D in (`powershell -NoProfile -Command "(New-Object -ComObject Shell.Application).NameSpace('shell:Downloads').Self.Path" 2^>nul`) do set "DESTINO=%%D"
if not defined DESTINO set "DESTINO=%USERPROFILE%\Downloads"

:pedir
echo.
set "URL="
set /p "URL= Pega el enlace de X o TikTok (Enter vacio para salir): "
if not defined URL goto fin
set "SINCOMILLAS=!URL:"=!"
if not "!SINCOMILLAS!"=="!URL!" (
  echo  Ese enlace trae comillas: no lo uso. Copia el enlace otra vez desde Compartir.
  goto pedir
)
if /i not "!URL:~0,8!"=="https://" (
  echo  Tiene que empezar con https://  ^(copialo desde Compartir - Copiar enlace^)
  goto pedir
)

echo.
echo  Bajando a: !DESTINO!\Videos X  o  Videos TikTok
rem Carpeta por red dentro de Descargas: "Videos X" y "Videos TikTok" (X se llama Twitter en yt-dlp)
"!YTDLP!" --ignore-config --no-playlist !FORMATO! --windows-filenames --trim-filenames 150 ^
  --replace-in-metadata extractor_key "\ATwitter\Z" "X" ^
  -P "!DESTINO!" -o "Videos %%(extractor_key)s/%%(uploader,uploader_id|video)s - %%(title).80B [%%(id)s].%%(ext)s" -- "!URL!"
if errorlevel 1 (
  echo.
  echo  No se pudo bajar. Prueba:
  echo   - Que el enlace abra en el navegador sin iniciar sesion ^(posts publicos^).
  echo   - Actualizar yt-dlp:  winget upgrade yt-dlp.yt-dlp   o   "!YTDLP!" -U
  echo   - En X, el atajo sin instalar nada: cambia x.com por d.fxtwitter.com en el enlace.
) else (
  echo.
  echo  Listo. El video esta en !DESTINO!, carpeta "Videos X" o "Videos TikTok".
)
goto pedir

:fin
endlocal
exit /b 0
