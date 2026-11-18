# Script 3 — `atualizar-ncm.py` (Sincronizar BASE + Originais com a Master ATUAL)

O comando está no `SKILL.md`.

Rode **depois que o usuário atualizar a Master** ("atualizei a master", "completa os vazios", "preenche os NCMs que faltaram", "sincroniza com a Master"). Ele **NÃO reprocessa as consultas** — só relê o que já existe e sincroniza as 3 cols da Master (Regras Fiscais / Descrição NCM (TIPI) / Analise do Crédito) em DOIS lugares:
1. **BASE** — `000 - Processamento de NCM*.xlsx`.
2. **ARQUIVOS DE ORIGEM** — 010/011/017 (que foram enriquecidos pelo `tabelas-dinamicas` com as 3 cols na frente, na aba "Base").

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
