"""Risco ECF × DCTF × DARF (IRPJ/CSLL) a partir do papel 101 já gerado.

Uso:  python ecf_dctf_darf.py "<2. Diagnóstico>" [--corte AAAAMM] [--saida recibo.json]

Lê a aba "IRPJ e CSLL" do 101 e lista os períodos em que o débito da ECF é maior que o declarado na DCTF, com o
principal ainda a pagar = ECF − DARF (positivo, sem multa nem SELIC). Competência anterior ao corte de 5 anos sai.
Período em que a DCTF é zero e não há DARF no extrato (DCTF de 2021 fora da pasta, extrato de pagamentos que só
começa depois) vai para "a conferir", não para risco. Período em que o DARF já cobre o débito da ECF não é dívida: só
retificar a DCTF.

101 sem aba IRPJ: resultado "sem débito de IRPJ/CSLL declarado" (recibo) e confronto direto com a ECF (consulta 007):
débito apurado na ECF sem declaração vai para "a conferir".

Alerta (não é achado): DARF menor que o débito da ECF num período em que a ECF (007) mostra estoque de prejuízo fiscal ou
base negativa na Parte B e nenhuma compensação escriturada. O DARF pode ter sido calculado com a compensação (trava de
30%) que a ECF não registrou. Só sinaliza para o analista; nenhum valor muda.

As consultas são procuradas na raiz de "2. Diagnóstico" e nas subpastas do BAT (IRPJ E CSLL etc.).
"""
import argparse, datetime, json, re, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import openpyxl
from localizar import localizar

MESES = {"JAN": "01", "FEV": "02", "MAR": "03", "ABR": "04", "MAI": "05", "JUN": "06",
         "JUL": "07", "AGO": "08", "SET": "09", "OUT": "10", "NOV": "11", "DEZ": "12"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def ler_101(caminho):
    """(linhas, tem_aba). linhas = períodos com débito da ECF maior que o declarado."""
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    try:
        abas = [w for w in wb if w.title.startswith("IRPJ")]
        if not abas:
            return [], False
        linhas = []
        for r in abas[0].iter_rows(values_only=True):
            if r and r[0] and isinstance(r[0], str) and re.match(r"^\d{2}/\d{4}$", r[0]) and len(r) >= 8:
                mes, cod, trib, fonte, decl, sped, _, pago = r[0], r[1], r[2], r[3], num(r[4]), num(r[5]), r[6], num(r[7])
                if sped > decl + 0.5:
                    linhas.append(dict(m=mes[3:] + mes[:2], cod=cod, trib=str(trib or ""), ecf=sped, dctf=decl, darf=pago))
        return linhas, True
    finally:
        wb.close()


def ler_ecf(caminho):
    """ECF pela consulta 007: {('IRPJ'|'CSLL', AAAAMM): {debito, base, compensado, estoque_fim}}."""
    out = {}
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    try:
        for trib in ("IRPJ", "CSLL"):
            if trib not in wb.sheetnames:
                continue
            rows = list(wb[trib].iter_rows(values_only=True))
            if not rows:
                continue
            colunas = {}
            for i, h in enumerate(rows[0]):
                m = re.match(r"^([A-Z]{3})/(\d{4})$", str(h or "").strip())
                if m and m.group(1) in MESES:
                    colunas[i] = m.group(2) + MESES[m.group(1)]
            def linha(*padroes, excluir="Rural"):
                for r in rows:
                    rot = str(r[0] or "").strip()
                    if rot and excluir not in rot and any(p.lower() in rot.lower() for p in padroes):
                        return r
                return None
            debito = linha("IMPOSTO DE RENDA A PAGAR", "CSLL A PAGAR")
            base = linha("=  LUCRO REAL", "=  Base de Cálculo CSLL")
            comp = linha("Compensação de Prejuízos Anteriores", "Compensação da Base Negativa Anteriores")
            estoque = linha("PREJUÍZO FISCAL A COMPENSAR", "BASE DE CALCULO NEGATIVA", "Saldo das Contas da Parte B")
            for i, mes in colunas.items():
                out[(trib, mes)] = dict(debito=num(debito[i]) if debito else None, base=num(base[i]) if base else None,
                                        compensado=num(comp[i]) if comp else None, estoque_fim=num(estoque[i]) if estoque else None)
    finally:
        wb.close()
    return out


def indicio_compensacao(ecf, trib, mes):
    """Estoque de prejuízo/base negativa no fim do período anterior, base positiva e nenhuma compensação escriturada."""
    anteriores = sorted(m for (t, m) in ecf if t == trib and m < mes)
    atual = ecf.get((trib, mes))
    if not anteriores or not atual:
        return None
    estoque = ecf[(trib, anteriores[-1])].get("estoque_fim") or 0.0
    if estoque > 0 and (atual.get("base") or 0) > 0 and not (atual.get("compensado") or 0):
        return dict(estoque_anterior=round(estoque, 2), base=round(atual["base"], 2),
                    compensacao_limite_30=round(min(estoque, 0.3 * atual["base"]), 2))
    return None


def tributo(trib):
    return "CSLL" if "CSLL" in str(trib).upper() else "IRPJ"


def main(pasta, corte, saida=""):
    recibo = dict(corte=corte, gerado_em=datetime.datetime.now().isoformat(timespec="seconds"), risco=[], a_conferir=[],
                  so_retificar_dctf=[], alertas=[])
    c101 = localizar(pasta, "101")
    c007 = localizar(pasta, "007")
    recibo["fontes"] = [c.registro() for c in (c101, c007) if c]
    ecf = ler_ecf(c007.abrir) if c007 and not c007.vazia else {}
    if c101 is None:
        raise FileNotFoundError("papel 101 não encontrado em 2. Diagnóstico nem nas subpastas: rode a Central (análise 101)")
    linhas, tem_aba = ler_101(c101.abrir)
    if not tem_aba:
        recibo["estado"] = "sem débito de IRPJ/CSLL declarado"
        print("SEM DÉBITO DE IRPJ/CSLL DECLARADO: o papel 101 não tem aba IRPJ (nenhum débito declarado em DCTF/DCTFWeb).")
        if not ecf:
            print("  ECF (consulta 007) indisponível: confronto com a ECF a fazer.")
            recibo["confronto_ecf"] = "consulta 007 indisponível"
        for (trib, mes), v in sorted(ecf.items(), key=lambda x: (x[0][1], x[0][0])):
            if mes >= corte and (v.get("debito") or 0) > 0.5:
                linhas.append(dict(m=mes, cod="ECF", trib=trib, ecf=v["debito"], dctf=0.0, darf=0.0))
        if ecf:
            recibo["confronto_ecf"] = f"{len(linhas)} período(s) com débito apurado na ECF a partir de {corte}"
            print("  Confronto com a ECF (007): " + recibo["confronto_ecf"] + (" (ECF sem IRPJ/CSLL a pagar no período)" if not linhas else ""))
    else:
        recibo["estado"] = "confronto executado"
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
        if falta > 10 and ecf:
            ind = indicio_compensacao(ecf, tributo(x["trib"]), x["m"])
            if ind:
                recibo["alertas"].append(dict(competencia=x["m"], tributo=x["trib"], ecf=x["ecf"], darf=x["darf"], **ind))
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
    if recibo["alertas"]:
        print("\nALERTA (não é achado): DARF abaixo do débito da ECF com estoque de prejuízo/base negativa e sem compensação "
              "escriturada na ECF. Conferir se o DARF foi calculado com a compensação (trava de 30%) antes de tratar como risco:")
        for a in recibo["alertas"]:
            print(f"  {a['competencia'][4:]}/{a['competencia'][:4]} {a['tributo']:<5} ECF {a['ecf']:,.2f} DARF {a['darf']:,.2f} | estoque anterior "
                  f"{a['estoque_anterior']:,.2f} | base {a['base']:,.2f} | limite de 30% {a['compensacao_limite_30']:,.2f}")
    recibo["risco"] = [dict(x, falta=fl) for x, fl in risco]
    recibo["a_conferir"] = conferir
    recibo["so_retificar_dctf"] = so_dctf
    recibo["total_principal"] = round(sum(fl for _, fl in risco), 2)
    print(f"\nESTADO: {recibo['estado'].upper()} · risco {len(risco)} · a conferir {len(conferir)} · só DCTF {len(so_dctf)} · alertas {len(recibo['alertas'])}")
    if saida:
        Path(saida).parent.mkdir(parents=True, exist_ok=True)
        Path(saida).write_text(json.dumps(recibo, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"(recibo em {saida})")
    return recibo


if __name__ == "__main__":
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding="utf-8", errors="backslashreplace")
        except AttributeError:
            print("[AVISO] saída sem UTF-8", file=sys.stderr)
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--corte", default=""); ap.add_argument("--saida", default="")
    a = ap.parse_args()
    hoje = datetime.date.today()
    try:
        main(a.pasta, a.corte or (hoje.replace(year=hoje.year - 5) + datetime.timedelta(days=1)).strftime("%Y%m"), a.saida)
    except (OSError, ValueError, KeyError) as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        sys.exit(1)
