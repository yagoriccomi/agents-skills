---
name: consolidado-pis-e-cofins-fiscal
description: >
  Consolida as apurações de PIS e COFINS do Sistema MA (`004 - … PIS` e `005 - … COFINS` da pasta
  `Teste`) em `000 - Consolidado PIS e COFINS.xlsx`, uma aba por imposto, com o bloco de fórmulas de
  resumo da pasta `Exemplo`, via script Python (openpyxl). ACIONAR quando o usuário digitar
  /consolidado-pis-e-cofins-fiscal ou disser: consolidar PIS e COFINS, consolidar apuração de PIS e COFINS,
  gerar o 000 consolidado, rodar o consolidado PIS COFINS, aplicar as fórmulas BJ a BM, montar a
  planilha consolidada de PIS e COFINS.
---

# consolidado-pis-e-cofins-fiscal — Consolidação de Apuração PIS + COFINS

Pega os dois arquivos de apuração (PIS e COFINS) de uma pasta `Teste`, copia-os
fielmente para um único arquivo consolidado (uma aba por imposto) e aplica, ao
final das colunas de meses, o bloco de fórmulas de resumo extraído dos arquivos
de referência da pasta `Exemplo`.

## REGRA DE OURO

- **Não reescreva o script.** A lógica vive em `scripts/consolidar_pis_cofins.py`
  e foi validada em arquivos reais. Se o usuário pedir uma mudança de regra,
  **edite o script** — não gere variantes ad-hoc no chat.
- **Somente openpyxl.** Nunca adicione `win32com`, `xlwings` ou qualquer
  automação que abra o Excel em segundo plano para forçar recálculo. O arquivo
  gravado contém as fórmulas como texto; **os totais são calculados quando o
  usuário ABRE o arquivo no Excel**. Isso é intencional (mantém o código leve e
  sem dependência do Excel instalado).
- **Casamento por rótulo, nunca por número de linha.** Empresas diferentes têm
  layouts de tamanhos diferentes; a mesma linha semântica ("Valor Total das
  Receitas") aparece em números de linha distintos. O casamento é sempre pelo
  texto da coluna A.
- **Na dúvida, não grave a fórmula.** Se uma referência não puder ser resolvida
  com certeza, o script PULA e registra no log. Para dado fiscal, uma fórmula
  ausente é melhor que uma errada. Não tente "consertar" pulando essa proteção.
- **No Windows, rode pelo PowerShell** e aspas duplas em caminhos com espaço.

## Onde vive o motor (.py)

A lógica fica em **`T:\Script Consolidar PIS e COFINS\consolidar_pis_cofins.py`**
(raiz do projeto — fonte única, FORA da skill, no padrão das demais skills do
usuário). A skill e o `.bat` chamam ESSA cópia; não há cópia dentro da skill.
Se o usuário pedir mudança de regra, **edite esse arquivo na raiz do projeto**.

## Pré-requisitos

- Python com `openpyxl` (`pip install openpyxl`).
- Uma **pasta de dados** contendo exatamente estas duas subpastas:
  - `Exemplo/` — arquivos de referência **com** o bloco de fórmulas (`004 - … PIS.xlsx`, `005 - … COFINS.xlsx`).
  - `Teste/` — arquivos a processar (prefixos `004 -`/`005 -`) e, opcionalmente, os ajustes da EFD (`061 -` → PIS, `063 -` → COFINS, em .xlsx ou .csv).
- Os arquivos de apuração têm o layout do Sistema MA: **colunas = meses**,
  **linhas = itens** (rótulo na coluna A), aba única. Ver
  `references/formato-apuracao.md` para os detalhes do formato, da tradução de
  fórmulas e da extração de ajustes (leia se precisar ajustar a lógica).

## Como executar

Antes de rodar, **confirme com o usuário qual é a pasta de dados** (a que contém
`Exemplo/` e `Teste/`). Então rode o motor da raiz do projeto passando essa
pasta como argumento:

```powershell
python "T:\Script Consolidar PIS e COFINS\consolidar_pis_cofins.py" "C:\caminho\da\pasta\de\dados"
```

Se a pasta de dados já for o diretório atual, o argumento pode ser omitido (o
script usa o CWD). Rode em **primeiro plano** e aguarde o término — não use
background nem polling.

Para o usuário que prefere **duplo-clique**, há um modelo de lançador em
`assets/Consolidar PIS e COFINS.bat`: copie-o para **dentro da pasta de dados**
(a que tem `Exemplo/` e `Teste/`) e dê duplo-clique. Ele processa essa pasta
(entrada e saída do `.xlsx` ali mesmo) e usa o motor `.py` — procurando-o
primeiro ao lado do `.bat` e, se não houver, na raiz do projeto.

## O que o script faz (nessa ordem)

1. **Backup**: copia `Teste/` → `Backup_Teste/` (sobrescreve se já existir).
2. **Cópia fiel**: cada arquivo de `Teste/` vira uma aba (`PIS`, `COFINS`) no
   consolidado — valores, fórmulas, formatos numéricos, fontes, preenchimentos,
   bordas, larguras de coluna, alturas de linha e células mescladas.
3. **Aplicação das fórmulas**: extrai o bloco `BJ..BM` do arquivo de `Exemplo`
   correspondente e o aplica nas abas, **logo após o último mês real** do Teste:
   coluna **TOTAL** (`=SUM(B:último_mês)` por linha) + bloco de resumo (rótulos
   `SI/+/-/SF/Pgto/=/PER/Check` e fórmulas de referência cruzada). Meses são
   re-ancorados ao período do Teste; linhas casadas por rótulo.

## Saídas

- **Na pasta de dados** (onde estão `Exemplo/` e `Teste/`):
  - `000 - [EMPRESA] - Consolidado PIS e COFINS.xlsx` — resultado (abas `PIS`/`COFINS`).
  - `Backup_Teste/` — backup automático da pasta `Teste`.
- **Junto do `.py`** (raiz do projeto, onde mora o motor):
  - `000 - Consolidado - LOG - [EMPRESA] - DD-MM-AAAA_HHhMM.txt` — log da execução,
    nomeado com o cliente e a data/hora (um por execução; centraliza o histórico
    de todos os clientes processados).

## Como interpretar o LOG e reportar ao usuário

Resuma sempre, por imposto, **quantas fórmulas foram aplicadas e quantas foram
puladas**, e liste as puladas. Linhas `[PULADA]` são esperadas quando a célula
do template está em uma linha de **rótulo vazio** ou referencia uma linha que
não existe no Teste — normalmente células de resumo que valem 0 no próprio
template, sem impacto numérico. Oriente o usuário a:

1. **Abrir o arquivo no Excel** para que os totais sejam recalculados (o script
   não recalcula de propósito).
2. Conferir as poucas células do log, se o resumo secundário for relevante.

Não afirme que os números "estão corretos" sem o recálculo do Excel — o script
garante a **estrutura** e a **tradução das fórmulas**, não os valores calculados.
