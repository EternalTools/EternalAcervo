"""
EternalAcervo_gui.py - abre o Acervo numa janela própria, como programa da família EternalTools.

A janela é o navegador embutido do próprio Windows (WebView2, o motor do Edge), aberto pelo pywebview — o mesmo
jeito do Ambário. Se o pywebview não estiver instalado, abre no Edge (ou no Chrome) em "modo app", numa janela
sem barra de endereço. Nos dois casos os dados ficam na pasta do acervo (Documentos\\Acervo), não no navegador.

    python EternalAcervo_gui.py                 abre o app
    python EternalAcervo_gui.py --navegador     abre no Edge/Chrome em modo app (sem o pywebview)
    python EternalAcervo_gui.py --autoteste     confere tudo sem abrir janela (escreve um relatório)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import webbrowser
from pathlib import Path

import EternalAcervo_core as core
import EternalAcervo_servidor as srv
from EternalAcervo_idioma import _t

TITULO = "EternalAcervo"


def icone_ico() -> Path | None:
    for p in (core.AQUI / "EternalAcervo.ico", Path(sys.executable).with_name("EternalAcervo.ico")):
        if p.is_file():
            return p
    return None


def preparar_windows() -> None:
    if not core.WIN:
        return
    try:
        import ctypes
        # o EternalAcervo com o próprio ícone na barra de tarefas (e não agrupado com o Python)
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Moguel0818.EternalAcervo")
    except Exception:
        pass


def avisar(msg: str, titulo: str = TITULO) -> None:
    """Caixa de mensagem do Windows (o app roda sem a janela preta, então print não aparece)."""
    if core.WIN:
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, msg, titulo, 0x40)
            return
        except Exception:
            pass
    print(msg)


def tema_escuro_do_windows() -> bool:
    if not core.WIN:
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except Exception:
        return False


# ==============================================================================================
# janela do pywebview
# ==============================================================================================

class Janela:
    """Os ganchos que o servidor usa: escolher arquivo/pasta, "Salvar como", trazer a janela para a frente."""

    def __init__(self):
        self.w = None

    @staticmethod
    def _um(r):
        if not r:
            return None
        if isinstance(r, (list, tuple)):
            r = r[0] if r else None
        return str(r) if r else None

    def escolher(self, tipo: str, titulo: str):
        import webview
        fd = getattr(webview, "FileDialog", None)
        if tipo == "pasta":
            return self._um(self.w.create_file_dialog(fd.FOLDER if fd else webview.FOLDER_DIALOG))
        tipos = (_t("Vídeos (*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob)"), _t("Todos os arquivos (*.*)"))
        return self._um(self.w.create_file_dialog(fd.OPEN if fd else webview.OPEN_DIALOG, allow_multiple=False, file_types=tipos))

    def salvar(self, nome: str, pasta: str):
        import webview
        fd = getattr(webview, "FileDialog", None)
        return self._um(self.w.create_file_dialog(fd.SAVE if fd else webview.SAVE_DIALOG, directory=pasta, save_filename=nome))

    def mostrar(self):
        try:
            self.w.restore()
            self.w.show()
            self.w.on_top = True
            time.sleep(0.15)
            self.w.on_top = False
        except Exception:
            pass


def abrir_janela(app: srv.App, url: str, cfg: core.Config) -> None:
    import webview

    gancho = Janela()
    app.janela = gancho
    larg, alt = 1180, 860
    try:
        larg, alt = [int(x) for x in cfg.get("x_janela", [larg, alt])][:2]
    except (TypeError, ValueError):
        pass
    fundo = "#141C23" if tema_escuro_do_windows() else "#EDF0F2"
    w = webview.create_window(TITULO, url, width=max(420, larg), height=max(560, alt), min_size=(420, 560),
                              background_color=fundo, text_select=True,
                              fullscreen=tela_cheia_ligada())
    gancho.w = w
    # tela cheia: F11 volta para a janela (a página destes apps não tinha esse atalho)
    def alternar_tela_cheia():
        w.toggle_fullscreen()
    try:
        w.expose(alternar_tela_cheia)
    except Exception:
        pass

    def f11_na_pagina():
        try:
            w.evaluate_js("document.addEventListener('keydown',function(e){if(e.key==='F11'){e.preventDefault();"
                          "if(window.pywebview&&window.pywebview.api&&window.pywebview.api.alternar_tela_cheia)"
                          "window.pywebview.api.alternar_tela_cheia();}})")
        except Exception:
            pass
    w.events.loaded += f11_na_pagina

    def ao_mostrar():
        ico = icone_ico()
        if not (core.WIN and ico and not getattr(sys, "frozen", False)):
            return
        try:   # rodando pelo pythonw: troca o ícone do Python pelo do EternalAcervo
            from System import Action  # type: ignore
            from System.Drawing import Icon  # type: ignore
            form = w.native
            form.Invoke(Action(lambda: setattr(form, "Icon", Icon(str(ico)))))
        except Exception:
            pass

    def ao_fechar():
        try:
            cfg.set(x_janela=[int(w.width), int(w.height)])
        except Exception:
            pass

    try:
        w.events.shown += ao_mostrar
    except Exception:
        pass
    w.events.closing += ao_fechar
    try:
        # links do Discogs, TMDb, Wayback etc. (target=_blank) abrem no navegador de sempre
        webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
        webview.settings["ALLOW_DOWNLOADS"] = True
    except Exception:
        pass
    # tokens, chaves e preferências da tela (localStorage) ficam guardados aqui, entre uma abertura e outra
    armazenamento = core.PASTA_CONFIG / "janela"
    armazenamento.mkdir(parents=True, exist_ok=True)
    kw = {"private_mode": False, "storage_path": str(armazenamento)}
    if core.WIN:
        kw["gui"] = "edgechromium"
    webview.start(**kw)


# ==============================================================================================
# plano B: Edge/Chrome em modo app
# ==============================================================================================

def achar_navegador() -> str | None:
    cands = []
    if core.WIN:
        for raiz in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
            if raiz:
                cands.append(Path(raiz) / "Microsoft" / "Edge" / "Application" / "msedge.exe")
                cands.append(Path(raiz) / "Google" / "Chrome" / "Application" / "chrome.exe")
    for nome in ("msedge", "microsoft-edge", "google-chrome", "chrome", "chromium"):
        w = shutil.which(nome)
        if w:
            cands.append(Path(w))
    return next((str(c) for c in cands if c and Path(c).is_file()), None)


def abrir_no_navegador(app: srv.App, url: str) -> None:
    app.modo = "navegador"
    nav = achar_navegador()
    if nav:
        perfil = core.PASTA_CONFIG / "navegador"
        perfil.mkdir(parents=True, exist_ok=True)
        subprocess.Popen([nav, "--app=" + url, "--user-data-dir=" + str(perfil), "--no-first-run",
                          "--no-default-browser-check", "--window-size=1180,860"] + (["--start-fullscreen"] if tela_cheia_ligada() else []), creationflags=core.SEM_JANELA)
    else:
        webbrowser.open(url)
    # a página manda um sinal a cada 10 s; sem sinal por 45 s (janela fechada), o programa desliga
    inicio = time.time()
    while True:
        time.sleep(2)
        if app.teve_ping:
            if time.time() - app.ultimo_ping > 45:
                break
        elif time.time() - inicio > 180:
            break


# ==============================================================================================
# autoteste (o Gerar_EXE.bat confere o programa gerado com ele)
# ==============================================================================================

def autoteste(saida: str | None) -> int:
    linhas, falhas = [f"{core.NOME_APP} {core.VERSAO} - autoteste"], 0

    def ok(cond, txt, grave=True):
        nonlocal falhas
        linhas.append(("OK     " if cond else ("FALHOU " if grave else "AVISO  ")) + txt)
        if not cond and grave:
            falhas += 1
        return cond

    ok((core.WEB / "index.html").is_file(), "interface (web/index.html, o mesmo do site)")
    ok((core.PONTE / "ponte.js").is_file(), "ponte com o programa (ponte/ponte.js)")
    try:
        import webview  # noqa: F401
        ok(True, "pywebview (janela própria) " + getattr(webview, "__version__", ""))
    except Exception as e:
        ok(False, "pywebview não abre (" + str(e) + "): o programa abre no Edge em modo app", grave=False)
    ffprobe = core.achar_programa("ffprobe")
    ffmpeg = core.achar_programa("ffmpeg")
    ok(bool(ffprobe), "FFprobe (para ler MKV na ficha do remux): " + (ffprobe or _t("não encontrado")), grave=False)
    tmp = Path(tempfile.mkdtemp(prefix="eternalacervo_teste_"))
    servidor = None
    try:
        cfg = core.Config(tmp / "config.json")
        bib = core.Biblioteca(tmp / "Acervo")
        bib.preparar()
        porta = next(p for p in range(47290, 47299) if srv.porta_livre(p))
        app = srv.App(cfg, bib, porta, "teste")
        servidor = srv.Servidor(app)
        servidor.iniciar()
        base = f"http://127.0.0.1:{porta}"

        def get(c):
            with urllib.request.urlopen(base + c, timeout=30) as r:
                return r.status, r.read()

        def post(c, corpo):
            req = urllib.request.Request(base + c, data=json.dumps(corpo).encode("utf-8"),
                                         headers={"Content-Type": "application/json", "X-Eternal": "1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        st, b = get("/")
        ok(st == 200 and b"eternal/ponte.js" in b and b"Acervo" in b, "servidor: a interface abre com a ponte")
        st, b = get("/eternal/ponte.js")
        ok(st == 200 and b"window.ETERNAL" in b, "servidor: ponte")
        ok(srv.ping(porta) is not None, "servidor: responde como EternalAcervo")
        item = {"id": "11111111-2222-3333-4444-555555555555", "title": "Autoteste", "artist": "EternalAcervo",
                "createdAt": core.agora_iso(), "updatedAt": core.agora_iso()}
        ok(post("/api/db/items/gravar", {"obj": item}).get("ok"), "gravar uma ficha")
        lista = json.loads(get("/api/db/items")[1])["lista"]
        ok(len(lista) == 1 and lista[0]["title"] == "Autoteste", "ler as fichas de volta")
        arq = bib.backup_do_dia(forcar=True)
        ok(bool(arq and arq.is_file() and json.loads(arq.read_text(encoding="utf-8"))["count"] == 1),
           "backup automático no formato do site")
        ok(post("/api/db/items/apagar", {"id": item["id"]}).get("apagado") and not json.loads(get("/api/db/items")[1])["lista"]
           and any(bib.lixeira.rglob("*.json")), "excluir manda para a lixeira")
        if ffprobe and ffmpeg:
            mkv = tmp / "Filme (1986) [teste].mkv"
            r = core.rodar([ffmpeg, "-hide_banner", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=24:duration=2",
                            "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-f", "lavfi", "-i", "sine=frequency=660:duration=2",
                            "-map", "0:v", "-map", "1:a", "-map", "2:a", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-c:a:0", "flac", "-c:a:1", "ac3", "-metadata:s:a:0", "language=eng", "-metadata:s:a:1", "language=por",
                            "-metadata:s:a:1", "title=Dublagem clássica", str(mkv)], timeout=120)
            if ok(r.returncode == 0 and mkv.is_file(), "FFmpeg gera um MKV de teste"):
                f = post("/api/ler-mkv", {"caminho": str(mkv)})
                fi = f.get("ficha") or {}
                ok(f.get("ok") and [a["lang"] for a in fi.get("audio", [])] == ["en", "pt-BR"]
                   and fi["audio"][1]["label"] == "Dublagem clássica" and fi.get("video", "").startswith("AVC"),
                   "ler o MKV: " + str(fi.get("video")) + " / " + ", ".join(a["codec"] for a in fi.get("audio", [])))
    except Exception as e:
        ok(False, "erro no teste: " + repr(e))
    finally:
        if servidor:
            servidor.parar()
        shutil.rmtree(tmp, ignore_errors=True)
    linhas.append("RESULTADO: " + ("tudo certo" if not falhas else f"{falhas} falha(s)"))
    texto = "\n".join(linhas)
    if saida:
        Path(saida).write_text(texto + "\n", encoding="utf-8")
    else:
        print(texto)
    return 1 if falhas else 0


# ==============================================================================================
# começo
# ==============================================================================================


def tela_cheia_ligada() -> bool:
    r"""Os apps EternalTools abrem em tela cheia (sem a barra de título e por cima da barra de tarefas).
    Para abrir em janela: %USERPROFILE%\.eternaltools\tela.json com {"tela_cheia": false}."""
    try:
        cfg = json.loads((Path.home() / ".eternaltools" / "tela.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    return not (isinstance(cfg, dict) and cfg.get("tela_cheia") is False)


def main() -> int:
    ap = argparse.ArgumentParser(description=_t("EternalAcervo - o Acervo como programa"))
    ap.add_argument("--navegador", action="store_true", help="abrir no Edge/Chrome em modo app")
    ap.add_argument("--porta", type=int, default=0)
    ap.add_argument("--autoteste", nargs="?", const="", default=None)
    args, _ = ap.parse_known_args()
    if args.autoteste is not None:
        return autoteste(args.autoteste or None)

    preparar_windows()
    cfg = core.Config()
    porta = args.porta or cfg.porta
    # já está aberto? só traz a janela para a frente
    if srv.ping(porta):
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{porta}/api/mostrar", data=b"{}",
                                         headers={"Content-Type": "application/json", "X-Eternal": "1"})
            urllib.request.urlopen(req, timeout=3).read()
        except Exception:
            pass
        return 0
    if not srv.porta_livre(porta):
        porta = next((p for p in range(porta + 1, porta + 20) if srv.porta_livre(p)), 0)
        if not porta:
            avisar(_t("Não achei uma porta livre para o EternalAcervo neste computador."))
            return 1

    bib = core.Biblioteca(cfg.biblioteca)
    try:
        bib.preparar()
    except OSError as e:
        avisar(_t("Não deu para criar a pasta do acervo em\n") + str(bib.raiz) + "\n\n" + str(e))
        return 1
    if not str(cfg.get("biblioteca") or "").strip():
        cfg.set(biblioteca=str(bib.raiz))

    app = srv.App(cfg, bib, porta)
    servidor = srv.Servidor(app)
    servidor.iniciar()
    app.iniciar_backup_automatico()
    url = f"http://127.0.0.1:{porta}/"
    try:
        usou_janela = False
        if not args.navegador:
            try:
                import webview  # noqa: F401
                usou_janela = True
            except Exception:
                usou_janela = False
        if usou_janela:
            try:
                abrir_janela(app, url, cfg)
            except Exception as e:
                # WebView2 ausente ou pywebview com problema: segue no navegador
                app.janela = None
                avisar(_t("A janela própria do EternalAcervo não abriu (") + str(e) + _t(").\nVou abrir no Edge, em modo app."))
                abrir_no_navegador(app, url)
        else:
            abrir_no_navegador(app, url)
    finally:
        servidor.parar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
