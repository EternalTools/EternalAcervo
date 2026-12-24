# Acervo

Tracker pessoal das suas digitalizações de LPs, CDs, DVDs, fitas e afins, com busca no Discogs, dos seus BDRemuxes (aba **Remuxes**), com capas do TMDb no estilo do Jellyfin, e dos vídeos apagados que você recuperou (aba **Recuperados**). Roda no navegador, instala na tela inicial do iPhone e abre sem internet para consultar o acervo.

## 1. Publicar no GitHub Pages (uma vez, no computador)

1. Entre em [github.com](https://github.com) (crie uma conta se ainda não tiver).
2. Clique em **New repository**, dê o nome `acervo`, deixe como **Public** e clique em **Create repository**.
3. Na página do repositório, clique em **uploading an existing file**.
4. Abra esta pasta no computador, selecione **tudo o que está dentro dela** (index.html, manifest.json, sw.js e as pastas `icons` e `fonts`) e arraste para a página. Arraste o conteúdo, não a pasta em si, para que o `index.html` fique na raiz do repositório. Clique em **Commit changes**.
5. Vá em **Settings → Pages**. Em **Build and deployment**, escolha *Deploy from a branch*, depois a branch `main` e a pasta `/ (root)`, e clique em **Save**.
6. Em um ou dois minutos o endereço aparece no topo dessa mesma página: `https://SEU-USUARIO.github.io/acervo/`.

O código do app fica público. Os seus dados não: eles ficam salvos só no aparelho em que você usa o app.

## Onde NÃO publicar: Neocities

O Neocities bloqueia, no servidor, qualquer conexão da página com outros sites. O app abre, mas nunca consegue falar com o Discogs. Use o GitHub Pages (acima) ou, se preferir arrastar e soltar, o [Netlify Drop](https://app.netlify.com/drop) ou o Cloudflare Pages. Todos aceitam a pasta do app como está.

## 2. Instalar no iPhone

Abra o endereço no **Safari**, toque em **Compartilhar** e depois em **Adicionar à Tela de Início**. O Acervo passa a abrir em tela cheia, com ícone próprio.

Use sempre pelo ícone da tela de início: no iPhone, o app instalado guarda os dados separado do Safari. Se você já cadastrou algo pelo Safari, exporte o backup lá e importe no app.

## No computador: EternalAcervo

No PC, o Acervo também existe como programa da família EternalTools, o **EternalAcervo**, que usa este mesmo
`index.html`. Lá os dados ficam numa pasta do computador (`Documentos\Acervo`), com backup automático diário no
formato do *Exportar backup*, e a ficha do remux se preenche lendo o MKV. Para levar o acervo de um lado para o outro,
exporte o backup num e importe no outro. Aqui no site nada muda: os ganchos do programa só ligam dentro dele.

## 3. Conectar o Discogs

1. No Discogs, abra **Configurações → Desenvolvedores** ([discogs.com/settings/developers](https://www.discogs.com/settings/developers)) e gere um token pessoal.
2. No Acervo, toque em **Ajustes**, cole o token e toque em **Salvar e testar**.

O token fica salvo só no aparelho e é enviado apenas ao Discogs. Sem token, colar um link do Discogs ainda funciona, mas sem capa e sem busca por nome.

## Como usar

- **Adicionar**: busque pelo nome do álbum, cole um link do Discogs ou digite o código de barras. Em *Álbuns* você escolhe o disco e depois, se quiser, a prensagem exata; em *Edições* a busca já mostra cada prensagem e pode ser filtrada por formato.
- **Mídia de origem**: vinil, CD, DVD, Blu-ray, K7, VHS ou outro, com detalhe (ex.: LP 12" 33⅓ RPM).
- **Status e data de digitalização**: na fila, em andamento, concluído ou refazer. Todo item *Concluído* precisa da data em que foi digitalizado; um cadastro novo já vem com a data de hoje (dá para mudar). As datas são sempre dia/mês/ano: digite só os números (`26102026` vira `26/10/2026`) ou use o botão de calendário. A data aparece no cartão de cada item; concluído sem data aparece como *sem data*.
- **Ordenar**: por data de digitalização ou de lançamento (mais antigos ou mais recentes primeiro), título, artista, atualizados ou adicionados. O que não tem data fica sempre no fim.
- **Ficha técnica**: formato do arquivo, equipamento, estado da mídia (escala Goldmine, a mesma do Discogs), onde está o arquivo e notas. Os campos sugerem o que você já usou antes.
- **Mesmo álbum em outra mídia**: abra o item e use *Duplicar para outra mídia*.
- **Capa**: toque na capa do item (ou em *Trocar capa*). Como no EAC, o app procura a edição no **MusicBrainz** e mostra as capas do **Cover Art Archive**; a edição com o mesmo código de barras ou nº de catálogo do seu Discogs vem primeiro, marcada *Sua edição*. Também aparecem todas as imagens da sua edição no **Discogs**, capas de outras edições e a do **iTunes** (que baixa em até 3000 px). Em *Tipo → Todas* aparecem verso, encarte, obi etc. Dá para enviar o scan da sua própria capa ou colar um link. **Baixar** salva a capa escolhida no tamanho original (para usar como `folder.jpg` no rip). *Voltar à do Discogs* desfaz a troca.

## Fitas VHS (Digitalizações → Fitas VHS)

A aba Digitalizações tem duas partes: **Fitas VHS** (abre primeiro) e **Discos e outras mídias** (os LPs, CDs e DVDs de antes). As fitas funcionam junto com o **Catalogar_VHS.bat**, que fica no seu PC (ponha ao lado do Publicar_no_Ambario.bat; usa o mesmo FFmpeg).

**O caminho de cada fita:**

1. **Analisar no PC.** Arraste a captura (o arquivo que o programa de captura gravou) para o Catalogar_VHS.bat. Ele pergunta o número de tombo (se o nome do arquivo já tiver `VHS-0007`, lê sozinho), calcula o **SHA-256** da matriz e passa pela fita inteira procurando onde a gravação muda (tela preta, silêncio, troca brusca de cena). Saem, ao lado do vídeo, `VHS-0007.vhs.json` e `VHS-0007_folha.jpg` (folha de contato: um quadro a cada 30 s ou mais, a fita inteira numa imagem só).
2. **Documentar no app.** *Adicionar fita → Importar análise do .bat* e escolha o `.vhs.json`. Vêm duração, formato, SHA-256 e os pontos sugeridos com miniatura: toque num ponto para começar um trecho ali, ou use *Colar lista de tempos* (um trecho por linha: `0:12:34 Parabéns para você`). Cada trecho tem tipo (caseira, TV, videoclipe, comercial), título, descrição, data, quem aparece, canal/programa, local e palavras-chave. Escaneie caixa, etiqueta e lombada em *Imagens escaneadas* (a primeira vira a capa).
3. **Montar o pacote.** Na ficha salva, *Exportar ficha para o .bat* e arraste o `VHS-0007.acervo.json` **junto com o vídeo** para o .bat. Ele confere o SHA-256 da matriz e cria `acervo_vhs\VHS-0007\` com: a matriz intacta (atalho de disco, não gasta espaço), `VHS-0007_acesso.mp4` (H.264 sem entrelaçamento, com **os trechos como capítulos**), a ficha em texto, o `.json`, as imagens, os recortes dos clipes marcados *Recortar para o Ambário* (`para_o_ambario\Artista - Música (1985).mkv`, sem perda) e o manifesto `VHS-0007.sha256`.
4. **Conferir de tempos em tempos.** Arraste o `.sha256` para o .bat: ele diz se algum arquivo mudou ou sumiu e anota o resultado em `conferencia-AAAA-MM-DD.txt`. Faça isso também nas cópias de segurança.

Reimportar uma análise nova (de outra captura da mesma fita, por exemplo) junta os dados à ficha existente sem apagar o que você escreveu. Fitas que ainda não foram digitalizadas podem ser cadastradas à mão (*Nova fita*) e ficar na fila.

**Boas práticas de arquivista:**

- **Número de tombo** escrito numa etiqueta na própria fita e na caixa. Nunca muda e nunca é reaproveitado, mesmo se a fita for descartada.
- **Transcreva a etiqueta como está**, com erros e abreviações; a sua interpretação vai no título e nas notas.
- **Datas parciais são normais**: `06/1994` ou só `1994`. Diga de onde a data veio (imagem, etiqueta, conteúdo, lembrança da família) e marque *aproximada* quando for o caso.
- **A matriz nunca é alterada.** Cortes, correções de cor e reduções de ruído vão em arquivos derivados. O SHA-256 é a prova de que a matriz é a mesma do dia da captura.
- **525 linhas / 29,97 quadros vale para NTSC e PAL-M**: o arquivo não diz qual é. O que foi gravado da TV brasileira é PAL-M.
- **Acesso**: gravações caseiras mostram pessoas, casas e crianças. Marque *Privado* ou *Família* e peça autorização antes de publicar qualquer trecho.
- **Regra 3-2-1**: três cópias, em dois tipos de mídia, uma fora de casa. Anote onde estão em *Guarda*.

## Filmes, séries e shows do seu disco

A aba Digitalizações tem três partes: **Fitas VHS**, **Discos e outras mídias** (música, pelo Discogs) e **Filmes, séries e
shows**. Em **Adicionar**, escolha **Filme**, **Série ou desenho** (os dois pelo TMDb) ou **Show** (preenchido à mão). Séries
têm temporada/volume e episódios; shows, artista ou banda. Em **Imagens escaneadas** (até 12) vão capa, verso, lombada,
discos e encarte; a marcada como capa vira a capa da ficha (ou cole o link de uma capa achada na internet em Capa). No
filme e na série, a busca é no TMDb (precisa da chave em Ajustes), com capa,
fundo e direção. A ficha ganha **Disco que você digitalizou**: mídia (Blu-ray, UHD Blu-ray, DVD…), tipo de disco
(BD-50, UHD BD-66…), edição, distribuidora, país, região, código de barras, nº de catálogo, estado do disco e
equipamento.

## Episódios de séries e desenhos

Na ficha de uma série, **Episódios → Tracker de episódios** traz do TMDb todas as temporadas e episódios (ou crie a lista
à mão, ex.: `65, 65`). Cadastre as fontes (BDRemux, seu DVD, gravação de TV…) com a qualidade e marque cada episódio como
digitalizado, com a fonte de melhor qualidade que você tem; dá para marcar intervalos de uma vez (`1-33`). O app mostra
quantos faltam e a porcentagem, no total e por temporada. **Pesquisar nº de episódios** compara TMDb, TVmaze e Wikipédia e
explica a diferença para o número de episódios do seu DVD (por exemplo, um volume com metade da temporada).

## Aba Remuxes

Para registrar os BDRemuxes que você montou com discos digitalizados por outras pessoas (por exemplo, juntando uma
dublagem de uma fonte ruim a um vídeo melhor com o EternalDub).

**Ligação com as Digitalizações:** cada ficha pergunta **"O BDRemux foi digitalizado por você?"**. *Não* (padrão na aba
Remuxes): aparece só aqui, com "Quem digitalizou o disco". *Sim*: vai para Digitalizações → Filmes, séries e shows, com os dados do disco; marque
**"Mostrar também na aba Remuxes"** para ele aparecer nas duas abas. É sempre o mesmo registro.

**Conectar o TMDb (uma vez):** crie uma conta em [themoviedb.org](https://www.themoviedb.org/signup), abra [Configurações → API](https://www.themoviedb.org/settings/api), peça uma chave para uso pessoal e cole a **Chave da API** em **Ajustes → Filmes e capas**. Opcional: uma chave do [OMDb](https://www.omdbapi.com/apikey.aspx) acrescenta o The Open Movie Database como segunda fonte de capas, como no Jellyfin.

- **Adicionar**: na aba Remuxes, toque em *Adicionar remux* e busque o filme pelo nome (ano entre parênteses filtra: `Transformers (1986)`), pelo link do TMDb ou pelo código do IMDb (`tt0092106`). Também dá para adicionar sem o TMDb. A data de lançamento completa vem do TMDb (remuxes antigos recebem a data sozinhos ao abrir o app) e serve para ordenar os filmes por lançamento.
- **Capa e fundo**: toque na capa. A tela de imagens funciona como o *Buscar imagens* do Jellyfin: fonte (TheMovieDb, OMDb), tipo (capa ou fundo), *Todos os idiomas*, resolução e votos de cada imagem. Também dá para **enviar uma imagem do aparelho** (scan da capa, arte própria) ou colar o link de uma imagem.
- **Vídeo**: fonte (UHD Blu-ray, Blu-ray…), edição do disco e codec/resolução.
- **Áudio**: uma linha por faixa, na ordem do MKV: idioma, descrição (ex.: *Dublagem Herbert Richers*), codec e canais, de onde veio e o ajuste de sincronia (atraso, cortes, fps). Marque a faixa padrão.
- **Legendas**: idioma, tipo (completa, forçada, SDH), formato (SRT, PGS, ASS…) e origem.
- **O que foi feito**: descrição livre e ferramentas usadas.
- **Copiar ficha**: ao abrir um remux salvo, gera um texto com tudo isso, pronto para colar num post.

As capas enviadas do aparelho ficam guardadas nele e vão junto no backup. As do TMDb e do OMDb são carregadas da internet.

## Aba Recuperados

Para registrar os vídeos apagados do YouTube que você conseguiu resgatar (com o [YouTube Video Finder](https://findyoutubevideo.thetechrobo.ca), o Wayback Machine, o GhostArchive etc.).

- **Link original**: cole o link do vídeo (pode ter playlist, `youtu.be` ou só o ID). O app tira o ID, avisa se o vídeo já está no acervo e mostra atalhos que abrem o vídeo direto no YouTube Video Finder, no Wayback Machine, no Filmot e no GhostArchive.
- **Miniatura**: o app procura sozinho a miniatura arquivada no Wayback (a de melhor qualidade) e ignora a imagem cinza que o YouTube põe no lugar de vídeos apagados. Na tela de miniatura dá para escolher outra cópia arquivada, **tirar um quadro do próprio vídeo recuperado** (abra o arquivo; FLV precisa ser convertido para MP4 antes) ou enviar uma imagem sua.
- **Dados do upload**: título, canal, data de upload, duração, visualizações e tipo de vídeo (videoclipe, programa de TV…). Marque *Única cópia conhecida* quando for o caso: o cartão ganha o selo **ÚNICO**.
- **Por que saiu do ar**: direitos autorais, conta encerrada, removido pelo autor, regras do YouTube, privado ou não sei, com a mensagem que o YouTube mostrava.
- **Conteúdo**: o que tem no vídeo e a descrição original (o Filmot costuma guardar).
- **Status**: recuperado, parcial (só metadados ou um trecho), procurando ou perdido. *Recuperado* precisa da data da recuperação.
- **Recuperação**: de onde veio a cópia, o link dela (com um link do Wayback, a data da captura se preenche sozinha) e a qualidade.
- **Onde está salvo**: pasta ou HD, nome e tamanho do arquivo e o link onde você republicou.
- **Copiar ficha**: gera um texto para postar, sem dizer onde o arquivo está guardado.

## Backup e outros aparelhos

Cada aparelho guarda os próprios dados. Em **Ajustes → Backup**:

- **Exportar backup** gera um arquivo `.json` com tudo. No iPhone, salve em Arquivos ou no iCloud Drive.
- **Importar backup** junta esse arquivo ao acervo do aparelho: itens novos entram e, quando o mesmo item existe nos dois lados, fica a versão editada por último. É assim que se leva o acervo do iPhone para o computador e vice-versa.
- **Planilha das digitalizações / das fitas / dos remuxes / dos vídeos (CSV)** abre no Excel ou no Google Planilhas. A das fitas tem uma linha por trecho: é o índice de todo o conteúdo das fitas.

O backup inclui tudo (fitas com os scans, discos, remuxes e vídeos), com as capas e miniaturas enviadas do aparelho. Backups feitos antes da aba Remuxes continuam importando normalmente.

## Atualizar o app

Substitua os arquivos no repositório pelos da nova versão. O app se atualiza sozinho na próxima vez que abrir com internet.

## Créditos

Dados de discos fornecidos pelo [Discogs](https://www.discogs.com). Capas de discos do [Cover Art Archive](https://coverartarchive.org) / [MusicBrainz](https://musicbrainz.org), do Discogs e do iTunes. Dados e imagens de filmes do [TMDb](https://www.themoviedb.org); este app usa a API do TMDb, mas não é endossado nem certificado por ele. Capas extras do [OMDb](https://www.omdbapi.com). Fontes Archivo e Courier Prime sob a SIL Open Font License (licenças na pasta `fonts`).
