---
name: diagnostico-v2
description: >-
  Diagnóstico tributário de uma empresa ou Projeto NNN do pool, orquestrado em tickets pelo pipeline Matt Pocock
  (setup, to-spec, to-tickets, implement-spec): cada etapa é um ticket com bloqueio, saída própria e aceite por
  comando, até o painel [PF] aberto. Use para iniciar um diagnóstico tributário ou retomar um diagnóstico com tracker
  em `2. Diagnóstico/_Análise das consultas/.scratch/diagnostico/`. Use também para abrir ou atualizar um Painel Final já concluído.
---

# Diagnóstico tributário em tickets

Na retomada use a organização automática da [produção](references/atualizacao-pf.md#arquivos-da-empresa).
Somente o par comercial conferido vai à raiz de `2. Diagnóstico`. Preserve os originais e as consultas do BAT.

Ao abrir ou atualizar um Painel Final, inclusive de outra versão, seguir [atualização incremental](references/atualizacao-pf.md).
Ao receber **Retome esta empresa pelo protocolo de produção**, identifique a empresa desta sessão e siga
[liberação da produção](references/atualizacao-pf.md#liberação-da-produção). Use a publicação local vigente,
inclusive em sessões anteriores. Para uma carteira concluída, pule o fluxo de tickets.

Leva uma pasta de cliente até o painel [PF] aberto, com toda a investigação possível concluída. São seis passos, nesta
ordem; cada um é uma skill do Matt Pocock, lida na cópia em `references/mattpocock/` e executada como está escrita, mais
o que esta página acrescenta.

| Passo | Skill do Matt | Tickets |
|---|---|---|
| 1. Setup | [setup-matt-pocock-skills](references/mattpocock/engineering/setup-matt-pocock-skills/REFERENCIA.md) | 01 |
| 2. Preparação e decisões | [domain-modeling](references/mattpocock/engineering/domain-modeling/REFERENCIA.md), [grilling](references/mattpocock/productivity/grilling/REFERENCIA.md) | 02, 03, 04, 05 |
| 3. Plano | [to-spec](references/mattpocock/engineering/to-spec/REFERENCIA.md) | 06 |
| 4. Tickets | [to-tickets](references/mattpocock/engineering/to-tickets/REFERENCIA.md) | 07 (gera 10 a 79) |
| 5. Investigação | [implement-spec](references/mattpocock/engineering/implement-spec/REFERENCIA.md) | frentes, 80, 81 |
| 6. Fechamento | [code-review](references/mattpocock/engineering/code-review/REFERENCIA.md), [to-questionnaire](references/mattpocock/productivity/to-questionnaire/REFERENCIA.md), [retro](references/mattpocock/engineering/retro/REFERENCIA.md) | 90 a 97 (98 sob pedido) |

O que cada ticket faz, lê, grava e prova está no [catálogo de tickets](references/tickets.md). Como orquestrar (despacho,
paralelismo, prova, lacuna, retomada) está na [orquestração](references/orquestracao.md). As regras tributárias de
julgamento estão nos [princípios](references/principios.md), fonte única herdada da v1.

## O tracker é a verdade

Tudo é ticket do mesmo tracker, na pasta do cliente: `<cliente>/2. Diagnóstico/_Análise das consultas/.scratch/diagnostico/issues/NN-<slug>.md`.
A rotina `scripts/tickets.py` é a única porta para ele:

```
python -I -X utf8 scripts/tickets.py iniciar    "<cliente>"     cria os tickets fixos
python -I -X utf8 scripts/tickets.py retomar    "<cliente>"     confere os claimed pelo aceite (retomada sem memória)
python -I -X utf8 scripts/tickets.py fronteira  "<cliente>"     o que está pronto para pegar
python -I -X utf8 scripts/tickets.py status     "<cliente>" NN claimed --agente <nome>   (investigação exige o agente)
python -I -X utf8 scripts/tickets.py aceite     "<cliente>" NN  código 0 = aceito
python -I -X utf8 scripts/tickets.py status     "<cliente>" NN done      (roda o aceite; recusa se reprovar)
python -I -X utf8 scripts/tickets.py situacao   "<cliente>"     código 0 = nada local pendente
python -I -X utf8 scripts/tickets.py listar     "<cliente>"
```

Apoio: `universo` (o que o diagnóstico cobre), `distribuir` (ponto do checklist → frente dona da consulta), `testar NN`
(recorte no motor, sem gravar fora da saída), `normalizar NN` (fonte do checklist na aba exata), `apoio NN <csv>`
(papel csv vira consulta `AP_` legível), `dependentes NN`. Toda mudança de status fica em `eventos.jsonl`.

- **Fronteira:** só se pega ticket com todos os bloqueadores em `done`. O próximo trabalho é sempre a fronteira, nunca a
  memória do que falta.
- **Done só com aceite verde.** O `status done` roda o aceite e recusa com a lista do que falta. "Feito" sem aceite não
  existe. Ao fechar, ele reconfere o aceite dos tickets já fechados que dependem deste e reabre o que não passa mais
  (`[REABERTOS]`): ticket reaberto e fechado de novo nunca deixa dependente desatualizado.
- **Claimed é de um agente.** Pegar ticket de investigação grava o nome do subagente e a hora; só pegue depois de
  despachar. Na retomada, `listar` mostra quem está com cada ticket.
- **Cada ticket grava só a sua saída** (`saidas/NN/`). Quem junta é o ticket 90. A única exceção é a correção única (93),
  que edita as saídas dos tickets apontados pela revisão e prova de novo o aceite de todos.
- **O `fechar.py` recusa** enquanto houver ticket abaixo de 90 que não esteja `done`.
- **O universo vem dos arquivos:** consultas, indícios de rotina, famílias, teses obrigatórias e os pontos do checklist
  que nenhuma rotina fecha sozinha são lidos por `tickets.py universo` antes do plano; o aceite do plano (06) e dos
  tickets (07) cobra cada item, com um dono só. Nada aparece pela primeira vez no fechamento.
- **O aceite usa o validador do motor.** O aceite de frente roda `validar_especificacao` sobre a saída do ticket: o que o
  fechamento acusaria, o aceite acusa antes, no ticket dono.
- **Nunca encerre com trabalho local pendente.** O diagnóstico só termina com `situacao` em código 0; pendência externa
  (documento do cliente) não trava e vai para o 95 e a entrega.

## Regras que valem em todo o fluxo

**Execução autônoma é do supervisor.** Use `python -I -X utf8 scripts/supervisor.py vigiar "<cliente>" --alcance pf`.
O supervisor verifica o executor nativo da sessão e a autenticação pela assinatura. `--executor` confirma a detecção.
Antes de avançar para o próximo apontamento, vincule a demonstração à memória e às fontes. Priorize a prova do BAT, esgote as fontes pertinentes acessíveis e registre impedimentos reais. Antes de concluir uma frente, aplicar [conciliação, evidências e RADAR](references/conciliacao-evidencias.md) apenas aos fatos presentes. Reutilizar provas já obtidas. Antes do Painel Final, aplicar o [controle de seleção e qualidade WGM](references/qualidade-comercial.md). Para SK e Pool, usar a mesma classificação comercial no painel, na grade e nos canais. Reaproveitar evidências persistidas sem investigação ou despacho de IA após a seleção. Antes de liberar o painel, seguir a [conciliação de monetização](references/qualidade-comercial.md#monetização-antes-do-painel). A gravação no RADAR continua bloqueada.

Na geração pelo painel, usar o [e-mail executivo](references/qualidade-comercial.md#e-mail-executivo). O usuário indica A/C e assinatura por empresa. “Detalhar no e-mail” começa desmarcado e não determina os totais. Gerar o par com o Excel na própria thread de trabalho, sem IA nem envio.

Toda investigação passa pelo orçamento persistente e pela trava global. Sessões são efêmeras e a retomada usa os arquivos
do projeto. Em erro de cota, a rodada para e o bloqueio é registrado para o fornecedor. Consulte a
[procedimento de operação](docs/operacao-p0.md) antes de iniciar ou migrar uma rodada.

Para corrigir defeitos que comprometem os entregáveis, aplique o [protocolo de engenharia e qualidade da P0](docs/operacao-p0.md#engenharia-e-qualidade-da-p0). Use a publicação canônica, valide em cópia isolada e confira os arquivos produzidos pela rota oficial.

**Uma skill operacional.** O montador do Sumário (`sumario/`) e o e-mail (`email/`) fazem parte de `diagnostico-v2`.
Use a mesma publicação nos ambientes Claude e Codex.

**Somente Pool Tributário.** Ao preencher a planilha do projeto, preserve o nome exato, a extensão, a grade, suas fórmulas, a formatação e todas as abas originais. Preencha as linhas de oportunidades e riscos na própria grade. Acrescente somente as abas de evidência vinculadas às linhas. Aplique o [procedimento de preenchimento do Pool](sumario/LEIA.md#modelo-de-importação-do-pool-tributário) e valide a planilha antes de concluir.

**Risco apurado tem destino na entrega (2.3.17).** Registre o risco condicionado com estimativa e condição de validação. Vincule a possível omissão de receita ao IRRF afetado (ver [armadilhas](references/armadilhas.md)). Concilie os riscos ativos com o Sumário e o e-mail conforme [entrega executiva](references/entrega-executiva.md).

**Fila global.** `python -I -X utf8 scripts/fila.py rodar "<pasta do pool>" [--projetos 146,213]` usa uma empresa por vez.
`fila.py estado` mostra o andamento e `fila.py paineis` lista as entregas. `fila.py pausar` impede novos despachos.
`fila.py liberar` libera a pausa, e o próximo `rodar` retoma os pendentes. Estado global e logs ficam no diretório de coordenação.

**Painel decide os canais (2.3.17).** O diagnóstico traz tudo ao painel: oportunidades (inclusive tese de risco alto),
riscos e passivo oculto, com Pacificado / Não pacificado em cada cartão. Nada vai às evidências nem ao e-mail sem
**Aprovar** no painel; o botão gerar recusa sem item aprovado e grava também o resumo
`Resumo Oportunidades e Riscos <cliente>.xlsx` (Pacificado / Não pacificado em todo ponto).

**Versão imutável por execução.** Na primeira rodada o supervisor fixa uma cópia local da skill (com o montador do
Sumário e o e-mail) no diretório de coordenação, grava `_Análise das consultas/.scratch/diagnostico/versao.json`
(versão, hash, caminho e a versão do BAT) e se relança dessa cópia; workers, motor, montador e e-mail rodam dela até o fim,
mesmo que a instalada mude. Cópia fixada alterada para a execução (código 5). Mudar de versão no meio só com
`--migrar-versao "<motivo>"` (evento, ADR e `decisoes.md`; o aceite novo reabre só o que deixou de passar). Publicar,
listar e reverter: `scripts/versoes.py publicar | listar | reverter <pasta publicada>`.

**Manifesto do BAT (2.3.5).** O 02 lê `_controle_fluxo/manifesto_bat.json` (só leitura, `scripts/manifesto_bat.py`):
manifesto válido e `apta`/`apta_com_ressalvas` dispensa novo F1 e reaproveita o BAT; `nao_apta` roda o F1 com os motivos;
ausente, vencido ou incompatível usa a preparação anterior com a limitação registrada. Pendências e valores afetados viram
indícios `BAT_*` (papel `bat_manifesto`) cobrados pelo plano e pelo fechamento. Leitura de linhas comprovada não é prova
tributária do valor.

**Valor só com memória de cálculo (2.3.14).** Três provas distintas: existência (linhas do acervo), memória (o valor
se reconstrói, linha a linha, por fórmula a partir da fonte) e recuperável (líquido do já escriturado, pago, pedido ou
compensado, dentro do teto da origem). Todo achado com valor leva `calculo.memoria` ([contratos](references/contratos.md),
seção 2.1); o motor grava `bases/<id>_memoria.xlsx` e o aceite, o 96 e o 98 recalculam pelas fórmulas entregues. Conta
certa não prova direito: a elegibilidade continua da frente e da revisão. Classe pela prova, nunca para passar no aceite.

**Nenhuma instrução se perde (P0).** Despacho inicial, retomada parcial, reabertura, migração, reprocessamento e
correção por auditoria passam todos por `supervisor.prompt_de`. A orientação do momento, a devolução e todas as instruções
vigentes (`scripts/instrucoes.py`: coordenador, revisão crítica, ADR, RV) entram juntas, com rastro em
`saidas/NN/_instrucoes_entregues.json`. O worker responde a cada ponto em `tratamento.json`; o aceite e o fechamento
cobram a resposta. Ter a instrução no contexto não prova cumprimento.

**A sessão acompanha o supervisor.** O supervisor é a única porta de despacho, inclusive quando a sessão interativa
conduz o diagnóstico. O aceite determinístico decide quando o ticket termina.

**Vale o Matt.** Use as cópias em `references/mattpocock/`, nunca as homônimas da ferramenta `Skill`. Quando a v2 e uma
skill do Matt conflitam, vale a do Matt, com as adaptações escritas no catálogo (sem Git, sem worktree, saída por ticket).

**Ticket na língua tributária.** O texto do ticket e do plano usa os termos do glossário do cliente, os códigos de
consulta, de família, de tese e de indício, e as hipóteses (`H7`). Caminho de script, de referência e comando vão no
despacho, nunca no ticket. Exceção: o nome do relatório de saída (`revisao.md`, `entrega.md`).

**Delegação.** Toda confirmação de processo que uma skill do Matt pede (o rascunho do setup, os pontos de prova do
to-spec, o quiz do to-tickets) vale como dada se `decisoes.md` registra a delegação: siga na recomendada e registre.

**Você é o tributarista: decida o que é técnico.** Enquadramento legal, base de cálculo, dispositivo aplicável, classe,
natureza, grau, via de recuperação, texto técnico ao cliente e tese controvertida (registrada como não pacificada ou
juridicamente impedida, pelos princípios) são seus: decida com fundamento na fonte primária, grave como ADR do cliente e
siga. O Diego revisa no PF. Só vira pergunta ao Diego, no ticket em `aguardando-diego` e sem parar os outros: decisão
comercial (o que levar ao cliente, preço, prioridade), mudança de regra compartilhada (`regras-completas.md`,
`teses_controvertidas.json`) ou ação externa ou irreversível. Fato que um documento ou comando responde não é pergunta:
é trabalho.

**Autonomia até o painel.** O que um comando de leitura responde não se pergunta. Pare só para ação externa ou
irreversível (transmitir, retificar, cancelar, protocolar), decisão comercial ou mudança de regra. Concluído um ticket,
pegue a fronteira no mesmo turno, até o alcance de `decisoes.md`.

**Dado de cliente fica na pasta do cliente.** Sem Git na pasta do cliente; nada da análise vai para a skill.

## Antes de começar

Confirme no log o fornecedor, o orçamento e o alcance de cada rodada. Use o índice BAT e a triagem por ponto para
escolher a profundidade. Os tickets 92 e 93 trabalham por eixo e por divergência, com reutilização dos recibos vigentes.

**A skill não muda durante um diagnóstico.** Defeito de script achado no meio da execução é classificado (tabela em
[orquestração](references/orquestracao.md#tipos-de-falha)), fica em `melhorias.md` com o comando que o reproduz e a
frente segue com a limitação. Conserto é rodada de desenvolvimento, com teste, fora do diagnóstico de produção.

## Retomada

Para retomar, rode o supervisor pela sessão nativa. Ele recusa execução duplicada e preserva os tickets `done`. A saída
do `claimed` órfão passa pelo aceite. Verde fecha o ticket e a reprovação volta à fila com a evidência parcial. Ticket
`aguardando-diego` mostra a pergunta pendente antes de qualquer outra coisa. Pasta com diagnóstico da v1 e sem tracker:
`tickets.py iniciar` e siga; o `juntar` do ticket 90 guarda o julgamento e os recortes feitos à mão em
`_antes_dos_tickets/` antes de substituir.
