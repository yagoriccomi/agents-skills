"""Lista os ajustes do bloco M da EFD-Contribuições para confrontar com as oportunidades e os riscos antes de propor.

Uso:  python ajustes_bloco_m.py "<pasta do cliente>"

Lê M110/M510 (crédito) e M220/M620 (contribuição) só da última transmissão de cada competência (retificadora vence a
original) e agrupa por registro, tipo, código e descrição. Achado que a empresa já considerou nesses ajustes não vira linha.
"""
import collections, glob, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
REGS = {"M110": "crédito PIS", "M510": "crédito COFINS", "M220": "contribuição PIS", "M620": "contribuição COFINS",
        "M215": "base PIS", "M615": "base COFINS"}     # 18/11/2026: exclusão feita por ajuste da BASE também conta (mesmas posições)


def numero(s):
    try:
        return float(s.replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def main(pasta):
    ultimo = {}
    for f in glob.glob(os.path.join(glob.escape(pasta), "**", "PISCOFINS_*.txt"), recursive=True):
        if "BAK" in f:
            continue
        m = re.search(r"PISCOFINS_(\d{6})\d\d_\d+_\d+_[A-Za-z]+_(\d+)", os.path.basename(f))
        if m and (m.group(1) not in ultimo or m.group(2) > ultimo[m.group(1)][0]):
            ultimo[m.group(1)] = (m.group(2), f)
    if not ultimo:
        print("Nenhuma EFD-Contribuições encontrada: confronto não feito.")
        return
    print(f"EFD lidas: {len(ultimo)} competências, de {min(ultimo)} a {max(ultimo)}")
    grupos = collections.defaultdict(lambda: [0.0, set()])
    for comp, (_, f) in sorted(ultimo.items()):
        with open(f, encoding="latin1", errors="replace") as arq:
            for linha in arq:
                p = linha.strip().split("|")
                if len(p) > 6 and p[1] in REGS:     # |REG|IND_AJ|VL_AJ|COD_AJ|NUM_DOC|DESCR_AJ|DT_REF|
                    tipo = "acréscimo" if p[2] == "1" else "redução"
                    grupos[(p[1], tipo, p[4], p[6][:90])][0] += numero(p[3])
                    grupos[(p[1], tipo, p[4], p[6][:90])][1].add(comp)
    if not grupos:
        print("Sem ajustes em M110/M510/M220/M620.")
    for (reg, tipo, cod, descr), (valor, comps) in sorted(grupos.items()):
        print(f"{reg} ({REGS[reg]}) | {tipo} | cód. {cod} | {valor:,.2f} | {len(comps)} mês(es), {min(comps)} a {max(comps)} | {descr}")


if __name__ == "__main__":
    main(sys.argv[1])
