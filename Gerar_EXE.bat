@echo off
setlocal
chcp 65001 >nul
title Gerar o EternalAcervo.exe
cd /d "%~dp0"

rem  Uso:  Gerar_EXE.bat   -> pasta dist\EternalAcervo com o EternalAcervo.exe
rem  O EternalTools abre o EternalAcervo pelo .exe quando ele está em dia com o código.

for %%F in (EternalAcervo_gui.py EternalAcervo_idioma.py EternalAcervo_en.py EternalAcervo_core.py EternalAcervo_servidor.py EternalAcervo.spec EternalAcervo.ico icone.png requirements.txt web\index.html ponte\ponte.js) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo: %%F
  echo  Missing file: %%F
  echo  Coloque todos os arquivos do EternalAcervo na mesma pasta.
  echo  Put all EternalAcervo files in the same folder.
  echo.
  pause
  exit /b 1
)

set "PY="
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
  py -3 -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
  echo.
  echo  Python 3 nao encontrado. Instale em python.org marcando "Add python.exe to PATH".
  echo  Python 3 not found. Install it from python.org with "Add python.exe to PATH" checked.
  echo.
  pause
  exit /b 1
)

echo.
echo  Instalando os componentes (so demora na primeira vez)...
echo  Installing the components, only slow the first time...
rem  So o PyInstaller e atualizado. O resto (pywebview) so e instalado se faltar: nada de --upgrade,
rem  que ja quebrou o PySide6 das outras ferramentas (o EternalAcervo nem usa o PySide6).
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto :erro
%PY% -c "import webview" >nul 2>&1
if errorlevel 1 (
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 goto :erro
)

echo.
echo  Gerando o programa (pode levar alguns minutos)...
echo  Building the program, this may take a few minutes...
%PY% -m PyInstaller EternalAcervo.spec --noconfirm --clean
if errorlevel 1 goto :erro

echo.
echo  Conferindo o programa gerado...
echo  Checking the built program...
start "" /wait dist\EternalAcervo\EternalAcervo.exe --autoteste "%TEMP%\eternalacervo_autoteste.txt"
type "%TEMP%\eternalacervo_autoteste.txt"
echo.
echo  Pronto!  dist\EternalAcervo\EternalAcervo.exe
echo  Done!  dist\EternalAcervo\EternalAcervo.exe
echo  Se a conferencia acima mostrar FALHOU, apague a pasta dist e use o Iniciar_EternalAcervo.bat.
echo  If the check above shows FALHOU, meaning failed, delete the dist folder and use Iniciar_EternalAcervo.bat.
explorer dist\EternalAcervo
echo.
pause
exit /b 0

:erro
echo.
echo  Deu erro. Copie o texto acima para pedir ajuda.
echo  Something went wrong. Copy the text above to ask for help.
echo.
pause
exit /b 1
