"""Folha de prova visual de um crédito de PER/DCOMP: tabela de consumo acumulado + recorte oficial
(página de crédito de cada PER/DCOMP, do PDF baixado do e-CAC) com os valores marcados em vermelho.

Uso: python -I prova_credito.py <pasta 1. Documentos> <valor_original_do_credito> <saida.png>
Só lê PDFs e JSON; a imagem sai onde for pedido.
"""
import json
import os
import sys

import fitz
from PIL import Image, ImageDraw, ImageFont

DOCS, VALOR, SAIDA = sys.argv[1], float(sys.argv[2]), sys.argv[3]
RED, GREY, INK = (200, 30, 30), (120, 120, 120), (30, 30, 30)


def fonte(tam, negrito=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if negrito else r"C:\Windows\Fonts\arial.ttf", tam)


def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


dados = json.load(open(os.path.join(DOCS, "Dados", "perdcomp_saldo_credito.json"), encoding="utf-8"))
cred = next(c for c in dados["creditos"] if abs((c.get("valor_original") or 0) - VALOR) < 0.01)
por_num = {d["numero"]: d for d in dados["docs"]}
docs = sorted((por_num[n] for n in cred["docs"]), key=lambda d: (d["data"][6:] + d["data"][3:5] + d["data"][:2], d["numero"]))
pasta_pdf = os.path.join(DOCS, "PERDCOMP")
arquivos = {f.split(" - ")[-1][:-4]: os.path.join(pasta_pdf, f) for f in os.listdir(pasta_pdf) if f.lower().endswith(".pdf")}

LARG = 1000
DPI = 120


def recorte(numero):
    """Recorte da seção de crédito do documento, com as linhas-chave marcadas."""
    pdf = fitz.open(arquivos[numero])
    pg = next((p for p in pdf if p.search_for("Saldo do Crédito Original")), None)
    if pg is None:
        return None
    ancoras = ["ORIGEM DO CRÉDITO", "RETENÇÃO – LEI", "COFINS NÃO-CUMULATIVA", "PIS/PASEP NÃO-CUMULATIVO",
               "Informado em Processo Administrativo Anterior"]
    ys = [pg.search_for(t)[0].y0 for t in ancoras if pg.search_for(t)]
    topo = min(ys) - 6
    alternativas = [["Crédito Original na Data de Entrega", "Crédito Original na Data da Entrega"],
                    ["Total dos Débitos deste Documento"], ["Saldo do Crédito Original"]]
    rects = []
    for alts in alternativas:
        r = next((pg.search_for(t)[0] for t in alts if pg.search_for(t)), None)
        if r is not None:
            rects.append(r)
    fim = max(r.y1 for r in rects) + 5
    cab = fitz.Rect(0, 0, pg.rect.width, 62)
    esc = DPI / 72
    for r in rects:
        pg.draw_rect(fitz.Rect(12, r.y0 - 2, pg.rect.width - 20, r.y1 + 2), color=(0.78, 0.12, 0.12), width=1.4)
    imgs = []
    for area in (cab, fitz.Rect(0, topo, pg.rect.width, fim)):
        pm = pg.get_pixmap(matrix=fitz.Matrix(esc, esc), clip=area)
        imgs.append(Image.frombytes("RGB", (pm.width, pm.height), pm.samples))
    w = max(i.width for i in imgs)
    out = Image.new("RGB", (w, sum(i.height for i in imgs)), "white")
    y = 0
    for i in imgs:
        out.paste(i, (0, y))
        y += i.height
    return out.resize((LARG - 40, int(out.height * (LARG - 40) / out.width)))


# 1) Linhas da tabela
linhas, acum = [], 0.0
for d in docs:
    ativo = d["situacao"] == "ativo"
    if d["tipo_documento"] == "Declaração de Compensação" and ativo:
        acum += d["utilizado"] or 0
    linhas.append((d, ativo, acum if (d["tipo_documento"] == "Declaração de Compensação" and ativo) else None))

# 2) Cartões
cartoes = []
for d, ativo, ac in linhas:
    if d["tipo_documento"] == "Declaração de Compensação" and ativo:
        im = recorte(d["numero"])
        if im:
            cartoes.append((d, ac, im))

ALT_LIN = 34
alt_tab = 120 + ALT_LIN * (len(linhas) + 2)
alt_total = alt_tab + sum(im.height + 84 for _, _, im in cartoes) + 30
folha = Image.new("RGB", (LARG, alt_total), "white")
dr = ImageDraw.Draw(folha)

dr.rectangle([0, 0, LARG, 86], fill=(24, 54, 98))
dr.text((20, 12), f"{cred['tributo']} · {cred['periodo']} · {cred['tipo']}", font=fonte(24, True), fill="white")
dr.text((20, 48), f"Crédito {brl(VALOR)}  ·  usado pelas DCOMPs ativas {brl(acum)}  ·  "
        + (f"excesso {brl(acum - VALOR)}" if acum > VALOR + 0.005 else f"saldo não usado {brl(VALOR - acum)}"),
        font=fonte(17, True), fill=(255, 210, 120))

cols = [("DCOMP / PER", 20), ("Transmissão", 350), ("Tipo", 470), ("Débitos usados", 650), ("Acumulado", 800), ("Situação", 920)]
y = 100
for nome, x in cols:
    dr.text((x, y), nome, font=fonte(15, True), fill=INK)
y += 28
dr.line([20, y - 4, LARG - 20, y - 4], fill=INK, width=2)
for d, ativo, ac in linhas:
    estourou = ac is not None and ac > VALOR + 0.005
    cor = RED if estourou else (INK if ativo else GREY)
    tipo = {"Declaração de Compensação": "DCOMP", "Pedido de Ressarcimento": "PER ressarcimento", "Pedido de Cancelamento": "Pedido de cancelamento"}.get(d["tipo_documento"], d["tipo_documento"])
    sit = "ativo" if ativo else ("cancelado" if "cancelado" in d["situacao"] else "cancelamento")
    dr.text((20, y), d["numero"], font=fonte(14, estourou), fill=cor)
    dr.text((350, y), d["data"], font=fonte(14), fill=cor)
    dr.text((470, y), tipo, font=fonte(14), fill=cor)
    if ac is not None:
        dr.text((650, y), brl(d["utilizado"]), font=fonte(14, estourou), fill=cor)
        dr.text((800, y), brl(ac), font=fonte(14, estourou), fill=cor)
    dr.text((920, y), sit, font=fonte(14), fill=cor)
    if not ativo:
        dr.line([20, y + 9, LARG - 20, y + 9], fill=GREY, width=1)
    y += ALT_LIN
dr.line([20, y, LARG - 20, y], fill=INK, width=1)
dr.text((20, y + 6), "Vermelho = acumulado acima do crédito (se houver). Cinza riscado = documento cancelado (não conta).", font=fonte(14), fill=GREY)

y = alt_tab
for d, ac, im in cartoes:
    estourou = ac > VALOR + 0.005
    dr.text((20, y), ("ACIMA DO CRÉDITO · " if estourou else "") + f"DCOMP {d['numero']} · {d['data']}", font=fonte(16, True), fill=RED if estourou else INK)
    dr.text((20, y + 20), f"crédito disponível na data {brl(d['credito_entrega'])} · débitos usados {brl(d['utilizado'])} · saldo depois {brl(d['saldo'])}", font=fonte(14), fill=RED if estourou else GREY)
    folha.paste(im, (20, y + 44))
    dr.rectangle([20, y + 44, 20 + im.width, y + 44 + im.height], outline=(150, 150, 150), width=1)
    y += im.height + 84

folha.save(SAIDA)
print("ok", SAIDA, folha.size, "docs", len(docs), "cartoes", len(cartoes), "acum", round(acum, 2))
