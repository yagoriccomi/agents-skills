"""Risco ECF × DCTF × DARF (IRPJ/CSLL) a partir do papel 101 já gerado.

Uso:  python ecf_dctf_darf.py "<2. Diagnóstico>" [--corte AAAAMM]

Lê a aba "IRPJ e CSLL" do 101 e lista os períodos em que o débito da ECF é maior que o declarado na DCTF, com o
principal ainda a pagar = ECF − DARF (positivo, sem multa nem SELIC). Competência anterior ao corte de 5 anos sai.
Período em que a DCTF é zero e não há DARF no extrato (DCTF de 2021 fora da pasta, extrato de pagamentos que só
começa depois) vai para "a conferir", não para risco. Período em que o DARF já cobre o débito da ECF não é dívida: só
retificar a DCTF.
"""
import argparse, datetime, glob, os, re, sys, warnings
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import openpyxl


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main(pasta, corte):
    f = glob.glob(os.path.join(pasta, "101*.xlsx"))[0]
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    ws = [w for w in wb if w.title.startswith("IRPJ")][0]
    linhas = []
    for r in ws.iter_rows(values_only=True):
        if r[0] and isinstance(r[0], str) and re.match(r"^\d{2}/\d{4}$", r[0]):
            mes, cod, trib, fonte, decl, sped, _, pago = r[0], r[1], r[2], r[3], num(r[4]), num(r[5]), r[6], num(r[7])
            if sped > decl + 0.5:
                linhas.append(dict(m=mes[3:] + mes[:2], cod=cod, trib=trib, ecf=sped, dctf=decl, darf=pago))
    risco, conferir, so_dctf = [], [], []
    for x in linhas:
        if x["m"] < corte:
            continue
        falta = round(x["ecf"] - x["darf"], 2)
        if x["darf"] == 0 and x["dctf"] == 0:
            conferir.append(x)
        elif falta <= 10:
            so_dctf.append(x)   # centavos/arredondamento do DARF: não é dívida
        else:
            risco.append((x, falta))
    print("RISCO (ECF − DARF > 0; a DCTF declarou menos):")
    for x, fl in sorted(risco, key=lambda t: t[0]["m"]):
        print(f"  {x['m'][4:]}/{x['m'][:4]} {x['trib']:<5} ECF {x['ecf']:>12,.2f}  DCTF {x['dctf']:>12,.2f}  DARF {x['darf']:>12,.2f}  falta {fl:>12,.2f}")
    print(f"  Total do principal: {sum(fl for _, fl in risco):,.2f}\n")
    print("A CONFERIR (DCTF zero e sem DARF no extrato):")
    for x in conferir:
        print(f"  {x['m'][4:]}/{x['m'][:4]} {x['trib']:<12} ECF {x['ecf']:,.2f}")
    print("\nSÓ RETIFICAR A DCTF (DARF cobre o débito da ECF, ou diferença de até R$ 10):")
    for x in so_dctf:
        print(f"  {x['m'][4:]}/{x['m'][:4]} {x['trib']:<5} ECF {x['ecf']:,.2f} DARF {x['darf']:,.2f}")
    if risco:
        razao = [x["dctf"] / x["ecf"] for x, _ in risco if x["ecf"]]
        print(f"\nRazão DCTF/ECF nos meses de risco: de {min(razao):.2f} a {max(razao):.2f} (≈ 0,20 = DCTF a 1/5 da ECF).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default="")
    a = ap.parse_args()
    hoje = datetime.date.today()
    main(a.pasta, a.corte or (hoje.replace(year=hoje.year - 5) + datetime.timedelta(days=1)).strftime("%Y%m"))
