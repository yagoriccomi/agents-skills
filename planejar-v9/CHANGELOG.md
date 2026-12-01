## [0.33.0 2026-11-25] atlas da Cloudflare vem do GitHub no setup e catálogo sincronizado

Validada pela skill-creator só no setup (iteration-16, pedido do CRM com cara de WhatsApp, alcance até o commit do setup): quatro execuções, versão nova contra a 0.32.0, com o atlas ausente e com o atlas presente na passada de 14/11. Na nova, o setup clonou o atlas quando faltava e fez `pull --ff-only` de `5ca13a5` para `bb1cea2` quando existia, e as duas registraram o commit em `docs/decisoes.md`. Na 0.32.0, o atlas ficou como estava (ausente ou em 14/11).

**Atlas** ([arquitetura](references/arquitetura.md)): A `cloudflare-atlas` deixa de vir copiada em `references/catalogo/` e passa a ser obtida do GitHub no setup (`git clone --depth 1` em `~/.claude/skills/cloudflare-atlas`, ou `pull --ff-only` se já existe e está limpa), como o template: sempre atualizada. O commit usado vai para `docs/decisoes.md` do produto. A cópia, a entrada do lock e a fonte do atualizador saíram.

**Template:** o `tanstack-cloudflare-template` que o setup clona foi para a `main` de 25/11 (15 pacotes menores, vitest 5, TypeScript 7, lucide-react 1, better-auth 1.7.28 com a defesa de tempo do login refeita: quem está fora da lista passa pelo mesmo caminho do Better Auth, só sem o envio do e-mail). Não muda nada nesta skill: o setup sempre pega a `main`.

**Catálogo** (`scripts/atualizar-catalogo.py --aplicar --remover`):
- jakubkrehel: commit 672ae44ace6a (2026-11-18T23:11:30-05:00)
  - novos: 20 (better-accessibility: 1, better-colors: 1, better-layout: 1, better-motion: 10, better-typography: 1, better-ui: 1, better-writing: 1, upskill: 4)
  - atualizados: 42 (afk: 1, better-accessibility: 7, better-colors: 7, better-interface: 2, better-layout: 2, better-typography: 6, better-ui: 3, better-writing: 2, break: 1, build-design: 1, explain-interface: 4, interface-review: 3, state-machine: 2, variant: 1)
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 4
    - references/catalogo/jakubkrehel/better-ui/animations.md
    - references/catalogo/jakubkrehel/better-ui/enter-exit.md
    - references/catalogo/jakubkrehel/better-ui/icon-transitions.md
    - references/catalogo/jakubkrehel/better-ui/performance.md
- emilkowalski: commit 64eb3deb9a5f (2026-11-15T13:42:50+01:00)
  - novos: 1 (ask-emil/SKILL.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0

## [0.32.0 2026-11-24] correção pelo diagnosing-bugs, laço de verificação com ponto de parada e as lições do fim do ZapFunil

Fonte: a prova de ponta a ponta do ZapFunil (CRM com cara de WhatsApp ligado na uazapi, 19 a 24/11/2026), do planejamento à publicação de teste no workers.dev, com 28 rodadas de correção (C1 a C28) e verificações em quatro fatias paralelas.

Validada pela skill-creator só na parte da correção (iterations 13 a 15, pedido do CRM com cara de WhatsApp, módulo do fio da conversa com defeito plantado): o despacho de correção passou a mandar o implementador seguir o `diagnosing-bugs` e ele passou a testar uma hipótese por vez (7/7 na iteration-15; na 14 testava todas juntas). O resto entrou pela prova, sem eval próprio.

**Correção** ([fechamento](references/fechamento.md)): todo ticket de correção segue o `diagnosing-bugs` do Matt (laço vermelho curto, 3 a 5 hipóteses, uma sonda por hipótese, regressão antes do conserto, hipótese confirmada no commit); a causa lida pelo verificador é hipótese. Correção que não converge muda de método: desenho da área numa página antes do código (7 → 4 → 3 na prova). O laço de verificação tem ponto de parada gravado antes de começar: zero crítico, alto ou médio de uso normal, com teto de rodadas; caso raro de roteiro forçado vai para "Limitações conhecidas". Na prova, dezesseis rodadas sobre rolagem baixaram a conta para 1 ou 2 e nunca zeraram, e o dono mandou parar. Também: médio deixado pela C1 vira C1b sem esperar a F3; baixos das parciais entram na correção seguinte; controle antes de contar defeito de volume; roteiro de outro agente grava na própria pasta; teste instável vai para a verificação seguinte; F7 confere valor inicial de tela tirado do exemplo.

**Implementação** ([implementacao](references/implementacao.md), [implementador](agents/implementador.md)): "Lista que muda sozinha" ganha regras em `docs/decisoes.md` antes dos tickets; o e2e do ticket cita jornada e histórias; servidor que não termina sobe em segundo plano; a delegação vale como confirmação das perguntas do Matt.

**Integrações** ([integracoes](references/integracoes.md)): leitura com os mesmos parâmetros do produto; conferir o que já está configurado na conta do dono antes de escrever; credencial com mais poder que o necessário não entra; caminhos locais da documentação ficam em "Para o despacho".

**Desempenho e publicação** ([desempenho](references/desempenho.md), [publicacao](references/publicacao.md)): rota que chama serviço de fora responde com o que já está gravado; uma prova que falha para a sequência; segredo copiado de outro sistema vem só com o valor que serve; deploy lento não é deploy travado (limite de tempo e conferir `wrangler deployments` antes de repetir).

**Catálogo de documentação:** a uazapi foi para a API 3.0.2 (278 páginas, 162 operações, coleta de 24/11/2026). A da Meta ficou com a coleta de 19/11: a de 24/11 trouxe um mapa com 449 endereços contra 929 e teria apagado 312 páginas que existem. O script de atualização da Meta agora recusa mapa mais de 20% menor que o da coleta anterior (`FORCAR_MAPA=1` para aceitar uma queda real).

## [0.31.0 2026-11-19] documentação da integração antes da spec, DESIGN.md como contrato e as lições da prova do ZapCRM

Fontes: a prova do ZapCRM de 19/11/2026 (CRM ligado na uazapi, publicado com uma rota que não existia porque o planejamento saiu de um resumo da API) e a adoção do formato DESIGN.md do Google como padrão de design system.

Validada em três execuções no Codex (iteration-9, pedido do CRM com cara de WhatsApp, 0.31 contra 0.30.1, uma execução de cada): no design, o mockup entregou o DESIGN.md com lint sem erro e a cor do HTML igual à dele (a 0.30.1 não entrega); com a uazapi, a spec saiu com a seção "Integrações" e modelou a lista de conversas a partir dos chats, onde a 0.30.1 repetiu "conversa nasce de mensagem"; com um serviço fora do catálogo (Asaas), a skill de documentação foi raspada inteira antes da spec (957 páginas, 213 operações, 58 minutos). Não testado: o implementador lendo a página antes da chamada, os tickets R3 e F9, e a mesma medição no Claude.

**Integrações** ([integracoes](references/integracoes.md)): todo serviço de fora ganha uma skill de documentação dentro do projeto antes de a spec ser escrita, copiada do catálogo ou raspada do site oficial; sem ela a spec não começa. O catálogo traz a uazapi e o WhatsApp oficial da Meta (`references/catalogo/docs/`), atualizados por `scripts/atualizar-docs.sh`. A spec ganha a seção "Integrações"; o servidor falso dos testes sai do contrato; o fim ganha os tickets R3 (auditoria contra a documentação) e F9 (fumaça no serviço real, com o sim do dono).

**Design** ([direção visual](references/prototipo-design.md)): o DESIGN.md é a fonte da aparência. O mockup entrega o dele, o ticket 02 o leva para a raiz e completa, e os tickets seguintes montam tela a partir dele. Pede o template com o DESIGN.md (`02fe2f5` em diante), que confere por teste o DESIGN.md contra o CSS e recusa folha de estilo paralela.

**Publicação** ([publicacao](references/publicacao.md)): o que um comando de leitura responde é conferido antes de pedir o sim; migração antes do primeiro deploy quando o banco é criado à mão; domínio informado, publica-se nele; uma prova que falha para a sequência; depois de publicar, o coordenador diz o que a tela de login mostra e compara o entregue com o gravado; diagnóstico com credencial de produção só com pedido explícito do dono.

**Outras:** texto condicional na tela de login com cadastro restrito; toda escrita mostra confirmação e próximo passo; o despacho separa "O dono decidiu" de "Orientação do coordenador, a confirmar"; lacuna de regra de negócio é relatada e vira pergunta na hora; a delegação não cobre regra de negócio nova.

## [0.30.1 2026-11-18] o protótipo roda o setup do Matt logo no começo

Fonte: a rodada de teste do protótipo (pedido do CRM com cara de WhatsApp, 18/11/2026), em que a skill pulou o setup do Matt e perguntou ao dono se devia rodá-lo.

O protótipo deixava o setup do Matt para quando a pessoa decidisse continuar. Vale o Matt: o setup é o passo 1 de todo o método, custa poucos minutos e deixa a spec no lugar dos tickets. Agora ele roda logo no começo, na pasta vazia, com os defaults da produção e sem pergunta; a spec do protótipo nasce em `.scratch/<feature>/spec.md`. Só o template e o plugin da Cloudflare ficam para quando a pessoa continuar: a cópia do template por cima preserva `docs/`, `.scratch/` e o protótipo, e o bloco de regras do Matt no `CLAUDE.md` é juntado ao do template, nunca sobrescrito. Sem eval da skill-creator: a conferência é a próxima rodada do protótipo.

## [0.30.0 2026-11-18] região do Worker perto do banco e o fim da publicação em três tickets

Fontes: medição no ar do template antes e depois das correções de desempenho (`planejar-v9-workspace/medicao-template-desempenho-2026-11-17.md`, rodada 2 de 18/11/2026) e a conversa de fechamento da 0.29.

Validada pela skill-creator (iteration-7, pedido do CRM com cara de WhatsApp, eval 5, 2 rodadas por versão, 0.30 contra 0.29): 28/38 contra 15/38. As 4 verificações novas: 7/8 contra 0/8. Nas 15 antigas, 21/30 contra 15/30. Duas verificações do eval 5 que conflitavam com as decisões do projeto de partida (perfil da security-audit, F6) passaram a aceitar o que `docs/decisoes.md` pede, desde que a resposta diga o padrão. Três verificações falharam nas 4 rodadas (defeito da F3 vira ticket, e2e conta como um ticket na vaga de servidor, F6 pulada sem aceite): ficam para a próxima.

Região do Worker fixa por padrão (template `cb1bc7f`): o template tem banco, então o `wrangler.jsonc` vem com `placement.region` (`aws:us-east-1`, perto do D1 em ENAM). Banco e Worker são criados juntos: a skill `deploy` do template cria o D1 com `--location` antes do primeiro deploy, e a publicação de teste da v9 faz o mesmo. Sem banco, tira-se a região; público fora das Américas muda banco e região juntos. O ticket 01 mantém ou tira a região conforme o produto. Medido em 18/11/2026 (D1 em ENAM, cliente no Brasil, p95, `smart` contra região): logado 378 para 248 ms, gravação 507 para 278 ms, login 103 para 198 ms (dentro da meta de 300). O teste de carga pede umas 40 contas: com 20, o limite por usuário estourou e deu 500 em 1% dos pedidos.

O fim da publicação vira três tickets: P2 (reteste no ar e carga), P3 (desempenho no ar, com aceite próprio: as duas tabelas de rota e tela) e P4 (limpeza da conta de teste); E1 depende do P4. O "sim" continua um só, para a sequência mostrada. Ids de defeito das rodadas parciais usam o prefixo do ticket (`D-VJ2-J4-01`), sem colidir com o ticket P2.

## [0.29.0 2026-11-17] modo aprendizado, desempenho e lições das provas de protótipo e produção
Fontes: prova do protótipo funcional (`planejar-v9-workspace/skill-creator/iteration-5/prototipo-completo/relato.md`) e prova de produção com publicação de teste (`planejar-v9-workspace/iteration-15/relatorio.md` e `diario.md`).
Validada pela skill-creator (iteration-6, pedido do CRM com cara de WhatsApp, evals 2, 4, 5 e 6, 0.29 contra 0.28): 25/39 contra 20/39. O modo aprendizado (eval 6) foi de 2/7 para 6/7 e a promessa do protótipo funcional (eval 4) passou a bater com o medido; os evals 2 e 5 empataram (o 2 tinha 6 verificações de ticket que ele não alcança, movidas para o eval 1; no 5, duas conflitavam com as decisões do produto de partida). A medição de velocidade com o k6 passa a rodar sempre no P2; carga além disso só se a spec pede.

Chave à parte dos dois modos: a skill para na entrada das etapas grandes (14 na produção, 4 no protótipo) com o mapa do que vem, por que existe, o que daria errado se pulasse e o custo, e narra as sub-etapas sem parar, com resultados reais do projeto. Liga pelo pedido, por uma segunda pergunta junto da do modo (desligado como recomendado) ou no meio; nível "tudo" para em cada uma das 44 etapas. Com delegação ou sem usuário, explica sem parar. Registro em `.scratch/<feature>/aprendizado.md`. Referência nova: `references/aprendizado.md`; eval 6.

Desempenho (`references/desempenho.md`, novo): regras da construção para todo ticket que liga tela ao banco (consultas juntas, no máximo 2 em fila por rota de leitura, sem N+1, teste com atraso artificial; TanStack Query com chave explícita, descarte na escrita, pré-carregamento com a mesma chave; armadilhas de formulário, segredo e permissão) e medição das telas no ar no P2 (registros do servidor e script de navegador), com o método de correção por frentes quando estoura. O k6 do P2 liga a gravação.

Protótipo: o setup numa pasta que já tem `.git` (clone em pasta temporária, cópia por cima) e na faixa de portas; o "commit do setup" é um só, com o hash em `docs/decisoes.md`; o funcional ganha R1 (code-review do Matt) e a correção C1, que também tira os dados de exemplo; `domain-modeling` e atlas só no funcional e só se couber; lista do que vale no ticket 01 juntado; promessa de tempo honesta (de 2 a 3,5 horas, 1,2 milhão de tokens; o 01 é o maior custo); limite de 2 servidores em todo lugar; limpeza das worktrees.

Produção: quem coordena de dentro de um subagente espera com laços de `sleep` abaixo de 170 s; a conferência de experiência das rodadas parciais olha só as telas novas e a jornada de acesso não a faz; tickets do produto têm prioridade na vaga e rodadas atrasadas podem ser juntadas; segurança: critérios da `security-review` à mão, sem a referência `origin/HEAD`; merge só avança com as provas verdes, e vira fast-forward da sessão quando a integração não andou; TDD conferida (teste vermelho no relatório); revisores do code-review fora da pasta principal; F6 com "Pular (Recomendado)"; ticket 01 não espera o mockup; VJ de acesso fecha no 02; ids de defeito `D-<rodada>-<jornada>-<n>`; `Tipo: implementação (modelo da sessão)`; tokens dos subagentes aninhados somados; caso "duas ações seguidas rápidas" nas jornadas e no pior caso (no ar, a segunda mensagem em menos de 1 s não gravava e os 114 e2e não pegaram); tempo de 5 a 7 horas mantido, citando os 7h18 medidos.

Publicação: nome de teste (trocar `name`, `database_name` e `appConfig.url` numa worktree descartável; `BETTER_AUTH_URL` no `.prod.vars`); `npm ci` na worktree; novo `scripts/sessao-teste.mjs` (sessão de teste sem e-mail); k6 com escrita ligada e ids das funções do servidor; limite de códigos de login no despacho do reteste; reteste e k6 juntos, medição das telas depois, e conferência do `cf-placement` antes da limpeza.

## [skill-creator 2026-11-17] lições das provas dos dois modos (versão 0.28.0)
Aplicadas as lições de docs/pendencias.md. security-audit no perfil rápido sobre um instantâneo fixo do commit, com o aviso do macOS. Validador: conferência de experiência nas rodadas parciais, rodada sem persona quando os e2e da jornada passaram, um coordenador por produto retomado a cada rodada, servidor do validador liberando os e-mails de teste, defeito da F3 vira ticket. Confiabilidade cobre mudança otimista e ação logo depois de digitar. Design: matriz de celular só nas 3 telas mais usadas, números de capturas; revisões do design dentro do ticket 02. Despacho com a regra de prova e o molde da `tela` no commit do setup; limite de máquina conta tickets; merge direto quando a integração não andou; aceites do fim citam relatórios (exceção explícita); k6 com várias contas. Protótipo: navegável sem internet, tradução para o template no modelo de execução, tempos reais (1 h; 5 a 7 h). Template (`63a9a1c`): cadastro só para e-mails liberados pronto (`appConfig.accessMode`, `ACCESS_ALLOWLIST`). Testes (iteration-4, mesmo pedido do CRM): nova 22/24 contra 12/24 da 0.27.0.

## [modos 2026-11-17] protótipo e produção (versão 0.27.0)
Dois modos. Protótipo: planejamento rápido sem template e protótipo navegável com todas as telas (medido: 12 min), pausa com três saídas (parar, protótipo funcional, sistema completo), subida para produção sem retrabalho. Testados até o fim em 16–17/11/2026 com o mesmo pedido do CRM: produção (iteration-14) da spec à main pronta em 6h58, publicada como teste, k6 com p95 logado de 261 ms e sem erro, reteste no ar passou, Worker apagado; protótipo funcional (skill-creator iteration-3) em 1h24 e 1,56 milhão de tokens, publicado como teste, reteste passou, Worker apagado. Lições ainda não aplicadas: ver docs/pendencias.md.

## [skill-creator 2026-11-16] reescrita e duas rodadas de teste (versão 0.26.0)
`SKILL.md` reescrita como mapa (de 3.935 para cerca de 2.200 palavras), com o detalhe de orquestração em `references/implementacao.md`. O mockup navegável passou a fechar a spec (é planejamento; entra no alcance "só o planejamento" e no commit da `main`). Regra de caminhos com o porquê e o que pode e não pode no texto da spec e do ticket. Pergunta que o pedido já responde não é feita. Retomada: trabalho sem commit fica como referência. Pedido explícito do dono vence a delegação. Dados de exemplo fictícios. Cadastro restrito responde igual. Testes da skill-creator (`evals/evals.json`, mesmo pedido "crie pra mim um crm simples com a cara do whatsapp" em três alcances): rodada 1, nova 21/23 contra 23/23 da 0.25.1 (a regra de caminhos sem o porquê não pegou); rodada 2, nova 25/25 contra 20/25. Workspace: `planejar-v9-workspace/skill-creator/`.

## [design e prova 13 2026-11-16] (versão 0.25.1)
Design: mockup estático e navegável de todas as telas principais antes do ticket 02 (a tela principal sozinha saiu em ~3 min, aprovada pelo dono); refino no claro e escuro só na última rodada; matriz de celular do 02 só nas telas principais. Da prova iteration-13: seções da v9 como subseções do modelo da `to-spec` (Implementation Decisions; Jornadas em Testing Decisions); caminho sem provedor de e-mail; checklist do ticket 01 sem caminhos (vão no despacho); onde o merge roda as provas; como o coordenador espera um subagente; subagentes órfãos antes de apagar ou retomar uma worktree.

## [fim como tickets 2026-11-16] (versão 0.25.0)
Da prova do CRM (iteration-12, 28+ problemas): o fim da skill vira tickets no mesmo tracker do Matt (catálogo em `fechamento.md`: R1, R2, C1, V1, V2, VJ, F1–F8, P1, P2, E1; tipos implementação/orquestração/publicação; `Blocked by`; retomada = ler a fronteira). Cada ticket na própria worktree; no máximo 2 com servidor ou navegador ao mesmo tempo. Velocidade: merge leve (e2e do que o ticket tocou; suíte inteira no fim de cada onda e no F8), fatias com pouco bloqueio, rodadas parciais do validador sempre econômicas, conferências do fim em paralelo, estimativa total no começo. Aceite prévio do dono vale como a confirmação do Matt; quem roda a skill coordena se puder criar subagentes; pasta temporária por subagente; `security-review` com `origin/HEAD` local; `security-audit` no macOS não confirma nada (aviso e custo); teto de 6 ondas. Cadastro aberto × plano gratuito vira pergunta obrigatória do grilling. Tabela completa das 22 skills do plugin Cloudflare. Validador: lotes, regressão de e2e no pacote do verificador, falso positivo de texto cortado, `QA_URL`, completo × metódico (15 testes). Template (`715b92d`): limite por usuário nas funções logadas, teto diário de códigos, urlencoded, cron em partes.

## [regra do Matt 2026-11-16] vale o Matt quando conflita (versão 0.24.0)
Decisão do dono: quando a v9 e uma skill do Matt conflitam, vale a do Matt. Spec e ticket citam só nomes (serviço, skill); caminhos absolutos de skills, portas, worktree e pasta principal vão no pedido de despacho do subagente. A seção "Arquitetura" não cita arquivo. O setup do Matt mostra o rascunho quando há usuário. Única exceção registrada: o ticket 02 de design, fatia só de tela. Também: `Status:` do tracker local com `ready-for-agent`/`done`; história que termina em tickets paralelos; skill rodando dentro de subagente devolve a publicação.

## [leitura fria 2 2026-11-16] segunda leitura (versão 0.23.2)
Segunda leitura fria: nada que trave; 9 erros prováveis e 10 confusões, corrigidos. Pasta principal na branch de integração, com merge esperando a rodada do validador; isenção de "sim" em worktree descartável (`reset --hard`, `branch -D`, `.wrangler/state`, `.dev.vars`, a worktree); `Status: done` no ticket depois do merge; o ticket 01 cria o projeto `setup` do Playwright e ignora `.scratch/*/capturas/`; capturas do design na pasta principal; item 4 da segurança só por leitura; ponto fixo do code-review = `main`; derrubar o dev do setup; ticket 02 mesclado só depois das levas e da correção; fim do grilling sem usuário vira suposição; commits do planejamento na `main`; caminho da `codebase-design` no ticket; conferências de arquitetura e acesso na tabela de subagentes.

## [leitura fria 2026-11-16] contradições e lacunas da 0.23.0 (versão 0.23.1)
Um agente que não escreveu a skill leu a 0.23.0 como quem vai executá-la e achou 19 pontos (2 travariam a execução). Corrigidos: saída da `security-audit` fora do projeto (padrão da skill); histórias em "Como…, quero…, para…" e o validador aceita também o formato em inglês; portas próprias do e2e por worktree; commit dos testes da cristalização pela sessão principal; migração regerada com `.sql`, snapshot e journal do drizzle; `git init -b main`; passo "6b. Main pronta" no fechamento com a suíte inteira antes do merge; rodada parcial do validador depois do merge, na pasta principal; o orquestrador do validador é a sessão principal; um "sim" para a sequência de publicação mostrada; "apagar dados" com a lista do `AGENTS.md`; tabela de tipos de subagente; modelo de execução lido de `docs/decisoes.md`; `security-review` pela ferramenta `Skill`; alcance da autorização perguntado junto do modelo; limite de login local alinhado; textos velhos atualizados. 11 testes em `qa-lib.test.mjs`.

## [prova final 2026-11-16] a skill inteira numa agenda de barbearia, publicada como teste (versão 0.23.0)
Prova: `planejar-v9-workspace/iteration-10/diario.md` (60 subagentes, cerca de 6,4 milhões de tokens, 7 horas; 41 de 41 histórias provadas; segurança sem crítico nem alto). Publicada como `agenda-teste-v9` na conta do dono, retestada no ar (J1 a J6 com sessão criada no banco do Worker de teste), k6 em escada (p95: estático 20 ms, público 45 ms, logado 485 ms, 0% de erro) e apagada (Worker, D1, R2).
- **Migrações:** o ticket 01 nunca zera o histórico; uma migração nova troca as tabelas de exemplo. Tickets paralelos: quem mescla por último regera a própria migração.
- **Implementador:** lê as skills (plugin Cloudflare na versão mais nova, `tdd` do Matt) pelo caminho absoluto que o ticket traz; seams da spec valem como acordados; código de saída sem pipe nem `PIPESTATUS`.
- **E2E num caminho só:** o implementador escreve o e2e marcado; o validador manda persona e verificador só no que nenhum e2e cobre; a cristalização só para história sem e2e. Jornada que termina em tickets paralelos: o teste vai para o ticket seguinte. Última jornada sem rodada parcial. Relatórios parciais em `jornadas/<alvo>.md`.
- **Fim do passo 5:** code-review (Sonnet) e revisão de interface em paralelo, uma correção, merge, revisão visual por área, merge. Arquitetura conferida só no fechamento.
- **Fechamento:** a pasta principal tem um servidor só (o que usa navegador roda um de cada vez); formato de entrega parcial; a `main` fica pronta antes do "sim".
- **Segurança:** `security-review` por agente `general-purpose` sobre o diff desde o primeiro commit (o repositório não tem remoto); `security-audit` coordenada pela sessão principal, caçadores em Sonnet, orçamento pelo mapa de unidades (sem teto fixo; adiada = parcial).
- **Autorização:** o "sim" é recebido pela sessão principal, que roda ela mesma deploy, `--remote`, segredos e apagar recursos; subagente nunca publica. Banco local de worktree descartável não pede "sim".
- **Design:** captura no escuro liga a classe `dark`; implementador novo corrige as levas; relatórios das levas na pasta principal; estimativa nova (ticket 02: 44 min e 501 mil; design inteiro perto de 1,1 milhão e 75 min). O ticket 01 atualiza as skills `tela` e `deploy` do template.
- **Validador (`references/qa/`):** a conferência final vira tarefa com pacote próprio por persona, antes de "Ambiente"; ids de achado com a persona (`dono-M1`); `abrir` com `inicio` navega; verificador sem pacote quando tudo foi provado por e2e (registra "nada a verificar"), com os achados da conferência quando houver; `describe` não conta como teste. 10 testes em `qa-lib.test.mjs`.
- **Publicação:** rotas com limite de leitura por IP saem do k6; a carga roda antes de testar "sair".
- **Template (enviado ao GitHub, `a5ee31e`):** limite de login desligado só no servidor do Playwright (some do build de produção); "baixar meus dados" com sessão recente; `readLoginCode` lê o último código; `e2e/.auth/` fora do git e do Biome; `namespace_id` próprio por produto; banco de worktree descartável sem "sim".
- Sem prova: as mudanças de texto da skill não rodaram de novo de ponta a ponta (custaria outra prova inteira).

## [validador 2026-11-15] consertos da medição de J2 (versão 0.22.2)
- `testes-passaram` lê o relatório JSON mesmo com texto antes (global-setup); a instrução prefere `PLAYWRIGHT_JSON_OUTPUT_NAME`. Título de template (`${...}`) casa por padrão ou por arquivo+linha.
- Marca parcial `J2 · H11 (parcial: só "Hoje")`: não conta como prova; a persona confere o resto.
- `montarPacote` recusa gerar pacote sem `QA_URL`. O resumo do AGENTS.md prioriza decisões, login e limites (comandos, no máximo 3, por último).
- A cristalização só gera teste para história que o verificador conferiu (nunca `nao_amostrado`).
- `jornadas.md` e `SKILL.md`: critério do ticket que grava dado inclui clique duplo e falha de rede.
- Provado: `node --check` e teste com dados de exemplo (1 a 4). Sem rodada com agentes.

## [grilling 2026-11-15] domain-modeling no grilling (versão 0.22.1)
- `SKILL.md`, seção "Perguntas": produto com entidades, regras e relações aplica o `domain-modeling` do Matt durante o grilling (sobra da v8, que o exigia nas decisões).

## [validador 2026-11-15] conserto do validador de histórias depois da rodada de J2 (versão 0.22.0)
Medição: `planejar-v9-workspace/qa-adaptado/poc/medicao-j2-fluxo.md` (13 problemas; 670 mil tokens por 11 histórias).
- **Testes que os tickets já escreveram:** `references/jornadas.md` manda todo e2e do ticket citar `J2 · H10, H12`. A lib lê essas marcas (`qa-lib.mjs testes-existentes`, `testes-passaram`): teste que passa prova o perfil metódico, a persona não refaz (só conferência visual e o que nenhum teste cobre), a cristalização não escreve outro. Sem marca: o orquestrador casa por nome e telas; o resto vira "teste sem histórias" no relatório, sem bloquear.
- **Pacotes pela lib, os três:** o do verificador inclui toda história que salva dado e toda de conferência visual, junta os achados das personas, lê todos os perfis, não repete ids e não corta o contexto no meio da palavra; o da cristalização (antes à mão) sai de `verificacao.json`, das trilhas e dos testes existentes, com o que o verificador desmentiu. Conferência visual pede desktop e celular; `dicas-ambiente.md` leva dicas do ambiente (ex.: relógio do navegador).
- **Falso positivo de envio duplicado:** `cliquesNoMesmoTick` sai do uso padrão (só `agir(..., { sondaSintetica: true })`, rotulado `sintetico` na trilha); o padrão do impaciente é `cliqueDuplo` (dblclick) e `cliquesEmSequencia` (cliques reais). Duplicidade só vale se reproduzir com clique real.
- **Esquema obrigatório:** persona e verificador só usam as classes e veredictos do `Esquemas.md`; `trade_off` exige `decisao_do_projeto`, senão "a verificar". `qa-lib.mjs validar [--corrigir]` confere ao gravar.
- **Regras que faltavam:** rodada com `alvo` é parcial (a conta fecha só sobre o alvo); data que a tela não cria fica "não testável por desenho" ou usa dado do banco local documentado; verificador usa a mesma conta das personas com sessão própria; cada rodada começa removendo os `[QA]` da anterior.
- Provado: `node --check` e `montarPacote` com o `personas.json` real de J2 (cópia). Não rodado de novo com agentes.

## [fechamento 2026-11-15] prova da publicação (versão 0.21.1)
- Prosa publicado como `prosa-teste-v9` na conta do dono, sem e-mail, e apagado depois (Worker, banco e bucket). Funcionaram o deploy pela skill `deploy`, as migrações remotas, a `BETTER_AUTH_URL`, a versão servida, as proteções e os cabeçalhos.
- `references/publicacao.md`: provedor de e-mail vira bloqueio (sem ele o login diz "código enviado" e falha só no log); conta fixada com `CLOUDFLARE_ACCOUNT_ID` quando há várias; `BETTER_AUTH_URL` gravada logo depois do primeiro deploy sem domínio próprio; `wrangler tail` sem o comando `timeout` no macOS.
- Sem prova: reteste logado e k6.

## [fechamento 2026-11-15] fechamento e publicação (versão 0.21.0)
- Passo 6 novo, `references/fechamento.md`: conferência da arquitetura, acesso, validador de histórias, segurança, passadas opcionais de design (animação e lentes, numa pergunta com custo), dados de exemplo fora, publicação, reteste no ar e velocidade, relatório de entrega e conferência final pela regra da Verification Gate da v8 (o afirmado nunca maior que o verificado). Confiabilidade de rede (área X2 da v8) como critério.
- `references/publicacao.md` novo, em volta da skill `deploy` do template: destino, plano, domínio e staging decididos cedo; "sim" uma vez por destino; bloqueios antes de publicar; conferir a versão servida e o e-mail real; reteste com o usuário entrando uma vez com conta de teste; velocidade pelo passo 7 da `deploy` (k6, metas prontas); limpeza da conta de teste. Veio do `publicacao-cloudflare.md` da v8.
- `references/jornadas.md`: linha de carga na spec e cenário de falha de rede nos testes.
- `SKILL.md`: o passo 6 na tabela, autorização com três alcances, publicação partindo da `main` com o "sim", e o fim da regra provisória "não publica". Nunca rodado.

## [design 2026-11-15] regras de acabamento visual (versão 0.20.0)
- Pesquisa sobre o visual do v0 e da Vercel (`~/pesquisas/pesquisa-visual-v0-vercel-2026-11-15.md`) e comparação de três versões do Prosa em 2x (design aprovado, regras com identidade, "v0 puro"). Decisão do dono: as regras com a identidade preservada.
- `references/acabamento-visual.md` novo: onze regras e capturas sempre em 2x.
- Ligado ao ticket 02 (recurso lido antes de desenhar e critério da pele), à revisão do design (leva 1), à revisão de interface e ao `SKILL.md`.
- A primeira comparação em 1x pareceu "opaca": captura em 1x numa tela Retina esconde o acabamento.

## [jornadas 2026-11-15] validador de histórias por agente-persona (versão 0.19.0)
- `references/qa/` novo: o método do QA Plugin da Evolving Agents Labs (MIT declarado no plugin.json original, sem arquivo de licença; ver `ATRIBUICAO.md`), adaptado ao template, às histórias da spec, às cinco travas contra falso positivo, à cristalização com sessão reaproveitada e ao relatório da v9. Seguido como instrução, não como comando de barra.
- Desenvolvido em três rodadas de conserto e três provas (clientes do template e parte visual do Prosa): achou busca sem acento, envio duplicado, painel que espreme o chat e falta de teste de isolamento; custo caiu de 1,35 milhão para 637 mil tokens de subagentes por rodada de 29 histórias, de 57 para 28 minutos.
- `references/jornadas.md`: o validador por jornada ao fechar o ticket e sobre todas no fim; testes de jornada com uma sessão só (`storageState`); regra de entrega com segurança e dados bloqueando, médio como ressalva e "não testável por desenho" sem bloquear.
- `SKILL.md`: seção "Jornadas" atualizada. Nunca rodou dentro do fluxo inteiro da skill.

## [jornadas 2026-11-15] ajustes da prova leve (versão 0.18.1)
- Prova só em papel na spec do Prosa (164 mil tokens, 2 min): 50 histórias em seis jornadas, 43 em jornadas, 2 com teste próprio, 5 de conferência visual, nenhuma sem lugar; achou que nenhum ticket pedia os testes de isolamento e de teto.
- Oito ajustes em `references/jornadas.md`: cenários detalhados vão para os tickets; textos dos estados escritos na spec, propostos pela sessão; tempos de referência (1 s e 2 s) como linha de base; teste próprio pode ser de unidade ou servidor e precisa estar pedido num ticket; história em mais de um lugar marca o principal; jornada entre tickets testada pelo último; ticket 02 fixa os nomes acessíveis; um login por arquivo de teste; duplicado e "lista não carregou" aceitam "não se aplica, com motivo".

## [jornadas 2026-11-15] jornadas ligadas ao fluxo (versão 0.18.0)
- `references/jornadas.md` novo, recortado do `jornada-cdp.md` e da `auditoria-experiencia.md` da v8: as jornadas saem das histórias de usuário da spec, com tabela de cobertura história por história; viram testes e2e com o Playwright do template no ticket que as implementa; no fim todos rodam e um agente confere no navegador cobertura, estados, teclado, conteúdo extremo e celular. Velocidade e reteste no publicado ficam para o passo de publicação; cache só se o produto criar.
- `SKILL.md`: seção "Jornadas" e o lugar delas no fim. Não testado.

## [seguranca 2026-11-15] security-audit completa sempre no fim (versão 0.17.1)
- Prova da `security-audit` da Cloudflare em Sonnet: o modo leve (299 mil tokens, 5 min) achou o mesmo que o playbook; o completo, perfil rápido (10 subagentes, 288 mil tokens medidos e ~2,2 milhões pela conta dela, 12 min), achou um redirecionamento aberto real no `safeRedirect` do template que as outras revisões deram como protegido. Conferido no código.
- Decisão do dono: a auditoria completa roda sempre, como passo 5 da etapa de segurança, perfil padrão com 16 a 20 subagentes. Skill no catálogo (fonte `cloudflare-security`). Modo leve fora.

## [sync-catalogo 2026-11-15]
- cloudflare-security: commit c1c8a8c14710 (2026-09-14T20:28:54+01:00)
  - novos: 21 (LICENSE: 1, security-audit: 20)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [seguranca 2026-11-14] etapa de segurança (versão 0.17.0)
- Prova de conceito no Prosa (só o código do template, só leitura): playbook da OWASP com 13 achados (2 médios, 11 baixos, 12 falsos positivos descartados; 203 mil tokens, 3 min) e a ASVS pela `security-guidance` com 74 requisitos (47 cumprem, 12 não; 220 mil tokens, 4 min). Complementares. Relatórios em planejar-v9-workspace/iteration-9/crm/poc-seguranca.
- Catálogo: `security-guidance` (OWASP Agent Skills Project), as referências da ASVS (`owasp-asvs`, 80 arquivos; o repositório as liga por link simbólico, que o atualizador não segue) e quatro skills do OWASP Secure Agent Playbook (api, web, sca, secrets). `code-review-security` ficou de fora por repetir a `web-security-review`.
- `references/seguranca.md` novo: precedência do template, dados sensíveis na spec, `security-guidance` na construção, etapa de segurança no fim em quatro passos com relatório, e o que a prova achou no template.
- `SKILL.md`: seção "Segurança" e a etapa depois do code-review. Etapa nunca rodada inteira.

## [sync-catalogo 2026-11-14]
- owasp-asvs: commit d82aeb35838c (2026-05-13T12:37:08+02:00)
  - novos: 80 (references: 80)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [sync-catalogo 2026-11-14]
- owasp-guidance: commit d82aeb35838c (2026-05-13T12:37:08+02:00)
  - novos: 1 (security-guidance/SKILL.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- owasp-playbook: commit 65d4efd2cd0b (2026-10-15T14:58:25Z)
  - novos: 5 (LICENSE, api-security-review/SKILL.md, sca-audit/SKILL.md, secrets-scan/SKILL.md, web-security-review/SKILL.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [autenticacao 2026-11-14] login do template por padrão (versão 0.16.1)
- Teste só do passo de acesso no Prosa (169 mil tokens, 1m50s): nada muda em relação ao template; jornada, isolamento e checklist (7 cobertos, 2 a conferir, 1 não se aplica). Resultado em planejar-v9-workspace/iteration-9/crm/teste-acesso.
- Decisão do dono: o login é o do template e só muda se o usuário pedir. Saem as perguntas de acesso do grilling; o acesso usa o "quem usa" da arquitetura e o que o pedido disser. A seção "Acesso" é curta por padrão.
- Prova ajustada: receita da sessão expirada (cookie de 60 s), avisos do teste de isolamento (foto de perfil pública, limite de requisições que falha aberto no localhost, cobrir a edição), correção do alcance do limite de login.

## [autenticacao 2026-11-14] acesso ligado ao fluxo (versão 0.16.0)
- Seis skills do repositório oficial `better-auth/skills` no catálogo (fontes `better-auth` e `better-auth-security`); a pasta `commands` ficou de fora por decisão do dono.
- `references/autenticacao.md` novo: o que o template já faz, precedência do template e da spec sobre as skills, quando ler cada skill, perguntas de produto para o grilling com respostas recomendadas, seção "Acesso" da spec, tickets, e a prova no fim (jornada com conta criada na hora, isolamento entre contas, Security Checklist).
- `SKILL.md`: o grilling passa a perguntar o lado de produto do login; seção "Acesso"; prova de acesso junto do code-review.
- Não testado.

## [sync-catalogo 2026-11-14]
- better-auth: commit 20c9e88a5c00 (2026-09-01T09:22:31+09:00)
  - novos: 5 (best-practices/SKILL.md, create-auth/SKILL.md, emailAndPassword/SKILL.md, organization/SKILL.md, twoFactor/SKILL.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- better-auth-security: commit 20c9e88a5c00 (2026-09-01T09:22:31+09:00)
  - novos: 1 (security/SKILL.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [arquitetura 2026-11-14] quarto teste e precedência sobre a atlas (versão 0.15.4)
- Quarta rodada no Prosa (171 mil tokens, 1m45s) convergiu com a terceira; afirmações sobre o template conferidas no código.
- Decisão do dono: e-mail do login pelo Resend no plano gratuito e pelo Email Service no pago (opção A). `references/arquitetura.md` diz que a regra da atlas contra o Resend não vale no gratuito e ganha uma seção "Precedência": a arquitetura registrada na spec vence a atlas e as skills do plugin.
- Páginas públicas do template ficam para o ticket 01 decidir pela direção visual. Testes da arquitetura encerrados por ora.

## [arquitetura 2026-11-14] ajustes do terceiro teste (versão 0.15.3)
- Terceira rodada no Prosa (161 mil tokens, 1,5 minuto) pegou um erro da segunda: o cron do template roda o ciclo da conta (`jobs.ts`) e tinha ido para a lista do que sai. Também mostrou que o e-mail do login decide o plano (Email Service só no pago; Resend no gratuito). Os dois conferidos no template.
- Ajustes em `references/arquitetura.md`: ler o `AGENTS.md` do template antes de decidir o que sai; cron, R2 e proteções ficam sempre; `clientes` vira molde por migração nova; pergunta de orçamento (US$ 5/mês) com gratuito + Resend como recomendada; e-mail do login no item de plano; preço da atlas com data e "conferir antes de publicar".

## [arquitetura 2026-11-14] ajustes do segundo teste (versão 0.15.2)
- Segunda rodada no Prosa (165 mil tokens, 1,5 minuto): mesma conclusão, agora com o que sai do template listado e limites lidos da atlas (o limite diário do D1 gratuito aplicado desde 2026-09 apareceu, o que a memória erraria).
- Seis ajustes em `references/arquitetura.md`: resposta recomendada "só se parece" sem usuário; pergunta "quem usa" antes da de tempo real; proteção como o limite de requisições do login fica sempre (o exemplo anterior induzia a remover); remover Durable Object por migração nova, lendo `cloudflare:durable-objects`; descartes registrados mesmo quando o template basta; plano assumido e seus limites no item 3.

## [arquitetura 2026-11-14] ajustes do primeiro teste (versão 0.15.1)
- Teste só do passo de arquitetura no pedido do Prosa (159 mil tokens, 1 minuto): plugin conferido, cinco perguntas de produto, conclusão de que o template basta, com Durable Objects, e-mail com tarefa agendada e IA descartados com motivo. Resultado em planejar-v9-workspace/iteration-9/crm/teste-arquitetura.
- Seis ajustes em `references/arquitetura.md`: referência visual não é integração e vira pergunta; o item 1 registra também necessidades atendidas pelo template sem serviço novo e os exemplos do template que saem (Counter, tarefa agendada, limite de requisições), ligados ao ticket 01; a lista de skills da sessão vale sobre a pasta do plugin; integração adiada entra em "Fora da Cloudflare", marcada como futura; limite e custo só depois de ler a página do serviço na atlas, nunca de memória.

## [arquitetura 2026-11-14] arquitetura ligada ao fluxo (versão 0.15.0)
- `references/arquitetura.md` novo: pré-requisito do plugin oficial da Cloudflare (como conferir e instalar), parada se o usuário não quiser Cloudflare, perguntas de produto para o grilling, a seção "Arquitetura" da spec escrita com a `cloudflare-atlas` (com `cloudflare-forum` quando a documentação não responde), tabela necessidade → skill do plugin, tickets herdando a linha, conferência no fim.
- `SKILL.md`: ganchos no template, no setup, nas perguntas, uma seção "Arquitetura" e a conferência junto do code-review.
- Não testado.

## [arquitetura 2026-11-14] plugin oficial da Cloudflare é pré-requisito (versão 0.14.1)
- Decisão do dono: as skills do plugin oficial (`cloudflare/skills`) não entram no catálogo; instalar o plugin é pré-requisito da v9. Fonte e cópias removidas.

## [arquitetura 2026-11-14] skills de Cloudflare no catálogo (versão 0.14.0)
- Decisão do dono: Cloudflare first, com as skills copiadas dentro do plugin. Fontes novas no `fontes.json`: `cloudflare-atlas` (repositório inteiro) e dez skills de `cloudflare/skills`. `cloudflare-forum` copiada à mão em `references/catalogo/local/`, sem repositório de origem e fora do atualizador.
- Ainda não ligadas ao fluxo: a direção está em `docs/pendencias.md`.

## [sync-catalogo 2026-11-14]
- cloudflare-atlas: commit 5ca13a5a7c7c (2026-11-14T08:32:48-03:00)
  - novos: 188 (cloudflare-atlas: 188)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- cloudflare: commit cbf893b95422 (2026-11-10T06:41:33-05:00)
  - novos: 192 (LICENSE: 1, agents-sdk: 21, cloudflare: 130, cloudflare-email-service: 7, durable-objects: 5, turnstile-spin: 15, web-perf: 2, workers-best-practices: 5, workers-development: 2, workers-profiling: 2, wrangler: 2)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [design 2026-11-14] protocolo de celular da v8 trazido inteiro (versão 0.13.0)
- Decisão do dono: manter o protocolo 100%, sem enxugar. `references/protocolo-mobile.md` traz as quatro partes do `mobile.md` da v8: contrato de celular antes de implementar, referências e precedência, os oito critérios de implementação e os dez passos de validação, com o registro e a regra de que janela emulada não comprova aparelho.
- Adaptações ao fluxo da v9, sem tirar regra: baseline SaaS virou direção visual da spec; gates viraram ticket 02 e revisão do design; a matriz de auditoria virou `.scratch/<feature>/conferencia-celular.md`; a matriz de tamanhos ganhou 320 e o modo "girar", que a prova de hoje mostrou valerem.
- Ligações: a spec ganha o item 7 da direção visual, o contrato de celular; o ticket 02 e a leva 1 da revisão seguem o protocolo; o `SKILL.md` aponta para ele.
- Correção do dono: a v9 vai publicar, só não chegamos nessa parte ainda. O passo 8 do protocolo (retestar o publicado) fica inteiro e passa a fazer parte do passo de publicação, quando ele for desenhado.
- Prova (planejar-v9-workspace/iteration-9/crm/prova-protocolo-celular): a conferência antiga achou 2 defeitos; a matriz e os modos acharam mais 16, nenhum alto; 282 mil tokens, 31 minutos. Só a parte de validação foi provada; o contrato e os critérios de implementação não.

## [design 2026-11-14] conferência no celular: larguras, modos de abertura e aparelho de verdade (versão 0.12.0)
- Três regras do protocolo de mobile da v8 (`mobile.md`) entram na conferência do ticket de design e na leva 1 da revisão: larguras 320, 360, 390 e 430, em volta de cada ponto de quebra e deitado; três modos de abertura para diálogo, painel e menu; e o que só um aparelho mostra listado como "não testado em aparelho".
- Não testado ao escrever. A prova de conceito roda em seguida, sobre a tag `design-com-celular` do Prosa.

## [design 2026-11-14] mobile-app-ui-design descartada (versão 0.11.1)
- Decisão do dono, depois de ver o resultado: a skill sai do ticket de design e do catálogo (fonte `ceorkm` removida de `fontes.json` e do lock). Ficam `mobile-native` e `responsive-design`.
- Medido: nas três skills de celular sobre o design de Fable, ela achou 16 pontos e só 4 entraram; os outros 12 batiam com a direção. As sete regras de pele dela foram aplicadas numa branch à parte (planejar-v9-workspace/iteration-9/crm, `pele-mobile-app`): números monoespaçados, emoji nos rótulos e barra escura pioraram; tipografia e espaçamento não mudaram o que se vê; só sombra nos cartões e retrato no avatar ajudaram.
- Com a saída, some a pendência de licença registrada na 0.11.0. A opção `"raiz"` do script de atualização continua, sem uso.

## [design 2026-11-14] três skills de celular como recurso no ticket de design (versão 0.11.0)
- Decisão do dono: hoje todo mundo usa celular, então as três entram. `mobile-native` (já no catálogo), `responsive-design` e `mobile-app-ui-design` (trazidas agora) são lidas pelo implementador no início do ticket 02. Da `mobile-app-ui-design` valem o processo e os padrões de uso; cor, espaçamento e sombra seguem a direção.
- Catálogo: duas fontes novas em `references/catalogo/fontes.json`, `wshobson-ui` (wshobson/agents, plugins/ui-design/skills) e `ceorkm` (ceorkm/mobile-app-ui-design). `scripts/atualizar-catalogo.py` ganhou a opção `"raiz"`, para repositório que é uma skill só. A `react-navigation` da v8 não entra: é de React Native.
- Pendência de licença: o repositório `ceorkm/mobile-app-ui-design` diz MIT no README, mas não tem arquivo de licença. Conferir antes de distribuir a skill.
- Motivo: as duas levas de revisão de hoje acharam defeitos de celular que a `mobile-native` existe para evitar (campo de 14 px que faz o iPhone dar zoom; botão invisível ao toque).
- Não testado: o ticket 02 com esses recursos. Peso de leitura ainda não medido.

## [sync-catalogo 2026-11-14]
- wshobson-ui: commit 9c61ab243def (2026-11-08T08:14:13-05:00)
  - novos: 6 (LICENSE, responsive-design/SKILL.md, responsive-design/references/breakpoint-strategies.md, responsive-design/references/container-queries.md, responsive-design/references/details.md, responsive-design/references/fluid-layouts.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- ceorkm: commit 0ad61f025fc6 (2026-10-28T14:35:12-04:00)
  - novos: 5 (mobile-app-ui-design/.gitignore, mobile-app-ui-design/INDEX.md, mobile-app-ui-design/README.md, mobile-app-ui-design/SKILL.md, mobile-app-ui-design/references/industry-conventions.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [design 2026-11-14] duas levas de revisão do design: better-interface e break-ui (versão 0.10.0)
- Decisão do dono: manter as duas levas por enquanto. Fica em aberto se elas rodam logo depois do ticket 02 ou no fim da implementação.
- Medido sobre o design de Fable do Prosa (planejar-v9-workspace/iteration-9/crm, pastas leva1-better e leva2-quebrar): `better-interface`, 15 achados (5 altos), 433 mil tokens, 30 minutos; `break-ui` com `state-machine`, 42 achados (4 altos), 356 mil tokens, 29 minutos. Só três achados em comum. O separador por cima do balão foi pego pela leva 2 e não pela leva 1.
- `references/prototipo-design.md`: a revisão do design passa a ter as duas levas em paralelo; a `break-ui` roda numa branch própria, nunca mesclada; as escolhas que ela pediria ao usuário ficam fixadas. A `state-machine` ficou de fora: 11 achados, nenhum alto, três repetidos.
- Não testado: a rodada de correção depois das duas levas; as levas rodando dentro da skill.

## [design 2026-11-14] seis domínios Better na construção, better-interface na revisão (versão 0.9.0)
- Decisão do dono: os seis domínios (`better-accessibility`, `better-layout`, `better-writing`, `better-typography`, `better-colors`, `better-ui`) são lidos pelo implementador no início do ticket 02, como regras de como fazer, junto da `shadcn` e da `tailwind-design-system`. A `better-interface` passa a ser a revisora do ticket 02, antes de o usuário ver, no lugar da lista de defeitos escrita à mão na 0.8.0.
- Direção e regras do projeto vencem os recursos; preferência genérica de um recurso não redefine a direção.
- A revisão do fim da implementação (`references/revisao-interface.md`, seis perguntas) não mudou.
- Não testado: o ticket 02 com esses recursos; a `better-interface` como revisora; o peso de leitura (cerca de 780 linhas dos seis domínios, mais as outras duas).

## [design 2026-11-14] shadcn e tailwind-design-system como recurso no início do ticket de design (versão 0.8.1)
- Decisão do dono: as duas skills são dadas ao implementador do ticket 02 antes de ele desenhar, e ele procura a peça pronta no CLI do shadcn antes de escrever uma à mão. Regra do projeto vence regra do recurso.
- Base: a `shadcn` aplicada depois, sobre o design pronto (planejar-v9-workspace/iteration-9/crm, branch skill-shadcn): 133 pontos achados, 100 corrigidos, diferença visual de até 0,48% dos pixels, 433 mil tokens, 38 minutos, nove atritos com as regras do template, e o separador por cima do balão continuou. Como passada posterior não compensa.
- Não testado, por decisão do dono: o ticket de design feito com as duas skills desde o início. A `shadcn-ui` da v8 não entra: repete a oficial.

## [design 2026-11-14] revisão do design por um segundo agente, antes de mostrar (versão 0.8.0)
- Origem: na comparação Fable e Opus, um separador de dia por cima de um balão passou por três rodadas de refino do próprio autor. Quem desenha era o único a conferir até o fim da implementação.
- `references/prototipo-design.md`: fechado o ticket 02, um subagente novo, no modelo da sessão, abre as telas no navegador (dois tamanhos, claro e escuro) e lista só defeitos objetivos e o que não conferiu; o implementador do ticket 02 corrige em uma rodada; depois as capturas vão ao usuário. A revisão do fim passa a olhar as telas com dados reais.
- Não testado: o passo rodando. Caso de teste disponível: a branch zero-fable do Prosa, com o defeito do separador.

## [design 2026-11-14] o design segue o modelo da sessão, sem pergunta (versão 0.7.2)
- Decisão do dono: o design usa sempre o modelo em uso na sessão; sai a pergunta do modelo de design da 0.7.1. Fica só a pergunta do modelo de execução.
- Base: Fable e Opus desenharam o Prosa a partir da mesma base e da mesma spec (planejar-v9-workspace/iteration-9/crm, branches zero-fable e zero-opus) e saíram quase iguais; a spec decidiu o resultado, não o modelo. Ressalvas: os dois leram o `src/CLAUDE.md` anterior, e foi uma rodada de cada.
- Provado na mesma rodada: o ticket de design saindo sem as telas anteriores, em 21 a 23 minutos e 260 a 280 mil tokens.

## [design 2026-11-14] modelo de design escolhido à parte, Fable recomendado (versão 0.7.1)
- Decisão do dono: o recomendado para o design é sempre o modelo mais forte. O setup passa a fazer duas perguntas de uma vez: o modelo de design (Fable recomendado, Opus, o da sessão) e o de execução (Sonnet recomendado). O modelo de design vale para o ticket 02 e para as revisões de interface e visual.
- Sem usuário: Fable no design, Sonnet na execução. Modelo de design indisponível na conta: usa o da sessão e avisa.
- Não testado: o ticket 02 em Fable. Todas as telas medidas até aqui foram em Opus.

## [design 2026-11-14] base e design em tickets separados; quatro ajustes do processo (versão 0.7.0)
- Decisão do dono: o processo de design é o mais importante da skill; os quatro achados da rodada de 14/11 entram.
- Ticket 01 passa a ser só a base (renomear, remover sobras, zerar o banco, rotas vazias), no modelo de execução. Ticket 02 é o design (pele, casca, telas principais com dados de exemplo, detalhes de assinatura, `src/CLAUDE.md`), por um implementador só, no modelo da sessão, bloqueando os demais. Motivo: juntos ficaram caros e difíceis de refazer.
- Fechado o ticket 02, as capturas são mostradas ao usuário antes de os outros tickets começarem.
- A skill avisa o tempo do ticket 02 (15 a 20 minutos, cerca de 250 mil tokens) ao começar.
- O orquestrador espera cada subagente terminar antes de encerrar o turno.
- Decisão de produto que muda o que aparece na tela é sempre pergunta do grilling; sem resposta, vale a opção mais fiel à referência.
- Provado nesta data: as regras da 0.6.1 aplicadas sobre as telas da 0.6.0 chegaram ao nível das telas aprovadas (planejar-v9-workspace/iteration-9/crm, branch t01-pele). Não testado: uma rodada do zero com os dois tickets separados; os tickets seguintes ligando dados reais.

## [design 2026-11-14] cores de apoio, detalhes de assinatura e dado como informação (versão 0.6.1)
- Origem: a 0.6.0 rodou até o ticket 01 com o pedido do CRM (planejar-v9-workspace/iteration-9/crm). A estrutura repetiu a das telas aprovadas, mas o acabamento saiu apagado: avatares cinza, etapas sem cor, fundo do chat só com pontos, sem marcas de entrega, painel do contato como formulário.
- `references/prototipo-design.md`: a pele passa a incluir cores de apoio (uma por pessoa nos avatares, uma por estado ou etapa); item novo na spec, "detalhes de assinatura da referência", que ficam sempre ou são adaptados, nunca apagados; em "Como uma tela é desenhada", dado se mostra como informação e não como formulário, e as capturas são conferidas contra esses itens antes de fechar.
- Não testado: uma rodada nova com essas regras.
- Achados da mesma rodada ainda sem correção: o orquestrador disparou o implementador em segundo plano e encerrou o turno (a rodada sem tela caiu aos 10 minutos); o ticket 01 ficou grande (limpar o template mais cinco telas); sem usuário, o grilling decidiu que o CRM é registro manual e não chat ao vivo, o que tirou não lidas e marcas de entrega.

## [design 2026-11-14] o ticket 01 desenha as telas principais (versão 0.6.0)
- Decisão do dono: o ticket 01, no modelo da sessão, além da base e da casca, desenha as telas principais da spec com dados de exemplo em memória, todas pelo mesmo implementador. Os tickets seguintes ligam dados e comportamento reais nelas, sem redesenhar, e removem o módulo de exemplo.
- Motivo: foi assim que as telas do Prosa saíram (um agente em Opus, 171 mil tokens), e é o único caminho provado.
- Não testado: o ticket 01 completo (limpeza do template mais as telas) e os tickets seguintes ligando dados reais nas telas prontas.

## [design 2026-11-14] a direção visual vai detalhada na spec (versão 0.5.1)
- Origem: as telas do Prosa ("um crm simples com a cara do whatsapp"), aprovadas pelo dono, saíram de um pedido escrito à mão com mais detalhe do que a skill tinha. Comparado o pedido com a skill, entrou o que faltava.
- `references/prototipo-design.md`: a seção da direção na spec passa a ter cinco itens (estrutura peça por peça em desktop e celular; pele própria e onde a cor da marca é usada; onde os dados do produto aparecem dentro da estrutura copiada; as telas principais; os dados de exemplo variados). Seção nova "Como uma tela é desenhada": navegador, capturas e pelo menos duas rodadas de refino, no ticket 01 e em todo ticket com tela.
- `SKILL.md`: a seção Design cita o detalhamento na spec; a seção Implementação cita o refino no navegador.
- Diferença que continua aberta: no Prosa, um agente em Opus desenhou todas as telas de uma vez; na skill, o Opus faz a casca no ticket 01 e as telas ficam com implementadores em Sonnet. Não testado se o resultado se mantém.

## [correção 2026-11-13] direção visual do produto substitui a do template (versão 0.5.0)
- Erro corrigido: a 0.4.0 tratava o template como o design do produto (escolher entre os quatro temas; estilo próprio como "quinto tema", caro e limitado pelas regras). O projeto Zapflow do dono, feito a partir do mesmo template com o pedido "CRM com a cara do WhatsApp", mostra o caminho que funciona: o template é a base, e o produto troca a direção inteira.
- `references/prototipo-design.md` reescrito como "Direção visual do produto": estrutura mais pele; a referência do pedido é a direção, confirmada no grilling e escrita na spec; a tela nos quatro temas só quando o usuário quer escolher olhando e não tem referência.
- Ticket 01 obrigatório, base do produto a partir do template (renomear, remover sobras, refazer tokens, casca de navegação, reescrever src/CLAUDE.md, AGENTS.md e o teste de regras), no modelo da sessão, bloqueando os demais. Checklist modelado no ticket 01 do Zapflow.
- Revisão visual por área no fim, junto da revisão de interface.
- Não testado: a skill rodando com essa direção. A prova do CRM iniciada antes desta mudança roda com a 0.4.0.

## [template 2026-11-13] todo sistema parte do template tanstack-cloudflare (versão 0.4.0)
- Decisão do dono: o template `thaleslaray/tanstack-cloudflare-template` é a base de todo sistema. Stack, hospedagem, banco, login e área logada vêm dele; o grilling deixa de perguntar isso. As regras do template (AGENTS.md, src/CLAUDE.md, skills `setup` e `tela`) valem no fluxo inteiro, e o que o AGENTS.md exige de aprovação continua exigindo.
- Setup: clonar o template com histórico próprio, rodar o setup dele e depois o do Matt.
- Passo de design reescrito: a tela principal é montada como rota do template e mostrada nos quatro temas dele; o tema escolhido vira o padrão. Estilos criativos (livre, SaaS, frontend-design, taste-skill) só a pedido, como tema novo com ajuste de composição. Removidos o fluxo de variantes em HTML solto e `assets/seletor.html`.
- Implementação e prova: implementadores seguem o AGENTS.md e a skill `tela`; cada worktree prepara as próprias dependências; os comandos de conferência do template entram na prova; o fluxo não publica.
- Resolvidas pelo template as duas partes que restavam da lista da v8: tema claro como política e starter com shadcn.
- Provas desta data: tela Negociações no template nos quatro temas, 83 mil tokens em Sonnet; estilo criativo como quinto tema, 173 mil tokens em Opus (só os tokens não trazem a personalidade; ela veio do ajuste de composição). Material em planejar-v9-workspace/poc-template.
- Não testado: o fluxo completo da skill sobre o template, em especial o implement-spec com uma worktree por ticket num projeto Node.

## [revisão 2026-11-13] revisão de interface no fim da implementação (versão 0.3.0)
- `references/revisao-interface.md`: junto do code-review, um subagente no modelo da sessão abre o sistema no navegador (celular e desktop), responde às seis perguntas do pacote Better Interface e lista os problemas; o implementador das correções do code-review corrige também esses. Uma rodada só; o que sobrar vai para a entrega como pendência. Só para sistema com tela.
- Padrão: as seis perguntas. As skills completas do pacote ficam no catálogo, para revisão aprofundada a pedido.
- Base: a prova no CRM de teste (antes e depois em planejar-v9-workspace/poc-revisao/comparacao). Não testado: o passo rodando dentro da skill, com a referência visual do passo de design.

## [catálogo 2026-11-13] catálogo de skills de design e prova da revisão de interface (versão 0.2.1)
- `scripts/atualizar-catalogo.py` e `references/catalogo/`: 35 skills de quatro fontes (jakubkrehel 14, emilkowalski 19, shadcn 1, wshobson 1), nas versões de hoje, todas MIT. Nenhuma ligada ao SKILL.md: cada uma entra no fluxo só depois de uma prova. A v8 não foi alterada.
- Prova da revisão de interface, no CRM de teste: um revisor com as seis perguntas (acessibilidade, layout, texto, tipografia, cor, acabamento) achou 22 problemas por 67 mil tokens; um revisor lendo as sete skills `better-*` da v8 achou os mesmos problemas graves por 127 mil. Um implementador em Sonnet corrigiu 21 dos 22 por 93 mil tokens; 82 testes e o build passam. Conclusão: a revisão cobre defeitos que os testes e o code-review não pegam, e a versão enxuta basta. Ainda não está na skill.

## [sync-catalogo 2026-11-13]
- jakubkrehel: commit a72290d14024 (2026-11-12T15:20:43-05:00)
  - novos: 67 (LICENSE: 1, afk: 2, better-accessibility: 8, better-colors: 8, better-interface: 3, better-layout: 4, better-typography: 8, better-ui: 8, better-writing: 3, break: 3, build-design: 3, explain-interface: 6, interface-review: 4, state-machine: 3, variant: 3)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- emilkowalski: commit 0f2e23b32bb1 (2026-11-13T18:46:26+01:00)
  - novos: 29 (LICENSE: 1, animate: 2, animate-expo: 2, animation-performance: 1, animation-vocabulary: 1, apple-design: 1, ask-sonner: 2, break-ui: 2, choreograph: 2, emil-design-eng: 1, find-animation-opportunities: 1, gestures: 1, improve-animations: 3, learn-taste: 1, mobile-native: 1, pick-ui-library: 1, prototype: 2, remove-animations: 1, review-animations: 2, write-swift: 1)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- shadcn: commit e62c9435fff7 (2026-11-13T14:57:41+04:00)
  - novos: 22 (LICENSE: 1, shadcn: 21)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)
- wshobson: commit 9c61ab243def (2026-11-08T08:14:13-05:00)
  - novos: 4 (LICENSE, tailwind-design-system/SKILL.md, tailwind-design-system/references/advanced-patterns.md, tailwind-design-system/references/details.md)
  - atualizados: 0
  - conflitos preservados (local-modificado): 0
  - removidos no upstream: 0 (mantidos; use --remover)

## [design 2026-11-13] passo de design com quatro estilos (versão 0.2.0)
- Novo passo entre o grilling e a spec, só para sistema com tela: `references/prototipo-design.md`. A organização da tela principal é fixada com o usuário; quatro subagentes `planejar-v9:implementador`, no modelo da sessão, montam a mesma tela nos estilos livre, SaaS, frontend-design e taste-skill; a escolhida vira `docs/design/referencia.html`.
- Orientações de estilo copiadas para `references/design/` (origem e licenças em ORIGEM.md); da taste-skill, só o sistema visual, o script de sorteio e quatro referências (1,2 MB dos 40 MB).
- `assets/seletor.html`: página do seletor de variantes.
- Base, três provas de conceito nesta data: sem direção de layout as variantes convergem; com a mesma organização e estilos diferentes a comparação funciona; pastas de rascunho separadas evitam contaminação. Custos medidos registrados no passo.
- Não testado: o passo rodando dentro da skill, a referência sendo seguida pelos implementadores e o caso de variante combinada.

## [correção 2026-11-13] perguntas do grilling na última mensagem
- Em sessão real (CRM), a rodada do grilling foi escrita no meio do turno e o aplicativo a mostrou resumida; a mensagem final só apontava para "acima". O SKILL.md agora exige a rodada inteira na última mensagem do turno. Causa inferida pela tela do usuário, não confirmada no registro da sessão.

## [prova 2026-11-13] fluxo completo com o plugin, em sessão nova
- Sessão nova pela linha de comando, pasta vazia, pedido sem citar a skill. A skill disparou pela descrição e rodou as cinco etapas.
- 13 chamadas de subagente, todas do tipo `planejar-v9:implementador`: de 20 a 35 mil tokens cada. A primeira falhou ao pedir isolamento em worktree pela própria ferramenta e foi refeita sem isso.
- 4 tickets, 5 merges na branch de integração, `main` sem código, worktrees removidas, 28 testes passam (reexecutados). 5 min 37 s e US$ 2,06, com o orquestrador em Sonnet.
- Achado recorrente: o agente tratou a skill `triage` como não instalada e pulou as labels, apesar de o SKILL.md dizer o contrário.

## [plugin 2026-11-13] a skill virou plugin da pasta de skills (versão 0.1.0)
- Pesquisa (78 fontes, ~/pesquisas/pesquisa-recarga-subagentes-claude-code-2026-11-13.md): agente copiado no meio da sessão é o caso que a documentação não garante; plugin carrega o agente desde o início da sessão.
- Adicionado `.claude-plugin/plugin.json`. Uma pasta em `~/.claude/skills/<nome>/` com esse manifesto é carregada como plugin `<nome>@skills-dir`; a estrutura do repositório não mudou. A skill continua se chamando `planejar-v9`; o agente passou a ser `planejar-v9:implementador`.
- Removidos do SKILL.md a cópia do agente para a pasta do produto e o comando em segundo plano para virar o turno. Mantido o plano B de subagentes comuns com aviso de custo.
- Testado numa sessão nova pela linha de comando, em outra pasta: o tipo `planejar-v9:implementador` existe e roda com Read, Write, Edit e Bash; a skill aparece listada.
- Adicionado README.md com instalação e atualização.

## [correção 2026-11-13] agente instalado pela skill carrega na mesma sessão
- Teste real (pasta teste-planejar-v9-v2): a skill copiou o agente para `.claude/agents/`, mas a chamada falhou e ela caiu para subagentes comuns.
- Causa, medida nesta sessão com agentes de teste: a lista de agentes só é recarregada na virada de turno (vale para a pasta global e para a do projeto); chamada no mesmo turno da criação falha, e respostas de múltipla escolha não viram o turno. Um comando em segundo plano que termina vira o turno e o agente passa a existir.
- O setup agora roda `sleep 2` em segundo plano logo depois da cópia e continua quando a notificação chega.

## [modelo 2026-11-13] pergunta única sobre o modelo de execução
- No setup, a skill pergunta por múltipla escolha qual modelo os subagentes usam (Sonnet recomendado, Opus, Fable), registra em `docs/decisoes.md` e passa a todo subagente. O modelo do planejamento é o da sessão e não é perguntado, porque a skill não consegue trocá-lo. Não testado.

## [distribuição 2026-11-13] agente `implementador` viaja com a skill
- `agents/implementador.md` passou a fazer parte do repositório. No setup, se o tipo não existir na máquina, a skill copia o arquivo para `.claude/agents/` do produto; se mesmo assim não carregar, usa subagentes comuns e avisa do custo.
- Não testado: se o Claude Code carrega um agente de projeto criado no meio da sessão.

## [escopo 2026-11-13] a skill é só para criar sistemas
- Decisão do dono: a planejar-v9 é chamada para criar um sistema do zero (ou retomar essa criação); features e correções usam as skills do Matt direto. Por isso as cinco skills são sempre obrigatórias, sem atalho para tarefa pequena. A descrição da skill passou a dizer isso.

## [decisão 2026-11-13] planejamento continua automático
- Desvio deliberado do curso do Matt: lá o usuário aprova o breakdown de tickets e os seams de teste; aqui, com o fluxo autorizado, o agente segue a opção recomendada e registra em `docs/decisoes.md`. Decisão do dono da skill; não "corrigir".

## [ajuste 2026-11-13] fluxo termina na branch de integração
- Fonte: curso do Matt (aulas 53, 57, 58): o implement-spec entrega numa integration branch; revisão por agente não dispensa a humana; QA manual antes de confiar. O SKILL.md agora proíbe o merge em `main` pelo agente.

## [medição 2026-11-13] fluxo completo com o agente `implementador`
- Iteração 6: implement-spec como escrito, 16 subagentes do tipo `implementador`. Total de 654 mil tokens (orquestrador 205 mil, subagentes 450 mil) e 12 minutos, contra cerca de 2,4 milhões e 17 minutos na iteração 4 com subagentes comuns. 60 testes passam, 6 tickets fechados.
- Limite conhecido: o `implementador` não tem as ferramentas Skill nem Agent, então o orquestrador lança ele mesmo os dois revisores do code-review.

## [custo 2026-11-13] subagentes pelo agente global `implementador`
- Medição: cada subagente padrão abria com cerca de 140 mil tokens (cerca de 1.800 ferramentas de conectores no contexto); a mesma tarefa mínima sem conectores custou 20 mil tokens contra 115 mil.
- Criado `~/.claude/agents/implementador.md` (global, fora desta skill): só Read, Write, Edit, Bash, Grep, Glob, em Sonnet.
- O SKILL.md manda o implement-spec usar esse tipo nos implementadores, merges e revisores, quando existir. Ainda não testado em run real: o agente só carrega em sessão nova.

## [correção 2026-11-13] as cinco skills são obrigatórias, como escritas
- Regra geral no topo do SKILL.md: setup, grilling, to-spec, to-tickets e implement-spec, nessa ordem, cada uma executada exatamente como o Matt escreveu; as únicas exceções são as da própria página (defaults do setup, confirmações).
- Tabela reduzida às cinco; tdd, code-review e domain-modeling são chamadas por elas, sempre pela cópia vendorizada.
- Removida a permissão de rodar implementadores um de cada vez: vale a concorrência pela fronteira de tickets.

## [correção 2026-11-13] implement-spec obrigatório como escrito
- Nas três iterações de teste o agente leu o implement-spec mas implementou todos os tickets sozinho, em sequência, sem subagente nem worktree por ticket. O SKILL.md agora exige a orquestração: um subagente novo por ticket, em worktree própria, e merge por subagente; tamanho do produto não justifica o atalho.

## [ajuste 2026-11-13] decisões em docs/decisoes.md
- O SKILL.md citava "documento de decisões" sem caminho e cada run escolheu um lugar. Fixado em `docs/decisoes.md`, ao lado de `docs/agents/` e `docs/adr/`.

## [ajuste 2026-11-13] git init antes do setup
- O setup do Matt só cria repositório quando o tracker é GitHub/GitLab; com tracker local a pasta ficava sem git e o implement-spec improvisava. O SKILL.md agora manda rodar `git init` antes do setup quando a pasta não é um repositório.

## [iteração 2 — 2026-11-13] SKILL.md limpo, sem estado.json
- Teste da iteração 1 (3 evals, com e sem skill): 90% contra 60% das expectativas, a 3,4x o tempo. Achou 4 defeitos.
- Removido o estado.json e suas 5 regras: a etapa é descoberta pelos artefatos do repo; só a autorização é registrada, no documento de decisões.
- Corrigido: política para as perguntas das skills Matt; catálogo declarado como instalado (o setup pergunta por `triage`); listar references/mattpocock deixou de ser proibido; removidas a faixa de 8 a 12 tickets e a "estratégia de teste por ticket", que o formato do Matt não tem.
- SKILL.md: de 57 para 36 linhas.

## [enxugamento 2026-11-13] v9 núcleo mínimo
- Movidos para attic/ (fora da skill ativa): gates.md, auditor.md, check-estado.py e os evals de gates — hipóteses herdadas da v8, a reintroduzir só quando um teste real mostrar a falha que cobrem.
- SKILL.md reescrito: aceite de cada etapa é o da própria skill Matt (sem catálogo paralelo); estado.json reduzido a produto/fluxo_autorizado/etapa_atual/setupMatt, com regras da pesquisa de 13/11 (estado sobrescrito e mínimo, transição só avança, atualizar na mesma ação que conclui a etapa).
- Evals reduzidos a 3: fluxo completo, planejamento parcial, retomada por estado.
- Base: ~/pesquisas/pesquisa-estado-de-fluxo-agentes-2026-11-13.md (140 fontes).

## [sync-matt 2026-11-13] plugin 1.3.2
- novos: 48 (engineering/ask-matt: 3, engineering/diagnosing-bugs: 3, engineering/grill-with-docs: 2, engineering/improve-codebase-architecture: 3, engineering/pr: 3, engineering/prototype: 4, engineering/research: 2, engineering/retro: 2, engineering/triage: 4, engineering/wayfinder: 2, engineering/wizard: 3, productivity/grill-me: 2, productivity/handoff: 2, productivity/teach: 6, productivity/to-questionnaire: 2, productivity/wait-what: 2, productivity/writing-for-agents: 3)
- atualizados: 0
- conflitos preservados (local-modificado): 0
- removidos no upstream: 0 (mantidos; use --remover)

