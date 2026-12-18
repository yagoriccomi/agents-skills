# Catálogo de tickets

Os tickets fixos (01 a 07, 80, 81, 90 a 97) nascem com `tickets.py iniciar`. Os de frente (10 a 79) nascem no ticket 07,
pela `to-tickets`. O 98 nasce sob pedido (`tickets.py apresentacao`). A ordem é a dos `Blocked by`, nunca uma lista à
parte. O aceite de cada ticket é conferido por `tickets.py aceite NN`; a tabela de cada um diz o que ele cobra.

Tipos: **máquina** (a sessão roda o script), **investigação** (subagente novo, ver a [orquestração](orquestracao.md)),
**orquestração** (a sessão coordena os agentes do método).

## Grafo

```
01 → 02 → 03 → 04 ┐
              → 05 ┴→ 06 → 07 → frentes (10–79, em paralelo) → 80 → 81 → 90 → 91 → 92 → 93 → 94 → 95 ┐
                                                                                                → 96 ┴→ 97
                                                                                     (sob pedido) 96 → 98
```

## Contrato da saída de um ticket

Cada ticket grava só em `.scratch/diagnostico/saidas/NN/`:

| Arquivo | Conteúdo | Formato |
|---|---|---|
| `resumo.md` | o que foi feito, cada hipótese do escopo respondida (cite `H7`), destinos, dúvidas | texto; obrigatório |
| `julgamento.json` | só as chaves que o analista decide | as da seção 11 de [contratos](contratos.md): `escopo`, `perfil`, `limitacoes`, `materialidade`, `consultas` (inclusive `AP_*`), `consultas_nao_analisadas`, `consultas_inventario`, `frentes`, `familias`, `carteira`, `painel`, `arquivos_analise`, `indicios_descartados`, `indicios_pendentes`, `triagens_por_linha`, `arquivos_triagem_por_linha` |
| `recortes.py` | os achados do ticket | só imports (sem `from __future__`: o fragmento é juntado no meio de um módulo), a função `levantar_tNN(ctx)` e nomes com prefixo `_tNN_`; dentro, `ctx.registrar(...)` no formato da seção 2 de [contratos](contratos.md), sempre com `bloco_m` e `exclusoes`; o indício que o achado cobre vai escrito na própria chamada (`filtros`, `calculo`, `apresentacao` ou `pendencias`), onde o validador do motor o procura |
| `checklist.json` | conclusões de pontos que exigem julgamento | `{"pontos": {...}, "trilhas": {...}}` da seção 8 de [contratos](contratos.md) |
| `aprendizado.json` | o que a investigação ensinou | `{"itens": [...]}` da seção 13 de [contratos](contratos.md) |

Papéis de trabalho do ticket (planilhas, cálculos) vão em `saidas/NN/papeis/`. Chave igual gravada por dois tickets com
valores diferentes reprova a junção (ticket 90) com o nome dos dois: um dos dois está errado.

## Modelo de ticket de frente

```
# 12: ISS na base do PIS/COFINS

**O que entrega:** ISS por competência avaliado, efeito sobre a 024 separado, destino de cada item do escopo.
**Blocked by:** 07
**Status:** ready-for-agent
**Tipo:** investigação
**Frente:** iss_base
**Escopo:** consultas 011, 082; indícios ISS-2024-01; famílias TESE_ISS_BASE; teses 017_X; hipóteses H7, H8

- [ ] cada competência com APURADO, SEM_EFEITO_JUSTIFICADO, INAPLICAVEL_FUNDAMENTADO ou PENDENTE com o dado faltante
- [ ] bloco M confrontado antes de propor
- [ ] triagem de monetização registrada antes de aprofundar
- [ ] H7 e H8 respondidas no resumo
```

`**Escopo:**` é lido pela máquina: categorias `consultas`, `indícios`, `famílias`, `teses`, `pontos` (do checklist), `hipóteses`, separadas por
`;`, itens por vírgula. `**Frente:**` liga critérios extras da rotina de aceite (hoje: `iss_base` exige a avaliação do
ISS gravada).

Aceite de todo ticket de frente (cobrado pela rotina):
- toda consulta do escopo com estado em `consultas_inventario` (é o único campo que a cobertura do motor lê);
- todo indício do escopo citado dentro de uma chamada `registrar` (ou, se a rotina tem um indício só, um achado na
  consulta de apoio `AP_<rotina>`), descartado com motivo e contraprova, ou pendente com documento, o que destrava,
  fontes lidas e `trabalho_local_esgotado: true`;
- toda família do escopo com `familias.<ID>.estado`;
- toda tese obrigatória do escopo com conclusão no checklist ou achado que a cite; todo ponto do checklist do escopo
  com conclusão em `checklist.json` (fonte real, localizador = aba exata em planilha, sem fonte repetida); tese
  obrigatória encerrada com texto jurídico cita o id da hipótese registrada;
- nenhuma consulta `parcial` (é trabalho local pendente; documento externo vai na família, no achado e nas limitações);
- hipótese com destino "pendente" não carrega valor calculado: valor calculado vira achado estimado;
- toda hipótese do escopo com uma linha `Destino:` no resumo: o id de um achado registrado (`recortes.py`, carteira ou
  frentes), ou "descartada", "pendente", "sem achado" ou "inaplicável" com o motivo;
- o recorte roda no motor: o aceite chama `tickets.py testar NN`, que executa o `levantamento.py` com a especificação,
  o módulo e o cache dentro de `saidas/NN/_teste` (o subagente usa o mesmo comando; nunca chama o motor direto);
  `bloco_m.fonte` é o arquivo do confronto (`_base/saidas/ajustes_bloco_m.txt`), e a explicação vai em `bloco_m.nota`;
- achado com faixa até R$ 3.000 reprova: é imaterial pela regra do pool (frente com destino imaterial, sem linha);
- nada gravado na pasta `2. Diagnóstico` fora de `saidas/NN/` depois de o ticket ser pego, salvo `melhorias.md` e
  `iss_avaliacao.json`;
- toda oportunidade registrada com `carteira.<id>.perspectiva` (a triagem de monetização veio antes do aprofundamento)
  e todo `registrar` com `bloco_m`.

Pendência externa não é um status: a frente que esgotou o trabalho local fecha `done` com a pendência completa no
julgamento (`indicios_pendentes`, família `pendente_prova`, `apresentacao.documentos`), e o ticket 95 a transforma no
pedido ao cliente. Assim nenhuma frente fica aberta esperando documento, e nenhuma pendência some.

- o validador do motor (`validar_especificacao`) roda sobre a especificação parcial do ticket; erro ou pendência que
  cita item do escopo ou achado do ticket reprova (é o que o 90 acusaria no fim).

O aceite confere a forma, a cobertura e o contrato do motor; o mérito tributário (valor, prova, enquadramento) é
conferido pela revisão do 92. Erro ali volta ao ticket dono. O pedido ao subagente segue o modelo de
[despacho](despacho.md).

## Tickets fixos

### 01 · Setup do tracker (orquestração; Blocked by: nenhum)
- **Faz:** `tickets.py iniciar`; o setup do Matt em `2. Diagnóstico/` com os padrões: tracker local markdown (feature
  `diagnostico`), domain docs single-context, sem rótulos de triagem; cria o `CLAUDE.md` do cliente com o bloco
  `## Agent skills`. Grava `decisoes.md` com **Alcance** (até o PF · até Sumário e e-mail · só o plano), **Modelo** dos
  subagentes (Opus, esforço baixo) e **Delegação** (confirmações de processo delegadas, salvo pedido do Diego).
- **Aceite:** `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, bloco no `CLAUDE.md`, `decisoes.md` com alcance e
  modelo.

### 02 · Preparar a base (máquina; Blocked by: 01)
- **Faz:** primeiro `python -I -X utf8 scripts/rodar_f1.py "<cliente>"`: se há consulta bruta (aba única "Planilha")
  ou o último F1 do BAT parou antes da etapa 25, roda o motor do BAT sem interação (`motor_fluxo.py --nao-interativo`,
  que repete as respostas salvas do cliente) e retoma uma vez se ele pausar; grava `_base/f1.json`. Pode levar dezenas
  de minutos: rode em segundo plano. Consulta que continua bruta vira limitação com o código e o motivo. Depois,
  `python -I -X utf8 scripts/preparar.py "<cliente>"` (inventário, proposta de inventário, Central uma vez, base
  em parquet com cache, rotinas, ISS, bloco M, retenções, estoque, Tema 69, ECF×DCTF×DARF, prévias). Etapa com erro: a
  causa vai por [diagnosing-bugs](mattpocock/engineering/diagnosing-bugs/REFERENCIA.md); sem conserto possível, vira
  limitação em `saidas/02/julgamento.json` (`limitacoes`) com o motivo.
- **Aceite:** `f1.json` gravado, e cada consulta ainda bruta citada numa limitação; `PREPARACAO.md` sem `[ERRO]`, ou
  uma limitação registrada por erro.

### 03 · Inventário e Central (máquina; Blocked by: 02)
- **Faz:** confere `inventario.md` (SPEDs por período e subpasta, e-CAC, consultas presentes/vazias/ausentes/brutas,
  regime 003, forma 071, Situação Fiscal), a pasta da Central (sem ponto final no nome) e o cadastro. Papéis 098/100/101
  ausentes: `central_analises.py` (autorizada sempre, [princípios](principios.md)); sem sucesso, limitação com o motivo.
  Pasta fora do layout padrão: inventaria o que existe, sem inventar. Detalhe em [fluxo](fluxo.md) §1 e §2.
- **Aceite:** `inventario.md`; 098, 100 e 101 presentes ou com limitação.

### 04 · Contexto da atividade (investigação; Blocked by: 03)
- **Preparação conjunta de 04 e 05, antes de qualquer despacho.** Em cópia sem orçamento ativo, identificada por
  `.copia_preparacao`, reaproveite as fontes do 01–03, as consultas e o manifesto. Execute
  `python scripts/preparar_contexto.py COPIA --originais EMPRESA --data AAAA-MM-DD`. Acrescente
  `--imobilizado` somente com o papel e os recortes correspondentes. Confira com
  `python scripts/preparar_contexto.py COPIA --conferir`. Se o leiaute ou a cobertura divergir, registre a lacuna.
  Não despache IA para coletar dados. A preparação é prova documental, sem aceite. Preserve-a e referencie-a
  no julgamento final separado, com decisões sustentadas e limitações. Não remova o marcador para simular conclusão.
  Restrinja o julgamento autorizado às questões remanescentes. Não altere o tracker para incorporar rascunhos.
- **Faz:** [atividade](atividade.md) passo 0 a partir do inventário e dos papéis; com a
  [domain-modeling](mattpocock/engineering/domain-modeling/REFERENCIA.md), o `GLOSSARY.md` do cliente em `2. Diagnóstico/`
  (termos do negócio: produtos, tomadores, operações, sem detalhe de cálculo) e a narrativa em
  `_Análise das consultas/contexto.md` (que o montador anexa). `perfil` em `saidas/04/julgamento.json`.
- **Aceite:** `GLOSSARY.md` não vazio; `contexto.md` com CNAE, tomadores, cenários setoriais aplicados e não
  aplicados e os estabelecimentos confirmados no SPED (0000/0140, não só no cadastro); `perfil` gravado.

### 05 · Portões (investigação; Blocked by: 03)
- **Faz:** regime por trimestre cruzando 0110/003, ECF 0010/071, M200/M600 e códigos da DCTF; virada de regime; forma
  de tributação; corte de 5 anos pela competência; Situação Fiscal (certidão, parcelamentos, DAU, processos, Cadin).
  Cada decisão difícil de reverter é uma ADR em `2. Diagnóstico/docs/adr/` no formato da
  [domain-modeling](mattpocock/engineering/domain-modeling/ADR-FORMAT.md). Divergência entre fontes é achado.
  `escopo` e `limitacoes` em `saidas/05/julgamento.json`. Detalhe em [fluxo](fluxo.md) §3.
- **Aceite:** ADRs de regime, forma de tributação, corte de 5 anos e Situação Fiscal; `escopo` gravado.

### 06 · Plano do diagnóstico (orquestração; Blocked by: 04, 05)
- **Faz:** a [to-spec](mattpocock/engineering/to-spec/REFERENCIA.md) no modelo do [plano](plano.md), sem entrevista. O
  universo vem de `tickets.py universo`: consultas, indícios, famílias, teses obrigatórias e os pontos do checklist que
  nenhuma rotina fecha sozinha (calculados pelo próprio motor sobre uma especificação provisória). Cada item vira hipótese numerada ou entra em "Fora de escopo" com fato e
  fundamento; o destino de quem fica fora (estado `inaplicavel` com motivo, família `inaplicavel`, tese no checklist) vai
  em `saidas/06/`. Os pontos de prova do Matt são os aceites: com delegação, valem como acordados.
- **Aceite:** seis seções; hipóteses numeradas; todo item do universo citado; o que o 06 grava em campo de contrato
  (família decidida no plano, consulta inaplicável) passa no validador do motor (2.2.1: o produtor responde pelo
  contrato do que grava; na 444 o motivo em texto só apareceu no 90).

### 07 · Tickets das frentes (orquestração; Blocked by: 06)
- **Faz:** a [to-tickets](mattpocock/engineering/to-tickets/REFERENCIA.md) sobre o plano, numerando de 10 a 79, no modelo
  acima. A "fatia vertical" de uma frente é o caminho completo de uma hipótese: leitura, triagem de monetização, prova,
  valor, via de recuperação, registro. Uma frente cabe num contexto novo; frente grande se divide por tributo ou por
  período. Bloqueio só onde há dependência real (abaixo). O quiz do Matt vale como respondido com delegação; sem ela,
  mostre a lista ao Diego. Use o [mapa das frentes](#mapa-das-frentes) como ponto de partida, nunca como limite.
  Ponto do checklist vai à frente dona da consulta do prefixo (`tickets.py distribuir` sugere).
- **Aceite:** toda hipótese num escopo; todo item do universo num escopo ou com destino do 06; consulta, família, tese
  e ponto com um dono só; grafo sem ciclo.

### 80 · Investigação aberta (investigação; Blocked by: 07, frentes)
- **Faz:** a camada 3 dos [princípios](principios.md) e a [amplitude](investigacao.md) §10 sobre todas as saídas:
  operação real contra a escrituração, custo sem crédito, saldo que some, tratamento diferente entre períodos, benefício
  setorial, tese defensável não considerada, inteligência financeira. Hipótese nova vira ticket de frente novo (próximo
  número livre até 79, Blocked by 07) antes de o 80 fechar; descarte vai no resumo com o motivo. Também os processos
  e decisões já presentes no acervo (passo 6c da v1): ler, sem pesquisa processual; ação anterior não provada fica
  `nao_verificada`.
- **Aceite:** resumo com as seções `## Negócio`, `## Operação × escrituração`, `## Processos do acervo`,
  `## Inteligência financeira` e `## Hipóteses novas`, todas preenchidas.

### 81 · Estratégia por tributo (investigação; Blocked by: 80, frentes)
- **Faz:** `painel.estrategia_tributos` ([contratos](contratos.md) §4; [princípios](principios.md), "Estratégia
  consolidada por tributo", "Cálculos reutilizáveis da Central", "Destinação do principal arrecadado"): composição sem
  dupla contagem, recursos, alocações e pendências por tributo, lendo as carteiras das frentes.
- **Aceite:** `painel.estrategia_tributos` em `saidas/81/julgamento.json`.

### 90 · Registrar (máquina; Blocked by: 81)
- **Faz:** `tickets.py juntar "<cliente>"` grava `julgamento.json`, `recortes.py`, `checklist_conclusoes.json` e
  `aprendizado.json` em `_Análise das consultas/` e monta `especificacao.json`. Arquivo feito à mão (diagnóstico da v1):
  confira e rode com `--substituir` (o antigo vai para `_antes_dos_tickets/`). Conflito ou erro de contrato volta ao
  ticket que produziu o dado (2.2.1: itens estruturados do validador, `contrato_tickets.rotear_itens`; dado que falta
  vai a quem o investiga) e a junção roda de novo. Mesma pendência sem mudança na saída: recuperação especializada,
  uma vez; formato puramente mecânico: correção determinística sem agente.
  A junção também recusa consulta "sem apontamentos" (ou inaplicável) de uma frente usada em achado de outra, nomeando
  os dois tickets, e monta a lista `achados` de cada família investigada pela carteira de todas as frentes.
- **Aceite:** os quatro arquivos e a especificação; `validar_especificacao` sem erro nem pendência, rodado sobre uma
  cópia da especificação com saída em `.scratch/diagnostico/_validacao90/` (não regrava o registro do motor).

### 91 · Fechar, primeira execução (máquina; Blocked by: 90)
- **Faz:** `python -I -X utf8 scripts/fechar.py "<especificacao.json>"`. Código 2 (trabalho local pendente) não fecha:
  cada pendência volta ao ticket dono.
- **Aceite:** `fechamento.json` com código 0 e motor executado.

### 92 · Revisão independente (orquestração; Blocked by: 91)
- **Faz:** a [code-review](mattpocock/engineering/code-review/REFERENCIA.md) adaptada. Adaptação: não há Git; no lugar do
  diff contra um ponto fixo, o objeto revisado é a versão gerada pelo 91 (pacote, carteira, `julgamento.json`,
  `recortes.py`) e o `plano.md`; os eixos Standards e Spec do Matt viram **Regras** e **Plano**. O resto é o da skill:
  três processos novos, que não investigaram, em paralelo. Eixo **Regras**: segue [regras-completas](regras-completas.md),
  [armadilhas](armadilhas.md), [contratos](contratos.md) e os [princípios](principios.md)? Eixo **Plano**: cada
  hipótese do `plano.md` foi respondida com prova, valor e via? Os controles preventivos e o roteiro do revisor estão em
  [revisão independente](revisao-independente.md). Eixo **Assertividade** (2.2): recalcula os maiores itens a partir
  da fonte, confere sobreposição, premissas, prazos, classificação e omissões (roteiro em [despacho](despacho.md)).
  Relatórios lado a lado em `revisao.md`, seções `## Regras`, `## Plano` e `## Assertividade`, cada achado como
  `RV-<R|P|A>n [Alto|Médio|Baixo]`, sem reranquear entre eixos.
- **Aceite:** as três seções.

### 93 · Correção única (investigação; Blocked by: 92)
- **Faz:** um subagente corrige todos os `RV` Alto e Médio de uma vez, nas saídas dos tickets afetados; o resumo diz,
  por `RV-n`, "resolvido" (com o arquivo e o ticket) ou "não procede:" com o motivo. Baixo entra se for barato; o resto
  fica listado.
  Erro material de cálculo ou classificação com prova no acervo não fica para o Diego. Depois da correção, um auditor
  que não corrigiu verifica cada RV Alto e Médio e grava `saidas/93/verificacao.json` (resolvido, nao_procede,
  pendencia_externa ou reaberto); reaberto volta ao corretor, com teto de tentativas. O `plano.md` (saída do 06, na
  raiz do tracker) é editável pelo 93 quando o RV aponta o plano (D9, 444).
- **Aceite:** cada RV Alto e Médio com destino; aceite de 04, 05 e de 10 a 81 verde de novo; verificação do auditor
  independente com todo RV Alto e Médio resolvido, não procedente (motivo aceito) ou pendência externa.

### 94 · Fechar final (máquina; Blocked by: 93)
- **Faz:** `tickets.py juntar` e `fechar.py` de novo (segunda e, em regra, última execução do motor). Se o resumo pedir,
  a monetização da Central depois do motor.
- **Aceite:** junção mais nova que todas as saídas; fechamento com código 0, mais novo que a junção e que a correção.

### 95 · Pedido de documentos (investigação; Blocked by: 94)
- **Faz:** a [to-questionnaire](mattpocock/productivity/to-questionnaire/REFERENCIA.md) sem entrevista: o destinatário é o
  cliente (ou o parceiro) e o que se precisa de volta são as pendências externas das saídas (`indicios_pendentes`,
  famílias `pendente_prova`, `apresentacao.documentos`). Cada pergunta nomeia o documento, a parcela e o valor ou a
  fórmula que ele destrava. Grava `pedido-documentos.md`; sem pendência, escreve "sem pendência externa".
- **Aceite:** `pedido-documentos.md`, citando o identificador exato do pacote final (2.2.7).

### 96 · Conferência e PF (orquestração; Blocked by: 94)
- **Faz:** a sessão escreve `entrega.md` (valores por classe e natureza, o que ficou fora e por quê, pendências,
  limitações); um subagente que não investigou confere cada número contra a prova (versão, carteira, papéis) e assina
  `Conferido por:`; afirmação sem prova vira "não verificado". Depois, abre o PF pelo `abrir_pf.cmd` e informa o caminho
  absoluto num bloco de código.
- **Aceite:** `entrega.md` com `Conferido por:` e o identificador exato do pacote final; `saidas/96/conferencia.json`
  (`tickets.py assinar-96`) com o hash da entrega e do pacote ainda válidos e cada líquido recomposto citado na entrega;
  lançador do PF gravado.

### 97 · Retro (orquestração; Blocked by: 95, 96)
- **Faz:** a [retro](mattpocock/engineering/retro/REFERENCIA.md) sobre esta rodada: aceite que reprovou, conflito na junção,
  script que falhou, achado da revisão. Erro mecânico vira check automático proposto (rotina ou critério de aceite);
  julgamento vira regra proposta ao Diego. Grava em `_Análise das consultas/melhorias.md`, seção `## Retro`, sem dado de
  cliente fora de `descoberta_cliente`. Não altera a skill: propõe.
- **Aceite:** seção `## Retro`.

### 98 · Sumário, evidências e e-mail (máquina; sob pedido; Blocked by: 96)
- **Faz:** `apresentar.py` na versão escolhida e o layout do cliente; `email-diagnostico-tributario` para o e-mail;
  `conferir_entrega.py "<versão>" --email "<E-mail.html>"; echo "saida=$?"`, com a saída inteira gravada em
  `saidas/98/conferencia.txt`. Detalhe em [fluxo-registro](fluxo-registro.md), [planilha](planilha.md) e
  [entrega executiva](entrega-executiva.md). O e-mail traz cada prazo de prescrição da carteira que vence em até
  90 dias da análise, com a data, os itens e a ação que o preserva (retificar, PER/DCOMP, ajuizar). O motor põe item
  sem perspectiva de uso em "monitoramento" e o Sumário diz "prazo não demonstrado" mesmo com prescrição em dias; o
  e-mail é onde o cliente vê o prazo.
- **Aceite:** `conferencia.txt` com `saida=0`; e-mail com cada data limite da carteira que vence em até 90 dias;
  `conferencia.txt` ou `resumo.md` com o identificador exato do pacote final.

## Mapa das frentes

Ponto de partida para o ticket 07. O plano decide quais existem para esta empresa. Cada linha diz o que o despacho
aponta: referências e rotinas.

| Frente | Universo típico | Referências e rotinas |
|---|---|---|
| Tema 69 (ICMS na base) | 021/909, 019/020 | [fluxo](fluxo.md) §4; `tema69_desconto.py` (teste do desconto antes de tudo) |
| 024 (PIS/COFINS na própria base) | 024/680 | [fluxo](fluxo.md) §4; `consulta_024.py`; Blocked by Tema 69 |
| ICMS-ST na base (Tema 1.125) | 011, XML | [fluxo](fluxo.md) §4; `xml_compras_st.py`; Blocked by Tema 69 |
| ISS na base (Tema 118) | 011, 082, A100/A170 | [fluxo](fluxo.md) §4; `iss_base.py`; `**Frente:** iss_base` |
| 011 (saídas: CST, CFOP, bonificação, LC 224) | 011 | [fluxo](fluxo.md) §4; [regras-completas](regras-completas.md) |
| Estoque de abertura | 003, H005, F150, ECD | [fluxo](fluxo.md) §5; `estoque_abertura.py` (só `OPORTUNIDADE_PREVIA`) |
| Energia, insumos, frete, imobilizado | 012, 015, 017, 010, 014 | [fluxo](fluxo.md) §5; [regras-completas](regras-completas.md) |
| Revisão por NCM e produto | 010, 011, 017, 000 | [princípios](principios.md), "Revisão da tributação por NCM e produto" |
| IPI | 009, 073, 081 | [fluxo](fluxo.md) §6 |
| IRPJ/CSLL | 098, 007/008, 030, 067, 068, 071, 074 | [fluxo](fluxo.md) §6; `ecf_dctf_darf.py` |
| Pago × declarado × compensado | 100, 101 | [fluxo](fluxo.md) §5b e §6b; `quitacao_debitos.py` |
| ICMS | 006, 034–058 | `icms_entradas_previa.py`; o despacho passa o caminho de `~/.claude/skills/levantamento-credito-icms-brasil/SKILL.md` (o subagente não tem a ferramenta `Skill`) |
| CIAP | 040, 055, 056 | [ciap](ciap.md) |
| Famílias da camada 2 | as 28 de `familias_oportunidades.json` | [investigação](investigacao.md) §2; `familias.py propor`; `retencoes_efd.py` |
| Indício de rotina | papel `com_indicio` | `_base/papeis/<rotina>.json`; consulta de apoio `AP_<rotina>` ([contratos](contratos.md) §9) |
| Tese obrigatória | `teses_obrigatorias.json` | [investigação](investigacao.md) §10; [teses controvertidas](teses_controvertidas.json) |

Bloqueios reais conhecidos: 024 e ICMS-ST depois do Tema 69 (calculam sobre a base já sem ICMS). Sobreposições
(fretes × DRE, IRRF × saldo negativo, ISS × 024) não são bloqueio: cada frente marca `sobreposicao` e a revisão confere.
