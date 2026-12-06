@echo off
rem Abre o Blender e monta uma peca do jogo passo a passo, a vista.
rem Uso:  Oficina.bat cenario/placa_trilha     (sem nada: a placa da trilha)
rem       Oficina.bat cenario/toca_barraca cenario/fogueira   (varias pecas, uma depois da outra)
rem As receitas ficam em art\blender\oficina\receitas\<grupo>\<nome>.py
cd /d "%~dp0"
set PECA=%*
if "%PECA%"=="" set PECA=cenario/placa_trilha
rem Usa o Blender mais novo instalado (o ultimo da lista: 5.1, 5.3...).
set BL=
for /d %%B in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%B\blender.exe"
if not defined BL (
  echo Blender nao encontrado. Instale com: winget install BlenderFoundation.Blender
  pause
  goto :eof
)
start "" "%BL%" MODELO-BASE.blend --python oficina\oficina.py -- %PECA%
