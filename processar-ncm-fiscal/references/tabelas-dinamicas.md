# Script 2 — `tabelas-dinamicas.py` (Tabelas Dinâmicas)

O comando está no `SKILL.md`.

Gera um arquivo ÚNICO **`000 - Tabelas Dinâmicas.xlsx`** na pasta, com **uma aba por consulta** (nomeada pelo **ID da consulta**: `037`, `047`, `865`, …; e a aba `000` do "000 - Processamento de NCM"). Todas as dinâmicas de uma consulta ficam na mesma aba (lado a lado). É um fluxo **separado** do Script 1. **Além** do arquivo único, insere uma **cópia das pivots junto dos dados** de cada consulta (ver "Cópias de verificação" abaixo).

**Pré-requisito:** Windows com Excel instalado (`win32com`/`pywin32`) + `openpyxl`. Em outro ambiente falha com mensagem clara.

Não recebe mais `--arquivo`/`--consulta` — ele **varre a pasta** e processa todas as consultas com perfil que encontrar.

**Perfis** (em `PROFILES`; mapeados por código de arquivo via `CODE_TO_PROFILE`): `000` (lista de NCMs por classificação — **Filtros** Origem + Regras Fiscais; **Linhas** NCM → Descrição NCM (TIPI) → Analise do Crédito; **sem valor** porque a BASE não tem mais Valor), `010` (6 tabelas, incluindo a nova **Tabela3 — CFOP × Vlr Base Cálculo Cofins**), `011` (8 tabelas), `013`, `014`, `016`, `017`→`865`, `019`, `020`, `022`, `023`, `024`, `026`, `064`. Arquivos `038` não têm perfil de tabelas. As pivots das **010/011/017** têm `Regras Fiscais` como FILTRO em TODAS as tabelas (a coluna chega via enriquecimento das fontes). **`hidden_rows`** numa tabela = campos de linha que entram na dinâmica mas com a coluna escondida (o AutoFit preserva o ocultamento).

**O que faz:**
1. Varre a pasta, agrupa os arquivos por código (000/010/011/…).
2. Monta o `000 - Tabelas Dinâmicas.xlsx`: para cada consulta cria uma **aba de dados** (`DADOS_<id>`, oculta) e uma **aba visível** `<id>` para as pivots. **Ordem fixa: a aba de DADOS vem em 1º; a dinâmica em 2º** — para que, ao reprocessar a consulta, o sistema detecte dado na 1ª planilha (a dinâmica nunca é a 1ª aba).
3. Converte colunas de valor para **número** e colunas `DD/MM/AAAA` para **data** na aba de dados.
4. Cria as pivots na aba visível, **lado a lado**, com layout clássico/tabular, rótulos repetidos, **ordenadas por total decrescente** e valores em **`#.##0,00`**. Subtotais conforme a config.
5. **Enriquecimento** (010/011/017) — ver seção abaixo.
6. **Cópias de verificação** (passo 5/5): replica as pivots junto dos dados originais — ver seção abaixo. Desligável com `--sem-copias`.
7. Salva e grava log em `logs/LOG-TABELAS-...`.

**Guard de memória (arquivos grandes):** o enriquecimento in-place usa `openpyxl` em modo write, que carrega TUDO em RAM (~5-10× o tamanho do xlsx comprimido). Em fontes grandes (300-500 MB) **já travou PC inteiro**. Por isso o script tem 2 limites + pré-checagem:
- **`MAX_INPLACE_MB = 50`**: arquivos acima disso vão pro modo **STREAMING** (read_only → write_only, 1 linha por vez, baixa RAM, mas **REESCREVE o arquivo perdendo formatação por célula** — número/data viram valor puro).
- **`ENRICH_HARD_LIMIT_MB = 1000`**: arquivos acima disso **ABORTAM** a fase no pré-flight (a menos que `--force-enriquecer`).
- O pré-flight lista os arquivos grandes ANTES de tentar abrir qualquer um.
- Flags: **`--sem-enriquecer`** pula a fase inteira (pivots de 010/011/017 sem filtro Regras Fiscais); **`--force-enriquecer`** ignora o limite hard.

**Enriquecimento das fontes (consultas 010/011/017) — modifica os originais in-place:** depois que o `processar-ncm.py` gera o(s) `000 - Processamento de NCM*.xlsx` (BASE deduplicada por `(Origem, NCM)`), o `tabelas-dinamicas` faz uma fase de **enriquecimento das fontes** ANTES de montar as pivots:
- **Em TODOS os arquivos de origem** processados (xlsx): renomeia a 1ª aba pra **`Base`**, aplica **AutoFilter** na linha 1, e converte colunas de data (Período, dt_*, etc.) pra **DATA** tipada (`dd/mm/yyyy`).
- **Só nas 010/011/017** (ENRICH_CODES): adicionalmente, insere as 3 colunas (`Regras Fiscais`, `Descrição NCM (TIPI)`, `Analise do Crédito`) como as **3 PRIMEIRAS colunas**, preenchidas via lookup `(Origem, NCM)` na BASE.

Resultado: as pivots **leem direto da `Base`** (sem cross-reference em tempo de pivot). `Regras Fiscais` vira FILTRO em todas as tabelas das 010/011/017 (a coluna está lá na fonte). TIPI/Analise ficam disponíveis na lista de campos (não montadas). O **caminho Power Pivot** (split 011) também só seleciona a coluna `Regras Fiscais` do arquivo (sem merge).

**Pré-requisito:** rodar o `processar-ncm.py` ANTES. Sem o `000` na pasta, as fontes recebem só rename/AutoFilter/tipagem de datas, mas **sem as 3 colunas** — as pivots de 010/011/017 perdem o filtro `Regras Fiscais` (com AVISO). A 038 fica de fora das pivots (sem perfil de dinâmica), mas a fonte 038 ainda recebe rename/AutoFilter/datas/+3-cols (a fonte é normalizada igual). **Idempotente:** detecta o que já está pronto na fonte e não duplica colunas/abas. **Importante:** essa fase modifica os arquivos originais em disco — em fontes grandes (ex.: 011 com 5 arquivos de ~1M linhas cada) é lenta (alguns minutos por arquivo na 1ª vez; re-runs aproveitam a idempotência).

**Campos calculados:** item de `values` pode ser `{"name", "formula", "agg", "number_format"}` — caso da **Alíquota** (010/011): `{"name": "Alíquota PIS COFINS", "formula": "=('Vlr Cofins'+'Vlr PIS')/'Vlr Base Cálculo Cofins'", "agg": "Soma", "number_format": "0,00%"}`. Sai como **porcentagem**.

**Agrupamento de datas (Ano → Trimestre → Mês) + drill-down:** colunas de data (`Período`, `Data Documento`, `Data Final`, `dt_*`, …) usadas em **linhas ou colunas** de uma pivot são agrupadas automaticamente na hierarquia **Anos > Trimestres > Meses**. A pivot abre **colapsada** — só os Anos visíveis; o auditor clica no `+` de um Ano pra abrir os Trimestres, e no `+` de um Trimestre pra abrir os Meses. No log: `hierarquia Anos (Período) > Trimestres (Período) > Meses (Período) > Período` + `drill-down colapsado em 'Anos (...)' (N item(s))`. Tentativas de agrupar **campos de texto** falham com `... object has no attribute 'Group'` (ou `Item.Group`) — é **ruído normal**, só campos de data agrupam; não afeta as pivots.

**Early binding OBRIGATÓRIO pro grouping:** o Excel é aberto via **`gencache.EnsureDispatch`** (early binding), NÃO `DispatchEx`. Motivo: em **late binding** o `pywin32` ignora silenciosamente o array `Periods` do `PivotField.Group` e agrupa **só por Mês** (sem Ano/Trim). Cada pivot também usa **cache próprio** (`PivotCaches().Create` por tabela) — cache compartilhado fazia a 2ª pivot da aba não agrupar. Há **fallback** automático pra `DispatchEx` se o gencache quebrar (sem permissão de escrita em `%LOCALAPPDATA%/Temp/gen_py/`, etc.) — mas aí o log avisa e o grouping degrada pra só Mês. Na 1ª execução numa máquina nova, o gencache gera os wrappers (~30s); depois é rápido.

**SPLIT (consulta com 2+ arquivos, que juntos passam de 1M linhas):** resolvido via **Power Pivot (Modelo de Dados)** no módulo `pp_modelo.py`. Regra automática: **código com 2+ arquivos → Power Pivot** (consolida tudo numa tabela do Modelo, sem o limite de 1M, e as dinâmicas saem OLAP com medidas DAX numa aba só); **com 1 arquivo → caminho padrão** (aba de dados oculta + pivot comum). Já validado em dados reais.

**Cópias de verificação (para conferir junto dos dados):** depois de salvar o arquivo único, as MESMAS pivots de cada consulta são replicadas perto dos dados de origem:
- **1 arquivo `.xlsx`** → as pivots são inseridas **DENTRO do próprio original** (abas novas `<id>` + `_DADOS_<id>` oculta), **sem alterar** os dados/abas que já existem. Reexecução é idempotente (recria as abas injetadas).
- **1 arquivo `.csv`** → cria um **`.xlsx` de mesmo nome** ao lado (CSV não guarda pivot).
- **split (2+ arquivos)** → cria UM **companheiro `"<base> - Dinâmicas.xlsx"`** ao lado (Power Pivot consolidado); **não toca** nos originais do split.
- Os arquivos terminados em `Dinâmicas` e o `.xlsx` "irmão" de um `.csv` são **ignorados** na varredura (não viram fonte). Desligar tudo com **`--sem-copias`** (gera só o arquivo único).

**Configuração das tabelas:** em `PROFILES[<perfil>]["tables"]`. **Só mexa se o usuário pedir.** `[AVISO] coluna não encontrada` no log → mostre os headers disponíveis (matching tolera acento/caixa/`/`/`_`/espaço, não abreviação/typo).

## Script auxiliar — `fix-pivots-dates.py` (best-effort, raramente necessário)

Reaplica o agrupamento **Ano → Trim → Mês** + drill-down em pivots **já geradas**, sem reler dados nem refazer o pipeline. Existe pra consertar saídas **antigas** (geradas antes do Early binding, que vinham só com Mês).

```powershell
python "\\truenas.local\Tools\Script para Processar NCM\fix-pivots-dates.py" --pasta "CAMINHO_DA_PASTA"
python "\\truenas.local\Tools\Script para Processar NCM\fix-pivots-dates.py" --pasta "..." --apenas-agregado
```

**Ressalva importante:** em pivots salvas por uma rodada antiga, o Excel COM costuma tratar o pivot como "stale" → o `Group` vira no-op ou dá `OLE 0x800a01a8 (Object required)`, e **nem sempre conserta**. O **caminho garantido** é simplesmente **re-rodar o `tabelas-dinamicas.py`** (com `--sem-enriquecer` se as fontes já estão enriquecidas) — ele recria as pivots do zero já com Early binding e drill-down. Ou seja: como o `tabelas-dinamicas` atual já sai correto, esse auxiliar é só um atalho que pode ou não funcionar. Isolado por arquivo/pivot e mata Excel órfão no fim.
