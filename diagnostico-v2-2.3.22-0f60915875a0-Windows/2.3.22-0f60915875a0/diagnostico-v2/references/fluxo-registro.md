# Especificação do cliente e motores A → B → C

Os executáveis ficam em `scripts/` da skill. A especificação, o módulo de recortes,
o modelo preservado, o cache, as decisões e os resultados ficam com o cliente.
Não copiar os dados ou o módulo de recortes de um cliente para o Git da skill.

## Diagnóstico e apresentação independentes

Para um pedido de diagnóstico, concluir as análises aplicáveis da skill e executar somente o primeiro comando. O Python do analista precisa de pandas e openpyxl. A biblioteca grava as bases tabulares sem iniciar o Excel.

```powershell
$py = "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe"
& $py -I "<skill>\scripts\diagnosticar.py" "<cliente>\especificacao.json"
```

A saída informa o caminho de `<saida>/diagnosticos/<versao>`. Cada execução cria uma versão exclusiva. O pacote contém `diagnostico.json`, `achados.json`, `resumo.txt`, parâmetros, módulo de recortes, bases por achado, cópias das consultas lidas e documentos de confronto. O cache compartilhado do cliente é dispensável para a montagem. O estado passa de **em andamento** para **concluído** somente após a gravação dos resultados. Uma exceção registra **falhou**. Uma interrupção abrupta pode deixar a versão em andamento; versões anteriores continuam disponíveis.

Configurar `cliente` e `escopo` na especificação. Na ausência desses campos, o motor registra o nome da pasta raiz e as consultas declaradas. Em `limitacoes`, descrever restrições de cobertura; em `consultas_nao_analisadas`, mapear cada consulta declarada e não lida ao motivo. Declarar arquivos auxiliares de regras em `arquivos_analise` com caminhos relativos. O recorte pode passar `pendencias` como lista de motivos ao registrar um achado. Os totais por categoria e status preservam o potencial pendente. Um diagnóstico concluído pode conter decisões em aberto.

Executar o segundo comando apenas por solicitação explícita, passando a pasta exata da versão. A empacotação das fontes preserva a versão anterior quando cálculos, fontes ou parâmetros mudam.

```powershell
& $py -I "<skill>\scripts\apresentar.py" "<saida>\diagnosticos\<versao>" "<cliente>\layout.json"
```

O layout usa `modelo`, `destino`, `linhas`, `sumario` e opções de apresentação do exemplo abaixo. Os caminhos são relativos à raiz do cliente gravada na versão. Pode ser o mesmo JSON usado no diagnóstico. Definir ou atualizar o mapa `evidencias` por ID no layout quando a aba, célula ou fórmula ainda não estava preparada na análise. As verificações de integridade e igualdade continuam obrigatórias. Repetir o comando cria outra tentativa, inclusive após divergência de valores. O arquivo de saída é o candidato validado dentro da tentativa; a entrega do oficial continua sendo uma ação separada.

`<saida>/apresentacoes/<versao>/estado.json` passa de **aguardando montagem** para **em montagem**, **concluída** ou **falhou**. Cada subpasta de tentativa guarda seu estado, plano, log, erros e arquivos produzidos. A montagem usa o pacote salvo, sem executar os recortes nem consultar o código fiscal atual. Alterações materiais exigem outro diagnóstico para representar a nova análise. Os comandos anteriores de levantamento e montagem continuam disponíveis para registros legados.

## Especificação mínima (dados inteiramente fictícios)

Os nomes de tabelas, colunas e abas abaixo ilustram um modelo; usar os do cliente.
`colunas` usa posições de 1 a N dentro da tabela, não letras da planilha.

```json
{
  "versao": 1,
  "data_analise": "2026-11-09",
  "raiz_cliente": "../..",
  "saida": "_Análise das consultas/montagem",
  "recortes": "_Análise das consultas/montagem/recortes.py",
  "modelo": "BAK/modelo_preservado.xlsm",
  "destino": "Sumário Executivo.xlsm",
  "consultas": {
    "Q": {"arquivo": "consulta.xlsx", "aba_base": "Base", "coluna_periodo": "Periodo"}
  },
  "linhas": [
    {"componentes": ["O1"], "aba": "Op1. Evidência", "item": "Item exato do catálogo",
     "grau": "Baixo", "situacao": "Situação aprovada pelo cliente."}
  ],
  "sumario": {
    "aba": "Sumário Executivo",
    "tabelas": [{"tipo": "Oportunidade", "nome": "TabOportunidades",
      "colunas": {"item": 2, "situacao": 4, "valor": 5, "grau": 7, "base_legal": 8}}]
  },
  "termo": {
    "aba": "Termo de Autorização",
    "blocos": [{"tipo": "Oportunidade", "coluna_cabecalho": "D", "texto_cabecalho": "Oportunidade",
      "coluna_total": "C", "texto_total": "TOTAL ESTIMADO AUTORIZADO",
      "coluna_autorizacao": "G", "coluna_valor": "H"}]
  },
  "abas_remover": [],
  "abas_muito_ocultas": ["Achados", "Painel de Controles"]
}
```

`modelo` deve apontar para uma cópia preservada anterior à montagem, com as tabelas,
fórmulas, catálogo e Termo corretos. Não contornar proteção de catálogo. Evidências
antigas só podem ser removidas por nomes explícitos em `abas_remover`. Linhas
aprovadas devem cobrir exatamente os IDs ativos do registro. Um bloco sem achado
usa modelo sem aquela tabela; o motor recusa preencher com linha fictícia.

## Recortes: contrato do módulo do cliente

```python
def levantar(ctx):
    df = ctx.consulta("Q")  # leitura/cache únicos; corte de cinco anos já aplicado
    elegiveis = df[df["Grupo"] == "A"]
    excluidos = elegiveis[elegiveis["Situacao"] == "Excluir"]
    incluidos = elegiveis[elegiveis["Situacao"] != "Excluir"]
    ctx.registrar(
        id="O1", tipo="Oportunidade", consulta="Q", linhas=incluidos,
        filtros={"Grupo": "A", "Situacao": "diferente de Excluir"},
        exclusoes=[("Motivo documentado pelo analista", excluidos)],
        # Alíquotas artificiais para demonstrar a API; não são regra fiscal.
        calculo={"descricao": "Base × alíquotas do exemplo", "base_coluna": "Base",
                 "aliquota_pis": 0.01, "aliquota_cofins": 0.04},
        evidencia={"tipo": "consulta", "aba_origem": "Análise",
                   "aba_destino": "Op1. Evidência", "celula_valor": "E3",
                   "liberar": [], "limpar": [], "formulas": {}},
        aprovado=None, causa=None, decisao="pendente",
        bloco_m={"status": "conferido", "fonte": "_Análise das consultas/bloco_m.md"})
```

Não alterar os campos originais nem `_linha_origem`/`_competencia`. A inclusão de
coluna derivada é permitida, mas o Excel recusa colisão com campo calculado.
`aprovado` é o valor anterior para conciliação; `decisao` é `aprovado`, `pendente`
ou `cancelado`. Diferença sem causa e confronto do bloco M não documentado ficam
pendentes, mesmo com `decisao=aprovado`. Cancelados mantêm histórico e não somam.
O motor recusa duplicidade e sobreposição de linhas entre achados aprovados do
mesmo tipo/consulta; resolver a sobreposição, sem deslocar valores artificialmente.

Para somar valores já calculados na consulta, usar `pis_coluna` e `cofins_coluna`
no lugar de `base_coluna`/alíquotas. Para outros tributos, `valor_coluna` soma a coluna
do recorte e deixa os campos de PIS/COFINS sem valor. Não passar um valor final avulso. PIS e COFINS
são demonstrados separadamente; o total arredonda a soma original em centavos.
Não criar linha de ajuste para diferenças de arredondamento.

`deducoes` é opcional: cada entrada exige `motivo`, `fonte` local existente,
`competencias`, `condicao`, `pis` e `cofins`. São exclusões documentais efetivas,
nunca diferenças para fechar o aprovado. Na 024, descontar M220/M620 somente nos
meses em que a base da consulta ainda contém o ICMS; essa condição pertence ao
recorte do cliente, não ao motor.

## Estimadas e "a apurar" (regra de 16/11/2026)

`registrar(..., decisao="pendente", apresentacao={...})` leva o achado ao quadro
"Oportunidades estimadas e identificadas — pendentes de validação" do Sumário
(abaixo das tabelas, fora do total confirmado e do Termo) e ao e-mail
(`email-diagnostico-tributario/scripts/estimadas_email.py`). Campos:

| Campo | Uso |
|---|---|
| `classe` | `estimada` (valor ou faixa defensável) ou `a_apurar` (sem estimativa; valor `None`, nunca 0) |
| `titulo`, `periodo` | Linha do Sumário e do e-mail |
| `grau` | `Baixo`/`Médio`/`Alto` pela operação e pelo fundamento, não pela falta de documento |
| `premissa` | Principal premissa (alíquota, carga, enquadramento) com a fonte |
| `pendencia` | O que falta validar |
| `documentos` | `[{"documento": nota/período/documento, "conferir": o que será verificado}]` |
| `faixa` | `[piso, teto]` opcional; o valor estimado precisa estar dentro |
| `subtotais` | `[{"rotulo", "valor"}]` mostrados à parte (ex.: CIAP após o corte) |
| `destrava` | Obrigatório em `a_apurar`: o dado que permite calcular |
| `efeito` | Ex.: aumento de saldo escritural; redução do imposto a recolher |
| `sobreposicao` / `sobreposicao_externa` | IDs ou análise externa que podem ser o mesmo crédito: o item sai de qualquer subtotal conjunto |
| `catalogo` ou `papel_trabalho` | Item do Catálogo; sem ele, o papel de trabalho real e `mapeamento_pendente` |

O motor recusa: estimada aprovada (aprovação é a promoção a confirmado), estimada sem
linhas de origem ou sem memória de cálculo, `a_apurar` com valor/faixa e documento sem
o que conferir. `totais_por_status[tipo].apresentacao` traz o total confirmado, a
contagem e o estimado sem sobreposição (uso interno; o e-mail não soma estimativas).
O layout lista só os confirmados; o quadro de pendentes é montado sem configuração
(`sumario.pendentes` aceita `aba` e `titulo` opcionais).

## Evidências e agrupamentos

`tipo=consulta` copia a aba original com suas dinâmicas e troca apenas a fonte por
uma tabela oculta recortada. `liberar` lista filtros que precisam ser liberados
porque o recorte já foi aplicado na base. `formulas` mapeia célula → fórmula Excel
e documenta a conta ao lado da dinâmica. Preferir GETPIVOTDATA, sem endereço fixo
da linha de total. O motor não cria dinâmica substituta.

`tipo=documental` é para origem realmente sem dinâmica: exige `aba_origem`,
`faixa_origem` e `celula_valor` na evidência de destino. Copia o recorte literal
para A3; `formulas` contém o quadro ilustrativo. Se depender de PDF, preparar o
recorte oficial e incorporar a imagem com o fluxo já documentado em `planilha.md`.
Não substituir uma dinâmica existente por esse modo para simplificar a montagem.

Para agrupar, listar vários IDs em `componentes`, com uma aba de soma própria e
abas distintas em cada `evidencia.aba_destino`. A soma usa cada componente
arredondado em centavos. A origem, o cálculo e a evidência individual permanecem.
`formula_base_legal` pode compor as referências dos componentes na linha agrupada;
conferir que o catálogo/escopo e o texto descrevem todos os produtos e tratamentos.

O Termo é redimensionado pelos textos dos cabeçalhos/totais, preservando suas
fórmulas. Tese judicial de grau Alto recebe Não na autorização administrativa.
Outras escolhas existentes são preservadas; `autorizacao_termo` só deve ser
informada na especificação se essa escolha tiver sido autorizada.

## Validação

O motor exige registro = cada evidência = linha/total do Sumário; uma diferença
encerra a montagem sem substituir o oficial. O conferidor testa o arquivo fora
da pasta do cliente, os vínculos externos, a atualização e o duplo clique.
Conferir também o Termo e o layout no Excel/PDF antes da entrega; a prova numérica
não certifica classificação fiscal nem resolve dúvida jurídica.

Regressões sem Excel: `python -m unittest discover -s tests -p "skill_diagnostico_fluxo_test.py"`.
Integração opt-in, somente dados artificiais em pasta temporária:
`pwsh -NoProfile -File <skill>/evals/fluxo_excel_sintetico.ps1`.

## Camada 2 e carteira na especificação (18/11/2026)

Chaves novas, de análise (entram em `parametros_analise`). Dados fictícios:

```json
"perfil": {"irpj": "lucro_real", "pis_cofins": "cumulativo", "receita_servicos": true, "folha": true},
"familias": {
  "RET_CONTRIB": {"estado": "investigada", "achados": ["RET1"]},
  "PAG_A_MAIOR": {"estado": "sem_achado", "verificacao": {"criterio": "DARF pago x débito declarado, por código e período",
                  "resultado": "sem excesso em 60 meses", "referencia": "papel 101, aba do tributo"}},
  "CRED_ICMS":   {"estado": "inaplicavel", "motivo": {"codigo": "ATIVIDADE_INCOMPATIVEL", "atividade": "serviço sem circulação de mercadoria",
                  "norma": "LC 87/1996, art. 2º"}, "elegibilidade_juridica": {"status": "inelegivel"}}
},
"carteira": {
  "RET1": {"natureza": "pacificado", "fundamento": "norma da retenção e da dedução, em uma linha",
           "monetizacao": {"via": ["deducao_escrituracao"], "como": "abater o saldo das contribuições dos meses seguintes, retificando a escrituração",
                           "absorve_em": "PIS e COFINS"},
           "prescricao": {"primeira_competencia": "2022-11", "data_limite": "2027-12-20"},
           "composicao": [{"parcela": "retenção das notas confirmada pela Receita", "valor": 100.0, "situacao": "retido_nao_deduzido", "prova": "externa"},
                          {"parcela": "retenção já usada em compensação antiga", "valor": 40.0, "situacao": "ja_pedido"}]}
}
```

`familias` cobre todas as famílias do catálogo (`familias.py propor` gera o esqueleto; `listar` mostra os ids).
`carteira.<id>` pode ser informada também dentro de `apresentacao` no `registrar`, com as mesmas chaves; a
especificação prevalece. O valor registrado do achado tem de ser a soma das parcelas que contam (aqui, 100,00).
A coluna de classificação do Sumário e do quadro de pendentes passa a receber "Pacificado" ou "Não pacificado" a
partir da carteira; item não pacificado não pode ir "Sim" no Termo.

## Verificação judicial e estimada na tabela (18/11/2026)

```json
"processos_judiciais": {
  "0000000-00.2024.4.05.0000": {"tribunal": "TRF5, 1º grau", "partes": "empresa x União", "objeto": "exclusão do ISS da base do PIS/COFINS",
    "periodo": "desde 2019", "liminar": "indeferida", "sentenca": "procedente", "recurso": "apelação da União", "transito_em_julgado": false,
    "situacao": "aguarda julgamento da apelação", "inteiro_teor_lido": true, "consultado_em": "2026-11-18"}
},
"carteira": {"TESE1": {"verificacao_judicial": {"estado": "acao_pendente_de_julgamento", "consultado_em": "2026-11-18",
    "fontes": [{"tribunal": "TRF5, 1º grau", "chave": "CNPJ da matriz", "resultado": "consultado"}],
    "processos": ["0000000-00.2024.4.05.0000"], "efeito": "aguardar_transito_em_julgado",
    "proxima_acao": "acompanhar a apelação; não propor nova ação", "limites": "filiais e 2º grau não consultados"}}}
```

Estados e efeitos aceitos estão em `scripts/judicial.py`. A frase da verificação entra sozinha na situação da linha do Sumário e no
quadro de teses do `carteira.md`. Para levar uma estimada à tabela principal, inclua em `linhas` uma linha cujo componente é o achado
estimado, com a sua `evidencias.<ID>`; `autorizacao_termo: "Sim"` nessa linha é recusado.
