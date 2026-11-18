# Formato das apurações e tradução de fórmulas

Detalhes do formato das planilhas e da lógica de tradução. Leia se precisar
ajustar o script ou diagnosticar um caso novo.

## Layout dos arquivos de apuração (Sistema MA)

- **Aba única** (ex.: `Gestão Fiscal`).
- **Matriz**: coluna A = rótulo do item; colunas B em diante = **meses**
  (`JAN/2022`, `FEV/2022`, …); linhas = itens da apuração.
- Após o último mês há **uma coluna vazia** (fronteira) e então o **bloco de
  fórmulas/resumo**:
  - `TOTAL` (`=SUM(B:último_mês)` por linha, só em ~20 linhas semânticas);
  - uma coluna vazia;
  - coluna de **rótulos** do resumo (`SI`, `+`, `-`, `SF`, `Pgto`, `=`, `PER`, `Check`);
  - coluna de **fórmulas de referência cruzada** (`=+BJ413`, `=-BH497`, `=SUM(BM132:BM204)`, …).
- No template de origem (Exemplo) esse bloco está nas colunas **BJ, BK, BL, BM**.

## Por que casar por rótulo, não por número de linha

Empresas diferentes têm número de linhas/meses diferentes. Exemplo: "Valor Total
das Receitas" estava na linha **133** no arquivo de Exemplo e na linha **16** no
arquivo de Teste. Copiar a fórmula da linha 133 para a linha 133 do Teste a
colocaria no item errado. Por isso:

- **Linhas**: casadas pelo texto normalizado da coluna A (espaços colapsados).
- **Identidade vs. posição**: a ordem das linhas pode até se inverter entre os
  layouts (ex.: blocos "01/02 Aquisição" e "23. NATUREZA"); como o casamento é
  por rótulo, as referências continuam corretas mesmo assim.

## Regras de tradução de coluna (Exemplo -> Teste)

O "âncora do bloco" = índice do último mês + 1 (a coluna-fronteira vazia).

- Coluna **A** -> A.
- **Primeiro mês (B)** -> primeiro mês do Teste (B). É o saldo inicial: primeiro
  mês -> primeiro mês. Não casa por identidade porque o primeiro mês do Exemplo
  (ex.: ABR/2021) pode nem existir no Teste.
- **Demais meses** -> casados pela **identidade do cabeçalho** (ex.: o último mês
  `FEV/2026` do Exemplo vira a coluna de `FEV/2026` do Teste, mesmo que em letra
  de coluna diferente).
- **Colunas do bloco** (>= âncora) -> deslocadas para o bloco do Teste mantendo o
  mesmo deslocamento. Assim `BJ` (TOTAL) e `BM` (resumo) do Exemplo viram as
  colunas equivalentes logo após o último mês do Teste.

Como o `SUM` do TOTAL termina na coluna-fronteira vazia (`=SUM(B:fronteira)`), o
resultado é idêntico a somar só os meses (a coluna-fronteira é vazia).

## Princípio de segurança

A tradução percorre cada referência da fórmula. Se **qualquer** referência não
resolver (coluna de mês inexistente no Teste, ou linha de rótulo vazio/sem
correspondência), a fórmula inteira é **descartada** e registrada no log como
`[PULADA]`. Nunca grava uma fórmula parcialmente traduzida.

## Casos `[PULADA]` esperados (benignos)

No COFINS de validação, ~6 células foram puladas:

- Marcadores de texto (`SF`, `Check`) em linhas de **rótulo vazio** no template.
- Fórmulas de um resumo secundário em linhas de rótulo vazio.
- Referências a células que **já valem 0 no próprio template** (ex.: `=-BJ250`
  onde `BJ250` é vazia). Como Excel trata célula vazia como 0 em `SUM`/`+`, o
  resultado numérico do consolidado é idêntico ao do template.

O PIS, na validação, saiu **100%** (0 puladas).

## Extração de dados de ajuste (arquivos 061/063 da EFD)

Etapa que roda **depois** da aplicação das fórmulas e **antes** do refino visual
(`aplicar_ajustes` em `consolidar()`). Busca na pasta `Teste` o arquivo de
ajustes de cada imposto e cola as colunas de ajuste à direita do bloco de
fórmulas.

### Mapeamento e localização

- `061 - ...` → aba **PIS**; `063 - ...` → aba **COFINS** (prefixos em `IMPOSTOS`).
- Aceita **.xlsx** e **.csv** (`encontrar_arquivo(..., extensoes=(".xlsx", ".csv"))`).
- São arquivos da **EFD Contribuições** (M100/M110 para PIS; M500/M510 para COFINS),
  com **cabeçalho na linha 1** e ~22 colunas. As 6 colunas de interesse ficam
  no fim (ex.: Q–V), mas a posição é descoberta por nome, não fixada.

### Colunas extraídas (nesta ordem de saída)

`Tipo Ajuste`, `Vlr Ajuste`, `Código Ajuste`, `Número Documento`,
`Descrição Ajuste`, `Data Referência` (constante `CABECALHOS_AJUSTE`).

- **Match exato (normalizado), não substring.** O arquivo tem colunas-isca
  `Vlr Ajuste Crédito` e `Vlr Ajuste Redução` que contêm "Vlr Ajuste"; só a
  igualdade exata (espaços colapsados + casefold) pega a coluna `Vlr Ajuste`
  correta. Uma linha é "cabeçalho" se contém **≥ 2** dos alvos.
- **Varredura contínua com mapeamento dinâmico (não trava no 1º cabeçalho).** Os
  relatórios da EFD são fragmentados: dividem os dados em **várias abas** ou
  **repetem o cabeçalho** várias vezes na mesma planilha (várias tabelinhas). Por
  isso a extração varre tudo linha a linha mantendo um `mapa_coluna_ativo`: cada
  vez que aparece uma linha-cabeçalho, o mapa é **re-ancorado** (inclusive se o
  bloco seguinte estiver em outra ordem de colunas) e as linhas seguintes usam
  esse mapa, até surgir o próximo cabeçalho. Assim nenhum bloco fica para trás,
  independentemente de quebras de página, cabeçalhos repetidos ou troca de aba.
- **Filtro de linhas:** mantém só as linhas com **algum** valor preenchido nas
  colunas-alvo. A maioria das linhas do arquivo traz dados de crédito mas tem as
  colunas de ajuste vazias (ex.: linhas "104 - Estoque", meses sem ajuste) — essas
  são descartadas. Na validação: 63 linhas de dados → **7** linhas de ajuste.
- **Tipos preservados:** `Vlr Ajuste` é convertido para número e recebe o formato
  contábil `#,##0.00` (`_parse_numero_br` aceita pt-BR `1.234,56`). As demais
  colunas ficam como **texto**, preservando códigos com zero à esquerda (`05`),
  números de documento (`12129`) e datas (`11/01/2022`).

### Posicionamento na planilha

- Início = `ultima_coluna_preenchida(ws) + 2` (1 coluna vazia de respiro após o
  bloco de fórmulas). Ex.: dados+fórmulas terminam em BD(56) → bloco começa em
  **BF(58)**.
- Cabeçalhos em **negrito** na linha 1; dados a partir da linha 2. (O auto-fit
  roda depois e ajusta as larguras; a `Descrição Ajuste`, longa, é capada em 80.)

### Leitura robusta dos formatos

- **.xlsx: TODAS as abas, sem `read_only`** (importante): `_ler_linhas_xlsx`
  itera `wb.worksheets` (não só `wb.active`) e concatena tudo num só array, pois a
  EFD pode jogar dados em abas secundárias. E carrega SEM `read_only` porque o
  export declara a dimensão errada (ex.: `A1`); `read_only=True` confiaria nela e
  leria **só 1 linha**. O modo normal varre as células reais.
- **.csv** com detecção de **encoding** (`utf-8-sig` → `latin-1`) e de
  **delimitador** via `csv.Sniffer` (`;`/`,`/tab), com heurística de fallback
  (separador mais frequente). Necessário porque CSV pt-BR costuma usar `;`
  (`_ler_linhas_csv`).

### Fallback visual (não falha)

Se o arquivo **não existir**, ou existir **só com cabeçalho / sem linhas com
dado** (`extrair_ajustes` retorna `[]`), o script **não para**: grava o aviso
`"Aviso: Arquivos de ajustes (061/063) não encontrados ou sem dados para este
período"` (constante `AVISO_AJUSTES`) exatamente na célula onde o cabeçalho
começaria, e segue. O log distingue o motivo ("arquivo não encontrado" vs
"sem dados de ajuste").

## Verificação recomendada após rodar

1. Abrir o `.xlsx` no Excel (recalcula os totais — o script não recalcula).
2. Conferir alguns totais da coluna TOTAL contra a soma dos meses.
3. Revisar as linhas `[PULADA]` do log se o resumo secundário importar.
4. Conferir o bloco de ajustes (`[AJUSTES]` no log): nº de linhas gravadas e a
   coluna de início. Se aparecer o aviso de fallback, checar se o arquivo
   061/063 existe na pasta `Teste` e se realmente tem linhas com ajuste.
