// Ajudantes do /qa para o Playwright do próprio projeto.
// Tudo o que a lib grava vai para FORA do projeto (padrão ~/.cache/qa-v9/<projeto>/<feature>/): gravar em
// .scratch/ durante a rodada reinicia o `vite dev` e derruba a navegação. Copie este arquivo para essa pasta
// (ou importe do plugin) e rode os roteiros com `QA_PROJETO` apontando a raiz do projeto (ou ela como diretório atual):
//   import { chromium, abrir, entrar, agir, asserir, observar, historia, conferirContexto, capturar, trilha } from './qa-lib.mjs'
// O `chromium` vem da lib (Playwright do projeto, resolvido da raiz dele): nunca importe `@playwright/test` no roteiro.
// Formatos de persona, trilha e resultado: system_files/Esquemas.md (contrato único).
//
// Variáveis:
//   QA_URL      endereço do servidor local (padrão http://localhost:3000)
//   QA_FEATURE  nome da feature (padrão "jornadas"); QA_PROJETO  raiz do projeto (padrão: pasta atual)
//   QA_DIR      pasta de trabalho (padrão ~/.cache/qa-v9/<projeto>/<feature>)
//   QA_LOG      log do `vite dev` (padrão QA_DIR/dev.log)
//   QA_RODADA   id da rodada, o MESMO em todos os processos dela (padrão: hora do processo)
//   QA_ESPACO_LOGIN_S  força o espaço entre logins, em segundos
//
// Persona: o objeto de personas.json (`id`, `conta_de_teste.email`). Vale também `{ id, email }`.
// Funções (detalhe em PlaywrightNavegador.md): abrir, entrar, agir, historia, asserir, asserirAcabamento,
//   observar, alvoDeToque, areaClicavel, conferirLarguras, assinatura, capturar, conferirContexto,
//   recarregarEConferir, trilha, lerCodigo, esperarHidratacao, esperarServidor, limpar, snapshot, html, montarPacote, resumirAgents, lerTestesExistentes, registrarTestesPassaram, historiasCobertas, validarResultado, cliqueDuplo, cliquesEmSequencia, chromium, devices.
import crypto from 'node:crypto'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'

export const RAIZ = process.env.QA_PROJETO ?? process.cwd()
// O Playwright é o do PROJETO, resolvido a partir da raiz dele (QA_PROJETO, ou a pasta atual), NUNCA da pasta do roteiro:
// os roteiros moram em DIR (fora do projeto) e dali `@playwright/test` não resolve. Por isso a lib exporta `chromium`
// (e `devices`) já resolvidos, e os roteiros importam SÓ da lib, jamais de `@playwright/test`.
let pw
try {
  pw = createRequire(path.join(RAIZ, 'package.json'))('@playwright/test')
} catch (e) {
  throw new Error(`@playwright/test não resolve a partir de ${RAIZ}. Defina QA_PROJETO com a raiz do projeto (a que tem node_modules/@playwright/test) ou rode com ela como diretório atual. (${e.code ?? e.message})`)
}
export const chromium = pw.chromium
export const devices = pw.devices

const slug = (s) => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
export const BASE = process.env.QA_URL ?? 'http://localhost:3000'
export const DIR = process.env.QA_DIR ?? path.join(os.homedir(), '.cache/qa-v9', slug(path.basename(RAIZ)), slug(process.env.QA_FEATURE ?? 'jornadas'))
const LOG = process.env.QA_LOG ?? path.join(DIR, 'dev.log')
for (const sub of ['capturas', 'trilhas', 'sessoes']) fs.mkdirSync(path.join(DIR, sub), { recursive: true })

// RODADA identifica a rodada inteira (todos os processos dela, com QA_RODADA); EXECUCAO, este processo node.
// A trilha guarda TODAS as execuções da rodada: ninguém precisa filtrar pela última.
export const EXECUCAO = new Date().toISOString()
export const RODADA = process.env.QA_RODADA ?? EXECUCAO

const esperar = (ms) => new Promise((r) => setTimeout(r, ms))

// ---------- sem caminho de código na frente do agente ----------

// O dev do template põe `data-tsd-source="/src/..."` nos elementos; o Playwright o imprime nas mensagens de
// erro (strict mode) e em outerHTML. O agente de navegador não pode ver código: tudo passa por aqui.
export const limpar = (t) =>
  String(t ?? '')
    .replace(/\s*data-tsd-[\w-]*=("[^"]*"|'[^']*')/g, '')
    .replace(/\/?\bsrc\/[\w.\-/]+\.(?:tsx?|jsx?|mjs)(?::\d+){0,2}/g, '[caminho de código removido]')
export const snapshot = async (page) => limpar(await page.locator('body').ariaSnapshot())
export const html = async (locator) => limpar(await locator.evaluate((el) => el.outerHTML))
const limparErro = (e) => {
  if (e && typeof e === 'object') {
    try { if (e.message) e.message = limpar(e.message) } catch {}
    try { if (e.stack) e.stack = limpar(e.stack) } catch {}
  }
  return e
}

// ---------- persona (formato de Esquemas.md) ----------

export const idDe = (p) => (typeof p === 'string' ? p : (p?.id ?? p?.persona))
export const emailDe = (p) => p?.conta_de_teste?.email ?? p?.email

// ---------- trilha: um evento por linha ----------

let escritorAtual = null
const escrever = (arq) => (registro) =>
  fs.appendFileSync(arq, `${JSON.stringify({ t: new Date().toISOString(), rodada: RODADA, execucao: EXECUCAO, ...registro })}\n`)

// Cria o registrador da trilha <persona>-<perfil>.jsonl e o deixa como trilha corrente:
// `asserir()`, `observar()` e `entrar()` escrevem nela sem precisar receber o registrador.
export function trilha(persona, perfil) {
  const arq = path.join(DIR, 'trilhas', `${slug(idDe(persona))}-${slug(perfil)}.jsonl`)
  const reg = escrever(arq)
  escritorAtual = reg
  return reg
}

const emitir = (sessao, registro) => (sessao?.registrar ?? escritorAtual)?.(registro)

// Asserção: `ok` vem SÓ da condição. Nunca é forçada a passar, nunca lança.
// Devolve um OBJETO { ok, descricao, esperado?, obtido? }, já no formato de `assercoes[]` do resultado.
// Atenção: o objeto é sempre "verdadeiro" num `if`; use `.ok`.
export function asserir(condicao, descricao, detalhes = {}) {
  const r = { descricao, ...detalhes, ok: Boolean(condicao) }
  escritorAtual?.({ tipo: 'asserir', ...r })
  return r
}

// Asserção de ACABAMENTO (tamanho de alvo, cor, espaçamento): não derruba a história. Vai para
// `achados_de_acabamento` do resultado, com a medida usada (`medida`), nunca para `assercoes`.
export function asserirAcabamento(condicao, descricao, detalhes = {}) {
  const r = { descricao, ...detalhes, ok: Boolean(condicao), acabamento: true }
  escritorAtual?.({ tipo: 'asserir', ...r })
  return r
}

// Nota sem asserção (não entra em `assercoes` do resultado).
export function observar(texto) {
  escritorAtual?.({ tipo: 'observacao', texto: limpar(texto) })
}

// Roda uma história de um LOTE (um processo node por persona e perfil, várias histórias, o navegador
// aberto o tempo todo). Erro ou Travou numa história não derruba as outras: fica na trilha e na devolução.
export async function historia(id, fazer) {
  escritorAtual?.({ tipo: 'historia', evento: 'inicio', id })
  try {
    const valor = await fazer()
    escritorAtual?.({ tipo: 'historia', evento: 'fim', id, ok: true })
    return { id, ok: true, valor }
  } catch (e) {
    const erro = limpar(e?.message ?? e).slice(0, 300)
    escritorAtual?.({ tipo: 'historia', evento: 'erro', id, ok: false, travou: e instanceof Travou, erro })
    return { id, ok: false, travou: e instanceof Travou, erro }
  }
}

// Espera o servidor responder (macOS não tem `timeout`): laço curto, devolve true/false.
export async function esperarServidor(url = BASE, limiteMs = 90_000) {
  const fim = Date.now() + limiteMs
  while (Date.now() < fim) {
    try { const r = await fetch(url); if (r.status < 500) return true } catch {}
    await esperar(2000)
  }
  return false
}

// ---------- login por código ----------

// Lê o log do servidor até aparecer `[auth] código de login para <email>: <6 dígitos>`.
// Pega a ÚLTIMA linha daquele e-mail (um reenvio gera outro código).
export async function lerCodigo(email, { desde = 0, limiteMs = 20_000 } = {}) {
  if (!fs.existsSync(LOG)) {
    throw new Error(`Log do servidor não existe em ${LOG}. Suba o dev server com a saída redirecionada para esse arquivo.`)
  }
  const esc = email.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const re = new RegExp(`\\[auth\\] código de login para ${esc}: (\\d{6})`, 'g')
  const fim = Date.now() + limiteMs
  while (Date.now() < fim) {
    const texto = fs.readFileSync(LOG, 'utf8').slice(desde)
    const todos = [...texto.matchAll(re)]
    if (todos.length) return todos.at(-1)[1]
    await esperar(250)
  }
  throw new Error(`O código para ${email} não apareceu em ${LOG} em ${limiteMs / 1000} s.`)
}

// O SSR entrega o HTML antes de o React assumir. Um fill cedo demais some.
export async function esperarHidratacao(locator, timeout = 45_000) {
  // Em dev o Vite pode recarregar a página no meio (dependências otimizadas): tenta de novo.
  for (let tentativa = 1; ; tentativa++) {
    try {
      await locator.waitFor({ timeout })
      await locator.evaluate(
        (el) => new Promise((ok) => {
          const ver = () => (Object.keys(el).some((k) => k.startsWith('__reactProps')) ? ok() : setTimeout(ver, 100))
          ver()
        }),
        undefined,
        { timeout },
      )
      return
    } catch (e) {
      if (tentativa >= 3 || !/context was destroyed|navigation/i.test(String(e.message))) throw e
    }
  }
}

// ---------- limite de login e espaçamento (em arquivo) ----------

// Cada login gasta 2 POSTs em /api/auth/*. O limite real vem do projeto: se existe
// src/lib/auth-rate-limit.ts, lê `limit`/`period` dele ou, como o template faz, do binding
// de rate limit em wrangler.jsonc (`"simple": { "limit": 5, "period": 60 }`).
// Espaço = 5 x período / limite (2 POSTs por login, com folga de 2,5x): 5 por 60 s dá 60 s.
// Sem o arquivo de limite: 60 s.
export function limiteDeLogin() {
  const raiz = process.env.QA_PROJETO ?? process.cwd()
  const arq = path.join(raiz, 'src/lib/auth-rate-limit.ts')
  const padrao = { limite: null, periodo: null, fonte: null, ms: 60_000 }
  if (process.env.QA_ESPACO_LOGIN_S) return { ...padrao, fonte: 'QA_ESPACO_LOGIN_S', ms: Number(process.env.QA_ESPACO_LOGIN_S) * 1000 }
  if (!fs.existsSync(arq)) return padrao
  const le = (txt) => {
    const l = /limit['"]?\s*[:=]\s*(\d+)/.exec(txt)
    const p = /period['"]?\s*[:=]\s*(\d+)/.exec(txt)
    return l && p ? { limite: Number(l[1]), periodo: Number(p[1]) } : null
  }
  let achado = le(fs.readFileSync(arq, 'utf8'))
  let fonte = 'src/lib/auth-rate-limit.ts'
  if (!achado) {
    for (const nome of ['wrangler.jsonc', 'wrangler.json']) {
      const w = path.join(raiz, nome)
      if (!fs.existsSync(w)) continue
      const bloco = /"ratelimits"[\s\S]*?\]/.exec(fs.readFileSync(w, 'utf8'))?.[0]
      achado = bloco ? le(bloco) : null
      if (achado) { fonte = nome; break }
    }
  }
  if (!achado || !achado.limite) return padrao
  return { ...achado, fonte, ms: Math.max(10_000, Math.ceil((5 * achado.periodo * 1000) / achado.limite)) }
}

// O último login fica em arquivo: cada roteiro node é um processo novo e a memória zeraria.
export const ARQ_ULTIMO = path.join(DIR, '.ultimo-login')
const lerUltimo = () => { try { return Number(fs.readFileSync(ARQ_ULTIMO, 'utf8')) || 0 } catch { return 0 } }

// ---------- overlays de desenvolvimento ----------

// O Devtools do TanStack (botão flutuante) cobre abas e botões no celular e aparece nas capturas.
const CSS_SEM_OVERLAY = `
[data-testid="tanstack_devtools"], #tanstack-devtools, .tsqd-parent-container, .tsqd-open-btn-container,
[class*="tsqd-"], [class*="tanstack-devtools"], [aria-label*="TanStack"], [aria-label*="Tanstack"],
[aria-label="Open TanStack Devtools"], [aria-label="Open Tanstack query devtools"],
vite-error-overlay { display: none !important; visibility: hidden !important; pointer-events: none !important; }`

const ESCONDER = (css) => {
  const aplicar = () => {
    // O script de início roda antes de existir <html>: sem ele, espera o observador chamar de novo.
    if (!document.documentElement) return
    if (!document.getElementById('qa-sem-overlay')) {
      const s = document.createElement('style')
      s.id = 'qa-sem-overlay'
      s.textContent = css
      ;(document.head ?? document.documentElement).appendChild(s)
    }
    // Devtools que vive em shadow root: o host é um filho direto do body com testid/classe própria.
    for (const el of document.querySelectorAll('body > div')) {
      if (el.shadowRoot && /devtools|tsqd/i.test(`${el.className} ${el.id} ${el.getAttribute('data-testid') ?? ''}`)) {
        el.style.setProperty('display', 'none', 'important')
      }
    }
  }
  // A hidratação do React pode apagar o <style>: o observador o recoloca.
  new MutationObserver(aplicar).observe(document, { childList: true, subtree: true })
  aplicar()
}

// ---------- Locator: sem código nas mensagens e clique em botão desabilitado ----------

const METODOS = ['click', 'dblclick', 'fill', 'check', 'uncheck', 'hover', 'press', 'pressSequentially', 'selectOption', 'focus', 'blur', 'tap',
  'textContent', 'innerText', 'innerHTML', 'inputValue', 'getAttribute', 'waitFor', 'boundingBox', 'scrollIntoViewIfNeeded', 'evaluate', 'ariaSnapshot']
// Um clique em botão desabilitado esperaria 30 s em silêncio: aqui falha em 3 s, dizendo o motivo.
const ESPERA_DESABILITADO_MS = 3000

function envolverLocator(page) {
  const proto = Object.getPrototypeOf(page.locator('html'))
  if (proto.__qa) return
  proto.__qa = true
  for (const nome of METODOS) {
    const original = proto[nome]
    if (typeof original !== 'function') continue
    proto[nome] = async function (...args) {
      try {
        if (nome === 'click' && !(args[0]?.timeout || args[0]?.force) && (await this.count()) === 1) {
          const fim = Date.now() + ESPERA_DESABILITADO_MS
          while ((await this.isDisabled({ timeout: 500 }).catch(() => false)) && Date.now() < fim) await esperar(200)
          if (await this.isDisabled({ timeout: 500 }).catch(() => false)) {
            throw new Error(`click: ${limpar(String(this))} está desabilitado há ${ESPERA_DESABILITADO_MS / 1000} s (a tela impede o clique; não é seletor errado). Veja o que o habilita ou passe { timeout }.`)
          }
        }
        return await original.apply(this, args)
      } catch (e) {
        throw limparErro(e)
      }
    }
  }
  // O mesmo para os atalhos da Page (page.click, page.fill...): a mensagem de erro também mostra o HTML.
  const pp = Object.getPrototypeOf(page)
  for (const nome of ['click', 'dblclick', 'fill', 'check', 'hover', 'press', 'type', 'textContent', 'innerText', 'innerHTML', 'inputValue', 'waitForSelector', 'selectOption']) {
    const original = pp[nome]
    if (typeof original !== 'function') continue
    pp[nome] = async function (...args) { try { return await original.apply(this, args) } catch (e) { throw limparErro(e) } }
  }
}

// ---------- contexto e sessão ----------

// Abre um contexto.
//  - Sessão guardada (sessoes/<sessaoId>.json, padrão o id da persona) é carregada e CONFERIDA:
//    abre `inicio` e, se caiu em /login, devolve { ok: false, sessaoMorta: true, motivo } em vez de seguir.
//    Quem recebe ok:false não julga história nenhuma: o resultado é `bloqueado` (ou refaz o login).
//  - `semSessao`: contexto limpo, sem carregar nada (guard, redirect).
//  - `descartavel`: contexto limpo cuja sessão NUNCA é guardada. É onde roda a história de "sair".
//  - `sessaoId`: outro arquivo de sessão (o verificador usa o dele: sessaoId: 'verificador').
//  - `perfil`: cria a trilha <persona>-<perfil>.jsonl e a deixa em `sessao.registrar`.
export async function abrir(browser, persona, opcoesAbrir = {}) {
  const { celular = false, semSessao = false, descartavel = false, sessaoId, perfil, inicio = '/app', verificar = true } = opcoesAbrir
  // `inicio` passado de propósito navega SEMPRE (antes só navegava com sessão guardada e conferida: sem sessão, descartável ou
  // semSessao a aba ficava em about:blank). Sem `inicio`, o padrão /app só vale para conferir a sessão guardada.
  const inicioExplicito = opcoesAbrir.inicio !== undefined
  const arq = path.join(DIR, 'sessoes', `${slug(sessaoId ?? idDe(persona))}.json`)
  const opcoes = celular ? { ...devices['iPhone 13'] } : { viewport: { width: 1280, height: 800 } }
  const carregar = !semSessao && !descartavel && fs.existsSync(arq)
  const context = await browser.newContext({ baseURL: BASE, ...opcoes, ...(carregar ? { storageState: arq } : {}) })
  await context.addInitScript(ESCONDER, CSS_SEM_OVERLAY)
  const page = await context.newPage()
  envolverLocator(page)
  const erros = []
  page.on('pageerror', (e) => erros.push(limpar(`pageerror: ${e.message}`)))
  page.on('console', (m) => m.type() === 'error' && erros.push(limpar(`console: ${m.text()}`)))
  const registrar = perfil ? trilha(persona, perfil) : escritorAtual
  const sessao = { context, page, erros, arquivoSessao: arq, registrar, descartavel, ok: true, sessaoMorta: false }

  const irParaInicio = () => page.goto(inicio, { waitUntil: 'domcontentloaded', timeout: 60_000 })
  if (descartavel) {
    if (inicioExplicito) await irParaInicio()
    emitir(sessao, { tipo: 'sessao', evento: 'descartavel' })
  } else if (carregar && verificar) {
    await irParaInicio()
    if (/^\/login/.test(new URL(page.url()).pathname) && !/^\/login/.test(inicio)) {
      const motivo = `a sessão guardada em ${path.basename(arq)} está morta: ${inicio} foi para ${new URL(page.url()).pathname}`
      emitir(sessao, { tipo: 'sessao', evento: 'morta', motivo })
      return { ...sessao, ok: false, sessaoMorta: true, motivo }
    }
    emitir(sessao, { tipo: 'sessao', evento: 'reaproveitada' })
  } else {
    if (inicioExplicito) await irParaInicio()
    emitir(sessao, { tipo: 'sessao', evento: carregar ? 'reaproveitada' : 'nova' })
  }
  return sessao
}

// Login por código, começando de QUALQUER rota (`inicio`, padrão /app; use /login?redirect=... para testar o redirect).
// Já logado: não pede código de novo. Registra na trilha "pedir código" e "entrar" em separado.
// Espaça os pedidos de código (ver limiteDeLogin; o último login fica em arquivo).
// Em sessão descartável a sessão não é guardada.
// `impaciente: true` (perfil impaciente): não espera hidratar, aperta Enter e Continuar com o e-mail vazio, digita o
// e-mail cedo demais e tenta um código errado antes do certo. Devolve em `impaciente` o que a tela fez em cada caso.
export async function entrar(sessao, persona, { inicio = '/app', guardarSessao, esperaMs, registrar, impaciente = false } = {}) {
  const { page, context, arquivoSessao } = sessao
  const guardar = guardarSessao ?? !sessao.descartavel
  const reg = registrar ?? sessao.registrar ?? escritorAtual
  const email = emailDe(persona)
  if (!email) throw new Error('A persona não tem conta_de_teste.email (veja Esquemas.md).')
  await page.goto(inicio)
  if (!/^\/login/.test(new URL(page.url()).pathname)) return { reaproveitou: true, ok: true }

  const espera = lerUltimo() + (esperaMs ?? limiteDeLogin().ms) - Date.now()
  if (espera > 0) await esperar(espera)
  fs.writeFileSync(ARQ_ULTIMO, String(Date.now()))
  const desde = fs.existsSync(LOG) ? fs.statSync(LOG).size : 0

  const campoEmail = page.getByPlaceholder('voce@exemplo.com')
  const campoCodigo = page.getByPlaceholder('000000')
  const botaoEmail = page.getByRole('button', { name: 'Continuar com e-mail' })
  const imp = {}
  const naTela = async () => limpar((await page.locator('body').innerText().catch(() => '')).replace(/\s+/g, ' ').slice(0, 200))
  if (impaciente) {
    await campoEmail.waitFor({ timeout: 45_000 })
    await campoEmail.press('Enter').catch(() => {})
    await page.waitForTimeout(400)
    imp.enterVazio = { aindaNoLogin: /^\/login/.test(new URL(page.url()).pathname), semCodigo: (await campoCodigo.count()) === 0, tela: await naTela() }
    if (!/^\/login/.test(new URL(page.url()).pathname) || !(await campoEmail.count())) await page.goto(inicio)
    await campoEmail.fill(email)
    await botaoEmail.click().catch(() => {})
    imp.emailCedoDemais = { codigoApareceu: await campoCodigo.waitFor({ timeout: 4000 }).then(() => true, () => false) }
    if (!imp.emailCedoDemais.codigoApareceu) {
      reg?.({ tipo: 'observacao', texto: 'impaciente: o e-mail digitado antes de hidratar sumiu ou o envio não andou; refazendo com a tela hidratada' })
      await page.goto(inicio)
    }
  }
  try {
    if (!(impaciente && imp.emailCedoDemais.codigoApareceu)) {
      await esperarHidratacao(campoEmail)
      await campoEmail.fill(email)
      await botaoEmail.click()
    }
    await campoCodigo.waitFor({ timeout: 20_000 })
    reg?.({ tipo: 'login', etapa: 'pedir_codigo', url: page.url(), ok: true })
  } catch (e) {
    reg?.({ tipo: 'login', etapa: 'pedir_codigo', url: page.url(), ok: false, erro: e.message.slice(0, 200) })
    throw e
  }
  try {
    const codigo = await lerCodigo(email, { desde })
    if (impaciente) {
      await campoCodigo.fill('000000')
      await page.getByRole('button', { name: 'Entrar', exact: true }).click()
      await page.waitForTimeout(800)
      imp.codigoErrado = { aindaNoLogin: /^\/login/.test(new URL(page.url()).pathname), tela: await naTela() }
      await campoCodigo.fill(codigo)
    } else await campoCodigo.fill(codigo)
    await page.getByRole('button', { name: 'Entrar', exact: true }).click()
    await page.waitForURL((u) => !/^\/login/.test(u.pathname), { timeout: 30_000 })
    reg?.({ tipo: 'login', etapa: 'entrar', url: page.url(), ok: true })
  } catch (e) {
    reg?.({ tipo: 'login', etapa: 'entrar', url: page.url(), ok: false, erro: e.message.slice(0, 200) })
    throw e
  }
  if (guardar) await context.storageState({ path: arquivoSessao })
  if (impaciente) reg?.({ tipo: 'observacao', texto: `impaciente no login: ${JSON.stringify(imp)}` })
  return { reaproveitou: false, ok: true, ...(impaciente ? { impaciente: imp } : {}) }
}

// ---------- captura, conferência ----------

const estiloAplicado = new WeakSet()
async function esconderOverlays(page) {
  if (!estiloAplicado.has(page)) {
    await page.addStyleTag({ content: CSS_SEM_OVERLAY }).catch(() => {})
    estiloAplicado.add(page)
  }
}

export async function capturar(page, persona, historia, rotulo) {
  const arq = path.join(DIR, 'capturas', `${slug(idDe(persona))}-${slug(historia)}-${slug(rotulo)}.png`)
  await esconderOverlays(page)
  await page.screenshot({ path: arq, fullPage: true })
  return arq
}

// Assinatura do estado da tela: mudou alguma coisa depois da ação?
// Além de URL e texto: aria-pressed/expanded/checked/selected/current, classe `dark` (e data-theme)
// no <html>, valor de cada campo (senha só pelo tamanho) e o elemento com foco.
export async function assinatura(page) {
  const estado = await page
    .evaluate(() => {
      const nome = (el) => `${el.tagName.toLowerCase()}#${el.id}[${el.getAttribute('name') ?? ''}|${el.getAttribute('aria-label') ?? ''}|${(el.textContent ?? '').trim().slice(0, 40)}]`
      const html = document.documentElement
      const atributos = ['aria-pressed', 'aria-expanded', 'aria-checked', 'aria-selected', 'aria-current', 'aria-disabled', 'data-state']
      const aria = [...document.querySelectorAll(atributos.map((a) => `[${a}]`).join(','))]
        .map((el) => `${nome(el)}:${atributos.map((a) => el.getAttribute(a) ?? '').join(',')}`)
      const campos = [...document.querySelectorAll('input,textarea,select')].map((el) => {
        const v = el.type === 'password' ? '*'.repeat(el.value.length) : el.type === 'checkbox' || el.type === 'radio' ? String(el.checked) : el.value
        return `${nome(el)}=${v}${el.disabled ? '!d' : ''}`
      })
      const botoes = [...document.querySelectorAll('button[disabled]')].map(nome)
      const foco = document.activeElement && document.activeElement !== document.body ? nome(document.activeElement) : ''
      return {
        texto: document.body.innerText.slice(0, 5000),
        dark: html.classList.contains('dark'),
        tema: html.getAttribute('data-theme') ?? '',
        aria, campos, botoes, foco,
      }
    })
    .catch(() => ({ texto: '' }))
  return crypto.createHash('sha1').update(`${page.url()}|${JSON.stringify(estado)}`).digest('hex').slice(0, 12)
}

// Trava (c): antes de julgar, confira que está logado, na página certa e NA CONTA CERTA. Devolve { ok, motivo, via? }.
// Se ok for false, o resultado da história é "bloqueado", nunca "falhou".
// Com `emailVisivel` (o e-mail da conta de teste), a prova da conta vale NESTA ORDEM, a primeira que servir:
//   1. `email`          o e-mail está visível na tela;
//   2. `nome-da-conta`  `nomeConta` está visível na tela;
//   3. `sessao`         a PÁGINA chama a rota de sessão do projeto (`rotaSessao`, padrão `/api/auth/get-session`, a do
//                       Better Auth do template: vale em qualquer projeto do template) e o e-mail devolvido é o esperado.
// Se a rota responde com OUTRO e-mail: falha na hora (conta errada), sem tentar nada mais fraco. `soNoMenu: true` (e-mail só
// no menu do avatar) só acrescenta, se nada acima provar a conta, o botão/link "Sair" (`botao-sair`), que NÃO prova a conta,
// só que há alguém logado. `viaSessao: false` desliga o passo 3.
export async function conferirContexto(page, { caminho, logado = true, emailVisivel, nomeConta, soNoMenu = false, rotaSessao = '/api/auth/get-session', viaSessao = true } = {}) {
  const url = new URL(page.url())
  if (logado && /^\/login/.test(url.pathname)) return { ok: false, motivo: `caiu em ${url.pathname}: sessão perdida` }
  if (caminho && !(caminho instanceof RegExp ? caminho.test(url.pathname) : url.pathname === caminho)) {
    return { ok: false, motivo: `estava em ${url.pathname}, esperado ${caminho}` }
  }
  if (emailVisivel) {
    if ((await page.getByText(emailVisivel).count()) > 0) return { ok: true, via: 'email' }
    if (nomeConta && (await page.getByText(nomeConta).count()) > 0) return { ok: true, via: 'nome-da-conta' }
    let sessaoIndisponivel = null
    if (viaSessao) {
      const r = await page
        .evaluate(async (rota) => {
          try {
            const resp = await fetch(rota, { credentials: 'include', headers: { accept: 'application/json' } })
            if (!resp.ok) return { status: resp.status }
            const j = await resp.json().catch(() => null)
            return { status: resp.status, email: j?.user?.email ?? j?.data?.user?.email ?? null }
          } catch (e) { return { erro: String(e?.message ?? e) } }
        }, rotaSessao)
        .catch((e) => ({ erro: String(e?.message ?? e) }))
      if (r.email) {
        if (r.email.toLowerCase() === emailVisivel.toLowerCase()) return { ok: true, via: 'sessao' }
        return { ok: false, motivo: `a sessão (${rotaSessao}) é de outra conta: ${r.email}, esperado ${emailVisivel}` }
      }
      sessaoIndisponivel = r.status === 200 ? `${rotaSessao} respondeu sem usuário (sem sessão)` : `${rotaSessao} indisponível (${r.status ?? r.erro})`
    }
    const sair = page.getByRole('button', { name: /^sair$/i }).or(page.getByRole('link', { name: /^sair$/i })).or(page.getByRole('menuitem', { name: /^sair$/i }))
    if (soNoMenu && !nomeConta && (await sair.count()) > 0) return { ok: true, via: 'botao-sair' }
    return { ok: false, motivo: `o e-mail ${emailVisivel} não aparece na tela${nomeConta ? ', nem o nome da conta' : ''}${sessaoIndisponivel ? ` e ${sessaoIndisponivel}` : ''}: pode ser outra conta` }
  }
  return { ok: true }
}

// Dado salvo: recarrega de verdade e confere de novo.
// `conferir` é uma função (page) => Promise<{ ok, obtido }> que lê o DOM.
export async function recarregarEConferir(page, conferir) {
  await page.reload({ waitUntil: 'domcontentloaded' })
  await page.waitForLoadState('networkidle').catch(() => {})
  return conferir(page)
}

// ---------- cliques do perfil impaciente ----------

// Clique duplo de verdade: dois mousedown/mouseup em seguida (dblclick do Playwright). É o PADRÃO do impaciente.
export const cliqueDuplo = (locator, opcoes) => locator.dblclick(opcoes)

// Cliques REAIS em sequência rápida (padrão do impaciente, ao lado do clique duplo): cada um passa pela checagem de ação do
// Playwright, como o de uma pessoa. Se o botão desabilita depois do primeiro, os seguintes falham rápido e isso é o
// comportamento certo (proteção funcionando): não é erro. Devolve quantos cliques entraram de fato.
export async function cliquesEmSequencia(locator, n = 3, { intervaloMs = 40, timeout = 400 } = {}) {
  let entraram = 0
  for (let i = 0; i < n; i++) {
    try { await locator.click({ timeout, noWaitAfter: true }); entraram++ } catch { /* botão desabilitou ou saiu: proteção */ }
    if (intervaloMs) await locator.page().waitForTimeout(intervaloMs)
  }
  return entraram
}

// SONDA SINTÉTICA, fora do uso padrão: N `el.click()` no MESMO tick de JavaScript, algo que nenhuma pessoa faz. Mede se o
// código aguenta chamada repetida antes de o React desabilitar o botão, NÃO se o app duplica o envio. Na medição de
// 15/11/2026 deu "3 registros" onde cliques reais deram 1 (falso positivo, alto). Por isso: só com `sondaSintetica: true` em
// `agir()`, rotulada como sintética na trilha, e o achado de duplicidade só vale se REPRODUZIR com clique real
// (`cliqueDuplo` ou `cliquesEmSequencia`).
export const cliquesNoMesmoTick = (locator, n = 3) =>
  locator.evaluate((el, vezes) => { for (let i = 0; i < vezes; i++) el.click() }, n)

// ---------- ação com detector de travamento (trava d) ----------

// Executa `fazer(page, { cliqueDuplo, cliquesEmSequencia, cliquesNoMesmoTick? })` (o último só com `sondaSintetica: true`), registra na trilha e conta repetições
// SEM mudança de estado. A 3ª execução seguida da mesma ação sem a assinatura mudar lança Travou
// (a 1ª e a 2ª passam): mude de abordagem ou pare. Não tente a quarta.
// Devolve { ok: true, descricao, mudou, url, cliques? }. Erro dentro de `fazer` é lançado (já sem caminho de código);
// com `{ lancar: false }` volta como { ok: false, erro }. `espera` (ms, padrão 400): o impaciente usa ~50.
export class Travou extends Error {}
const repeticoes = new Map()
export async function agir(page, registrar, descricao, fazer, { espera = 400, lancar = true, sondaSintetica = false } = {}) {
  const reg = registrar ?? escritorAtual
  const antes = await assinatura(page)
  let cliques = 0
  let sintetico = false
  const ferramentas = {
    cliqueDuplo: (loc, o) => { cliques += 2; return cliqueDuplo(loc, o) },
    cliquesEmSequencia: async (loc, n = 3, o) => { const e = await cliquesEmSequencia(loc, n, o); cliques += e; return e },
  }
  if (sondaSintetica) {
    ferramentas.cliquesNoMesmoTick = (loc, n = 3) => { cliques += n; sintetico = true; return cliquesNoMesmoTick(loc, n) }
  } else {
    ferramentas.cliquesNoMesmoTick = () => { throw new Error('cliquesNoMesmoTick é sonda sintética: só com agir(..., { sondaSintetica: true }); o padrão é cliqueDuplo e cliquesEmSequencia') }
  }
  let erro
  try { await fazer(page, ferramentas) } catch (e) { erro = limparErro(e) }
  await page.waitForTimeout(espera)
  const depois = await assinatura(page)
  const chave = `${descricao}@${antes}`
  const n = depois === antes ? (repeticoes.get(chave) ?? 0) + 1 : 0
  repeticoes.set(chave, n)
  const r = { ok: !erro, descricao, mudou: depois !== antes, url: page.url(), ...(cliques ? { cliques } : {}), ...(sintetico ? { sintetico: true } : {}), ...(erro ? { erro: erro.message.slice(0, 200) } : {}) }
  reg?.({ tipo: 'acao', acao: descricao, url: r.url, mudou: r.mudou, ...(cliques ? { cliques } : {}), ...(sintetico ? { sintetico: true } : {}), ...(erro ? { erro: r.erro } : {}) })
  if (n >= 3) throw new Travou(`"${descricao}" repetida 3 vezes sem mudar a tela`)
  if (erro && lancar) throw erro
  return r
}

// ---------- medidas de tela ----------

// Área clicável REAL de um elemento: varre com elementFromPoint a partir do centro, então inclui padding e
// ::after que ampliam o alvo (a caixa visível não). Devolve { largura, altura } em px.
export async function areaClicavel(locator, limite = 120) {
  await locator.scrollIntoViewIfNeeded()
  return locator.evaluate((el, max) => {
    const r = el.getBoundingClientRect()
    const cx = Math.round(r.left + r.width / 2), cy = Math.round(r.top + r.height / 2)
    const bate = (x, y) => { const t = document.elementFromPoint(x, y); return !!t && el.contains(t) }
    if (!bate(cx, cy)) return { largura: 0, altura: 0, motivo: 'o centro está coberto por outro elemento' }
    const ate = (dx, dy) => { let i = 0; while (i < max && bate(cx + dx * (i + 1), cy + dy * (i + 1))) i++; return i }
    return { largura: ate(-1, 0) + ate(1, 0) + 1, altura: ate(0, -1) + ate(0, 1) + 1 }
  }, limite)
}

// Alvo de toque: asserção de ACABAMENTO pela área clicável real (não derruba a história).
export async function alvoDeToque(locator, descricao, minimo = 44) {
  const a = await areaClicavel(locator)
  return asserirAcabamento(Math.min(a.largura, a.altura) >= minimo, descricao, {
    esperado: `>= ${minimo}px`, obtido: `${a.largura}x${a.altura}px`, medida: 'area clicavel (elementFromPoint: inclui padding e ::after)',
  })
}

// Larguras do protocolo de celular da v9, além da padrão: só para ver CORTE, COBERTURA e DIVISÃO.
// Por largura devolve { largura, ok, corteDaPagina, culpados, cortados, cobrem, dividem, captura? }:
//  - corteDaPagina / culpados: a página rola na horizontal sem ter pedido (sem `overflow-x: auto|scroll` em html/body);
//  - cortados: texto que estoura a própria caixa (overflow hidden|clip) SEM reticências nem line-clamp;
//  - cobrem: um elemento SOBRE outro (as caixas se sobrepõem de verdade: botões/campos ou regiões da tela);
//  - dividem: layout LADO A LADO que ESPREME uma região de texto abaixo de `colunaMinima` px (só de 768 px para cima).
// `ok` = sem corte, sem texto cortado e sem cobertura. `dividem` NÃO derruba o `ok` (divisão pode ser o desenho): quem
// sabe o que a spec manda ("cobre" ou "divide") confere o campo certo. Ignora de propósito: rolagem horizontal declarada
// (`overflow-x: auto|scroll`), carrossel (`scroll-snap-type`, role/classe carousel|swiper|embla|slider|snap-x), texto com
// reticências, elemento fora da área visível do seu recorte, elemento escondido de propósito (só para leitor de tela: clip/clip-path de 1 px, 1x1 absoluto, `sr-only`/`visually-hidden`; link de pular fora da tela até o foco), e diferença de até 1 px (`TOLERANCIA_PX`).
export const LARGURAS = [320, 390, 768, 1024, 1280, 1440]
export const TOLERANCIA_PX = 1
export async function conferirLarguras(page, persona, historia, { larguras = LARGURAS, colunaMinima = 320 } = {}) {
  const original = page.viewportSize()
  const saida = []
  for (const largura of larguras) {
    await page.setViewportSize({ width: largura, height: original?.height ?? 800 })
    await page.waitForTimeout(300)
    const m = await page.evaluate(({ tol, colMin }) => {
      const cs = (el) => getComputedStyle(el)
      const nome = (el) => `${el.tagName.toLowerCase()}[${(el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30)}]`
      // Escondido DE PROPÓSITO (só para leitor de tela, ou "pular para o conteúdo" fora da tela até receber foco): não é texto
      // cortado nem controle sobreposto. O elemento ou um ancestral: clip/clip-path de 1 px, absoluto/fixo de 1x1, classe
      // sr-only/visually-hidden, ou inteiro fora da tela para cima/esquerda (onde a página não rola).
      const SR = /(^|[\s_-])(sr-only|visually-?hidden|screen-reader-text|assistive-text)([\s_-]|$)/i
      const escondido = (el) => {
        for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
          const c = cs(e), r = e.getBoundingClientRect()
          if (SR.test(String(e.className?.baseVal ?? e.className ?? ''))) return true
          if (c.clip && c.clip !== 'auto' && (c.clip.match(/-?[\d.]+/g) ?? []).every((n) => Math.abs(Number(n)) <= 1)) return true
          if (/inset\(\s*(50|100)%/.test(c.clipPath ?? '')) return true
          if ((c.position === 'absolute' || c.position === 'fixed') && r.width <= 1 && r.height <= 1) return true
          if (r.right + window.scrollX <= 0 || r.bottom + window.scrollY <= 0) return true
        }
        return false
      }
      const visivel = (el) => { const r = el.getBoundingClientRect(); const c = cs(el); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none' && Number(c.opacity) > 0 && !escondido(el) }
      const rolaDeProposito = (c) => /auto|scroll/.test(c.overflowX) || (c.scrollSnapType && c.scrollSnapType !== 'none')
      const carrossel = (el) => /carousel|swiper|embla|slider|snap-x|scroll-snap/i.test(`${el.className?.baseVal ?? el.className} ${el.getAttribute('role') ?? ''} ${el.getAttribute('aria-roledescription') ?? ''}`)
      // O elemento está dentro de uma faixa que rola na horizontal de propósito (ele mesmo ou um ancestral)?
      const emFaixa = (el) => { for (let e = el; e && e !== document.documentElement; e = e.parentElement) { if (rolaDeProposito(cs(e)) || carrossel(e)) return true } return false }
      // Retângulo visível: a caixa recortada pelos ancestrais que cortam e pela janela.
      const recorte = (el) => {
        const r = el.getBoundingClientRect()
        let { left, top, right, bottom } = r
        for (let e = el.parentElement; e && e !== document.documentElement; e = e.parentElement) {
          const c = cs(e)
          if (c.position === 'fixed') break
          if (c.overflowX !== 'visible' || c.overflowY !== 'visible') {
            const p = e.getBoundingClientRect()
            if (c.overflowX !== 'visible') { left = Math.max(left, p.left); right = Math.min(right, p.right) }
            if (c.overflowY !== 'visible') { top = Math.max(top, p.top); bottom = Math.min(bottom, p.bottom) }
          }
        }
        left = Math.max(left, 0); right = Math.min(right, window.innerWidth); top = Math.max(top, 0)
        return right - left > 0 && bottom - top > 0 ? { left, top, right, bottom } : null
      }
      const inter = (x, y) => ({ w: Math.min(x.right, y.right) - Math.max(x.left, y.left), h: Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) })

      // 1. Corte da página: rola na horizontal sem ter pedido.
      const raiz = [document.documentElement, document.body].map(cs)
      const paginaRolaDeProposito = raiz.some((c) => /auto|scroll/.test(c.overflowX))
      const corteDaPagina = !paginaRolaDeProposito && document.documentElement.scrollWidth > window.innerWidth + tol
      const culpados = corteDaPagina
        ? [...document.querySelectorAll('body *')].filter((el) => visivel(el) && !emFaixa(el) && el.getBoundingClientRect().right > window.innerWidth + tol
          && cs(el).position !== 'fixed').slice(0, 6).map(nome)
        : []

      // 2. Texto cortado: estoura a própria caixa, sem reticências nem line-clamp, fora de faixa que rola.
      const cortados = [...document.querySelectorAll('body *')].filter((el) => {
        if (!visivel(el) || !(el.textContent ?? '').trim() || emFaixa(el)) return false
        // folha de texto, ou caixa cujos filhos são todos em linha (span, a, strong...): o texto é dela
        if ([...el.children].some((f) => !/^inline/.test(cs(f).display))) return false
        const c = cs(el)
        if (!/hidden|clip/.test(c.overflowX) || el.scrollWidth <= el.clientWidth + tol) return false
        if (c.textOverflow === 'ellipsis' || /ellipsis/.test(c.textOverflow)) return false
        if ((c.webkitLineClamp && c.webkitLineClamp !== 'none') || c.display === '-webkit-box') return false
        return true
      }).slice(0, 8).map(nome)

      // 3. Um elemento SOBRE outro: controles (retângulos já recortados) e regiões da tela.
      const cobrem = []
      const itens = [...document.querySelectorAll('a,button,input,select,textarea,[role=button],[role=tab]')].filter((el) => visivel(el) && recorte(el)).slice(0, 80)
      for (let i = 0; i < itens.length; i++) for (let j = i + 1; j < itens.length; j++) {
        const a = itens[i], b = itens[j]
        if (a.contains(b) || b.contains(a)) continue
        // Compara as linhas de cada um (getClientRects): link em linha que quebra em duas linhas tem uma caixa envolvente
        // que "cobre" o vizinho sem tocar nele.
        const ra = recorte(a), rb = recorte(b)
        const partes = (el, r) => [...el.getClientRects()].map((q) => ({ left: Math.max(q.left, r.left), right: Math.min(q.right, r.right), top: Math.max(q.top, r.top), bottom: Math.min(q.bottom, r.bottom) }))
        const bate = partes(a, ra).some((x) => partes(b, rb).some((y) => { const { w, h } = inter(x, y); return w > 4 && h > 4 }))
        if (bate) cobrem.push(`${nome(a)} x ${nome(b)}`)
      }
      const REGIAO = 'main,aside,section,nav,article,[role=main],[role=complementary],[role=dialog],[role=region],[role=navigation]'
      const regioes = [...document.querySelectorAll(REGIAO)].filter((el) => visivel(el) && recorte(el) && el.getBoundingClientRect().width >= 120
        && el.getBoundingClientRect().height >= 120 && (el.innerText ?? '').trim().length > 20).slice(0, 40)
      const dividem = []
      for (let i = 0; i < regioes.length; i++) for (let j = i + 1; j < regioes.length; j++) {
        const a = regioes[i], b = regioes[j]
        if (a.contains(b) || b.contains(a)) continue
        const x = recorte(a), y = recorte(b)
        const { w, h } = inter(x, y)
        if (w > 4 && h > 4) {
          const [em_cima, embaixo] = (Number(cs(a).zIndex) || 0) >= (Number(cs(b).zIndex) || 0) && cs(a).position !== 'static' ? [a, b] : [b, a]
          cobrem.push(`${nome(em_cima)} cobre ${nome(embaixo)}`)
        } else if (window.innerWidth >= 768 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > 0.5 * Math.min(x.bottom - x.top, y.bottom - y.top)
          && (Math.abs(x.right - y.left) <= 2 || Math.abs(y.right - x.left) <= 2)) {
          // lado a lado: espreme quando a coluna de texto (não é navegação) fica abaixo do mínimo legível
          for (const el of [a, b]) {
            const l = el.getBoundingClientRect().width
            const papel = `${el.tagName} ${el.getAttribute('role') ?? ''}`.toLowerCase()
            if (l < colMin && !/nav|navigation/.test(papel)) dividem.push(`${nome(el)} ficou com ${Math.round(l)}px ao lado de ${nome(el === a ? b : a)}`)
          }
        }
      }
      return { corteDaPagina, culpados, cortados, cobrem: [...new Set(cobrem)].slice(0, 8), dividem: [...new Set(dividem)].slice(0, 8) }
    }, { tol: TOLERANCIA_PX, colMin: colunaMinima })
    const ok = !m.corteDaPagina && !m.cortados.length && !m.cobrem.length
    const r = { largura, ok, ...m }
    if (!ok || m.dividem.length) r.captura = await capturar(page, persona, historia, `largura-${largura}`)
    escritorAtual?.({ tipo: 'largura', historia, ...r })
    saida.push(r)
  }
  if (original) await page.setViewportSize(original)
  return saida
}

// ---------- testes que os tickets já escreveram ----------

// Marca de um teste: `J2 · H10, H12` no título, no comentário logo acima ou no comentário do topo do arquivo.
// `J2 · H11 (parcial: só "Hoje")` marca cobertura parcial: a história NÃO conta como provada; a persona confere o resto.
const PARCIAL = String.raw`(?:\s*\(\s*parcial[^)]*\))?`
const MARCA = new RegExp(String.raw`\bJ(\d+)\s*·\s*(H\d+${PARCIAL}(?:\s*(?:,|e|\/)\s*H\d+${PARCIAL})*)`, 'g')
const marcasDe = (texto) => {
  const jornadas = new Set(), historias = new Set(), parciais = new Map()
  for (const m of String(texto).matchAll(MARCA)) {
    jornadas.add(`J${m[1]}`)
    for (const h of m[2].matchAll(/(H\d+)(\s*\(\s*parcial\s*:?([^)]*)\))?/g)) {
      if (h[2]) parciais.set(h[1], h[3].trim() || 'parte da história')
      else historias.add(h[1])
    }
  }
  for (const h of historias) parciais.delete(h)
  return { jornadas: [...jornadas], historias: [...historias], parciais: Object.fromEntries(parciais) }
}
const temMarca = (m) => m.historias.length > 0 || Object.keys(m.parciais ?? {}).length > 0
const ARQ_TESTES = () => path.join(DIR, 'testes-existentes.json')

// Lê os specs de `e2e/` do projeto e separa: `marcados` (título ou comentário citam jornada e histórias) e `sem_marca`.
// A marca do topo do arquivo vale para os testes dele que não têm marca própria. Grava DIR/testes-existentes.json,
// guardando `passou` e `casados` (testes que o orquestrador casou à mão) de uma leitura anterior.
export function lerTestesExistentes(raiz = RAIZ) {
  const base = path.join(raiz, 'e2e')
  const arquivos = []
  const andar = (d) => {
    if (!fs.existsSync(d)) return
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      if (e.name === 'node_modules' || e.name.startsWith('.')) continue
      const c = path.join(d, e.name)
      if (e.isDirectory()) andar(c)
      else if (/\.(spec|test)\.[cm]?[jt]sx?$/.test(e.name)) arquivos.push(c)
    }
  }
  andar(base)
  const antes = fs.existsSync(ARQ_TESTES()) ? JSON.parse(fs.readFileSync(ARQ_TESTES(), 'utf8')) : {}
  const passouAntes = new Map([...(antes.marcados ?? []), ...(antes.sem_marca ?? [])].map((t) => [`${t.arquivo}::${t.teste}`, t.passou]))
  const marcados = [], sem_marca = []
  for (const arq of arquivos) {
    const rel = path.relative(raiz, arq)
    const linhas = fs.readFileSync(arq, 'utf8').split('\n')
    const topo = marcasDe(linhas.slice(0, 15).filter((l) => /^\s*(\/\/|\/?\*)/.test(l)).join('\n'))
    const acimaDe = (i) => {
      const acima = []
      for (let k = i - 1; k >= 0 && k >= i - 3 && /^\s*(\/\/|\/?\*)/.test(linhas[k]); k--) acima.push(linhas[k])
      return acima.join('\n')
    }
    // Só `test(`, `test.only(`, `test.skip(`... e `it(` contam como teste; `describe` não conta, mas a marca dele vale para os
    // testes dentro dele (pela indentação: o bloco acaba na primeira linha com indentação menor ou igual à do describe).
    const describes = []
    linhas.forEach((l, i) => {
      if (!l.trim()) return
      const ind = l.match(/^\s*/)[0].length
      while (describes.length && ind <= describes[describes.length - 1].ind) describes.pop()
      const d = l.match(/\b(?:test\.)?describe(?:\.\w+)?\(\s*(['"`])(.*?)\1/)
      if (d) { describes.push({ ind, marca: marcasDe(`${d[2]}\n${acimaDe(i)}`) }); return }
      const m = l.match(/\b(?:test|it)(?:\.(?:only|skip|fixme|fail|slow))?\(\s*(['"`])(.*?)\1/)
      if (!m) return
      let marca = marcasDe(`${m[2]}\n${acimaDe(i)}`)
      for (let k = describes.length - 1; k >= 0 && !temMarca(marca); k--) marca = describes[k].marca
      if (!temMarca(marca)) marca = topo
      const reg = { arquivo: rel, teste: m[2], linha: i + 1, passou: passouAntes.get(`${rel}::${m[2]}`) ?? null }
      if (temMarca(marca)) marcados.push({ ...reg, ...marca })
      else sem_marca.push(reg)
    })
  }
  const r = { lido_em: new Date().toISOString(), marcados, sem_marca, casados: antes.casados ?? [] }
  fs.mkdirSync(DIR, { recursive: true })
  fs.writeFileSync(ARQ_TESTES(), JSON.stringify(r, null, 1))
  return r
}

// Lê o relatório JSON do Playwright mesmo com texto antes (o global-setup imprime a migração no stdout). Prefira gravar
// em arquivo: `PLAYWRIGHT_JSON_OUTPUT_NAME=rel.json npx playwright test --reporter=json`. Se vier lixo na frente, procura
// o `{` que abre o objeto do relatório (o primeiro, em início de linha ou do texto, a partir do qual o JSON fecha).
export function lerRelatorioJson(arq) {
  const txt = fs.readFileSync(arq, 'utf8')
  try { return JSON.parse(txt) } catch { /* texto antes: procura o objeto */ }
  for (const m of txt.matchAll(/(^|\n)\{/g)) {
    const ini = m.index + m[1].length
    try { const r = JSON.parse(txt.slice(ini)); if (r && (r.suites || r.config)) return r } catch { /* próximo */ }
  }
  throw new Error(`${arq}: não achei o JSON do relatório do Playwright (rode com PLAYWRIGHT_JSON_OUTPUT_NAME=<arquivo> e --reporter=json)`)
}

// Título de template (`Worker: cabeçalhos em ${path}`) vira padrão: cada `${...}` casa qualquer texto.
const casaTitulo = (fonte, expandido) => {
  if (fonte === expandido) return true
  if (!fonte.includes('${')) return false
  const re = fonte.split(/\$\{[^}]*\}/).map((x) => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('.+')
  return new RegExp(`^${re}$`).test(expandido)
}

// Grava `passou` a partir do relatório JSON do Playwright, por arquivo e título (template: por padrão ou por arquivo+linha).
export function registrarTestesPassaram(arqRelatorio) {
  const rel = lerRelatorioJson(arqRelatorio)
  const res = []
  const andar = (su, arq) => {
    for (const sp of su.specs ?? []) {
      // Saída do erro (sem cores ANSI), para o achado de regressão quando o e2e falha.
      const erro = (sp.tests ?? []).flatMap((t) => t.results ?? []).map((r) => r.error?.message ?? r.errors?.[0]?.message).find(Boolean)
      res.push({ f: path.normalize(sp.file ?? arq ?? su.file ?? ''), ti: sp.title, linha: sp.line, ok: sp.ok === true, saida: erro ? String(erro).replace(/\x1b\[[0-9;]*m/g, '').trim().slice(0, 600) : null })
    }
    for (const f of su.suites ?? []) andar(f, f.file ?? arq)
  }
  for (const su of rel.suites ?? []) andar(su, su.file)
  const cat = fs.existsSync(ARQ_TESTES()) ? JSON.parse(fs.readFileSync(ARQ_TESTES(), 'utf8')) : lerTestesExistentes()
  const mesmoArq = (t, f) => t.arquivo.endsWith(f) || f.endsWith(t.arquivo) || path.basename(f) === path.basename(t.arquivo)
  const acha = (t) => {
    const doArq = res.filter((r) => mesmoArq(t, r.f))
    const r = doArq.find((x) => x.ti === t.teste) ?? doArq.find((x) => casaTitulo(t.teste, x.ti)) ?? (t.linha ? doArq.find((x) => x.linha === t.linha) : undefined)
    return r ?? null
  }
  for (const t of [...cat.marcados, ...cat.sem_marca]) {
    const r = acha(t)
    t.passou = r ? r.ok : null
    if (r && !r.ok && r.saida) t.saida = r.saida
    else delete t.saida
  }
  fs.writeFileSync(ARQ_TESTES(), JSON.stringify(cat, null, 1))
  return cat
}

// Histórias que um teste que PASSOU prova (marcado ou casado pelo orquestrador). Elas valem como prova do perfil metódico:
// a persona não as refaz e a cristalização não gera teste para elas. Conferência visual nunca entra (teste não a prova).
export function historiasCobertas() {
  if (!fs.existsSync(ARQ_TESTES())) return new Map()
  const cat = JSON.parse(fs.readFileSync(ARQ_TESTES(), 'utf8'))
  const m = new Map()
  for (const t of [...(cat.marcados ?? []), ...(cat.casados ?? [])]) {
    if (t.passou !== true) continue
    for (const h of t.historias ?? []) if (!m.has(h)) m.set(h, `${t.arquivo} · ${t.teste}`)
  }
  return m
}

// Histórias que um teste que passou prova só em parte (marca `H11 (parcial: ...)`): continuam na conta da persona.
export function historiasParciais() {
  const m = new Map()
  if (!fs.existsSync(ARQ_TESTES())) return m
  const cat = JSON.parse(fs.readFileSync(ARQ_TESTES(), 'utf8'))
  for (const t of [...(cat.marcados ?? []), ...(cat.casados ?? [])]) {
    if (t.passou !== true) continue
    for (const [h, o] of Object.entries(t.parciais ?? {})) if (!m.has(h)) m.set(h, o)
  }
  return m
}

// ---------- esquema, na gravação ----------

export const RESULTADOS = ['conseguiu', 'conseguiu_com_dificuldade', 'cumprida_assercao_falhou', 'nao_conseguiu', 'bloqueado', 'nao_testavel_por_desenho', 'defeito_do_plugin']
export const CLASSES = ['corrigivel', 'trade_off', 'falso_positivo', 'a_verificar', 'limite_da_conferencia', 'defeito_do_plugin', 'cobertura_ausente']
export const GRAVIDADES = ['critica', 'alta', 'media', 'baixa']
// Conferência final (rodada sem alvo): tarefa da persona além das histórias, marcada item a item em `conferencia_final`.
export const CONFERENCIA_ESTADOS = ['feito', 'achado', 'nao_aplicavel']
export const CONFERENCIA_ITENS = [
  ['C1', 'Telas: abra TODAS as telas, menus e modais da sua área, inclusive o que fica abaixo da dobra (role até o fim).'],
  ['C2', 'Estados: vazio, carregando, erro e preenchido, onde a tela tiver.'],
  ['C3', 'Teclado: Tab e Shift+Tab percorrem tudo na ordem certa, o foco é visível, Esc fecha menu e modal, o foco volta a quem abriu.'],
  ['C4', 'Conteúdo extremo: texto muito longo, campo vazio, muitos itens, acentos e símbolos.'],
  ['C5', 'Histórias de conferência visual (as marcadas "visual"): desktop e celular, larguras.'],
  ['C6', 'Celular (abrir(..., { celular: true })): as mesmas telas, sem corte, com alvo de toque usável.'],
]
export const VEREDITOS = ['confirmado', 'confirmado_app_falhou', 'contradito', 'nao_confirmado', 'nao_amostrado']

// Confere um resultados-*.json ou o verificacao.json contra o Esquemas.md. Devolve { erros[], corrigidos[] }.
// `trade_off` sem `decisao_do_projeto` (linha do AGENTS.md ou da spec) vira `a_verificar`; classe fora do esquema também:
// com `{ corrigir: true }` a lib regrava o arquivo (o texto original fica no fim de `descricao` ou `motivo`). O resto só é erro.
export function validarResultado(arquivo, { corrigir = false } = {}) {
  const j = JSON.parse(fs.readFileSync(arquivo, 'utf8'))
  const erros = [], corrigidos = []
  const nome = path.basename(arquivo)
  const achados = j.achados ?? []
  for (const a of achados) {
    const onde = `${nome} · achado ${a.id}`
    if (!GRAVIDADES.includes(a.gravidade)) erros.push(`${onde}: gravidade "${a.gravidade}" fora do esquema (${GRAVIDADES.join(', ')})`)
    const campo = j.entradas ? 'motivo' : 'descricao'
    if (!CLASSES.includes(a.classe)) {
      erros.push(`${onde}: classe "${a.classe}" fora do esquema (${CLASSES.join(', ')})`)
      if (corrigir) { corrigidos.push(`${onde}: ${a.classe} -> a_verificar`); a[campo] = `${a[campo] ?? ''} [classe proposta fora do esquema: ${a.classe}]`.trim(); a.classe = 'a_verificar' }
    } else if (a.classe === 'trade_off' && !String(a.decisao_do_projeto ?? '').trim()) {
      erros.push(`${onde}: trade_off sem decisao_do_projeto (cite a linha do AGENTS.md ou da spec)`)
      if (corrigir) { corrigidos.push(`${onde}: trade_off sem decisão registrada -> a_verificar`); a[campo] = `${a[campo] ?? ''} [proposto como trade_off sem decisão registrada]`.trim(); a.classe = 'a_verificar' }
    }
  }
  if (j.persona && !j.entradas) {
    const pref = `${slug(j.persona)}-`
    for (const a of achados) if (!String(a.id ?? '').startsWith(pref)) erros.push(`${nome} · achado ${a.id}: o id leva o prefixo da persona (${pref}M1, ${pref}I1...) para não colidir com o de outra persona`)
  }
  for (const c of j.conferencia_final ?? []) {
    const onde = `${nome} · conferência ${c.item}`
    if (!CONFERENCIA_ITENS.some(([id]) => id === c.item)) erros.push(`${onde}: item fora da lista (${CONFERENCIA_ITENS.map(([id]) => id).join(', ')})`)
    if (!CONFERENCIA_ESTADOS.includes(c.estado)) erros.push(`${onde}: estado "${c.estado}" fora do esquema (${CONFERENCIA_ESTADOS.join(', ')})`)
    if (c.estado === 'achado' && !(c.achados?.length)) erros.push(`${onde}: estado achado pede os ids em achados[]`)
    if (c.estado === 'nao_aplicavel' && !c.nota) erros.push(`${onde}: nao_aplicavel pede a nota com o motivo`)
  }
  for (const h of j.historias ?? []) {
    const onde = `${nome} · ${h.id}`
    if (!RESULTADOS.includes(h.resultado)) erros.push(`${onde}: resultado "${h.resultado}" fora do esquema (${RESULTADOS.join(', ')})`)
    if (h.resultado === 'conseguiu_com_dificuldade' && !h.dificuldade) erros.push(`${onde}: falta a dificuldade`)
    if (['bloqueado', 'nao_testavel_por_desenho', 'defeito_do_plugin', 'cumprida_assercao_falhou'].includes(h.resultado) && !h.motivo) erros.push(`${onde}: falta o motivo`)
  }
  for (const e of j.entradas ?? []) {
    const onde = `${nome} · ${e.historia}`
    if (!VEREDITOS.includes(e.veredito)) erros.push(`${onde}: veredito "${e.veredito}" fora do esquema (${VEREDITOS.join(', ')})`)
    if (e.resultado_final && !RESULTADOS.includes(e.resultado_final)) erros.push(`${onde}: resultado_final "${e.resultado_final}" fora do esquema`)
  }
  if (corrigir && corrigidos.length) fs.writeFileSync(arquivo, JSON.stringify(j, null, 2))
  return { erros: corrigir ? erros.filter((x) => !corrigidos.some((c) => x.startsWith(c.split(':')[0]))) : erros, corrigidos }
}

// ---------- pacote gerado, não escrito à mão ----------

// Resumo curto do AGENTS.md do projeto: só as linhas que o subagente precisa (login e limites, decisões deliberadas que NÃO
// são defeito, comandos). Até 30 linhas, cada uma cortada em 110 caracteres. O orquestrador pode trocar tudo por um texto seu
// (`resumo` em montarPacote ou o arquivo DIR/resumo-projeto.md, que vence a extração automática).
export function resumirAgents(arquivo = path.join(RAIZ, 'AGENTS.md'), maxLinhas = 30) {
  if (!fs.existsSync(arquivo)) return []
  // Prioridade 1: decisões do projeto, regras de login e limites. Prioridade 2: comandos (no máximo 3, e só se sobrar lugar).
  const DECISAO = /decis[ãa]o|de propósito|deliberad|não é defeito|login|código de|rate.?limit|limite|nunca |sempre |não (use|usar|faça|fazer)|proibid/i
  const COMANDO = /npm run|npx |pnpm /i
  const vistos = new Set()
  const decisoes = [], comandos = []
  for (const bruta of fs.readFileSync(arquivo, 'utf8').split('\n')) {
    const l = bruta.replace(/^[\s>*-]+/, '').replace(/\*\*|`/g, '').trim()
    if (l.length < 25 || /^#|^\||^```|^---/.test(l)) continue
    const alvo = COMANDO.test(l) && !/decis[ãa]o|de propósito|deliberad|não é defeito|login|limite/i.test(l) ? comandos : DECISAO.test(l) ? decisoes : null
    if (!alvo) continue
    const c = l.length > 110 ? `${l.slice(0, 107)}...` : l
    if (vistos.has(c)) continue
    vistos.add(c)
    alvo.push(`- ${c}`)
  }
  return [...decisoes.slice(0, maxLinhas), ...comandos.slice(0, Math.min(3, Math.max(0, maxLinhas - decisoes.length)))]
}

const SAIR = /\b(sair|encerrar (a )?sess|logout)\b/i
// "Como vendedor, quero X, para Y." vira "quero X, para Y." (a persona já está no título do pacote: não repete).
// Aceita também "As a/As an <actor>, I want X, so that Y." (vira "I want X, so that Y.").
export const enxuto = (t) => String(t).replace(/^\s*(?:Como|As an?)\s+[^,]+,\s*/i, '')
// Corta no fim de uma palavra, nunca no meio ("e às " não é contexto).
const cortarPalavra = (t, max) => {
  const s = String(t ?? '').trim()
  if (s.length <= max) return s
  const c = s.slice(0, max)
  return `${c.slice(0, Math.max(c.lastIndexOf(' '), 20)).replace(/[\s,;:]+$/, '')}…`
}

// Testes e2e que FALHARAM nesta rodada (passou === false, de marcados, casados e sem_marca): cada um é um achado de regressão
// (origem e2e) com id E1, E2... na ordem do arquivo. Vão ao pacote do verificador; a persona não os vê.
export function regressoesE2e() {
  if (!fs.existsSync(ARQ_TESTES())) return []
  const cat = JSON.parse(fs.readFileSync(ARQ_TESTES(), 'utf8'))
  const visto = new Set()
  const r = []
  for (const t of [...(cat.marcados ?? []), ...(cat.casados ?? []), ...(cat.sem_marca ?? [])]) {
    if (t.passou !== false) continue
    const chave = `${t.arquivo}|${t.teste}`
    if (visto.has(chave)) continue
    visto.add(chave)
    r.push({ id: `E${r.length + 1}`, origem: 'e2e', arquivo: t.arquivo, teste: t.teste, historias: t.historias ?? [], saida: t.saida ?? null, gravidade: 'alta', classe: 'corrigivel' })
  }
  return r
}

// Monta DIR/pacote-<...>.md a partir do personas.json, das histórias dele e do resumo do AGENTS.md.
//   montarPacote('BrowserTestAgent', { persona: 'vendedor', perfil: 'metodico', historias?: ['H3', ...], lote?: 'a' (sufixo dos arquivos e dos ids de achado quando o pacote se divide), memoria?: { H22: '...' } })
//   montarPacote('VerifierAgent', { modo: 'economico' })   (sem resultados de persona e sem item de conferência com achado: não gera pacote, devolve nada_a_verificar e grava verificacao.json com o registro; lê DIR/resultados-*.json, TODOS os perfis; entrega as entradas a conferir, sem o raciocínio, e os achados das personas)
//   montarPacote('CrystallizationAgent', { jornada?: 'J2', e2ePorta?: 4222 })   (lê verificacao.json, as trilhas e testes-existentes.json)
// Sem `historias`: metódico leva as funcionais e de conferência visual da persona; impaciente, só as de
// `risco_para_impaciente.sim`. Testes e2e que passaram (DIR/testes-existentes.json) tiram do lote metódico as histórias que
// provam, salvo conferência visual. Estado inicial, tipo, tela e larguras que se repetem em todas vão UMA vez no topo; a linha de
// cada história é só o texto dela. `memoria` (por id) acrescenta a linha MEMÓRIA; sem ela, defeitos abertos de
// `.scratch/<feature>/defeitos.json` que citam a história viram essa linha. DIR/dicas-ambiente.md (ex.: "datas: avance o relógio
// do navegador com page.clock") entra no pacote da persona e do verificador.
// Opções: `resumo` (string[] ou texto), `agents` (caminho), `ja_provadas` (ids fora do lote), `limiteBytes` (6000).
// Devolve { caminho, bytes, avisos[] }; passou do limite, o resumo encolhe primeiro e o aviso diz o que sobrou.
export function montarPacote(agente, opcoes = {}) {
  const { persona: pid, perfil = 'metodico', historias, memoria = {}, resumo, agents, ja_provadas = [], limiteBytes = 6000, modo = 'economico', alvo, lote: loteBruto } = opcoes
  const lote = loteBruto ? slug(String(loteBruto)).toLowerCase() : ''
  const sufLote = lote ? `-${lote}` : ''
  if (!process.env.QA_URL) throw new Error('montarPacote: QA_URL não está definida. Ponha a URL do servidor da rodada na frente do comando (ex.: QA_URL=http://localhost:4271 node $DIR/qa-lib.mjs montar-pacote ...); não há porta padrão silenciosa.')
  const avisos = []
  const lerJson = (arq) => JSON.parse(fs.readFileSync(path.join(DIR, arq), 'utf8'))
  const personas = lerJson('personas.json')
  const feature = personas.feature ?? process.env.QA_FEATURE ?? 'jornadas'
  const resumoArq = path.join(DIR, 'resumo-projeto.md')
  const resumoTxt = () => {
    if (resumo) return Array.isArray(resumo) ? resumo : String(resumo).split('\n')
    if (fs.existsSync(resumoArq)) return fs.readFileSync(resumoArq, 'utf8').split('\n').filter(Boolean)
    return resumirAgents(agents ?? path.join(RAIZ, 'AGENTS.md'))
  }
  const dicasArq = path.join(DIR, 'dicas-ambiente.md')
  const dicas = fs.existsSync(dicasArq) ? fs.readFileSync(dicasArq, 'utf8').split('\n').filter(Boolean).map((l) => (l.startsWith('-') ? l : `- ${l}`)) : []
  const ambiente = [
    `QA_URL=${BASE} QA_FEATURE=${slug(process.env.QA_FEATURE ?? feature)} QA_RODADA=${RODADA} QA_DIR=${DIR} QA_PROJETO=${RAIZ}`,
    'Roteiro em QA_DIR; importe SÓ de `./qa-lib.mjs` (traz o `chromium`), nunca `@playwright/test`.',
    ...(dicas.length ? ['Dicas do ambiente:', ...dicas] : []),
  ]
  const todas = new Map()
  for (const p of personas.personas) for (const h of p.historias) todas.set(h.id, h)
  const cobertas = historiasCobertas()
  const parciaisPorTeste = historiasParciais()
  const memoriaDe = (id) => {
    if (memoria[id]) return memoria[id]
    const arq = path.join(RAIZ, '.scratch', feature, 'defeitos.json')
    if (!fs.existsSync(arq)) return null
    try {
      const d = JSON.parse(fs.readFileSync(arq, 'utf8')).defeitos?.filter((x) => x.estado === 'aberto' && x.historias?.includes(id))
      return d?.length ? `defeito aberto da rodada anterior, reconferir: ${d.map((x) => `${x.id} (${x.gravidade}) ${x.titulo}`).join('; ')}` : null
    } catch { return null }
  }
  // O orçamento (limiteBytes) vale para o pacote INTEIRO; o que encolhe primeiro é o resumo do projeto.
  const corte = (corpo, fim, linhasResumo) => {
    let l = (linhasResumo ?? []).slice()
    const montar = () => `${corpo}\n${linhasResumo === null ? '' : `## O projeto (resumo do AGENTS.md)\n${l.join('\n') || '(sem AGENTS.md)'}\n`}${fim}\n`
    let txt = montar()
    while (Buffer.byteLength(txt) > limiteBytes && l.length > 5) { l = l.slice(0, -1); txt = montar() }
    if (Buffer.byteLength(txt) > limiteBytes) avisos.push(`pacote com ${Buffer.byteLength(txt)} bytes, acima de ${limiteBytes}, mesmo com o resumo reduzido a ${l.length} linhas: divida o lote: rode de novo com \`historias\` e \`--lote=a\`, \`--lote=b\` (arquivos e ids de achado levam o lote, sem colisão)`)
    else if (linhasResumo && l.length < linhasResumo.length) avisos.push(`resumo do projeto cortado de ${linhasResumo.length} para ${l.length} linhas para caber em ${limiteBytes} bytes`)
    return txt
  }
  const ESQUEMA = `Só as classes de achado ${CLASSES.join(' | ')} e as gravidades ${GRAVIDADES.join(' | ')}. Nada de "acabamento" ou "usabilidade" como classe (acabamento vai em achados_de_acabamento). "trade_off" só com a decisão registrada (campo decisao_do_projeto: linha do AGENTS.md ou da spec); sem ela, "a_verificar".`

  if (agente === 'BrowserTestAgent') {
    const p = personas.personas.find((x) => x.id === pid)
    if (!p) throw new Error(`persona "${pid}" não está em personas.json`)
    let hs = p.historias.filter((h) => (historias ? historias.includes(h.id) : ['funcional', 'conferencia_visual'].includes(h.tipo)))
    if (!historias && perfil === 'impaciente') hs = hs.filter((h) => h.risco_para_impaciente?.sim)
    hs = hs.filter((h) => !ja_provadas.includes(h.id))
    // Teste e2e que passou prova o perfil metódico das histórias que cita; a persona não as refaz (conferência visual fica).
    const jaPorTeste = []
    if (perfil !== 'impaciente') {
      hs = hs.filter((h) => { if (h.tipo !== 'conferencia_visual' && cobertas.has(h.id)) { jaPorTeste.push(h.id); return false } return true })
    }
    // Rodada final (sem alvo ou alvo "todas"): a conferência do fim vai para o metódico de CADA persona, mesmo sem história a
    // explorar (todas cobertas por e2e). O impaciente não a leva: sem história, continua sem pacote.
    const rodadaFinal = alvo == null || alvo === '' || /^todas?$/i.test(String(alvo))
    // Com lotes, só o lote `a` leva a conferência final (uma vez por persona, não uma por lote).
    const conferencia = rodadaFinal && perfil !== 'impaciente' && (!lote || lote === 'a')
    if (!hs.length && !conferencia) throw new Error(`nenhuma história para ${pid} · ${perfil}${jaPorTeste.length ? ` (${jaPorTeste.join(', ')} já provadas por teste e2e que passou)` : ''}`)
    hs.sort((a, b) => Number(SAIR.test(a.texto)) - Number(SAIR.test(b.texto)))
    // O estado inicial que mais se repete vai UMA vez no topo; só as exceções o trazem na linha.
    const freq = new Map()
    for (const h of hs) freq.set(h.estado_inicial, (freq.get(h.estado_inicial) ?? 0) + 1)
    const [estadoComum, nEstado] = [...freq.entries()].sort((x, y) => y[1] - x[1])[0] ?? [undefined, 0]
    const usaEstadoComum = nEstado > 1
    const papel = cortarPalavra(p.contexto, 140)
    const topo = [
      `# Pacote: BrowserTestAgent · ${p.id} · ${perfil}${lote ? ` · lote ${lote}` : ''}`,
      `Você é: ${p.papel}${papel ? ` (${papel})` : ''}. Viva o OBJETIVO de cada história, não passos. Sessão: sessoes/${slug(p.id)}.json`,
      `Legenda: visual = conferência visual (desktop E celular, mais conferirLarguras); larguras = rode conferirLarguras; celular = abrir(..., { celular: true }).`,
      ...(perfil === 'impaciente' ? ['Envio repetido: use f.cliqueDuplo (dblclick real) e f.cliquesEmSequencia (cliques reais). NÃO use cliquesNoMesmoTick: é sonda sintética e dá falso positivo. Duplicidade só vale se reproduzir com clique real.'] : []),
      ...(hs.some((h) => SAIR.test(h.texto)) ? ['SAIR é a última, em sessão descartável (abrir(..., { descartavel: true }) + entrar).'] : []),
      ...(jaPorTeste.length ? [`Já provadas por teste e2e que passou (NÃO refaça): ${jaPorTeste.join(', ')}.`] : []),
      ...(conferencia ? [
        '## Sua tarefa além das histórias: conferência final',
        `Faça ANTES de devolver, mesmo que todas as suas histórias já tenham e2e. Marque cada item em "conferencia_final" do resultado, um por um: { item, estado: ${CONFERENCIA_ESTADOS.join(' | ')}, achados?: [ids], nota? }. "achado" cita os ids; "nao_aplicavel" pede a nota com o motivo. Item sem marca = conferência não feita.`,
        ...CONFERENCIA_ITENS.map(([id, t]) => `- ${id} ${t}${id === 'C5' ? ` (${p.historias.filter((h) => h.tipo === 'conferencia_visual').map((h) => h.id).join(', ') || 'nenhuma nesta persona'})` : ''}`),
      ] : []),
      `## Suas histórias${hs.length ? '' : ' (nenhuma a explorar: todas já provadas por teste e2e; só a conferência acima)'}${usaEstadoComum ? ` (estado inicial, salvo onde dito: ${estadoComum})` : ''}`,
    ]
    const idAchado = `${slug(p.id)}-${perfil === 'impaciente' ? 'I' : 'M'}${lote ? `-${lote}` : ''}`
    const linhas = hs.flatMap((h) => {
      const extras = []
      if (h.estado_inicial && !(usaEstadoComum && h.estado_inicial === estadoComum)) extras.push(`estado: ${h.estado_inicial}`)
      if (h.tipo === 'conferencia_visual') extras.push(h.viewport === 'celular' ? 'visual, desktop e celular' : 'visual, desktop e celular, larguras')
      else if (h.viewport === 'celular') extras.push('celular')
      if (parciaisPorTeste.has(h.id)) extras.push(`teste prova só parte (${parciaisPorTeste.get(h.id)}): confira o resto`)
      const m = memoriaDe(h.id)
      return [`- ${h.id} "${enxuto(h.texto)}"${extras.length ? ` [${extras.join('; ')}]` : ''}`, ...(m ? [`  - MEMÓRIA: ${m}`] : [])]
    })
    const fim = [
      '## Ambiente', ...ambiente,
      '## Devolva',
      `DIR/resultados-${slug(p.id)}-${slug(perfil)}${sufLote}.json (esquema 2): { persona, perfil, ${lote ? `lote: "${lote}", ` : ''}rodada, ${conferencia ? 'conferencia_final: [{ item: "C1", estado, achados?, nota? }], ' : ''}historias: [{ id, resultado, dificuldade?, motivo?, captura, apareceu, depois_de_recarregar, assercoes[], achados_de_acabamento[], contexto_ok, travou, achados[] }], achados: [{ id, titulo, historias, gravidade, classe, decisao_do_projeto?, descricao, captura }] }`,
      `resultado: ${RESULTADOS.join(' | ')}. Id de achado = persona + perfil${lote ? ' + lote' : ''} + número: ${idAchado}1, ${idAchado}2... (único entre personas; o mesmo id em achados[] e em historias[].achados). Não diga "passou".`,
      ESQUEMA,
    ].join('\n')
    const txt = corte([...topo, ...linhas].join('\n'), fim, resumoTxt())
    const caminho = path.join(DIR, `pacote-${slug(p.id)}-${slug(perfil)}${sufLote}.md`)
    fs.writeFileSync(caminho, txt)
    return { caminho, bytes: Buffer.byteLength(txt), lote: lote || null, historias: hs.map((h) => h.id), ja_por_teste: jaPorTeste, conferencia: conferencia ? CONFERENCIA_ITENS.map(([id]) => id) : [], avisos }
  }

  if (agente === 'VerifierAgent') {
    const arqs = fs.readdirSync(DIR).filter((f) => /^resultados-.+\.json$/.test(f) && !/\.bruto\.json$/.test(f)).sort()
    const nadaARegistrar = 'verificador: nada a verificar (todas as histórias provadas por e2e que passou)'
    const semVerificacao = (motivo) => {
      const reg = { rodada: RODADA, modo, nada_a_verificar: true, registro: nadaARegistrar, entradas: [], achados: [] }
      fs.writeFileSync(path.join(DIR, 'verificacao.json'), JSON.stringify(reg, null, 1))
      return { caminho: null, bytes: 0, historias: [], nada_a_verificar: true, registro: nadaARegistrar, avisos: [motivo] }
    }
    const regressoes = regressoesE2e()
    // Sem resultado de persona (tudo provado por e2e que passou) não é erro: o verificador não roda e o relatório registra isso.
    // Teste e2e que falhou é achado de regressão e mantém o verificador.
    if (!arqs.length && !regressoes.length) return semVerificacao('sem resultados de persona')
    const jornadaDe = (id) => todas.get(id)?.jornadas?.[0] ?? 'sem-jornada'
    const entradas = []
    const achadosDasPersonas = []
    const conferenciaComAchado = []
    const vistoE = new Set()
    for (const f of arqs) {
      const v = validarResultado(path.join(DIR, f))
      for (const e of v.erros) avisos.push(`fora do esquema: ${e}`)
      const r = lerJson(f)
      for (const a of r.achados ?? []) achadosDasPersonas.push({ ...a, persona: r.persona, perfil: r.perfil })
      for (const c of r.conferencia_final ?? []) if (c.estado === 'achado') conferenciaComAchado.push({ ...c, persona: r.persona, perfil: r.perfil })
      for (const h of r.historias ?? []) {
        const chave = `${r.persona}|${r.perfil}|${h.id}`
        if (vistoE.has(chave)) continue
        vistoE.add(chave)
        const def = todas.get(h.id)
        const sinal = (h.achados?.length ?? 0) > 0 || (h.achados_de_acabamento ?? []).some((x) => x.ok === false)
        const porTeste = r.perfil !== 'impaciente' && def?.tipo !== 'conferencia_visual' && cobertas.has(h.id)
        const obrigatoria = h.resultado !== 'conseguiu' || def?.salva_dado === true || def?.tipo === 'conferencia_visual' || sinal
        entradas.push({ persona: r.persona, perfil: r.perfil, id: h.id, declarado: h.resultado, captura: h.captura, motivo: h.motivo ?? h.dificuldade ?? null, jornada: jornadaDe(h.id), obrigatoria: !porTeste && obrigatoria, porTeste, confere: modo === 'completo' ? !porTeste : (!porTeste && obrigatoria) })
      }
    }
    if (!entradas.length && !conferenciaComAchado.length && !achadosDasPersonas.length && !regressoes.length) return semVerificacao('resultados sem histórias e sem item de conferência com achado')
    // Amostra do econômico: ao menos um sucesso por jornada que ainda não tem nenhuma entrada conferida (metódico primeiro).
    if (modo !== 'completo') {
      const jornadasCobertas = new Set(entradas.filter((e) => e.confere).map((e) => e.jornada))
      const candidatos = entradas.filter((e) => !e.confere && !e.porTeste).sort((a, b) => Number(a.perfil === 'impaciente') - Number(b.perfil === 'impaciente'))
      for (const e of candidatos) if (!jornadasCobertas.has(e.jornada)) { jornadasCobertas.add(e.jornada); e.confere = true }
    }
    const aConferir = entradas.filter((e) => e.confere)
    const idsConferidos = new Set(aConferir.map((e) => e.id))
    const idsPorTeste = [...new Set(entradas.filter((e) => e.porTeste).map((e) => e.id))]
    const fora = [...new Set(entradas.filter((e) => !e.confere && !e.porTeste && !idsConferidos.has(e.id)).map((e) => e.id))]
    const corpo = [
      '# Pacote: VerifierAgent',
      `Modo: ${modo}. Confira as entradas abaixo (as outras são nao_amostrado). Sua sessão: abrir(browser, persona, { sessaoId: 'verificador', perfil: 'verificador' }): a MESMA conta de teste da persona (ela criou os dados que você lê), com sessão sua.`,
      'Achado que só reproduz com SESSÃO NOVA: faça um login descartável seu (abrir(..., { descartavel: true }) + entrar, espaçado pela lib). Só se ainda assim não reproduzir é nao_confirmado.',
      'Duplicidade de envio: só vale se reproduzir com clique real (dblclick, cliques em sequência); "N cliques no mesmo tick" é sonda sintética e não prova defeito do app.',
      ESQUEMA,
      '## Entradas a conferir (resultado declarado; sem o raciocínio do agente)',
      ...aConferir.map((e) => `- ${e.id} · ${e.persona} · ${e.perfil} · ${e.declarado}${e.motivo ? ` · "${cortarPalavra(e.motivo, 120)}"` : ''} · captura ${e.captura ?? '-'} · trilha trilhas/${slug(e.persona)}-${slug(e.perfil)}.jsonl`),
      ...(achadosDasPersonas.length ? ['## Achados das personas (classifique cada um: confirme a classe, reproduza ou rebaixe)', ...achadosDasPersonas.map((a) => `- ${a.id} · ${a.gravidade} · ${a.classe}${a.decisao_do_projeto ? ` (decisão: ${cortarPalavra(a.decisao_do_projeto, 60)})` : ''} · ${(a.historias ?? []).join(',')} · ${cortarPalavra(a.titulo, 100)}${a.captura ? ` · ${a.captura}` : ''}`)] : []),
      ...(conferenciaComAchado.length ? ['## Achados da conferência final (itens marcados "achado"; classifique cada achado citado)', ...conferenciaComAchado.map((c) => `- ${c.item} · ${c.persona} · ${c.perfil} · achados ${(c.achados ?? []).join(',')}${c.nota ? ` · "${cortarPalavra(c.nota, 120)}"` : ''}`)] : []),
      ...(regressoes.length ? ['## Regressões: testes e2e que FALHARAM (achados do orquestrador, origem e2e; reproduza rodando o teste e classifique; não é achado de persona)', ...regressoes.map((x) => `- ${x.id} · e2e · ${x.arquivo} · "${cortarPalavra(x.teste, 100)}" · histórias ${x.historias.join(',') || '-'} · saída: ${x.saida ? `"${cortarPalavra(x.saida.replace(/\s+/g, ' '), 200)}"` : '(sem saída registrada)'}`)] : []),
      ...(idsPorTeste.length ? [`Provadas por e2e que passou (o orquestrador registra confirmado, fonte e2e; não reconfira): ${idsPorTeste.join(', ')}`] : []),
      `Fora da amostra (nao_amostrado): ${fora.join(', ') || '-'}`,
    ].join('\n')
    const fim = [
      '## Ambiente', ...ambiente,
      '## Devolva',
      'DIR/verificacao.json (esquema 4): { rodada, modo, entradas: [{ persona, perfil, historia, declarado, veredito, resultado_final, motivo, refez }], achados: [{ id, classe, gravidade, decisao_do_projeto, motivo, captura }] }.',
      `veredito: ${VEREDITOS.join(' | ')}.`,
    ].join('\n')
    const txt = corte(corpo, fim, resumoTxt())
    const caminho = path.join(DIR, 'pacote-verificador.md')
    fs.writeFileSync(caminho, txt)
    return { caminho, bytes: Buffer.byteLength(txt), historias: aConferir.map((e) => e.id), conferencia_com_achado: conferenciaComAchado.map((c) => `${c.persona}:${c.item}`), regressoes_e2e: regressoes.map((x) => x.id), avisos }
  }

  if (agente === 'CrystallizationAgent') {
    const { jornada, e2ePorta, e2ePortaPreview } = opcoes
    const verif = lerJson('verificacao.json')
    const finalPorHistoria = new Map()
    const PIOR = ['nao_conseguiu', 'bloqueado', 'cumprida_assercao_falhou', 'conseguiu_com_dificuldade', 'conseguiu']
    const poe = (id, fin, veredito) => {
      const atual = finalPorHistoria.get(id)
      if (!atual || PIOR.indexOf(fin) < PIOR.indexOf(atual.fin)) finalPorHistoria.set(id, { fin, veredito })
    }
    // Sem entrada do verificador (sucesso fora da amostra) vale o declarado; com entrada, o `resultado_final` dela.
    const doVerificador = new Set((verif.entradas ?? []).filter((e) => e.resultado_final ?? e.declarado).map((e) => e.historia))
    for (const f of fs.readdirSync(DIR).filter((x) => /^resultados-.+\.json$/.test(x) && !/bruto/.test(x))) {
      for (const h of lerJson(f).historias ?? []) if (!doVerificador.has(h.id)) poe(h.id, h.resultado, 'nao_amostrado')
    }
    for (const e of verif.entradas ?? []) if (e.resultado_final ?? e.declarado) poe(e.historia, e.resultado_final ?? e.declarado, e.veredito)
    const ids = [...todas.keys()].filter((id) => !jornada || todas.get(id).jornadas?.includes(jornada))
    const entram = [], fora = []
    for (const id of ids) {
      const h = todas.get(id), f = finalPorHistoria.get(id)
      if (h.tipo !== 'funcional') fora.push([id, h.tipo === 'conferencia_visual' ? 'conferência visual' : `tipo ${h.tipo}`])
      else if (cobertas.has(id)) fora.push([id, `já coberta por ${cobertas.get(id)}`])
      else if (!f) fora.push([id, 'não rodou'])
      else if (!['conseguiu', 'conseguiu_com_dificuldade'].includes(f.fin)) fora.push([id, `final ${f.fin}`])
      else if (f.veredito === 'nao_confirmado') fora.push([id, 'verificador não confirmou'])
      else if (f.veredito === 'nao_amostrado' || !f.veredito) fora.push([id, 'o verificador não conferiu (teste só de história conferida)'])
      else entram.push({ id, h, f })
    }
    // Rótulos reais: ações e URLs da trilha, por história (a última execução vence), mais o que apareceu.
    const acoes = new Map(), telas = new Set(), apareceu = new Map()
    for (const f of fs.existsSync(path.join(DIR, 'trilhas')) ? fs.readdirSync(path.join(DIR, 'trilhas')) : []) {
      if (!/\.jsonl$/.test(f) || /impaciente|verificador|login|limpeza|acesso/.test(f)) continue
      let atual = null
      for (const l of fs.readFileSync(path.join(DIR, 'trilhas', f), 'utf8').split('\n')) {
        let e; try { e = JSON.parse(l) } catch { continue }
        if (e.tipo === 'historia' && e.evento === 'inicio') { atual = e.id; acoes.set(atual, []) }
        else if (e.tipo === 'historia') atual = null
        else if (e.tipo === 'acao' && atual && !e.sintetico && !e.erro) {
          acoes.get(atual).push(cortarPalavra(e.acao, 80))
          try { telas.add(new URL(e.url).pathname) } catch { /* sem url */ }
        }
      }
    }
    for (const f of fs.readdirSync(DIR).filter((x) => /^resultados-.+\.json$/.test(x) && !/impaciente|bruto/.test(x))) {
      for (const h of lerJson(f).historias ?? []) apareceu.set(h.id, cortarPalavra(h.apareceu, 140))
    }
    const naoAfirmar = []
    for (const e of verif.entradas ?? []) if (e.veredito === 'contradito') naoAfirmar.push(`${e.historia}: ${cortarPalavra(e.motivo, 200)}`)
    for (const a of verif.achados ?? []) if (a.classe === 'falso_positivo') naoAfirmar.push(`${a.id}: ${cortarPalavra(a.motivo, 200)}`)
    const e2eDir = path.join(RAIZ, 'e2e')
    const estilo = (fs.existsSync(e2eDir) ? fs.readdirSync(e2eDir).filter((x) => /\.(ts|md)$/.test(x)) : []).map((x) => `e2e/${x}`)
    const portas = e2ePorta ? `E2E_PORT=${e2ePorta} E2E_PREVIEW_PORT=${e2ePortaPreview ?? Number(e2ePorta) + 1}` : 'E2E_PORT e E2E_PREVIEW_PORT diferentes da porta do servidor da rodada'
    const corpo = [
      `# Pacote: CrystallizationAgent · ${jornada ?? 'todas as jornadas'} (feature ${feature})`,
      `Projeto: ${RAIZ}. Leia ${estilo.join(', ') || 'e2e/ (estilo do template)'} e playwright.config.ts. Método completo: agents/CrystallizationAgent.md (siga).`,
      `Portas: ${portas} em todo comando do Playwright (o servidor da rodada é do orquestrador). Um Playwright por vez. Bash com timeout alto (600000). Sem commit. Escreva só em e2e/, playwright.config.ts, .gitignore (e2e/.auth/) e DIR (${DIR}).`,
      'Sessão compartilhada: projeto `setup` + `storageState`; cada teste cita as histórias no nome (`J2 · H10, H12`); limpe no afterEach/afterAll o que criou.',
      'Envio duplicado: clique duplo REAL (dblclick) e confira que nasce 1 registro. NÃO escreva teste com vários `el.click()` no mesmo tick: é artefato da automação.',
      ...(naoAfirmar.length ? ['## O que o verificador desmentiu (não afirme em teste)', ...naoAfirmar.map((x) => `- ${x}`)] : []),
      '## Histórias a cristalizar (conferidas pelo verificador; a asserção vem da spec, os rótulos da trilha)',
      ...entram.map(({ id, h, f }) => `- ${id}${f.veredito === 'nao_amostrado' ? ' (sem conferência do verificador)' : ''} "${enxuto(h.texto)}" · viu: ${apareceu.get(id) ?? '-'} · passos reais: ${(acoes.get(id) ?? []).slice(0, 4).join(' > ') || '-'}`),
      ...(telas.size ? [`Telas visitadas: ${[...telas].slice(0, 8).join(', ')}`] : []),
      '## Não cristalizar (diga em nao_cristalizado)',
      ...(fora.length ? fora.map(([id, m]) => `- ${id}: ${m}`) : ['- (nada)']),
    ].join('\n')
    if (!entram.length) avisos.push('nenhuma história a cristalizar: o orquestrador grava cristalizacao.json com nada_novo (esquema 5) e não despacha o agente')
    const fim = [
      ...(dicas.length ? ['## Dicas do ambiente', ...dicas] : []),
      '## Devolva',
      'DIR/cristalizacao.json (esquema 5): {"jornadas":[{"jornada","arquivo","historias":[],"estado":"valido|rascunho|rascunho_que_falhou","execucoes":2,"sessao":"storageState"}],"nao_cristalizado":[{"historia","motivo"}],"nada_novo":null}',
      'Resposta final curta: arquivos criados/alterados, mudança no playwright.config.ts, estado, execuções, resultado da suíte inteira (passou/falhou e tempo).',
    ].join('\n')
    const txt = corte(corpo, fim, null)
    const caminho = path.join(DIR, 'pacote-cristalizacao.md')
    fs.writeFileSync(caminho, txt)
    return { caminho, bytes: Buffer.byteLength(txt), historias: entram.map((x) => x.id), avisos }
  }
  throw new Error(`montarPacote não conhece o agente "${agente}" (BrowserTestAgent, VerifierAgent ou CrystallizationAgent)`)
}

// Uso pela linha de comando (o orquestrador roda na raiz do projeto, com QA_PROJETO/QA_DIR/QA_FEATURE):
//   QA_URL=<url> node $DIR/qa-lib.mjs montar-pacote BrowserTestAgent <persona> <perfil> [H3,H4,...|-] [alvo] [--lote=a]   (QA_URL na frente: obrigatória; `--lote` quando o pacote passa de 6 KB e as histórias se dividem: -a, -b...; sem alvo ou alvo todas = rodada final: leva a conferência final)
//   node $DIR/qa-lib.mjs montar-pacote VerifierAgent [economico|completo]
//   node $DIR/qa-lib.mjs montar-pacote CrystallizationAgent [J2] [portaE2E]
//   node $DIR/qa-lib.mjs testes-existentes                 (lê as marcas `J2 · H10` dos e2e do projeto)
//   node $DIR/qa-lib.mjs testes-passaram <relatorio.json>  (PLAYWRIGHT_JSON_OUTPUT_NAME=rel.json npx playwright test --reporter=json; aceita texto antes do JSON)
//   node $DIR/qa-lib.mjs validar <arquivo.json>... [--corrigir]
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const loteFlag = process.argv.find((x) => x.startsWith('--lote='))?.slice(7)
  const argv = process.argv.filter((x) => !x.startsWith('--lote='))
  const [, , cmd, agente, a, b, c] = argv
  if (cmd === 'montar-pacote') {
    const r = agente === 'VerifierAgent' ? montarPacote(agente, { modo: a ?? 'economico' })
      : agente === 'CrystallizationAgent' ? montarPacote(agente, { jornada: a, e2ePorta: b })
        : montarPacote(agente, { persona: a, perfil: b, historias: c && c !== '-' ? c.split(',') : undefined, alvo: argv[7] && argv[7] !== '-' ? argv[7] : undefined, lote: loteFlag })
    console.log(JSON.stringify(r, null, 1))
  } else if (cmd === 'testes-existentes') {
    const r = lerTestesExistentes()
    console.log(JSON.stringify({ marcados: r.marcados.length, sem_marca: r.sem_marca.length, historias_marcadas: [...new Set(r.marcados.flatMap((t) => t.historias))], sem_marca_titulos: r.sem_marca.map((t) => `${t.arquivo} · ${t.teste}`) }, null, 1))
  } else if (cmd === 'testes-passaram') {
    const r = registrarTestesPassaram(agente)
    console.log(JSON.stringify({ passaram: [...r.marcados, ...r.sem_marca].filter((t) => t.passou === true).length, falharam: [...r.marcados, ...r.sem_marca].filter((t) => t.passou === false).length, sem_resultado: [...r.marcados, ...r.sem_marca].filter((t) => t.passou === null).length }, null, 1))
  } else if (cmd === 'validar') {
    const corrigir = process.argv.includes('--corrigir')
    let falhou = false
    for (const arq of process.argv.slice(3).filter((x) => !x.startsWith('--'))) {
      const v = validarResultado(arq, { corrigir })
      for (const x of v.corrigidos) console.log(`corrigido: ${x}`)
      for (const x of v.erros) { console.log(`erro: ${x}`); falhou = true }
    }
    process.exit(falhou ? 1 : 0)
  }
}
