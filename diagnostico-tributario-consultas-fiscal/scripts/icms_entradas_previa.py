"""Prévia de crédito de ICMS em entradas sem crédito (consulta 036) pela taxa histórica da própria empresa.

Uso:  python icms_entradas_previa.py "<2. Diagnóstico>" [--corte AAAAMM] [--teto 0.0395] [--saida arquivo.xlsx]

Candidatos: itens de matéria-prima/revenda com CST ICMS 00, CFOP 1101/2101 e ICMS zerado na 036 ("Bloqueia Crédito - GIA" = N).
Taxa histórica = ICMS creditado ÷ valor do item nas notas da EFD de entradas (034) em que o mesmo código de item (na falta,
o mesmo fornecedor) teve crédito, limitada ao teto de 3,95% (ICMS no crédito do Simples, CSOSN 101). O regime do
fornecedor vem das colunas das consultas 073 e 081 (a 001 só traz a própria empresa). Sem XML o resultado é prévia (Médio).
"""
import argparse, datetime, glob, os, sys, warnings
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd


def regimes(d):
    partes = []
    for pre in ("073", "081"):
        g = glob.glob(os.path.join(d, pre + "*.xlsx"))
        if g:
            x = pd.ExcelFile(g[0]); df = x.parse("Base" if "Base" in x.sheet_names else x.sheet_names[0])
            if "Regime Tributário" in df:
                partes.append(df[["CNPJ Participante", "Regime Tributário"]])
    if not partes:
        return pd.Series(dtype=object, name="regime")
    r = pd.concat(partes).dropna(); r["cnpj"] = r["CNPJ Participante"].astype("int64")
    return r.groupby("cnpj")["Regime Tributário"].agg(lambda s: s.value_counts().index[0]).rename("regime")


def main(pasta, corte, teto, saida):
    d = pasta if glob.glob(os.path.join(pasta, "036*.xlsx")) else os.path.join(pasta, "ICMS e IPI")
    s = pd.read_excel(glob.glob(os.path.join(d, "036*.xlsx"))[0], sheet_name="Base"); s["Período"] = pd.to_datetime(s["Período"])
    x = s[(s["Bloqueia Crédito - GIA"] == "N") & (s["CST ICMS"] == 0) & (s["Tipo Item"].str[:2].isin(["01", "00"])) & (s["CFOP"].isin([1101, 2101])) & (s["Período"] >= pd.Timestamp(corte + "01"))].copy()
    x["cnpj"] = x["CNPJ Participante"].astype("int64")
    reg = regimes(pasta)
    x = x.merge(reg, left_on="cnpj", right_index=True, how="left"); x["regime"] = x.regime.fillna("não identificado")
    b = pd.read_excel(glob.glob(os.path.join(d, "034*.xlsx"))[0], sheet_name="Base"); b = b[b["Registros"].astype(str).str.startswith("C100")]
    b["cnpj"] = b["CNPJ/CPF Participante"].fillna(0).astype("int64"); c = b[b["Vlr ICMS"] > 0]
    ti = c.groupby("Código Item").apply(lambda g: g["Vlr ICMS"].sum() / g["Vlr Item"].sum(), include_groups=False).rename("t_item")
    tf = c.groupby("cnpj").apply(lambda g: g["Vlr ICMS"].sum() / g["Vlr Item"].sum(), include_groups=False).rename("t_forn")
    x = x.merge(ti, left_on="Código Item", right_index=True, how="left").merge(tf, left_on="cnpj", right_index=True, how="left")
    x["taxa_bruta"] = x.t_item.fillna(x.t_forn); x["taxa"] = x.taxa_bruta.clip(upper=teto)
    y = x[x.taxa.notna()].copy(); y["cred"] = y["Vlr Item"] * y.taxa; y["cred_sem_teto"] = y["Vlr Item"] * y.taxa_bruta
    print(f"Candidatos na 036: {len(x)} itens, R$ {x['Vlr Item'].sum():,.0f}")
    print(x.groupby("regime")["Vlr Item"].agg(["count", "sum"]).round(0).to_string())
    print(f"\nCom taxa histórica: {len(y)} itens, R$ {y['Vlr Item'].sum():,.0f}")
    print(f"Prévia (teto {teto:.2%}): R$ {y.cred.sum():,.2f}   | sem o teto: R$ {y.cred_sem_teto.sum():,.2f}")
    print(f"Sem histórico de crédito (fora da prévia): {int(x.taxa.isna().sum())} itens, R$ {x[x.taxa.isna()]['Vlr Item'].sum():,.0f}")
    maiores = y.groupby("Nome Participante").agg(valor=("Vlr Item", "sum"), taxa=("taxa", "mean"), cred=("cred", "sum")).sort_values("cred", ascending=False).head(8)
    print("\nMaiores fornecedores:"); print(maiores.round(3).to_string())
    if saida:
        y[["Período", "Nome Participante", "CNPJ Participante", "regime", "Número Documento", "Chave NF-e", "Código Item", "Descrição Item", "NCM", "CFOP", "Vlr Item", "taxa", "cred"]].sort_values("cred", ascending=False).to_excel(saida, index=False)
        print(f"\n(itens em {saida})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default=""); ap.add_argument("--teto", type=float, default=0.0395); ap.add_argument("--saida", default="")
    a = ap.parse_args(); hoje = datetime.date.today()
    main(a.pasta, a.corte or (hoje.replace(year=hoje.year - 5) + datetime.timedelta(days=1)).strftime("%Y%m"), a.teto, a.saida)
