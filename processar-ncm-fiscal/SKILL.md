---
name: processar-ncm-fiscal
description: >
  Roda os scripts de NCM em \\truenas.local\Tools\Script para Processar NCM\: processar-ncm.py
  consolida as consultas 010, 011, 017 e 038 da pasta atual e gera o "000 - Processamento de NCM"
  cruzado com a Master; tabelas-dinamicas.py enriquece os arquivos de origem e gera o "000 - Tabelas
  Dinâmicas.xlsx"; atualizar-ncm.py completa só os NCMs vazios do 000. ACIONAR quando o usuário
  disser: processar o ncm, consolidar as consultas, juntar 010 011 017 038, gerar o 000 de NCM,
  cruzar com a Master, atualizar a Master de NCM, gerar tabelas dinâmicas, criar pivot, atualizei a
  master, completar os NCMs vazios, roda aqui, processa o que tem na pasta.
---

# Processar NCM — Consolidação + Master + Tabelas Dinâmicas (TrueNAS)

## REGRA DE OURO: execução síncrona — não desperdice tokens

Ao rodar **qualquer** um dos scripts desta skill, execute em **primeiro plano (síncrono) e AGUARDE a conclusão** antes de continuar. Esses scripts podem demorar (arquivos grandes, Excel via COM) — isso é normal, **espere terminar**.

- **NÃO** rode em background; **NÃO** fique fazendo polling; **NÃO** use `sleep` em loop; **NÃO** fique relendo o log repetidamente "pra ver se terminou". Tudo isso queima token à toa e não acelera nada.
- Faça **uma única** chamada de shell que bloqueia até o script retornar. Se precisar, aumente o timeout da chamada — não a fatie em verificações.
- Quando o comando retornar, **aí sim** leia o stdout/log **uma vez** e faça o resumo.
- **No Windows, rode via PowerShell** (não Bash): o caminho UNC `\\truenas.local\...` quebra no Bash, que interpreta `\\` como escape e transforma em `\truenas` (caminho inválido). No PowerShell o `\\` é literal. As permissões já liberam `PowerShell(python:*)` e `Bash(python:*)`, mas o que **funciona** com o UNC é PowerShell.

Em resumo: dispara o script (PowerShell) → espera quieto → lê o resultado quando volta → resume.

---

## O que esta skill faz

Scripts independentes, todos na pasta `\\truenas.local\Tools\Script para Processar NCM\`:

1. **`processar-ncm.py`** — Consolidação + cruzamento com a Master.
2. **`tabelas-dinamicas.py`** — Tabelas dinâmicas (pivots) nativas do Excel, com agrupamento de datas Ano→Trim→Mês.
3. **`atualizar-ncm.py`** — Sincroniza BASE + arquivos de origem com a Master atual (sem reprocessar consultas).
4. **`fix-pivots-dates.py`** (auxiliar, best-effort) — reaplica o agrupamento de datas em pivots já geradas, sem refazer o pipeline.

A skill **não reimplementa nada** — só chama os scripts versionados na rede, garantindo que todos usem a mesma lógica. **Nunca reescreva os scripts** a menos que o usuário peça explicitamente; se um falhar, reporte o erro cru relevante e aguarde instrução.

---

## Script 1 — `processar-ncm.py` (Consolidação + Master)

**Comando** (roda sobre a **pasta de trabalho**; default é o cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\processar-ncm.py" --pasta "CAMINHO_DA_PASTA"
```
Se você já está no diretório dos arquivos, pode omitir `--pasta` (default `.`). Sempre use **aspas duplas** nos caminhos (a pasta do script tem espaços).

**O que faz:**
1. **Varre a pasta** e agrupa os arquivos por código de consulta. Pega TODOS os arquivos cujo nome começa com o código (pode haver vários por consulta — quando o arquivo estourou o limite do Excel e foi dividido; todos são processados juntos):

   | Código | Coluna NCM | Coluna Descrição | Coluna Valor |
   |---|---|---|---|
   | **010** | `NCM` | `Descrição Item` | `Vlr Item` |
   | **011** | `NCM` | `Descrição Item` | `Vlr Item` |
   | **017** | `cod_ncm_0200` | `descr_item_0200` | `c170_vl_item` |
   | **038** | `NCM` | `Descrição Item` | `Vlr Total Produto` |

   Os nomes de coluna são casados de forma **tolerante** (acento, maiúscula, `/`, `_` vs espaço).

   **Filtro de Registros (só mercadoria):** quando o arquivo tem a coluna `Registros` (caso das 010/011 "Todos os Registros"), só entram na tabela de produtos/NCM as linhas cujo código contém **C170 ou C175** (itens de nota de mercadoria — `C100/C170`, `C100/C175`). Consolidações e não-mercadorias são **descartadas**: `C190/C195` (consolidação), `C500/C505` (energia/água/gás), `D100/D105` (transporte), `F100`, `F120`, `A100/A170` (serviço), etc. Arquivos **sem** coluna `Registros` (ex.: 017, já pré-filtrado em C100/C170) **não** são filtrados. O resumo informa quantas linhas foram descartadas.

2. **Consolida** num LOOKUP DEDUPLICADO — 1 linha por par (Origem, NCM) único, nesta ordem:
   `Origem | NCM | Regras Fiscais | Descrição NCM (TIPI) | Analise do Crédito`
   - `Origem` = ID da consulta de onde o NCM veio (037/047/865/307…).
   - Múltiplos itens da mesma consulta com o mesmo NCM viram **uma única linha** (sem repetir).
   - Descrição/Valor **saíram** — não fazem sentido após o dedupe; o `tabelas-dinamicas` usa
     essa BASE só pra puxar a classificação por NCM e enriquecer os arquivos de origem.

3. **Cruza cada NCM com a Master** (na mesma pasta do script): traz os dados (Regras Fiscais etc.), marca `AMBIGUO - verificar` quando há ambiguidade, deixa vazio quando o NCM existe sem dados, e **acumula no apêndice** os NCMs ausentes.

4. **Gera `000 - Processamento de NCM.xlsx`** (aba `BASE`) na pasta de trabalho. **Se passar de 1.000.000 de linhas**, divide em `000 - Processamento de NCM pt1.xlsx`, `pt2.xlsx`, etc.

5. **Atualiza a Master IN-PLACE** (apêndice + remoção de duplicatas vazias), com **backup automático** em `_backups/` antes (mantém só os 2 mais recentes).

**Validações automáticas:**
- Verifica se cada arquivo tem **dados** (não só cabeçalho) — pula e avisa os vazios.
- Verifica se os **4 códigos** estão presentes — se faltar algum, **apenas informa e prossegue** com os que tem.

**`--master`:** o caminho da Master é embutido. **Não passe `--master`** salvo se o usuário pedir uma master alternativa explicitamente.

**Resumo a devolver** (lendo o log/stdout): consultas encontradas (e ausentes), linhas por consulta e total, **linhas descartadas por não serem C170/C175**, quantas cruzaram com a Master, quantas ambíguas, quantos NCMs novos foram ao apêndice, arquivos só com cabeçalho ignorados, e o(s) arquivo(s) de saída gerado(s) (1 ou vários `ptN`).

---

## Script 2 — `tabelas-dinamicas.py` (Tabelas Dinâmicas)

Gera um arquivo ÚNICO **`000 - Tabelas Dinâmicas.xlsx`** na pasta, com **uma aba por consulta** (nomeada pelo **ID da consulta**: `037`, `047`, `865`, …; e a aba `000` do "000 - Processamento de NCM"). Todas as dinâmicas de uma consulta ficam na mesma aba (lado a lado). É um fluxo **separado** do Script 1. **Além** do arquivo único, insere uma **cópia das pivots junto dos dados** de cada consulta (ver "Cópias de verificação" abaixo).

**Pré-requisito:** Windows com Excel instalado (`win32com`/`pywin32`) + `openpyxl`. Em outro ambiente falha com mensagem clara.

**Comando** (varre a pasta; default cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\tabelas-dinamicas.py" --pasta "CAMINHO_DA_PASTA"
```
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

---

## Script 3 — `atualizar-ncm.py` (Sincronizar BASE + Originais com a Master ATUAL)

Rode **depois que o usuário atualizar a Master** ("atualizei a master", "completa os vazios", "preenche os NCMs que faltaram", "sincroniza com a Master"). Ele **NÃO reprocessa as consultas** — só relê o que já existe e sincroniza as 3 cols da Master (Regras Fiscais / Descrição NCM (TIPI) / Analise do Crédito) em DOIS lugares:
1. **BASE** — `000 - Processamento de NCM*.xlsx`.
2. **ARQUIVOS DE ORIGEM** — 010/011/017 (que foram enriquecidos pelo `tabelas-dinamicas` com as 3 cols na frente, na aba "Base").

**Comando** (varre a pasta; default cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\atualizar-ncm.py" --pasta "CAMINHO_DA_PASTA"
```

**Lógica por linha (igual no BASE e nas Origens):**
- **vazia** + Master tem dado → **PREENCHE**.
- **vazia** + Master ambíguo → marca `AMBIGUO - verificar`.
- **vazia** + Master sem dado / NCM fora da Master → permanece vazia.
- **com dado** + Master idêntica → **INTACTA** (não toca).
- **com dado** + Master diferente → **ATUALIZA** (Master é fonte da verdade).
- **com dado** + Master agora vazia/ambígua/missing → **PRESERVA** o que o user tem (não sobrescreve).

**Fases (`[1/4] … [4/4]`):** Master → discover BASE+Origens → atualiza BASE → atualiza Origens (010/011/017). Pra arquivos de origem **> 50 MB** entra em **modo STREAMING** (mesmo padrão do enrich do tabelas-dinamicas — read_only → write_only, baixa RAM, perde formatação por célula). Pra ≤ 50 MB, **in-place** preservando formatação.

**Atomicidade:** BASE/streaming via `.tmp` + `os.replace`. Idempotente: rodar de novo sem mudanças na Master = "sem alterações" (não toca arquivos).

**Resumo a devolver** (por arquivo + GERAL): `preenchidas` (vazia→dado), `atualizadas` (dado mudou), `intactas` (Master igual), `marcadas_ambíguas`, `preservadas` (dado user vs Master vazio/ambíguo), `ainda_vazias` com quebra por motivo (Master vazia / fora da Master / NCM em branco). Log em `logs/LOG-ATUALIZA-NCM-...`.

**`--master`:** embutido (a Master da pasta dos scripts). **Não passe `--master`** salvo pedido explícito.

---

## Script auxiliar — `fix-pivots-dates.py` (best-effort, raramente necessário)

Reaplica o agrupamento **Ano → Trim → Mês** + drill-down em pivots **já geradas**, sem reler dados nem refazer o pipeline. Existe pra consertar saídas **antigas** (geradas antes do Early binding, que vinham só com Mês).

```powershell
python "\\truenas.local\Tools\Script para Processar NCM\fix-pivots-dates.py" --pasta "CAMINHO_DA_PASTA"
python "\\truenas.local\Tools\Script para Processar NCM\fix-pivots-dates.py" --pasta "..." --apenas-agregado
```

**Ressalva importante:** em pivots salvas por uma rodada antiga, o Excel COM costuma tratar o pivot como "stale" → o `Group` vira no-op ou dá `OLE 0x800a01a8 (Object required)`, e **nem sempre conserta**. O **caminho garantido** é simplesmente **re-rodar o `tabelas-dinamicas.py`** (com `--sem-enriquecer` se as fontes já estão enriquecidas) — ele recria as pivots do zero já com Early binding e drill-down. Ou seja: como o `tabelas-dinamicas` atual já sai correto, esse auxiliar é só um atalho que pode ou não funcionar. Isolado por arquivo/pivot e mata Excel órfão no fim.

---

## Como decidir o que rodar (e autodescoberta)

- Pedido de **consolidar / processar NCM / "juntar as consultas" / "gerar o 000 de NCM"** → **Script 1** (`processar-ncm.py --pasta "<cwd>"`). Varre a pasta sozinho.
- Pedido de **tabelas dinâmicas / pivots / "gerar o 000 de tabelas"** → **Script 2** (`tabelas-dinamicas.py --pasta "<cwd>"`). Varre a pasta sozinho.
- Pedido de **"atualizei a master" / "completar os vazios" / "preencher os NCMs que faltaram" / "sincroniza com a Master"** → **Script 3** (`atualizar-ncm.py --pasta "<cwd>"`). Atualiza BASE **E** os arquivos de origem (010/011/017), sem reprocessar as consultas.
- Todos varrem a pasta; nenhum precisa que você indique arquivos individualmente.
- Se o pedido for ambíguo ("roda aqui"), **pergunte** se ele quer o **processamento de NCM** (Script 1 → `000 - Processamento de NCM.xlsx`) ou as **tabelas dinâmicas** (Script 2 → `000 - Tabelas Dinâmicas.xlsx`).

---

## Erros comuns e como reagir

| Mensagem | O que aconteceu | Como reagir |
|---|---|---|
| `Nenhum arquivo das consultas [...] encontrado em <pasta>` | A pasta não tem nenhum arquivo começando com 010/011/017/038. | Confirme que você está na pasta certa (ou passe `--pasta`) e que os arquivos seguem a nomenclatura por código. |
| `[AVISO] <arquivo> (<código>): só cabeçalho, sem dados.` | Arquivo da consulta veio vazio. | Normal — o script pula e segue. Informe ao usuário quais ficaram de fora. |
| `[AVISO] <arquivo> (<código>): colunas não encontradas [...]` | Os nomes NCM/Descrição/Valor não bateram com o header daquele arquivo. | Mostre ao usuário os headers listados no aviso; pode ser arquivo fora do padrão. |
| `[Errno 13] Permission denied: '...Master_Regras_Fiscais.xlsx'` | Master aberta no Excel de alguém. | Peça para fechar a Master e rode de novo. O backup do início já está em `_backups/`. |
| `[Errno 13] Permission denied: '...000 - Processamento de NCM...xlsx'` ou falha no tabelas-dinamicas | Arquivo de saída aberto no Excel. | Peça para fechar o arquivo e rodar de novo. |
| `[ERRO] Execução falhou: ...` + `Backup da Master preservado em: ...` | Erro no meio; backup feito antes. | Cite a linha do erro e o caminho do backup. Não mexa na Master manualmente sem instrução. |

Leia sempre o `.txt` em `\\truenas.local\Tools\Script para Processar NCM\logs\` quando precisar dos detalhes (listas completas de NCMs no apêndice, arquivos ignorados, etc.).

---

## O que NÃO fazer

- **Não reescrever/“consertar” os scripts** sem o usuário pedir. São a fonte única da equipe. Se falhar, reporte e aguarde.
- **Não passar `--master`** por iniciativa própria.
- **Não rodar sem aspas duplas** nos caminhos (a pasta do script tem espaços).
- **Não rodar em background nem ficar fazendo polling** — veja a "Regra de ouro": dispara, espera, lê o resultado uma vez.
- **Não pular o resumo final** nem inventar números: se o log não trouxer um contador, diga isso em vez de chutar.
