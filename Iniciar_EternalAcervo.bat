@echo off
setlocal
chcp 65001 >nul
title EternalAcervo
cd /d "%~dp0"

rem  Dois cliques abre o EternalAcervo (o Acervo como programa do computador).
rem  Na primeira vez instala o pywebview (a janela do app). Esta janela preta fecha sozinha.
rem  Não precisa do PySide6: um PySide6 quebrado não atrapalha o EternalAcervo (e ele não mexe no PySide6).

for %%F in (EternalAcervo_gui.py EternalAcervo_idioma.py EternalAcervo_en.py EternalAcervo_core.py EternalAcervo_servidor.py web\index.html ponte\ponte.js) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo: %%F
  echo  Missing file: %%F
  echo  %~dp0
  echo  Coloque todos os arquivos do EternalAcervo na mesma pasta.
  echo  Put all EternalAcervo files in the same folder.
  echo.
  pause
  exit /b 1
)

call :procurar
if defined PY goto :run

call :python
if not defined PYB (
  echo.
  echo  Python 3 nao encontrado. Instale em python.org marcando "Add python.exe to PATH"
  echo  e rode este arquivo de novo.
  echo  Python 3 not found. Install it from python.org with "Add python.exe to PATH" checked and run this file again.
  echo.
  pause
  exit /b 1
)

echo.
echo  Instalando o pywebview (a janela do app) - so na primeira vez...
echo  Installing pywebview, the app window - first time only...
echo.
rem  sem --upgrade: instala so o que falta e nao troca a versao de mais nada
%PYB% -m pip install -r requirements.txt
call :procurar
if defined PY goto :run

echo.
echo  Nao consegui instalar o pywebview. O EternalAcervo vai abrir no Edge, numa janela de app.
echo  (Para tentar de novo depois:  %PYB% -m pip install pywebview)
echo  Could not install pywebview. The app will open in Edge, in an app window.
echo.
timeout /t 6 >nul
start "" %PYB% EternalAcervo_gui.py --navegador
exit /b 0

:run
rem  pythonw abre sem deixar esta janela preta aberta
if "%PY%"=="python" (
  where pythonw >nul 2>&1 && (start "" pythonw EternalAcervo_gui.py %* & exit /b 0)
)
if "%PY%"=="py -3" (
  where pyw >nul 2>&1 && (start "" pyw -3 EternalAcervo_gui.py %* & exit /b 0)
)
%PY% EternalAcervo_gui.py %*
if errorlevel 1 pause
exit /b

:procurar
set "PY="
python -c "import webview" >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY exit /b 0
py -3 -c "import webview" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
exit /b 0

:python
set "PYB="
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PYB=python"
if defined PYB exit /b 0
py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 set "PYB=py -3"
exit /b 0
