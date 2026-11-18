/* mc-lib.js - harness de automacao do Monitor Contabil (app.monitorcontabil.com.br)
   COMO USAR: cole TODO o conteudo deste arquivo em
     mcp__claude-in-chrome__javascript_tool { action:'javascript_exec', tabId:<id>, text:<este arquivo> }
   REINJETE sempre que a pagina recarregar (navigate / F5). Sobrevive a filtros e modais. */
window.MC = (() => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();

  /* ---------- tabela ---------- */
  const T = () => {
    const t = document.querySelector('table');
    if (!t) throw 'MC: nenhuma tabela na tela (pagina ainda carregando?)';
    return t;
  };
  const heads = () => [...T().querySelectorAll('thead th')].map(th => norm(th.innerText));
  const rows = () => {
    const r = [...T().querySelectorAll('tbody tr')];
    if (r.length === 1 && /Nenhum registro encontrado/i.test(r[0].innerText)) return [];
    return r;
  };
  /* celula: usa o texto; se vazio, traduz o icone SVG -> [check] lida, [xmark] nao lida */
  const cel = c => {
    const t = norm(c.innerText);
    if (t) return t;
    const sv = c.querySelector('svg');
    if (sv) {
      const m = String(sv.getAttribute('class') || '').match(/fa-([a-z-]+)|feather-([a-z-]+)/);
      if (m) return '[' + (m[1] || m[2]) + ']';
    }
    return '';
  };
  /* ATENCAO: a 1a celula do tbody e <th> (checkbox), nao <td>. Usar children, nunca querySelectorAll('td'). */
  const cells = tr => [...tr.children].map(cel);
  const dump = () => {
    const r = rows(); if (!r.length) return [];
    let h = heads(); const n = cells(r[0]).length;
    while (h.length > n && h[0] === '') h = h.slice(1);
    return r.map((tr, i) => {
      const c = cells(tr), o = { _i: i };
      h.forEach((k, j) => { if (k) o[k] = c[j]; });
      return o;
    });
  };
  const find = q => {
    const s = String(q).toLowerCase();
    return dump().filter(r => Object.values(r).join(' ').toLowerCase().includes(s));
  };

  /* ---------- acoes por linha ---------- */
  /* O Bootstrap move title -> data-bs-original-title depois do 1o hover, e as vezes
     zera os dois. Por isso lemos os dois atributos E mantemos um fallback por posicao. */
  const alvos = tr => [...tr.querySelectorAll('[title],[data-bs-original-title]')]
    .map(e => ({ t: e.getAttribute('data-bs-original-title') || e.getAttribute('title') || '', e }))
    .filter(a => a.t);
  const acts = i => alvos(rows()[i]).map(a => a.t);
  const clicar = e => (e.closest('button,a') || e.querySelector('button,a') || e.parentElement).click();
  /* botoes da ultima coluna (Acao), na ordem em que aparecem - fallback quando o title sumiu */
  const botoes = i => [...rows()[i].lastElementChild.querySelectorAll('button,a')];
  const act = (i, titulo) => {
    const tr = rows()[i]; if (!tr) throw 'MC: linha ' + i + ' inexistente';
    if (typeof titulo === 'number') { botoes(i)[titulo].click(); return 'clicou no botao #' + titulo; }
    const m = alvos(tr).find(a => a.t.toLowerCase().includes(String(titulo).toLowerCase()));
    if (!m) throw 'MC: acao "' + titulo + '" nao existe. Disponiveis: ' + acts(i).join(' | ')
              + ' (dica: use MC.act(' + i + ', 0) para clicar pelo indice do botao)';
    clicar(m.e);
    return 'clicou: ' + m.t;
  };
  const check = pred => {
    const d = dump(); let n = 0;
    rows().forEach((tr, i) => {
      const cb = tr.querySelector('input[type=checkbox]');
      if (cb && pred(d[i]) && !cb.checked) { cb.click(); n++; }
    });
    return n;
  };

  /* desmarca tudo (check() so marca, nunca desmarca) */
  const desmarcar = () => {
    let n = 0;
    rows().forEach(tr => { const cb = tr.querySelector('input[type=checkbox]'); if (cb && cb.checked) { cb.click(); n++; } });
    return n;
  };

  /* ---------- toolbar e filtro rapido ---------- */
  const barList = () => [...document.querySelectorAll('button')].map(b => norm(b.innerText)).filter(Boolean);
  const bar = txt => {
    const b = [...document.querySelectorAll('button')]
      .find(x => norm(x.innerText).toLowerCase().includes(String(txt).toLowerCase()));
    if (!b) throw 'MC: botao "' + txt + '" nao existe. Disponiveis: ' + barList().join(' | ');
    b.click(); return 'clicou: ' + norm(b.innerText);
  };
  const filtros = () => { const s = document.querySelector('select'); return s ? [...s.options].map(o => norm(o.text)) : []; };
  const filtro = txt => {
    const s = document.querySelector('select'); if (!s) throw 'MC: esta tela nao tem filtro rapido';
    const i = [...s.options].findIndex(o => norm(o.text).toLowerCase() === String(txt).toLowerCase());
    if (i < 0) throw 'MC: filtro "' + txt + '" nao existe. Opcoes: ' + filtros().join(' | ');
    s.selectedIndex = i; s.dispatchEvent(new Event('change', { bubbles: true }));
    return 'filtro aplicado: ' + norm(s.options[i].text) + ' (espere ~2s antes de reler)';
  };

  /* ---------- modal: teor dos documentos ----------
     ARMADILHAS: (1) o app NAO remove os modais antigos do DOM - eles se empilham, entao
     querySelector('.modal.show') devolve o MAIS ANTIGO. Sempre usar o ultimo/novo.
     (2) o modal leva de 5s a 20s para chegar (consulta ao servidor). */
  /* (3) NAO usar '.modal.show': o Bootstrap so acrescenta .show quando o clique e do
     usuario. Clique via script deixa o modal como 'modal fade' - visivel, mas sem .show.
     Detectamos por visibilidade + texto, que cobre os dois casos. */
  const modais = () => [...document.querySelectorAll('.modal')]
    .filter(m => m.getClientRects().length && norm(m.innerText));
  const modal = () => { const m = modais().pop(); return m ? norm(m.innerText) : null; };
  const fechar = () => {
    let n = 0;
    modais().forEach(m => {
      const b = [...m.querySelectorAll('button')].find(x => /^(OK|Fechar|Cancelar|×)$/i.test(norm(x.innerText)));
      if (b) { b.click(); n++; } else { const q = m.querySelector('button'); if (q) { q.click(); n++; } }
    });
    return 'modais fechados: ' + n;
  };
  /* ver(i): fecha o que estiver aberto, abre o documento da linha i, espera o modal NOVO
     (polling ate ms, padrao 20s), devolve o teor e fecha. Retorna Promise. */
  const ver = (i, ms) => {
    fechar();
    const antes = new Set(modais());
    try { act(i, 'Visualizar'); } catch (e) { act(i, 0); }
    return new Promise(res => {
      const lim = Date.now() + (ms || 20000);
      const t = setInterval(() => {
        const novo = modais().find(m => !antes.has(m) && norm(m.innerText));
        if (novo) { clearInterval(t); const txt = norm(novo.innerText); fechar(); res(txt); }
        else if (Date.now() > lim) { clearInterval(t); fechar(); res('(timeout: modal nao abriu)'); }
      }, 500);
    });
  };
  /* varre varias linhas lendo o teor de cada uma; resultado acumulado em window.MCOUT.
     NAO retorna Promise util: o REPL do javascript_tool nao aguarda. Leia MCOUT depois. */
  const verVarias = (idxs, ms) => {
    window.MCOUT = [];
    (async () => {
      for (const i of idxs) {
        try { window.MCOUT.push({ i, teor: await ver(i, ms) }); }
        catch (e) { window.MCOUT.push({ i, erro: String(e) }); }
        await new Promise(r => setTimeout(r, 600));
      }
      window.MCOUT.push('FIM');
    })();
    return 'lendo ' + idxs.length + ' documentos -> leia window.MCOUT em ~'
      + Math.ceil(idxs.length * 8) + 's (o ultimo item vira "FIM")';
  };

  /* ---------- creditos ----------
     O saldo fica num no de texto puramente numerico dentro do bloco "<N> Plano <nome>" do header.
     Obrigatorio antes de qualquer acao que consuma credito: orcamento() -> autorizacao -> executar. */
  const creditos = () => {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) {
      const t = w.currentNode.nodeValue.trim();
      if (/^\d{1,7}$/.test(t)) {
        const p = w.currentNode.parentElement, avo = p && p.parentElement;
        if (avo && /plano/i.test(avo.innerText || '')) return +t;
      }
    }
    const m = norm(document.body.innerText).match(/(\d{1,7})\s+Plano/i);
    return m ? +m[1] : null;
  };
  /* orcamento(pred): quantas consultas a acao vai disparar e como fica o saldo.
     Use o retorno para PEDIR AUTORIZACAO ao usuario antes de executar. */
  const orcamento = pred => {
    const alvos = pred ? dump().filter(pred) : dump();
    const saldo = creditos();
    return {
      consultas: alvos.length,
      saldoAtual: saldo,
      saldoEstimadoDepois: saldo === null ? null : saldo - alvos.length,
      alvos: alvos.map(r => (r['Razao social'] || r['Razão social'] || r['Empresa'] || '(sem nome)'))
    };
  };

  const total = () => (document.body.innerText.match(/Total de (\d+) iten?s?/) || [, '?'])[1];
  const empresa = () => { const m = document.body.innerText.match(/Empresa:\s*(.+)/); return m ? norm(m[1]) : null; };

  return { norm, heads, rows, cells, dump, find, acts, act, botoes, check, desmarcar, bar, barList,
           filtro, filtros, modais, modal, fechar, ver, verVarias, creditos, orcamento, total, empresa, n: () => rows().length };
})();
'MC pronto | linhas=' + MC.n() + ' | total=' + MC.total();
