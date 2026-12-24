"""
EternalAcervo_core.py - a parte do EternalAcervo que não depende da janela.

O EternalAcervo é o site/tracker Acervo (moguel0818.github.io/DigiAcervo.github.io) transformado em programa da
família EternalTools: a mesma interface (web/index.html é o MESMO arquivo do site), mas os dados ficam numa pasta
do computador, em arquivos JSON comuns, em vez de ficarem presos no armazenamento do navegador.

Este módulo cuida de:
  * configuração (~/.eternalacervo/config.json) e da pasta do acervo (a "biblioteca");
  * ler e gravar cada registro (um .json por item, gravação atômica), lixeira e cópias de segurança diárias
    no mesmo formato do "Exportar backup" do site (dá para importar no iPhone);
  * FFprobe: ler um MKV e devolver as faixas já no formato da ficha de remux do Acervo.

Só usa a biblioteca padrão do Python: dá para testar sem janela.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from EternalAcervo_idioma import _t, virgula

VERSAO = "1.2"
NOME_APP = "EternalAcervo"
ID_APP = "EternalAcervo"
VERSAO_SCHEMA = 4            # o "schema" do backup do site (index.html, exportJSON)

WIN = sys.platform == "win32"
SEM_JANELA = 0x08000000 if WIN else 0          # CREATE_NO_WINDOW

# As quatro "gavetas" do banco do site (IndexedDB 'acervo', versão 4)
GAVETAS = ("items", "remuxes", "videos", "tapes")


def pasta_do_programa() -> Path:
    """Onde ficam web/ e ponte/ (no .exe do PyInstaller, a pasta _internal)."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


AQUI = pasta_do_programa()
WEB = AQUI / "web"
PONTE = AQUI / "ponte"
PASTA_CONFIG = Path.home() / ".eternalacervo"
ARQ_CONFIG = PASTA_CONFIG / "config.json"
PORTA_PADRAO = 47230            # o Ambário usa 47210


# ==============================================================================================
# utilidades
# ==============================================================================================

def agora_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def hoje() -> str:
    return _dt.date.today().isoformat()


def ler_json(p: Path, padrao):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao


def gravar_json(p: Path, dados, indent: int | None = 1) -> None:
    """Gravação atômica (arquivo temporário + troca): nunca deixa um JSON pela metade."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=indent)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def gravar_bytes(p: Path, dados: bytes) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "wb") as f:
        f.write(dados)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def nome_seguro(nome: str, padrao: str = "arquivo") -> str:
    """Nome de arquivo só com letras, números, espaço e . _ - (funciona em qualquer disco)."""
    base = re.sub(r"[^\w .\-()]+", "-", str(nome or ""), flags=re.UNICODE).strip(" .-")
    return base[:150] or padrao


def tamanho_pt(n: float) -> str:
    """48,3 GB / 812 MB - o mesmo jeito do campo "Tamanho" da ficha de remux (base 1024)."""
    n = float(n or 0)
    for u in ("bytes", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            if u in ("bytes", "KB"):
                return f"{n:.0f} {u}"
            return (f"{n:.1f}".rstrip("0").rstrip(".") + " " + u).replace(".", virgula())
        n /= 1024
    return str(n)


def rodar(cmd: list, timeout: float | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout, creationflags=SEM_JANELA)


def pasta_documentos() -> Path:
    """A pasta Documentos do Windows (mesmo se foi mudada de lugar ou está no OneDrive)."""
    if WIN:
        try:
            import ctypes
            from ctypes import wintypes

            class GUID(ctypes.Structure):
                _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD),
                            ("Data4", ctypes.c_ubyte * 8)]

            # FOLDERID_Documents {FDD39AD0-238F-46AF-ADB4-6C85480369C7}
            g = GUID(0xFDD39AD0, 0x238F, 0x46AF, (ctypes.c_ubyte * 8)(0xAD, 0xB4, 0x6C, 0x85, 0x48, 0x03, 0x69, 0xC7))
            caminho = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(caminho)) == 0:
                p = Path(caminho.value)
                ctypes.windll.ole32.CoTaskMemFree(caminho)
                if p.is_dir():
                    return p
        except Exception:
            pass
    for nome in ("Documents", "Documentos"):
        p = Path.home() / nome
        if p.is_dir():
            return p
    return Path.home()


def biblioteca_padrao() -> Path:
    return pasta_documentos() / "Acervo"


# ==============================================================================================
# configuração (~/.eternalacervo/config.json)
# ==============================================================================================

CONFIG_PADRAO = {
    "biblioteca": "",          # pasta do acervo (vazio = Documentos\Acervo)
    "porta": PORTA_PADRAO,
    "ffprobe": "",             # caminho do ffprobe.exe (vazio = procurar sozinho)
}


class Config:
    def __init__(self, arquivo: Path = ARQ_CONFIG):
        self.arquivo = Path(arquivo)
        self.trava = threading.Lock()
        d = ler_json(self.arquivo, {})
        self.dados = dict(CONFIG_PADRAO)
        if isinstance(d, dict):
            self.dados.update({k: v for k, v in d.items() if k in CONFIG_PADRAO or k.startswith("x_")})

    def get(self, k, padrao=None):
        v = self.dados.get(k, padrao)
        return padrao if v is None else v

    def set(self, **kw):
        with self.trava:
            self.dados.update(kw)
            gravar_json(self.arquivo, self.dados)

    @property
    def biblioteca(self) -> Path:
        b = str(self.dados.get("biblioteca") or "").strip()
        return Path(b) if b else biblioteca_padrao()

    @property
    def porta(self) -> int:
        try:
            p = int(self.dados.get("porta") or PORTA_PADRAO)
            return p if 1024 < p < 65535 else PORTA_PADRAO
        except (TypeError, ValueError):
            return PORTA_PADRAO


# ==============================================================================================
# a pasta do acervo
# ==============================================================================================

LEIA_ME = """ACERVO — pasta de dados do EternalAcervo
=========================================

Aqui ficam as suas digitalizações, fitas VHS, remuxes e vídeos recuperados, do jeito que o EternalAcervo
(o Acervo como programa do computador) grava. Faça cópia de segurança desta pasta inteira (regra 3-2-1).

dados\\items\\      uma ficha por disco/mídia digitalizada (aba Digitalizações)
dados\\tapes\\      uma ficha por fita VHS (Digitalizações → Fitas VHS)
dados\\remuxes\\    uma ficha por BDRemux (aba Remuxes)
dados\\videos\\     uma ficha por vídeo recuperado (aba Recuperados)
backups\\          um backup por dia (as 60 mais novas), no MESMO formato do "Exportar backup":
                  dá para importar no app do iPhone (Ajustes → Importar backup)
lixeira\\          as fichas excluídas pelo app (nada some de vez)

Cada ficha é um arquivo .json comum: dá para abrir no Bloco de Notas. Não edite com o programa aberto.
"""


def nome_do_registro(rid: str) -> str:
    """Nome do arquivo de um registro. Os ids do site são UUIDs (ou 'id-...'), que já servem de nome;
    qualquer outra coisa vira um nome derivado (o Windows não diferencia maiúsculas)."""
    rid = str(rid or "")
    if re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", rid):
        return rid + ".json"
    return "x-" + hashlib.sha1(rid.encode("utf-8")).hexdigest()[:24] + ".json"


class Biblioteca:
    def __init__(self, raiz: Path):
        self.raiz = Path(raiz)
        self.trava = threading.RLock()
        self.alterado_em = 0.0          # time.time() da última gravação (para o backup diário)
        self.ultimo_backup = 0.0

    # ---- pastas
    @property
    def dados(self) -> Path:
        return self.raiz / "dados"

    @property
    def backups(self) -> Path:
        return self.raiz / "backups"

    @property
    def lixeira(self) -> Path:
        return self.raiz / "lixeira"

    def gaveta(self, nome: str) -> Path:
        if nome not in GAVETAS:
            raise ValueError(_t("gaveta desconhecida: ") + str(nome))
        return self.dados / nome

    def existe(self) -> bool:
        return self.dados.is_dir()

    def preparar(self) -> None:
        for g in GAVETAS:
            self.gaveta(g).mkdir(parents=True, exist_ok=True)
        self.backups.mkdir(parents=True, exist_ok=True)
        leia = self.raiz / "LEIA-ME.txt"
        if not leia.exists():
            try:
                leia.write_text(_t(LEIA_ME), encoding="utf-8")
            except OSError:
                pass

    # ---- registros
    def todos(self, nome: str) -> list:
        pasta = self.gaveta(nome)
        saida = []
        try:
            arquivos = sorted(pasta.glob("*.json"))
        except OSError:
            return saida
        for arq in arquivos:
            obj = ler_json(arq, None)
            if isinstance(obj, dict) and obj.get("id"):
                saida.append(obj)
        return saida

    def contagem(self) -> dict:
        c = {}
        for g in GAVETAS:
            try:
                c[g] = sum(1 for _ in self.gaveta(g).glob("*.json"))
            except OSError:
                c[g] = 0
        return c

    @staticmethod
    def _validar(obj) -> dict:
        if not isinstance(obj, dict):
            raise ValueError(_t("o registro precisa ser um objeto"))
        rid = obj.get("id")
        if not isinstance(rid, str) or not rid.strip() or len(rid) > 200:
            raise ValueError(_t("registro sem id"))
        return obj

    def gravar(self, nome: str, obj: dict) -> None:
        obj = self._validar(obj)
        with self.trava:
            gravar_json(self.gaveta(nome) / nome_do_registro(obj["id"]), obj)
            self.alterado_em = _agora()

    def gravar_varios(self, nome: str, lista: list) -> int:
        if not isinstance(lista, list):
            raise ValueError(_t("lista inválida"))
        objs = [self._validar(o) for o in lista]
        with self.trava:
            for o in objs:
                gravar_json(self.gaveta(nome) / nome_do_registro(o["id"]), o)
            if objs:
                self.alterado_em = _agora()
        return len(objs)

    def apagar(self, nome: str, rid: str) -> bool:
        """Tira o registro do acervo, guardando uma cópia em lixeira\\<gaveta>\\."""
        arq = self.gaveta(nome) / nome_do_registro(rid)
        with self.trava:
            if not arq.is_file():
                return False
            destino = self.lixeira / nome
            destino.mkdir(parents=True, exist_ok=True)
            carimbo = _dt.datetime.now().strftime("%Y-%m-%d %H%M%S")
            alvo = destino / f"{arq.stem} ({carimbo}).json"
            n = 2
            while alvo.exists():
                alvo = destino / f"{arq.stem} ({carimbo}) {n}.json"
                n += 1
            os.replace(arq, alvo)
            self.alterado_em = _agora()
        return True

    # ---- backup (o mesmo formato do "Exportar backup" do site)
    def montar_backup(self) -> dict:
        por = {g: sorted(self.todos(g), key=lambda o: str(o.get("createdAt") or "")) for g in GAVETAS}
        return {
            "app": "acervo", "schema": VERSAO_SCHEMA, "version": "EternalAcervo " + VERSAO, "exportedAt": agora_iso(),
            "count": len(por["items"]), "remuxCount": len(por["remuxes"]), "videoCount": len(por["videos"]),
            "tapeCount": len(por["tapes"]),
            "items": por["items"], "remuxes": por["remuxes"], "videos": por["videos"], "tapes": por["tapes"],
        }

    def backup_do_dia(self, forcar: bool = False, manter: int = 60) -> Path | None:
        """Grava backups\\acervo-backup-AAAA-MM-DD.json (o de hoje é sobrescrito; os dias anteriores ficam)."""
        with self.trava:
            if not forcar and self.alterado_em <= self.ultimo_backup:
                return None
            dados = self.montar_backup()
            if not forcar and not any(dados[g] for g in GAVETAS):
                return None
            arq = self.backups / f"acervo-backup-{hoje()}.json"
            gravar_json(arq, dados, indent=2)
            self.ultimo_backup = _agora()
            self._podar_backups(manter)
            return arq

    def _podar_backups(self, manter: int) -> None:
        try:
            todos = sorted(self.backups.glob("acervo-backup-*.json"))
        except OSError:
            return
        for velho in todos[:-manter] if manter > 0 else []:
            try:
                velho.unlink()
            except OSError:
                pass

    def lista_backups(self) -> list:
        try:
            return sorted((p.name for p in self.backups.glob("acervo-backup-*.json")), reverse=True)
        except OSError:
            return []

    # ---- mudar de pasta
    def copiar_para(self, nova: Path) -> dict:
        """Copia dados\\ e backups\\ para a pasta nova (que não pode ter um acervo) e confere as contagens."""
        nova = Path(nova)
        if nova.resolve() == self.raiz.resolve():
            raise ValueError(_t("é a mesma pasta"))
        if (nova / "dados").exists():
            raise ValueError(_t("a pasta nova já tem um acervo"))
        with self.trava:
            antes = self.contagem()
            nova.mkdir(parents=True, exist_ok=True)
            for sub in ("dados", "backups", "lixeira"):
                if (self.raiz / sub).is_dir():
                    shutil.copytree(self.raiz / sub, nova / sub)
            outra = Biblioteca(nova)
            outra.preparar()
            depois = outra.contagem()
            if depois != antes:
                raise RuntimeError(_t("a cópia não bateu: {antes} → {depois}", antes=antes, depois=depois))
        return depois


def _agora() -> float:
    import time
    return time.time()


# ==============================================================================================
# FFprobe: ler um MKV e devolver a ficha do remux (vídeo, áudios, legendas, arquivo)
# ==============================================================================================

def achar_programa(nome: str, salvo: str | None = None) -> str | None:
    """Caminho salvo > pasta do programa > PATH > instalações comuns do Windows (a mesma ordem das Eternal)."""
    exe = nome + (".exe" if WIN else "")
    cands = [salvo] if salvo else []
    cands += [str(AQUI / exe), str(AQUI / "ffmpeg" / "bin" / exe), shutil.which(nome)]
    if WIN:
        local = os.environ.get("LOCALAPPDATA", "")
        if local:
            cands.append(str(Path(local) / "Microsoft" / "WinGet" / "Links" / exe))
            try:
                cands += [str(x) for x in sorted((Path(local) / "Microsoft" / "WinGet" / "Packages")
                                                 .glob(f"Gyan.FFmpeg*/ffmpeg-*/bin/{exe}"), reverse=True)]
            except OSError:
                pass
        for raiz in (os.environ.get("ProgramFiles", r"C:\Program Files"), "C:\\"):
            cands += [str(Path(raiz) / "ffmpeg" / "bin" / exe), str(Path(raiz) / "ffmpeg" / exe)]
        cands.append(str(Path.home() / "scoop" / "shims" / exe))
        cands.append(r"C:\ProgramData\chocolatey\bin\\" + exe)
    return next((c for c in cands if c and Path(c).is_file()), None)


# Idioma do MKV (ISO 639-2, o que o ffprobe mostra) -> código da ficha do Acervo (LANGS do index.html).
# Português e espanhol sem a variante IETF: pt-BR e es-419 (as dublagens daqui).
IDIOMAS = {
    "por": "pt-BR", "pt": "pt-BR", "eng": "en", "en": "en", "spa": "es-419", "es": "es-419",
    "jpn": "ja", "ja": "ja", "fre": "fr", "fra": "fr", "fr": "fr", "ita": "it", "it": "it",
    "ger": "de", "deu": "de", "de": "de", "rus": "ru", "ru": "ru", "chi": "zh", "zho": "zh", "zh": "zh",
    "kor": "ko", "ko": "ko", "zxx": "zxx", "und": "und", "mis": "und", "mul": "und", "": "und",
}
IDIOMAS_IETF = {"pt-br": "pt-BR", "pt-pt": "pt-PT", "es-419": "es-419", "es-es": "es-ES", "es-mx": "es-419",
                "es-ar": "es-419", "pt": "pt-BR", "es": "es-419"}


def idioma(tags: dict) -> str:
    t = {str(k).lower(): str(v) for k, v in (tags or {}).items()}
    ietf = (t.get("language-ietf") or t.get("language_ietf") or t.get("bcp47") or "").strip().lower()
    if ietf in IDIOMAS_IETF:
        return IDIOMAS_IETF[ietf]
    if ietf:
        base = ietf.split("-")[0]
        if base in IDIOMAS:
            return IDIOMAS[base]
    cod = (t.get("language") or "").strip().lower()
    if cod in IDIOMAS:
        return IDIOMAS[cod]
    return cod if re.fullmatch(r"[a-z]{2,3}", cod) else "und"


def _titulo(tags: dict) -> str:
    for k, v in (tags or {}).items():
        if str(k).lower() == "title":
            return str(v).strip()
    return ""


CANAIS = {1: "1.0", 2: "2.0", 3: "2.1", 4: "4.0", 5: "5.0", 6: "5.1", 7: "6.1", 8: "7.1"}


def canais(s: dict) -> str:
    lay = str(s.get("channel_layout") or "").lower()
    m = re.match(r"(\d)\.(\d)", lay)
    if m:
        return f"{m[1]}.{m[2]}"
    if lay in ("mono",):
        return "1.0"
    if lay in ("stereo", "downmix"):
        return "2.0"
    if lay == "quad":
        return "4.0"
    try:
        return CANAIS.get(int(s.get("channels") or 0), str(s.get("channels") or ""))
    except (TypeError, ValueError):
        return ""


def codec_audio(s: dict) -> str:
    """'DTS-HD MA 5.1', 'TrueHD 7.1 Atmos', 'AC3 2.0', 'FLAC 2.0'... (o jeito dos AUDIO_CODECS do site)."""
    c = str(s.get("codec_name") or "").lower()
    perfil = str(s.get("profile") or "")
    pl = perfil.lower()
    extra = ""                                   # "Atmos" / "DTS:X", depois dos canais (como "TrueHD 7.1 Atmos")
    if c == "dts":
        # perfis do ffprobe: "DTS", "DTS-ES", "DTS 96/24", "DTS-HD HRA", "DTS-HD MA", "DTS-HD MA + DTS:X", "DTS Express"
        if "dts-hd ma" in pl:
            nome = "DTS-HD MA"
        elif "dts-hd hra" in pl:
            nome = "DTS-HD HRA"
        elif "express" in pl:
            nome = "DTS Express"
        elif "dts-es" in pl:
            nome = "DTS-ES"
        else:
            nome = "DTS"
        if "dts:x" in pl:
            extra = "DTS:X"
    elif c == "truehd":
        nome = "TrueHD"
        extra = "Atmos" if "atmos" in pl else ""
    elif c == "eac3":
        nome = "E-AC3"
        extra = "Atmos" if ("atmos" in pl or "joc" in pl) else ""
    elif c.startswith("pcm_"):
        nome = "PCM"
    else:
        nome = {"ac3": "AC3", "flac": "FLAC", "aac": "AAC", "mp3": "MP3", "mp2": "MP2", "opus": "Opus",
                "vorbis": "Vorbis", "alac": "ALAC", "wavpack": "WavPack"}.get(c, c.upper() or "?")
    return " ".join(p for p in (nome, canais(s), extra) if p)


FORMATOS_LEGENDA = {"subrip": "SRT", "srt": "SRT", "hdmv_pgs_subtitle": "PGS (SUP)", "ass": "ASS/SSA", "ssa": "ASS/SSA",
                    "dvd_subtitle": "VobSub (IDX/SUB)", "webvtt": "WebVTT", "mov_text": "TX3G (MP4)",
                    "dvb_subtitle": "DVB", "text": "Texto"}


def tipo_legenda(s: dict) -> str:
    d = s.get("disposition") or {}
    tit = _titulo(s.get("tags")).lower()
    if d.get("forced") or re.search(r"for[cç]ad|forced", tit):
        return "Forçada"
    if d.get("hearing_impaired") or re.search(r"\bsdh\b|\bcc\b|surdo", tit):
        return "SDH / CC"
    if d.get("comment") or re.search(r"coment|comment", tit):
        return "Comentários"
    return "Completa"


CODECS_VIDEO = {"hevc": "HEVC", "h264": "AVC", "vc1": "VC-1", "mpeg2video": "MPEG-2", "av1": "AV1", "vp9": "VP9",
                "mpeg4": "MPEG-4", "mpeg1video": "MPEG-1", "prores": "ProRes", "ffv1": "FFV1"}


def descricao_video(s: dict) -> str:
    """'HEVC 2160p HDR10', 'AVC 1080p', 'MPEG-2 480i'... (o jeito dos VIDEO_SPECS do site)."""
    c = CODECS_VIDEO.get(str(s.get("codec_name") or "").lower(), str(s.get("codec_name") or "").upper())
    try:
        w, h = int(s.get("width") or 0), int(s.get("height") or 0)
    except (TypeError, ValueError):
        w = h = 0
    if w >= 3800 or h >= 2000:
        linhas = 2160
    elif w >= 1900 or h >= 1000:
        linhas = 1080
    elif w >= 1260 or h >= 700:
        linhas = 720
    else:
        linhas = h
    campo = str(s.get("field_order") or "").lower()
    letra = "i" if campo in ("tt", "bb", "tb", "bt") else "p"
    partes = [c, f"{linhas}{letra}" if linhas else ""]
    transf = str(s.get("color_transfer") or "").lower()
    dv = any("dovi" in str(sd.get("side_data_type") or "").lower() for sd in (s.get("side_data_list") or []))
    if dv:
        partes.append("Dolby Vision")
    elif transf == "smpte2084":
        partes.append("HDR10")
    elif transf == "arib-std-b67":
        partes.append("HLG")
    elif linhas == 2160:
        partes.append("SDR")
    return " ".join(p for p in partes if p)


def ficha_do_mkv(j: dict, caminho: Path, tamanho: int | None = None) -> dict:
    """Converte a saída do ffprobe (-show_format -show_streams, JSON) nos campos da ficha de remux do Acervo."""
    caminho = Path(caminho)
    streams = j.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not (s.get("disposition") or {}).get("attached_pic")), None)
    audio, subs = [], []
    for s in streams:
        tipo = s.get("codec_type")
        d = s.get("disposition") or {}
        if tipo == "audio":
            rot = _titulo(s.get("tags"))
            if not rot and d.get("comment"):
                rot = _t("Comentários")
            audio.append({"lang": idioma(s.get("tags")), "label": rot, "codec": codec_audio(s),
                          "origin": "", "sync": "", "isDefault": bool(d.get("default"))})
        elif tipo == "subtitle":
            cod = str(s.get("codec_name") or "").lower()
            subs.append({"lang": idioma(s.get("tags")), "kind": tipo_legenda(s),
                         "format": FORMATOS_LEGENDA.get(cod, cod.upper()), "origin": "",
                         "notes": _titulo(s.get("tags")), "isDefault": bool(d.get("default"))})
    # no máximo uma faixa padrão de cada tipo (a ficha do site é assim); sem nenhuma, o 1º áudio
    for lista, obrigatoria in ((audio, True), (subs, False)):
        achou = False
        for t in lista:
            if t["isDefault"] and not achou:
                achou = True
            else:
                t["isDefault"] = False
        if obrigatoria and lista and not achou:
            lista[0]["isDefault"] = True
    fmt = j.get("format") or {}
    try:
        dur = float(fmt.get("duration") or 0)
    except (TypeError, ValueError):
        dur = 0.0
    if tamanho is None:
        try:
            tamanho = int(fmt.get("size") or 0) or caminho.stat().st_size
        except (OSError, ValueError, TypeError):
            tamanho = 0
    capitulos = len(j.get("chapters") or [])
    return {
        "video": descricao_video(video) if video else "",
        "audio": audio,
        "subs": subs,
        "fileName": caminho.name,
        "size": tamanho_pt(tamanho) if tamanho else "",
        "location": str(caminho.parent),
        "duracao": dur,
        "capitulos": capitulos,
    }


def ler_mkv(ffprobe: str | None, caminho: Path) -> dict:
    caminho = Path(caminho)
    if not ffprobe:
        raise RuntimeError(_t("O FFprobe não foi encontrado (ele vem junto com o FFmpeg, o mesmo do EternalDub)."))
    if not caminho.is_file():
        raise RuntimeError(_t("Arquivo não encontrado: ") + str(caminho))
    r = rodar([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", "-show_chapters",
               str(caminho)], timeout=180)
    try:
        j = json.loads(r.stdout.decode("utf-8", "replace") or "{}")
    except ValueError:
        j = {}
    if not j.get("streams"):
        erro = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(_t("O FFprobe não conseguiu ler ") + caminho.name + (": " + erro[-1] if erro else "."))
    return ficha_do_mkv(j, caminho)
