# Passo 0 — confirmar a máquina

Procedimento completo do Passo 0 do `SKILL.md`. Nada de Chrome acontece antes dele.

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
