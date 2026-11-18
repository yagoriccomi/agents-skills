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

## O que esta skill faz

Scripts independentes, todos na pasta `\\truenas.local\Tools\Script para Processar NCM\`:

1. **`processar-ncm.py`** — Consolidação + cruzamento com a Master.
2. **`tabelas-dinamicas.py`** — Tabelas dinâmicas (pivots) nativas do Excel, com agrupamento de datas Ano→Trim→Mês.
3. **`atualizar-ncm.py`** — Sincroniza BASE + arquivos de origem com a Master atual (sem reprocessar consultas).
4. **`fix-pivots-dates.py`** (auxiliar, best-effort) — reaplica o agrupamento de datas em pivots já geradas, sem refazer o pipeline.

A skill **não reimplementa nada** — só chama os scripts versionados na rede, garantindo que todos usem a mesma lógica. **Nunca reescreva os scripts** a menos que o usuário peça explicitamente; se um falhar, reporte o erro cru relevante e aguarde instrução.

## Fluxo

1. Escolha o script pelo pedido (seção "Como decidir o que rodar").
2. Leia a referência do script escolhido (seção "Referências").
3. Rode o comando abaixo, em PowerShell, síncrono.
4. Leia o stdout/log uma vez e devolva o resumo descrito na referência.

## Comandos

### Script 1 — `processar-ncm.py`

**Comando** (roda sobre a **pasta de trabalho**; default é o cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\processar-ncm.py" --pasta "CAMINHO_DA_PASTA"
```
Se você já está no diretório dos arquivos, pode omitir `--pasta` (default `.`). Sempre use **aspas duplas** nos caminhos (a pasta do script tem espaços).

### Script 2 — `tabelas-dinamicas.py`

**Comando** (varre a pasta; default cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\tabelas-dinamicas.py" --pasta "CAMINHO_DA_PASTA"
```

### Script 3 — `atualizar-ncm.py`

**Comando** (varre a pasta; default cwd):
```powershell
python "\\truenas.local\Tools\Script para Processar NCM\atualizar-ncm.py" --pasta "CAMINHO_DA_PASTA"
```

## Como decidir o que rodar (e autodescoberta)

- Pedido de **consolidar / processar NCM / "juntar as consultas" / "gerar o 000 de NCM"** → **Script 1** (`processar-ncm.py --pasta "<cwd>"`). Varre a pasta sozinho.
- Pedido de **tabelas dinâmicas / pivots / "gerar o 000 de tabelas"** → **Script 2** (`tabelas-dinamicas.py --pasta "<cwd>"`). Varre a pasta sozinho.
- Pedido de **"atualizei a master" / "completar os vazios" / "preencher os NCMs que faltaram" / "sincroniza com a Master"** → **Script 3** (`atualizar-ncm.py --pasta "<cwd>"`). Atualiza BASE **E** os arquivos de origem (010/011/017), sem reprocessar as consultas.
- Todos varrem a pasta; nenhum precisa que você indique arquivos individualmente.
- Se o pedido for ambíguo ("roda aqui"), **pergunte** se ele quer o **processamento de NCM** (Script 1 → `000 - Processamento de NCM.xlsx`) ou as **tabelas dinâmicas** (Script 2 → `000 - Tabelas Dinâmicas.xlsx`).

## Referências

- Leia `references/processar-ncm.md` quando for rodar o Script 1 ou montar o resumo dele: colunas por consulta, filtro de Registros, cruzamento com a Master, saída, validações, `--master`.
- Leia `references/tabelas-dinamicas.md` quando for rodar o Script 2, usar `--sem-enriquecer`, `--force-enriquecer` ou `--sem-copias`, lidar com arquivo grande ou split, explicar perfis/pivots, ou quando pivots antigas vierem agrupadas só por Mês (`fix-pivots-dates.py`).
- Leia `references/atualizar-ncm.md` quando for rodar o Script 3 ou montar o resumo dele: lógica por linha, fases, modo STREAMING, atomicidade.
- Leia `references/erros-comuns.md` quando um script falhar, emitir `[AVISO]`/`[ERRO]`/`Permission denied`, ou quando precisar dos detalhes do log.

## O que NÃO fazer

- **Não reescrever/“consertar” os scripts** sem o usuário pedir. São a fonte única da equipe. Se falhar, reporte e aguarde.
- **Não passar `--master`** por iniciativa própria.
- **Não rodar sem aspas duplas** nos caminhos (a pasta do script tem espaços).
- **Não rodar em background nem ficar fazendo polling** — veja a "Regra de ouro": dispara, espera, lê o resultado uma vez.
- **Não pular o resumo final** nem inventar números: se o log não trouxer um contador, diga isso em vez de chutar.
