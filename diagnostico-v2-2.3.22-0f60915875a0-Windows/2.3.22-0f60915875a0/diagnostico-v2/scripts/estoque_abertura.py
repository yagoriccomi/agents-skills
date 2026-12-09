"""Crédito presumido do estoque de abertura (F150) na virada cumulativo → não cumulativo.
Uso:  python estoque_abertura.py "<pasta do cliente>"

Lê o regime mês a mês na consulta 003 (registro 0110 da EFD-Contribuições), procura a virada, confere se há F150 nas
EFD-Contribuições a partir dela, lê a H005 e o estoque contábil (ECF K155, consulta 079) NA DATA DA VIRADA e calcula a
prévia: estoque × 3,65% (0,65% PIS + 3,00% COFINS), em 12 parcelas. O valor final depende do inventário por item, da
parte comprada de pessoa jurídica e dos bens sem direito.

Fundamento (texto conferido no Planalto em 16/11/2026): Lei 10.637/2002, art. 11, caput, §1º (0,65%), §2º (12 parcelas)
e §3º (lucro presumido que passa ao lucro real); Lei 10.833/2003, art. 12, caput, §1º (3%), §2º, §3º (produtos acabados e
em elaboração), §5º (presumido ou Simples que passa ao lucro real: crédito sobre o estoque de abertura "devidamente
comprovado, na data da mudança do regime de tributação adotado para fins do imposto de renda") e §6º (devoluções).

ESTADOS (a última linha impressa é "ESTADO: <estado>"). Só OPORTUNIDADE_PREVIA gera oportunidade; os demais NÃO geram:
  NAO_SE_APLICA                  nenhum mês em regime 1 ou 3 na 003
  SEM_PROVA_DE_VIRADA            a série já começa em regime 1 ou 3, sem mês cumulativo antes e sem exclusão do Simples
                                 na Situação Fiscal que prove a mudança (IT18: a exclusão do Simples, quando existe, é a
                                 prova da virada e a análise segue pelo mês seguinte à data de exclusão)
  SEM_VIRADA_EFETIVA             virada na 003, mas sem base não cumulativa em M210/M610 desde o mês
  PENDENTE_VALIDACAO_TRIBUTARIA  virada para o regime 3 ("ambos"): regra tributária ainda não validada
  ESTOQUE_NA_DATA_NAO_LOCALIZADO sem H005/ECF na data do dia anterior à virada (o 31/12 do mesmo ano NÃO é usado no lugar)
  SEM_ESTOQUE_CONTABIL           079 ausente
  CONFERIR_F150                  há F150: conferir o valor escriturado
  OPORTUNIDADE_PREVIA            virada 2→1 observada, estoque na data, sem F150
A mudança de regime que dá o direito é a do IMPOSTO DE RENDA (presumido ou Simples → real): confirmar na ECF (071).
"""
import glob, os, re, sys, warnings
from datetime import date, datetime, timedelta
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import openpyxl, pandas as pd

ESTADOS = ("NAO_SE_APLICA", "SEM_PROVA_DE_VIRADA", "SEM_VIRADA_EFETIVA", "PENDENTE_VALIDACAO_TRIBUTARIA",
           "ESTOQUE_NA_DATA_NAO_LOCALIZADO", "SEM_ESTOQUE_CONTABIL", "CONFERIR_F150", "OPORTUNIDADE_PREVIA")


def _competencia(p):
    """AAAAMM de um período em data, 'MM/AAAA' ou 'AAAA-MM'; None se não for período."""
    if hasattr(p, "strftime"):
        return p.strftime("%Y%m")
    t = str(p).strip()
    m = re.match(r"^(\d{2})/(\d{4})$", t)
    if m:
        return m.group(2) + m.group(1)
    m = re.match(r"^(\d{4})-(\d{2})", t)
    return m.group(1) + m.group(2) if m else None


def ler_regimes_003(d):
    """{AAAAMM: {códigos}} da consulta 003 no layout real do MA (CNPJ | Período | Regime Incidência Tributária ...), pela
    aba 'Base' ou, se não houver, a primeira. Acha as colunas pelo cabeçalho; sem cabeçalho usa a 2ª e a 3ª coluna.
    O código é o 1º caractere do regime ('1 - Não-cumulativo', '2 - Cumulativo', '3 - Não-cumulativo e Cumulativo').
    Mais de um CNPJ no mês: o conjunto de códigos do mês."""
    wb = openpyxl.load_workbook(glob.glob(os.path.join(d, "003*.xlsx"))[0], read_only=True, data_only=True)
    try:
        ws = wb["Base"] if "Base" in wb.sheetnames else wb.worksheets[0]
        linhas = list(ws.iter_rows(values_only=True))
    finally:
        wb.close()
    i_per, i_reg, ini = 1, 2, 0
    for n, r in enumerate(linhas[:40]):
        nomes = [str(c).strip() if c is not None else "" for c in r]
        if "Período" in nomes and any("Regime" in c for c in nomes):
            i_per, i_reg, ini = nomes.index("Período"), next(i for i, c in enumerate(nomes) if "Regime" in c), n + 1
            break
    meses = {}
    for r in linhas[ini:]:
        if len(r) <= max(i_per, i_reg) or r[i_per] is None or r[i_reg] is None:
            continue
        comp, cod = _competencia(r[i_per]), str(r[i_reg]).strip()[:1]
        if comp and cod in ("1", "2", "3"):
            meses.setdefault(comp, set()).add(cod)
    return meses


def classificar_virada(meses):
    """Procura a virada na série da 003. Não conclui "virada" só porque um mês é 1 ou 3: exige mês cumulativo ANTES."""
    if not meses:
        return {"estado": "NAO_SE_APLICA", "motivo": "003 sem meses com regime informado"}
    ordem = sorted(meses)
    nao_cum = [c for c in ordem if meses[c] & {"1", "3"}]
    if not nao_cum:
        return {"estado": "NAO_SE_APLICA", "motivo": "nenhum mês em regime 1 ou 3 na 003"}
    primeiro = nao_cum[0]
    anteriores = [c for c in ordem if c < primeiro]
    if not anteriores:
        return {"estado": "SEM_PROVA_DE_VIRADA", "mes": primeiro, "codigos": sorted(meses[primeiro]),
                "motivo": f"a série da 003 já começa em regime {'/'.join(sorted(meses[primeiro]))}: sem mês cumulativo antes, "
                          "não há prova da mudança de regime (a série é cortada em 5 anos e a empresa pode já estar no regime há mais tempo)"}
    anterior = anteriores[-1]      # por construção só tem código 2: o primeiro mês 1/3 vem depois de meses cumulativos
    # "3", ou CNPJs em regimes diferentes no mesmo mês, é "ambos": fica pendente de validação tributária (não é virada limpa)
    return {"estado": "VIRADA_OBSERVADA", "mes": primeiro, "codigos": sorted(meses[primeiro]),
            "regime_3": "3" in meses[primeiro] or len(meses[primeiro]) > 1, "mes_cumulativo_anterior": anterior,
            "lacuna_na_serie": _meses_entre(anterior, primeiro) > 1}


def virada_pela_situacao_fiscal(v, meses, simples):
    """IT18 (24/11/2026): empresa que sai do Simples Nacional não entrega EFD-Contribuições antes da saída, então a 003
    já começa no regime 1/3 (SEM_PROVA_DE_VIRADA). A data de exclusão do Simples na Situação Fiscal prova a mudança: a
    virada é o mês seguinte ao dia da exclusão. Só vale se esse mês não for posterior ao primeiro mês 1/3 da série (o
    regime não cumulativo não pode começar antes da saída). Sem exclusão compatível, devolve `v` sem mudança."""
    if v.get("estado") != "SEM_PROVA_DE_VIRADA":
        return v
    primeiro = v["mes"]
    candidatas = []
    for _inc, exc in simples or []:
        if exc is None:
            continue
        mes = (exc + timedelta(days=1)).strftime("%Y%m")
        if mes <= primeiro:
            candidatas.append((mes, exc))
    if not candidatas:
        return v
    mes, exc = max(candidatas)
    # a virada é o mês da saída do Simples (estoque no dia da exclusão); o regime vem do primeiro mês da 003
    return {"estado": "VIRADA_OBSERVADA", "mes": mes, "codigos": sorted(meses[primeiro]),
            "regime_3": "3" in meses[primeiro] or len(meses[primeiro]) > 1, "mes_cumulativo_anterior": None,
            "lacuna_na_serie": mes < primeiro, "prova": "situacao_fiscal", "exclusao_simples": exc.isoformat(),
            "mes_saida_simples": mes}


def _meses_entre(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[4:]) - int(a[4:])


def data_do_estoque(comp):
    """Data do estoque de abertura: o DIA ANTERIOR ao primeiro dia do mês da virada (31/12 só quando a virada é em janeiro)."""
    return date(int(comp[:4]), int(comp[4:]), 1) - timedelta(days=1)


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


def simples_da_situacao_fiscal(pasta, mensagens):
    """Períodos do Simples Nacional lidos pelo inventário (PDF da Situação Fiscal ou Dados/situacao_fiscal.json)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from inventario import ler_situacao_fiscal
        sf = ler_situacao_fiscal(pasta)
    except Exception as erro:          # noqa: BLE001 — sem a prova, o estado continua SEM_PROVA_DE_VIRADA
        print(f"[AVISO] Situação Fiscal não lida para provar a virada ({type(erro).__name__}: {erro})", file=sys.stderr)
        mensagens.append(f"Situação Fiscal não lida ({type(erro).__name__}): sem prova da saída do Simples.")
        return []
    return sf.get("simples") or []


def analisar(pasta):
    """Dicionário com o estado e os dados que sustentam a conclusão. Não grava nada."""
    d = os.path.join(pasta, "2. Diagnóstico"); rb = os.path.join(pasta, "1. Documentos", "ReceitaBX")
    r = {"estado": None, "mensagens": [], "f150": None, "base_nao_cumulativa": None, "h005": [], "data_estoque": None,
         "estoque_contabil": None, "previa": None}
    m = r["mensagens"]
    meses = ler_regimes_003(d)
    v = classificar_virada(meses)
    if v["estado"] == "SEM_PROVA_DE_VIRADA":
        v = virada_pela_situacao_fiscal(v, meses, simples_da_situacao_fiscal(pasta, m))
    r["virada"] = v
    if v["estado"] in ("NAO_SE_APLICA", "SEM_PROVA_DE_VIRADA"):
        r["estado"] = v["estado"]
        m.append(("Sem período não cumulativo na 003: F150 não se aplica." if v["estado"] == "NAO_SE_APLICA"
                  else "SEM PROVA DE VIRADA: " + v["motivo"] + ". Não é oportunidade; para provar a mudança, usar a ECF (071) e a EFD anterior ao período da 003."))
        return r
    ini = v["mes"]; aa, mm = ini[:4], ini[4:]
    if v.get("prova") == "situacao_fiscal":
        m.append(f"Virada provada pela Situação Fiscal: exclusão do Simples Nacional em {date.fromisoformat(v['exclusao_simples']):%d/%m/%Y}; "
                 f"regime {'/'.join(v['codigos'])} na 003 sem EFD-Contribuições anterior (empresa do Simples não entrega)")
    else:
        m.append(f"Virada observada na 003: {mm}/{aa} (regime {'/'.join(v['codigos'])}); mês cumulativo anterior {v['mes_cumulativo_anterior'][4:]}/{v['mes_cumulativo_anterior'][:4]}"
                 + (" (há lacuna na série)" if v["lacuna_na_serie"] else ""))
    bc = receita_nao_cumulativa(rb, ini)
    r["base_nao_cumulativa"] = bc
    if bc <= 0:
        r["estado"] = "SEM_VIRADA_EFETIVA"
        m.append("0110 muda para não cumulativo/ambos, mas M210/M610 não têm base não cumulativa desde essa competência: "
                 "sem virada efetiva, o F150 não se aplica (art. 11 Lei 10.637 / art. 12 Lei 10.833). Conferir 071/DCTF e a receita real.")
        return r
    m.append(f"Base não cumulativa (M210+M610) desde {mm}/{aa}: R$ {bc:,.2f}")
    arq = [os.path.join(rt, f) for rt, _, fs in os.walk(rb) for f in fs]
    efdc = sorted(f for f in arq if os.path.basename(f).startswith("PISCOFINS_") and f.endswith(".txt") and os.path.basename(f).split("_")[1][:6] >= ini)
    n150 = sum(1 for f in efdc for ln in open(f, encoding="latin-1") if ln.startswith("|F150|"))
    r["f150"] = n150
    m.append(f"Registros F150 nas EFD-Contribuições desde {mm}/{aa}: {n150}")
    dt = data_do_estoque(ini)
    r["data_estoque"] = dt.isoformat()
    ddmmaaaa = dt.strftime("%d%m%Y")
    for f in arq:
        if re.search(r"SPED-EFD(\(\d+\))?\.txt$", f):
            for ln in open(f, encoding="latin-1"):
                if ln.startswith("|H005|") and ln.split("|")[2] == ddmmaaaa:
                    r["h005"].append((ln.split("|")[2], ln.split("|")[3]))
    m.append(f"H005 de {dt:%d/%m/%Y} (data, valor): {r['h005'] or 'não encontrada'}")
    f79 = glob.glob(os.path.join(d, "079*.xlsx"))
    tot, achou_ecf = 0.0, False
    if f79:
        df = pd.read_excel(f79[0], sheet_name="Base"); df["Data Final"] = pd.to_datetime(df["Data Final"])
        e = df[(df["Data Final"] == dt.isoformat()) & df["Descrição Conta Societária"].astype(str).str.contains("stoque", case=False)]
        for _, x in e.iterrows():
            m.append(f"  ECF K155 — {x['Descrição Conta Societária']}: {x['Vlr Saldo Final']:,.2f}"); tot += x["Vlr Saldo Final"]; achou_ecf = True
        r["estoque_contabil"] = tot if achou_ecf else None
    if not (r["h005"] or achou_ecf):
        r["estado"] = "ESTOQUE_NA_DATA_NAO_LOCALIZADO"
        m.append(f"Estoque de abertura na data da virada ({dt:%d/%m/%Y}) não localizado na H005 nem na ECF. O estoque de 31/12 do mesmo ano "
                 "NÃO é usado no lugar: a base legal é o estoque na data da mudança de regime (Lei 10.833, art. 12, §5º). Pedir o inventário dessa data.")
        return r
    if not f79:
        r["estado"] = "SEM_ESTOQUE_CONTABIL"
        m.append("079 ausente: sem estoque contábil.")
        return r
    r["previa"] = tot * 0.0365
    m.append(f"Estoque contábil em {dt:%d/%m/%Y}: {tot:,.2f} → valor de referência (3,65%): {tot * 0.0365:,.2f}")
    if v["regime_3"]:
        r["estado"] = "PENDENTE_VALIDACAO_TRIBUTARIA"
        m.append("PENDENTE DE VALIDAÇÃO TRIBUTÁRIA: virada para o regime 3 (não cumulativo e cumulativo ao mesmo tempo). NÃO GERA OPORTUNIDADE até a validação: "
                 "o valor acima é só referência. Pontos a validar: se o regime 3 configura a mudança do art. 12 §5º da Lei 10.833 e qual parte do estoque tem direito.")
    elif n150 == 0:
        r["estado"] = "OPORTUNIDADE_PREVIA"
        m.append("Sem F150 desde a virada → oportunidade (prévia, grau Médio, PC-130). Condição: comprovar na ECF (071) a mudança de presumido/Simples para lucro real. "
                 "Explicar na evidência a origem do estoque (revenda, matéria-prima ou produção própria).")
    else:
        r["estado"] = "CONFERIR_F150"
        m.append("Há F150: conferir o valor escriturado com a H005/estoque; diferença acima de 5% → a conferir.")
    return r


def main(pasta):
    r = analisar(pasta)
    for linha in r["mensagens"]:
        print(linha)
    print(f"ESTADO: {r['estado']}")
    return r


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
