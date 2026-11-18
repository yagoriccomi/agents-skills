# Passo 1 — protocolo de login

Vale quando o `navigate` do Passo 1 do `SKILL.md` cai em `/login`. O "snippet do Passo 0" citado
no item 4 está em `escolha-da-maquina.md`, item 4.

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
