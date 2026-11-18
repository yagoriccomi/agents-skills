# Armadilhas verificadas do Monitor Contábil

Cada item abaixo foi encontrado operando o portal de verdade (Chrome + claude-in-chrome,
Windows, 24/08/2026). Nada aqui é suposição.
Os itens 19 e 20 são sobre o **ambiente**, não sobre o portal — e vêm antes de tudo.

---

## 1. O modal abre sem a classe `.show` quando o clique é por script

**Sintoma:** você clica em `Visualizar`, espera 20 s, e `document.querySelector('.modal.show')`
devolve `null`. Parece que o clique não funcionou. Não é isso — o modal **está** na tela.

**Causa:** o Bootstrap só acrescenta `.show` ao modal quando o clique vem do usuário. Clique
disparado por script deixa o elemento como `class="modal fade"` — visível, com o conteúdo
carregado, mas sem `.show`.

**Correção:** detectar por visibilidade e conteúdo, nunca pela classe.

```js
[...document.querySelectorAll('.modal')].filter(m => m.getClientRects().length && m.innerText.trim())
```

É o que `MC.modais()` faz. Foi essa a diferença entre "não abre nunca" e funcionar de primeira.

---

## 2. Os modais se empilham — o primeiro do DOM é o mais **antigo**

**Sintoma:** você abre o documento da empresa B e lê o teor da empresa A.

**Causa:** o app não remove o modal anterior do DOM. Chegamos a ter **3 modais visíveis
simultaneamente** (SOLLO'JOGHURT, KONA e SUPERMERCADO DA ECONOMIA DE UBATA). `querySelector`
devolve o primeiro, que é o mais velho.

**Correção:** usar sempre o **último** (`MC.modal()` faz `.pop()`), e melhor ainda: guardar o
conjunto de modais antes de clicar e esperar aparecer um que **não** estava lá — é o que
`MC.ver()` faz. Feche tudo antes de abrir o próximo.

---

## 3. O modal leva de 5 s a 20 s para chegar

Cada `Visualizar` dispara consulta ao servidor. Esperas de 3 s e até de 8 s deram falso negativo.
`MC.ver()` faz polling de 500 ms com teto de 20 s. Numa varredura, conte **~8 s por documento**.

---

## 4. A primeira célula do `tbody` é `<th>`, não `<td>`

**Sintoma:** todas as colunas saem deslocadas uma posição — na tela de Empresas, `Regime` vinha
com o nome do certificado digital.

**Causa:** a coluna do checkbox é `<th>` dentro do `<tbody>`. `tr.querySelectorAll('td')` devolve
7 células para 8 cabeçalhos.

**Correção:** usar `[...tr.children]` (pega `th` + `td`) e, se ainda sobrar cabeçalho, descartar
os vazios do início. É o que `MC.dump()` faz.

---

## 5. O Bootstrap rouba o atributo `title` depois do primeiro hover

**Sintoma:** `MC.act(i,'Visualizar')` funciona na primeira vez e depois passa a dizer
"ação não existe", com a lista de ações começando por um item vazio.

**Causa:** o tooltip do Bootstrap move `title` para `data-bs-original-title` quando o elemento
recebe hover — e em alguns estados deixa os dois vazios.

**Correção:** ler os dois atributos e manter um fallback por posição:
`MC.act(i, 0)` clica o primeiro botão da coluna Ação sem depender de texto.

---

## 6. Colunas de status são ícones SVG, sem texto

`Lida`, `Relevante` e afins devolvem string vazia em `innerText`. O estado está na classe do SVG:

| Classe | Significado |
|---|---|
| `fa-xmark` (vermelho) | **não** lida |
| `feather-check` (verde) | lida |

`MC.dump()` traduz isso para `[xmark]` / `[check]` em vez de devolver vazio.

---

## 7. Download nenhum chega ao disco na aba automatizada

**Sintoma:** `Exportar excel` mostra "Exportação feita com sucesso"; `Baixar todas as CNDs`
mostra "A baixa em lote foi concluída e está disponível para download"; a central de Downloads do
app mostra "1 concluído". **E nada aparece em `~/Downloads`.**

**Verificação:** a tabela `downloads` do histórico do Chrome (`User Data/Default/History`) não
registrou **nenhuma** entrada nova — nem com clique por script, nem com clique real por
coordenada. O mesmo botão, clicado à mão pelo usuário fora da automação, já gerou
`Monitor Contabil - SK COMPANY LTDA.xlsx` normalmente.

**Correção:** não prometa arquivo. Extraia pelo DOM com `MC.dump()` e entregue no chat. Se o
usuário quiser o arquivo do próprio portal, dispare a baixa em lote e diga a ele para clicar no
ícone de nuvem do header (central de Downloads) — esse clique tem que ser dele.

---

## 8. O autofill do Chrome não chega ao Vue

**Sintoma:** os campos de login aparecem preenchidos, você clica em *Entrar* e a página continua
em `/login`, sem mensagem de erro nenhuma.

**Causa:** o gerenciador de senhas escreve o `value` no DOM sem disparar `input`, então o
`v-model` do Vue continua vendo os campos vazios.

**Correção:** antes de submeter, sincronize o estado (você não toca no conteúdo, só notifica o
framework do que o gerenciador já preencheu):

```js
document.querySelectorAll('input').forEach(i=>{i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))});
```

Se os campos estiverem **vazios**, pare e peça o login ao usuário. Você nunca digita senha.

---

## 9. Tela restrita derruba a sessão

`/empresas/visualizar`, `/usuario/visualizar` e `/certificado/visualizar` exigem permissão. Com um
usuário sem ela (verificado com **Yago Riccomi Silveira**), a navegação não dá "acesso negado" —
ela **desloga** e joga em `/login`. Antes de concluir que uma lista está vazia, confirme qual
usuário está logado: o mesmo portal mostrou 45 empresas para a Beatriz e 0 para o Yago.

---

## 10. A aba do grupo MCP desaparece sozinha

Aconteceu **quatro vezes** numa única sessão de trabalho: a chamada seguinte responde
`Tab <id> no longer exists`. Não é erro seu.

**Correção:** `tabs_context_mcp { createIfEmpty: true }`, pegar o novo `tabId`, navegar de novo
(a sessão do portal sobrevive, está no cookie) e **reinjetar o `MC`**.

---

## 11. `screenshot` logo após `navigate` estoura o CDP

`Error capturing screenshot: CDP sendCommand "Page.captureScreenshot" timed out after 30000ms`.
O renderizador ainda está montando a SPA. Espere 7–9 s antes do primeiro screenshot; se estourar,
espere mais e repita — não é falha permanente.

---

## 12. O `javascript_tool` bloqueia respostas com HTML ou query string

Retornos contendo `innerHTML`, `location.search` ou `performance.getEntriesByType('resource')`
voltam como `[BLOCKED: Cookie/query string data]`.

**Correção:** devolva só texto já extraído (`innerText`, atributos, valores). Para saber o filtro
ativo, leia `new URLSearchParams(location.search).get('filtroRapido')` — o **valor** isolado
passa; a query inteira, não.

---

## 13. O REPL não espera `Promise` — e a `window.MC` morre a cada navegação

Uma função `async` devolve `{}` no retorno da chamada. Guarde o resultado numa variável de
`window` e leia na chamada seguinte: é o padrão de `MC.verVarias()` com `window.MCOUT`.

E **toda** navegação (`navigate` ou F5) apaga `window.MC`. Reinjete a biblioteca depois de cada
troca de tela.

---

## 14. Coordenada de clique não é confiável

O screenshot volta em escalas diferentes ao longo da mesma sessão — foram observadas
1426×684, 1568×753 e 1138×1081 — enquanto o viewport CSS era 2048×983. O fator de conversão
(`largura_do_screenshot / window.innerWidth`) muda quando a janela muda, e a tabela ainda rola
sozinha ao abrir modais.

**Correção:** clique por `MC.act()` / `MC.bar()`. Se precisar mesmo de clique real, use
`read_page` e clique pelo `ref`, nunca por coordenada memorizada. Para converter, meça na hora:

```js
(()=>{const r=MC.botoes(6)[0].getBoundingClientRect(),e=<largura_do_ultimo_screenshot>/innerWidth;
return [Math.round((r.left+r.width/2)*e), Math.round((r.top+r.height/2)*e)]})()
```

---

## 15. Filtro por URL funciona; o cabeçalho da empresa às vezes vem vazio

`/caixa-postal/5/mensagens?filtroRapido=TermoIntimacao` filtra corretamente. O cabeçalho
`Empresa: <nome>` é intermitente: numa navegação veio vazio e noutra, mesma rota, veio
`FAMILIA MORETTI SUPERMERCADO LTDA`. Não confie nele para identificar a empresa. Se `MC.empresa()`
devolver vazio, entre sem o filtro (`/caixa-postal/5/mensagens`), leia o nome e só então filtre.

---

## 16. Lista vazia aparece como uma linha de texto

Sem resultados, o `tbody` traz **uma** linha: `Nenhum registro encontrado.` — quem contar
`tbody tr` acha que há 1 item. `MC.rows()` já devolve `[]` nesse caso.

---

## 17. A URL só reflete o filtro cerca de 2 s depois

Ao percorrer o `select` de filtros lendo `location.search` com 600 ms de espera, os valores saem
**deslocados** (o rótulo de um filtro casa com o valor do anterior). Com 2,2 s eles batem. Ao
aplicar um filtro, espere ~2 s antes de reler `MC.dump()`.

---

## 18. A razão social vem truncada em Cadastros › Empresas

Naquela tela o texto chega cortado com reticências no próprio DOM (não é CSS), e **não** existe
`title` com o valor completo. Para nome completo, use as telas de Certidões ou Situação Fiscal,
onde a razão social vem inteira.

---

## 19. "Browser 1" e "Browser 2" trocam de dono entre chamadas

Esta conta tem o Claude in Chrome instalado em **vários PCs**, e os que estiverem online
aparecem na mesma lista de `list_connected_browsers`. Os nomes são rótulos de pareamento, **não**
o nome da máquina — e são **reatribuídos por ordem de conexão**.

Medido nesta sessão, com poucos minutos de intervalo:

| deviceId | rótulo às 14:0x | rótulo às 15:1x |
|---|---|---|
| `d9e53cea-...` | Browser 2 | **Browser 1** |
| `1f1d37ad-...` | Browser 1 | **Browser 2** |

Ou seja: guardar "é o Browser 1" leva você para a máquina errada na chamada seguinte. O `deviceId`
é o que identifica — e ele também muda entre sessões, então nunca reaproveite um de conversa
anterior.

**Correção:** rode `list_connected_browsers` na hora, pergunte ao usuário qual usar (sempre,
mesmo com um único item na lista — os outros PCs podem estar só offline), e conecte com
`select_browser` pelo `deviceId`. Depois confirme onde caiu lendo quem está logado no portal.

---

## 20. Administrador e usuário padrão são portais diferentes

Não é questão de permissão de tela apenas: o conjunto de dados muda. No mesmo portal, no mesmo
momento, **Beatriz Teixeira** via as 45 empresas em `/cnd-federal/visualizar`; **Yago Riccomi
Silveira** via `Total de 0 itens` na mesma rota, e foi **desconectado** ao tentar
`/empresas/visualizar` (armadilha 9).

Consequência: entrar com o perfil errado não produz erro — produz **relatório vazio ou parcial**,
que parece legítimo. Por isso a escolha do login nunca é sua. Se o gerenciador de senhas tem mais
de uma conta salva para o site, pergunte qual usar; se os campos vieram vazios, peça ao usuário
para escolher a conta no próprio Chrome. E, depois de entrar, **sempre** confirme quem logou antes
de reportar qualquer número.

---

## Sintomas mais comuns — consulta rápida

| Sintoma | O que fazer |
|---|---|
| `Tab <id> no longer exists` | A aba do grupo some sozinha. `tabs_context_mcp { createIfEmpty: true }`, navegue de novo (a sessão do portal sobrevive) e reinjete a `MC`. |
| `screenshot` estoura o tempo logo após `navigate` | A SPA ainda está montando. Espere 7–9 s e repita. |
| Retorno `[BLOCKED: Cookie/query string data]` | O `javascript_tool` bloqueia HTML e query string. Devolva só texto extraído; para o filtro ativo, leia `new URLSearchParams(location.search).get('filtroRapido')`. |
| `MC.empresa()` vazio na Caixa Postal | O cabeçalho é intermitente. Entre sem filtro, leia o nome e só então filtre. |
| Razão social com reticências em Cadastros › Empresas | Vem truncada no próprio DOM. Pegue o nome nas telas de Certidões ou Situação Fiscal. |
| Lista vazia ou parcial, sem erro | Confira quem está logado: perfil errado gera relatório vazio que parece legítimo, e tela restrita desloga. |
| Download "com sucesso" e nenhum arquivo | Esperado na aba automatizada. Extraia com `MC.dump()`. |
