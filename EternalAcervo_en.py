# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""EternalAcervo_en.py - interface em inglês: {texto em português: texto em inglês}.

A chave é o modelo exato passado a _t() no código, com os mesmos campos (%s, %d, {nome}...). Para melhorar uma
tradução, mude só o segundo texto. tests/test_idioma.py (ou rodar este arquivo) confere campos e sobras.
"""

EN = {
    "ACERVO — pasta de dados do EternalAcervo\n=========================================\n\nAqui ficam as suas "
    "digitalizações, fitas VHS, remuxes e vídeos recuperados, do jeito que o EternalAcervo\n(o Acervo como "
    "programa do computador) grava. Faça cópia de segurança desta pasta inteira (regra 3-2-1).\n\n"
    "dados\\items\\      uma ficha por disco/mídia digitalizada (aba Digitalizações)\ndados\\tapes\\      uma "
    "ficha por fita VHS (Digitalizações → Fitas VHS)\ndados\\remuxes\\    uma ficha por BDRemux (aba Remuxes)\n"
    "dados\\videos\\     uma ficha por vídeo recuperado (aba Recuperados)\nbackups\\          um backup por dia "
    "(as 60 mais novas), no MESMO formato do \"Exportar backup\":\n                  dá para importar no app do "
    "iPhone (Ajustes → Importar backup)\nlixeira\\          as fichas excluídas pelo app (nada some de vez)\n\n"
    "Cada ficha é um arquivo .json comum: dá para abrir no Bloco de Notas. Não edite com o programa aberto.\n":
        "ACERVO — EternalAcervo data folder\n==================================\n\nHere are your digitizations, VHS "
        "tapes, remuxes and recovered videos, as written by EternalAcervo\n(Acervo as a computer program). Back "
        "up this whole folder (3-2-1 rule).\n\ndados\\items\\      one sheet per digitized record/media "
        "(Digitizations tab)\ndados\\tapes\\      one sheet per VHS tape (Digitizations → VHS tapes)\n"
        "dados\\remuxes\\    one sheet per BDRemux (Remuxes tab)\ndados\\videos\\     one sheet per recovered video "
        "(Recovered tab)\nbackups\\          one backup per day (the 60 newest), in the SAME format as \"Export "
        "backup\":\n                  it can be imported into the iPhone app (Settings → Import backup)\n"
        "lixeira\\          sheets deleted in the app (nothing is lost for good)\n\nEach sheet is a plain .json "
        "file: it opens in Notepad. Do not edit while the program is open.\n",
    "gaveta desconhecida: ":
        "unknown drawer: ",
    "o registro precisa ser um objeto":
        "the record must be an object",
    "registro sem id":
        "record without id",
    "lista inválida":
        "invalid list",
    "é a mesma pasta":
        "it is the same folder",
    "a pasta nova já tem um acervo":
        "the new folder already has a collection",
    "a cópia não bateu: {antes} → {depois}":
        "the copy did not match: {antes} → {depois}",
    "Forçada":
        "Forced",
    "Comentários":
        "Commentary",
    "Completa":
        "Full",
    "O FFprobe não foi encontrado (ele vem junto com o FFmpeg, o mesmo do EternalDub).":
        "FFprobe was not found (it comes with FFmpeg, the same one EternalDub uses).",
    "Arquivo não encontrado: ":
        "File not found: ",
    "O FFprobe não conseguiu ler ":
        "FFprobe could not read ",
    "Vídeos (*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob)":
        "Videos (*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob)",
    "Todos os arquivos (*.*)":
        "All files (*.*)",
    "não encontrado":
        "not found",
    "EternalAcervo - o Acervo como programa":
        "EternalAcervo - Acervo as a program",
    "Não achei uma porta livre para o EternalAcervo neste computador.":
        "No free port was found for EternalAcervo on this computer.",
    "Não deu para criar a pasta do acervo em\n":
        "Could not create the collection folder at\n",
    "A janela própria do EternalAcervo não abriu (":
        "EternalAcervo's own window did not open (",
    ").\nVou abrir no Edge, em modo app.":
        ").\nIt will open in Edge, in app mode.",
    "Vídeos (*.mkv; *.mp4; *.m2ts...)|*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob|Todos os "
    "arquivos (*.*)|*.*":
        "Videos (*.mkv; *.mp4; *.m2ts...)|*.mkv;*.mp4;*.m4v;*.m2ts;*.ts;*.webm;*.mov;*.avi;*.mpg;*.vob|All files "
        "(*.*)|*.*",
    "|Todos os arquivos (*.*)|*.*'; $d.OverwritePrompt = $true; if ($d.ShowDialog($f) -eq 'OK') { [Console]::Out.WriteLine($d.FileName) }":
        "|All files (*.*)|*.*'; $d.OverwritePrompt = $true; if ($d.ShowDialog($f) -eq 'OK') { [Console]::Out.WriteLine($d.FileName) }",
    "pedido grande demais":
        "request too large",
    "falta web/index.html":
        "web/index.html is missing",
    "endereço não permitido":
        "address not allowed",
    "gaveta desconhecida":
        "unknown drawer",
    "rota desconhecida":
        "unknown route",
    "pedido de fora do EternalAcervo":
        "request from outside EternalAcervo",
    "pedido sem a marca da ponte":
        "request without the bridge's mark",
    "Escolha o MKV do remux":
        "Choose the remux MKV",
    "arquivo desconhecido":
        "unknown file",
    "o que abrir?":
        "open what?",
    "Escolha a pasta para o acervo":
        "Choose the collection folder",
    "Essa já é a pasta do acervo.":
        "That is already the collection folder.",
    "Link de imagem inválido.":
        "Invalid image link.",
    "Não consegui baixar a imagem (":
        "Could not download the image (",
    "Imagem grande demais.":
        "Image too large.",
    "O link não é de uma imagem.":
        "The link is not to an image.",
    "idioma desconhecido":
        "unknown language",
}
