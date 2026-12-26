@echo off
setlocal DisableDelayedExpansion
if "%~1"=="" goto ajuda
if not "%~2"=="" goto terminal
if not exist "%~1" goto terminal
python -B -X utf8 "%~dp0bsl5.py" automatico "%~f1"
set "RESULTADO=%errorlevel%"
pause
exit /b %RESULTADO%

:terminal
python -B -X utf8 "%~dp0bsl5.py" %*
exit /b %errorlevel%

:ajuda
echo Arraste um arquivo para BSL5.cmd para compactar ou extrair.
echo Exemplos de uso no terminal
echo   BSL5.cmd compactar entrada.bin arquivo.bsl5
echo   BSL5.cmd compactar --perfil maximo entrada.bin arquivo.bsl5
echo   BSL5.cmd compactar --autossuficiente entrada.bin arquivo.bsl5
echo   BSL5.cmd extrair arquivo.bsl5 restaurado.bin
pause
exit /b 0
