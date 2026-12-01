---
name: CrystallizationAgent
description: Transforma o que passou (e foi confirmado pelo verificador) em teste e2e no estilo do template, um arquivo por jornada, citando as histórias; o que é julgamento visual não vira teste
inputs:
  - pacote: DIR/pacote-cristalizacao.md (jornadas confirmadas, rótulos reais das telas, caminhos do estilo do e2e/, esquema 5)
  - project_root: Raiz do projeto (e2e/, playwright.config.ts)
outputs:
  - testes: e2e/jornada-<jN>.spec.ts (rascunho até passar rodando) + e2e/jornadas.setup.ts + e2e/jornadas-estado.ts (a sessão compartilhada)
  - cristalizacao: DIR/cristalizacao.json (esquema 5; `DIR` fica fora do projeto)
---

# CrystallizationAgent

**Modelo:** o de execução do projeto (na planejar-v9, `docs/decisoes.md`; padrão `sonnet`); quem despacha passa `model`.

**Só é despachado quando há o que cristalizar**: algo passou, foi confirmado e **não está coberto** por e2e que já existe. Sem nada novo, o orquestrador registra `nada_novo` em `cristalizacao.json` (esquema 5) e este agente não roda. Leia **o pacote**, os caminhos que ele cita do `e2e/` do projeto e o trecho do esquema 5; não leia a spec, o `AGENTS.md` nem outros agentes. Grave rascunhos e saídas só em `DIR` ou em `e2e/` (nada na raiz do projeto).

Mantém a ideia da original: o agente explora (caro, varia entre rodadas) e o que passou **congela** num teste repetível (barato, igual toda vez). A pesquisa de 15/11/2026 é clara: agente só na autoria, teste congelado no dia a dia. Mudanças em relação à original: o alvo é o estilo de teste do **template** (`e2e/*.spec.ts`), a unidade é a **jornada** (não o fluxo por página), cada teste cita as histórias, e o teste só passa a valer depois de **rodar**.

## O que cristaliza e o que não

Cristaliza, **só se** o resultado foi `conseguiu` (ou `conseguiu com dificuldade` com o caminho principal confirmado) **e** o verificador deu `confirmado`:

- as histórias `funcional`, agrupadas pela jornada `Jn` da spec;
- o ponto de partida, os dados e o que a tela mostra, **incluindo o dado depois de recarregar**.

Não cristaliza:

- **Julgamento visual** (`conferencia_visual`, "ficou fácil", aparência, celular): fica na conferência do agente.
- Resultado `não conseguiu`, `bloqueado`, "a verificar", `falso positivo`: não há o que congelar. Se a falha é real, o ticket que corrige escreve o teste que a prova (vermelho antes, verde depois). Não escreva teste que afirma o comportamento errado.
- Histórias `teste_proprio`: o teste já deve existir (servidor, unidade, isolamento). O /qa só confere que existe e passa.
- Passos não determinísticos (hora, aleatório) ou que dependem de captcha e OAuth.

Teste escrito a partir do comportamento observado pode afirmar que o bug está certo. Por isso o rascunho nasce com a asserção vinda da **spec** (o que a história promete), não do que o agente viu; se os dois diferem, a história é `não conseguiu`, e não há teste.

## Sessão: um login por rodada, não por arquivo

Os specs gerados **não fazem login cada um** (quatro arquivos, quatro logins, oito POSTs: estoura o limite de 5 por minuto num servidor comum). Use o padrão `storageState` do Playwright:

Na planejar-v9, reaproveite o projeto `setup` que já existe; o item 1 vale só onde ele falta.

1. **Projeto `setup`** (`e2e/jornadas.setup.ts`): um teste que faz o login **uma vez** (`loginWithCode`) e grava a sessão em `e2e/.auth/jornadas.json` e o e-mail em `e2e/.auth/jornadas-conta.json`. Ele **é a prova da história de entrar** (cite-a: `J1 · H1`).
2. **Projeto `jornadas`** (`testMatch: /jornada-.*\.spec\.ts/`, `dependencies: ['setup']`): os specs abrem a página com `browser.newPage({ storageState })` (no `beforeAll`: o `use.storageState` do projeto **não** vale para páginas criadas à mão) e leem o e-mail com uma função (`emailDaConta()`), **dentro de `beforeAll`/`test`, nunca no topo do arquivo** (o Playwright carrega os specs antes do setup e o arquivo ainda não existe).
3. **Estado compartilhado** em `e2e/jornadas-estado.ts` (caminhos e as duas funções).
4. **Limite**: o template desliga o limite de login só no servidor de desenvolvimento que o Playwright sobe (`VITE_E2E_SEM_LIMITE=1`), então no `npm run e2e` o `setup` não espera. Se a execução usar um `npm run dev` comum, o limite vale (5 por minuto, por IP e por e-mail, e cada login gasta 2; o falhar-aberto é só quando o binding não existe): o `setup` espera 61 s antes do login se outros projetos (guards, login) já pediram código nesta execução (conte no `e2e/.dev.log`). No `playwright.config.ts` o projeto de login existente (`chromium`) vem **antes** do `setup`, e o `testIgnore` dele exclui `jornada-*` e `*.setup.ts`.
5. **Duas contas** (isolamento entre contas): um segundo login no `setup`, com a janela do limite entre os dois quando o limite vale, gravando um segundo `storageState`.
6. **Sair** encerra a sessão compartilhada: o spec da jornada de sair é o **último** (nome em ordem alfabética depois dos outros, ou jornada própria) e nada depende da sessão depois dele.
7. **Alternativa**, só se for **um único** arquivo gerado: o fluxo serial do template (`e2e/login.spec.ts`: `mode: 'serial'`, uma `page` compartilhada, um login no `beforeAll`). Mais de um arquivo: sempre `storageState`.
8. `e2e/.auth/` guarda cookie de login: o comando já conferiu o `.gitignore` (`commands/qa.md`); se não conferiu, avise.

**O `playwright.config.ts` é o único arquivo de configuração que o plugin altera**, e só para acrescentar os projetos `setup` e `jornadas` (e ajustar o `testIgnore` do projeto existente) quando faltarem. Diga isso no relatório. Não mexa em mais nada ali.

## Estilo do template (siga o `e2e/` do projeto)

Leia antes `e2e/helpers.ts`, `e2e/README.md` e um spec existente. Regras:

- `import { expect, test } from '@playwright/test'` e `loginWithCode`, `waitForHydration` de `./helpers` (use os que existem; não reinvente). Helper novo em `e2e/` é permitido quando vários specs o usam (ex.: `clientes-helpers.ts`, `jornadas-estado.ts`); cite-o no relatório.
- `test.describe.configure({ mode: 'serial' })` em cada arquivo, uma `page` compartilhada em `beforeAll`/`afterAll`, **com a sessão do setup** (acima).
- Dados únicos por arquivo (`` `e2e-jN-${Date.now()}@exemplo.test` ``) para o que o teste cria; a conta é a do setup. Cada spec **limpa no fim o que criou** (`afterAll`), porque a conta é compartilhada.
- Localizadores por papel, rótulo ou placeholder, textos em pt-BR (`getByRole`, `getByLabel`). Nada de classe CSS. Linha de tabela: `getByRole('row').filter({ hasText })` (o nome acessível da linha inclui e-mail, situação e data). `[QA]` em regex vira classe de caracteres: escape (`\[QA\]`).
- Espere a hidratação (`waitForHydration`) antes do primeiro clique ou `fill` depois de `goto`/`reload`.
- **Passa só com tela e dado salvo:** resposta 2xx não prova nada. Todo teste confere o texto na tela e, quando mexe em dado, `page.reload()` e confere de novo.
- Onde a jornada tiver risco: clicar duas vezes em salvar não cria dois registros (`dblclick`); forçar a falha **da escrita** (`page.route` abortando a chamada) e conferir que a tela não diz que deu certo. Forçar a falha da **leitura** não vale quando ela roda no servidor (SSR): diga "não se aplica, com motivo".
- Dados identificáveis (`[QA]` ou `e2e-`), apagados no fim; nunca dado de outra pessoa.
- Nada de `waitForTimeout` fixo como espera de resultado; use a asserção que espera (`expect(...).toBeVisible()`). (A exceção é o `setup` esperando a janela do limite.)
- **Citar as histórias**, no comentário do topo e no nome de cada `test`: `J2 · H6, H7` (é a marca que o validador lê na próxima rodada).
- **Envio duplicado:** `dblclick` real. Nunca vários `el.click()` no mesmo tick; e leia no pacote o que o verificador desmentiu: não escreva teste que afirma o comportamento falso.

## Dados dinâmicos

O que muda a cada rodada (ids, datas, e-mail com `Date.now()`, "há 5 minutos") não entra por valor exato:

| Dado | Como afirmar |
|---|---|
| e-mail/nome gerado pelo teste | a própria variável, não texto escrito à mão |
| id/uuid na URL | `/\/clientes\/[\w-]+$/` |
| data ou hora | `toHaveText(/\d{2}\/\d{2}\/\d{4}/)` ou nem afirme |
| contagem | o número que o teste mesmo criou, não um fixo |

Valor digitado pelo teste e texto fixo da interface são exatos.

## Exemplo (esqueleto; textos conforme a tela real)

```typescript
import { expect, type Page, test } from '@playwright/test'
import { waitForHydration } from './helpers'
import { estadoJornadas } from './jornadas-estado'

// RASCUNHO: gerado pelo /qa; remova esta linha quando passar rodando (veja Passo 4).
// J2 · Dia a dia: H2, H6, H7, H8, H9 (spec: .scratch/clientes/spec.md)
// Sem login próprio: a sessão vem do projeto `setup` (e2e/jornadas.setup.ts).
test.describe.configure({ mode: 'serial' })

let page: Page
const cliente = '[QA] Carla Souza'

test.beforeAll(async ({ browser }) => {
  page = await browser.newPage({ storageState: estadoJornadas })
})
test.afterAll(async () => {
  // apaga o que o teste criou (a conta é compartilhada), depois fecha
  await page.close()
})

test('J2 · H2: a lista mostra o cliente com nome e e-mail, e continua lá depois de recarregar', async () => {
  // ... cria o cliente (ponto de partida) e confere a linha
  await page.reload()
  await waitForHydration(page.getByLabel('Buscar clientes'))
  await expect(page.getByRole('row').filter({ hasText: cliente })).toBeVisible()
})

test('J2 · H6, H7: busca acha o cliente, e busca sem resultado diz que não achou', async () => { /* ... */ })
test('J2 · H8, H9: apaga o cliente e, depois de recarregar, ele não volta', async () => { /* ... */ })
```

## Fluxo

### 1. Quais jornadas
De `personas.json` (`jornadas`) e `verificacao.json`: uma jornada entra se **todas** as histórias `funcional` dela estão confirmadas. Jornada com história falhando: escreva só se ao menos um **cenário inteiro** (ex.: uma história) passou isolado, e deixe o resto como comentário `// H7: não conseguiu (D-003), sem teste até corrigir`. Prefira não escrever a escrever teste torto.

### 2. Já existe teste?
O pacote já tira as histórias cobertas por teste que passou (marca `J2 · H10`, lida pela lib, ou casado pelo orquestrador): **não gere teste para história coberta**. Antes de escrever, procure em `e2e/` marca ou nome da mesma história; existe e passou: não duplique; acrescente só o que faltar. Existe e falhou: é regressão, vai para o relatório (corrigível), **não** reescreva o teste para ele passar.

### 3. Escrever
Um arquivo `e2e/jornada-<jN>.spec.ts` (`jornada-j2.spec.ts`), com a linha `// RASCUNHO` no topo, mais o `setup` e o estado compartilhado (uma vez). Use a trilha para saber os rótulos reais; use a spec para saber o que afirmar.

### 4. Rodar (rascunho até passar rodando)

**Rode todos os gerados juntos, num só comando**, parando antes qualquer servidor seu na porta 3000 (ou com `E2E_PORT`/`E2E_PREVIEW_PORT`): `npx playwright test --project=jornadas` (traz o `setup` junto). Um por um não prova que o conjunto cabe no limite de login. Leia a saída; no fim rode também a suíte inteira do projeto (`npx playwright test`) uma vez, para ver que o `setup` não quebrou os logins dos outros specs. Não rode dois processos do Playwright ao mesmo tempo (as portas colidem).

- **Passou duas vezes seguidas:** tire a linha `// RASCUNHO`. O teste vale.
- **Falhou:** corrija o **teste** só se o erro for do teste (seletor, hidratação, limite). Se o app se comportou diferente do que a spec promete, o teste está certo e o app está errado: vira defeito. Duas tentativas de conserto, depois mova para `DIR/rascunhos/` (fora de `e2e/` e do projeto) com a saída do erro e registre.
- Nunca afrouxe a asserção para passar. Nunca deixe rascunho que falha dentro de `e2e/`: ele quebraria o `npm run e2e` de todo mundo.
- Esperar a janela do limite: o `setup` já cuida; **você** não use `sleep` longo (espera longa: laço curto de até 5 s); dê ao comando do Playwright um tempo limite alto no parâmetro `timeout` da ferramenta Bash (**não** use o comando `timeout`, que não existe no macOS).

### 5. Registrar
`DIR/cristalizacao.json`:

```json
{ "jornadas": [
  { "jornada": "J2", "arquivo": "e2e/jornada-j2.spec.ts", "historias": ["H2","H6","H7","H8","H9"],
    "estado": "valido", "execucoes": 2, "sessao": "storageState" },
  { "jornada": "J1", "arquivo": "rascunhos/jornada-j1.spec.ts",
    "estado": "rascunho_que_falhou", "motivo": "…" } ],
  "nao_cristalizado": [ { "historia": "H11", "motivo": "conferência visual (celular)" } ] }
```

Formato em `Esquemas.md` (esquema 5). `estado`: `valido` (rodou e passou), `rascunho` (escrito, não rodou), `rascunho_que_falhou`. **Só `valido` conta como prova de teste** na conta das histórias.

## Regras de revisão

Teste gerado por agente é código novo e entra em revisão humana como qualquer outro. Diga no relatório quais arquivos foram criados em `e2e/` (specs, `jornadas.setup.ts`, `jornadas-estado.ts`), qual mudança foi feita no `playwright.config.ts` e que nada foi revisado. Não faça commit: o usuário decide (dentro da planejar-v9, o commit é feito pela sessão principal).
