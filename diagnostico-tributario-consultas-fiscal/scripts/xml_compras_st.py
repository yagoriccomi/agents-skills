"""Relação das NF-e de compra com ICMS-ST (CFOP 1403/2403 por padrão) para pedir os XMLs ao cliente.

Uso:
    python xml_compras_st.py "<pasta do cliente>" [--cfops 1403,2403] [--saida "<arquivo.xlsx>"]

Lê a EFD ICMS-IPI (`1. Documentos\\ReceitaBX\\**\\*-SPED-EFD.txt`, última transmissão de cada mês: a retificadora vence a
original) e lista as NF-e de entrada, não canceladas, com ao menos um item nesses CFOP. Tira as notas cujo XML já está em
`1. Documentos\\Xml` (chave de 44 dígitos no nome do arquivo). Grava em `2. Diagnóstico`, com a aba "NF-e a solicitar" e a aba
"Por fornecedor" (do maior para o menor valor, para pedir em etapas). Faz backup em BAK\\ se o arquivo já existir e recusa gravar
com o arquivo aberto no Excel.

O ICMS-ST não sai da EFD (o campo dos itens vem zerado): ele só vem do XML. Por isso o Tema 1.125 sem XML é prévia (grau Médio).
"""
import argparse
import collections
import glob
import os
import re
import shutil
import sys
import uuid

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
COD_SIT_OK = ("00", "01", "06", "07", "08")   # regular, extemporâneo, complementar, regime especial; fora 02 a 05 (cancelada, denegada, inutilizada)


def numero(s):
    try:
        return float((s or "0").replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def efd_por_mes(raiz):
    arquivos = collections.defaultdict(list)
    for f in glob.glob(os.path.join(glob.escape(raiz), "1. Documentos", "ReceitaBX", "**", "*-SPED-EFD.txt"), recursive=True):
        if "BAK" in f:
            continue
        m = re.search(r"-(\d{8})-(\d{8})-(\d)-", os.path.basename(f))
        if m:
            arquivos[m.group(1)[:6]].append((m.group(3), f))
    return {mes: sorted(v)[-1][1] for mes, v in arquivos.items()}     # finalidade 1 (retificadora) vence 0


def chaves_com_xml(raiz):
    pasta = os.path.join(raiz, "1. Documentos", "Xml")
    chaves = set()
    for _, _, nomes in os.walk(pasta):
        for nome in nomes:
            chaves.update(re.findall(r"\d{44}", nome))
    return chaves


def listar(raiz, cfops):
    notas = {}
    efd = efd_por_mes(raiz)
    if not efd:
        raise SystemExit("Nenhuma EFD ICMS-IPI encontrada em 1. Documentos\\ReceitaBX.")
    for mes in sorted(efd):
        participantes, atual = {}, None
        for linha in open(efd[mes], encoding="latin1", errors="replace"):
            p = linha.rstrip("\r\n").split("|")
            if len(p) < 4:
                continue
            if p[1] == "0150" and len(p) > 5:
                participantes[p[2]] = (p[3], p[5])
            elif p[1] == "C100":
                atual = None
                if len(p) > 12 and p[2] == "0" and p[6] in COD_SIT_OK and len(p[9]) == 44:
                    nome, cnpj = participantes.get(p[4], ("", ""))
                    atual = notas.setdefault(p[9], {"Competência": mes[:4] + "-" + mes[4:], "Chave NF-e": p[9], "Número": p[8], "Série": p[7], "Data": p[10],
                                                    "CNPJ fornecedor": cnpj, "Fornecedor": nome, "Valor da nota": numero(p[12]), "CFOP": set(), "Itens com ST": 0.0})
            elif p[1] == "C170" and atual is not None and len(p) > 11 and p[11] in cfops:
                atual["CFOP"].add(p[11])
                atual["Itens com ST"] += numero(p[7]) - numero(p[8])
    df = pd.DataFrame([{**v, "CFOP": "/".join(sorted(v["CFOP"]))} for v in notas.values() if v["CFOP"]])
    if df.empty:
        raise SystemExit("Nenhuma NF-e com itens nos CFOP " + "/".join(sorted(cfops)))
    df["Data"] = pd.to_datetime(df["Data"], format="%d%m%Y", errors="coerce").dt.strftime("%d/%m/%Y")
    for c in ("Valor da nota", "Itens com ST"):
        df[c] = df[c].round(2)
    return df.sort_values(["Competência", "Fornecedor", "Número"]).reset_index(drop=True), len(efd)


def gravar(df, destino):
    if os.path.exists(os.path.join(os.path.dirname(destino), "~$" + os.path.basename(destino))):
        raise SystemExit("O arquivo está aberto no Excel: feche antes de gravar.")
    if os.path.exists(destino):
        bak = os.path.join(os.path.dirname(destino), "BAK", os.path.splitext(os.path.basename(destino))[0] + "_" + uuid.uuid4().hex[:8] + ".xlsx")
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        shutil.copy2(destino, bak)
    por_fornecedor = (df.groupby("Fornecedor").agg(Notas=("Chave NF-e", "count"), Itens=("Itens com ST", "sum"))
                      .sort_values("Itens", ascending=False).reset_index())
    with pd.ExcelWriter(destino, engine="openpyxl") as w:
        df.to_excel(w, sheet_name="NF-e a solicitar", index=False)
        por_fornecedor.to_excel(w, sheet_name="Por fornecedor", index=False)
        for ws in w.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(52, max(12, max(len(str(c.value or "")) for c in col[:60]) + 2))
            ws.freeze_panes = "A2"
    return por_fornecedor


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cliente")
    ap.add_argument("--cfops", default="1403,2403")
    ap.add_argument("--saida")
    a = ap.parse_args()
    raiz = os.path.abspath(a.cliente)
    cfops = {c.strip() for c in a.cfops.split(",") if c.strip()}
    df, meses = listar(raiz, cfops)
    com_xml = chaves_com_xml(raiz)
    ja = df["Chave NF-e"].isin(com_xml)
    df = df[~ja].reset_index(drop=True)
    destino = a.saida or os.path.join(raiz, "2. Diagnóstico", f"Compras CFOP {'-'.join(sorted(cfops))} - XMLs a solicitar - {os.path.basename(raiz)}.xlsx")
    por_fornecedor = gravar(df, destino)
    acum, n80 = 0, 0
    for i, notas in enumerate(por_fornecedor["Notas"], 1):
        acum += notas
        if acum >= 0.8 * por_fornecedor["Notas"].sum():
            n80 = i
            break
    print(f"EFD lidas: {meses} meses | NF-e a solicitar: {len(df)} | fornecedores: {df['Fornecedor'].nunique()} | itens R$ {df['Itens com ST'].sum():,.2f}")
    print(f"XML já na pasta (fora da lista): {int(ja.sum())} | 80% das notas em {n80} fornecedores")
    print(destino)


if __name__ == "__main__":
    main()
