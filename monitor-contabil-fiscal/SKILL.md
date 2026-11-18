---
name: monitor-contabil-fiscal
description: >
  Opera o portal Monitor Contábil (https://app.monitorcontabil.com.br) pelo navegador do usuário
  para rotinas em lote que o sistema não automatiza: varrer as 45 empresas, extrair listas inteiras
  (Situação Fiscal, CNDs, FGTS, DCTFWeb, DAS, Parcelamentos), ler o teor de documentos, triar a
  Caixa Postal e-CAC e disparar consultas em lote. ACIONAR quando o usuário disser: monitor
  contábil, app.monitorcontabil, certidões das empresas, CND vencida, situação fiscal das empresas,
  caixa postal e-CAC, termo de intimação, malha fiscal, parcelamentos das empresas, DAS do Simples,
  DCTFWeb, atualizar certidões em lote, pendências fiscais dos clientes.
---

# Monitor Contábil — operação em lote pelo Chrome

O usuário descreve uma tarefa em
linguagem natural ("levanta todas as CNDs vencidas", "quais empresas têm termo de intimação em
aberto", "atualiza a situação fiscal de todo mundo") e você a executa dentro do portal, do começo
ao fim, e devolve o resultado **no chat**.

O portal é uma SPA Vue + Bootstrap. Você o dirige por **`assets/mc-lib.js`** — uma biblioteca que
você cola dentro da página com `javascript_tool` e que dá `MC.dump()`, `MC.act()`, `MC.ver()`,
`MC.filtro()`, `MC.check()`. **Não** se dirige esse portal por cliques em coordenadas: a escala do
screenshot muda entre chamadas e a tela rola sozinha.

## Regras

1. **Opere pela `MC`, não por DOM cru nem por coordenada.** A biblioteca já trata os
   comportamentos que fazem a leitura sair errada (modal sem `.show`, modais empilhados, coluna
   deslocada, ícones sem texto, lista vazia). `references/armadilhas.md` traz sintoma, causa e
   correção de 20 comportamentos verificados: abra-o quando algo fugir do esperado, não antes.
2. **Extração é sempre pelo DOM, nunca por download.** `Exportar excel` e `Baixar todas as...`
   exibem "sucesso" mas **o arquivo nunca chega ao disco** na aba automatizada — verificado no
   histórico do Chrome. O que vale é `MC.dump()`.
3. **Entregue no chat.** O usuário quer o resultado na conversa. Só gere arquivo (.xlsx/.csv/.md)
   se ele pedir, e no formato que ele pedir.
4. **Autonomia total, com duas paradas obrigatórias.** Navegar, extrair, filtrar, marcar,
   cruzar e relatar: execute sem perguntar nada. Pare e **peça autorização** em dois casos:
   - **A ação consome crédito** (`Atualizar`, `Atualizar em lote`, `Atualizar DAS por PA`,
     `Atualizar a Situação Fiscal`). Rode `MC.orcamento(...)` **antes**, diga quantas consultas
     serão disparadas, o saldo atual e o saldo estimado depois, e espere o "pode". Protocolo
     completo na seção **Créditos**, mais abaixo — ele não é opcional.
   - **A ação envia documento a cliente** (e-mail/WhatsApp): só quando o pedido estiver na
     conversa, nunca por iniciativa própria.
5. **Login: automático quando houver uma credencial salva; pergunta obrigatória quando houver
   mais de uma.** Se o gerenciador de senhas do Chrome já preencheu os campos, entre sozinho — sem
   fricção. Mas **nunca escolha entre perfis**: administrador e usuário padrão enxergam portais
   diferentes. Havendo mais de uma conta salva (ou qualquer dúvida sobre qual usar),
   pergunte. Você nunca digita, lê ou guarda senha. Protocolo no **Passo 1**.
6. **Reinjete a biblioteca depois de cada navegação.** `navigate` ou F5 zera a `window.MC`.
7. **PARE antes do primeiro clique: pergunte em qual máquina executar.** Esta conta tem o
   Claude in Chrome instalado em **vários PCs**, e os que estiverem online aparecem juntos na
   mesma lista, com nomes genéricos (`Browser 1`, `Browser 2`) que **não** dizem de que máquina
   são. Rodar no PC errado significa operar o portal com outro usuário logado, outro escopo de
   empresas e mexer no ambiente de outra pessoa. A confirmação é **sempre** — inclusive
   quando só um navegador aparece na lista, porque os outros podem estar apenas offline naquele
   instante. Procedimento completo no **Passo 0**, que vem antes de qualquer `navigate`.

## Passo 0 — confirmar a máquina (obrigatório, antes de qualquer navegação)

Nada de Chrome acontece antes disto. Nem `navigate`, nem `tabs_create`, nem screenshot.

**1. Liste o que está pareado agora:**

```
mcp__claude-in-chrome__list_connected_browsers
```

Cada item traz `deviceId`, `name`, `osPlatform` e `isLocal`. Repare que `name` costuma ser
`Browser 1` / `Browser 2` — rótulo do pareamento, **não** o nome do PC. E o `deviceId` muda entre
sessões, então nunca reaproveite um `deviceId` de conversa anterior nem o guarde como "o certo".

**2. Pergunte ao usuário em qual máquina executar** — com a ferramenta nativa de perguntas da plataforma, listando **todos** os
navegadores retornados, um por opção, no formato `<name> (<deviceId curto>)`, mais uma última
opção com este texto exato:

> Open a confirmation screen in every connected Chrome extension and let me select the right one there.

Faça essa pergunta **mesmo que a lista tenha um único navegador**: pergunte se é nessa máquina que
ele quer que você opere. Um PC desligado não aparece na lista, e o único item visível pode ser
justamente o errado.

**3. Conecte na escolha:**

- escolheu um navegador → `select_browser { deviceId: "<escolhido>" }`
- escolheu a última opção → `switch_browser` (abre a confirmação em todos os Chromes da conta e
  espera o usuário clicar em Connect no que ele quiser; ele ainda pode dar um nome ao navegador)

**4. Confirme que chegou onde devia**, antes de trabalhar: abra a tabela e leia **quem está
logado** no canto superior direito do portal.

```js
document.body.innerText.replace(/\s+/g,' ').slice(0,90)
// -> " 97 Plano Exclusivo Beatriz Teixeira SK COMPANY LTDA Monitor Dashboards Federal Certidoes"
//      ^saldo  ^plano     ^usuario logado  ^empresa da conta
```

Diga ao usuário, em uma linha, o navegador e o usuário do portal em que você entrou — por exemplo
*"conectado no Browser 2, logado como Beatriz Teixeira, 45 empresas"*. Se o usuário do portal não
for o esperado, **pare e avise**: o escopo de empresas muda de um usuário para outro, e telas
restritas derrubam a sessão.

**Se o usuário mandar trocar de máquina no meio do trabalho**, refaça este passo do zero: a aba
antiga não vem junto, e a `window.MC` precisa ser reinjetada na nova.

## Passo 1 — entrar

```
navigate → https://app.monitorcontabil.com.br/cnd-federal/visualizar
```

Se a sessão estiver viva, a tabela carrega: siga para o passo 2. Se cair em `/login`, vale o
protocolo abaixo.

**Regra do login: entre sozinho quando houver uma credencial salva; PERGUNTE sempre que houver
mais de uma.** Entrar como **administrador** ou como **usuário padrão** dá portais diferentes —
outro conjunto de empresas, outras telas liberadas — e essa escolha nunca é sua.

**1. Veja o que o gerenciador de senhas preencheu.** Leia só o campo de e-mail; a senha você
nunca lê, nunca digita, nunca registra:

```js
JSON.stringify([...document.querySelectorAll('input')].map(i => ({ tipo: i.type, preenchido: i.value.length > 0 })))
// -> [{"tipo":"text","preenchido":true},{"tipo":"password","preenchido":true}]
```

```js
(document.querySelector('input[type=text],input[type=email]') || {}).value || '(vazio)'
```

**2. Decida com base no que achou:**

| Situação | O que fazer |
|---|---|
| E-mail preenchido **e** o usuário já disse nesta conversa qual perfil usar (e bate) | entre direto, sem perguntar |
| E-mail preenchido, mas o perfil **não** foi definido na conversa | **pergunte**: "o Chrome preencheu `<e-mail>`. Uso este login, ou é outro perfil (ADM/padrão)?" |
| Campos **vazios** | há várias credenciais salvas ou nenhuma: **peça ao usuário** para escolher a conta no próprio Chrome (clicar no campo e selecionar) ou dizer qual usar. Não preencha nada |

Você **não consegue** enumerar as contas salvas — o cofre do Chrome não é acessível por DOM, e não
deve ser. Por isso a pergunta é o mecanismo: na dúvida sobre qual perfil, pergunte; não deduza pelo
e-mail que apareceu. Se o usuário quiser outro login, quem troca a conta no Chrome é **ele**.

**3. Só então submeta.** O Vue ignora o autofill até receber os eventos:

```js
document.querySelectorAll('input').forEach(i=>{i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))});'ok'
```

e clique no botão de submit (`read_page` → `computer left_click` com o `ref` do `button[type=submit]`).

**4. Confirme quem entrou** com o snippet do Passo 0 e informe ao usuário. Se logou com um perfil
diferente do combinado, **pare e avise antes de operar** — não "aproveite" a sessão errada.

## Passo 2 — injetar o driver

Leia `assets/mc-lib.js` e cole **todo** o conteúdo em:

```
javascript_tool { action:'javascript_exec', tabId:<id>, text:<conteúdo do arquivo> }
```

Retorna `MC pronto | linhas=45 | total=45`. A partir daí:

| Chamada | O que faz |
|---|---|
| `MC.dump()` | tabela inteira como JSON, uma chave por coluna, `_i` = índice da linha |
| `MC.find('texto')` | filtra o dump por qualquer texto (CNPJ, razão social, situação) |
| `MC.acts(i)` | nomes das ações disponíveis na linha `i` |
| `MC.act(i,'Atualizar')` | clica a ação pelo nome (ou por índice: `MC.act(i,0)`) |
| `MC.ver(i)` | abre o documento da linha, espera o modal, devolve o **teor** e fecha |
| `MC.verVarias([0,6,9])` | faz isso em série; leia `window.MCOUT` depois (~8 s por item) |
| `MC.filtro('Irregulares')` / `MC.filtros()` | aplica / lista o filtro rápido da tela |
| `MC.check(r=>r['Situação']==='Irregular')` / `MC.desmarcar()` | marca / desmarca em massa |
| `MC.bar('Atualizar em lote')` / `MC.barList()` | clica / lista os botões da barra |
| `MC.creditos()` | saldo de créditos lido do header (`null` se não conseguir ler) |
| `MC.orcamento(pred)` | quantas consultas a ação vai disparar, saldo atual, saldo estimado depois e a lista de alvos |
| `MC.total()`, `MC.empresa()`, `MC.n()` | total de itens, empresa da tela, linhas carregadas |

Rotas, colunas e ações de cada tela: **`references/mapa-sistema.md`**.
Receitas prontas por tipo de tarefa: **`references/receitas.md`**.

## Passo 3 — executar a tarefa

Traduza o pedido do usuário para o par (tela, operação) usando o mapa, rode, e **releia sempre
`MC.dump()` depois de qualquer filtro** (o SPA leva ~2 s para trocar os dados).

Exemplo verificado ponta a ponta — motivo de cada CND irregular:

```js
MC.dump().filter(r=>r['Situação']==='Irregular').map(r=>r._i)   // → 24 índices
MC.verVarias([0,6,9])                                            // aguarde ~24 s
window.MCOUT                                                     // teor de cada certidão
```

## Passo 4 — entregar

Resuma no chat: número de empresas afetadas, o recorte pedido, e a tabela. Se algo ficou de fora
(consulta que falhou, empresa sem certificado), **diga explicitamente quais e por quê**.

## Créditos — protocolo obrigatório

Toda ação que dispara consulta ao órgão (`Atualizar` numa linha, `Atualizar em lote`,
`Atualizar DAS por PA`) gasta crédito do plano. **Nunca dispare sem autorização explícita do
usuário nesta conversa.** A sequência é sempre esta:

**1. Orce antes de tocar em qualquer botão.**

```js
MC.orcamento(r => r['Situação'] !== 'Regular')
```

devolve, por exemplo:

```json
{ "consultas": 24, "saldoAtual": 97, "saldoEstimadoDepois": 73,
  "alvos": ["SOLLO'JOGHURT LTDA", "KONA INDUSTRIA E COMERCIO LTDA", "..."] }
```

**2. Informe e peça o "pode".** Diga o número, o saldo e o que sobra — nesta ordem, sem enterrar
a informação no meio de um parágrafo:

> Vou atualizar **24 empresas** em Certidões RFB/PGFN (as irregulares).
> Saldo atual: **97 créditos** → estimado depois: **73**.
> Posso disparar?

Liste as empresas se forem poucas (até ~10); acima disso, mostre as primeiras e o total. **Sem
resposta afirmativa, não execute** — apresente o orçamento e pare por aí.

**3. Execute só depois do aceite**, e reconfira:

```js
MC.creditos()   // releia o saldo DEPOIS de terminar
```

**4. Reporte o consumo real** — quantas consultas foram disparadas, saldo antes, saldo depois.

**Ressalva honesta:** o portal não publica a tabela de custo por consulta. `saldoEstimadoDepois`
assume **1 crédito por consulta**. Diga isso ao usuário como estimativa, e use a releitura do
passo 3 para informar o custo real — se a razão não for 1:1, avise na hora e corrija a estimativa
nas próximas vezes.

**Se `MC.creditos()` devolver `null`**, não invente número: diga que não conseguiu ler o saldo,
informe só a quantidade de consultas, e pergunte se pode seguir assim.

## Quando algo fugir do esperado

| Sintoma | O que fazer |
|---|---|
| `Tab <id> no longer exists` | A aba do grupo some sozinha. `tabs_context_mcp { createIfEmpty: true }`, navegue de novo (a sessão do portal sobrevive) e reinjete a `MC`. |
| `screenshot` estoura o tempo logo após `navigate` | A SPA ainda está montando. Espere 7–9 s e repita. |
| Retorno `[BLOCKED: Cookie/query string data]` | O `javascript_tool` bloqueia HTML e query string. Devolva só texto extraído; para o filtro ativo, leia `new URLSearchParams(location.search).get('filtroRapido')`. |
| `MC.empresa()` vazio na Caixa Postal | O cabeçalho é intermitente. Entre sem filtro, leia o nome e só então filtre. |
| Razão social com reticências em Cadastros › Empresas | Vem truncada no próprio DOM. Pegue o nome nas telas de Certidões ou Situação Fiscal. |
| Lista vazia ou parcial, sem erro | Confira quem está logado: perfil errado gera relatório vazio que parece legítimo, e tela restrita desloga. |
| Download "com sucesso" e nenhum arquivo | Esperado na aba automatizada. Extraia com `MC.dump()`. |

Qualquer outro sintoma: `references/armadilhas.md` (sintoma, causa e correção).
