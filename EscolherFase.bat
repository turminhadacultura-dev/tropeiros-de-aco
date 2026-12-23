@echo off
chcp 65001 >nul
rem Abre o jogo direto numa fase, com salvamento de treino (o seu jogo salvo nao e tocado).
cd /d "%~dp0"
tasklist /FI "IMAGENAME eq Godot_v4.7.2-stable_win64.exe" 2>nul | find /i "Godot" >nul
if not errorlevel 1 (
  echo O jogo ja esta aberto em outra janela.
  timeout /t 4 >nul
  goto :eof
)
echo.
echo   TROPEIROS DE ACO - escolher fase
echo   ---------------------------------
echo    1  Caminho de Viamao      (Ze Espora)
echo    2  Caminho dos Trilhos    (Maquinista Caldeira)
echo    3  Caminho de Peabiru     (Guardiao de Pedra)
echo    4  Furnas do Espelho      (Reflexo de Aco)
echo    5  Corredeiras do Iapo    (Balsa de Ferro)
echo    6  Muros de Capao Alto    (Capataz Sombra)
echo    7  Arenitos de Vila Velha (Corvo-de-Aco)
echo    8  Vila Nova de Castro    (Irmaos Gatilho)
echo    9  Geada Negra            (Lobo da Cerracao)
echo   10  Guartela               (Comandante Corvo)
echo    0  Continuar o meu jogo salvo
echo.
set /p F=Numero da fase: 
if "%F%"=="" goto :eof
for /r "%LOCALAPPDATA%\Microsoft\WinGet\Packages" %%C in (Godot_v4*_win64_console.exe) do (
  "%%C" --headless --path "%~dp0." --import >nul 2>&1
  goto :abrir
)
:abrir
for /r "%LOCALAPPDATA%\Microsoft\WinGet\Packages" %%G in (Godot_v4*_win64.exe) do (
  if "%F%"=="0" (
    start "" "%%G" --path "%~dp0."
  ) else (
    del "%APPDATA%\Godot\app_userdata\Tropeiros de Aço\treino.cfg" >nul 2>&1
    start "" "%%G" --path "%~dp0." -- --treino --fase=%F%
  )
  goto :eof
)
echo Godot 4 nao encontrado. Instale com: winget install GodotEngine.GodotEngine
pause
