# -*- mode: python ; coding: utf-8 -*-
# SPDX-License-Identifier: MIT
# EternalAcervo.spec - receita do PyInstaller para gerar o EternalAcervo como programa (sem precisar de Python).
#
#   pyinstaller EternalAcervo.spec --noconfirm --clean     ->  dist\EternalAcervo\EternalAcervo.exe
#
# No Windows basta dar dois cliques em Gerar_EXE.bat. Vão junto: a interface (web, o mesmo index.html do site),
# a ponte com o programa e a janela do pywebview (WebView2 + pythonnet). As outras janelas do pywebview
# (Qt, GTK, CEF) ficam de fora. Os dados NÃO vão no .exe: ficam em Documentos\Acervo.
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

ICONE = "EternalAcervo.ico" if sys.platform == "win32" else None
FORA = ("webview.platforms.qt", "webview.platforms.gtk", "webview.platforms.cef", "webview.platforms.cocoa",
        "webview.platforms.android", "webview.platforms.mshtml")

datas = [("web", "web"), ("ponte", "ponte"), ("EternalAcervo.ico", "."), ("icone.png", "."),
         ("LICENSE", "."), ("README.pt-BR.md", "."), ("CHANGELOG.md", ".")]
binaries = []
hiddenimports = ["EternalAcervo_idioma", "EternalAcervo_en", "EternalAcervo_core", "EternalAcervo_servidor"]
for pacote in ("webview", "clr_loader", "pythonnet", "clr", "proxy_tools", "bottle"):
    try:
        datas += collect_data_files(pacote)
        binaries += collect_dynamic_libs(pacote)
        hiddenimports += collect_submodules(pacote, filter=lambda n: not n.startswith(FORA))
    except Exception:
        pass

a = Analysis(
    ["EternalAcervo_gui.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "numpy", "IPython", "pytest", "PIL",
              "PySide6", "PySide2", "PyQt5", "PyQt6", "qtpy", "gi", "cefpython3"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="EternalAcervo", debug=False, strip=False, upx=False,
          console=False, icon=ICONE)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="EternalAcervo")
