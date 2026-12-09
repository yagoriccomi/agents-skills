"""Prévia de crédito de ICMS em entradas sem crédito (consulta 036) pela taxa histórica da própria empresa.

Uso:  python icms_entradas_previa.py "<2. Diagnóstico>" [--corte AAAAMM] [--teto 0.0395] [--perfil auto|revenda|industrializacao|misto] [--saida arquivo.xlsx]

Candidatos: itens de matéria-prima/revenda com CST ICMS 00, CFOP de entrada do perfil e ICMS zerado na 036
("Bloqueia Crédito - GIA" = N). Perfil: industrialização = 1101/2101; revenda = 1102/2102/1403/2403; misto = os dois.
Sem --perfil (ou --perfil auto), o perfil vem da predominância dos CFOP de saída da 011 (produção própria 5101/5401/...
× revenda 5102/5403/5405/...). O perfil usado e a contagem que o decidiu saem no relatório.
Taxa histórica = ICMS creditado ÷ valor do item nas notas da EFD de entradas (034) em que o mesmo código de item (na falta,
o mesmo fornecedor) teve crédito, limitada ao teto de 3,95% (ICMS no crédito do Simples, CSOSN 101). O regime do
fornecedor vem das colunas das consultas 073 e 081 (a 001 só traz a própria empresa). Sem XML o resultado é prévia (Médio).
As consultas são procuradas na raiz de "2. Diagnóstico" e nas subpastas do BAT (ICMS E IPI etc.).
"""
import argparse, datetime, os, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from localizar import localizar

PERFIS = {
    "industrializacao": [1101, 2101],
    "revenda": [1102, 2102, 1403, 2403],
}
PERFIS["misto"] = PERFIS["industrializacao"] + PERFIS["revenda"]
SAIDA_INDUSTRIA = {"5101", "6101", "5401", "6401", "5124", "6124", "5125", "6125", "7101", "5103", "6103", "5105", "6105", "5111", "6111"}
SAIDA_REVENDA = {"5102", "6102", "5403", "6403", "5405", "6404", "7102", "5104", "6104", "5106", "6106", "5112", "6112"}


def obrigatoria(d, codigo):
    c = localizar(d, codigo)
    if c is None or c.vazia:
        raise FileNotFoundError(f"consulta {codigo} {'vazia' if c else 'não encontrada'} em 2. Diagnóstico e subpastas")
    return c


def detectar_perfil(d):
    """(perfil, contagem). Predominância das linhas de saída da 011 por CFOP de produção própria × revenda."""
    c = localizar(d, "011")
    if c is None or c.vazia:
        return None, {"motivo": "011 indisponível"}
    x = pd.ExcelFile(c.abrir)
    aba = next((s for s in x.sheet_names if s.strip().lower() in ("base", "planilha")), None)
    if aba is None:
        return None, {"motivo": "011 sem aba Base"}
    cfop = x.parse(aba, usecols=["CFOP"], dtype=str)["CFOP"].fillna("").str.strip().str.split(".").str[0]
    ind, rev = int(cfop.isin(SAIDA_INDUSTRIA).sum()), int(cfop.isin(SAIDA_REVENDA).sum())
    cont = {"saidas_producao_propria": ind, "saidas_revenda": rev}
    if not ind and not rev:
        return None, dict(cont, motivo="sem CFOP de venda de produção ou revenda na 011")
    menor = min(ind, rev) / (ind + rev)
    if menor >= 0.2:
        return "misto", cont
    return ("industrializacao" if ind > rev else "revenda"), cont


def periodo(serie):
    if serie.dtype == object:
        texto = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
        return texto.fillna(pd.to_datetime(serie, errors="coerce"))
    return pd.to_datetime(serie, errors="coerce")


def regimes(d):
    partes = []
    for pre in ("073", "081"):
        c = localizar(d, pre)
        if c and not c.vazia:
            x = pd.ExcelFile(c.abrir); df = x.parse("Base" if "Base" in x.sheet_names else x.sheet_names[0])
            if "Regime Tributário" in df:
                partes.append(df[["CNPJ Participante", "Regime Tributário"]])
    if not partes:
        return pd.Series(dtype=object, name="regime")
    r = pd.concat(partes).dropna(); r["cnpj"] = r["CNPJ Participante"].astype("int64")
    return r.groupby("cnpj")["Regime Tributário"].agg(lambda s: s.value_counts().index[0]).rename("regime")


def main(pasta, corte, teto, saida, perfil="auto"):
    contagem = {"informado": perfil}
    if perfil in (None, "", "auto"):
        perfil, contagem = detectar_perfil(pasta)
        if perfil is None and contagem.get("motivo", "").startswith("sem CFOP"):
            print("ESTADO: SEM_OCORRENCIA · a 011 não tem venda de produção própria nem de revenda; prévia por perfil não aplicável "
                  "(informe --perfil para rodar mesmo assim)")
            return None
        if perfil is None:
            raise ValueError("perfil não detectado (" + contagem.get("motivo", "") + "): informe --perfil revenda|industrializacao|misto")
        contagem["origem"] = "predominância dos CFOP de saída da 011"
    cfops = PERFIS[perfil]
    print(f"PERFIL: {perfil} · CFOP de entrada {'/'.join(map(str, cfops))} · {contagem}")
    s = pd.read_excel(obrigatoria(pasta, "036").abrir, sheet_name="Base"); s["Período"] = periodo(s["Período"])
    s["CFOP"] = pd.to_numeric(s["CFOP"], errors="coerce")
    x = s[(s["Bloqueia Crédito - GIA"] == "N") & (s["CST ICMS"] == 0) & (s["Tipo Item"].astype(str).str[:2].isin(["01", "00"])) & (s["CFOP"].isin(cfops)) & (s["Período"] >= pd.Timestamp(corte + "01"))].copy()
    # 2.3.16 (caso de referência): item sem CNPJ do participante (produtor pessoa física, importação) quebrava a prévia
    x["cnpj"] = pd.to_numeric(x["CNPJ Participante"], errors="coerce").fillna(0).astype("int64")
    reg = regimes(pasta)
    x = x.merge(reg, left_on="cnpj", right_index=True, how="left"); x["regime"] = x.regime.fillna("não identificado")
    b = pd.read_excel(obrigatoria(pasta, "034").abrir, sheet_name="Base"); b = b[b["Registros"].astype(str).str.startswith("C100")]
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
        y = y.assign(perfil=perfil)
        y[["Período", "Nome Participante", "CNPJ Participante", "regime", "Número Documento", "Chave NF-e", "Código Item", "Descrição Item", "NCM", "CFOP", "Vlr Item", "taxa", "cred", "perfil"]].sort_values("cred", ascending=False).to_excel(saida, index=False)
        print(f"\n(itens em {saida})")


if __name__ == "__main__":
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding="utf-8", errors="backslashreplace")
        except AttributeError:
            print("[AVISO] saída sem UTF-8", file=sys.stderr)
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default=""); ap.add_argument("--teto", type=float, default=0.0395); ap.add_argument("--saida", default="")
    ap.add_argument("--perfil", default="auto", choices=["auto", "revenda", "industrializacao", "misto"])
    a = ap.parse_args(); hoje = datetime.date.today()
    try:
        main(a.pasta, a.corte or (hoje.replace(year=hoje.year - 5) + datetime.timedelta(days=1)).strftime("%Y%m"), a.teto, a.saida, a.perfil)
    except (OSError, ValueError, KeyError) as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        sys.exit(1)
