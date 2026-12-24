"""
Testes do EternalAcervo (o que não depende da janela). Rodar na pasta do EternalAcervo:
    python -m unittest discover -s tests -t .
O teste com MKV de verdade só roda se o FFmpeg estiver instalado.
"""
import json
import shutil
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import EternalAcervo_core as core
import EternalAcervo_servidor as srv


def ler(p: Path) -> dict:
    with open(p, encoding="utf-8") as f:
        return json.load(f)


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="acervo_teste_"))
        self.bib = core.Biblioteca(self.tmp / "Acervo")
        self.bib.preparar()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def item(self, i, **kw):
        d = {"id": f"00000000-0000-4000-8000-{i:012d}", "title": f"Disco {i}", "createdAt": f"2026-11-{i:02d}T10:00:00.000Z",
             "updatedAt": f"2026-11-{i:02d}T10:00:00.000Z"}
        d.update(kw)
        return d

    def test_gravar_ler_apagar(self):
        self.bib.gravar("items", self.item(1))
        self.bib.gravar_varios("items", [self.item(2), self.item(3)])
        self.assertEqual(len(self.bib.todos("items")), 3)
        self.bib.gravar("items", self.item(2, title="Disco 2 (editado)"))
        self.assertEqual({o["title"] for o in self.bib.todos("items")}, {"Disco 1", "Disco 2 (editado)", "Disco 3"})
        self.assertTrue(self.bib.apagar("items", self.item(1)["id"]))
        self.assertFalse(self.bib.apagar("items", self.item(1)["id"]))
        self.assertEqual(len(self.bib.todos("items")), 2)
        self.assertEqual(len(list((self.bib.lixeira / "items").glob("*.json"))), 1)

    def test_gaveta_e_registro_invalidos(self):
        with self.assertRaises(ValueError):
            self.bib.gravar("../fora", self.item(1))
        with self.assertRaises(ValueError):
            self.bib.gravar("items", {"title": "sem id"})
        with self.assertRaises(ValueError):
            self.bib.gravar_varios("items", [self.item(1), {"id": ""}])
        self.assertEqual(self.bib.todos("items"), [])     # nada gravado pela metade

    def test_nome_do_registro(self):
        self.assertEqual(core.nome_do_registro("3f2a-bc"), "3f2a-bc.json")
        # maiúsculas, barras e afins viram um nome derivado (o Windows não diferencia maiúsculas)
        a, b = core.nome_do_registro("ABC"), core.nome_do_registro("abc")
        self.assertNotEqual(a, b)
        self.assertTrue(core.nome_do_registro("../../x").startswith("x-"))

    def test_backup_no_formato_do_site(self):
        self.assertIsNone(self.bib.backup_do_dia())          # nada mudou, nada a guardar
        self.bib.gravar("items", self.item(2))
        self.bib.gravar("items", self.item(1))
        self.bib.gravar("remuxes", {"id": "r1", "title": "Filme", "createdAt": "2026-10-01"})
        arq = self.bib.backup_do_dia()
        d = ler(arq)
        self.assertEqual((d["app"], d["schema"], d["count"], d["remuxCount"]), ("acervo", 4, 2, 1))
        self.assertEqual([o["title"] for o in d["items"]], ["Disco 1", "Disco 2"])   # pela data de criação
        self.assertIsNone(self.bib.backup_do_dia())          # sem mudança desde o último

    def test_poda_dos_backups(self):
        for i in range(5):
            (self.bib.backups / f"acervo-backup-2026-01-0{i + 1}.json").write_text("{}", encoding="utf-8")
        self.bib.gravar("items", self.item(1))
        self.bib.backup_do_dia(manter=3)
        self.assertEqual(len(self.bib.lista_backups()), 3)
        self.assertEqual(self.bib.lista_backups()[0], f"acervo-backup-{core.hoje()}.json")

    def test_copiar_para_outra_pasta(self):
        self.bib.gravar_varios("tapes", [{"id": "vhs-0001"}, {"id": "vhs-0002"}])
        nova = self.tmp / "HD" / "Acervo"
        self.assertEqual(self.bib.copiar_para(nova)["tapes"], 2)
        self.assertEqual(len(core.Biblioteca(nova).todos("tapes")), 2)
        with self.assertRaises(ValueError):
            self.bib.copiar_para(nova)                      # já tem um acervo lá


class TestFichaDoMKV(unittest.TestCase):
    def probe(self):
        return {
            "format": {"size": str(int(48.3 * 1024 ** 3)), "duration": "5400.0"},
            "chapters": [{}, {}],
            "streams": [
                {"codec_type": "video", "codec_name": "hevc", "width": 3840, "height": 2160, "field_order": "progressive",
                 "color_transfer": "smpte2084", "disposition": {"default": 1}},
                {"codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}},
                {"codec_type": "audio", "codec_name": "truehd", "profile": "Dolby TrueHD + Dolby Atmos", "channels": 8,
                 "channel_layout": "7.1", "tags": {"language": "eng"}, "disposition": {"default": 0}},
                {"codec_type": "audio", "codec_name": "dts", "profile": "DTS-HD MA", "channels": 6, "channel_layout": "5.1(side)",
                 "tags": {"language": "por", "title": "Dublagem Herbert Richers"}, "disposition": {"default": 1}},
                {"codec_type": "audio", "codec_name": "ac3", "channels": 2, "channel_layout": "stereo",
                 "tags": {"language": "spa"}, "disposition": {"default": 1}},
                {"codec_type": "audio", "codec_name": "eac3", "channels": 2, "tags": {"language": "eng"}, "disposition": {"comment": 1}},
                {"codec_type": "subtitle", "codec_name": "hdmv_pgs_subtitle", "tags": {"language": "por"}, "disposition": {"forced": 1}},
                {"codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "eng", "title": "SDH"}},
                {"codec_type": "subtitle", "codec_name": "ass", "tags": {"LANGUAGE": "jpn"}, "disposition": {"default": 1}},
            ],
        }

    def test_ficha(self):
        f = core.ficha_do_mkv(self.probe(), Path("D:/Remux/Filme (1986).mkv"))
        self.assertEqual(f["video"], "HEVC 2160p HDR10")
        self.assertEqual([a["codec"] for a in f["audio"]], ["TrueHD 7.1 Atmos", "DTS-HD MA 5.1", "AC3 2.0", "E-AC3 2.0"])
        self.assertEqual([a["lang"] for a in f["audio"]], ["en", "pt-BR", "es-419", "en"])
        self.assertEqual(f["audio"][1]["label"], "Dublagem Herbert Richers")
        self.assertEqual(f["audio"][3]["label"], "Comentários")
        self.assertEqual([a["isDefault"] for a in f["audio"]], [False, True, False, False])   # só uma padrão
        self.assertEqual([(s["lang"], s["kind"], s["format"]) for s in f["subs"]],
                         [("pt-BR", "Forçada", "PGS (SUP)"), ("en", "SDH / CC", "SRT"), ("ja", "Completa", "ASS/SSA")])
        self.assertEqual(f["size"], "48,3 GB")
        self.assertEqual(f["fileName"], "Filme (1986).mkv")
        self.assertEqual(f["capitulos"], 2)

    def test_video(self):
        self.assertEqual(core.descricao_video({"codec_name": "h264", "width": 1920, "height": 1080}), "AVC 1080p")
        self.assertEqual(core.descricao_video({"codec_name": "mpeg2video", "width": 720, "height": 480, "field_order": "tt"}), "MPEG-2 480i")
        self.assertEqual(core.descricao_video({"codec_name": "hevc", "width": 3840, "height": 2160}), "HEVC 2160p SDR")
        self.assertEqual(core.descricao_video({"codec_name": "hevc", "width": 3840, "height": 2160, "color_transfer": "smpte2084",
                                               "side_data_list": [{"side_data_type": "DOVI configuration record"}]}),
                         "HEVC 2160p Dolby Vision")
        self.assertEqual(core.descricao_video({"codec_name": "vc1", "width": 1920, "height": 1080, "field_order": "progressive"}), "VC-1 1080p")

    def test_audio(self):
        self.assertEqual(core.codec_audio({"codec_name": "dts", "profile": "DTS-HD MA + DTS:X", "channels": 8}), "DTS-HD MA 7.1 DTS:X")
        self.assertEqual(core.codec_audio({"codec_name": "dts", "profile": "DTS", "channels": 6}), "DTS 5.1")
        self.assertEqual(core.codec_audio({"codec_name": "pcm_s24le", "channels": 2}), "PCM 2.0")
        self.assertEqual(core.codec_audio({"codec_name": "flac", "channel_layout": "mono"}), "FLAC 1.0")

    def test_idiomas(self):
        self.assertEqual(core.idioma({"language": "por"}), "pt-BR")
        self.assertEqual(core.idioma({"language": "por", "language-ietf": "pt-PT"}), "pt-PT")
        self.assertEqual(core.idioma({"language": "spa", "LANGUAGE-IETF": "es-ES"}), "es-ES")
        self.assertEqual(core.idioma({"language": "pol"}), "pol")
        self.assertEqual(core.idioma({}), "und")

    def test_tamanho(self):
        self.assertEqual(core.tamanho_pt(812 * 1024 ** 2), "812 MB")
        self.assertEqual(core.tamanho_pt(int(1.5 * 1024 ** 3)), "1,5 GB")


class TestServidor(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="acervo_srv_"))
        self.bib = core.Biblioteca(self.tmp / "Acervo")
        self.bib.preparar()
        self.porta = next(p for p in range(47350, 47390) if srv.porta_livre(p))
        self.app = srv.App(core.Config(self.tmp / "config.json"), self.bib, self.porta, "teste")
        self.salvos = self.tmp / "salvos"
        self.salvos.mkdir()
        self.app.onde_salvar = lambda nome: str(self.salvos / nome)
        self.s = srv.Servidor(self.app)
        self.s.iniciar()
        self.base = f"http://127.0.0.1:{self.porta}"

    def tearDown(self):
        self.s.parar()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def get(self, c, headers=None):
        with urllib.request.urlopen(urllib.request.Request(self.base + c, headers=headers or {}), timeout=10) as r:
            return r.status, r.read()

    def post(self, c, corpo, headers=None, bruto=False):
        h = {"Content-Type": "application/octet-stream" if bruto else "application/json", "X-Eternal": "1"}
        h.update(headers or {})
        dados = corpo if bruto else json.dumps(corpo).encode("utf-8")
        with urllib.request.urlopen(urllib.request.Request(self.base + c, data=dados, headers=h), timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))

    def test_interface_com_ponte(self):
        st, b = self.get("/")
        html = b.decode("utf-8")
        self.assertIn('<script src="eternal/ponte.js"></script>', html)
        self.assertLess(html.index("eternal/ponte.js"), html.index("<script>"))   # antes do script do app
        self.assertEqual(self.get("/eternal/ponte.js")[0], 200)
        self.assertEqual(self.get("/fonts/archivo-latin.woff2")[0], 200)

    def test_nao_sai_da_pasta_web(self):
        for rota in ("/../EternalAcervo_core.py", "/%2e%2e/EternalAcervo_core.py", "/eternal/../EternalAcervo_core.py"):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.get(rota)
            self.assertEqual(e.exception.code, 404)

    def test_banco(self):
        self.post("/api/db/remuxes/gravar", {"obj": {"id": "r1", "title": "A"}})
        self.post("/api/db/remuxes/varios", {"lista": [{"id": "r2"}, {"id": "r3"}]})
        self.post("/api/db/remuxes/apagar", {"id": "r2"})
        lista = json.loads(self.get("/api/db/remuxes")[1])["lista"]
        self.assertEqual(sorted(o["id"] for o in lista), ["r1", "r3"])

    def test_pedidos_de_fora_sao_recusados(self):
        for headers in ({"Origin": "https://exemplo.com"}, {"X-Eternal": "0"}, {"Host": "evil.com:80"}):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.post("/api/db/items/gravar", {"obj": {"id": "x"}}, headers=headers)
            self.assertEqual(e.exception.code, 403)
        self.assertEqual(self.bib.todos("items"), [])

    def test_salvar_arquivo(self):
        r = self.post("/api/salvar-arquivo?nome=" + urllib.request.quote("acervo-2026.csv"), b"a;b\r\n1;2", bruto=True)
        self.assertTrue(r["ok"])
        self.assertEqual((self.salvos / "acervo-2026.csv").read_bytes(), b"a;b\r\n1;2")

    def test_mostrar_so_arquivos_salvos_agora(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.post("/api/abrir", {"qual": "arquivo", "caminho": str(Path(core.__file__))})
        self.assertEqual(e.exception.code, 400)

    def test_ping_e_estado(self):
        self.assertEqual(srv.ping(self.porta)["app"], "EternalAcervo")
        e = json.loads(self.get("/api/estado")[1])
        self.assertEqual(e["pasta"], str(self.bib.raiz))
        self.assertEqual(set(e["contagem"]), set(core.GAVETAS))

    @unittest.skipUnless(core.achar_programa("ffmpeg") and core.achar_programa("ffprobe"), "sem FFmpeg")
    def test_ler_mkv_de_verdade(self):
        mkv = self.tmp / "teste.mkv"
        core.rodar([core.achar_programa("ffmpeg"), "-hide_banner", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=24:duration=1", "-f", "lavfi", "-i", "sine=duration=1",
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "flac", "-ac", "2",
                    "-metadata:s:a:0", "language=por", str(mkv)], timeout=120)
        r = self.post("/api/ler-mkv", {"caminho": str(mkv)})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["ficha"]["video"], "AVC 1080p")
        self.assertEqual(r["ficha"]["audio"][0]["codec"], "FLAC 2.0")
        self.assertEqual(r["ficha"]["audio"][0]["lang"], "pt-BR")
        self.assertTrue(r["ficha"]["audio"][0]["isDefault"])


class TestPagina(unittest.TestCase):
    def test_ponte_no_head(self):
        self.assertTrue(srv.pagina_com_ponte("<html><head><title>x</title>").startswith(
            '<html><head>\n<script src="eternal/ponte.js"></script><title>'))

    def test_index_do_site_tem_os_ganchos(self):
        html = (core.WEB / "index.html").read_text(encoding="utf-8")
        for trecho in ("window.ETERNAL && ETERNAL.db", "if (window.ETERNAL) return eternalSave(", "function mkvFillCard",
                       "function eternalFolderSection", "!window.ETERNAL && 'serviceWorker' in navigator"):
            self.assertIn(trecho, html)


if __name__ == "__main__":
    unittest.main()
