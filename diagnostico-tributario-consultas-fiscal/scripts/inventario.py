"""Inventário da pasta do cliente (e da Central) para o diagnóstico tributário.

Uso:  python inventario.py "<pasta do cliente>" [--cnpj 00000000000000] [--saida arquivo.md]

Só lê. Imprime (e grava em `2. Diagnóstico\\_Análise das consultas\\inventario.md`, se existir) o que há de SPED,
E-CAC e consultas do MA, o regime da 003, a forma de tributação da 071 e o resumo da Situação Fiscal.
"""
import argparse, glob, os, re, sys, warnings, zipfile
from openpyxl.utils.exceptions import InvalidFileException
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")

CONSULTAS = ["003", "004", "010", "011", "012", "013", "014", "015", "017", "021", "024", "031", "073", "079", "081", "082", "085"]
DISPENSADAS = {"092"}


def rec(pasta, padrao):
    return sorted(glob.glob(os.path.join(pasta, "**", padrao), recursive=True))


def meses(arqs, rx):
    out = set()
    for a in arqs:
        m = re.search(rx, os.path.basename(a))
        if m:
            out.add(m.group(1)[:6])
    return sorted(out)


def faixa(ms):
    return f"{ms[0][4:]}/{ms[0][:4]} a {ms[-1][4:]}/{ms[-1][:4]} ({len(ms)} meses)" if ms else "nenhum"


def speds(pasta, L):
    rb = os.path.join(pasta, "1. Documentos", "ReceitaBX")
    if not os.path.isdir(rb):
        L.append("- **ReceitaBX não encontrada.**"); return
    todos = [os.path.join(r, f) for r, _, fs in os.walk(rb) for f in fs]
    sub = sorted({os.path.relpath(os.path.dirname(f), rb) for f in todos if os.path.dirname(f) != rb})
    efd = [f for f in todos if re.search(r"SPED-EFD(\(\d+\))?\.txt$", f)]
    efdc = [f for f in todos if os.path.basename(f).startswith("PISCOFINS_") and f.endswith(".txt")]
    ecd = [f for f in todos if "SPED-ECD" in f]
    ecf = [f for f in todos if os.path.basename(f).startswith("SPEDECF")]
    L.append(f"- EFD ICMS-IPI: {faixa(meses(efd, r'-(\d{8})-\d{8}-'))}")
    L.append(f"- EFD-Contribuições: {faixa(meses(efdc, r'PISCOFINS_(\d{8})'))}; retificadoras: {sum('Retificadora' in f for f in efdc)}")
    L.append(f"- ECD: {len(ecd)} arquivo(s); ECF: {len(ecf)} arquivo(s)")
    if sub:
        L.append(f"- **SPEDs em subpastas** ({', '.join(sub)}): o localizador de SPEDs da Central desce só 3 níveis; use pasta temporária.")
    dup = [os.path.basename(f) for f in efd if re.search(r"\(\d+\)\.txt$", f)]
    if dup:
        L.append(f"- **Nome fora do padrão** (a Central pode não reconhecer): {', '.join(d[:70] for d in dup)}")
    m1, m2 = set(meses(efd, r'-(\d{8})-\d{8}-')), set(meses(efdc, r'PISCOFINS_(\d{8})'))
    if m1 ^ m2:
        L.append(f"- Competências só em uma das EFD (saem das consultas de cruzamento): {sorted(m1 ^ m2)}")


def ecac(pasta, L):
    e = os.path.join(pasta, "1. Documentos", "E-CAC")
    if not os.path.isdir(e):
        L.append("- **Pasta E-CAC não encontrada.**"); return
    for d in ("DCTF", "DCTF Web", "Pagamentos", "PERDCOMP", "Informe de Rendimento"):
        p = os.path.join(e, d)
        n = len(os.listdir(p)) if os.path.isdir(p) else 0
        L.append(f"- {d}: {n} arquivo(s)" + ("  **(vazio)**" if n == 0 else ""))
    outros = [f for f in os.listdir(e) if os.path.isfile(os.path.join(e, f))]
    L.append(f"- Soltos: {', '.join(o[:50] for o in outros) or 'nenhum'}")
    # Cobertura do PER/DCOMP: pagamento posterior à última transmissão coletada NÃO pode ser dado como "não pedido".
    import datetime
    pp = os.path.join(e, "PERDCOMP")
    if os.path.isdir(pp):
        ds = []
        for f in os.listdir(pp):
            m = re.search(r"PERDCOMP - (\d\d)-(\d\d)-(\d{4})", f)
            if m:
                ds.append(datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))))
        if ds:
            L.append(f"- **Cobertura do PER/DCOMP coletado: transmissões de {min(ds):%d/%m/%Y} a {max(ds):%d/%m/%Y}.** "
                     "DARF arrecadado depois da última data NÃO tem checagem de pedido: baixar o Meu PER/DCOMP atualizado "
                     "no e-CAC antes de propor 'pago a maior', 'saldo' ou 'indébito'.")


def consultas(pasta, L):
    d = os.path.join(pasta, "2. Diagnóstico")
    if not os.path.isdir(d):
        L.append("- **2. Diagnóstico não encontrada.**"); return
    import openpyxl
    achadas = {}
    for sub in ("", "ICMS e IPI", "IRPJ e CSLL"):
        for f in glob.glob(os.path.join(d, sub, "[0-9][0-9][0-9]*.xlsx")):
            if "~$" in f:
                continue
            achadas.setdefault(os.path.basename(f)[:3], []).append(f)
    vaz = {os.path.basename(f)[:3] for f in glob.glob(os.path.join(d, "consultas vazias", "*.xlsx"))}
    faltam, brutas, ilegiveis = [], [], []
    for c in CONSULTAS:
        if c in achadas:
            # D4 (F0, 16/11/2026): consulta que não abre era contada como "presente" em silêncio e só quebrava
            # mais tarde, na análise. Agora é FALHA IMPEDITIVA DA CONSULTA (não do inventário): fica listada com o
            # motivo para ser corrigida antes de analisar. A pasta read_only é sempre fechada (sem close() o
            # openpyxl prende o arquivo e o Excel de automação trava ao salvar).
            wb = None
            try:
                wb = openpyxl.load_workbook(achadas[c][0], read_only=True)
                if wb.sheetnames == ["Planilha"] and c in {"024", "073", "081", "017", "011", "010"}:
                    brutas.append(c)
            except (OSError, zipfile.BadZipFile, KeyError, ValueError, InvalidFileException) as erro:
                ilegiveis.append(f"{c} ({type(erro).__name__}: {erro})")
            finally:
                if wb is not None:
                    wb.close()
        elif c not in vaz and c not in DISPENSADAS:
            faltam.append(c)
    L.append(f"- Presentes: {', '.join(sorted(achadas))}")
    L.append(f"- Vazias (dado inexistente, não faltam): {', '.join(sorted(vaz)) or 'nenhuma'}")
    L.append(f"- **Ausentes (pedir ao Diego para gerar no MA): {', '.join(faltam) or 'nenhuma'}**")
    L.append(f"- **Brutas (aba única 'Planilha'; pedir o processamento): {', '.join(brutas) or 'nenhuma'}**")
    L.append(f"- **Ilegíveis (não abrem; corrigir ou gerar de novo antes de analisar): {'; '.join(ilegiveis) or 'nenhuma'}**")
    papeis = [p for p in ("098", "100", "101") if p not in achadas]
    L.append(f"- Papéis da Central ausentes: {', '.join(papeis) or 'nenhum'}")
    plan = glob.glob(os.path.join(d, "Projeto *.xlsx"))
    if plan:
        wb = openpyxl.load_workbook(plan[0], read_only=True)
        n = sum(1 for r in wb["Oportunidades e Riscos"].iter_rows(min_row=6, max_row=55, values_only=True) if r[1])
        L.append(f"- Planilha do projeto: {os.path.basename(plan[0])[:60]}… com {n} linha(s) preenchida(s)")
    else:
        L.append("- **Planilha do projeto não encontrada.**")
    # regime e forma de tributação
    for pre, sub, rotulo in (("003", "", "Regime PIS/COFINS (003)"), ("071", "IRPJ e CSLL", "Forma de tributação (071)")):
        g = glob.glob(os.path.join(d, sub, pre + "*.xlsx"))
        if not g:
            continue
        ws = openpyxl.load_workbook(g[0], read_only=True, data_only=True).worksheets[0]
        L.append(f"- {rotulo}:")
        for r in ws.iter_rows(values_only=True):
            v = [str(x)[:60] for x in r if x is not None]
            if len(v) >= 3 and (re.match(r"^\d{2}/\d{4}$", v[0]) or re.match(r"^20\d\d$", v[0])):
                L.append("    " + " | ".join(v[:5]))


def rsf(pasta, L):
    try:
        import pdfplumber
    except ImportError:
        L.append("- (pdfplumber ausente: Situação Fiscal não lida)"); return
    g = glob.glob(os.path.join(pasta, "1. Documentos", "E-CAC", "Relat*Situa*.pdf"))
    if not g:
        L.append("- Situação Fiscal: arquivo não encontrado"); return
    with pdfplumber.open(g[0]) as p:
        t = "\n".join((pg.extract_text() or "") for pg in p.pages)
    m = re.search(r"Certidão (Positiva com Efeitos de Negativa|Negativa|Positiva)[^\n]*Validade: (\d{2}/\d{2}/\d{4})", t)
    L.append(f"- Certidão: {m.group(1)} até {m.group(2)}" if m else "- Certidão: não identificada")
    for l in t.split("\n"):
        if re.search(r"Parcelamento: |Valor Suspenso|DEVEDOR|3623-CLT|\d{4}-\d\d - .* DEVEDOR", l):
            L.append("    " + l.strip()[:150])


def atividade(pasta, L):
    """Contexto da atividade ANTES de ler as consultas: CNAE (cabeçalho das consultas e Situação Fiscal)
    e principais tomadores da 011 (saídas). Só lê."""
    dg = os.path.join(pasta, "2. Diagnóstico")
    cn = None
    puladas = []
    import openpyxl
    for f in sorted(glob.glob(os.path.join(dg, "0[0-9][0-9] - *.xlsx")) + glob.glob(os.path.join(dg, "*", "0[0-9][0-9] - *.xlsx"))):
        # D4 (F0, 16/11/2026): busca de melhor esforço. Arquivo que não abre é AVISO (a busca segue no próximo e há
        # fonte alternativa, a Situação Fiscal); mas o nome e o motivo aparecem, em vez de sumir.
        wb = None
        try:
            wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
            for ws in wb:
                for r in ws.iter_rows(min_row=1, max_row=2, values_only=True):
                    for c in r:
                        if isinstance(c, str) and "CNAE" in c:
                            cn = c.strip(); break
                    if cn: break
                if cn: break
        except (OSError, zipfile.BadZipFile, KeyError, ValueError, InvalidFileException) as erro:
            puladas.append(f"{os.path.basename(f)[:3]} ({type(erro).__name__})")
            continue
        finally:
            if wb is not None:
                wb.close()
        if cn: break
    L.append(f"- Cabeçalho das consultas: {cn}" if cn else "- CNAE: não achado no cabeçalho das consultas (ler o cadastro da Situação Fiscal)")
    if puladas:
        L.append(f"- Aviso: consultas ilegíveis na busca do CNAE: {', '.join(puladas)}")
    g = glob.glob(os.path.join(dg, "011 - *.xlsx"))
    if g:
        try:
            import openpyxl, collections
            wb = openpyxl.load_workbook(g[0], read_only=True, data_only=True)
            rows = list(wb["Base"].iter_rows(values_only=True)); ix = {k: i for i, k in enumerate(rows[0])}
            ag = collections.defaultdict(float)
            for r in rows[1:]:
                ag[(str(r[ix["Nome Participante"]])[:40], str(r[ix["CST Cofins"]]))] += float(r[ix["Vlr Item"]] or 0)
            L.append("- Principais tomadores nas saídas (011, valor do item por CST):")
            for (n, cst), v in sorted(ag.items(), key=lambda x: -x[1])[:10]:
                L.append(f"    {n} | CST {cst} | {v:,.0f}")
        except Exception as e:
            L.append(f"- 011: não lida ({e})")
    try:
        from validar_iss import validar as _vi
        fl = _vi(pasta)
        L.append("- **ISS (Tema 118): avaliação " + ("em dia." if not fl else "PENDENTE: " + fl[0][:140]) + "** (scripts/iss_base.py; validar_iss.py)")
    except Exception as e:
        L.append(f"- ISS: validador indisponível ({e})")
    L.append("- Leia `references/atividade.md` e registre o contexto (atividade, tomadores, cenários setoriais) antes de analisar.")


def central(cnpj, L):
    base = os.path.expandvars(r"%LOCALAPPDATA%\CeCAC\clientes")
    if not cnpj or not os.path.isdir(base):
        return
    ach = [d for d in os.listdir(base) if d.startswith(cnpj)]
    L.append(f"- Pasta da empresa na Central: {ach[0] if ach else 'NÃO EXISTE (criar sem ponto final no nome)'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--cnpj", default=""); ap.add_argument("--saida", default="")
    a = ap.parse_args(); L = [f"# Inventário — {os.path.basename(a.pasta.rstrip(os.sep))}", ""]
    for titulo, fn in (("SPEDs (ReceitaBX)", speds), ("E-CAC (pasta do cliente)", ecac), ("Consultas do MA e planilha", consultas), ("Atividade e tomadores (contexto)", atividade), ("Situação Fiscal", rsf)):
        L += ["", f"## {titulo}"]; fn(a.pasta, L)
    if a.cnpj:
        L += ["", "## Central"]; central(re.sub(r"\D", "", a.cnpj), L)
    txt = "\n".join(L)
    print(txt)
    dest = a.saida or os.path.join(a.pasta, "2. Diagnóstico", "_Análise das consultas", "inventario.md")
    if os.path.isdir(os.path.dirname(dest)):
        open(dest, "w", encoding="utf-8").write(txt + "\n"); print(f"\n(salvo em {dest})")
