# Modo protótipo

Para ver o produto antes de decidir construí-lo: uma aula, uma ideia, uma demonstração. Termina num protótipo navegável em cerca de 15 minutos e para; daí a pessoa escolhe parar, fazer o protótipo funcional ou seguir para o sistema completo. Nada se perde: os três caminhos partem do mesmo planejamento.

## 1. Planejamento rápido (cerca de 15 minutos)

- **Setup do Matt já; o template, depois.** Numa pasta vazia: `git init -b main`, `docs/decisoes.md` e o setup do Matt, com os defaults do passo 1 da SKILL.md (tracker local markdown, o bloco de regras no `CLAUDE.md`), sem perguntar nada a mais. Vale o Matt: é o passo 1 de todo o método, custa poucos minutos e deixa a spec no lugar dos tickets, pronta se a pessoa continuar. Clonar o template, instalar e conferir o plugin da Cloudflare ficam para quando ela continuar: o protótipo navegável é só HTML.
- **Grilling de uma rodada só,** sem o `domain-modeling`: no máximo cinco perguntas, as que mudam o que aparece na tela (quem usa, o que guarda, as telas principais, a direção visual). Com delegação ou sem usuário, assuma a recomendada de cada uma e liste as suposições no fim, para a pessoa corrigir na pausa. As perguntas de produção (cadastro, plano, serviços extras) ficam para quando ela continuar.
- **Spec curta,** no modelo da `to-spec`, no lugar que o setup do Matt definiu (`.scratch/<feature>/spec.md`, como na produção): o problema, as histórias principais (as que as telas mostram), as telas e a subseção "Direção visual" (estrutura, pele, detalhes de assinatura, dados de exemplo fictícios). As outras subseções da v9 entram quando a pessoa continuar.
- **O protótipo navegável:** o mockup da [direção visual](prototipo-design.md), com todas as telas principais, os dados de exemplo e a casca levando de uma tela à outra, funcionando sem internet (fonte embutida ou do sistema, ícones em SVG no próprio HTML): é para abrir numa sala de aula. Commit na `main` com a spec. Medido em 17/11/2026: 12 minutos e cerca de 150 mil tokens.

## 2. A pausa

Abra o `index.html` do protótipo no navegador do usuário e pergunte com `AskUserQuestion`. Com o [modo aprendizado](aprendizado.md) ligado, a mesma pergunta explica o que cada saída constrói. Esta pausa é o propósito do modo: ela acontece mesmo com "aceite tudo", salvo se o pedido já disse até onde ir ("faz o protótipo e já deixa funcionando").

> Gostou do protótipo? Como seguimos?
> - Parar aqui: o protótipo fica salvo, e você pode retomar depois
> - Protótipo funcional (de 2 a 3,5 horas, cerca de 1,2 milhão de tokens): login, banco e as telas funcionando, publicado como teste
> - Sistema completo (cerca de 5 a 7 horas): o fluxo de produção inteiro, com design revisado, validador, segurança completa e publicação real

Se a pessoa pedir mudança no desenho, mude a "Direção visual" da spec, refaça o protótipo e pergunte de novo. Registre a escolha em `docs/decisoes.md`.

## 3. Protótipo funcional

O mesmo pipeline do Matt, encurtado no que só a produção precisa. Registre em `docs/decisoes.md` "modo protótipo funcional" e a lista do que foi pulado: é ela que permite subir para produção depois.

1. **Setup:** o passo 1 da SKILL.md: o plugin e o template, na variante de pasta que já tem o protótipo e a `.git`. O setup do Matt já rodou no protótipo e não se refaz: a cópia do template preserva `docs/` e `.scratch/`, e o bloco de regras do Matt no `CLAUDE.md` é juntado ao `CLAUDE.md` do template, nunca sobrescrito. Tudo sem as perguntas de produção: plano gratuito, e cadastro só para e-mails liberados (o risco de cota do plano gratuito vale também para um teste no ar). O template já traz esse modo: é ligá-lo, não escrevê-lo.
2. **Complete a spec** com as subseções que faltam, curtas: Arquitetura ("o template basta", salvo pedido em contrário; a atlas só se a spec citar limite ou número de serviço, sem número não se lê), Acesso, Dados sensíveis e Jornadas (só as principais). O `domain-modeling` entra aqui, curto: só os termos do glossário.
3. **Tickets:** um ticket de base e design juntos (renomear o template, ligar o cadastro restrito, trocar as tabelas de exemplo e traduzir o protótipo para o template: uma rodada de refino no navegador, desktop e 390 px, no claro; sem matriz de celular e sem as duas revisões), **no modelo de execução** (Sonnet), não no da sessão: o desenho já foi decidido e aprovado no protótipo, e traduzir é execução. Na prova de 17/11/2026, esse ticket em Opus levou 37 minutos e 491 mil tokens, um terço do modo inteiro. Depois, de duas a três fatias verticais com o mínimo de bloqueio, em paralelo. Cada fatia escreve o e2e marcado da jornada que fecha.
4. **Implementação** como na [implementação](implementacao.md): worktrees, no máximo 2 tickets com servidor (o e2e sobe dois servidores e conta como um ticket), merge leve. Medido em 17/11/2026 (0.28): 3h29 e 1,19 milhão de tokens até a `main`; o ticket 01 juntado levou 2h09 sozinho, e o resto, 1h15. Por isso a promessa é de 2 a 3,5 horas.
5. **No fim,** em vez do catálogo do fechamento: a R1 (code-review do Matt, como no [fechamento](fechamento.md)) e uma correção (C1), a suíte inteira (`check`, `typecheck`, `test`, `build`, e2e) e a revisão de segurança à mão (a [segurança](seguranca.md), item 2). Crítico ou alto se corrige antes de publicar. A C1 também tira os dados de exemplo antes da publicação de teste: nenhum outro ticket do funcional é dono disso.
6. **Publicação de teste** com o "sim" do usuário, pela [publicação](publicacao.md), num Worker com nome de teste. A entrega diz em letras claras: protótipo funcional, não produção, e o que foi pulado.
7. **Limpeza** das worktrees e das branches mescladas, como manda o `implement-spec`.

## 4. Subir para produção depois

A qualquer momento, a pessoa pode pedir o sistema completo. A skill retoma pela lista do que foi pulado em `docs/decisoes.md` e roda só isso: o template e o plugin, se ainda não entraram (passo 1 da SKILL.md, na pasta que já tem `.git`; o setup do Matt já está lá), as perguntas de produção do grilling (cadastro, plano, serviços extras), as duas revisões do design e a correção, o catálogo inteiro de tickets do fim (validador, revisões, segurança completa, conferências) e a publicação real. O que o protótipo já fez não se refaz.
