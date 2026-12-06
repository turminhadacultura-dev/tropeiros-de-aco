@echo off
rem Gera o EXE do Caminho das Tropas para Windows, para compartilhar e testar.
rem Sai em build\CaminhoDasTropas.exe: um arquivo so, com o jogo inteiro dentro.
rem
rem Use:  GerarEXE.bat            (gera o EXE)
rem       GerarEXE.bat --testar   (gera e ainda abre o EXE numa captura de tela)
rem       GerarEXE.bat --basico   (gera tambem a versao "PC basico", em OpenGL)
rem
rem O EXE normal ja se adapta: se o Windows nao conseguir rodar o Vulkan, o
rem Godot cai no OpenGL 3.3 e o jogo entra no perfil leve sozinho. A versao
rem "basico" e so para conferir esse caminho num PC velho.
rem
rem Na primeira vez ele baixa os "export templates" do Godot (1,3 GB) e sobe depois
rem ele ja esta instalado e o EXE sai em menos de um minuto.
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 goto :sem_python
python gerar_exe.py %*
if errorlevel 1 goto :falhou
echo.
pause
exit /b 0

:sem_python
echo Python nao encontrado. Instale com: winget install Python.Python.3.12
pause
exit /b 1

:falhou
echo.
echo A geracao do EXE falhou. Veja a mensagem acima.
pause
exit /b 1
