---
name: planejar-v9
description: "Criar um sistema web novo do zero, do protótipo navegável em minutos ao sistema no ar, a partir do template tanstack-cloudflare (Cloudflare Workers, D1, Better Auth), pelo pipeline Matt Pocock (setup, grilling, spec, tickets, implement-spec) e um fechamento em tickets que confere, publica e entrega; ou retomar a criação de um sistema que parou no meio. Use sempre que o usuário pedir para criar, fazer, montar ou prototipar um app, sistema, CRM, agenda, painel ou produto web novo, ou uma demo dele, mesmo que não cite a skill, o template ou o Matt. Não usar para feature, ajuste ou correção em sistema existente: aí as skills do Matt são chamadas direto."
---

# Planejar v9

Leva um pedido ("crie um CRM com a cara do WhatsApp") até o sistema no ar. São seis passos, nesta ordem; cada um é uma skill do Matt Pocock, lida pelo caminho abaixo e executada como está escrita, mais o que esta página acrescenta.

| Passo | Skill | O que a v9 acrescenta |
|---|---|---|
| 1. Setup | [setup-matt-pocock-skills](references/mattpocock/skills/engineering/setup-matt-pocock-skills/SKILL.md) | o template, o plugin da Cloudflare, as duas perguntas iniciais |
| 2. Decisões | [grilling](references/mattpocock/skills/productivity/grilling/SKILL.md) | as perguntas de produto que o template não responde |
| 3. Especificação | [to-spec](references/mattpocock/skills/engineering/to-spec/SKILL.md) | cinco subseções e o mockup navegável da direção |
| 4. Tickets | [to-tickets](references/mattpocock/skills/engineering/to-tickets/SKILL.md) | os tickets 01 e 02, os tickets do fim |
| 5. Implementação | [implement-spec](references/mattpocock/skills/engineering/implement-spec/SKILL.md) | como orquestrar: [implementação](references/implementacao.md) |
| 6. Fechamento | [fechamento](references/fechamento.md) | os tickets do fim: conferir, publicar, entregar |

## Dois modos

A primeira coisa é saber o que a pessoa quer:

- **Protótipo:** ver o produto antes de decidir construir (uma aula, uma ideia, uma demonstração). Em cerca de 15 minutos sai um protótipo navegável com todas as telas, e a skill para e pergunta: parar ali, fazer o protótipo funcional (login, banco e telas funcionando, publicado como teste, de 2 a 3,5 horas) ou seguir para o sistema completo. Tudo na [referência do protótipo](references/prototipo.md).
- **Produção:** o sistema completo e verificado, no ar. É o resto desta página, cerca de 5 a 7 horas.

Se o pedido diz ("um protótipo", "uma demo", "só quero ver as telas"; ou "o sistema completo", "pronto para usar"), isso é a resposta. Senão, pergunte com `AskUserQuestion` antes de tudo, com Protótipo como recomendado quando houver dúvida: ele é barato e leva à produção sem retrabalho. Registre o modo em `docs/decisoes.md`.

**Modo aprendizado:** uma chave à parte, que vale nos dois modos: a skill para na entrada de cada etapa grande para explicar o que vai fazer e por quê, e narra o resto sem parar. Liga pelo pedido ("modo aprendizado", "me explica cada etapa"), por uma segunda pergunta na mesma chamada do modo (desligado como recomendado) ou no meio do caminho. Ligado, leia a [referência do aprendizado](references/aprendizado.md) antes de seguir; desligado, ela não é lida.

## Regras que valem em todo o fluxo

**Vale o Matt.** Use as cópias em `references/mattpocock/`, nunca as homônimas da ferramenta `Skill` (divergem); quando uma skill mandar chamar outra (`tdd`, `code-review`, `domain-modeling`), leia a cópia. Quando a v9 e uma skill do Matt conflitam, vale a do Matt; a única exceção é o ticket 02 de design (abaixo). O que a v9 precisa a mais vai no pedido de despacho dos subagentes ou em `docs/decisoes.md`.

**Spec e ticket falam a língua do produto, não a do código.** O Matt proíbe caminhos e trechos de código ali porque o ticket dura mais que o código: o arquivo muda de nome, a coluna muda, e o ticket passa a mentir. Quem implementa acha os arquivos sozinho, e o que ele precisa de caminho (as skills, a worktree, as portas) você passa no pedido de despacho. Então, no texto da spec e do ticket:
- **pode:** o serviço e a skill (`cloudflare:wrangler`, `tdd`), os termos do glossário, os nomes que aparecem na tela, as rotas como o usuário as vê (`/app/funil`) e as marcas `J2 · H10`;
- **não pode:** caminho ou nome de arquivo do projeto, porta, comando, nem identificador de código (coluna, variável, chave de configuração, evento, opção de biblioteca). Descreva pelo papel: "as regras do projeto" em vez do nome do arquivo, "o vendedor dono do contato" em vez do nome da coluna, "a sessão gravada dos testes" em vez da opção do Playwright, "o número próprio do limite de pedidos" em vez da chave de configuração. Se uma skill perguntar se outra está instalada, a resposta é sim, menos a `triage` (o setup pula os rótulos de triagem).

**O template manda no que ele decidiu.** Todo sistema parte de `https://github.com/thaleslaray/tanstack-cloudflare-template`: TanStack Start num Cloudflare Worker, com D1, Better Auth, R2, Tailwind e shadcn. Stack, hospedagem, banco e login já estão decididos; o que o produto precisar a mais é decidido na [arquitetura](references/arquitetura.md). Se o usuário não quiser Cloudflare, diga logo que a v9 não serve e pare. Aparência e rotas de exemplo não são decisão: o ticket 01 as adapta. As regras do template valem o tempo todo: `AGENTS.md`, `src/CLAUDE.md` e as skills em `.claude/skills/` (`setup`, `tela`, `google-oauth`, `deploy`); quem não tem a ferramenta `Skill` lê o `SKILL.md` e segue à mão.

**O "sim" do dono.** Publicar, qualquer comando `--remote`, segredos e apagar dados reais ou os arquivos que o `AGENTS.md` lista (o `.wrangler/state` da pasta principal, `.dev.vars`, `.prod.vars`) pedem o "sim" na hora, mesmo com o alcance "tudo". Quem recebe o "sim" e roda esses comandos é a sessão principal ([publicação](references/publicacao.md)); subagente nunca publica. Dados `[QA]` e a worktree descartável de ticket ficam de fora ([implementação](references/implementacao.md)).

**A delegação vale como confirmação.** Toda confirmação que uma skill do Matt pede (o entendimento comum do grilling, o rascunho do setup, os seams, o breakdown, o aceite das telas, as passadas opcionais) vale como dada se `docs/decisoes.md` registra que o dono delegou ("aceite tudo por mim"): siga na opção recomendada e registre. Sem delegação e com usuário, pare e pergunte. Sem usuário, assuma a recomendada, marcada como suposição, e siga. Um pedido explícito do dono vence a delegação: se ele disse "quero ver o desenho antes" ou "pare depois de X", pare ali e espere, mesmo com "aceite tudo". A delegação cobre confirmações de processo, não regra de negócio nova: lacuna da spec que muda o que o produto faz vira pergunta ao dono na hora ([implementação](references/implementacao.md)). A exceção é o dono ter delegado também as decisões de produto, com palavras dele ("decida tudo por mim", "não dependa de mim"): aí a lacuna é decidida pela opção recomendada, marcada "(delegada)" em `docs/decisoes.md`, e listada na entrega para ele rever.

**Confira antes de perguntar.** O que um comando de leitura responde não se pergunta ao dono, e causa de bug só se afirma depois de reproduzir ([publicação](references/publicacao.md)).

**Concluído um passo, comece o próximo no mesmo turno**, sem pedir confirmação, até o alcance autorizado.

## Antes de começar: tempo e custo

Avise o usuário. Medido em 17/11/2026: o CRM com cara de WhatsApp levou 6h58 da spec à `main` pronta, com cerca de 7,4 milhões de tokens de subagentes, mais 7,8 milhões da `security-audit` no perfil padrão. O que mais pesou, e que esta versão corta: a `security-audit` (agora no perfil rápido), a conferência de experiência do validador em fila no fim (agora espalhada pelas rodadas parciais) e o coordenador do validador refeito a cada rodada (agora retomado). O design inteiro custa cerca de 1,5 milhão de tokens e 80 minutos. A prova seguinte, na 0.28, levou 7h18 da spec à `main`; a meta de 5 a 7 horas volta a valer com a F6 pulada por padrão (25 minutos a menos) e as rodadas do validador mais baratas. O protótipo funcional mediu 3h29 e 1,19 milhão de tokens (o ticket 01 é o maior custo: 2h09 dessas).

## 1. Setup

Confira o plugin oficial da Cloudflare, que é pré-requisito: a [arquitetura](references/arquitetura.md) diz como conferir a versão contra a tabela de skills e como instalar; se faltar, pare e mostre como instalar. Confira também a `cloudflare-atlas` em `~/.claude/skills/cloudflare-atlas` (clone ou `pull --ff-only` do GitHub, sem mexer se tiver mudança local, e o commit em `docs/decisoes.md`: regra na [arquitetura](references/arquitetura.md)). Numa pasta vazia: `git clone --depth 1 <template> .`, apague a `.git` dele, `git init -b main`, siga a skill `setup` do template, faça o commit "Setup: template" e derrube o `npm run dev` que ele subiu. Esse é o **commit do setup**: registre o hash dele em `docs/decisoes.md`, porque é o ponto zero que os outros arquivos citam. Se a pasta já tem `.git` e o protótipo (protótipo funcional, subida para produção), o clone em `.` falha: clone numa pasta temporária, apague a `.git` dele, copie por cima sem apagar o que a pasta já tem (`docs/`, `.scratch/`, o protótipo), junte o bloco de regras do Matt do `CLAUDE.md` da pasta ao `CLAUDE.md` do template (nunca sobrescreva um pelo outro) e faça o commit "Setup: template" na `main` que já existe. O setup sobe o `npm run dev` numa porta da faixa da prova ou do projeto, nunca na 3000 que o template fixa: outra prova pode estar nela. Se não houver `docs/agents/issue-tracker.md`, rode o setup do Matt; sem usuário ou com delegação, com estes defaults: tracker local markdown, domain docs single-context, o bloco de skills no `CLAUDE.md`, sem os rótulos de triagem; a linha `Status:` usa os valores da [implementação](references/implementacao.md). GitHub ou GitLab só com autorização explícita. Repo já configurado não refaz o setup.

Ainda no setup, uma chamada de `AskUserQuestion` com duas perguntas, registradas em `docs/decisoes.md` (se já estiverem lá, não pergunte de novo):

> O planejamento e o design rodam no modelo desta sessão. O resto da implementação é feito por subagentes. Qual modelo eles usam?
> - Sonnet (Recomendado): mais barato; foi o usado nos testes da skill
> - Opus: mais caro
> - Fable: mais caro

> Até onde vou sem parar?
> - Tudo, até o sistema no ar (a publicação ainda pede seu "sim")
> - Até a branch de integração, sem publicar
> - Só o planejamento (spec, mockup e tickets, sem código)

Sem usuário: Sonnet e "até a branch de integração", como suposição. Se o pedido já responde a uma das duas ("só o planejamento", "pode ir até o fim"), isso é a resposta, registrada como dada pelo dono, e ela não é perguntada. O design e as revisões do design usam sempre o modelo da sessão; para outro, o usuário troca com `/model` antes de começar.

## 2. Grilling

Pergunte o que muda escopo, dados ou comportamento e o pedido não responde; decisão que muda o que aparece na tela é sempre pergunta. Não pergunte o que o template decidiu (stack, hospedagem, banco, a parte técnica do login), nem qual serviço usar. O login é o do template; não sugira Google, senha ou duas etapas se o pedido não disser ([autenticação](references/autenticacao.md)).

Pergunte sempre:
- **O cadastro:** aberto ou só para e-mails liberados, dizendo o risco no plano gratuito ([autenticação](references/autenticacao.md), "Acesso"). Deixar para a revisão de segurança custou três rodadas de correção numa prova. Com cadastro restrito, a tela responde igual para quem está e para quem não está na lista, para não revelar quem tem acesso.
- **O que revela necessidade além do template**, em termos do produto: tempo real, e-mail, tarefa agendada, IA, integração, arquivos ([arquitetura](references/arquitetura.md)); e o plano, com o provedor de e-mail que ele implica.
- **As integrações:** todo serviço de fora que o pedido ou uma resposta citar (WhatsApp, pagamento, outra API) para o grilling ali: a versão que o dono usa, quem configura a credencial e onde, e a **skill de documentação** do serviço criada dentro do projeto, com o texto oficial raspado inteiro, antes da spec ([integrações](references/integracoes.md)). Sem ela a spec não começa: uma integração escrita de resumo passou em 415 testes e foi publicada com uma rota que não existia.
- **A direção visual:** a referência do pedido ("com a cara do WhatsApp") é a direção; confirme-a. Sem referência, proponha uma ([direção visual](references/prototipo-design.md)).

Produto com entidades, regras e relações (contato, conversa, etapa, quem vê o quê): aplique o [domain-modeling](references/mattpocock/skills/engineering/domain-modeling/SKILL.md) durante o grilling. A rodada de perguntas vai inteira na última mensagem do turno, no formato da skill `perguntas-simples` quando ela estiver instalada (senão, o do grilling: pergunta numerada e resposta recomendada); texto escrito antes pode chegar cortado ao usuário. Sem usuário, rode as rodadas na ordem da árvore, cada uma com a resposta assumida; não se decide tudo de uma vez.

## 3. Spec

A spec segue o modelo da `to-spec`, com as histórias em pt-BR no formato "Como <papel>, quero <ação>, para <objetivo>". A v9 não cria seção de topo: acrescenta subseções. Nos outros arquivos, "seção X da spec" quer dizer a subseção.

Em "Implementation Decisions":
- **Arquitetura:** o que o template resolve, cada necessidade extra com o serviço, a alternativa descartada, a skill do plugin e os limites e custos ([arquitetura](references/arquitetura.md)).
- **Acesso:** quem entra e como (o cadastro), quem vê o quê, a jornada de acesso como critério de aceite ([autenticação](references/autenticacao.md)).
- **Dados sensíveis:** o que o produto guarda que precisa de cuidado ([segurança](references/seguranca.md)).
- **Direção visual:** estrutura peça por peça, dados de exemplo sempre fictícios (nunca o nome do dono, de alguém da conversa ou de pessoa real), pele com as cores de apoio, detalhes de assinatura, onde os dados aparecem, telas principais, dados de exemplo e o contrato de celular ([direção visual](references/prototipo-design.md)).

Em "Testing Decisions":
- **Jornadas:** as jornadas de ponta a ponta, as quatro operações de cada coisa guardada, os estados das telas, os tempos limite e onde cada história é provada ([jornadas](references/jornadas.md)).

**O mockup fecha a spec.** Aprovar o desenho é decisão de produto, não código: logo depois da spec, um subagente no modelo da sessão faz um HTML estático e navegável com todas as telas principais na pele do produto, em poucos minutos, e você o abre no navegador do usuário (detalhes na [direção visual](references/prototipo-design.md)). Se ele mudar a direção, mude a subseção "Direção visual" da spec e refaça o mockup; corrigir aqui custa minutos, no ticket 02, dezenas. Com delegação, siga. Junto com o HTML ele entrega o `DESIGN.md` da direção, o contrato que o ticket 02 recebe pronto e contra o qual o resultado é comparado. O HTML, o `DESIGN.md` e as capturas do mockup entram no commit do planejamento, na `main`. O alcance "só o planejamento" inclui o mockup.

## 4. Tickets

Peça à `to-tickets` fatias com o mínimo de bloqueio entre si (cada uma dependendo só da base e do design quando possível), para rodarem 2 ou 3 ao mesmo tempo; é o que o Matt já pede. Todo sistema começa por dois tickets:

- **01, a base** (modelo de execução): renomear o template, remover o que o produto não usa, trocar as tabelas de exemplo por uma migração nova (o histórico do template fica) preparar a sessão do Playwright e, se o cadastro é só para e-mails liberados, ligar esse modo, que o template já traz; com banco (o normal), mantém a região fixa do Worker perto dele, e sem banco tira a região e volta ao padrão. É o prefactoring que a `to-tickets` aceita.
- **02, o design** (modelo da sessão): traduz para o template o mockup aprovado no passo 3 e parte do `DESIGN.md` da direção, com a casca, as telas principais e dados de exemplo em memória, refinado no navegador, seguindo o [protocolo de celular](references/protocolo-mobile.md) e as [regras de acabamento](references/acabamento-visual.md), com capturas sempre em 2x. É a única exceção da v9 às fatias verticais (decisão do dono em 16/11/2026): mostrar o desenho inteiro antes de construir mantém as telas coerentes. Depois dele, sem merge e dentro do próprio ticket 02 (não são tickets à parte), duas revisões em paralelo (`better-interface` e `break-ui`) e uma correção por um implementador novo; só então as capturas vão ao usuário e o 02 é mesclado. Os tickets seguintes ligam dados reais nessas telas, sem redesenhá-las. Checklists na [direção visual](references/prototipo-design.md).

Com alcance além do planejamento, acrescente logo depois da `to-tickets` a lista fixa do [catálogo de tickets do fim](references/fechamento.md) e as rodadas parciais do validador. Não são fatias do produto, e por isso a `to-tickets` não os gera.

## 5 e 6. Implementação e fechamento

Daqui em diante é tudo ticket do mesmo tracker, pego pela mesma fronteira (`Blocked by`, `Status`, `Tipo`): os do produto, as rodadas do validador, as revisões, a correção única, as conferências, a segurança, a publicação e a entrega. Você orquestra; como despachar, quantos ao mesmo tempo, como mesclar e como provar estão na [implementação](references/implementacao.md), e o que cada ticket do fim faz, no [fechamento](references/fechamento.md). Com alcance "até a branch de integração", pare antes da publicação (P1) e entregue no formato da entrega parcial.

## Retomada

Antes de tudo, confira que nenhum processo (`pgrep -f <pasta>`) nem subagente de outra sessão ainda trabalha nas worktrees: parar uma sessão não para os subagentes dela. Depois, retomar é ler a fronteira do tracker: o que está `done` não se refaz, e o próximo trabalho é o que está desbloqueado, inclusive nos tickets do fim. Ticket `claimed` sem agente vivo é conferido (worktree e commits) e volta a `ready-for-agent`, ou é mesclado se estava pronto. Trabalho sem commit numa worktree desse ticket fica guardado como referência: não se mescla (ninguém o provou) nem se apaga às cegas. Com delegação, o ticket é refeito do começo (a partir do mockup, no caso do 02) e a worktree antiga é descartada depois que o novo for mesclado; sem delegação, pergunte ao usuário se aproveita ou descarta. Num produto ainda sem tickets, descubra o passo pelo que existe (`docs/decisoes.md`, a spec).
