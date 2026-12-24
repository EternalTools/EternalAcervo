/* EternalAcervo — ponte entre o index.html do site e o programa do computador.
   O servidor do EternalAcervo injeta este arquivo no <head> do index.html. Ele só define window.ETERNAL;
   o index.html olha se ela existe e, nesse caso, grava os dados na pasta do acervo (em vez do IndexedDB),
   salva arquivos com a janela "Salvar como" do Windows, baixa capas sem o bloqueio dos sites e lê MKV.
   No GitHub Pages este arquivo não existe e o site funciona como sempre. */
(function () {
  'use strict';
  const T = (pt, en) => (document.documentElement.lang === 'en' ? en : pt);

  async function pedir(rota, corpo, opts) {
    const o = opts || {};
    const init = { method: corpo === undefined ? 'GET' : 'POST', headers: { 'X-Eternal': '1' }, cache: 'no-store' };
    if (corpo !== undefined) {
      if (corpo instanceof Blob) {
        init.body = corpo;
        init.headers['Content-Type'] = 'application/octet-stream';
      } else {
        init.body = JSON.stringify(corpo);
        init.headers['Content-Type'] = 'application/json';
      }
    }
    let res;
    try {
      res = await fetch('/api/' + rota, init);
    } catch (e) {
      throw new Error(T('O EternalAcervo não respondeu (o programa foi fechado?).', 'EternalAcervo did not respond (was the program closed?).'));
    }
    let j = null;
    try { j = await res.json(); } catch (e) { /* sem JSON */ }
    if (!res.ok && !o.semErro) throw new Error((j && j.erro) || (T('erro ', 'error ') + res.status));
    return j || { ok: false, erro: T('resposta vazia', 'empty response') };
  }

  const db = {
    async all(gaveta) { return (await pedir('db/' + gaveta)).lista || []; },
    async put(gaveta, obj) { await pedir('db/' + gaveta + '/gravar', { obj }); },
    async del(gaveta, id) { await pedir('db/' + gaveta + '/apagar', { id }); },
    async putMany(gaveta, lista) { if (lista && lista.length) await pedir('db/' + gaveta + '/varios', { lista }); },
  };

  window.ETERNAL = Object.freeze({
    app: 'EternalAcervo',
    db,
    estado: () => pedir('estado'),
    /* blob + nome sugerido -> janela "Salvar como". Devolve {ok, caminho} ou {ok:false, cancelado:true}. */
    salvarArquivo: (blob, nome) => pedir('salvar-arquivo?nome=' + encodeURIComponent(nome || 'arquivo'), blob),
    /* baixa a imagem pelo programa (sem CORS) no tamanho original e abre "Salvar como" */
    baixarImagem: (url, nome) => pedir('baixar-imagem', { url, nome }, { semErro: true }),
    /* sem caminho: abre a janela de escolher o MKV. Devolve {ok, ficha:{video, audio[], subs[], fileName, size, location}} */
    lerMKV: caminho => pedir('ler-mkv', { caminho: caminho || '' }, { semErro: true }),
    mostrarArquivo: caminho => pedir('abrir', { qual: 'arquivo', caminho }, { semErro: true }),
    abrirPasta: qual => pedir('abrir', { qual: qual || 'acervo' }, { semErro: true }),
    mudarPasta: () => pedir('mudar-pasta', {}, { semErro: true }),
    idioma: codigo => pedir('idioma', { idioma: codigo }),
    backupAgora: () => pedir('backup-agora', {}, { semErro: true }),
  });

  // A janela do pywebview não tem a barra do navegador: F5 recarrega, como no Edge.
  document.addEventListener('keydown', e => {
    if (e.key === 'F5' && !e.ctrlKey && !e.altKey) { e.preventDefault(); location.reload(); }
  });
  // Sinal de vida (no modo "Edge em janela de app", o programa fecha sozinho quando a janela some).
  setInterval(() => { fetch('/api/ping', { cache: 'no-store' }).catch(() => {}); }, 10000);
})();
