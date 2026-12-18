# Orquestração

O passo 5 da skill e tudo o que vem depois. Segue a [implement-spec](mattpocock/engineering/implement-spec/REFERENCIA.md) do
Matt com três adaptações: não há Git nem worktree (o isolamento é a pasta `saidas/NN/` de cada ticket), o "merger" é o
ticket 90 (`tickets.py juntar`) e a revisão de código é a revisão independente do ticket 92.

## Execução autônoma: o supervisor (2.2)

Sem o Diego na frente da tela, quem orquestra é o supervisor determinístico, não uma sessão de IA:
`python -I -X utf8 <skill>\scripts\supervisor.py rodar "<cliente>" --alcance pf`. Use a sessão nativa do
executor escolhido e siga o [procedimento de operação](../docs/operacao-p0.md).

- **Máquina sem IA:** 01, 02, 03, 90, 91 e 94 rodam no próprio supervisor. Pendência que a junção ou o fechamento
  acusam volta ao ticket dono (`saidas/NN/_devolucao.md`) pelo índice de donos (escopo e saídas). Rotina que não fecha
  o aceite passa a agente especializado com as falhas como orientação.
- **Executor nativo:** o supervisor confirma origem e autenticação pela assinatura. O worker é efêmero e recebe o menor
  recorte que cobre os requisitos do ticket. O contexto de retomada vem do tracker. A trava global e o orçamento somam
  consumo e reservas antes de cada despacho.
- **Agrupamento:** 04+05 num processo quando compartilham insumos, com aceite individual. O 07 lê o plano persistido
  pelo 06. Nas frentes, a triagem indica a profundidade da investigação e preserva todos os pontos do escopo.
- **Auditoria independente:** o 92 reutiliza recibos válidos por eixo e audita os deltas. O 93 limita a correção e a
  verificação independente aos RVs pendentes. O 96 escreve a entrega e outro processo confere e assina.
- **Garantias:** `claimed` vincula ticket e worker. O aceite confirma a conclusão. O limite por papel controla
  tentativas e a falta de cota bloqueia o fornecedor. A retomada reconcilia o tracker existente. `execucoes.jsonl`
  registra entrada, cache, saída, tempo e custo quando o CLI informa.

A sessão interativa continua valendo quando o Diego acompanha: ela pode chamar o supervisor em segundo plano e
acompanhar `supervisor.log`, ou seguir o laço abaixo.

### Contratos entre tickets e recuperação (2.2.1)

Na 451 (CRED_ICMS) e na 444 (CRED_IPI) o 90 reprovou por dado gravado fora do contrato do motor e, na 444, a devolução
foi cinco vezes às frentes erradas. Desde a 2.2.1 (`scripts/contrato_tickets.py`):

- **O produtor responde pelo contrato.** Todo ticket abaixo de 90 que grava campo de contrato (`familias`, `carteira`,
  `consultas_inventario`, `painel`...) passa no aceite pelo validador real do motor; fica só o item cuja chave é dele.
- **Itens estruturados.** `validar_especificacao` grava `itens` (nível, tipo, chave, mensagem); o 90 e o fechamento
  (`_base/validacao_previa.json`) devolvem por eles, nunca pela cauda do texto nem por aviso.
  No código 2 do fechamento, os pontos abertos vêm de `_base/recibos_checklist.json` (ponto e motivo inteiro) e as
  abas sem destino de `cobertura_de_linhas.json` (2.2.3); quem cita o arquivo, ou investiga a consulta dele, responde
  pela cobertura; item sem responsável vai ao agente especializado do próprio ticket de fechamento, depois dos donos.
- **Produtor × investigador.** A devolução vai a quem gravou o dado (família decidida no plano: 06); dado que falta
  (`*_SEM_ESTADO`, `*_SEM_DESTINO`) vai a quem investiga o item (escopo). A orientação traz causa, arquivo e campo,
  papel, contrato do motor (constantes de `frentes`/`familias`) e a alteração.
- **Ordem da recuperação.** (1) correção mecânica de formato, só se o contrato do motor aceitar o resultado sem mudar
  conclusão (sem agente); (2) devolução ao responsável; (3) mesma assinatura (tipo, chave) com a saída responsável
  igual, ou repetida, aciona o processo `recuperador` (sessão nova), uma vez; (4) depois, esgotado. O teto de 5
  conta só devoluções sem progresso (pontos abertos abaixo do menor já visto; 2.2.2), com teto absoluto de 12 por
  rodada; recuperação recém-lançada é sempre conferida antes de esgotar. Orçamento por processo continua.
- **Guarda.** Antes de devolver, a saída é guardada; ao terminar, o supervisor desfaz mudança em item fora do alvo e,
  em pendência só de forma, a mudança de estado, natureza, classe ou valor. Mudança só de formato não reabre
  dependente cujo aceite continua verde (`tickets.reconferir`).
- **Registro.** `eventos.jsonl`: `reprovado` (assinatura, itens, responsáveis, tentativa), `devolvido` (papel, campo,
  arquivo), `correcao_mecanica`, `sem_progresso`, `recuperacao`, `guarda`, `correcao_contrato` (formato ou conteúdo),
  `resolvido`, `esgotado` e `execucao` (custo, tokens, segundos de cada processo).

### Dependências criadas durante a execução (2.2.8)

Na 440 o 80 (Blocked by `07, frentes`) criou as frentes 24 e 25 enquanto rodava e terminou antes delas: o `done`
levantou "bloqueado por 24, 25" e o 80 ficou `claimed` sem processo até o fim da rodada. Desde a 2.2.8 o supervisor:

- **Vigia os tickets novos** a cada volta: registra `ticket_novo` (quem rodava, bloqueadores, quem ele passa a
  bloquear) e `novo_bloqueador` no ticket em execução ou em espera. A investigação continua livre para criar frentes.
- **Recusa só o que quebraria o tracker** (move para `issues_recusados/`): ciclo (`ciclo`), bloqueador inexistente,
  arquivo ilegível ou número repetido (`ticket_invalido`, `ticket_duplicado`), decididos depois que o criador termina.
  Escopo inteiro já coberto por outro ticket é `ticket_duplicado` sem devolução. Nas demais recusas o criador recebe o
  motivo na volta seguinte (grava de novo corrigido ou descarta a hipótese com motivo). Enquanto o 07 roda, só observa.
- **Espera com a saída preservada.** Ticket que termina bloqueado por dependência nova vai a `ready-for-agent` em
  espera (`aguardando_dependencias`). Quando as dependências fecham, o aceite roda sobre a saída que já existe:
  verde fecha sem nova execução (`revalidado`); reprovado retoma a sessão do executor só com as falhas
  (`retomada_parcial`). Vale a hora do claim original na checagem de escrita fora da saída.
- **Nenhum claimed sem processo.** Na retomada e antes de encerrar, todo `claimed` sem processo é reconciliado
  (`reconciliado`: done pelo aceite, espera ou retomada parcial). O relatório traz `claimed_sem_processo` (vazio) e
  `aguardando_dependencias`; dependência que não fechou na rodada fica em `dependencia_pendente`.
- **Sem laço.** Mais de 3 esperas do mesmo ticket na rodada (cria bloqueador novo a cada retomada) é `sem_progresso` e
  esgotado.

### O produtor responde pelo que o fechamento recusaria (2.2.9)

Na 440 o 91 devolveu 58 pontos por evidência (D11) e o 90 esgotou num conflito de responsável (D12). Desde a 2.2.9 o
aceite de cada produtor (frentes e também 02 a 07, 80, 81: 2.2.10) roda as MESMAS funções do fechamento sobre a própria saída (sem validador paralelo):

| O que | Função (a mesma do fechamento) | No aceite do produtor |
|---|---|---|
| Evidência de cada ponto (arquivo, localizador, regra de evidência, universo contável, inaplicável, pendente) | `recibos_checklist.da_conclusao` | sim (D11) |
| Responsável único por ponto | escopo do ticket; `transferencias` formal | sim (D12) |
| Conflito de ponto ou trilha entre saídas | junção: cita os dois produtores, devolve a quem não é o responsável | sim |
| Conflito de julgamento (carteira, indícios, painel, frentes) | `_juntar_julgamento`, par a par | sim |
| Consulta fechada por uma saída e usada em achado de outra | `_consultas_fechadas_usadas` | sim |
| Trilha de cobertura (ponto do roteiro, concluído; aba existente) | critério de `trilhas_auto.destino_por_ponto` | sim |
| Consulta da pasta sem ponto no roteiro (`ROTEIRO_<código>` nunca fecha) | `checklist_execucao.pontos_de_roteiro` | no 03 (2.2.10) |
| Passado "débito compensado" com a DCOMP (número, crédito, débito, estado, procedimento) | `carteira_painel.CAMPOS_DCOMP` | sim (2.2.12) |
| Consulta declarada lida por um recorte ou com motivo | `diagnosticar.consultas_fora_da_leitura` | sim (2.2.12) |
| Hipótese nova do 80 vira frente (`tickets.py frente-nova`) ou descarte | aceite do 80 | sim (2.2.12) |
| Contrato do motor (estrutura, famílias, carteira, indícios, teses, entrega) | `validar_especificacao` (2.2.1) | sim, filtrado ao escopo |

Fica no fechamento o que depende do conjunto: cobertura de linhas de todas as abas da pasta
(`conferir_trilhas`), sobreposição entre achados de tickets diferentes (`levantamento`), família ou indício sem dono
em nenhum escopo (cobertura do 07), conferência de recibo e de hash no pacote (`checklist_execucao.conferir`), e o
estado do motor e do pacote. O roteiro (`checklist_pontos.txt` e as fontes de `checklist_fontes.json`) é selado: mudou, refaz o selo no mesmo ciclo (o teste da skill reprova antes). O SPED é localizado por `base_dados.arquivos_sped` (subpastas incluídas) em todo script. Mapa completo: `diagnostico-v2-workspace/iteration-5/revisao_contratos_229.md`.

## O laço

1. `tickets.py fronteira "<cliente>"`.
2. Para cada ticket da fronteira, até o limite de paralelismo: `status NN claimed` (antes de qualquer trabalho), depois
   - **máquina:** a sessão roda o comando do [catálogo](tickets.md);
   - **investigação:** despacha um subagente novo, em segundo plano, com o pedido de despacho abaixo;
   - **orquestração:** a sessão faz o que o catálogo diz, despachando os agentes do método.
3. Quando um termina: `tickets.py aceite NN`. Verde: `status NN done`. Reprovado: a lista do que falta volta ao mesmo
   subagente (retomado, se ainda vivo) ou a um novo, com a saída atual como ponto de partida. Nunca grave `done` à mão.
   `[REABERTOS]` no `status done`: os dependentes listados voltaram à fronteira; refaça-os.
4. A fronteira mudou: volte ao 1, no mesmo turno, até o alcance de `decisoes.md`.
5. Fronteira vazia: `tickets.py situacao`. Código 0 encerra; senão, o que ele lista é o próximo trabalho.

Espere cada subagente terminar antes de encerrar o turno: turno encerrado com subagente rodando pode derrubá-lo no meio.

## Paralelismo

- Até 3 subagentes de investigação ao mesmo tempo.
- Ticket de máquina, um por vez por cliente: preparar, juntar e fechar escrevem no mesmo `_base`.
- Subagente de frente não roda `preparar.py`, `fechar.py` nem `tickets.py juntar`: lê a base pronta.
- Duas frentes nunca escrevem no mesmo arquivo. Papel de trabalho vai em `saidas/NN/papeis/`.

## Modelo

Decidido pelo Diego em 25/11/2026: subagentes de investigação em **Opus, esforço baixo** (`model: opus`,
`effort: low` no despacho). Registrado em `decisoes.md` pelo ticket 01; se o Diego mudar, vale o que estiver lá.

## O pedido de despacho

O subagente não tem a ferramenta `Skill` nem o contexto desta sessão. O pedido segue o modelo de
[despacho](despacho.md): parte comum, parte do tipo do ticket e as duas listas ("O Diego decidiu" e "Orientação do
coordenador, a confirmar"), tudo por caminho absoluto, nunca copiado. Mande só as referências daquela frente, pelo
[mapa das frentes](tickets.md#mapa-das-frentes), e as seções de `contratos.md` que o modelo indica: ler o arquivo inteiro
em cada subagente foi desperdício medido na 414.

## Achado novo vira ticket

O subagente devolve oportunidade, hipótese ou risco fora do escopo em `## Achado novo`. Antes do 90, a sessão cria um
ticket de frente para ele (próximo número livre de 10 a 79, `Blocked by: 07`, escopo só com o item novo e o que ele usa
de consulta) e o despacha como qualquer frente. Depois do 90, o item vai para a revisão (92) como omissão a corrigir.
Inteligência tributária não se perde por não caber no plano inicial.

## Tipos de falha

Toda falha durante o diagnóstico é de um destes tipos; o tipo decide o que se faz, sem perguntar.

| Tipo | Exemplo | O que fazer |
|---|---|---|
| Trabalho local pendente | aceite reprovado, consulta `parcial`, ponto sem conclusão | volta ao subagente (ou a um novo) com a lista do aceite |
| Pendência externa | documento do cliente, PDF do PER/DCOMP, QSA de terceiro | registra no ticket (`pendente_prova`, `apresentacao.documentos`) e segue; vai para o 95 |
| Divergência tributária | dois valores para o mesmo fato, base que não fecha | decide pelo princípio aplicável, grava ADR do cliente, segue |
| Erro técnico da skill | script quebra, recusa que não bate com o dado | `melhorias.md` com o comando que reproduz; a frente segue com a limitação; não se conserta durante o diagnóstico |
| Falha passageira | WinError, arquivo preso, subagente sem resposta | repete uma vez; persistindo, vira erro técnico |
| Interrupção | sessão encerrada, contexto esgotado | `tickets.py retomar` e a fronteira |

## Lacuna vira pergunta na hora

Antes de levar uma pergunta ao Diego, filtre: técnica você responde (decida, grave a ADR e reabra o ticket, se mudar a
saída); fato você busca; documento do cliente vira pendência do ticket 95. Só a decisão comercial, a mudança de regra
compartilhada e a ação externa sobem. Quando sobe: `status NN aguardando-diego`, leve a pergunta ao Diego naquele momento, uma por vez, no formato da [grilling](mattpocock/productivity/grilling/REFERENCIA.md)
(pergunta numerada e resposta recomendada), sem parar os outros tickets. A resposta vira ADR do cliente
(`docs/adr/`), o ticket volta a `ready-for-agent` e é retomado com a ADR no despacho.

## Script que falha

Falha de rotina da skill é "erro técnico" na tabela acima: fica em `melhorias.md` com o comando que a reproduz e a frente
segue com a limitação. O conserto é uma rodada de desenvolvimento separada, com a
[diagnosing-bugs](mattpocock/engineering/diagnosing-bugs/REFERENCIA.md) até um comando vermelho e o teste antes pela
[tdd](mattpocock/engineering/tdd/REFERENCIA.md), com o "sim" do Diego, e nunca enquanto um diagnóstico de produção roda.

## Pesquisa jurídica

Dúvida jurídica ou de tese que muda valor, prova ou via: a [research](mattpocock/engineering/research/REFERENCIA.md) num
subagente em segundo plano, contra fonte primária (lei, ato, decisão vinculante), gravando em
`saidas/NN/papeis/pesquisa-<tema>.md` com a citação de cada afirmação. Use WebSearch ou Perplexity (o Exa está sem cota).
Pesquisa processual (PJe, tribunais) não se faz por padrão.

## Prova

Um ticket só fecha com o aceite verde. Na entrega, separe o que foi provado (aceite verde, motor, conferência) do que
ficou de fora (limitações, pendências externas, perguntas ao Diego em aberto).
