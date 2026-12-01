# Segurança

Segurança entra em dois momentos: **na construção**, para o código já nascer seguro, e **numa etapa própria no fim**, que audita o sistema pronto antes da entrega. A base é a OWASP: a ASVS 5.0 (a lista de verificação de segurança de aplicações web) e as skills do OWASP Secure Agent Playbook, mais o que o template já faz e a `security` do Better Auth.

## Precedência

O que o template decidiu de propósito, registrado no `AGENTS.md`, vence as skills e a ASVS. Exemplos da prova de 14/11/2026: sem CSP por causa dos scripts do TanStack, sessão no cookie por 60 segundos, limite de requisições que falha aberto, foto de perfil pública. Um achado que bate numa dessas decisões é registrado como "decisão do template", com a linha do `AGENTS.md`, e não é corrigido. Quem achar que a decisão está errada aponta; não muda sozinho.

## As skills

| Skill | Onde | Momento |
|---|---|---|
| [security-guidance](catalogo/owasp-guidance/security-guidance/SKILL.md) | OWASP Agent Skills Project | Construção |
| [api-security-review](catalogo/owasp-playbook/api-security-review/SKILL.md) | OWASP Secure Agent Playbook | Fim |
| [web-security-review](catalogo/owasp-playbook/web-security-review/SKILL.md) | OWASP Secure Agent Playbook | Fim |
| [sca-audit](catalogo/owasp-playbook/sca-audit/SKILL.md) | OWASP Secure Agent Playbook | Fim |
| [secrets-scan](catalogo/owasp-playbook/secrets-scan/SKILL.md) | OWASP Secure Agent Playbook | Fim |
| [security](catalogo/better-auth-security/security/SKILL.md) | Better Auth | Construção (login) e fim |
| Critérios da `security-review` | Claude Code (a ferramenta não carregou em 4 provas seguidas: aplicados à mão) | Fim |
| [security-audit](catalogo/cloudflare-security/security-audit/SKILL.md) | Cloudflare (`cloudflare/security-audit-skill`) | Fim, modo completo |

A `security-guidance` cita as referências da ASVS como `references/ASVS/V<capítulo>.md`. Nesta skill elas ficam em [catalogo/owasp-asvs/references/ASVS/](catalogo/owasp-asvs/references/ASVS/): leia dali.

Ficaram de fora, depois da prova: a `code-review-security` do playbook, que repetiu quase tudo da `web-security-review`; a `owasp-security` comunitária, mais rasa e fora da OWASP; e o modo leve (de orientação) da `security-audit`, que achou o mesmo que o playbook por mais custo.

## Na spec

A seção "Acesso" já diz quem vê o quê. A spec acrescenta uma linha de **dados sensíveis**: que dados pessoais ou sensíveis o produto guarda (num CRM, nome, telefone e anotações dos clientes) e onde. É o inventário que a ASVS pede (14.1.1) e que a prova mostrou faltar.

## Na construção

O ticket que toca entrada de dados, login, autorização, arquivos, API ou dado sensível manda o implementador ler a `security-guidance`: pelo índice dela, ele acha os capítulos da ASVS que o ticket toca, lê só esses e aplica o nível 1 como mínimo. Requisitos de nível 2 que se aplicam e não foram feitos ficam anotados no ticket. O que muda o login lê também a `security` do Better Auth, como manda a [autenticação](autenticacao.md). Ticket que não toca nada disso não lê.

A `security-guidance` diz o que cumprir, não como fazer nesta stack: o como vem do `AGENTS.md` e das skills do template e da Cloudflare.

## A etapa de segurança, no fim

São os tickets F4 (itens 1 a 4) e F5 (item 5) do [fechamento](fechamento.md), bloqueados só pela correção única, sobre o sistema integrado, sem alterar código. Quem roda a skill coordena, desde que possa criar subagentes, e os subagentes só leem: as revisões dos itens 1 a 4 rodam no modelo da sessão; os caçadores da auditoria (item 5), no modelo de execução de `docs/decisoes.md`. Tipos: as revisões de leitura (itens 1 a 4) usam o implementador (`planejar-v9:implementador`), porque só precisam ler código; os caçadores são os papéis que a `security-audit` define, despachados por quem coordena.

1. **Revisão de ataque,** com as skills do playbook: `api-security-review` e `web-security-review` sobre o código do produto (os passos de scanner externo e de gateway não se aplicam a um Worker: pule); `sca-audit` com `npm audit --json`, separando o que é alcançável em produção do que é só de desenvolvimento (nunca aplique uma "correção" que volta versão); `secrets-scan` no histórico do git e na pasta.
2. **Revisão das mudanças:** os critérios da `security-review` do Claude Code aplicados à mão sobre `git diff <commit do setup>..HEAD`, pelo implementador, só leitura. A ferramenta compara com `origin/HEAD`, que a v9 não cria (o repositório não tem remoto), e não carregou em 4 provas seguidas; por isso não se tenta. O commit do setup é o hash registrado em `docs/decisoes.md`.
3. **Lista conferida da ASVS:** pelo índice da `security-guidance`, os capítulos que o produto toca; nível 1 inteiro e nível 2 de autorização (V8) e proteção de dados (V14). Uma linha por requisito: cumpre, não cumpre, não se aplica ou não conferível pelo código, sempre com a prova (arquivo e linha). Requisito de plataforma (TLS, por exemplo) é "coberto pela Cloudflare", não falha.
4. **Login e isolamento:** a Security Checklist da `security`, por leitura. A prova de isolamento entre contas é a do ticket F2 do [fechamento](fechamento.md), reaproveitada, não refeita.
5. **Auditoria completa** com a `security-audit`, sempre (decisão do dono em 15/11/2026), **no perfil rápido** da própria skill, coordenada por quem roda a skill, com os caçadores no modelo de execução de `docs/decisoes.md`. O perfil padrão só se `docs/decisoes.md` o pede (modo completo com auditoria funda): na prova de 17/11/2026 ele deu 53 subagentes, cerca de 7,8 milhões de tokens e 54 minutos de caça, e ainda terminou parcial; o rápido, na prova de 14/11, custou cerca de 2,2 milhões e 12 minutos e já pega o que importa, porque o que a torna indispensável (abaixo) é a verificação independente de cada achado, que os dois perfis têm.
   - **Audite um instantâneo fixo:** antes de começar, exporte o commit de que a C1 saiu para uma pasta própria (`git worktree add --detach` ou `git archive`) e aponte a auditoria para ela. A integração continua andando durante a caça; sem instantâneo, os caçadores leem versões diferentes do mesmo arquivo e os achados não batem com nenhum commit. O commit auditado vai no relatório, para a F8 saber o que mudou depois.
   - **No macOS ela não executa o alvo:** não há o isolamento imposto pelo sistema operacional que ela exige, então nada é confirmado por execução e tudo o que dependeria disso fica "precisa de validação"; a reprodução pode ser feita depois com os testes do próprio app. Diga isso ao usuário ao avisar do custo, antes de começar, para "nenhum confirmado" não ser lido como "nada achado".
   - A saída vai para o padrão da própria skill, fora do projeto: `~/security-audit-skill/<nome-do-repo>/run-<N>`; a seção deste item no relatório consolidado resume o `REPORT.md` e aponta para ele. Unidade adiada por orçamento torna a auditoria "parcial" no relatório. Seus achados entram no mesmo relatório.

Por que sempre: na prova, foi a única que verifica cada achado com um segundo agente independente, e pegou um redirecionamento aberto no login que o playbook e o modo leve tinham dado como protegido.

**Relatório** consolidado em `.scratch/<feature>/seguranca.md`, com uma seção por revisão (F4: itens 1 a 4; F5: item 5; quem coordena cada ticket grava a sua). É o critério de aceite de F4 e F5: sem ele o ticket não fecha, e é nele que a retomada vê o que está aberto. Cada achado com a fonte (skill ou requisito), arquivo e linha, severidade (crítica, alta, média, baixa), se foi conferido no código ou é suspeita, e se é decisão do template. Falsos positivos descartados vão à parte, com o motivo.

**Depois:** crítico e alto viram um ticket de correção, bloqueado pelo ticket que os achou, numa rodada do implementador, com reteste do achado; a F8 espera esse ticket. Médio e baixo vão ao usuário, com a recomendação, para ele decidir. Achado que é do template (não do produto) é registrado como tal, para virar correção no próprio template.

Custo medido na prova, sobre um app ainda só com o código do template: cerca de 200 mil tokens e 3 minutos para a revisão de ataque; 220 mil e 4 minutos para a lista da ASVS; a auditoria completa no perfil rápido (10 subagentes em Sonnet), 288 mil tokens medidos no agente principal e cerca de 2,2 milhões segundo a conta dela somando os subagentes, em 12 minutos. O perfil padrão, no CRM pronto de 17/11/2026: 53 subagentes e cerca de 7,8 milhões.

## O que a prova achou no template

Em 14/11/2026, no Prosa (só o código do template), nada crítico ou alto. Achados que valem corrigir no próprio template: login que falha não fica registrado; "baixar meus dados" sem sessão recente; a rota nativa de atualizar perfil aceita nome sem limite e foto com qualquer URL; criar e apagar confiam no cache da sessão em cookie; e um redirecionamento aberto no `safeRedirect` (`/login?redirect=/.//outro-site.com` leva para fora depois de entrar; a correção é devolver `/app` quando o resultado começar com `//`). Relatórios em planejar-v9-workspace/iteration-9/crm/poc-seguranca.
