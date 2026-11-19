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
    """Primeiro mês com regime 1 (não cumulativo) ou 3 (ambos) na aba Base da 003 (CNPJ | Período | Regime ...)."""
    wb = openpyxl.load_workbook(glob.glob(os.path.join(d, "003*.xlsx"))[0], read_only=True, data_only=True)
    ws = wb["Base"] if "Base" in wb.sheetnames else wb.worksheets[0]
    achou = []
    for r in ws.iter_rows(values_only=True):
        if len(r) < 3 or r[1] is None or r[2] is None:
            continue
        p, reg = r[1], str(r[2]).strip()
        if hasattr(p, "strftime"):
            p = p.strftime("%m/%Y")
        if not re.match(r"^\d{2}/\d{4}$", str(p)):
            continue
        if reg[:1] in ("1", "3"):
            achou.append((str(p)[3:] + str(p)[:2], str(p), reg[:1]))
    if not achou:
        return None
    achou.sort()
    return achou[0][1]


def receita_nao_cumulativa(rb, aa_mm):
    """Há base de M210/M610 em código não cumulativo (COD_CONT que não começa em 5) a partir do mês?
    Regime 'ambos' (0110 = 3) SEM receita não cumulativa não é virada: o F150 não se aplica."""
    tot = 0.0
    for r, _, fs in os.walk(rb):
        for f in fs:
            if not (f.startswith("PISCOFINS_") and f.endswith(".txt")) or f.split("_")[1][:6] < aa_mm:
                continue
            for ln in open(os.path.join(r, f), encoding="latin-1"):
                if ln.startswith(("|M210|", "|M610|")):
                    p = ln.split("|")
                    if len(p) > 4 and not p[2].startswith("5"):
                        try:
                            tot += float(p[4].replace(",", "."))
                        except ValueError:
                            pass
    return tot


def main(pasta):
    d = os.path.join(pasta, "2. Diagnóstico"); rb = os.path.join(pasta, "1. Documentos", "ReceitaBX")
    ini = primeiro_nao_cumulativo(d)
    if not ini:
        print("Sem período não cumulativo na 003: F150 não se aplica."); return
    mm, aa = ini.split("/"); print(f"Primeiro mês não cumulativo (ou 'ambos') na 003: {ini}")
    bc = receita_nao_cumulativa(rb, aa + mm)
    if bc <= 0:
        print("0110 muda para não cumulativo/ambos, mas M210/M610 não têm base não cumulativa desde essa competência: "
              "sem virada efetiva, o F150 não se aplica (art. 11 Lei 10.637 / art. 12 Lei 10.833). Conferir 071/DCTF e a receita real."); return
    print(f"Base não cumulativa (M210+M610) desde {ini}: R$ {bc:,.2f}")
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
