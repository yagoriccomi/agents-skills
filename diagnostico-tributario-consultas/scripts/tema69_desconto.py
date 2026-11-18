"""Teste do Tema 69 na 909: o ICMS já foi excluído pelo desconto da NF?

Uso:  python tema69_desconto.py "<2. Diagnóstico>" [--corte AAAAMM] [--saida arquivo.csv]

Por mês (aba "909" da consulta 021): razão desconto/ICMS rateado, quanto do ICMS a base escriturada ainda carrega
(resíduo = ICMS − (operacional − base), se positivo) e a contribuição sobre esse resíduo. Quando o desconto é o ICMS
(razão ≈ 1,00), a exclusão já foi feita e a "Diferença Base" da consulta é falso positivo.

Só vira oportunidade o mês em que a empresa DEIXOU de excluir (razão < 0,90 e ICMS sem cobertura). Resíduo pequeno em
muitos meses é imaterial (regra: até R$ 3.000 de tributo sai como imaterial).
"""
import argparse, csv, datetime, glob, os, sys, warnings
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import openpyxl

LIMITE_IMATERIAL = 3000.0


def ler(pasta, corte):
    f = glob.glob(os.path.join(pasta, "021*.xlsx"))[0]
    ws = [w for w in openpyxl.load_workbook(f, read_only=True, data_only=True) if w.title.startswith("909")][0]
    out = []
    for r in ws.iter_rows(values_only=True):
        if isinstance(r[0], datetime.datetime) and r[0].strftime("%Y%m") >= corte:
            op, desc, icms, base, dpis, dcof = r[1] or 0, r[2] or 0, r[3] or 0, r[4] or 0, r[7] or 0, r[8] or 0
            out.append(dict(m=r[0].strftime("%Y%m"), op=op, desc=desc, icms=icms, base=base, dif_pis=dpis, dif_cofins=dcof))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default="")
    ap.add_argument("--saida", default="")
    a = ap.parse_args()
    corte = a.corte or (datetime.date.today().replace(year=datetime.date.today().year - 5) + datetime.timedelta(days=1)).strftime("%Y%m")
    ms = ler(a.pasta, corte)
    if not ms:
        sys.exit("909 sem meses a partir do corte " + corte)
    tot = dict(icms=0.0, resid=0.0, contrib_resid=0.0, contrib_nao_excl=0.0, cheio=0.0)
    linhas, nao_excl = [], []
    for x in ms:
        razao = x["desc"] / x["icms"] if x["icms"] else 1.0
        resid = max(0.0, x["icms"] - (x["op"] - x["base"]))
        dif = x["dif_pis"] + x["dif_cofins"]
        frac = resid / x["icms"] if x["icms"] else 0.0
        contrib = dif * frac
        deixou = razao < 0.90 and x["icms"] > 0
        if deixou:
            nao_excl.append((x["m"], razao, x["icms"] - x["desc"], dif * (1 - razao)))
        tot["icms"] += x["icms"]; tot["resid"] += resid; tot["contrib_resid"] += contrib; tot["cheio"] += dif
        linhas.append([x["m"], round(x["op"], 2), round(x["desc"], 2), round(x["icms"], 2), round(x["base"], 2), round(razao, 3), round(resid, 2), round(contrib, 2), "deixou de excluir" if deixou else ""])
    n_ok = sum(1 for l in linhas if abs(l[5] - 1) < 0.03)
    print(f"Meses analisados (a partir de {corte}): {len(ms)}")
    print(f"Meses com desconto ≈ ICMS (|razão−1| < 3%): {n_ok}")
    print(f"ICMS rateado total: {tot['icms']:,.2f} | resíduo na base: {tot['resid']:,.2f}")
    print(f"'Diferença Base' da consulta (contribuição cheia): {tot['cheio']:,.2f}  <- falso positivo se o desconto é o ICMS")
    print(f"Contribuição sobre o resíduo: {tot['contrib_resid']:,.2f}  ({'imaterial' if tot['contrib_resid'] <= LIMITE_IMATERIAL else 'material, mas só informativo'}: com desconto ≈ ICMS o resíduo vem de outros ajustes da base, não de ICMS esquecido)")
    if nao_excl:
        print("\nMeses em que a empresa deixou de excluir (razão desconto/ICMS < 0,90) — possível oportunidade:")
        for m, r, ic, c in nao_excl:
            print(f"  {m}: razão {r:.2f}, ICMS sem cobertura {ic:,.2f}, contribuição ≈ {c:,.2f}")
        print(f"  Total ≈ {sum(c for *_, c in nao_excl):,.2f}")
    else:
        print("\nNenhum mês com razão < 0,90: a exclusão está feita em todo o período. Registrar em Pendências, sem linha.")
    dest = a.saida or os.path.join(a.pasta, "_Análise das consultas", "tema69_desconto.csv")
    if os.path.isdir(os.path.dirname(dest)):
        with open(dest, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";"); w.writerow(["competencia", "operacional", "desconto", "icms_rateado", "base_escriturada", "razao_desc_icms", "resid_icms", "contrib_resid", "obs"]); w.writerows(linhas)
        print(f"\n(CSV em {dest})")
