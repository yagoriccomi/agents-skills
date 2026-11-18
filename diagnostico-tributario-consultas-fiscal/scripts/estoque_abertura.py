"""Crédito presumido do estoque de abertura (F150) na virada cumulativo → não cumulativo.

Uso:  python estoque_abertura.py "<pasta do cliente>"

Acha o primeiro mês não cumulativo (consulta 003), confere se há F150 nas EFD-Contribuições a partir dele, lê a H005 de
31/12 anterior (EFD ICMS-IPI) e o estoque contábil (ECF K155, consulta 079). A prévia é estoque contábil × 3,65%
(0,65% PIS + 3,00% COFINS, em 12 parcelas); o valor final depende do inventário por item, da parte comprada de pessoa
jurídica e dos bens sem direito. Estoque só de mercadorias acabadas (produção própria) é prévia mais frágil.
"""
import glob, os, re, sys, warnings
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import openpyxl, pandas as pd


def primeiro_nao_cumulativo(d):
    ws = openpyxl.load_workbook(glob.glob(os.path.join(d, "003*.xlsx"))[0], read_only=True, data_only=True).worksheets[0]
    for r in ws.iter_rows(values_only=True):
        v = [str(x) for x in r if x is not None]
        if len(v) >= 3 and re.match(r"^\d{2}/\d{4}$", v[0]) and v[2].startswith("N") and "cumulativo" in v[2].lower() and not v[2].lower().startswith("cumul"):
            return v[0]
    return None


def main(pasta):
    d = os.path.join(pasta, "2. Diagnóstico"); rb = os.path.join(pasta, "1. Documentos", "ReceitaBX")
    ini = primeiro_nao_cumulativo(d)
    if not ini:
        print("Sem período não cumulativo na 003: F150 não se aplica."); return
    mm, aa = ini.split("/"); print(f"Primeiro mês não cumulativo: {ini}")
    arq = [os.path.join(r, f) for r, _, fs in os.walk(rb) for f in fs]
    efdc = sorted(f for f in arq if os.path.basename(f).startswith("PISCOFINS_") and f.endswith(".txt") and os.path.basename(f).split("_")[1][:6] >= aa + mm)
    n150 = sum(1 for f in efdc for ln in open(f, encoding="latin-1") if ln.startswith("|F150|"))
    print(f"Registros F150 nas EFD-Contribuições desde {ini}: {n150}")
    ano_ant = int(aa) - 1 if mm == "01" else int(aa)
    h005 = []
    for f in arq:
        if re.search(r"SPED-EFD(\(\d+\))?\.txt$", f):
            for ln in open(f, encoding="latin-1"):
                if ln.startswith("|H005|") and ln.split("|")[2].endswith(str(ano_ant)):
                    h005.append((ln.split("|")[2], ln.split("|")[3]))
    print(f"H005 de 31/12/{ano_ant} (data, valor): {h005 or 'não encontrada'}")
    f79 = glob.glob(os.path.join(d, "079*.xlsx"))
    if f79:
        df = pd.read_excel(f79[0], sheet_name="Base"); df["Data Final"] = pd.to_datetime(df["Data Final"])
        e = df[(df["Data Final"] == f"{ano_ant}-12-31") & df["Descrição Conta Societária"].astype(str).str.contains("stoque", case=False)]
        tot = 0.0
        for _, x in e.iterrows():
            print(f"  ECF K155 — {x['Descrição Conta Societária']}: {x['Vlr Saldo Final']:,.2f}"); tot += x["Vlr Saldo Final"]
        print(f"Estoque contábil em 31/12/{ano_ant}: {tot:,.2f} → prévia (3,65%): {tot * 0.0365:,.2f}")
        if n150 == 0:
            print("Sem F150 desde a virada → oportunidade (prévia, grau Médio, PC-130). Explicar na evidência a origem do estoque (revenda, matéria-prima ou produção própria).")
        else:
            print("Há F150: conferir o valor escriturado com a H005/estoque; diferença acima de 5% → a conferir.")
    else:
        print("079 ausente: sem estoque contábil.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
