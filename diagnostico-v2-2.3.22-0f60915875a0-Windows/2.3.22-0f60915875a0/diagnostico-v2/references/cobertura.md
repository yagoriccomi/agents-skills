# Cobertura: nenhuma consulta ou frente some sem destino

Gate determinístico em `scripts/frentes.py`, chamado por `diagnosticar.py`. Vale para qualquer tributo: o código não conhece
PIS/COFINS, ICMS ou IRPJ; cada consulta declara na especificação do cliente como suas frentes são lidas.

## Três coisas distintas (nunca fundir)

| Dimensão | Quem decide | Onde fica |
|---|---|---|
| **Cobertura**: toda consulta e frente tem destino rastreável | o gate | `achados.json → validacao_cobertura.cobertura`, `diagnostico.json → cobertura` |
| **Validação técnica**: a frente está confirmada | o analista (aprovação do achado) | por frente: `validacao_tecnica.status` (`validada` só para `confirmada`) |
| **Decisão comercial**: o cliente escolheu implementar | o cliente, no Termo | por frente: `decisao_comercial.status` (padrão `nao_decidida`) |

Estados de cobertura: `cobertura_completa`, `cobertura_incompleta`, `cobertura_nao_verificada` (versão anterior ao controle).
`cobertura_completa` **não promove estimada a confirmada** e não é decisão comercial.

## Sem cobertura completa: PRELIMINAR, NÃO VALIDADO

O diagnóstico e o Sumário continuam saindo, mas identificados:
- **Sumário Excel**: faixa vermelha na linha 8 (`B8:I8`) com o texto `PRELIMINAR — NÃO VALIDADO · …`, cabeçalho de impressão, cor da aba e
  nome definido `Cobertura_Estado`. O mesmo no **Termo** (linha 2). `montar.ps1` reprova a montagem se a linha reservada estiver ocupada ou se a faixa
  não for gravada; `conferir_evidencia.ps1` reprova o arquivo que declara cobertura incompleta e não tem a faixa.
- **E-mail**: assunto `[PRELIMINAR — NÃO VALIDADO]` e faixa antes da seção 1; `conferir_comunicacao.py` (skill de e-mail) barra valor estimado
  apresentado como crédito confirmado/disponível e subtotal conjunto de estimativas.
- `PRELIMINAR - NAO VALIDADO.txt` na tentativa de apresentação, `conferencia.json → cobertura` e aviso no terminal.
- O Termo só leva oportunidades confirmadas; estimadas e "a apurar" ficam fora dele.

## Descoberta de consultas (inventário do renomeador)

O catálogo vem do `$Mapa` do `Renomear.ps1` (`references/catalogo_consultas.json`, atualizado por `scripts/catalogo_consultas.py`).
A varredura espelha o renomeador: pasta `2. Diagnóstico` + só as subpastas `ICMS E IPI`, `IRPJ E CSLL` e `PIS E COFINS`; extensões
`.xls .xlsx .xlsm .xlsb .csv`; nome começando pelo código do catálogo (`NNN - …` ou `NNN, NNN - …`). Não é consulta: arquivo sem código do catálogo
(`Situação Fiscal`, `Exceções por Item`, notas de abastecimento), locks `~$`, `BAK`, `consultas vazias`, `_Análise das consultas`, `PERDCOMP`.
Consulta descoberta e não classificada gera `CONSULTA_NAO_CLASSIFICADA` (ver inventário automático). `"descoberta_consultas": null` desliga a varredura e deixa a cobertura incompleta.

## Inventário automático: identificado, lido e analisado são coisas diferentes

`scripts/inventario_auto.py` só lê e sugere. Três planos que nunca se fundem:

| Plano | Estados | Quem decide |
|---|---|---|
| **Identificado** | arquivo na pasta com código do catálogo | a descoberta (regras do renomeador) |
| **Lido** (fato do arquivo) | `lido_com_dados`, `lido_sem_dados`, `ilegivel`, `nao_lida_formato` | a leitura (somente leitura, sempre fecha o arquivo) |
| **Analisado** (decisão) | `analisada`, `analisada_sem_apontamentos`, `parcial`, `nao_executada`, `apoio`, `inaplicavel` | o analista |

**Abrir o arquivo, ter dados ou não ter dados não torna a consulta analisada.** Consulta identificada e lida sem classificação do analista vira
`CONSULTA_NAO_CLASSIFICADA` (categoria `lida_nao_analisada`); `ilegivel` vira `CONSULTA_ILEGIVEL`, com o motivo, e a declaração do analista não a sustenta.
Consulta lida pelos recortes (`consultas` da especificação) entra como `lida`: se gerou achado, as frentes têm destino; se não gerou, `CONSULTA_NAO_CLASSIFICADA`.
O analista não declara `lida`. `consultas_esperadas` (opcional) lista os códigos do perfil: ausente da pasta e sem `nao_executada`/`inaplicavel` gera `CONSULTA_ESPERADA_AUSENTE`.

Cautela conhecida: os arquivos do MA declaram dimensão `A1` mesmo com milhares de linhas; a leitura ignora essa tag (regressão coberta por teste).

### Três coberturas, nunca fundidas
- `cobertura_de_arquivos`: toda consulta identificada foi lida e nenhuma está ilegível ou sem leitor.
- `cobertura_do_checklist`: toda consulta foi classificada e toda frente tem destino.
- validação técnica: por frente (`validada` só para `confirmada`); decisão comercial: por frente, no Termo.
`cobertura` (geral) só é `cobertura_completa` quando as duas primeiras estão completas e não há outra pendência.

Categoria por consulta (uma palavra): `ilegivel`, `nao_executada`, `parcial`, `analisada`, `analisada_sem_apontamentos`, `apoio`, `inaplicavel`, `lida_nao_analisada`.

Proposta de inventário para o analista (não grava nada): `python -I scripts/inventario_auto.py "<pasta do cliente>" [especificacao.json] > consultas_inventario.proposta.json`.

## Modo não estrito: análises independentes seguem

`diagnosticar.py` avalia a cobertura com `estrito=False`: violação de contrato numa consulta ou frente vira pendência (`CONTRATO_INVALIDO`, `EXTRATOR_FALHOU`)
e **as demais consultas continuam**, com a versão preliminar. A função em modo estrito (padrão) continua levantando `ValueError`, para validar a especificação e nos testes.

## Conferência obrigatória do Termo e do e-mail

- `apresentar.py` chama `conferir_termo.py`: o Termo precisa listar exatamente as confirmadas, com os valores do registro, total igual à soma das linhas "Sim",
  nenhuma estimada ou "a apurar" e, sem cobertura completa, a faixa. Falha reprova a apresentação.
- **Nenhuma linha do Termo nasce autorizada** (nem por grau de risco, nem pelo padrão do modelo). O padrão é "Não" e significa "sem decisão expressa registrada"
  (provisório), não rejeição. "Sim" exige, no layout, `autorizacao_termo: "Sim"` e `decisao_autorizacao {por, data AAAA-MM-DD, referencia}`;
  sem isso a montagem recusa (`TERMO-AUTORIZACAO-SEM-DECISAO`) e a conferência reprova o arquivo (`TERMO-SIM-SEM-DECISAO-EXPRESSA`).
  Tese judicial (grau Alto) nunca entra na autorização administrativa (`TERMO-ALTO-NAO-AUTORIZAVEL`).
- O e-mail final só vira HTML por `md_para_html.py --pacote <versão> [--termo … --montagem …]`, que roda `conferir_comunicacao.py` antes. `--rascunho` gera HTML
  marcado "RASCUNHO NÃO CONFERIDO — não enviar".

## Destinos e motivos estruturados (sem varredura de palavras)

`confirmada` · `estimada` · `a_apurar` · `risco` (exigem `achado_id` registrado e coerente) · `descartada` · `imaterial` · `inaplicavel`.

Descarte e inaplicabilidade exigem `motivo.codigo` e os campos que o código pede. O texto livre (`detalhe`) é sempre aceito e nunca é analisado.

| Código | Campos obrigatórios |
|---|---|
| `REQUISITO_LEGAL_AUSENTE` | `norma`, `requisito`; exige `elegibilidade_juridica.status = inelegivel` |
| `DUPLICIDADE_COMPROVADA` | `referencia` (achado, EFD, consulta ou linha) |
| `FORA_DO_PRAZO` | `competencias` (lista) ou `data_corte` |
| `REGIME_INCOMPATIVEL` | `regime`, `periodo` |
| `ATIVIDADE_INCOMPATIVEL` | `atividade`, `norma`; exige inelegível |

**Falta de documento não tem código de descarte.** Sem prova, o destino é `estimada` (com premissa) ou `a_apurar` (com o dado que destrava).
`imaterial` exige `valor_preliminar <= materialidade.limite` (padrão R$ 3.000, configurável) e a frente permanece no registro de auditoria.

## Estados de consulta (`consultas_inventario`)

| Estado | Exige | Efeito |
|---|---|---|
| `analisada` | frente ou achado | cada frente precisa de destino |
| `analisada_sem_apontamentos` | `verificacao {criterio, resultado, referencia}` | barrada se a consulta mostra frente com valor |
| `apoio` | `papel` (regime, apuracao, pagamento, razao, dre, cadastro, cruzamento, inventario) | barrada se mostrar frente com valor |
| `lida` | automático (consulta lida pelos recortes) | sem achado: `CONSULTA_NAO_CLASSIFICADA`; com achado: frentes com destino |
| `parcial` | `pendente.descricao` | bloqueia a cobertura completa |
| `nao_executada` | `motivo_execucao.codigo` (arquivo_vazio, nao_gerada_no_ma, aguardando_cliente, aguardando_documento, fora_do_escopo_acordado) | bloqueia a cobertura completa |
| `inaplicavel` | `motivo` estruturado (regime, atividade ou requisito legal) | — |

## Extratores de frentes

- `achados` (padrão): as frentes são os achados registrados da consulta; o destino vem de `status`/`apresentacao.classe`.
- `tabela`: lê uma aba-síntese da consulta, somente leitura (ex.: 096, aba `7. Oportunidades`, uma frente por linha).

## Compatibilidade

Chaves novas da especificação são opcionais e entram em `parametros_analise`. Campos novos em `achados.json`
(`validacao_cobertura`) e `diagnostico.json` (`cobertura`, `cobertura_pendencias`). Nenhum campo existente muda de significado.
Versões sem `validacao_cobertura` valem como `cobertura_nao_verificada`.

## Testes

`python -I -m unittest discover -s tests -v` (dados sintéticos; inclui a regressão da 096).

## Camada 2: famílias de oportunidade e carteira (18/11/2026)

O gate de consultas e frentes não vê o que nenhuma consulta mostra. Duas conferências se somam a ele, pelo mesmo caminho
(pendência deixa `cobertura` incompleta e a versão sai PRELIMINAR; nada muda nos campos existentes):

- **Famílias** (`scripts/familias.py`, catálogo em `references/familias_oportunidades.json`): cada família recebe estado em
  `familias` na especificação. `investigada` (com `achados`), `sem_achado` (com `verificacao {criterio, resultado, referencia}`),
  `inaplicavel` (com `motivo` estruturado, os mesmos códigos acima) ou `nao_investigada` (com `pendente {descricao, destrava}`;
  sempre bloqueia). Toda oportunidade ativa pertence a uma família. Registro em `validacao_cobertura.investigacao` e
  `validacao_cobertura.cobertura_da_investigacao`.
- **Carteira** (`scripts/carteira.py`): cada oportunidade ativa informa natureza, fundamento, monetização, prazo e, nas
  famílias que exigem, a composição do valor. Registro em `achados.json → carteira`, `carteira.json` e `carteira.md` da
  versão, e em `validacao_cobertura.cobertura_da_carteira`.

Pendências novas: `INVESTIGACAO_NAO_REGISTRADA`, `FAMILIA_SEM_ESTADO`, `FAMILIA_NAO_INVESTIGADA`, `FAMILIA_SEM_VERIFICACAO`,
`FAMILIA_ACHADO_INEXISTENTE`, `FAMILIA_ESTADO_INCOERENTE`, `ACHADO_SEM_FAMILIA`, `CARTEIRA_SEM_NATUREZA`,
`CARTEIRA_SEM_FUNDAMENTO`, `CARTEIRA_SEM_MONETIZACAO`, `CARTEIRA_SEM_PRAZO`, `COMPOSICAO_AUSENTE`, `COMPOSICAO_NAO_FECHA`,
`REALIZACAO_CONDICIONADA_SEM_CONDICAO`, `CONFIRMADA_COM_PARCELA_ESTIMADA`, `ECONOMIA_FUTURA_NO_TOTAL`.

Especificação antiga, sem `familias`, vale como investigação não registrada: gere o esqueleto com
`python -I scripts/familias.py propor "<especificacao.json>"`. Versão gravada antes deste controle não tem `carteira` e
`conferir_entrega.py` a recusa para entrega.

Pendências da verificação judicial (`scripts/judicial.py`): `VERIFICACAO_JUDICIAL_AUSENTE`, `VERIFICACAO_JUDICIAL_SEM_FONTE`,
`VERIFICACAO_JUDICIAL_SEM_PROCESSO`, `VERIFICACAO_JUDICIAL_SEM_EFEITO`, `OBJETO_NAO_CONFIRMADO_NO_INTEIRO_TEOR`,
`NENHUMA_ACAO_SEM_CONSULTA`, `NENHUMA_ACAO_SEM_LIMITES`, `PROCESSO_NAO_REGISTRADO`, `COMPENSACAO_ANTES_DO_TRANSITO`.
`pesquisa_inconclusiva` registrada com o motivo não é pendência: vira aviso e a recomendação fica provisória.

## Triagem de monetização (19/11/2026)
`scripts/monetizacao.py`, chamado por `carteira.py`: cada oportunidade ativa (exceto economia futura) traz
`carteira.<id>.perspectiva` (passado, últimos 6 meses por tributo e via, outra via) e recebe `esforco` (`aprofundar`, `checagem_pontual`,
`registrar_e_seguir`) e `monetizacao` (`demonstrada`, `a_verificar`, `sem_perspectiva`). Registro em
`carteira.itens[].perspectiva` e `carteira.totais.monetizacao` (identificado, com via demonstrada, a verificar, sem perspectiva,
prazo máximo, janelas usadas e defasagem). Não altera classe, natureza, valor nem destino de frente. Pendências novas, pelo mesmo caminho da carteira:
`PERSPECTIVA_AUSENTE`, `PERSPECTIVA_INVALIDA`, `CHECAGEM_SEM_VERIFICACAO`, `REGISTRO_SEM_MOTIVO`, `PEDIDO_EM_FRENTE_ENCERRADA`.
