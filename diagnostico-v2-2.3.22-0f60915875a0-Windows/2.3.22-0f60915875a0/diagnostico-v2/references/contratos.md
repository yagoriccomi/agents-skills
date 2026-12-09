# Contratos JSON do motor

Tirados do código; dados fictícios. Entre parênteses, quem reprova. Comandos que montam os itens 5, 6 e 8:
`recibos_checklist.py`, `trilhas_auto.py`, `fechar.py`.

## 1. `especificacao.json` (`contrato.carregar_spec`, `diagnosticar`)
```json
{"versao":1,"saida":"2. Diagnóstico/_Análise das consultas/Execucoes","recortes":"2. Diagnóstico/_Análise das consultas/recortes.py",
 "data_analise":"2026-11-09","consultas":{"Q":{"arquivo":"2. Diagnóstico/Q - *.xlsx","aba_base":"Base","coluna_periodo":"Periodo"}}}
```
Opcionais: `raiz_cliente` (padrão `.`, relativo à spec), `cliente`, `escopo`, `limitacoes`, `consultas_nao_analisadas{código:motivo}`, `arquivos_analise[]`, `descoberta_consultas{pasta,subpastas}`, `consultas_inventario`, `materialidade{limite}`, `frentes[]`, `familias`, `perfil`, `carteira`, `revisao`, `resultados_checklist`, `triagens_por_linha[]`, `arquivos_triagem_por_linha[]`.

Reprova: `versao != 1`; spec ou `saida` fora da raiz; `data_analise` fora de `AAAA-MM-DD` (corte de 5 anos); glob de `consultas.<c>.arquivo` com 0 ou 2+ arquivos; cabeçalho da `aba_base` vazio ou duplicado; período inválido (`Contexto.consulta`); consulta declarada sem leitura e sem motivo; parâmetro mudou durante a execução (`parametros_analise`).

Cobertura (`frentes.avaliar_cobertura`; violação = pendência, versão PRELIMINAR):
- `consultas_inventario.<c>.estado`: `analisada`; `analisada_sem_apontamentos{verificacao{criterio,resultado,referencia}}`; `parcial{pendente.descricao}`; `nao_executada{motivo_execucao.codigo}`; `inaplicavel{motivo}`; `apoio{papel}` (`regime|apuracao|pagamento|razao|dre|cadastro|cruzamento|inventario`). Lida sem declaração: `CONSULTA_NAO_CLASSIFICADA`; `apoio` com frente de valor: `APOIO_COM_INDICIO`.
- `frentes[]{chave,destino,achado_id,valor_preliminar,motivo}`; destino em `excluida_canal, confirmada, estimada, a_apurar, risco, descartada, imaterial, inaplicavel`; `imaterial` exige valor <= `materialidade.limite`.
- `familias.<ID>.estado`: `investigada{achados}`, `sem_achado{verificacao}`, `inaplicavel{motivo}`, `nao_investigada{pendente}`, `pendente_prova{pendente{documento,destrava,fontes_lidas,resultado_local,trabalho_local_esgotado:true}}`.

## 2. `ctx.registrar(...)` (`levantamento.Contexto.registrar`)
```python
ctx.registrar(id="O1", tipo="Oportunidade", consulta="Q", linhas=df, filtros={"Grupo":"A"}, exclusoes=[("motivo", df_fora)],
  calculo={"descricao":"...","valor_coluna":"Valor"}, decisao="pendente", bloco_m={"status":"conferido","fonte":"rel/x"},
  pendencias=[], apresentacao={...}, deducoes=[{"motivo","fonte","competencias","condicao","pis","cofins"}])
```
Reprova: `id` fora de `[A-Za-z][A-Za-z0-9_]{0,23}` ou repetido; `tipo` fora de `Oportunidade|Risco`; `decisao` fora de `aprovado|pendente|cancelado`; `linhas` sem `_linha_origem`, duplicada, fora do corte ou alterada; exclusão sem motivo ou sobreposta; sem `filtros` ou `calculo.descricao`; `calculo` fora das 3 formas (`valor_coluna`; `base_coluna`+alíquotas; `pis_coluna`+`cofins_coluna`); valor negativo; dois aprovados do mesmo tipo e base com linhas em comum. Fica `pendente` sem `bloco_m{status: conferido|nao_aplicavel, fonte}`.

`apresentacao` (`validar_apresentacao`):
```json
{"classe":"estimada","grau":"Médio","titulo":"Crédito X","periodo":"2024-01 a 2024-12","premissa":"...","pendencia":"...",
 "documentos":[{"documento":"NF 1","conferir":"CST"}],"catalogo":"item","destrava":"só a_apurar","faixa":[100.0,200.0]}
```
`classe` em `confirmada|estimada|a_apurar` (confirmada só com `aprovado`; as outras nunca `aprovado`); `grau` em `Baixo|Médio|Alto`; estimada/a apurar exigem linhas, `premissa`, `pendencia`, `documentos`, `catalogo` ou `papel_trabalho`; `a_apurar` exige `destrava`, sem valor nem faixa; `estimada` exige coluna de valor e valor dentro da `faixa`.

**Oportunidade estimada e validação documental (R25, regra obrigatória do Diego, 29/11/2026).** Crédito ainda não
comprovado não é oportunidade inexistente. Esgote o acervo antes de pedir documento: se a informação existe nas
consultas, escriturações, apurações, pagamentos, compensações e na contabilidade, vá até o fim da conta. Com sustentação
tributária e elementos para calcular, a oportunidade entra na carteira com valor estimado, memória e evidência, e vai ao
Sumário e ao e-mail, mesmo sem a confirmação documental. Cada documento em `apresentacao.documentos` diz qual é, de
forma específica, e o que faremos com ele:
`{"documento": "XML das 374 NF-e de diesel de 2022 a 2025 (lista anexa por fornecedor e chave)", "apos_receber": "conferir o ICMS destacado nota a nota e confirmar ou ajustar o valor"}`.
- **Quais documentos:** notas, fornecedores e período; quais contratos; quais bancos e exercícios.
- **Nunca:** "documentos comprobatórios", "validar crédito".
- **Sem valor:** "a apurar" só quando não há base para estimar, com o motivo em `apresentacao.sem_base_de_calculo`.
- **Indício com valor de referência:** não fica só como pendência externa.
- **Controles:** ESTIMADA_SEM_DOCUMENTO, DOCUMENTO_GENERICO, DOCUMENTO_SEM_PROCEDIMENTO, A_APURAR_COM_BASE e
  INDICIO_PENDENCIA_COM_VALOR reprovam o aceite da frente.

**Quantificação obrigatória (R26/R27, regras do Diego de 29/11/2026).** Toda oportunidade tem valor confirmado ou
estimado. A ordem é: esgotar as fontes, provar o direito, calcular, conciliar o já aproveitado e só então listar o
documento que falta para a confirmação definitiva. Sem direito, ou com o crédito já aproveitado, descarte.
- **Sem valor só em caso excepcional:** `apresentacao.sem_base_de_calculo` (por que nenhuma estimativa fundamentada é
  possível, 60+ caracteres) e `apresentacao.fontes_examinadas` (lista do que foi esgotado). Sem os dois, o aceite da
  frente reprova com OPORTUNIDADE_SEM_VALOR.
- **Pendência documental excepcional:** com a impossibilidade demonstrada, a oportunidade sai da carteira comercial.
  - PF: quadro próprio, fora de qualquer total.
  - Sumário: quadro próprio no fim; no Pool, `Tipo` "Pendência documental".
  - E-mail: bloco próprio, que não a chama de oportunidade.
- **Não invente valor:** a estimativa tem memória sobre dado do acervo.
- **Seleção WGM em SK e Pool.** Aplique [a classificação comercial única](qualidade-comercial.md). Conserve os subtotais técnicos para conciliação e para o Termo.
- **Montagem legada sem pacote WGM. Subtotais separados:** confirmado (aprovado e pacificado), estimadas, teses não pacificadas aprovadas e riscos. A
  tese não pacificada aprovada fica na tabela com a marca "tese não pacificada, fora do total confirmado".
  - `totais` da montagem não a soma; o subtotal próprio é `totais_nao_pacificado`.
- **SK legado sem pacote WGM:** a estimada não entra na tabela das confirmadas; vai ao quadro da sua classificação, com aba `Ev_` própria.
- **Aba `Ev_` de oportunidade estimada:** traz cinco blocos rotulados: valor estimado, memória, motivo, documentos
  específicos e o que faremos ao receber. Bloco vazio reprova a montagem.

**Sumário executivo interativo: padrão definitivo da comunicação (Diego, 29/11/2026; modelo visual da caso de referência).**
O Painel Final, o Sumário, as abas `Ev_` e o e-mail usam o mesmo texto, os mesmos valores e as mesmas classificações,
respeitando as decisões por canal. A fonte única é `comunicacao.executivo()`, gravada no cartão da carteira como
`executivo`.
- **Título:** objetivo, sem referência legal. `titulo_executivo` tira o parêntese ou o trecho com tema, artigo ou registro.
- **`apresentacao.situacao`:** o que aconteceu na empresa, compreensível sem conhecer o diagnóstico (60 a 900
  caracteres).
- **`apresentacao.recomendacao`:** exatamente o que fazer para recuperar ou regularizar. Na estimada, o motor acrescenta os
  documentos e o procedimento após o recebimento, se o texto não os trouxer.
- **`documentos[].finalidade`:** para que serve cada documento pedido.
- **Sem os dois campos:** situação e recomendação saem de `apresentacao.cliente`.
- **Sem fundamentação legal:** o aceite recusa dispositivo, tema, registro ou código na situação e na recomendação
  (CLIENTE_TEXTO_TECNICO). A fundamentação fica inteira na aba "Fundamentação técnica", na memória e no fim do e-mail.
- **Empresa já diagnosticada:** os textos podem vir de `2. Diagnóstico/executivo.json`, no formato
  `{"itens": {id: {titulo, tributo_origem, situacao, recomendacao, documentos: [{documento, finalidade}]}}}`. Eles
  prevalecem na apresentação sem alterar o registro selado, valor, classe ou decisão.
- **Bloqueio:** item material sem texto executivo bloqueia a entrega (EXECUTIVO-AUSENTE em `conferir_entrega.py`).
- **Painel:** o painel executivo da candidata fica em `painel/` e lê os módulos do BAT ativo só para leitura. Carteira
  antiga sem `executivo` abre com os campos antigos do cartão.

**Texto ao empresário (`apresentacao.cliente`, P1-28; `scripts/comunicacao.py`).** Todo achado material (aprovado, valor
de R$ 3.000 ou mais, ou a apurar) traz quatro frases em linguagem de empresário, de 25 a 240 caracteres cada e até 700
no total:
`{"o_que": "<o que identificamos>", "por_que": "<por que é oportunidade ou risco>", "como": "<como recuperar ou regularizar>", "acao": "<o que precisamos fazer>"}`.
Sem dispositivo legal, tema, súmula, registro do SPED, campo, código de situação tributária, id interno ou número de
consulta: isso fica na `premissa`, no `fundamento` e na `pendencia`, que formam a fundamentação técnica, separada. O
impacto financeiro, as pendências e os prazos saem do registro e da carteira. O cartão do Painel Final, a grade e as
frentes fora da grade do Sumário e o e-mail ("Cada item em 30 segundos") usam esse texto. A fundamentação técnica vai ao
"Fundamento" do cartão, à aba "Fundamentação técnica" do Sumário e à seção final do e-mail. O aceite da frente recusa
texto ausente, longo ou técnico (`CLIENTE_TEXTO_AUSENTE`, `CLIENTE_TEXTO_LONGO`, `CLIENTE_TEXTO_TECNICO`). Exemplo:
`{"o_que": "A empresa pagou contribuição sobre o imposto estadual incluído no preço das vendas.", "por_que": "A Justiça já decidiu que esse imposto não faz parte do faturamento tributado.", "como": "Corrigindo as declarações dos meses afetados e usando o valor contra tributos futuros.", "acao": "Autorizar a correção das declarações e enviar as notas fiscais de venda do período."}`.

### 2.1 Memória de cálculo (`calculo.memoria`, 2.3.14; `scripts/memoria.py`, `scripts/teto_recuperacao.py`)

Três provas distintas: **existência** (as linhas do acervo; o registrar já confere), **memória** (o valor se reconstrói
linha a linha, por fórmula, a partir da fonte) e **recuperável** (líquido do que já foi aproveitado, dentro do teto da
origem). O motor grava `bases/<id>_memoria.xlsx`: aba `Memoria` autocontida, C6 = valor líquido por fórmula, linhas com
as colunas de entrada (valores) e as derivadas e os tributos (fórmulas), bruto por `SUM`, vencidas e vincendas, valor por
competência e prazo, já aproveitado, controles, origem e monetização. O aceite recalcula as fórmulas gravadas
(`avaliar_pasta`); o 96 e o 98 recalculam do pacote entregue.

```python
calculo={"descricao": "...", "base_coluna": "_t13_base", "aliquota_pis": 0.0165, "aliquota_cofins": 0.076,
 "memoria": {
  "colunas": {"_t13_base": "[Vlr Documento - EFD] * {fator_sem_icms}"},     # toda coluna do valor que não vem da fonte
  "parametros": {"fator_sem_icms": {"valor": 0.8448, "tipo": "dado_da_empresa", "fonte": "2. Diagnóstico/012 - ...xlsx",
                                    "como": "base ÷ valor nas 699 contas já creditadas (CST 50-56)"}},
  "origem": {"vl_pago": {"tipo": "linha", "fonte": "1. Documentos/Dados/darfs.json", "registro": "darfs", "campo": "...",
                         "chave": {"numero_darf": "numero"}}},                   # só papel AP_ da frente
  "aproveitamento": [{"tipo": "escriturado", "descricao": "energia já creditada no F100 de 12/2024 (conta 411030015)",
                      "fonte": "2. Diagnóstico/_Análise das consultas/_base/sped/efd_contrib/F100.parquet",
                      "valor": 99940.10, "competencias": ["2024-12"]}],
  "cruzamento_efd": {"nat_bc_cred": ["04"], "F100": {"tratamento": "deduzido", "motivo": "..."}},
  "recuperacao": {"natureza": "credito_escritural"},                            # ver naturezas abaixo
  "controles": [{"descricao": "M105 base de energia 2025", "fonte": "...M105.parquet", "valor": 1.0, "compara": "base",
                 "relacao": "<="}],
  "contas_verificadas": {"421020034": "2022-2023 pedágio; 2024-2025 multa de trânsito, excluída"},
  "bens": {"classe_coluna": "_classe_bem", "inicio_uso_coluna": "_inicio_uso"},  # crédito sobre o ativo (2.3.16)
  "justificativas": {"multa": "", "estorno": ""}}}
```

- Crédito sobre bem do ativo (fonte de imobilizado, F120/F130, depreciação, 24/48 meses, CFOP x551/x406): cada linha
  leva a classe do bem em `bens.classe_coluna`. Com crédito: `maquina_producao`, `equipamento_producao`,
  `veiculo_producao`, `edificacao_producao`, `benfeitoria_producao`. Sem crédito (sai por exclusão com motivo):
  `veiculo_administrativo`, `movel_escritorio`, `informatica_administrativa`, `eletrodomestico`, `material_consumo`,
  `obra_em_andamento`, `fora_producao`. Edificação e benfeitoria levam `bens.inicio_uso_coluna` (AAAA-MM da conclusão);
  crédito antes do início de uso reprova.

- Expressão: `[coluna]`, `{parametro}`, números com ponto, `"texto"`, `+ - * / ^`, `= <> < > <= >=`, `SE/IF`, `MIN`,
  `MAX`, `ARRED/ROUND`, `ABS`, `E/AND`, `OU/OR`, `NAO/NOT`. A mesma expressão é avaliada em Python e escrita como fórmula.
- Origem (`linha`: casa a linha do papel com a fonte pela `chave`, valor igual ao `campo`; `soma`: soma o `campo` da fonte
  por `chave`, com `filtro` opcional; `documento`: valor lido à mão, até 50 linhas, com `localizador`).
- Naturezas de `recuperacao.natureza`: `repeticao_indebito` e `compensacao` consomem o pagamento (teto de caixa por
  tributo e competência, somando todos os achados; `pago_coluna` opcional, texto ou `{"PIS": col, "COFINS": col}`);
  `credito_escritural`, `ressarcimento`, `saldo_negativo`, `reducao_debito`, `economia_futura` e
  `realizacao_condicionada` não passam pelo teto de pagamento, mas as mesmas linhas não entram em duas oportunidades
  do mesmo tributo sem sobreposição declarada.
- Classe pela prova: `confirmada` só com memória reproduzível, sem parâmetro setorial nem parcela estimada, com
  `controles` contra a fonte oficial (E110, M200/M600, M105, ECF N630/Y570, DCTFWeb, PER/DCOMP, DARF) e fonte de cada
  premissa existente no acervo. `a_apurar` exige `apresentacao.busca = {documento, padroes[], pastas[]}`, e a busca não
  pode achar o arquivo.

Reprova (aceite da frente, 90, 91, 94): `MEMORIA_COLUNA_SEM_FORMULA`, `MEMORIA_DIVERGENTE`, `MEMORIA_FORMULA_INVALIDA`,
`MEMORIA_PARAMETRO_SEM_FONTE|INVALIDO`, `MEMORIA_ORIGEM_AUSENTE|INVALIDA`, `MEMORIA_RECUPERACAO_AUSENTE`,
`MEMORIA_NAO_RECONSTROI`, `MEMORIA_AUSENTE` (pacote anterior), `APROVEITAMENTO_INVALIDO|SEM_FONTE`,
`CRUZAMENTO_EFD_PENDENTE`, `CONTA_SENTIDO_DIFERENTE`, `CREDITO_SOBRE_MULTA`, `CONTABIL_SEM_ESTORNO`, `CONTROLE_DIVERGENTE`,
`IMOBILIZADO_SEM_CLASSIFICACAO|BEM_SEM_DIREITO|OBRA_SEM_INICIO_USO|CREDITO_ANTES_DO_USO`,
`CONFIRMADA_COM_PREMISSA_ESTIMADA|SEM_CONTROLE|SEM_PROVA`, `A_APURAR_SEM_BUSCA`, `TETO_RECUPERACAO_EXCEDIDO`,
`TETO_SEM_PAGAMENTO`, `SOBREPOSICAO_NAO_DECLARADA`. A montagem (98) recusa achado com valor sem memória
(`EVIDENCIA_SEM_MEMORIA`) e o `conferir_evidencia.ps1`, C6 sem fórmula autocontida.

Ressalva do BAT (`apresentacao.ressalva_bat`, 2.3.4; `scripts/ressalvas_bat.py`): achado aprovado sobre consulta que o `manifesto_bat.json` lista em `valores_afetados` traz aqui como a base foi refeita sem o efeito (o que mudou, de onde, com qual papel); sem isso, fica estimado.

Sobreposição (`apresentacao.sobreposicao`, 2.3.0; `scripts/totalizacao.py`): lista de `{"id": "<achado, de qualquer ticket>", "tipo": "integral|parcial|alternativas|mesmo_fato_gerador|saldo_alimenta|ja_aproveitado|complementares|periodos_distintos", "valor_ajuste": <só parcial/ja_aproveitado>, "nota": "..."}`. `integral` = este achado está contido no outro; `parcial` = parte comum de valor conhecido; `alternativas`/`mesmo_fato_gerador`/`saldo_alimenta` = só o maior entra; `complementares`/`periodos_distintos` = somam. Id sem tipo (forma antiga) é "a conciliar" e conta só o maior. Sempre lista, mesmo com um elemento: texto (`"periodos_distintos"`), objeto solto ou objeto sem `tipo` válido são recusados no aceite (2.3.4, SOBREPOSICAO_FORMATO). O teste por ticket aceita id de outro ticket; a junção confere que ele existe. Totais (motor, carteira, painel, e-mail) = bruto → ajustes demonstrados → líquido, pela mesma função. Quando a premissa diz "nunca somada a ele", a sobreposição vai no campo, não só no texto.

Risco sem exposição de caixa (`apresentacao.sem_exposicao`, P1-25): `{"motivo": "<por que não há desembolso, com a fonte>"}` (40 caracteres ou mais), só em risco. O risco sai do bruto e do líquido da totalização única (`totalizacao.totalizar`, `fora_da_soma`) e fica listado à parte, com o valor, na entrega e no e-mail. Ex.: PER sem DCOMP vinculada, cujo indeferimento não gera débito nem multa isolada (STF, Tema 736).

Destino no Sumário (`validar_especificacao.controles_entrega`, 2.2.13). Vale para o aprovado e para a **estimada com valor** (Oportunidade): no modelo Pool, `catalogo` é o **Rótulo exato** do Catálogo do modelo (`modelos.py resolver "<cliente>"` mostra o modelo; a aba Catálogo lista os Rótulos, ex. `PC-067 — ...`); com fonte que tem dinâmica, `evidencia={"tipo":"consulta","aba_origem":<aba da dinâmica>,"celula_valor":"E3","formulas":{"E3":"=GETPIVOTDATA(...)"},"liberar":[],"limpar":[]}` — a célula tem de dar o valor do achado no Excel (`EVIDENCIA_INCOMPLETA` reprova sem `celula_valor`; [fluxo-registro](fluxo-registro.md), "Evidências") (sem dinâmica a evidência documental é automática pela base do achado). A estimada que não tem item no Catálogo ou depende de documento ausente declara `apresentacao.fora_da_grade = "<por que não vai à grade>"`: fica preservada, com valor, metodologia (`premissa`) e o que falta, na aba "Frentes fora da grade" (Pool) ou no quadro de pendentes (SK) — nunca como crédito comprovado e nunca some. Sem um nem outro: `ESTIMADA_SEM_CATALOGO` / `ESTIMADA_SEM_EVIDENCIA` reprovam o aceite da frente. Não crie evidência que a fonte não sustenta.

## 3. `carteira.<id>` e `perspectiva` (`carteira.avaliar_carteira`, `monetizacao.validar`)
```json
{"familia":"RET_CONTRIB","natureza":"pacificado","fundamento":"...","monetizacao":{"via":["compensacao"],"como":"...","condicao":""},
 "prescricao":{"data_limite":"2026-12-31"},"composicao":[{"parcela":"x","valor":100.0,"situacao":"retido_nao_deduzido","prova":"externa"}],
 "perspectiva":{"passado":{"pagamento_menor":0.0,"origem":"nenhum","fonte":"..."},
  "futuro":{"tributo":"PIS/COFINS","via":"compensação","periodicidade":"mensal","competencias":[{"competencia":"2026-04",
   "pago_dinheiro":10.0,"prova_pagamento":{"tipo":"DARF","referencia":"guia"},"compensado":0.0,"origem_compensacao":""}]},
  "outra_via":{"situacao":"inexistente","via":[],"falta":""}}}
```
Pendência: `natureza` fora de `pacificado|nao_pacificado` (este exige grau Alto e via `acao_judicial`); `via` fora de `deducao_escrituracao, compensacao, restituicao, ressarcimento, retificacao_dcomp, saldo_escritural, acao_judicial, economia_futura`; sem `prescricao.data_limite` (salvo `{a_confirmar,documento,criterio}`); `composicao` que não soma o achado (±0,01); `PERSPECTIVA_AUSENTE`. `PERSPECTIVA_INVALIDA`: `passado.origem` fora de `guia_paga|debito_compensado|debito_apurado|imposto_destacado|nenhum|a_verificar`; competências que não são 6 meses consecutivos nem `null`; número negativo; `compensado > 0` sem origem; `outra_via.situacao` fora de `concreta|a_comprovar|inexistente|a_verificar`; `prova_pagamento` fora de `{tipo: DARF|DAE|GPS|extrato|DCTFWeb+DARF, referencia}`. `pago_dinheiro > 0` sem prova: aviso `PAGAMENTO_SEM_PROVA`, não reprova. Via judicial com prazo: `VIA_JUDICIAL_COM_PRAZO`.

## 4. `painel.estrategia_tributos` (`carteira_painel.validar`)
Chave da `carteira.json` do painel:
```json
{"estrategia_tributos":[{"tributo":"PIS/COFINS","conclusao":"...","rotas":[{"id":"R1","itens":["O1"],
  "recursos":[{"id":"S1","liquido":100.0,"provas":["PER/DCOMP"]}],"alocacoes":[{"parcela":"O1_2024-01","recurso":"S1","valor":50.0}]}],
 "pendencias":[{"documento":"extrato","destrava":"saldo livre"}]}]}
```
Reprova: pendência que não é objeto `{documento, destrava}` (texto solto reprova); `liquido` diferente entre rotas; alocação sem recurso, sem `provas`, de parcela não confirmada, negativa, acima da parcela ou recurso excedido.

## 5. Recibo e memória do checklist (`checklist_execucao.verificar_recibo`)
`spec.resultados_checklist.<PONTO>`, gerado por `recibos_checklist.py`:
```json
{"ponto":"RET_FONTE","estado":"sem_achado","universo":120,"avaliadas":120,"criterio":"...","resultado":"...","origens":["098"],
 "evidencias":[{"arquivo":"2. Diagnóstico/x.xlsx","sha256":"...","localizador":"aba"}],
 "memoria":{"arquivo":"2. Diagnóstico/_Análise das consultas/_base/checklist_memoria.json","sha256":"...","localizador":"pontos"}}
```
Memória: `{"pontos":{"P":{estado,universo,avaliadas,criterio,resultado,origens,fontes_universo[],fato,fundamento}}}`.
Reprova: `ponto` ≠ chave; falta `criterio|resultado|origens|evidencias`; `origens` sem os códigos presentes do ponto; prova fora da raiz, inexistente, com sha256 velho ou sem localizador (`fonte_valida`); memória não `.json` ou diferente do recibo; estado fora de `sem_achado|com_achado|pendente_documento|inaplicavel`; `inaplicavel` sem `fato` e `fundamento`; universo ≠ avaliadas ou ≠ `contar_universo(fontes_universo)` (csv, parquet, xlsx com aba no localizador); `pendente_documento` sem `documento` e `trabalho_local_esgotado: true`. Recibo reprovado sobrescreve fechamento automático; `ROTEIRO_<c>` fica sempre aberto.

## 6. Trilha por linha (`conferir_trilhas.verificar`, `reconciliar`)
Item de `triagens_por_linha[]` ou de um JSON em `arquivos_triagem_por_linha[]` (`trilhas_auto.py` grava `_base/trilhas/trilhas_auto.json`):
```json
{"fonte":"2. Diagnóstico/010 - x.xlsx","aba":"Base","cabecalho":1,"arquivo":"2. Diagnóstico/_Análise das consultas/_base/trilhas/a.parquet",
 "coluna_linha":"linha","coluna_destino":"triagem","selecao":{},"sha256_fonte":"...","sha256_trilha":"..."}
```
Aba sem trilha (PRELIMINAR): sha256 da fonte ou da trilha diferente; linha repetida, não numérica ou sem destino; `cabecalho` fora das faixas; total ≠ linhas preenchidas − 1. Duas trilhas para o mesmo `(fonte, aba)`: erro da cobertura inteira. Dinâmica dispensada: nome sem prefixo `base`/`planilha` e todas as abas de origem do cache aprovadas no mesmo arquivo (`origens_dinamicas`).
Destino automático (D-05): aba só com cabeçalho → 0 linhas; Base com achado → `Achado <id>`, `Afastada em <id>`, `Fora do período analisado`, resto pelo ponto; demais abas → ponto fechado cujas `origens` incluem o código do arquivo. Sem isso, a aba fica listada sem trilha.

## 7. Papel de rotina (`rotinas/_comum.gravar`)
`_base/papeis/<rotina>.json`:
```json
{"rotina":"saldo_credor","versao":"1","executada_em":"...","fontes":[{"arquivo":"1. Documentos/x.txt","sha256":"...","registros":["M200"]}],
 "universo":{"descricao":"...","linhas":120,"competencias":["2024-01"],"fontes":[{"arquivo":"rel/x.parquet","localizador":"M200"}]},
 "estado":"sem_ocorrencia","motivo":"...","pontos_checklist":["PIS_APURACAO"],"familias":[],"indicios":[],"papel_xlsx":null,"fundamento":""}
```
`estado`: `sem_ocorrencia|com_indicio|inaplicavel|sem_fonte`. Para o recibo fechar sozinho, `universo.linhas` precisa ser contável: `universo.fontes` (opcional, csv/parquet/xlsx) ou, sem ela, os parquets `_base/sped/*/<REGISTRO>.parquet` dos `registros` das fontes, com soma igual. `com_indicio` espera o analista; `inaplicavel` só fecha com `fundamento`.

## 8. `checklist_conclusoes.json` (em `2. Diagnóstico/_Análise das consultas/`)
```json
{"versao":1,"pontos":{"RET_FONTE":{"estado":"sem_achado","resultado":"...","fato":"","fundamento":"",
  "fontes":[{"arquivo":"rel à raiz","localizador":"aba|id"}],"universo":[{"arquivo":"rel","localizador":"aba"}],
  "documento":"","trabalho_local_esgotado":true}},
 "trilhas":{"Exceções por Item.xlsx":"NCM_EXCECOES","DCTFWeb - x.xlsx|Detalhe":"SITUACAO_FISCAL"}}
```
Só para pontos que exigem julgamento. `universo` é opcional (padrão: fontes contáveis; depois o universo da rotina do ponto). `trilhas` liga planilha sem código no nome a um ponto fechado. Ponto sem conclusão, rotina nem consulta vazia fica ABERTO; nada é fabricado.

## 9. Consultas de apoio `AP_<rotina>`
Chave `AP_x` em `spec.consultas` (`{arquivo,aba_base,coluna_periodo}` apontando para o `papel_xlsx`) não gera ponto `ROTEIRO_` (`checklist_execucao.pontos_de_roteiro`); precisa de estado em `consultas_inventario` (`apoio` sem valor; `analisada` se sustenta achado).

## 10. Fontes que nunca entram com hash
Evidência ou universo nunca apontam para `.md` (`contexto.md`), para o pacote em `saida`, para `104 - *.xlsx`, `105 - *.xlsx` ou `Central/monetizacao_tributos.json`: a Central regrava estes depois do motor (a monetização lê a carteira) e o sha256 envelhece. `recibos_checklist.py` recusa; `fonte_valida` e `arquivos_analise` NÃO barram (regra de uso). Use DCTF, DARF e PER-DCOMP primários e os papéis 098/100/101.

## 11. `julgamento.json` (`montar_especificacao.py`; em `_Análise das consultas/`)
Só as chaves que o analista decide, no mesmo formato da seção 1: `escopo`, `perfil`, `limitacoes`, `consultas` (inclusive `AP_*`), `consultas_nao_analisadas`, `consultas_inventario` (só as declarações), `frentes`, `familias`, `carteira`, `painel`, `arquivos_analise`. O montador completa `versao`, `modo`, `data_analise`, `raiz_cliente` (`../..`), `saida`, `recortes`, `cliente` (0000 das SPED), a proposta de inventário já decidida e `resultados_checklist` (`_base/resultados_checklist.json`); chave do julgamento prevalece. Lista "falta declarar" para a consulta sem estado. 024: `calculo.valor_principal` e `calculo.valor_atualizado` obrigatórios (`scripts/consulta_024.py`; validação prévia reprova sem eles).

## 12. O que o motor exige e não estava escrito (homologação de 24/11/2026)
- `ctx.registrar(..., exclusoes=[...])` é **obrigatório**; sem exclusão, passe `exclusoes=[]`.
- `composicao[].situacao` ∈ `pago_darf, retido_nao_deduzido, credito_nao_tomado, credito_reconhecido, saldo_disponivel, compensado_em_analise, credito_em_analise, compensado_homologado, compensacao_nao_homologada, nao_pago, credito_nao_reconhecido, ja_aproveitado, ja_pedido, prescrito, sem_direito, sobreposto` (`carteira.SITUACOES`); `prova` ∈ `externa|interna|estimativa`.
- `familias.<ID>` `inaplicavel` com `ATIVIDADE_INCOMPATIVEL` (ou outro motivo jurídico) exige `elegibilidade_juridica: {"status": "inelegivel"}`.
- Frente declarada em `frentes[]` (inclusive `imaterial`) **não** liga a consulta: consulta só com frente imaterial vai como `analisada_sem_apontamentos{verificacao}`.
- Janela de 6 meses (`perspectiva.futuro.competencias[]`): por competência `debito_apurado, creditos_utilizados, saldo_anterior, saldo_transportado, a_recolher, pago_dinheiro, compensado, aberto` (`monetizacao.CAMPOS_MES`; ausente = `null`, nunca 0); `pago_dinheiro > 0` exige `prova_pagamento{tipo ∈ DARF|DAE|GPS|GNRE|GA|extrato|DCTFWeb+DARF, referencia}`. **Não monte à mão:** copie `perspectiva_futuro` de `_base/papeis/capacidade_6m.json` (rotina), revisando só `via` e as provas.
- `registrar_e_seguir` exige `perspectiva.motivo` e `perspectiva.retomar_se` e **nenhum** pedido de documento (`apresentacao.documentos: []`): pedido em frente encerrada reprova (`PEDIDO_EM_FRENTE_ENCERRADA`).
- `valor` da 024 = `calculo.valor_principal` + `calculo.selic` (ADR 0001: Selic só do indébito de pagamento efetivo), com `calculo.segregacao_024` de `consulta_024.py` e natureza `nao_pacificado`; exceção só com `calculo.selic_excecao.fundamento` (seção 11).
- Classe técnica: `decisao="aprovado"` (confirmada) quando a prova e o valor estão no acervo e as verificações locais foram feitas; `estimada` exige o dado faltante em `apresentacao.documentos` (a validação prévia avisa estimada sem documento) — exceto frente em `registrar_e_seguir`, que não pede documento: aí a pendência diz o que falta. Débitos exigíveis no SIEF (RSF) sem linha de risco geram aviso.

## 13. `aprendizado.json` (em `_Análise das consultas/`; nunca altera regra compartilhada)
```json
{"versao":1,"itens":[{"tipo":"hipotese_reutilizavel","setor":"CNAE 4930","gatilho":"diesel comprado com alíquota zero e crédito presumido 106",
 "verificacao":"CST/COD_CRED do M105 × janela legal do combustível","fundamento":"LC 192/2022; MP 1.118/2022","resultado":"risco a apurar",
 "reutilizar":"transportadoras com crédito de combustível 2022–2023"}]}
```
`tipo` ∈ `descoberta_cliente` (só deste cliente), `hipotese_reutilizavel`, `metodologia_comprovada`, `regra_homologada` (só com decisão do Diego),
`rotina_candidata` (verificação que pode virar rotina determinística). Sem valor nem nome do cliente fora de `descoberta_cliente`.
`python -I scripts/aprendizado.py consolidar <pastas de cliente> --saida <arquivo>` junta os registros para revisão; promover a
regra ou rotina é decisão do Diego, fora do diagnóstico.
- Indício de rotina sem destino (falso negativo): todo `indicios[].id` de papel `com_indicio` precisa de (a) um achado que cite o id (`AP_<rotina>` sozinho só basta quando a rotina tem um indício), com valor quando o indício traz valor ou com o documento externo em `pendencias`; (b) `julgamento.indicios_descartados["<id>"] = {"motivo": ..., "contraprova": ...}`; ou (c) `julgamento.indicios_pendentes["<id>"] = {"documento": ..., "destrava": ..., "fontes_lidas": [...], "trabalho_local_esgotado": true}`. Fora disso a validação prévia dá ERRO (`INDICIO_SEM_DESTINO`, `INDICIO_SEM_QUANTIFICACAO`, `INDICIO_PENDENCIA_INCOMPLETA`) e o `fechar.py` não conclui.
- Tese com natureza em controvérsia (`references/teses_controvertidas.json`, `situacao: em_controversia`): a linha da carteira que a reconhece (campo `tese` com o id, indício da rotina citado ou texto do fundamento) tem de ser `nao_pacificado`, grau Alto, via com `acao_judicial`; outra natureza é ERRO `TESE_CONTROVERTIDA`. Só o Diego muda a situação da tese.

## 14. Amplitude e inteligência financeira (Diego, 25/11/2026)
- `apresentacao.grau` ∈ Baixo, Médio, Alto, **Muito alto**; não pacificado usa Alto ou Muito alto.
- `apresentacao.impedimento` (hipótese juridicamente impedida): `{"precedente_ou_norma", "questao_decidida", "alcance",
  "distincoes_avaliadas": [...], "argumentos_favoraveis", "argumentos_contrarios"}`; classe é a da prova do valor teórico;
  natureza `nao_pacificado`. No PF: efeito `impedido`, quadro próprio, `canais_padrao` desligado, fora de total e do Termo.
- Totais do PF (`carteira_painel.totais`): `confirmado` e `estimado` só de pacificado; `confirmado_nao_pacificado`,
  `estimado_nao_pacificado` e `impedido` separados.
- Controle `DESCARTE_JURIDICO_SEM_REGISTRO` (pendência): ponto de `references/teses_obrigatorias.json` com estado
  sem_achado/inaplicavel e fundamento jurídico precisa citar o id da Oportunidade registrada.
- `carteira.<id>.analise_economica` (tese não pacificada a partir de R$ 100.000; aviso `ANALISE_ECONOMICA_AUSENTE`):
  entrada e saída de `scripts/analise_economica.py` — premissas com fonte (Selic, custo de capital, probabilidades,
  custos, multas), cenários e resultado. Formato em `references/inteligencia-financeira.md`.

## Contrato estrutural das saídas (2.3.10)

Antes de qualquer regra de conteúdo, o aceite confere a forma de saidas/NN/julgamento.json e checklist.json pelo esquema de scripts/contrato_saida.py: frentes é LISTA de objetos com chave (nunca objeto indexado pela chave); consultas, consultas_inventario (com estado), carteira, familias, indicios_descartados e indicios_pendentes são objetos {id: objeto}; consultas_nao_analisadas é {código: motivo em texto}; limitacoes é lista de textos; triagens_por_linha é lista de objetos com arquivo e aba; checklist.pontos é {ponto: objeto} e trilhas é {arquivo: ponto}. Fora disso o aceite reprova com arquivo e campo, e a junção recusa citando o ticket.
