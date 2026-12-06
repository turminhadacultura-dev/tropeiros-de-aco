@echo off
rem Abre o Claude Code nesta pasta e continua o trabalho de onde parou (ver CONTINUAR-AQUI.md).
cd /d "%~dp0"
where claude >nul 2>nul
if errorlevel 1 (
  echo Claude Code nao encontrado neste PC.
  echo Instale com:  winget install Anthropic.ClaudeCode
  echo Ou abra o Claude Code nesta pasta e diga: "Leia CONTINUAR-AQUI.md e continue de onde paramos."
  start "" notepad "CONTINUAR-AQUI.md"
  pause
  exit /b
)
claude "Leia o arquivo CONTINUAR-AQUI.md e continue de onde paramos: me mostre a lista das pecas e vamos comecar a trocar o visual pelos meus desenhos."
