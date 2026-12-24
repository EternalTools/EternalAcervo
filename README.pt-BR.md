<p align="center">
  <img src="icone.png" alt="EternalAcervo" width="128">
</p>

# EternalAcervo

> O **Acervo** (o tracker de digitalizações, fitas VHS, BDRemuxes e vídeos recuperados) como programa do computador: a mesma tela do site, mas os dados ficam numa **pasta do PC**, com backup automático todo dia, e a ficha do remux se preenche sozinha lendo o **MKV**.

**⬇️ O jeito mais fácil:** baixe o **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**, abra e clique em **Instalar** no Acervo. Ele cuida do FFmpeg e das atualizações, e não precisa de Python. Se o Windows avisar, clique em **Mais informações ▸ Executar assim mesmo**. [Conheça o EternalTools](https://github.com/EternalTools/EternalTools).

<!-- imagens -->
<p align="center">
  <img src="docs/demo.gif" alt="O EternalAcervo mostra os discos e lê a ficha de um remux direto do MKV" width="760">
</p>

<p align="center">
  <a href="docs/discos.png"><img src="docs/discos.png" alt="Discos digitalizados" title="Discos digitalizados" width="380"></a>
  <a href="docs/mkv.png"><img src="docs/mkv.png" alt="Ficha preenchida pelo próprio MKV" title="Ficha preenchida pelo próprio MKV" width="380"></a>
</p>

<sub>Nas imagens: <i>Viagem à Lua</i> (Georges Méliès, 1902) e música brasileira gravada entre 1902 e 1914 (Internet Archive), em domínio público.</sub>
<!-- /imagens -->

Da família **EternalTools** (EternalDub, EternalCut, EternalFanEdit, EternalRemux, EternalSite, Ambário).

**Idioma:** português ou inglês, em **Ajustes ▸ Idioma**. A escolha vale para todas as ferramentas EternalTools (o EternalDub e o EternalSite têm a opção deles).

---

## Como abrir

- **Pelo EternalTools (o mais fácil):** baixe o [instalador](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe) e clique em **Instalar** no canal **Acervo**.
- **Pelo código:** dois cliques em `Iniciar_EternalAcervo.bat`. Na primeira vez ele instala o **pywebview** (a janela do app — o mesmo do Ambário). **Não usa o PySide6.**
- **Como programa:** dois cliques em `Gerar_EXE.bat`; depois use `dist\EternalAcervo\EternalAcervo.exe`.

A janela é o navegador embutido do próprio Windows (**WebView2**, o motor do Edge). Sem o pywebview, o EternalAcervo
abre no Edge (ou no Chrome) numa janela de app, sem barra de endereço. Abrir de novo com ele já aberto só traz a janela
para a frente.

## Trazendo o acervo do iPhone (uma vez)

1. No app do iPhone: **Ajustes → Backup → Exportar backup** e mande o arquivo `acervo-backup-….json` para o PC.
2. No EternalAcervo: **Ajustes → Backup → Importar backup** e escolha o arquivo.

Pronto: tudo vira arquivo na pasta do acervo. Para levar de volta ao iPhone, faça o contrário (ou use o backup automático
do dia, que está na pasta `backups`). A importação junta os dois lados: fica a versão editada por último de cada item.

## O que muda em relação ao site

| | Site (GitHub Pages / iPhone) | EternalAcervo (PC) |
|---|---|---|
| Onde ficam os dados | no navegador do aparelho | em `Documentos\Acervo`, uma ficha `.json` por item |
| Backup | “Exportar backup” à mão | automático, um por dia (as 60 mais novas), no mesmo formato |
| Excluir | apaga | vai para `lixeira\` |
| Exportar backup, planilhas, ficha da fita | baixa na pasta Downloads | janela **Salvar como**, com “Mostrar na pasta” |
| **Baixar** capa (Cover Art Archive, Discogs, iTunes…) | alguns sites não deixam | o programa baixa no tamanho original, de qualquer site |
| Ficha do remux | digitar faixa por faixa | **Preencher pelo arquivo MKV…** (abaixo) |

O resto é igual: busca no Discogs, capas do MusicBrainz/Cover Art Archive/iTunes, TMDb e OMDb nos remuxes, Wayback e
Filmot nos recuperados, fitas VHS com o `Catalogar_VHS.bat`. **O `web\index.html` é o mesmo arquivo do site** — no
GitHub Pages ele continua funcionando como sempre (os ganchos do programa só ligam quando a janela do EternalAcervo
está em volta).

## Filmes: Digitalizações × Remuxes

Cada BDRemux é **um registro só**, e a pergunta **"O BDRemux foi digitalizado por você?"** decide onde ele aparece:

| Resposta | Onde aparece |
|---|---|
| **Sim, do meu disco** | em **Digitalizações → Filmes, séries e shows**, com os dados do disco (distribuidora, região, código de barras, estado, equipamento) |
| Sim + **Mostrar também na aba Remuxes** | em **Digitalizações** e em **Remuxes** (quando teve trabalho a mais: dublagem, legendas, restauração) |
| **Não, de outra pessoa** | só na aba **Remuxes**, com "Quem digitalizou o disco" |

Para cadastrar um filme, série/desenho ou show do seu disco: **Digitalizações → Filmes, séries e shows → Adicionar**,
escolha **Filme**, **Série ou desenho** (os dois pelo TMDb, ex.: `O Palhaço (2011)`, `He-Man (1983)`) ou **Show** (à mão) e
preencha o disco. Em **Imagens escaneadas** vão a capa, o verso, a lombada, os discos e o encarte; a marcada como capa vira
a capa da ficha. No programa, **Preencher pelo arquivo MKV…** completa vídeo, faixas, legendas, nome e tamanho.

## Séries: tracker de episódios e pesquisa

Na ficha de uma série ou desenho (em Digitalizações ou em Remuxes), a parte **Episódios** mostra quanto já foi
digitalizado e abre:

- **Tracker de episódios** — carrega do TMDb todas as temporadas e episódios (ou crie à mão: `65, 65`). Cadastre as
  **fontes** (o BDRemux, o seu DVD, uma gravação de TV) com a qualidade de cada uma, e marque em cada episódio se já foi
  digitalizado e de qual fonte. **Marcar vários de uma vez** aceita intervalos (`1-33`) e mantém a fonte atual quando ela
  é melhor. A lista pode seguir outra ordem do TMDb (produção, DVD). Mostra o que falta, em número e porcentagem.
- **Pesquisar nº de episódios** — compara TMDb, TVmaze e Wikipédia (EN e PT), mostra as ordens alternativas e compara
  com o número de episódios do seu lançamento.

Tudo fica na ficha (e no backup): depois de carregada, a lista funciona sem internet.

## Preencher a ficha do remux pelo MKV

Na aba **Remuxes**, ao abrir ou criar um remux, clique em **Preencher pelo arquivo MKV…** e escolha o MKV (o que saiu do
EternalDub ou do EternalRemux). O **FFprobe** (vem com o FFmpeg, o mesmo do EternalDub) lê o arquivo e preenche:

- **Vídeo:** `HEVC 2160p HDR10`, `HEVC 2160p Dolby Vision`, `AVC 1080p`, `MPEG-2 480i`…
- **Áudio**, na ordem do MKV: idioma (`por` → Português (Brasil), `spa` → Espanhol (América Latina); a etiqueta IETF do
  MKV, quando existe, manda), o nome da faixa como descrição, formato e canais (`DTS-HD MA 5.1`, `TrueHD 7.1 Atmos`,
  `AC3 2.0`, `FLAC 2.0`…) e a faixa padrão.
- **Legendas:** idioma, tipo (forçada, SDH, comentários, completa) e formato (PGS, SRT, ASS, VobSub…).
- **Arquivo:** nome, tamanho (`48,3 GB`) e a pasta (só se “Onde está” estiver vazio).

As faixas que você já tinha cadastrado continuam com a **origem** e o **ajuste de sincronia** que você escreveu: cada
faixa do arquivo procura na ficha a do mesmo idioma (de preferência com a mesma descrição). **Nada no MKV é alterado.**
Confira e clique em **Salvar**.

## A pasta do acervo

Por padrão, `Documentos\Acervo` (dá para mudar em **Ajustes → Pasta do acervo → Mudar pasta…**: o programa copia tudo
para a pasta nova e confere; a antiga não é apagada. Se a pasta escolhida já tiver um acervo, ele passa a usar aquele).

| Pasta / arquivo | O que é |
|---|---|
| `dados\items\` | uma ficha por disco/mídia digitalizada |
| `dados\tapes\` | uma ficha por fita VHS |
| `dados\remuxes\` | uma ficha por BDRemux |
| `dados\videos\` | uma ficha por vídeo recuperado |
| `backups\acervo-backup-AAAA-MM-DD.json` | backup automático do dia (o de hoje é atualizado a cada 2 minutos com mudança e ao fechar) |
| `lixeira\` | o que for excluído pelo app |

Faça cópia de segurança da pasta inteira (regra 3-2-1). Os **tokens e chaves** (Discogs, TMDb, OMDb) e as preferências
de tela ficam no próprio programa (`%USERPROFILE%\.eternalacervo`), não na pasta do acervo: cole-os de novo em
**Ajustes** na primeira vez.

## Testes

```
python -m unittest discover -s tests -t .
python EternalAcervo_gui.py --autoteste
```

## Licença

MIT. Veja [LICENSE](LICENSE). Fontes Archivo e Courier Prime: SIL OFL (`web/fonts`). Dados de discos do Discogs; dados e
imagens de filmes do TMDb (este programa usa a API do TMDb, mas não é endossado nem certificado por ele).
