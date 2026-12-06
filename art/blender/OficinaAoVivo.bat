@echo off
rem Abre o Blender na "oficina ao vivo": fica esperando e monta, na sua frente, cada peca
rem que o Claude mandar (arquivos .txt em oficina\fila). Pode deixar aberto o tempo todo.
cd /d "%~dp0"
start "" "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" MODELO-BASE.blend --python oficina\oficina.py -- aovivo foto
