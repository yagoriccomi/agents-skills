# Script 1 — `processar-ncm.py` (Consolidação + Master)

O comando está no `SKILL.md`.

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
