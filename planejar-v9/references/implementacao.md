# Implementação: como orquestrar

Os passos 5 e 6 da skill. No `implement-spec` e nos tickets do fim você orquestra e não implementa: um subagente novo por ticket, um subagente de merge por integração. Produto pequeno ou tickets que tocam os mesmos arquivos não autorizam implementar você mesmo: o orquestrador que implementa perde a visão da fronteira e mistura contexto de tickets diferentes.

## Antes do passo 5

A sessão principal commita na `main` o resultado do setup do Matt (`docs/agents`, o bloco no `CLAUDE.md`), `docs/decisoes.md`, a spec (`.scratch/<feature>/spec.md`) e os tickets (`.scratch/<feature>/issues/NN-<slug>.md`), e só então cria a branch de integração. Ao começar o passo 5, deixa a pasta principal nessa branch. O ticket 01 (base) não depende do mockup: pode começar antes de ele entrar na `main`, e o mockup é mesclado na integração depois. A pasta principal não sobe servidor: nela ficam merges sem servidor, commits de status e relatórios.

## O ticket: três campos do orquestrador

Todo trabalho, do ticket 01 à entrega, é um ticket do mesmo tracker (os do fim estão no [catálogo do fechamento](fechamento.md)). Além do que a `to-tickets` escreve, cada arquivo tem:

- `Blocked by:` os tickets que o bloqueiam. Ele está na fronteira quando todos estão `done`. O item `sim do usuário` só sai quando o usuário disser sim.
- `Status:` `ready-for-agent` ao criar; `claimed` quando o orquestrador o pega, gravado antes de qualquer trabalho; `done` ao mesclar (implementação) ou ao concluir (os outros). Quem grava é sempre o orquestrador, e faz commit na integração; o despacho diz ao implementador para não mexer nele. É este campo que permite retomar sem refazer.
- `Tipo:` `implementação` (um implementador novo numa worktree; vale também para os de só leitura; sem a linha, é este), `implementação (modelo da sessão)` (o mesmo, para os que usam o modelo da sessão e não o de execução, como o 02 e as revisões do design), `orquestração` (o próprio orquestrador faz, despachando os agentes do método, como o validador e a `security-audit`; nunca é despachado como um implementador) ou `publicação` (só a sessão principal, com o "sim" do usuário; ver a [publicação](publicacao.md)).

O critério de teste e2e de todo ticket diz que o teste cita a jornada e as histórias que prova (`J2 · H10, H12`), para o validador reconhecê-lo e não refazer o trabalho; o do ticket que grava dado inclui o clique duplo (um registro só) e a falha de rede no meio da gravação, nos dois sentidos: a tela não diz "salvo" sem salvar, nem "voltou" sem conferir. Com a resposta perdida, o servidor pode ter gravado; o app relê o registro e diz o que ficou (numa prova, o aviso dizia "A etapa voltou ao que era." com a etapa nova gravada). Se a releitura também falha, a tela diz que não conseguiu confirmar e relê quando a rede volta; nunca "Não deu" sem saber (numa prova, o conserto do primeiro caso passou e a bateria final achou o segundo: "Não deu para mudar a etapa" com a etapa nova gravada). Toda gravação do mesmo registro passa por um caminho só, com os quatro casos (confirmada, não chegou, resposta perdida, releitura falhando) testados na unidade. A falha de rede do e2e se prova de dois jeitos: rede bloqueada (`page.route` com `abort`) e navegador offline de verdade (`context.setOffline(true)`), porque a biblioteca de consultas pausa no segundo e a tela fica em "Carregando" sem fim; e com duas gravações seguidas no mesmo registro durante a falha, porque só o desfecho da última pode aparecer (numa prova, a verificação depois da correção achou os dois casos). Quando o e2e sobe dois servidores (desenvolvimento e preview), cada um usa o próprio estado local (`--persist-to` separado, migrado no `global-setup`): no mesmo D1 local os dois se travam (`SQLITE_BUSY`) e o e2e falha de vez em quando sem defeito no app (numa prova, 4 de 169 falhas assim, e a causa só apareceu na terceira rodada). O `to-tickets` não faz isso sozinho.

**Lista que muda sozinha.** Quando o produto tem lista longa que recebe dado novo enquanto a pessoa olha (conversas e mensagens de um chat, um feed, um funil que se move por aviso), as regras dela vão para `docs/decisoes.md` antes dos tickets dessa lista, uma linha cada: como o que chega se junta ao que já está na tela (nunca encolhe, nunca deixa buraco, a mensagem otimista fica até confirmar); quando a lista segura a posição de quem rolou e quando o item novo aparece no topo; para onde vai o foco depois de "Carregar mais"; e se a posição é guardada ao recarregar, por conta e com prazo. Todo caminho que escreve no cache dessa lista (abrir, aviso, envio, releitura, sincronizar) passa por uma porta só, testada na unidade. Os limites de volume que a verificação usa (mensagens chegando de uma vez, itens na lista) também ficam ali: o que passa deles é "não testado" no relatório, não defeito. Numa prova, nada disso foi decidido cedo, e rolagem, cache e foco levaram onze rodadas de correção depois da publicação.

O ticket também diz que os seams (pontos de teste) da spec valem como já acordados, para a `tdd` rodar sem perguntar.

## O pedido de despacho

O que a v9 precisa a mais e não é do produto vai no pedido de despacho, nunca no arquivo do ticket, porque o Matt proíbe caminhos ali (envelhecem). O despacho de um implementador traz:

- o ticket (por caminho) e a spec;
- os caminhos absolutos dos `SKILL.md` que ele precisa ler: o implementador não tem a ferramenta `Skill`. São a `tdd` e a `codebase-design` (que a `tdd` chama), nas cópias em `references/mattpocock/`; a skill do plugin Cloudflare de cada serviço, na versão mais nova do cache ([arquitetura](arquitetura.md)); os recursos do catálogo que o ticket usa; e a `security-guidance` (ASVS) quando o ticket toca entrada de dados, login, autorização, arquivos, API ou dado sensível ([segurança](seguranca.md)), junto com o caminho absoluto da pasta `catalogo/owasp-asvs/references/ASVS/`: a skill cita os capítulos como `references/ASVS/V<n>.md`, relativos a ela, e eles estão nessa outra pasta (numa prova, o implementador não os achou e aplicou a ASVS de memória);
- nos tickets que tocam um serviço de fora, o caminho da skill de documentação do projeto e das páginas das operações daquele ticket ([integrações](integracoes.md)); o servidor falso sai do contrato, nunca de um resumo;
- duas listas separadas, com estes títulos: **"O dono decidiu"** (só o que está em `docs/decisoes.md` ou na spec) e **"Orientação do coordenador, a confirmar"** (o resto). Numa prova, o relatório do implementador chamou de "decisão explícita do dono" uma instrução do coordenador;
- que lacuna na spec sobre regra de negócio (um caso que ela não trata, um recorte, um limite, um padrão) é relatada, não decidida: o implementador segue no que não depende dela e devolve a pergunta;
- a pasta da worktree e as portas: a do servidor de desenvolvimento, `E2E_PORT` e `E2E_PREVIEW_PORT`;
- uma pasta temporária própria (a do sistema é compartilhada entre agentes paralelos: ninguém lê nem grava na de outro);
- o caminho absoluto da pasta principal, para relatórios e capturas, que ficam só lá e não entram em commit da branch do ticket: quem commita é o orquestrador. Numa prova, as revisões visuais gravaram o relatório na pasta principal e commitaram uma cópia na branch; as cópias soltas barraram o fast-forward duas vezes;
- que os seams estão acordados, que o `Status` não é dele e o modelo de execução de `docs/decisoes.md` (design e revisões do design usam o modelo da sessão);
- a regra de prova (abaixo), escrita no próprio despacho: código de saída medido sem pipe. Nas provas, o implementador que não a recebeu mediu o `tail` e deu como verde uma suíte que falhava;
- nos tickets que ligam uma tela ao banco, onde está o molde de lista ligada ao banco que a skill `tela` manda copiar: o ticket 01 apaga a tela de clientes do template, então o molde é lido no commit do setup, o hash de `docs/decisoes.md` (`git show <commit do setup>:<caminho>`); e, nos mesmos tickets, o caminho do [desempenho](desempenho.md), seção "Na construção": consultas juntas, sem N+1, cache do painel com chave explícita e descarte na escrita.

Cada implementador segue o `AGENTS.md` do projeto e, para qualquer tela, a skill `tela` do template e o refino no navegador da [direção visual](prototipo-design.md). Uma worktree nova não tem dependências nem banco: todo subagente que trabalha em worktree prepara a dele (`npm ci`, `.dev.vars`, migração local).

## Tipos de subagente

| Subagente | Tipo |
|---|---|
| Implementador de ticket, merge, correções, levas do design, revisão por área, revisão de interface, code-review, conferência de arquitetura, revisões de segurança de leitura (inclusive os critérios da `security-review`, à mão) | `planejar-v9:implementador` (só ferramentas de código; abre com uma fração do contexto) |
| Personas e verificador do validador, conferência de acesso | `general-purpose` (navegador pelo Bash e Playwright) |
| Caçadores da `security-audit` | os papéis que a skill dela define, despachados por quem roda a skill |

Quem coordena o validador e a `security-audit` é quem roda a skill, desde que possa criar subagentes. Sem o tipo `planejar-v9:implementador`, use subagentes comuns e avise o usuário de que o custo fica cerca de quatro vezes maior.

## A máquina

Cada ticket roda na sua worktree, com portas próprias, inclusive acesso e validador; o de orquestração que sobe servidor usa uma worktree descartável criada da ponta da integração. No máximo 2 tickets que sobem servidor ou navegador ao mesmo tempo (implementação com e2e, acesso, validador, revisão visual); os de só leitura não contam. O limite é 2 em todo lugar, protótipo incluído. O código dos tickets paralelos pode andar junto; só a subida de servidor e o e2e esperam vaga. Os tickets do produto têm prioridade na vaga: rodadas parciais do validador atrasadas podem ser juntadas numa rodada composta (uma persona e um verificador para várias jornadas), registrando isso no relatório. O limite conta tickets, não processos: o e2e do template sobe dois servidores (desenvolvimento e preview) e ainda assim é um ticket. Mais que isso, a máquina sobrecarrega e o e2e falha por tempo, sem defeito real (prova de 16/11/2026).

## O merge

O subagente de merge mescla a ponta da integração na branch do ticket, roda as provas na worktree do ticket, com as portas dela, e só então avança a integração na pasta principal (fast-forward ou merge sem servidor). O despacho do merge diz isso com todas as letras: não avança antes de as provas, e2e incluídos, passarem no commit mesclado (na prova de 17/11/2026 um merge avançou antes de o e2e terminar e a integração ficou vermelha por minutos). Se a integração não andou desde que a branch do ticket saiu dela e o implementador já rodou as provas naquele commit final, o merge é um fast-forward feito pela própria sessão, sem subagente de merge e sem repetir as provas. Senão, roda `check`, `typecheck`, `test`, `build` e só os e2e dos arquivos que o ticket tocou, mais os de login e guarda; a suíte e2e inteira roda depois de cada onda de tickets paralelos e no F8. Na barbearia, o e2e inteiro em cada merge custou cerca de uma hora.

Tickets paralelos que mexem no esquema geram migração com o mesmo número. O merge apaga o `.sql` e o `drizzle/meta/NNNN_snapshot.json` da migração da sua branch, fica com o `drizzle/meta/_journal.json` da integração e só então roda `npm run db:generate`; nunca edita a migração já mesclada.

## Esperar subagente

A sessão principal coordena. Espere cada subagente terminar antes de encerrar o turno: um turno encerrado com subagente rodando pode derrubá-lo no meio. Na sessão principal, espera-se pelo aviso de conclusão. Se a skill roda dentro de um subagente, não há aviso entre turnos: espere com laços curtos de `sleep` abaixo de 170 s, um depois do outro, sem encerrar o turno (acima disso o Bash vai para o segundo plano; na prova de 17/11/2026 foram uns 110 laços, e funcionou). Para um ponto de controle, peça ao subagente um arquivo-sinal e espere por ele no laço; o laço só lê o arquivo, não o apaga (`rm` dentro de laço é barrado pela checagem de segurança).

**Lacuna relatada vira pergunta na hora.** Quando um implementador devolve uma lacuna de regra de negócio, leve-a ao dono naquele momento, uma por vez, sem parar os outros tickets. Guardar para o fim junta decisões na hora de publicar: numa prova, quatro decisões e quatro suposições chegaram juntas ao dono, e uma delas travava a publicação.

Parar uma sessão coordenadora não para os subagentes que ela criou. Antes de apagar uma worktree, recriá-la ou retomar no lugar de outra sessão, confira que nenhum processo (`pgrep -f <pasta>`) nem subagente está trabalhando nela.

## A worktree descartável e o "sim"

Numa worktree descartável de ticket, com só dados de teste, `git reset --hard`, `git branch -D` da branch do ticket já mesclada, apagar o `.wrangler/state` e o `.dev.vars` dela e apagar a própria worktree na limpeza (ticket E1) não pedem "sim". Na pasta principal continua pedindo, como manda o `AGENTS.md` do template.

## Prova

As provas finais rodam onde o ambiente está completo: a pasta principal precisa do mesmo `.dev.vars` das worktrees (inclusive os valores do servidor falso das integrações) ou as provas finais rodam numa worktree. Numa prova, a suíte de navegador só rodava nas worktrees.

Um ticket só fecha com o checklist de aceite provado por execução e com os comandos que o `AGENTS.md` manda (`npm run check:fix`, `npm run typecheck`, `npm run test`; o e2e quando ele pedir), todos com código de saída zero, medido com `comando; echo "saida=$?"` ou `set -o pipefail`, nunca com pipe nem `PIPESTATUS` (o shell é zsh: o código do `| tail` é o do `tail`). Esta regra vai escrita em todo pedido de despacho. O contador de tokens de um agente retomado (`SendMessage`) é acumulado: o custo da rodada é a diferença. Quem coordena um ticket com subagentes próprios (F4, F5, VJ) soma e reporta também os tokens dos aninhados, porque o contador que chega a você é só o do coordenador (na F5 da prova de 17/11/2026, 272 mil medidos contra cerca de 2,25 milhões dos aninhados). O relatório do implementador traz a saída do teste vermelho antes do verde, ou diz por que não houve; quem coordena confere antes do merge, e sem isso o ticket volta (na prova do protótipo, o implementador escreveu as funções antes dos testes e só o verde foi conferido). Na entrega, separe o que foi provado do que ficou de fora.
