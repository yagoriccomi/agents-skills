# Planejar v9

**Do pedido ao sistema no ar: você diz "crie um CRM com a cara do WhatsApp" e o Claude planeja, desenha, constrói, testa, revisa a segurança e publica.** Nada vai para a sua conta da Cloudflare sem o seu "sim".

Uma skill do Claude Code que cria sistemas web do zero sobre o [template tanstack-cloudflare](https://github.com/thaleslaray/tanstack-cloudflare-template) (Cloudflare Workers, banco D1, login pronto), seguindo o método do Matt Pocock: perguntas antes do código, especificação, tickets pequenos e um agente por ticket. Também retoma um sistema que parou no meio.

## Instalar com um prompt

Abra o **Claude Code** (no terminal ou na aba **Code** do Claude Desktop), cole o texto abaixo e envie:

```text
Instale a skill planejar-v9: clone https://github.com/thaleslaray/planejar
na pasta de skills do Claude Code (~/.claude/skills/planejar-v9; no Windows,
%USERPROFILE%\.claude\skills\planejar-v9). Depois leia a seção "Pré-requisitos"
do README dela, confira cada item nesta máquina e me diga o que falta e como
instalar. Não instale nada sem me perguntar.
```

Depois, abra uma **sessão nova** numa pasta vazia e faça o pedido com as suas palavras, por exemplo "crie pra mim um crm simples com a cara do whatsapp". Também dá para chamar `/planejar-v9`.

> Prefere fazer à mão? Veja [Instalação manual](#instalação-manual).

## O que vem no pacote

| Parte | O que é | O que faz |
|---|---|---|
| **A skill** ([`SKILL.md`](SKILL.md) e [`references/`](references/)) | O roteiro que o Claude segue, do pedido à entrega. | Conduz as etapas, decide quem faz cada coisa, confere o resultado de cada uma e para quando precisa de você. |
| **O agente implementador** ([`agents/`](agents/)) | Um subagente só com ferramentas de código e terminal. | Faz cada ticket. Custa uma fração de um subagente comum, porque não carrega conectores. |
| **As skills do Matt Pocock** ([`references/mattpocock/`](references/mattpocock/)) | Cópias de grilling, especificação, tickets, implementação, TDD e revisão de código. | São o método. A cópia fixa a versão: quando o Matt muda uma skill, nada muda aqui sem você atualizar. |
| **O catálogo** ([`references/catalogo/`](references/catalogo/)) | Skills de terceiros: design, revisão de interface, segurança. (A atlas da Cloudflare não está aqui: o setup a baixa do GitHub.) | Usadas no desenho das telas, nas revisões e na auditoria de segurança. |
| **O validador** ([`references/qa/`](references/qa/)) | Uma pessoa simulada que usa o sistema no navegador. | Percorre cada jornada como o usuário real faria e procura defeito. |

## Tudo que dá para fazer

Peça do seu jeito; as frases abaixo são exemplos. A coluna **Seu sim** diz quando a skill para e espera você:
- **Sim:** nada acontece sem a sua resposta.
- **Pausa:** a skill mostra o resultado e pergunta se segue.
- **—:** segue sozinha.

### Os modos

| Peça assim | O que a skill faz | Seu sim |
|---|---|---|
| "Crie um protótipo de CRM com a cara do WhatsApp, pra eu mostrar na aula" | Protótipo navegável em cerca de 15 minutos: todas as telas, com dados de exemplo, sem login nem banco | Pausa: parar ali, fazer o funcional ou o completo |
| (depois do protótipo) "faz o funcional" | Protótipo funcional: login, banco e telas funcionando, publicado como teste. De 2 a 3,5 horas, cerca de 1,2 milhão de tokens | Sim, para publicar |
| "Crie um CRM com a cara do WhatsApp" | O sistema completo: perguntas, especificação, desenho, tickets, construção, revisões, segurança e publicação. Cerca de 5 a 7 horas | Pausa no desenho; sim para publicar |
| "Por enquanto só o planejamento" | Para depois dos tickets, sem construir | — |
| "Pare depois do mockup pra eu ver o desenho" | Para no desenho navegável, antes do código | Pausa |
| "Aceite tudo e decida tudo por mim" | Decide as perguntas de produto sozinha e registra cada decisão | Só o sim de publicar continua |
| "Continue de onde parou" | Retoma pela lista de tickets e pelo registro de decisões, sem refazer o que fechou | — |
| "Modo aprendizado" / "me explica cada etapa" | Para na entrada de cada etapa grande para explicar o que vem e por quê, e narra o resto | Pausa em cada etapa grande |

### O caminho do sistema completo

| Etapa | O que acontece |
|---|---|
| **1. Setup** | Baixa o template, confere o plugin da Cloudflare, pergunta o modelo dos subagentes |
| **2. Perguntas** | Tira antes do código as dúvidas que mudam o produto, numa rodada só |
| **3. Especificação e desenho** | Histórias do ponto de vista de quem usa, arquitetura com limites e custos, e um desenho navegável de todas as telas para você aprovar |
| **4. Tickets** | Partes pequenas, que rodam 2 ou 3 ao mesmo tempo, mais a lista fixa do fim |
| **5. Construção** | Um agente por ticket, cada um numa cópia separada do projeto, com o teste escrito antes do código |
| **6. Fim** | Revisão de código e de interface, uma correção única, revisão visual, cinco revisões de segurança, o validador sobre todas as histórias, a publicação, o reteste no ar, o teste de carga, a medição de velocidade das telas e a limpeza da conta de teste |

Tudo do fim também é ticket, na mesma lista: se uma revisão acha um defeito, ele vira um ticket de correção, não uma nota esquecida no relatório.

### O que você recebe

- O sistema no ar, num endereço `workers.dev` de teste ou no seu domínio.
- O relatório de entrega, conferido por um agente que não construiu nada: o que foi provado, o que ficou de fora, e a diferença entre testado no computador, publicado e validado no ar.
- Os registros do caminho: a especificação, as decisões, os tickets, os relatórios de segurança e de velocidade.

### O que não faz

- **Mudar um sistema que já existe.** Para feature ou correção, use as skills do Matt direto.
- **Outra stack.** O template já decidiu: TanStack Start num Cloudflare Worker, D1, Better Auth, R2, Tailwind e shadcn.
- **App de celular nativo.** O sistema é web, feito para funcionar bem no celular.
- **Publicar sozinha.** O deploy, os comandos que mexem na conta e os segredos sempre pedem o seu sim.

## Segurança

- **Nada vai para a sua conta sem o seu sim.** A skill mostra de uma vez a sequência inteira (o que vai ser criado, onde, e o teste de carga) e só roda depois da sua resposta. Comando fora dela pede outro sim.
- **Quem publica é só a sessão principal.** Subagente nunca publica, mesmo com um sim repassado por outro agente.
- **Segredo não passa pela conversa.** A chave do serviço de e-mail você cola no terminal, nunca no chat.
- **Sem atalho de login em produção.** A sessão de teste criada direto no banco só vale num Worker de teste, apagado no fim.
- **Dados de exemplo saem antes de publicar.** O sistema vai para o ar vazio.
- **Cinco revisões de segurança no fim**, cada uma pega o que as outras deixam passar: ataque, revisão das mudanças, lista da OWASP, login e isolamento entre contas, e uma auditoria completa com um segundo agente conferindo cada achado.

## Pré-requisitos

Iguais no Mac, no Windows e no Linux.

**Para rodar (a skill para no começo se faltar):**
- **Claude Code** com subagentes. O design segue o modelo da sessão (o Opus é o recomendado); a execução vai para subagentes (o Sonnet é o recomendado).
- **O plugin oficial da Cloudflare.** A skill confere no setup e mostra como instalar se faltar:
  ```
  claude plugin marketplace add cloudflare/skills
  claude plugin install cloudflare@cloudflare
  ```
  Depois, abra uma sessão nova.
- **Node.js 22 ou mais novo, npm e git** (o template pede).
- **O navegador dos testes:** `npx playwright install chromium`.

Não precisa instalar: as skills do Matt, a auditoria de segurança e o catálogo de design vêm copiados aqui; o template e a atlas da Cloudflare (em `~/.claude/skills/cloudflare-atlas`) a skill baixa do GitHub; o k6 do teste de carga o template baixa sozinho (programa oficial, versão fixa, soma conferida).

**Só para publicar:**
- **Conta na Cloudflare** e `npx wrangler login`. O plano gratuito serve para o Worker de teste.
- **Conta e chave da Resend**, para o código de login chegar por e-mail no sistema real. Sem ela, só o Worker de teste vai ao ar, com a sessão de teste criada direto no banco dele.

## Custo e compatibilidade

| | |
|---|---|
| Sistema | **macOS: testado.** Windows e Linux: os pré-requisitos existem nos dois, mas a skill nunca rodou neles. |
| Claude | Claude Code no terminal ou na aba Code do Claude Desktop. |
| Custo medido | Sistema completo (CRM com cara de WhatsApp, 17/11/2026): 6h58 da especificação à versão pronta, cerca de 7,4 milhões de tokens, mais uns 2,2 milhões da auditoria de segurança no perfil rápido. Protótipo funcional: 3h29, 1,19 milhão. A produção inteira pede um plano Max. |
| Segurança no macOS | A auditoria completa não executa o sistema, então nada fica confirmado por execução. A skill avisa. |
| Python 3 | Só para os scripts que atualizam as cópias do Matt e do catálogo. Quem só usa a skill não precisa. |

## Instalação manual

1. Clone ou baixe este repositório na pasta de skills: `~/.claude/skills/planejar-v9/` (no Windows, `%USERPROFILE%\.claude\skills\planejar-v9\`).
2. Confira os [pré-requisitos](#pré-requisitos).
3. Abra uma sessão nova do Claude Code. Para conferir, `claude plugin list` deve mostrar `planejar-v9@skills-dir`; sem reabrir a sessão, rode `/reload-plugins`.

## Atualizar

- **A skill:** `git pull` na pasta dela (ou troque a pasta pela versão nova) e abra uma **sessão nova**. A versão está em [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) e o histórico no [CHANGELOG](CHANGELOG.md).
- **As cópias do Matt:** `python3 scripts/atualizar-matt.py` mostra o que mudou no plugin do Matt instalado na máquina; com `--aplicar`, atualiza. Arquivos que você editou não são sobrescritos.
- **O catálogo:** `python3 scripts/atualizar-catalogo.py`, com as mesmas regras. As fontes estão em [`references/catalogo/fontes.json`](references/catalogo/fontes.json).
- **As documentações de integração** (WhatsApp oficial da Meta e uazapi, em [`references/catalogo/docs/`](references/catalogo/docs/)): `scripts/atualizar-docs.sh` mostra a data de cada cópia; com `--aplicar`, atualiza na internet e copia de novo. É passo de quem mantém a skill, antes de fechar cada versão: a origem são as skills `docs-uazapi` e `docs-meta` instaladas na máquina, e a da Meta exige o Firecrawl. Quem só usa a skill recebe as cópias com a data da versão; a da uazapi se atualiza sozinha no projeto, com Python.

## Desinstalar

Apague a pasta `~/.claude/skills/planejar-v9`. Os sistemas que ela criou continuam nas pastas deles e na sua conta da Cloudflare.

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| A skill não aparece | Abra uma sessão nova, ou rode `/reload-plugins`. |
| "Falta o plugin da Cloudflare" | Rode os dois comandos dos [pré-requisitos](#pré-requisitos) e abra uma sessão nova. |
| A sessão caiu no meio | Abra uma nova na mesma pasta e peça "continue de onde parou". A skill confere antes se nenhum agente da sessão antiga ainda trabalha. |
| O código de login não chega no sistema publicado | Falta a chave da Resend, ou o domínio de envio não foi verificado nela. |
| O sistema no ar ficou lento | Confira o cabeçalho `cf-placement` de uma resposta: deve mostrar a região perto do banco (`remote-IAD` com o banco no leste dos EUA). Se mostrar outra coisa, o Worker está longe do banco. |

## Para quem desenvolve

Cada versão é testada com a [skill-creator](https://github.com/anthropics/skills), comparando com a versão anterior. O resultado de cada uma está no [CHANGELOG](CHANGELOG.md).

## Créditos e aviso

Feito por [Thales Laray](https://thaleslaray.com.br). O método é o das skills do [Matt Pocock](https://github.com/mattpocock); as skills de terceiros copiadas aqui mantêm as licenças delas (origem e versão em [`references/catalogo.lock.json`](references/catalogo.lock.json), [`references/mattpocock.lock.json`](references/mattpocock.lock.json) e [`references/design/ORIGEM.md`](references/design/ORIGEM.md)).

Este projeto não é da Anthropic, da Cloudflare nem do Matt Pocock, e não tem ligação com eles.
