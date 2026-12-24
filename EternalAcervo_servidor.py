"""
EternalAcervo_servidor.py - o servidor local (só 127.0.0.1) que a janela do EternalAcervo abre.

Serve a interface (web/, o mesmo index.html do site) com a "ponte" (ponte/ponte.js) injetada no <head>. Com a
ponte presente, o index.html grava os dados por aqui (na pasta do acervo) em vez de no IndexedDB do navegador,
salva arquivos com a janela "Salvar como" do Windows e lê MKV com o FFprobe. No GitHub Pages a ponte não existe
e o site funciona como sempre.

Rotas da API (todas em /api/):
    GET  ping                      quem está nesta porta (para não abrir duas cópias)
    GET  estado                    pasta do acervo, contagens, backups, FFprobe
    GET  db/<gaveta>               todos os registros de items | remuxes | videos | tapes
    POST db/<gaveta>/gravar        {obj}
    POST db/<gaveta>/varios        {lista}
    POST db/<gaveta>/apagar        {id}        (vai para lixeira\\)
    POST salvar-arquivo?nome=...   corpo = bytes do arquivo; abre "Salvar como"
    POST baixar-imagem             {url, nome} baixa a imagem aqui (sem o bloqueio de CORS) e abre "Salvar como"
    POST ler-mkv                   {caminho?}  sem caminho, abre a janela de escolher arquivo
    POST abrir                     {qual: acervo | backups | lixeira | arquivo (+caminho, só os salvos agora)}
    POST mudar-pasta               {}          escolhe a pasta nova (copia o acervo ou passa a usar o que já está lá)
    POST backup-agora              {}
    POST mostrar                   {}          traz a janela para a frente
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import EternalAcervo_core as core
import EternalAcervo_idioma as lingua
from EternalAcervo_idioma import _t

TIPOS = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8", ".webmanifest": "application/manifest+json; charset=utf-8",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".ico": "image/x-icon",
    ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8", ".md": "text/plain; charset=utf-8",
}

PONTE_TAG = '<script src="eternal/ponte.js"></script>'
LIMITE_CORPO = 300 * 1024 * 1024
LIMITE_IMAGEM = 60 * 1024 * 1024


def pagina_com_ponte(html: str) -> str:
    """O index.html do site com a ponte logo no começo do <head> (antes do script do app)."""
    if lingua.atual() == "en":
        html = html.replace('<html lang="pt-BR">', '<html lang="en">', 1)      # a página lê o idioma daqui
    m = re.search(r"<head[^>]*>", html, flags=re.IGNORECASE)
    if not m:
        return PONTE_TAG + html
    return html[:m.end()] + "\n" + PONTE_TAG + html[m.end():]


# ==============================================================================================
# janelas de escolher/salvar (quando a janela do app não está disponível: PowerShell)
# ==============================================================================================

FILTROS = {
    "videos": "Vídeos (*.mkv; *.mp4; *.m2ts...)|*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob|Todos os arquivos (*.*)|*.*",
}


def _powershell(script: str) -> list | None:
    if not core.WIN:
        return None
    cod = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-EncodedCommand", cod],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=core.SEM_JANELA, timeout=3600)
    except (OSError, subprocess.TimeoutExpired):
        return None
    linhas = [x.strip() for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip()]
    return linhas or None


def _ps_txt(s: str) -> str:
    return str(s or "").replace("'", "''")


def escolher_powershell(tipo: str, titulo: str) -> str | None:
    base = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; Add-Type -AssemblyName System.Windows.Forms; "
            "$f = New-Object System.Windows.Forms.Form -Property @{TopMost = $true; ShowInTaskbar = $false}; ")
    if tipo == "pasta":
        corpo = ("$d = New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description = '" + _ps_txt(titulo) + "'; "
                 "$d.ShowNewFolderButton = $true; if ($d.ShowDialog($f) -eq 'OK') { [Console]::Out.WriteLine($d.SelectedPath) }")
    else:
        corpo = ("$d = New-Object System.Windows.Forms.OpenFileDialog; $d.Title = '" + _ps_txt(titulo) + "'; "
                 "$d.Filter = '" + _t(FILTROS["videos"]) + "'; "
                 "if ($d.ShowDialog($f) -eq 'OK') { [Console]::Out.WriteLine($d.FileName) }")
    r = _powershell(base + corpo)
    return r[0] if r else None


def salvar_powershell(nome: str, pasta: str) -> str | None:
    ext = Path(nome).suffix.lstrip(".") or "*"
    script = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; Add-Type -AssemblyName System.Windows.Forms; "
              "$f = New-Object System.Windows.Forms.Form -Property @{TopMost = $true; ShowInTaskbar = $false}; "
              "$d = New-Object System.Windows.Forms.SaveFileDialog; $d.FileName = '" + _ps_txt(nome) + "'; "
              "$d.InitialDirectory = '" + _ps_txt(pasta) + "'; $d.Filter = '" + ext.upper() + "|*." + ext + _t("|Todos os arquivos (*.*)|*.*'; "
              "$d.OverwritePrompt = $true; if ($d.ShowDialog($f) -eq 'OK') { [Console]::Out.WriteLine($d.FileName) }"))
    r = _powershell(script)
    return r[0] if r else None


def mostrar_no_explorer(p: Path, selecionar: bool = True) -> None:
    p = Path(p)
    if core.WIN:
        if selecionar and p.is_file():
            subprocess.Popen(["explorer", "/select,", str(p)], creationflags=core.SEM_JANELA)
        else:
            os.startfile(str(p if p.is_dir() else p.parent))   # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", str(p)] if p.is_file() else ["open", str(p)])
    else:
        try:
            subprocess.Popen(["xdg-open", str(p if p.is_dir() else p.parent)])
        except OSError:
            pass


def pasta_downloads() -> Path:
    for nome in ("Downloads", "Transferências"):
        p = Path.home() / nome
        if p.is_dir():
            return p
    return Path.home()


# ==============================================================================================
# o app (estado compartilhado entre os pedidos)
# ==============================================================================================

class App:
    def __init__(self, cfg: core.Config, bib: core.Biblioteca, porta: int, modo: str = "janela"):
        self.cfg = cfg
        self.bib = bib
        self.porta = porta
        self.modo = modo
        self.janela = None            # ganchos da janela (EternalAcervo_gui.Janela) ou None
        self.ultimo_ping = time.time()
        self.teve_ping = False
        self.parar = threading.Event()
        self.trava_dialogo = threading.Lock()
        self.salvos: set = set()      # arquivos salvos nesta sessão (o "Mostrar na pasta" só abre estes)

    @property
    def ffprobe(self) -> str | None:
        return core.achar_programa("ffprobe", self.cfg.get("ffprobe") or None)

    # ---- janelas
    def escolher(self, tipo: str, titulo: str) -> str | None:
        with self.trava_dialogo:
            if self.janela and hasattr(self.janela, "escolher"):
                try:
                    return self.janela.escolher(tipo, titulo)
                except Exception:
                    pass
            return escolher_powershell(tipo, titulo)

    def onde_salvar(self, nome: str) -> str | None:
        pasta = str(self.cfg.get("x_pasta_salvar") or "")
        if not pasta or not Path(pasta).is_dir():
            pasta = str(pasta_downloads())
        with self.trava_dialogo:
            if self.janela and hasattr(self.janela, "salvar"):
                try:
                    return self.janela.salvar(nome, pasta)
                except Exception:
                    pass
            return salvar_powershell(nome, pasta)

    def salvar_bytes(self, nome: str, dados: bytes) -> dict:
        nome = core.nome_seguro(nome, "arquivo")
        destino = self.onde_salvar(nome)
        if not destino:
            return {"ok": False, "cancelado": True}
        p = Path(destino)
        core.gravar_bytes(p, dados)
        self.salvos.add(str(p))
        try:
            self.cfg.set(x_pasta_salvar=str(p.parent))
        except OSError:
            pass
        return {"ok": True, "caminho": str(p), "nome": p.name}

    # ---- estado
    def estado(self) -> dict:
        return {
            "ok": True, "app": core.ID_APP, "versao": core.VERSAO, "pasta": str(self.bib.raiz),
            "contagem": self.bib.contagem(), "backups": self.bib.lista_backups()[:5],
            "ffprobe": bool(self.ffprobe), "modo": self.modo,
        }

    # ---- backup diário em segundo plano
    def iniciar_backup_automatico(self, intervalo: float = 120.0) -> None:
        def laco():
            while not self.parar.wait(intervalo):
                try:
                    self.bib.backup_do_dia()
                except Exception:
                    pass
        threading.Thread(target=laco, daemon=True, name="backup").start()

    def trocar_biblioteca(self, nova: Path) -> None:
        try:
            self.bib.backup_do_dia()
        except Exception:
            pass
        self.bib = core.Biblioteca(nova)
        self.bib.preparar()
        self.cfg.set(biblioteca=str(nova))


# ==============================================================================================
# os pedidos
# ==============================================================================================

class Pedido(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "EternalAcervo/" + core.VERSAO
    app: App = None   # type: ignore[assignment]

    def log_message(self, *a):
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            pass

    # ---- segurança: só a própria interface (127.0.0.1) mexe no acervo
    def _host_ok(self) -> bool:
        h = (self.headers.get("Host") or "").lower()
        return h in (f"127.0.0.1:{self.app.porta}", f"localhost:{self.app.porta}")

    def _origem_ok(self) -> bool:
        o = self.headers.get("Origin")
        return o is None or o in (f"http://127.0.0.1:{self.app.porta}", f"http://localhost:{self.app.porta}")

    # ---- respostas
    def _cab(self, codigo: int, tipo: str, tamanho: int, extra: dict | None = None):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(tamanho))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def json(self, obj, codigo: int = 200):
        dados = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._cab(codigo, "application/json; charset=utf-8", len(dados), {"Cache-Control": "no-store"})
        if self.command != "HEAD":
            self.wfile.write(dados)

    def erro(self, codigo: int, msg: str, **extra):
        self.json(dict({"ok": False, "erro": msg}, **extra), codigo)

    def bytes_(self, dados: bytes, tipo: str, cache: str = "no-cache"):
        self._cab(200, tipo, len(dados), {"Cache-Control": cache})
        if self.command != "HEAD":
            self.wfile.write(dados)

    def corpo(self) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        if n > LIMITE_CORPO:
            raise ValueError(_t("pedido grande demais"))
        return self.rfile.read(n) if n else b""

    def corpo_json(self) -> dict:
        bruto = self.corpo()
        if not bruto:
            return {}
        d = json.loads(bruto.decode("utf-8"))
        return d if isinstance(d, dict) else {}

    # ---- arquivos da interface
    def servir_web(self, rota: str):
        if rota in ("/", "/index.html"):
            try:
                html = (core.WEB / "index.html").read_text(encoding="utf-8")
            except OSError:
                return self.erro(500, _t("falta web/index.html"))
            return self.bytes_(pagina_com_ponte(html).encode("utf-8"), TIPOS[".html"], "no-store")
        if rota == "/eternal/ponte.js":
            base, rel = core.PONTE, "ponte.js"
        else:
            base, rel = core.WEB, rota.lstrip("/")
        try:
            p = (base / rel).resolve()
            p.relative_to(base.resolve())
        except (ValueError, OSError):
            return self.erro(404, _t("não encontrado"))
        if not p.is_file():
            return self.erro(404, _t("não encontrado"))
        try:
            dados = p.read_bytes()
        except OSError:
            return self.erro(404, _t("não encontrado"))
        self.bytes_(dados, TIPOS.get(p.suffix.lower(), "application/octet-stream"))

    # ---- rotas
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if not self._host_ok():
            return self.erro(403, _t("endereço não permitido"))
        u = urllib.parse.urlparse(self.path)
        rota = urllib.parse.unquote(u.path)
        app = self.app
        try:
            if rota == "/api/ping":
                app.ultimo_ping, app.teve_ping = time.time(), True
                return self.json({"ok": True, "app": core.ID_APP, "versao": core.VERSAO})
            if rota == "/api/estado":
                return self.json(app.estado())
            m = re.fullmatch(r"/api/db/([a-z]+)", rota)
            if m:
                if m[1] not in core.GAVETAS:
                    return self.erro(404, _t("gaveta desconhecida"))
                return self.json({"ok": True, "lista": app.bib.todos(m[1])})
            if rota.startswith("/api/"):
                return self.erro(404, _t("rota desconhecida"))
            return self.servir_web(rota)
        except Exception as e:     # nunca derruba o servidor
            return self.erro(500, str(e))

    def do_POST(self):
        if not self._host_ok() or not self._origem_ok():
            return self.erro(403, _t("pedido de fora do EternalAcervo"))
        if self.headers.get("X-Eternal") != "1":
            return self.erro(403, _t("pedido sem a marca da ponte"))
        u = urllib.parse.urlparse(self.path)
        rota = urllib.parse.unquote(u.path)
        q = {k: v[-1] for k, v in urllib.parse.parse_qs(u.query).items()}
        try:
            if rota == "/api/salvar-arquivo":
                return self.json(self.app.salvar_bytes(q.get("nome") or "arquivo", self.corpo()))
            return self.api_post(rota[5:] if rota.startswith("/api/") else "", self.corpo_json())
        except ValueError as e:
            return self.erro(400, str(e))
        except Exception as e:
            return self.erro(500, str(e))

    def api_post(self, nome: str, d: dict):
        app = self.app
        m = re.fullmatch(r"db/([a-z]+)/(gravar|varios|apagar)", nome)
        if m:
            gaveta, acao = m[1], m[2]
            if gaveta not in core.GAVETAS:
                return self.erro(404, _t("gaveta desconhecida"))
            if acao == "gravar":
                app.bib.gravar(gaveta, d.get("obj"))
                return self.json({"ok": True})
            if acao == "varios":
                return self.json({"ok": True, "n": app.bib.gravar_varios(gaveta, d.get("lista"))})
            return self.json({"ok": True, "apagado": app.bib.apagar(gaveta, str(d.get("id") or ""))})

        if nome == "idioma":
            # a página recarrega em seguida; com ok=False o idioma vale só até o programa fechar
            codigo = str(d.get("idioma") or "")
            if codigo not in lingua.CODIGOS:
                return self.erro(400, _t("idioma desconhecido"))
            return self.json({"ok": True, "guardado": lingua.definir(codigo)})

        if nome == "mostrar":
            if app.janela and hasattr(app.janela, "mostrar"):
                app.janela.mostrar()
            return self.json({"ok": True})

        if nome == "ler-mkv":
            caminho = str(d.get("caminho") or "").strip()
            if not caminho:
                caminho = app.escolher("videos", _t("Escolha o MKV do remux")) or ""
                if not caminho:
                    return self.json({"ok": False, "cancelado": True})
            try:
                return self.json({"ok": True, "ficha": core.ler_mkv(app.ffprobe, Path(caminho))})
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
                return self.json({"ok": False, "erro": str(e)})

        if nome == "baixar-imagem":
            return self.json(self.baixar_imagem(str(d.get("url") or ""), str(d.get("nome") or "capa")))

        if nome == "abrir":
            qual = str(d.get("qual") or "acervo")
            if qual == "arquivo":
                caminho = str(d.get("caminho") or "")
                if caminho not in app.salvos or not Path(caminho).is_file():
                    return self.erro(400, _t("arquivo desconhecido"))
                mostrar_no_explorer(Path(caminho), selecionar=True)
                return self.json({"ok": True})
            alvo = {"acervo": app.bib.raiz, "backups": app.bib.backups, "lixeira": app.bib.lixeira}.get(qual)
            if alvo is None:
                return self.erro(400, _t("o que abrir?"))
            Path(alvo).mkdir(parents=True, exist_ok=True)
            mostrar_no_explorer(Path(alvo), selecionar=False)
            return self.json({"ok": True})

        if nome == "backup-agora":
            p = app.bib.backup_do_dia(forcar=True)
            return self.json({"ok": True, "arquivo": str(p) if p else ""})

        if nome == "mudar-pasta":
            escolhida = app.escolher("pasta", _t("Escolha a pasta para o acervo"))
            if not escolhida:
                return self.json({"ok": False, "cancelado": True})
            nova = Path(escolhida)
            if nova.name.lower() != "acervo" and not (nova / "dados").is_dir():
                nova = nova / "Acervo"
            if nova.resolve() == app.bib.raiz.resolve():
                return self.json({"ok": False, "erro": _t("Essa já é a pasta do acervo.")})
            if (nova / "dados").is_dir():
                app.trocar_biblioteca(nova)
                return self.json({"ok": True, "pasta": str(nova), "como": "usar"})
            try:
                app.bib.backup_do_dia(forcar=True)
            except Exception:
                pass
            contagem = app.bib.copiar_para(nova)
            antiga = str(app.bib.raiz)
            app.trocar_biblioteca(nova)
            return self.json({"ok": True, "pasta": str(nova), "como": "copiar", "antiga": antiga, "contagem": contagem})

        return self.erro(404, _t("rota desconhecida"))

    def baixar_imagem(self, url: str, nome: str) -> dict:
        if not re.match(r"^https://[^\s\"'<>]+$", url) or len(url) > 2000:
            return {"ok": False, "erro": _t("Link de imagem inválido.")}
        req = urllib.request.Request(url, headers={"User-Agent": f"EternalAcervo/{core.VERSAO} (+https://github.com/Moguel0818)"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                tipo = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                dados = r.read(LIMITE_IMAGEM + 1)
        except Exception as e:
            return {"ok": False, "erro": _t("Não consegui baixar a imagem (") + str(e) + ")."}
        if len(dados) > LIMITE_IMAGEM:
            return {"ok": False, "erro": _t("Imagem grande demais.")}
        ext = {"image/png": "png", "image/webp": "webp", "image/gif": "gif", "image/jpeg": "jpg", "image/jpg": "jpg"}.get(tipo)
        if not ext:   # alguns sites mandam application/octet-stream: confere pelos primeiros bytes
            if dados[:3] == b"\xff\xd8\xff":
                ext = "jpg"
            elif dados[:8] == b"\x89PNG\r\n\x1a\n":
                ext = "png"
            elif dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
                ext = "webp"
            else:
                return {"ok": False, "erro": _t("O link não é de uma imagem.")}
        base = re.sub(r"\.(jpe?g|png|webp|gif)$", "", nome, flags=re.IGNORECASE)
        r = self.app.salvar_bytes(f"{base}.{ext}", dados)
        if r.get("ok"):
            r["bytes"] = len(dados)
        return r


class Servidor:
    def __init__(self, app: App):
        self.app = app
        Pedido.app = app
        self.http = ThreadingHTTPServer(("127.0.0.1", app.porta), Pedido)
        self.http.daemon_threads = True
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True, name="servidor")

    def iniciar(self):
        self.thread.start()

    def parar(self):
        self.app.parar.set()
        try:
            self.app.bib.backup_do_dia()
        except Exception:
            pass
        try:
            self.http.shutdown()
            self.http.server_close()
        except Exception:
            pass


def ping(porta: int, timeout: float = 1.5) -> dict | None:
    """Há um EternalAcervo respondendo nesta porta? (para não abrir duas cópias)"""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/ping", timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8"))
            return j if j.get("app") == core.ID_APP else None
    except Exception:
        return None


def porta_livre(porta: int) -> bool:
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", porta))
        return True
    except OSError:
        return False
    finally:
        s.close()
