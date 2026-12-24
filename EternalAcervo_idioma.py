# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
EternalAcervo_idioma.py - idioma da interface: português (o original) ou inglês.

Todo texto que alguém lê (janela, registro, avisos, relatórios) passa por _t(modelo, **valores). O modelo é o
texto em português, com os valores entre chaves ({nome}) ou com %s/%d para quem formata com "%". Em inglês, ele
é trocado pelo modelo correspondente de EternalAcervo_en.EN, com os mesmos campos. Um texto que ainda não tem tradução
aparece em português: nada quebra.

O idioma é um só para as ferramentas EternalTools: fica em %USERPROFILE%\\.eternaltools\\idioma.json, então trocar
numa ferramenta vale para as outras na próxima vez que abrirem. Ordem de escolha: a variável ETERNALTOOLS_IDIOMA
(testes), esse arquivo e, se ninguém escolheu ainda, o idioma do computador (português se for português; inglês
nos outros). Trocar na página chama definir(): o servidor passa a responder no outro idioma sem fechar.

O que é DADO (chaves dos projetos, nomes de pastas, opções do FFmpeg, o que o programa compara) não passa por aqui.
"""
import json
import locale
import os
import sys
from pathlib import Path

IDIOMAS = (("pt", "Português"), ("en", "English"))
CODIGOS = tuple(codigo for codigo, _ in IDIOMAS)
VARIAVEL = "ETERNALTOOLS_IDIOMA"
ARQUIVO = Path.home() / ".eternaltools" / "idioma.json"

_atual = None


def do_computador():
    """'pt' se o Windows (ou o sistema) estiver em português; 'en' em qualquer outro idioma."""
    if sys.platform == "win32":
        try:
            import ctypes
            # os 10 bits de baixo são o idioma sem o país: 0x16 = português (Brasil ou Portugal)
            return "pt" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x16 else "en"
        except (AttributeError, OSError):
            pass
    nome = ""
    for variavel in ("LC_ALL", "LC_MESSAGES", "LANG"):
        nome = nome or os.environ.get(variavel, "")
    try:
        nome = nome or locale.getlocale()[0] or ""
    except ValueError:
        pass
    return "pt" if nome.lower().startswith(("pt", "portug")) else "en"


def escolhido():
    """O idioma guardado pela pessoa ('' se nunca foi escolhido)."""
    try:
        dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    codigo = dados.get("idioma") if isinstance(dados, dict) else ""
    return codigo if codigo in CODIGOS else ""


def salvar(codigo):
    """Guarda a escolha para todas as ferramentas (vale na próxima vez que cada uma abrir)."""
    if codigo not in CODIGOS:
        raise ValueError("idioma desconhecido: %r" % (codigo,))
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    provisorio = ARQUIVO.with_suffix(".tmp")
    provisorio.write_text(json.dumps({"idioma": codigo}), encoding="utf-8")
    os.replace(provisorio, ARQUIVO)


def atual():
    """O idioma deste processo: 'pt' ou 'en'."""
    global _atual
    if _atual is None:
        codigo = os.environ.get(VARIAVEL, "") or escolhido() or do_computador()
        _atual = codigo if codigo in CODIGOS else "pt"
    return _atual


# uma cópia do catálogo do idioma atual; definir() troca o conteúdo
_catalogo = {}
if atual() == "en":
    from EternalAcervo_en import EN
    _catalogo.update(EN)


def _t(modelo, **valores):
    """O texto no idioma da interface (modelo: o texto em português)."""
    modelo = _catalogo.get(modelo, modelo)
    return modelo.format(**valores) if valores else modelo


def definir(codigo):
    """
    Troca o idioma com o programa aberto (a página avisa o servidor e recarrega) e guarda a escolha para todas as
    ferramentas. Se não der para guardar, vale até fechar. Devolve se guardou.
    """
    global _atual
    if codigo not in CODIGOS:
        raise ValueError("idioma desconhecido: %r" % (codigo,))
    novo = {}
    if codigo == "en":
        from EternalAcervo_en import EN as novo
    _atual = codigo
    _catalogo.clear()
    _catalogo.update(novo)
    try:
        salvar(codigo)
    except OSError:
        return False
    return True


def virgula():
    """O separador das casas decimais nos números mostrados: 1,5 em português; 1.5 em inglês."""
    return "," if atual() == "pt" else "."
