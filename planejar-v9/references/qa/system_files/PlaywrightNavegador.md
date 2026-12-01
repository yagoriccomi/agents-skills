# O navegador do /qa: Playwright rodado pelo agente

O agente escreve **scripts node** e roda com o Bash, usando o Playwright que o próprio projeto já tem (`@playwright/test`). Sem extensão, sem MCP de navegador. O servidor é **sempre local**; o /qa nunca testa no endereço publicado.

## Onde tudo fica: fora do projeto

Trilhas, capturas, sessões, resultados, pacotes e roteiros vão para **`DIR` = `~/.cache/qa-v9/<projeto>/<feature>/`** (a lib calcula; `QA_DIR` troca). **Gravar em `.scratch/` durante a rodada reinicia o `vite dev` e derruba a navegação**; dentro do projeto fica só o relatório final e os defeitos, gravados pelo orquestrador de uma vez no fim. Nenhum agente grava na raiz do projeto. As sessões (cookie de login) também ficam em `DIR`, fora do git.

```
DIR/  qa-lib.mjs · dev.log · sessoes/ · trilhas/ · capturas/ · pacote-*.md
      rotas.json personas.json codigo.json acesso.json · resultados-*.json verificacao.json cristalizacao.json
      roteiro-<persona>-<perfil>.mjs   (não apague até o fim da rodada)
```

**Rodar:** os roteiros moram em `DIR`, **fora do projeto**, e dali o `@playwright/test` não resolve. Por isso:
- A lib (`qa-lib.mjs`, copiada para `DIR`) resolve o Playwright **a partir da raiz do projeto** (`QA_PROJETO`, ou a pasta atual se a variável não existir) e **exporta `chromium` e `devices`**.
- **O roteiro importa só da lib**: `import { chromium, abrir, entrar, ... } from './qa-lib.mjs'`. **Nunca** `import ... from '@playwright/test'` (nem caminho absoluto para o `node_modules`).
- Defina `QA_PROJETO` sempre que o diretório atual não for a raiz do projeto (a lib avisa com a mensagem certa se o Playwright não resolver).

`QA_PROJETO=<projeto> QA_DIR=$DIR QA_FEATURE=<feature> QA_URL=http://localhost:3000 QA_RODADA=<id da rodada> node $DIR/roteiro-vendedor-metodico.mjs`

**Pacote gerado, não escrito à mão:** `montarPacote` (na lib) monta `DIR/pacote-<persona>-<perfil>.md` e `DIR/pacote-verificador.md` a partir de `personas.json`, das histórias e do resumo do `AGENTS.md`. Pela linha de comando, **com `QA_URL` na frente de cada comando** (a lib recusa montar sem ela; não há porta padrão): `QA_URL=http://localhost:3000 node $DIR/qa-lib.mjs montar-pacote BrowserTestAgent <persona> <perfil> [H3,H4] [--lote=a]` ou `QA_URL=... node $DIR/qa-lib.mjs montar-pacote VerifierAgent [economico|completo]` (a mesma `QA_URL` da rodada; se o shell já a exporta, tanto faz). **Lote:** `--lote=a`, `--lote=b` dão `pacote-<persona>-<perfil>-<lote>.md`, `resultados-...-<lote>.json` e ids de achado com o lote (`vendedor-I-a1`); o verificador lê os dois lotes. O estado inicial que se repete vai uma vez no topo, a história não se repete em "objetivo", e o orçamento é **6 KB** (o resumo do projeto encolhe primeiro; `DIR/resumo-projeto.md` ou a opção `resumo` trocam a extração automática; `memoria` ou o `defeitos.json` anterior põem a linha MEMÓRIA). Passou de 6 KB mesmo assim: aviso "divida o lote" (rode de novo com `historias` e `--lote`). Teste e2e que falhou entra no pacote do verificador como regressão (`E1...`, `Esquemas.md` seção 4). O de cristalização continua à mão.

## Servidor com o log guardado

O código de login só aparece no log: `npx vite dev --port 3000 --strictPort > $DIR/dev.log 2>&1` em segundo plano (`run_in_background`). Espere responder **sem `timeout`** (não existe no macOS): `esperarServidor()` da lib, ou laço curto `until curl -s -o /dev/null http://localhost:3000/; do sleep 3; done` com limite de voltas. Espera longa em geral: laço curto com `sleep` de até 5 s. Porta ocupada por servidor que **não** é seu: pergunte ao usuário (parar o dele ou `--port 3001` com `QA_URL`); nunca adivinhe o código.

No `vite dev` sem provedor de e-mail, o servidor imprime `[auth] código de login para <email>: <6 dígitos>`. `lerCodigo(email)` lê a última linha daquele e-mail, só da parte escrita depois do pedido. Não apareceu em 20 s: `bloqueado` com o motivo; nunca pule o login. O formato é contrato do template (`e2e/helpers.ts`, `src/lib/auth-otp.ts`).

## O limite de pedidos de código

5 pedidos por minuto por IP; pedir e verificar são **dois POSTs** por login:
- **Um login por persona** (mais um para o verificador, sessão própria), não por história nem por perfil. A sessão vale 7 dias e fica em `DIR/sessoes/<persona>.json`.
- **Espaço entre logins**: `limiteDeLogin()` (lê `src/lib/auth-rate-limit.ts` ou o rate limit do `wrangler.jsonc`: `5 x período / limite`; 60 s no template), guardado em `ARQ_ULTIMO` (vale entre processos; exportado). `QA_ESPACO_LOGIN_S` força outro.
- 429 ou mensagem de limite: espere 60 s e tente **uma** vez; falhou de novo, `bloqueado`.
- **Sair** encerra a sessão: roda por último, em sessão **descartável**, que a lib nunca guarda. O template guarda um cookie de cache da sessão por 60 s: depois do Sair uma cópia antiga parece viva por esse tempo.

## Seletores

Em ordem: `getByRole` com o nome acessível, `getByLabel`, `getByPlaceholder`, `getByText`; texto em pt-BR como na tela. Nunca classe CSS nem XPath. Escreva o roteiro **depois de olhar a tela** (`snapshot(page)`), não antes. Elemento que a persona precisa e não tem nome acessível é achado. **Link e botão são papéis diferentes** (`getByRole('link')` x `'button'`): "Fechar", "Editar", "Dados do contato" podem ser links.

## A lib (`qa-lib.mjs`)

Formatos de persona, trilha e resultado: `Esquemas.md` (o pacote traz o seu trecho). A persona é o objeto de `personas.json` (`id`, `conta_de_teste.email`).

| Função | Para quê |
|---|---|
| `abrir(browser, persona, { celular, semSessao, descartavel, sessaoId, perfil, inicio })` | contexto com a sessão guardada, **conferida**: caiu em `/login`, devolve `{ ok: false, sessaoMorta: true, motivo }`. `semSessao`: limpo. `descartavel`: nunca guarda (sair). `sessaoId: 'verificador'`. `perfil`: cria a trilha. `inicio` passado de propósito navega sempre (mesmo sem sessão, `semSessao` ou `descartavel`); sem ele, `/app` só confere a sessão guardada |
| `entrar(sessao, persona, { inicio, guardarSessao, esperaMs, impaciente })` | login por código de qualquer rota (`inicio: '/login?redirect=...'`); registra `pedir_codigo` e `entrar`; espaçado; reaproveita sessão válida. `impaciente: true`: não espera hidratar, Enter com e-mail vazio, e-mail cedo demais, código errado antes do certo; devolve o que a tela fez |
| `historia(id, fazer)` | uma história de um lote: erro ou `Travou` não derruba as outras; devolve `{ id, ok, valor/erro }` |
| `agir(page, registrar, descricao, fazer, { espera, lancar })` | executa, registra, `Travou` na **3ª** repetição sem mudança. Devolve **`{ ok, descricao, mudou, url, cliques?, erro? }`**; erro dentro de `fazer` é lançado (`lancar: false` o devolve). `fazer(page, { cliqueDuplo, cliquesEmSequencia })`: cliques **reais** (padrão do impaciente). `{ sondaSintetica: true }` liga também `cliquesNoMesmoTick` (N `el.click()` no mesmo tick, rotulado `sintetico` na trilha): **não é uso padrão e não prova defeito** |
| `asserir(condicao, descricao, { esperado, obtido })` | devolve **`{ ok, descricao, esperado?, obtido? }`** (já é o formato de `assercoes[]`); o `ok` vem só da condição. Num `if`, use `.ok` (o objeto é sempre "verdadeiro") |
| `asserirAcabamento(...)`, `alvoDeToque(locator, descricao, minimo = 44)`, `areaClicavel(locator)` | acabamento (não derruba a história). A área clicável real (inclui `::after` e padding) sai de `elementFromPoint`, não da caixa visível |
| `conferirLarguras(page, persona, historia, { larguras, colunaMinima })` | 320, 390, 768, 1024, 1280 e 1440. Por largura: `corteDaPagina` (+ `culpados`), `cortados` (texto estourando sem reticências), **`cobrem`** (um elemento SOBRE outro: controles ou regiões, ex.: painel sobre o chat) e **`dividem`** (lado a lado que ESPREME uma coluna de texto abaixo de `colunaMinima`, 320 px, só de 768 px para cima). `ok` = sem corte, sem texto cortado e sem cobrir; `dividem` não derruba o `ok` (pode ser o desenho): confira o campo que a spec pede (spec "cobre": `dividem` é achado; spec "divide": `cobrem` é). Ignora rolagem horizontal declarada (`overflow-x: auto/scroll`), carrossel/`scroll-snap`, reticências, o que está fora do recorte visível e até 1 px de diferença. Captura só do que tem problema; restaura a largura |
| `observar(texto)` | nota na trilha, sem asserção |
| `assinatura(page)` | estado da tela: URL, texto, `aria-*`, classe `dark`, campos, foco |
| `conferirContexto(page, { caminho, logado, emailVisivel, nomeConta, soNoMenu, rotaSessao, viaSessao })` | trava (c): logado, página certa e **conta certa**. A prova da conta, nesta ordem (`via` diz qual): **`email`** visível; **`nome-da-conta`** visível (`nomeConta`); **`sessao`**: a página chama a rota de sessão (`/api/auth/get-session`, a do Better Auth do template, **vale em qualquer projeto do template**; `rotaSessao` troca) e compara o e-mail com `emailVisivel`. Rota devolvendo **outro** e-mail: falha na hora (conta errada). Só com `soNoMenu: true` e nada acima servindo, o botão Sair (`botao-sair`) passa, mas **não prova a conta** |
| `montarPacote(agente, opcoes)`, `resumirAgents(arquivo)` | gera o pacote de `BrowserTestAgent`, `VerifierAgent` (todos os perfis, achados das personas, amostra com toda história que salva dado e toda de conferência visual) e `CrystallizationAgent`; linha de comando: `node qa-lib.mjs montar-pacote <Agente> ...` |
| `lerTestesExistentes()`, `registrarTestesPassaram(rel.json)`, `historiasCobertas()` | lê as marcas `J2 · H10, H12` dos e2e (`node qa-lib.mjs testes-existentes`), registra quais passaram (`testes-passaram`) e devolve as histórias que teste que passou prova |
| `validarResultado(arquivo, { corrigir })` | confere `resultados-*.json` e `verificacao.json` contra o `Esquemas.md` (classes, gravidades, resultados, vereditos; `trade_off` sem decisão registrada); `node qa-lib.mjs validar <arquivo>... [--corrigir]` |
| `recarregarEConferir(page, conferir)`, `capturar(page, persona, historia, rotulo)` | recarrega e confere; captura da página inteira sem o Devtools |
| `snapshot(page)`, `html(locator)`, `limpar(texto)` | árvore de acessibilidade e HTML **sem caminho de código** |
| `trilha(persona, perfil)`, `lerCodigo`, `esperarHidratacao`, `esperarServidor`, `limiteDeLogin`, `ARQ_ULTIMO` | resto |

**Sem caminho de código na frente do agente:** o dev do template põe `data-tsd-source="/src/..."` nos elementos e o Playwright o imprime nos erros (strict mode) e no HTML. A lib o remove das mensagens de erro de `Locator` e de `page.click/fill/...`, de `agir`, `historia`, `observar`, `snapshot` e `html`. Em `try/catch` próprio passe a mensagem por `limpar()`. **`click()` em botão desabilitado falha em 3 s** com mensagem clara (passe `{ timeout }` para esperar mais). **A trilha guarda todas as execuções** da rodada (`QA_RODADA` igual em todos os processos); `execucao` separa os processos.

Provas da lib contra o template real: `poc/prova-lib/` (`prova.mjs`, `prova2.mjs`). Algo não bate com o app (texto de botão): ajuste a cópia em `DIR`, não o original.

## Celular e larguras

`abrir(..., { celular: true })` usa o iPhone 13 do Playwright (390x664). Para história de tela, `conferirLarguras` percorre as larguras do protocolo de celular da v9 (320, 390, 768, 1024, 1280, 1440) só para corte, cobertura (`cobrem`) e divisão (`dividem`); o protocolo completo (`references/protocolo-mobile.md`) é outro passo.

## Segurança

Só `localhost` (`QA_URL` fora dele: pare e pergunte). Nada de e-mail ou dado real: `qa-<persona>-<timestamp>@exemplo.test`. Não leia nem imprima `.dev.vars` nem cookies.
