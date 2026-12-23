@echo off
chcp 65001 >nul
rem Abre a Fase 1 ja na hora do chefao (Ze Espora), com o console visivel e um log,
rem para reproduzir o travamento do salto para a Fase 2.
cd /d "%~dp0"
set U=%APPDATA%\Godot\app_userdata\Tropeiros de Aço
copy /y "%~dp0treino\chefe_fase1.cfg" "%U%\treino.cfg" >nul
for /r "%LOCALAPPDATA%\Microsoft\WinGet\Packages" %%C in (Godot_v4*_win64_console.exe) do (
  "%%C" --path "%~dp0." --verbose -- --treino --fase=1 > "%~dp0treino\ultimo-log.txt" 2>&1
  echo.
  echo O jogo fechou. Log em treino\ultimo-log.txt  (codigo %ERRORLEVEL%)
  pause
  goto :eof
)
echo Godot 4 nao encontrado.
pause
