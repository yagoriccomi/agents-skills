---
name: test-auth
description: Feita pelo orquestrador: entra no template por código de e-mail (lido no log do servidor), uma vez por persona, e confere o guard da área logada
category: auth
---

# Skill: Login e guard (template: código por e-mail)

Roda **antes** das personas e é o único lugar que pede código de login. Quem executa é **o orquestrador** (não existe subagente de login: custava ~165 mil tokens por ~2 min de trabalho). Detalhes e limites em `system_files/PlaywrightNavegador.md`.

## Entradas

`base_url`, `personas.json` (uma `conta_de_teste.email` por persona), `rotas.json` (o guard), `DIR` (fora do projeto). Roteiro em `DIR/roteiro-acesso.mjs`, rodado com `QA_PROJETO` = raiz do projeto; importa só de `./qa-lib.mjs`.

## Passos

### 1. Guard sem login (uma vez)
`abrir(browser, { id: 'acesso' }, { perfil: 'guard', semSessao: true })` (a trilha é `acesso-guard.jsonl`; o guard **não precisa de persona**). Abra a primeira rota protegida (`/app`). Esperado: `/login?redirect=<caminho>`. Capture. Abriu sem login: **defeito crítico** (guard furado).

### 2. Login de cada persona
Para cada persona, **um** login: `abrir(browser, persona, { perfil: 'login', semSessao: true })` + `entrar()` (digita o e-mail, lê o código no log, entra, guarda a sessão; começa de qualquer rota). Espaço entre logins: o de `limiteDeLogin()`, guardado em arquivo (vale entre processos). Confira com `conferirContexto(page, { logado: true, emailVisivel: email })`; app que só mostra o e-mail no **menu do avatar**: acrescente `soNoMenu: true` (e `nomeConta` se houver; sem ele vale o botão Sair, o que **não prova** a conta certa: diga no `acesso.json`). Capture a primeira tela logada.

**O verificador usa a mesma conta de teste da persona, com sessão própria** (`sessaoId: 'verificador'`, mesmo e-mail): ele precisa ler o dado que a persona criou. A sessão é criada aqui logo depois da persona, respeitando o espaço. Conta separada só para o login descartável de um achado que exige sessão nova.

**Redirect**: abra `/login?redirect=/app/<uma-rota>` sem sessão, entre (`inicio: '/login?redirect=...'`) e veja se cai na rota pedida.

### 3. Falha de login

| O que aconteceu | Resultado |
|---|---|
| Linha do código não aparece em 20 s | `bloqueado`: "código não apareceu no log" |
| 429 / mensagem de limite | espere 60 s, tente uma vez; depois `bloqueado` |
| Código recusado na primeira vez | releia o log e tente uma vez |
| `ACCOUNT_CLOSED` | `bloqueado`: use outro e-mail de teste |

Persona sem login: todas as histórias dela `bloqueado`, nunca `nao_conseguiu`.

### 4. Registrar
Grave `DIR/acesso.json` (esquema 7): `guard`, `logins` (com `primeira_tela`), `redirect` e `problemas_do_plugin`. Entram no relatório como cenários próprios (`ACESSO-guard`, `ACESSO-primeira-tela`, `ACESSO-redirect`), não como história da spec (salvo se a spec tiver "entrar com e-mail e código": aí o login **é** a prova dela).
