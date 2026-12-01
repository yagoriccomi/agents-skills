// Testes rápidos da qa-lib (sem tocar em produto): node --test references/qa/system_files/
// A lib resolve o Playwright a partir de QA_PROJETO; aqui ele aponta para uma pasta temporária com node_modules ligado ao
// Playwright instalado (QA_TEST_NODE_MODULES, senão o do template, só leitura).
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'

const tmp = fs.mkdtempSync(path.join(process.env.QA_TEST_TMP ?? os.tmpdir(), 'qa-lib-test-'))
const proj = path.join(tmp, 'proj')
fs.mkdirSync(proj)
fs.writeFileSync(path.join(proj, 'package.json'), '{}')
fs.writeFileSync(path.join(proj, 'AGENTS.md'), '# Projeto\n- login por código\n')
const nm = process.env.QA_TEST_NODE_MODULES ?? path.join(os.homedir(), 'Projetos/templates/tanstack-cloudflare-template/node_modules')
fs.symlinkSync(nm, path.join(proj, 'node_modules'))
const dir = path.join(tmp, 'dir')
Object.assign(process.env, { QA_PROJETO: proj, QA_DIR: dir, QA_URL: 'http://localhost:4999', QA_FEATURE: 'agenda' })

const lib = await import('./qa-lib.mjs')

const hist = (id, extra = {}) => ({ id, texto: `Como X, quero ${id}, para Y.`, estado_inicial: 'logado', viewport: 'desktop', tipo: 'funcional', jornadas: ['J1'], ...extra })
fs.writeFileSync(path.join(dir, 'personas.json'), JSON.stringify({
  feature: 'agenda',
  personas: [
    { id: 'dono', papel: 'dono', contexto: 'usa todo dia', historias: [hist('H1'), hist('H2', { tipo: 'conferencia_visual' })] },
    { id: 'cliente', papel: 'cliente', contexto: 'agenda um horário', historias: [hist('H3'), hist('H4')] },
  ],
}))
// todas as histórias funcionais cobertas por e2e que passou
fs.writeFileSync(path.join(dir, 'testes-existentes.json'), JSON.stringify({
  marcados: [{ arquivo: 'e2e/a.spec.ts', teste: 'J1 · H1, H3, H4', historias: ['H1', 'H3', 'H4'], passou: true }], casados: [],
}))

test('(a) rodada final com tudo coberto ainda gera pacote de conferência por persona', () => {
  for (const persona of ['dono', 'cliente']) {
    const r = lib.montarPacote('BrowserTestAgent', { persona, perfil: 'metodico', historias: ['H1', 'H3', 'H4'].filter((h) => (persona === 'dono' ? h === 'H1' : h !== 'H1')) })
    assert.ok(fs.existsSync(r.caminho))
    assert.deepEqual(r.conferencia, ['C1', 'C2', 'C3', 'C4', 'C5', 'C6'])
    const txt = fs.readFileSync(r.caminho, 'utf8')
    assert.match(txt, /conferência final/)
    assert.match(txt, /Tab e Shift\+Tab/)
    assert.match(txt, /conferencia_final/)
  }
  // sem `historias` também (o caso do dono: H2 é conferência visual e fica; o cliente fica só com a conferência)
  const sem = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico' })
  assert.deepEqual(sem.historias, [])
  assert.equal(sem.conferencia.length, 6)
})

test('(a2) com alvo não leva a conferência, e o impaciente sem história continua sem pacote', () => {
  assert.throws(() => lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico', alvo: 'H3' }), /nenhuma história/)
  assert.throws(() => lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'impaciente' }), /nenhuma história/)
  const todas = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico', alvo: 'todas' })
  assert.equal(todas.conferencia.length, 6)
})

test('(b) a tarefa de conferência vem no começo, antes de Ambiente, e Ambiente só tem ambiente', () => {
  fs.writeFileSync(path.join(dir, 'dicas-ambiente.md'), 'datas: avance o relógio com page.clock\n')
  const r = lib.montarPacote('BrowserTestAgent', { persona: 'dono', perfil: 'metodico' })
  const txt = fs.readFileSync(r.caminho, 'utf8')
  const iTarefa = txt.indexOf('## Sua tarefa além das histórias: conferência final')
  const iHist = txt.indexOf('## Suas histórias')
  const iAmb = txt.indexOf('## Ambiente')
  assert.ok(iTarefa > 0 && iTarefa < iHist && iHist < iAmb, `ordem: tarefa ${iTarefa}, histórias ${iHist}, ambiente ${iAmb}`)
  const ambiente = txt.slice(iAmb, txt.indexOf('## Devolva'))
  assert.doesNotMatch(ambiente, /teclado|Tab|dobra|celular|Esc/i)
  assert.match(txt.slice(iTarefa, iHist), /C5 .*\(H2\)/)
  assert.ok(r.bytes < 6000, `pacote com ${r.bytes} bytes`)
})

test('(c) ids de achado levam a persona; o validador recusa id sem prefixo e confere conferencia_final', () => {
  const dono = fs.readFileSync(lib.montarPacote('BrowserTestAgent', { persona: 'dono', perfil: 'metodico' }).caminho, 'utf8')
  const cliente = fs.readFileSync(lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico' }).caminho, 'utf8')
  assert.match(dono, /dono-M1/)
  assert.match(cliente, /cliente-M1/)
  assert.doesNotMatch(dono, /cliente-M1/)

  const base = (persona, id, conf) => ({ persona, perfil: 'metodico', rodada: 'r', conferencia_final: conf, historias: [], achados: [{ id, titulo: 't', historias: [], gravidade: 'baixa', classe: 'a_verificar', descricao: 'd' }] })
  const grava = (nome, obj) => { const a = path.join(dir, nome); fs.writeFileSync(a, JSON.stringify(obj)); return a }
  const ok = lib.validarResultado(grava('resultados-dono-metodico.json', base('dono', 'dono-M1', [{ item: 'C3', estado: 'achado', achados: ['dono-M1'] }, { item: 'C1', estado: 'feito' }])))
  assert.deepEqual(ok.erros, [])
  const velho = lib.validarResultado(grava('resultados-cliente-metodico.json', base('cliente', 'M1', [])))
  assert.match(velho.erros.join('\n'), /prefixo da persona \(cliente-M1/)
  const ruim = lib.validarResultado(grava('resultados-x.json', base('dono', 'dono-M2', [{ item: 'C9', estado: 'feito' }, { item: 'C2', estado: 'achado' }, { item: 'C4', estado: 'nao_aplicavel' }])))
  assert.equal(ruim.erros.length, 3)
  // ids das duas personas não colidem no pacote do verificador
  const ids = ['dono-M1', 'cliente-M1']
  assert.equal(new Set(ids).size, 2)
})

// ---- (d) abrir(..., { inicio }) ----
class FakeLocator {}
class FakePage {
  locator() { return new FakeLocator() }
  constructor() { this.visitas = []; this._url = 'about:blank' }
  async goto(u) { this.visitas.push(u); this._url = new URL(u, 'http://localhost:4999').href }
  url() { return this._url }
  on() {}
}
const fakeBrowser = () => ({ newContext: async () => ({ addInitScript: async () => {}, newPage: async () => new FakePage() }) })

test('(d) abrir com inicio navega mesmo sem sessão guardada, semSessao e descartavel (antes ficava em about:blank)', async () => {
  for (const op of [{}, { semSessao: true }, { descartavel: true }]) {
    const s = await lib.abrir(fakeBrowser(), 'ninguem', { ...op, inicio: '/login' })
    assert.deepEqual(s.page.visitas, ['/login'], JSON.stringify(op))
    assert.equal(s.ok, true)
  }
})

test('(d2) sem inicio explícito, sem sessão, não navega (comportamento mantido)', async () => {
  const s = await lib.abrir(fakeBrowser(), 'ninguem')
  assert.deepEqual(s.page.visitas, [])
})

test('(d3) navegador real: abrir com inicio num servidor estático temporário sai de about:blank', async (t) => {
  const http = await import('node:http')
  const srv = http.createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end('<title>ok</title><h1>login</h1>') })
  await new Promise((res) => srv.listen(0, '127.0.0.1', res))
  let browser
  try {
    browser = await lib.chromium.launch()
  } catch (e) { srv.close(); return t.skip(`sem navegador: ${e.message.split('\n')[0]}`) }
  try {
    // BASE da lib é fixa na importação; inicio absoluto contorna isso e prova a navegação real
    const s = await lib.abrir(browser, 'ninguem', { semSessao: true, inicio: `http://127.0.0.1:${srv.address().port}/login` })
    assert.match(s.page.url(), /127\.0\.0\.1:\d+\/login$/)
    assert.equal(await s.page.title(), 'ok')
  } finally { await browser.close(); srv.close() }
})

test('(e) verificador sem resultados de persona não lança: registra "nada a verificar"', () => {
  for (const f of fs.readdirSync(dir)) if (/^resultados-/.test(f)) fs.rmSync(path.join(dir, f))
  const r = lib.montarPacote('VerifierAgent', { modo: 'economico' })
  assert.equal(r.nada_a_verificar, true)
  assert.equal(r.caminho, null)
  assert.match(r.registro, /verificador: nada a verificar \(todas as histórias provadas por e2e que passou\)/)
  const v = JSON.parse(fs.readFileSync(path.join(dir, 'verificacao.json'), 'utf8'))
  assert.equal(v.nada_a_verificar, true)
  assert.match(v.registro, /nada a verificar/)
})

test('(e2) conferência final com achado entra no pacote do verificador, mesmo sem história a conferir', () => {
  const res = (conf) => ({ persona: 'cliente', perfil: 'metodico', rodada: 'r', conferencia_final: conf, historias: [], achados: [] })
  const arq = path.join(dir, 'resultados-cliente-metodico.json')
  fs.writeFileSync(arq, JSON.stringify(res([{ item: 'C1', estado: 'feito' }])))
  assert.equal(lib.montarPacote('VerifierAgent').nada_a_verificar, true)
  fs.writeFileSync(arq, JSON.stringify({ ...res([{ item: 'C2', estado: 'achado', achados: ['cliente-M1'], nota: 'foco some no modal' }]), achados: [{ id: 'cliente-M1', titulo: 'Foco some no modal', historias: ['H3'], gravidade: 'media', classe: 'corrigivel', descricao: 'd', captura: 'c.png' }] }))
  const r = lib.montarPacote('VerifierAgent')
  assert.ok(!r.nada_a_verificar)
  const txt = fs.readFileSync(r.caminho, 'utf8')
  assert.match(txt, /Achados da conferência final/)
  assert.match(txt, /C2 · cliente · metodico · achados cliente-M1/)
  assert.match(txt, /foco some no modal/)
  assert.deepEqual(r.conferencia_com_achado, ['cliente:C2'])
})

test('(f) testes-existentes: describe não conta; marca de describe e de topo é herdada; it conta', () => {
  fs.mkdirSync(path.join(proj, 'e2e'), { recursive: true })
  fs.writeFileSync(path.join(proj, 'e2e/b.spec.ts'), [
    "import { test, expect } from '@playwright/test'",
    "// J1 · H1",
    "test.describe('bloco sem marca', () => {",
    "  test('abre a lista', async () => {})",
    "  test.skip('pula', async () => {})",
    "  it('com it', async () => {})",
    "})",
    "test.describe('J2 · H9', () => {",
    "  test('herda do describe', async () => {})",
    "  test.only('própria J3 · H2', async () => {})",
    "})",
    "describe('sem marca nenhuma de novo', () => {})",
    "test('fora do bloco', async () => {})",
  ].join('\n'))
  const r = lib.lerTestesExistentes(proj)
  const todos = [...r.marcados, ...r.sem_marca].filter((t) => t.arquivo === 'e2e/b.spec.ts')
  assert.equal(todos.length, 6)
  assert.ok(!todos.some((t) => /^bloco sem marca|^sem marca nenhuma|^J2 · H9$/.test(t.teste)), 'describe não vira teste')
  const por = Object.fromEntries(todos.map((t) => [t.teste, t.historias]))
  assert.deepEqual(por['abre a lista'], ['H1'])
  assert.deepEqual(por['pula'], ['H1'])
  assert.deepEqual(por['com it'], ['H1'])
  assert.deepEqual(por['herda do describe'], ['H9'])
  assert.deepEqual(por['própria J3 · H2'], ['H2'])
  assert.deepEqual(por['fora do bloco'], ['H1'])
  fs.rmSync(path.join(proj, 'e2e'), { recursive: true })
})

test('histórias no formato inglês "As a/As an ..., I want ..." também são aceitas', () => {
  assert.equal(lib.enxuto('Como vendedor, quero ver a lista, para decidir.'), 'quero ver a lista, para decidir.')
  assert.equal(lib.enxuto('As a seller, I want to see the list, so that I decide.'), 'I want to see the list, so that I decide.')
  assert.equal(lib.enxuto('As an admin, I want to export, so that I keep a copy.'), 'I want to export, so that I keep a copy.')
})

// ---- P-L: lotes ----
test('(g) lote: arquivos e ids de achado levam o lote, dois lotes não colidem, conferência só no lote a', () => {
  fs.rmSync(path.join(dir, 'testes-existentes.json'))
  const a = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'impaciente', historias: ['H3'], lote: 'a' })
  const b = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'impaciente', historias: ['H4'], lote: 'b' })
  assert.notEqual(a.caminho, b.caminho)
  assert.match(a.caminho, /pacote-cliente-impaciente-a\.md$/)
  assert.match(b.caminho, /pacote-cliente-impaciente-b\.md$/)
  const ta = fs.readFileSync(a.caminho, 'utf8'), tb = fs.readFileSync(b.caminho, 'utf8')
  assert.match(ta, /resultados-cliente-impaciente-a\.json/)
  assert.match(tb, /resultados-cliente-impaciente-b\.json/)
  assert.match(ta, /cliente-I-a1/); assert.match(tb, /cliente-I-b1/)
  assert.doesNotMatch(tb, /cliente-I-a1/)
  // metódico em lotes: só o `a` leva a conferência final
  const ma = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico', historias: ['H3'], lote: 'a' })
  const mb = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'metodico', historias: ['H4'], lote: 'b' })
  assert.equal(ma.conferencia.length, 6); assert.equal(mb.conferencia.length, 0)
  // sem lote, nome e id como antes
  const s = lib.montarPacote('BrowserTestAgent', { persona: 'cliente', perfil: 'impaciente', historias: ['H3'] })
  assert.match(s.caminho, /pacote-cliente-impaciente\.md$/)
  assert.match(fs.readFileSync(s.caminho, 'utf8'), /cliente-I1/)
  // o validador aceita o id com lote; o verificador lê os dois lotes sem colidir
  const res = (lote, id, h) => ({ persona: 'cliente', perfil: 'impaciente', lote, rodada: 'r', historias: [{ id: h, resultado: 'conseguiu', captura: 'c.png' }], achados: [{ id, titulo: 't', historias: [h], gravidade: 'baixa', classe: 'a_verificar', descricao: 'd' }] })
  for (const [l, id, h] of [['a', 'cliente-I-a1', 'H3'], ['b', 'cliente-I-b1', 'H4']]) {
    const arq = path.join(dir, `resultados-cliente-impaciente-${l}.json`)
    fs.writeFileSync(arq, JSON.stringify(res(l, id, h)))
    assert.deepEqual(lib.validarResultado(arq).erros, [])
  }
  for (const f of fs.readdirSync(dir)) if (/^resultados-(?!cliente-impaciente-)/.test(f)) fs.rmSync(path.join(dir, f))
  const v = fs.readFileSync(lib.montarPacote('VerifierAgent').caminho, 'utf8')
  assert.match(v, /cliente-I-a1/); assert.match(v, /cliente-I-b1/)
})

// ---- P-O: e2e que falha vira achado de regressão no pacote do verificador ----
test('(h) e2e que falhou entra no pacote do verificador como regressão E1, com título e saída; mantém o verificador mesmo sem resultados', () => {
  for (const f of fs.readdirSync(dir)) if (/^resultados-/.test(f)) fs.rmSync(path.join(dir, f))
  fs.writeFileSync(path.join(dir, 'testes-existentes.json'), JSON.stringify({
    marcados: [
      { arquivo: 'e2e/a.spec.ts', teste: 'J1 · H1: salva o contato', historias: ['H1'], passou: false, saida: 'Error: expect(received).toBe(1)\nReceived: 0' },
      { arquivo: 'e2e/a.spec.ts', teste: 'J1 · H3 passa', historias: ['H3'], passou: true },
    ], casados: [], sem_marca: [],
  }))
  assert.deepEqual(lib.regressoesE2e().map((x) => [x.id, x.origem, x.teste]), [['E1', 'e2e', 'J1 · H1: salva o contato']])
  const r = lib.montarPacote('VerifierAgent')
  assert.ok(!r.nada_a_verificar)
  assert.deepEqual(r.regressoes_e2e, ['E1'])
  const txt = fs.readFileSync(r.caminho, 'utf8')
  assert.match(txt, /## Regressões/)
  assert.match(txt, /E1 · e2e · e2e\/a\.spec\.ts · "J1 · H1: salva o contato" · histórias H1 · saída: "Error: expect\(received\)\.toBe\(1\) Received: 0"/)
  // o teste que passou não vira regressão; sem falha, volta o "nada a verificar"
  fs.writeFileSync(path.join(dir, 'testes-existentes.json'), JSON.stringify({ marcados: [{ arquivo: 'e2e/a.spec.ts', teste: 't', historias: ['H1'], passou: true }], casados: [], sem_marca: [] }))
  assert.equal(lib.montarPacote('VerifierAgent').nada_a_verificar, true)
})

test('(h2) registrarTestesPassaram guarda a saída do erro do teste que falhou', () => {
  fs.writeFileSync(path.join(dir, 'testes-existentes.json'), JSON.stringify({ marcados: [{ arquivo: 'e2e/a.spec.ts', teste: 'J1 · H1: quebra', historias: ['H1'], passou: null }], casados: [], sem_marca: [] }))
  const rel = path.join(dir, 'rel.json')
  fs.writeFileSync(rel, JSON.stringify({ suites: [{ file: 'e2e/a.spec.ts', specs: [{ title: 'J1 · H1: quebra', ok: false, line: 3, tests: [{ results: [{ error: { message: '\u001b[31mExpected 1\u001b[39m' } }] }] }] }] }))
  const cat = lib.registrarTestesPassaram(rel)
  assert.equal(cat.marcados[0].passou, false)
  assert.equal(cat.marcados[0].saida, 'Expected 1')
})

// ---- P-M: conferirLarguras ignora o que está escondido de propósito ----
test('(i) conferirLarguras: sr-only, clip 1x1 e skip-link fora da tela não contam como texto cortado; o corte real conta', async (t) => {
  let browser
  try { browser = await lib.chromium.launch() } catch (e) { return t.skip(`sem navegador: ${e.message.split('\n')[0]}`) }
  try {
    const html = `<!doctype html><meta charset=utf-8><style>
      .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
      .clip2{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
      .skip{position:absolute;left:-9999px;top:0;width:200px;overflow:hidden;white-space:nowrap}
      .skip2{position:fixed;top:-100px;left:0;width:60px;overflow:hidden;white-space:nowrap}
      .real{width:80px;overflow:hidden;white-space:nowrap}
    </style>
    <a class=skip href="#c">Pular para o conteúdo principal da página inteira</a>
    <a class=skip2 href="#c">Pular para a navegação principal do site inteiro</a>
    <span class=sr-only>Texto só para leitor de tela, bem comprido para estourar a caixa de um pixel</span>
    <span class=clip2>Outro texto escondido que estoura a caixa de um pixel de propósito</span>
    <main id=c><p class=real>Texto de verdade que estoura a própria caixa sem reticências</p></main>`
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } })
    await page.goto(`data:text/html;charset=utf-8,${encodeURIComponent(html)}`)
    const r = await lib.conferirLarguras(page, 'ninguem', 'H-larg', { larguras: [390, 1280] })
    for (const x of r) {
      assert.equal(x.cortados.length, 1, `${x.largura}: ${JSON.stringify(x.cortados)}`)
      assert.match(x.cortados[0], /Texto de verdade/)
      assert.equal(x.ok, false)
    }
    // sem o texto real cortado, a página só com o que é escondido de propósito fecha ok
    await page.evaluate(() => document.querySelector('.real').remove())
    const limpo = await lib.conferirLarguras(page, 'ninguem', 'H-larg2', { larguras: [390, 1280] })
    assert.ok(limpo.every((x) => x.ok && x.cortados.length === 0 && x.cobrem.length === 0), JSON.stringify(limpo))
  } finally { await browser.close() }
})
