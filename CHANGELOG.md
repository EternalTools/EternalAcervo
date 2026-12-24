# Novidades / Changelog

## 1.2

**Português**

- **Interface em inglês.** O programa inteiro (janelas, avisos, registro e relatórios) agora existe em português e inglês. A escolha fica em **Ajustes ▸ Idioma** e vale para todas as ferramentas EternalTools; na primeira vez, segue o idioma do Windows. O EternalDub e o EternalSite continuam com a opção deles.
- O que fica guardado nas fichas (tipo de legenda, problemas da fita, nome de cada imagem) continua em português nos arquivos e só é traduzido na tela: o acervo é o mesmo nos dois idiomas.
- Em inglês, a busca de filmes no TMDb traz os títulos em inglês.
- O `web\index.html` continua servindo no GitHub Pages: lá o idioma é o do navegador, com a mesma escolha em Ajustes.

**English**

- **English interface.** The whole program (windows, messages, log and reports) is now available in Portuguese and English. The choice is in **Settings ▸ Idioma / Language** and applies to all EternalTools; the first time, it follows the Windows language. EternalDub and EternalSite keep their own option.
- What is stored in the records (subtitle type, tape problems, scan names) stays in Portuguese in the files and is only translated on screen: the collection is the same in both languages.
- In English, TMDb searches return English titles.
- `web\index.html` still works on GitHub Pages: there it follows the browser language, with the same choice in Settings.

## 1.1

**Português**

- **Interface com texto mínimo (22/12/2026):** rótulos de 1 ou 2 palavras; explicações, codecs e regras aparecem ao parar o mouse (e no leitor de tela). Nada mudou no funcionamento.
- **Filmes, séries e shows separados das músicas.** Digitalizações ganha a parte **Filmes, séries e shows**, ao lado de Fitas VHS e Discos e outras mídias, com filtro por tipo (Filmes, Séries e desenhos, Shows, Outros) e por mídia, busca, ordem (inclusive por direção ou artista) e lista/grade próprios.
- **Adicionar** nessa parte: **Filme** e **Série ou desenho** buscam no TMDb (nome, ano entre parênteses, link do TMDb ou código do IMDb), com capa, fundo e direção/criação; **Show** é preenchido à mão. Séries têm temporada/volume e episódios; shows têm artista ou banda. Série e show começam com a mídia DVD.
- **Imagens escaneadas** em filmes, séries e shows (até 12: capa, verso, lombada, cada disco, encarte, interior do box). A marcada como capa vira a capa da ficha. Também dá para usar uma imagem achada na internet (Capa → colar o link).
- Campo **Discos** (nº de discos do box).
- **Tracker de episódios** nas séries e desenhos (nas duas abas): a lista de temporadas e episódios vem do TMDb (nomes em português e em inglês, data de exibição, especiais à parte) ou é criada à mão ("65, 65"). Para cada episódio: digitalizado ou não e de qual **fonte** (ex.: "BDRemux FraMeSToR · Blu-ray 1080p", "DVD Focus Vol. 1 · DVD"). Mostra quantos faltam e a porcentagem, no total e por temporada, e quantos episódios têm cada qualidade como melhor fonte. **Marcar vários de uma vez** por intervalo (1-33, 40, 42-45), mantendo a fonte atual quando ela for melhor. As **outras ordens** do TMDb (produção, DVD…) podem organizar a lista. O progresso aparece nos cartões ("66/130 ep."), na ficha, no "Copiar ficha" e na planilha.
- **Pesquisar nº de episódios**: compara temporadas e episódios no TMDb, no TVmaze e na Wikipédia (inglês e português), lista as outras ordens de episódios do TMDb e explica quantos episódios o seu DVD/Blu-ray tem em relação à temporada (ex.: 33 de 65 = volume 1). Dá para ligar a ficha à série encontrada e abrir o tracker. A ficha ganha a parte **Disco que você digitalizou**: mídia (Blu-ray, UHD, DVD…), tipo de disco (BD-50, UHD BD-66…), edição, distribuidora, país, região, código de barras, nº de catálogo, estado do disco e equipamento/programa.
- **Remuxes ligados às Digitalizações.** Toda ficha de remux pergunta **"O BDRemux foi digitalizado por você?"**. Sim: aparece em Digitalizações → Filmes e, se marcar **"Mostrar também na aba Remuxes"**, nas duas abas. Não: é um remux feito com o disco de outra pessoa, só na aba Remuxes, com o campo **"Quem digitalizou o disco"**. É um registro só: editar numa aba muda na outra.
- Os remuxes que já existiam continuam na aba Remuxes (como "de outra pessoa") até você mudar.
- Na aba Remuxes, o que veio do seu disco ganha a etiqueta **Meu disco**; em Digitalizações, o que também está em Remuxes ganha a etiqueta **Remux**.
- A busca acha também direção, distribuidora, código de barras e quem digitalizou. A planilha dos remuxes ganha essas colunas.
- "Copiar ficha" diz se o disco é seu (com mídia, distribuidora e região) ou quem digitalizou.
- Campos lado a lado com sugestões ficam alinhados.

## 1.0

**Português**

- Primeira versão do EternalAcervo: o site Acervo (digitalizações, fitas VHS, remuxes e vídeos recuperados) como programa da família EternalTools, numa janela própria (WebView2 do Windows, pelo pywebview, como o Ambário). Não usa o PySide6.
- A interface é o mesmo `index.html` do site (Acervo 1.7): tudo o que o site faz, o programa faz.
- Os dados ficam em `Documentos\Acervo`, uma ficha `.json` por item, em vez de ficarem presos no navegador. Excluir manda para `lixeira\`.
- Backup automático: um por dia em `backups\`, no mesmo formato do "Exportar backup" (dá para importar no iPhone). Guarda os 60 mais novos.
- Para trazer o acervo do iPhone: exporte o backup lá e importe aqui (Ajustes → Backup).
- Remuxes: botão **Preencher pelo arquivo MKV…** — o FFprobe lê o vídeo (codec, resolução, HDR10/Dolby Vision), as faixas de áudio (idioma, nome, formato e canais, faixa padrão), as legendas (idioma, tipo, formato), o nome, o tamanho e a pasta. As faixas já cadastradas mantêm a origem e o ajuste de sincronia. O MKV não é alterado.
- Exportar backup, planilhas e ficha da fita abrem a janela **Salvar como**; o aviso ganha "Mostrar na pasta".
- **Baixar** capa funciona com qualquer site (o programa baixa a imagem no tamanho original).
- Ajustes → **Pasta do acervo**: ver onde está, abrir a pasta e os backups, mudar de pasta (copia e confere; a antiga fica).
- Sem o pywebview, abre no Edge (ou Chrome) numa janela de app. Abrir de novo com o programa aberto só traz a janela para a frente. F5 recarrega.
- Servidor só neste computador (127.0.0.1), que recusa pedidos de outros sites.
