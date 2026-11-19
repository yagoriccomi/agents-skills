---
name: across-nf-bebidas-frias-fiscal
description: >
  Cruza Notas Fiscais EFD (xlsx) com arquivo de créditos PIS/COFINS. Adiciona 18 colunas ao arquivo
  de notas: CST PIS, Base PIS, Alíq PIS, Vlr PIS, CST Cofins, Base Cofins, Alíq Cofins, Vlr Cofins,
  Vlr Total Produtos, Aplica, Considera, Validação, IPI, ICMS-ST, FCP-ST, Vlr Ajustado,
  Validação Ajustada e Validação Final. Match por Chave NF-e + Jaccard de descrição (com stopwords
  para embalagem e normalização de hífens/abreviações) + valor (bruto E ajustado por IPI/ICMS-ST).
  Gera também planilha RESUMO com TODAS as linhas do crédito (BATEU/NAO BATEU/CHAVE NAO ENCONTRADA).
  O arquivo original NUNCA é alterado — saída sempre em arquivo separado com prefixo OUTPUT-.
  Usar SEMPRE que o usuário mencionar: créditos PIS/COFINS, Bebidas Frias, arquivo de créditos,
  cruzar notas com créditos, match de NF-e, recuperação de crédito, levar créditos para o arquivo,
  incluir colunas PIS/COFINS, conectar chave da nota com crédito, conciliar notas com créditos,
  ou quando fornecer dois xlsx (um de notas/EFD e um de créditos) pedindo para cruzar.
---

# Cruzamento Notas Fiscais × Créditos PIS/COFINS

## Visão Geral

Workflow em 4 etapas:

1. **Inspecionar** — mapear as colunas corretas nos dois arquivos
2. **Configurar** — ajustar o bloco `CONFIG` no topo do `pipeline.py`
3. **Executar pipeline** — gera arquivo OUTPUT com 18 novas colunas
4. **Gerar resumo** — planilha com TODAS as linhas do crédito e status de conciliação

O pipeline nunca carrega o arquivo inteiro em RAM — processa em streaming linha a linha.
Funciona com arquivos de 1 milhão de linhas ou mais. O arquivo original NUNCA é alterado.

---

## Passo 1 — Inspecionar os Arquivos

```bash
python3 SKILL_DIR/scripts/inspecionar.py \
  --notas    "caminho/Notas.xlsx" \
  --creditos "caminho/Creditos.xlsx"
```

O script imprime os cabeçalhos com letras do Excel e sugere o mapeamento automaticamente.

### Colunas do arquivo de NOTAS (EFD):

| Papel | Nome esperado | Col. típica |
|---|---|---|
| Chave NF-e | "chv_nfe" | Q |
| Descrição do item | "descr_item_0200" | AO |
| Vlr do item | "c170_vl_item" | AW |
| Situação EFD (Considera) | "situacao" | CG |
| CFOP permite crédito (Considera) | "cfop_permite_credito" | BC |

### Colunas do arquivo de CRÉDITOS:

| Papel | Nome esperado | Col. típica |
|---|---|---|
| Chave NF-e | "Chave NF-e" | B |
| Descrição do item | "Descrição Item" | P |
| Vlr Total Produtos | "Vlr Total Produtos" | Y |
| Vlr Desconto | "Vlr Desconto" | AB |
| Vlr ICMS ST | "Vlr ICMS ST" | AC |
| Vlr FCP ST | "Vlr FCP ST" | AD |
| Vlr IPI | "Vlr IPI" | AE |
| CST PIS | "CST PIS" | AF |
| Vlr Base Cálculo PIS | "Vlr Base Cálculo PIS" | AG |
| Alíquota PIS | "Alíquota PIS" | AH |
| Vlr PIS | "Vlr PIS" | AI |
| CST Cofins | "CST Cofins" | AJ |
| Vlr Base Cálculo Cofins | "Vlr Base Cálculo Cofins" | AK |
| Alíquota Cofins | "Alíquota Cofins" | AL |
| Vlr Cofins | "Vlr Cofins" | AM |

---

## Passo 2 — Configurar o Pipeline

Abra `SKILL_DIR/scripts/pipeline.py` e ajuste o bloco `CONFIG` no topo.
O script aceita argumentos de linha de comando: `python3 pipeline.py <notas.xlsx> <output.xlsx>`

```python
# ── CONFIGURAÇÃO ──────────────────────────────────────────────
SRC_NOTAS  = sys.argv[1] if len(sys.argv) > 1 else "Notas.xlsx"
SRC_CRED   = sys.argv[3] if len(sys.argv) > 3 else "Creditos.xlsx"
OUT_FILE   = sys.argv[2] if len(sys.argv) > 2 else "OUTPUT-Notas.xlsx"

N_ORIG_COLS = 86   # ajustar conforme o arquivo

# Letras de coluna no arquivo de NOTAS:
COL_N_CHAVE   = 'Q'
COL_N_DESCR   = 'AO'
COL_N_VLRTOT  = 'AW'
COL_N_SITUAC  = 'CG'
COL_N_CFOP    = 'BC'

# Letras de coluna no arquivo de CRÉDITOS:
COL_C_CHAVE   = 'B'
COL_C_DESCR   = 'P'
COL_C_VLTOT   = 'Y'     # Vlr Total Produtos (valor do item)
COL_C_DESC    = 'AB'    # Desconto
COL_C_ICMSST  = 'AC'    # ICMS-ST
COL_C_FCPST   = 'AD'    # FCP-ST
COL_C_IPI     = 'AE'    # IPI
# (demais colunas PIS/COFINS: AF-AM)
```

> **Calcular novas colunas:** `python3 SKILL_DIR/scripts/inspecionar.py --calc-cols 86`

---

## Passo 3 — Executar

```bash
python3 SKILL_DIR/scripts/pipeline.py "Notas.xlsx" "OUTPUT-Notas.xlsx"
```

O script processa cada aba do arquivo e gera um arquivo de saída com 18 novas colunas.

---

## Passo 4 — Gerar Resumo (opcional)

```bash
python3 SKILL_DIR/scripts/gerar_resumo.py
```

Gera `RESUMO-Creditos.xlsx` com:
- **Aba Detalhe**: todas as linhas do crédito com status BATEU / NAO BATEU / CHAVE NAO ENCONTRADA
- **Aba Resumo Fornecedor**: totais de PIS+COFINS por fornecedor

Requer `openpyxl` (`pip install openpyxl`). Configurar caminhos no bloco CONFIG do script.

---

## Lógica de Match

Para cada linha do arquivo de Notas:

**1. Chave NF-e** — busca no lookup. Chave ausente → Aplica=NAO.

**2. Normalização de descrição:**
- Split por espaços, hífens, barras e `+` (coca-cola → coca + cola)
- Expansão de abreviações (cc → coca cola, dv → del valle, ita → itaipava)
- Remoção de stopwords de embalagem (ml, cx, un, lt, gf, pet, lata, garrafa, etc.)
- Só sobram palavras que identificam o produto (CRYSTAL, HEINEKEN, MONSTER, SPRITE)

Isso evita matches falsos entre produtos diferentes que compartilham termos de embalagem
(ex: AGUA MINERAL 500ML não casa com THEREZOPOLIS 500ML).

**3. Jaccard de descrição (peso 50%):**
```
jaccard = |palavras_notas ∩ palavras_credito| / |palavras_notas ∪ palavras_credito|
```
Regra dura: Jaccard = 0 → Aplica=NAO.

**4. Valor (peso 50%):**
Compara o valor da nota com DOIS valores do crédito e usa o melhor:
- Vlr Total Produtos (valor bruto do item)
- Vlr Ajustado = Produtos + IPI + ICMS-ST + FCP-ST - Desconto

Isso resolve casos onde o c170_vl_item da nota inclui impostos que no crédito estão separados.

Regra dura: diferença de valor > 10% (após ajuste) → Aplica=NAO.

**5. Considera** (independente do match):
- NAO se situação = "Informado EFD-Contribuições C/ Crédito"
- NAO se cfop_permite_credito = "Não"
- SIM caso contrário

**6. Validação Final:**
Calcula duas validações e usa a que ficou mais perto de zero:
- Validação = Vlr Produtos - Vlr Item (para itens sem IPI/ST)
- Validação Ajustada = Vlr Ajustado - Vlr Item (para itens com IPI/ST)
- Validação Final = min(abs(Validação), abs(Valid. Ajustada))

---

## 18 Colunas de Output

| # | Coluna | Conteúdo |
|---|---|---|
| 1 | [OUTPUT] CST PIS | CST PIS do crédito |
| 2 | [OUTPUT] Vlr Base Calculo PIS | Base de cálculo PIS |
| 3 | [OUTPUT] Aliquota PIS | Alíquota PIS |
| 4 | [OUTPUT] Vlr PIS | Valor PIS |
| 5 | [OUTPUT] CST Cofins | CST COFINS do crédito |
| 6 | [OUTPUT] Vlr Base Calculo Cofins | Base de cálculo COFINS |
| 7 | [OUTPUT] Aliquota Cofins | Alíquota COFINS |
| 8 | [OUTPUT] Vlr Cofins | Valor COFINS |
| 9 | [OUTPUT] Vlr Total Produtos | Valor do item no crédito |
| 10 | [OUTPUT] Aplica | SIM se match confirmado, NAO se não casou |
| 11 | [OUTPUT] Considera | SIM se crédito permitido, NAO se bloqueado |
| 12 | [OUTPUT] Validacao | Diferença bruta (Produtos - Item) |
| 13 | [OUTPUT] IPI | IPI do item no crédito |
| 14 | [OUTPUT] ICMS-ST | ICMS-ST do item no crédito |
| 15 | [OUTPUT] FCP-ST | FCP-ST do item no crédito |
| 16 | [OUTPUT] Vlr Ajustado | Produtos + IPI + ICMS-ST + FCP-ST - Desconto |
| 17 | [OUTPUT] Validacao Ajustada | Vlr Ajustado - Vlr Item |
| 18 | [OUTPUT] Validacao Final | Menor entre Validação e Valid. Ajustada |

---

## Ordenação da Saída (4 buckets)

| Ordem | Considera | Aplica | Significado |
|---|---|---|---|
| 1° | SIM | SIM | Crédito válido e confirmado |
| 2° | SIM | NAO | Poderia ter crédito, mas item não casou |
| 3° | NAO | SIM | Item casou, mas situação/CFOP bloqueia |
| 4° | NAO | NAO | Sem crédito por nenhum critério |

---

## Notas Técnicas

- **RAM**: arquivo de Notas nunca entra em memória; lookup de créditos ocupa ~400-500MB.
- **Disco TMP**: ~2GB para buckets temporários (gzip).
- **ZIP64**: suporta XML > 4GB automaticamente.
- **calcChain**: removido para evitar corrupção.
- **Dependências**: `lxml` (pipeline/inspecionar), `openpyxl` (gerar_resumo).
- **Plataforma**: Windows e Linux. Paths de TMP detectados automaticamente.
