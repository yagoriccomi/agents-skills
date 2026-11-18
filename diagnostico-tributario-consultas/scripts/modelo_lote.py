r"""Modelo de lote para gravar achados aprovados na planilha do pool (copie para `_Análise das consultas\scripts` e adapte).

Uso:  python modelo_lote.py   (dentro de `2. Diagnóstico\_Análise das consultas`; depois rode gravar_pool_local.ps1)

Cada achado vira uma aba de evidência (`montar`) e uma linha do lote. Regras: numeração O/R contínua na ordem final,
`tabprefixo` com letra (Ev_O1), valor de risco positivo, fonte citando a consulta de origem, sem SELIC, sem dado de
cliente no Git (este modelo não tem nenhum). O gravador não apaga linha: para renumerar, restaure o modelo vazio.
"""
import sys, json, glob, os, openpyxl, warnings
warnings.filterwarnings("ignore")
# diagnostico_evidencia.py vem com a Central, instalada em cada computador; CECAC_SRC aponta para outra pasta src
SRC_CENTRAL = os.environ.get("CECAC_SRC") or os.path.expandvars(r"%LOCALAPPDATA%\CeCAC\src")
if not os.path.isfile(os.path.join(SRC_CENTRAL, "diagnostico_evidencia.py")):
    sys.exit("[ERRO] diagnostico_evidencia.py não está em %s. Instale a Central neste computador ou defina "
             "CECAC_SRC com a pasta src dela." % SRC_CENTRAL)
sys.path.insert(0, SRC_CENTRAL)
from diagnostico_evidencia import montar, brl

POOL = r"P:\1. Diagnostico Tributário - pool\<NOME> - <NNN>\2. Diagnóstico"
PLAN = glob.glob(POOL + r"\Projeto *.xlsx")[0]
cat = {r[1]: r[0] for r in openpyxl.load_workbook(PLAN, read_only=True)["Catálogo"].iter_rows(values_only=True) if r[1]}
wb = openpyxl.Workbook(); wb.remove(wb.active); linhas, evs = [], []


def add(nome, evidencia, item, tipo, esfera, sit, valor, risco, rec):
    montar(wb.create_sheet(nome), evidencia, pasta=POOL)            # aviso de link da consulta de origem não impede gravar
    evs.append({"nome": nome})
    linhas.append({"item": cat[item], "tipo": tipo, "esfera": esfera, "sit": sit, "valor": valor, "risco": risco, "rec": rec, "ev": nome})


# --- exemplo (apague): oportunidade O1
valor = 0.0
add("O1 - <tema curto>", {
    "tipo": "Oportunidade", "numero": 1, "titulo": "<TÍTULO EM CAIXA ALTA>", "subtitulo": "<tributo> · Grau <Baixo|Médio|Alto> · <período>", "valor": valor,
    "oque": "<o que é, em uma frase para o leitor que não acompanhou>",
    "encontramos": "<o achado com números e a consulta de onde vieram>",
    "porque": "<base legal e, na dúvida, a fonte pesquisada>",
    "fazer": "<providência: retificar X, pedir Y, confirmar Z>",
    "calculo": "<fórmula, período, o que ficou fora, sem SELIC>",
    "fonte": "Consulta 000 (<nome da consulta>)",
    "arquivo_origem": glob.glob(POOL + r"\000*.xlsx")[0] if glob.glob(POOL + r"\000*.xlsx") else "", "tabprefixo": "Ev_O1",
    "resumo": {"titulo": "Resumo", "cab": ["Item", "Valor"], "rows": [["Total", valor]], "somar": []},
    "detalhes": [],
}, "PC-020", "Oportunidade", "Administrativo", "<situação identificada: um parágrafo executivo curto>", valor, "Baixo", "<recomendação curta>")

wb.save("ev_lote.xlsx")
json.dump({"evs": evs, "linhas": linhas}, open("lote_gravar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("lote gerado:", [l["ev"] for l in linhas])
