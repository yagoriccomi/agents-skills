"""Teste do Tema 69 pelo desconto: o ICMS já foi excluído pelo desconto da NF (ou do CT-e)?

Uso:  python tema69_desconto.py "<2. Diagnóstico>" [--corte AAAAMM] [--saida arquivo.csv]

Fontes, nesta ordem (a consulta pode estar na raiz de `2. Diagnóstico` ou nas subpastas do BAT):
  - 021 (909, C180/C185): aba dinâmica "909"; sem ela, a aba Base agregada por competência;
  - 019 e 020 (901 e 904), só quando a 021 está vazia ou ausente: aba Base agregada por competência;
  - 032 (947, CT-e D200/D201/D205): aba Base agregada por competência.
Por mês: razão desconto/ICMS rateado, quanto do ICMS a base escriturada ainda carrega (resíduo = ICMS − (operacional −
base), se positivo) e a contribuição sobre esse resíduo. Quando o desconto é o ICMS (razão ≈ 1,00), a exclusão já foi
feita e a "Diferença Base" da consulta é falso positivo. Nas 019, 020 e 032 (e na 021 sem coluna de desconto) o desconto
considerado é a redução já feita na base (operacional − base escriturada): é o que de fato tirou ICMS da base.

Só vira oportunidade o mês em que a empresa DEIXOU de excluir (razão < 0,90 e ICMS sem cobertura). Resíduo pequeno em
muitos meses é imaterial (regra: até R$ 3.000 de tributo sai como imaterial).

Sem nenhuma consulta com linhas: estado "sem fonte", código de saída 0 e recibo JSON. Erro de leitura: código 1 e [ERRO].
"""
import argparse, csv, datetime, json, os, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import openpyxl
from localizar import localizar

LIMITE_IMATERIAL = 3000.0
COLUNAS = {
    "periodo": ("Período",),
    "op": ("Vlr Operacional - EFD", "Vlr Operacional - CON", "Vlr Item"),
    "desc": ("Vlr Desconto - CON", "Vlr Desconto Item", "Vlr Desconto"),
    "icms": ("Vlr ICMS Rateio", "Vlr ICMS"),
    "base": ("Vlr Base Cálculo PIS/Cofins", "Vlr Base Cálculo PIS/COFINS"),
    "dif_pis": ("Vlr Diferença PIS",),
    "dif_cofins": ("Vlr Diferença Cofins",),
}


def num(x):
    try:
        return float(x or 0)
    except (TypeError, ValueError):
        return 0.0


def competencia(v):
    if isinstance(v, (datetime.datetime, datetime.date)):
        return v.strftime("%Y%m")
    s = str(v or "").strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%Y"):
        try:
            return datetime.datetime.strptime(s[:19], fmt).strftime("%Y%m")
        except ValueError:
            continue
    return None


def ler_909(caminho, corte):
    """Layout original da 021: aba dinâmica 909 (A período, B operacional, C desconto, D ICMS, E base, H/I diferenças)."""
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    try:
        abas = [w for w in wb if w.title.startswith("909")]
        if not abas:
            return None
        out = []
        # 2.3.16 (caso de referência): a dinâmica pode ter colunas a mais (ex.: "BAT Situação" em B); as colunas de valor são
        # achadas pelo cabeçalho da linha "Período". Sem esse cabeçalho, vale o leiaute original (B, C, D, E, H, I).
        pos = dict(op=1, desc=2, icms=3, base=4, dif_pis=7, dif_cofins=8)
        chaves = dict(op="OPERACIONAL", desc="DESCONTO", icms="ICMS", base="BASE", dif_pis="DIFERENÇA PIS",
                      dif_cofins="DIFERENÇA COFINS")
        for r in abas[0].iter_rows(values_only=True):
            if r and str(r[0] or "").strip() == "Período":
                cab = [str(c or "").upper() for c in r]
                achadas = {k: next((i for i, c in enumerate(cab) if v in c), None) for k, v in chaves.items()}
                if all(achadas[k] is not None for k in ("op", "icms", "base")):
                    pos = {k: (i if i is not None else pos[k]) for k, i in achadas.items()}
                continue
            if r and isinstance(r[0], datetime.datetime) and r[0].strftime("%Y%m") >= corte:
                v = {k: num(r[i]) if i < len(r) else 0.0 for k, i in pos.items()}
                out.append(dict(m=r[0].strftime("%Y%m"), **v))
        return out
    finally:
        wb.close()


def ler_base(caminho, corte, pela_reducao=False):
    """Aba Base agregada por competência. Filtra CST PIS/Cofins 01 e CFOP de faturamento quando as colunas existem
    (mesmo recorte das dinâmicas 909/947). Devolve (meses, desconto_pela_reducao_da_base).
    pela_reducao=True (019, 020, 032): o ICMS pode ter saído da base sem virar desconto; o desconto considerado é a
    redução total já feita na base (operacional − base escriturada), que inclui o desconto comercial do item."""
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    try:
        nome = next((w for w in wb.sheetnames if w.strip().lower() in ("base", "planilha")), None)
        if nome is None:
            raise ValueError(f"{Path(caminho).name}: sem aba Base")
        it = wb[nome].iter_rows(values_only=True)
        cab = [str(c or "").strip() for c in next(it, ())]
        idx = {}
        for k, nomes in COLUNAS.items():
            i = next((cab.index(n) for n in nomes if n in cab), None)
            if i is None and k == "base":
                i = next((j for j, c in enumerate(cab) if c.startswith("Vlr Base Cálculo PIS")), None)
            idx[k] = i
        falta = [k for k in ("periodo", "op", "icms", "base") if idx[k] is None]
        if falta:
            raise ValueError(f"{Path(caminho).name}: colunas ausentes na Base: {', '.join(falta)}")
        i_cst = cab.index("CST PIS/Cofins") if "CST PIS/Cofins" in cab else None
        i_fat = cab.index("CFOP Faturamento") if "CFOP Faturamento" in cab else None
        meses = {}
        for r in it:
            if not r or idx["periodo"] >= len(r):
                continue
            m = competencia(r[idx["periodo"]])
            if not m or m < corte:
                continue
            if i_cst is not None and str(r[i_cst] or "").strip().lstrip("0") != "1":
                continue
            if i_fat is not None and str(r[i_fat] or "").strip().lower() != "faturamento":
                continue
            x = meses.setdefault(m, dict(m=m, op=0.0, desc=0.0, icms=0.0, base=0.0, dif_pis=0.0, dif_cofins=0.0))
            for k in ("op", "desc", "icms", "base", "dif_pis", "dif_cofins"):
                if idx[k] is not None and idx[k] < len(r):
                    x[k] += num(r[idx[k]])
        sem_desc = pela_reducao or idx["desc"] is None
        if sem_desc:
            for x in meses.values():
                x["desc"] = max(0.0, x["op"] - x["base"])
        return [meses[k] for k in sorted(meses)], sem_desc
    finally:
        wb.close()


def fontes(pasta):
    """[(código, Consulta)] na ordem de uso. 019/020 entram só se a 021 estiver vazia ou ausente."""
    escolhidas = []
    c021 = localizar(pasta, "021")
    if c021 and not c021.vazia:
        escolhidas.append(("021", c021))
    else:
        for cod in ("019", "020"):
            c = localizar(pasta, cod)
            if c and not c.vazia:
                escolhidas.append((cod, c))
    c032 = localizar(pasta, "032")
    if c032 and not c032.vazia:
        escolhidas.append(("032", c032))
    return escolhidas


def avaliar(ms):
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
    return tot, linhas, nao_excl


def relatar(cod, ms, corte, tot, linhas, nao_excl, sem_desc):
    n_ok = sum(1 for l in linhas if abs(l[5] - 1) < 0.03)
    print(f"== Consulta {cod}" + (" (desconto considerado = operacional − base escriturada)" if sem_desc else ""))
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


def gravar_csv(dest, linhas):
    with open(dest, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["competencia", "operacional", "desconto", "icms_rateado", "base_escriturada", "razao_desc_icms", "resid_icms", "contrib_resid", "obs"]); w.writerows(linhas)
    print(f"\n(CSV em {dest})")


def main(pasta, corte, saida):
    base_saida = saida or os.path.join(pasta, "_Análise das consultas", "tema69_desconto.csv")
    pode_gravar = os.path.isdir(os.path.dirname(os.path.abspath(base_saida)))
    recibo = dict(estado=None, corte=corte, fontes=[], gerado_em=datetime.datetime.now().isoformat(timespec="seconds"))
    for cod, c in fontes(pasta):
        ms = ler_909(c.abrir, corte) if cod == "021" else None
        sem_desc = False
        if ms is None:
            ms, sem_desc = ler_base(c.abrir, corte, pela_reducao=cod != "021")
        reg = dict(c.registro(), meses=len(ms), desconto_pela_reducao_da_base=sem_desc)
        if not ms:
            reg["estado"] = "sem meses a partir do corte"
            print(f"== Consulta {cod}: sem meses a partir do corte {corte}")
            recibo["fontes"].append(reg)
            continue
        tot, linhas, nao_excl = avaliar(ms)
        relatar(cod, ms, corte, tot, linhas, nao_excl, sem_desc)
        reg.update(estado="deixou de excluir em algum mês" if nao_excl else "exclusão feita em todo o período",
                   meses_nao_excluidos=[m for m, *_ in nao_excl], contribuicao_nao_excluida=round(sum(c for *_, c in nao_excl), 2),
                   contribuicao_residuo=round(tot["contrib_resid"], 2), icms_rateado=round(tot["icms"], 2))
        if pode_gravar:
            # A 021 mantém o nome original do CSV; as demais fontes ganham o código no nome.
            dest = base_saida if cod == "021" else os.path.splitext(base_saida)[0] + f"_{cod}.csv"
            gravar_csv(dest, linhas)
            reg["csv"] = os.path.basename(dest)
        recibo["fontes"].append(reg)
    if not recibo["fontes"]:
        recibo["estado"] = "sem fonte"
        print("ESTADO: SEM_FONTE · nenhuma consulta 021, 019/020 ou 032 com linhas (raiz e subpastas de 2. Diagnóstico). "
              "Teste do desconto não aplicável sem documento de saída com ICMS.")
    elif all(f.get("meses", 0) == 0 for f in recibo["fontes"]):
        recibo["estado"] = "sem meses a partir do corte"
        print(f"ESTADO: SEM_MESES · consultas presentes, nenhuma competência a partir de {corte}")
    else:
        recibo["estado"] = "executado"
        print("ESTADO: EXECUTADO · " + "; ".join(f"{f['codigo']}: {f.get('estado')}" for f in recibo["fontes"]))
    if pode_gravar:
        dest = os.path.splitext(base_saida)[0] + ".json"
        Path(dest).write_text(json.dumps(recibo, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"(recibo em {dest})")
    return recibo


if __name__ == "__main__":
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding="utf-8", errors="backslashreplace")
        except AttributeError:
            print("[AVISO] saída sem UTF-8", file=sys.stderr)
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default="")
    ap.add_argument("--saida", default="")
    a = ap.parse_args()
    corte = a.corte or (datetime.date.today().replace(year=datetime.date.today().year - 5) + datetime.timedelta(days=1)).strftime("%Y%m")
    try:
        main(a.pasta, corte, a.saida)
    except (OSError, ValueError, KeyError, IndexError) as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        sys.exit(1)
