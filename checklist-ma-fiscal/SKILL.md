---
name: checklist-ma-fiscal
description: >
  Padroniza o `Checklist.xlsx` de XMLs faltantes do Sistema MA pelo script
  `\\truenas.local\Tools\Script Checklist MA\checklist_ma.py`: renomeia pela data de criação, mantém
  só a aba `Listagem XMLs Faltantes`, tipa `Período` como data e cria a aba `Dinâmica` com 2
  PivotTables. ACIONAR quando o usuário digitar /checklist-ma-fiscal ou disser: rodar o checklist,
  processar o checklist, checklist MA, checklist de XMLs, padronizar o checklist, dinâmica do
  checklist, XMLs faltantes, gerar pivot do checklist.
---

# checklist-ma-fiscal — Padronizacao + Tabela Dinamica do Checklist de XMLs (Sistema MA)

## REGRA DE OURO: rode SINCRONO, espere terminar, nao reescreva o script

- **Rode em primeiro plano e aguarde retorno**. Nao dispare em background, nao fique fazendo polling, nao use `sleep` em loop. O Excel via COM e sincrono — espere quieto.
- **Nao reescreva o script Python**. A logica vive em `\\truenas.local\Tools\Script Checklist MA\checklist_ma.py` (network share — fonte unica autoritativa, fora da skill). Se o usuario pedir uma mudanca de regra, edite o script LA — nao gere variantes ad-hoc no chat e nao crie copia local.
- **No Windows, rode pelo PowerShell** (a permissao mais util e `PowerShell(python:*)`). Caminhos com espaco precisam de aspas duplas.

---

## O que esta skill faz

Automatiza o tratamento do arquivo `Checklist.xlsx` exportado do **Sistema MA** (relatorio
de XMLs faltantes), entregando o arquivo pronto para conferencia visual:

1. **Renomeia** `Checklist.xlsx` -> `Checklist_DD-MM-AAAA.xlsx` usando a **data de criacao** do arquivo (Windows `os.path.getctime`). Separadores: traco simples (`-`) entre dia/mes e mes/ano.
2. **Apaga todas as abas** do workbook, **preservando apenas** `Listagem XMLs Faltantes` (a unica aba que importa para a conferencia).
3. **Tipifica a coluna `Período` como DATA**: aplica `NumberFormat = "dd/mm/yyyy"` e converte strings (formatos `dd/mm/aaaa`, `yyyy-mm-dd`, `dd-mm-aaaa`, `dd/mm/aa`, `yyyy/mm/dd`) em datetimes reais — sem isso a PivotTable nao agrupa direito por periodo.
4. **Cria a aba `Dinâmica`** com **2 PivotTables lado a lado** em **Layout Classico** (`InGridDropZones = True` + `RowAxisLayout = Tabular`):
    - **Tabela 1** (`A3`): filtro `Emissão Própria/Terceiros = "P"` (emissao propria).
    - **Tabela 2** (logo depois da 1, com **3 colunas de espaco**): filtro `Emissão Própria/Terceiros = "T"` (terceiros).
    - Em ambas: **Colunas** = `Período` · **Linhas** = `Código Modelo` · **Valores** = `Contagem de Chave Documento`.
    - Titulos em negrito na linha 1 acima de cada tabela.
5. **Salva** o workbook e **abre no Excel** via `os.startfile()` para o usuario conferir.

A aba `Dinâmica` e movida para a 1a posicao do workbook (dashboard primeiro).

---

## Como executar

**Comando padrao** (varre a pasta atual; default `--pasta .`):
```powershell
python "\\truenas.local\Tools\Script Checklist MA\checklist_ma.py" --pasta "."
```

**IMPORTANTE — sempre via UNC, NUNCA por letra de drive.** O script vive em
`\\truenas.local\Tools\Script Checklist MA\checklist_ma.py` (fonte unica autoritativa,
FORA da pasta da skill). Nao referencie por `T:\...` — letras de mapeamento podem mudar
entre maquinas. No Windows, rode pelo PowerShell (Bash interpreta `\\` como escape e
quebra o caminho UNC).

Se o usuario disse `/checklist-ma-fiscal` sem mais nada, rode **exatamente** isso na pasta de
trabalho atual. O script:
- Acha o `Checklist.xlsx` sozinho (busca case-insensitive).
- Renomeia in-place.
- Aplica todas as transformacoes.
- Abre o arquivo no Excel ao final.

**Flags uteis:**
- `--no-open` desliga a abertura automatica do Excel (util em batch/teste).
- `--debug` imprime logs detalhados por etapa (`[STEP]`, `[PIVOT]`, ranges, indices de colunas). Use quando algo falhar e voce precisar identificar exatamente em que ponto.

---

## Casamento tolerante de colunas

O script normaliza headers (lower, sem acento, sem espaco extra) antes de comparar.
Entao as colunas abaixo sao encontradas mesmo com variacoes de caixa/acento:

| Papel na pivot | Coluna esperada |
|---|---|
| Filtro | `Emissão Própria/Terceiros` (valores `P` ou `T`) |
| Colunas | `Período` |
| Linhas | `Código Modelo` |
| Valores (Contagem) | `Chave Documento` |

Se alguma coluna nao for encontrada, o script aborta com a lista de headers
disponiveis para diagnostico.

---

## Resumo a devolver ao usuario apos rodar

Leia o stdout do script e devolva, de forma curta:
- Arquivo renomeado: `Checklist_DD-MM-AAAA.xlsx` (com a data efetiva).
- Numero de abas removidas e quais.
- Linhas de dados na `Listagem XMLs Faltantes`.
- Quantas datas string foram convertidas para data real.
- Pivots criadas (Propria/Terceiros).
- Confirme que o Excel abriu o arquivo.

---

## Erros comuns e como reagir

| Mensagem do script | O que aconteceu | Como reagir |
|---|---|---|
| `Nao encontrei 'Checklist.xlsx' em <pasta>` | Pasta errada ou o arquivo nao foi baixado. | Confirme o `cwd`. Se necessario, peca o caminho da pasta certa. |
| `Planilha 'Listagem XMLs Faltantes' nao encontrada` | O export do Sistema MA veio fora do padrao. | Liste as abas disponiveis (vem no erro) e pergunte ao usuario qual e a correta. |
| `Colunas nao encontradas: [...]` | Header diferente do esperado. | Mostre os headers que vieram no erro; provavelmente a versao do export mudou. **Nao** invente mapeamento sozinho. |
| `Valor 'P'/'T' nao encontrado em 'Emissão Própria/Terceiros'` | Coluna existe mas nao tem nenhum registro do filtro. | Aviso benigno (continua), mas avise o usuario para conferir manualmente. |
| `[Errno 13] Permission denied: '...Checklist...xlsx'` | Arquivo aberto no Excel ou bloqueado por OneDrive. | Peca para fechar o arquivo / pausar sync e rodar de novo. |
| `pywin32 nao instalado` | Falta a dependencia. | Rode `pip install pywin32` no Python do usuario. |

---

## O que NAO fazer

- **Nao reescrever o script** ad-hoc no chat. Edite `\\truenas.local\Tools\Script Checklist MA\checklist_ma.py` se for pra mudar.
- **Nao alterar o padrao do nome** (`Checklist_DD-MM-AAAA.xlsx`, traco simples) — e convencao da equipe.
- **Nao excluir a aba `Listagem XMLs Faltantes`** sob nenhuma hipotese.
- **Nao rodar em background nem ficar relendo log em loop** — o script imprime tudo no stdout de uma vez, leia uma so vez quando voltar.
- **Nao perguntar confirmacao** se o usuario ja disse `/checklist-ma-fiscal` — execute na hora.
