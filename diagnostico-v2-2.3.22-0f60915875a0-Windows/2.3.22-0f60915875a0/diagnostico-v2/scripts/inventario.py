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
    L.append(f"- EFD ICMS-IPI: {faixa(meses(efd, r'-((?:19|20)\d{6})-(?:19|20)\d{6}-'))}")
    L.append(f"- EFD-Contribuições: {faixa(meses(efdc, r'PISCOFINS_(\d{8})'))}; retificadoras: {sum('Retificadora' in f for f in efdc)}")
    L.append(f"- ECD: {len(ecd)} arquivo(s); ECF: {len(ecf)} arquivo(s)")
    if sub:
        L.append(f"- **SPEDs em subpastas** ({', '.join(sub)}): o localizador de SPEDs da Central desce só 3 níveis; use pasta temporária.")
    dup = [os.path.basename(f) for f in efd if re.search(r"\(\d+\)\.txt$", f)]
    if dup:
        L.append(f"- **Nome fora do padrão** (a Central pode não reconhecer): {', '.join(d[:70] for d in dup)}")
    m1, m2 = set(meses(efd, r'-((?:19|20)\d{6})-(?:19|20)\d{6}-')), set(meses(efdc, r'PISCOFINS_(\d{8})'))
    if m1 ^ m2:
        L.append(f"- Competências só em uma das EFD (saem das consultas de cruzamento): {sorted(m1 ^ m2)}")


PASTAS_ECAC = ("DCTF", "DCTF Web", "Pagamentos", "PERDCOMP", "Informe de Rendimento")


def pasta_ecac(pasta):
    """Pasta dos documentos do e-CAC, pela mesma regra de central_analises.copiar_ecac (CP02): `1. Documentos\\E-CAC`
    ou, no layout SK, DCTF, DCTF Web, Pagamentos, PERDCOMP e Informe direto em `1. Documentos`. None se nenhuma existir."""
    docs = os.path.join(pasta, "1. Documentos")
    e = os.path.join(docs, "E-CAC")
    if os.path.isdir(e):
        return e
    if any(os.path.isdir(os.path.join(docs, d)) for d in PASTAS_ECAC):
        return docs
    return None


def ecac(pasta, L):
    e = pasta_ecac(pasta)
    if e is None:
        L.append("- **Documentos do e-CAC não encontrados (nem `1. Documentos\\E-CAC`, nem DCTF/Pagamentos/PERDCOMP em `1. Documentos`).**"); return
    direto = os.path.basename(e) != "E-CAC"
    if direto:
        L.append("- Layout sem pasta E-CAC: documentos do e-CAC direto em `1. Documentos` (mesma regra da Central).")
    for d in PASTAS_ECAC:
        p = os.path.join(e, d)
        n = len(os.listdir(p)) if os.path.isdir(p) else 0
        L.append(f"- {d}: {n} arquivo(s)" + ("  **(vazio)**" if n == 0 else ""))
    if direto:
        # Em `1. Documentos` há outros arquivos do cliente (certificado, planilhas): não lista nomes soltos.
        L.append(f"- Situação Fiscal (PDF): {len(glob.glob(os.path.join(e, 'Relat*Situa*.pdf')))} arquivo(s)")
    else:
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
        # 2.3.16 (P0-07, CLIENTE_910 119): a consulta de processamento lista todos os PER/DCOMP (121 na CLIENTE_910, 12 com PDF); sem
        # ela, as DCOMP do eSocial viraram "crédito de origem desconhecida"
        cons = sorted(f for f in os.listdir(pp) if re.match(r"consulta_processamento_.*\.xlsx$", f, re.I)
                      and "_triagem" not in f.lower() and not f.startswith("~$"))
        if cons:
            try:
                from collections import Counter
                from pathlib import Path as _P
                from rotinas import perdcomp_processamento as RP
                regs = RP.ler(_P(pp) / cons[-1])
                pdfs = " ".join(os.listdir(pp))
                origem = Counter(RP.origem_credito(r["tipo_credito"]) for r in regs
                                 if RP.grupo_situacao(r["situacao"]) != "substituido")
                sem_pdf = sum(1 for r in regs if r["numero"] not in pdfs)
                L.append(f"- **Consulta de processamento do e-CAC ({cons[-1]}): {len(regs)} PER/DCOMP, {sem_pdf} sem PDF.** "
                         "Vigentes por origem do crédito: " + "; ".join(f"{k}: {v}" for k, v in origem.most_common())
                         + ". Origem e situação de cada um em `_base/papeis/perdcomp_processamento.json`: compensação não "
                         "é 'crédito de origem desconhecida' sem consultá-lo.")
            except Exception as erro:              # noqa: BLE001 — o inventário não para por uma planilha
                L.append(f"- Consulta de processamento do e-CAC ({cons[-1]}) ilegível: {type(erro).__name__}: {erro}")


SUBPASTAS_CONSULTAS = ("ICMS E IPI", "IRPJ E CSLL", "PIS E COFINS")
PASTA_VAZIAS = "CONSULTAS VAZIAS"
RX_PREFIXO = re.compile(r"^((?:\d{3})(?:\s*(?:,|\be\b|\+|&)\s*\d{3})*)(?=\s*-)")   # '010 - …', '004, 005 - …', '007 e 008 - …'


def carregar_catalogo():
    import json
    arq = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "catalogo_consultas.json")
    with open(arq, encoding="utf-8-sig") as f:
        return json.load(f)


def codigos_do_arquivo(nome, catalogo):
    """(códigos, bruto) de um arquivo de consulta (CP07). Nome renomeado: começa pelo código de 3 dígitos do catálogo
    seguido de " - " (padrão `NNN - EMPRESA - …` do renomeador). Nome bruto do MA: sem esse prefixo, reconhecido pelo
    radical do catálogo (o mesmo que o Renomear.ps1 usa). Sem nenhum dos dois: ([], False)."""
    cons = catalogo["consultas"]
    m = RX_PREFIXO.match(nome)
    prefixo = re.findall(r"\d{3}", m.group(1)) if m else []
    if any(c in cons for c in prefixo):
        return [c for c in prefixo if c in cons], False
    base = os.path.splitext(nome)[0]
    cods = [c for c, v in cons.items() if v.get("radical") and re.search(v["radical"], base, re.IGNORECASE)]
    if cods:
        return cods, True
    return prefixo, False          # papel numerado fora do catálogo (104, 105…): presente, como antes


def reconhecer_consultas(diag, catalogo=None):
    """Consultas em `2. Diagnóstico`, nas subpastas de tributo e em `consultas vazias` (nomes de pasta sem diferença de
    maiúsculas). Devolve {"achadas": {cód: [arquivos]}, "vazias": {cód: [...]}, "nome_bruto": {cód: [...]}}; consulta com
    nome bruto do MA não é dada como ausente: o inventário pede o renomeador antes do BAT."""
    catalogo = catalogo or carregar_catalogo()
    ext = tuple(e.lower() for e in catalogo.get("extensoes", (".xlsx",)))
    pastas = [(diag, False)]
    for sub in sorted(os.listdir(diag)) if os.path.isdir(diag) else []:
        cheio = os.path.join(diag, sub)
        if os.path.isdir(cheio) and sub.upper() in SUBPASTAS_CONSULTAS + (PASTA_VAZIAS,):
            pastas.append((cheio, sub.upper() == PASTA_VAZIAS))
    r = {"achadas": {}, "vazias": {}, "nome_bruto": {}}
    for pasta, vazia in pastas:
        for nome in sorted(os.listdir(pasta)):
            f = os.path.join(pasta, nome)
            if nome.startswith("~$") or not os.path.isfile(f) or not nome.lower().endswith(ext):
                continue
            cods, bruto = codigos_do_arquivo(nome, catalogo)
            for c in cods:
                r["vazias" if vazia else "nome_bruto" if bruto else "achadas"].setdefault(c, []).append(f)
    return r


def consultas(pasta, L):
    from dxc_indice import inventariar_096
    inventariar_096(pasta, L)
    d = os.path.join(pasta, "2. Diagnóstico")
    if not os.path.isdir(d):
        L.append("- **2. Diagnóstico não encontrada.**"); return
    import openpyxl
    rec = reconhecer_consultas(d)
    achadas, vaz, nome_bruto = rec["achadas"], set(rec["vazias"]), rec["nome_bruto"]
    faltam, brutas, ilegiveis = [], [], []
    for c in CONSULTAS:
        if c in achadas:
            # D4 (F0, 16/11/2026): consulta que não abre era contada como "presente" em silêncio e só quebrava
            # mais tarde, na análise. Agora é FALHA IMPEDITIVA DA CONSULTA (não do inventário): fica listada com o
            # motivo para ser corrigida antes de analisar. A pasta read_only é sempre fechada (sem close() o
            # openpyxl prende o arquivo e o Excel de automação trava ao salvar).
            wb = None
            arq = next((f for f in achadas[c] if f.lower().endswith((".xlsx", ".xlsm"))), None)
            if arq is None:
                continue                          # .xls/.csv: o openpyxl não abre; a leitura fica para a análise
            try:
                wb = openpyxl.load_workbook(arq, read_only=True)
                if wb.sheetnames == ["Planilha"] and c in {"010", "011", "017", "024", "032", "073", "081"}:
                    brutas.append(c)
            except (OSError, zipfile.BadZipFile, KeyError, ValueError, InvalidFileException) as erro:
                ilegiveis.append(f"{c} ({type(erro).__name__}: {erro})")
            finally:
                if wb is not None:
                    wb.close()
        elif c not in vaz and c not in DISPENSADAS and c not in nome_bruto:
            faltam.append(c)
    L.append(f"- Presentes: {', '.join(sorted(achadas))}")
    L.append(f"- Vazias (dado inexistente, não faltam): {', '.join(sorted(vaz)) or 'nenhuma'}")
    if nome_bruto:
        L.append("- **Nome bruto do MA (consulta presente, sem o padrão `NNN - EMPRESA - …`; rodar o renomeador antes do BAT): "
                 + "; ".join(f"{c} ({os.path.basename(nome_bruto[c][0])[:70]})" for c in sorted(nome_bruto)) + "**")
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
    # regime e forma de tributação (aba Base, em qualquer subpasta; datas como data ou texto)
    L.extend(regime_e_forma(d))


def _mes_txt(v):
    if hasattr(v, "year"):
        return f"{v.month:02d}/{v.year}"
    t = str(v or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})", t) or None
    if m:
        return f"{m.group(2)}/{m.group(1)}"
    m = re.match(r"^\d{2}/(\d{2})/(\d{4})", t)
    return f"{m.group(1)}/{m.group(2)}" if m else t[:7]


def regime_e_forma(d):
    """Regime por mês (003, faixas contínuas) e forma de tributação por ano (071), lidos da aba Base.
    Antes só lia a 1ª aba com período em texto MM/AAAA e só na raiz (ficava vazio com a saída atual do BAT)."""
    try:
        import openpyxl
        from localizar import localizar
    except ImportError as erro:
        return [f"- [AVISO] localizador indisponível ({erro}); regime e forma não lidos"]
    out = []
    for codigo, rotulo, col_p, cols in (("003", "Regime PIS/COFINS (003)", "Período", ("Regime Incidência Tributária",)),
                                        ("071", "Forma de tributação (071)", "Período Inicial", ("Forma Tributação", "Forma Apuração"))):
        c = localizar(d, codigo)
        if c is None or c.vazia:
            out.append(f"- {rotulo}: consulta {'vazia' if c else 'ausente'}")
            continue
        try:
            wb = openpyxl.load_workbook(c.abrir, read_only=True, data_only=True)
            ws = wb["Base"] if "Base" in wb.sheetnames else wb.worksheets[0]
            ws.reset_dimensions()
            linhas = ws.iter_rows(values_only=True)
            cab = [str(x or "").strip() for x in next(linhas, [])]
            ip = cab.index(col_p) if col_p in cab else None
            ic = [i for i, h in enumerate(cab) if h in cols]
            dados = [(_mes_txt(r[ip]), " · ".join(str(r[i]) for i in ic if i < len(r) and r[i] is not None))
                     for r in linhas if r and ip is not None and ip < len(r) and r[ip] is not None]
            wb.close()
        except (OSError, KeyError, ValueError, StopIteration) as erro:
            out.append(f"- [AVISO] {rotulo}: não li {c.caminho.name} ({type(erro).__name__}: {erro})")
            continue
        if not dados:
            out.append(f"- {rotulo}: sem linhas reconhecidas (cabeçalho {cab[:6]})")
            continue
        out.append(f"- {rotulo}:")
        ini, atual, ant = dados[0][0], dados[0][1], dados[0][0]
        for mes, val in dados[1:] + [(None, None)]:
            if val != atual:
                out.append(f"    {ini}{'–' + ant if ant != ini else ''}: {atual}")
                ini, atual = mes, val
            ant = mes
    return out


ARQ_SF_JSON = os.path.join("1. Documentos", "Dados", "situacao_fiscal.json")
RX_PERIODO_SIMPLES = re.compile(r"^\s*(\d{2}/\d{2}/\d{4})(?:\s+(\d{2}/\d{2}/\d{4}))?\s*$")


def exclusoes_simples(linhas):
    """Períodos de opção pelo Simples Nacional no cadastro da Situação Fiscal: [(inclusão, exclusão ou None)] em
    datetime.date. Lê as linhas depois de "Opção pelo Simples Nacional" (cabeçalho "Inclusão Exclusão" ignorado)."""
    import datetime
    dt = lambda s: datetime.datetime.strptime(s, "%d/%m/%Y").date() if s else None
    out, dentro = [], False
    for l in linhas:
        l = str(l)
        if re.search(r"Op\w*o pelo Simples Nacional", l, re.IGNORECASE):
            dentro = True; continue
        if not dentro:
            continue
        if re.fullmatch(r"\s*Inclus\w*o\s+Exclus\w*o\s*", l, re.IGNORECASE):
            continue
        m = RX_PERIODO_SIMPLES.match(l)
        if not m:
            dentro = False; continue
        out.append((dt(m.group(1)), dt(m.group(2))))
    return out


def ler_situacao_fiscal(pasta):
    """Situação Fiscal do cliente: PDF (`Relat*Situa*.pdf` na pasta do e-CAC, CP02) ou, sem PDF, o JSON já extraído
    em `1. Documentos/Dados/situacao_fiscal.json`. Devolve {"fonte", "linhas", "certidao": (tipo, validade) | None,
    "simples": [(inclusão, exclusão)]} ou {"fonte": None, "motivo": ...}."""
    import json
    e = pasta_ecac(pasta)
    pdfs = sorted(glob.glob(os.path.join(e, "Relat*Situa*.pdf"))) if e else []
    if pdfs:
        try:
            import pdfplumber
        except ImportError:
            print("[AVISO] pdfplumber ausente: Situação Fiscal em PDF não lida; tentando Dados/situacao_fiscal.json", file=sys.stderr)
        else:
            with pdfplumber.open(pdfs[0]) as p:
                t = "\n".join((pg.extract_text() or "") for pg in p.pages)
            linhas = t.split("\n")
            m = re.search(r"Certidão (Positiva com Efeitos de Negativa|Negativa|Positiva)[^\n]*Validade: (\d{2}/\d{2}/\d{4})", t)
            return {"fonte": pdfs[0], "linhas": linhas, "certidao": (m.group(1), m.group(2)) if m else None,
                    "simples": exclusoes_simples(linhas)}
    arq = os.path.join(pasta, ARQ_SF_JSON)
    if os.path.isfile(arq):
        try:
            with open(arq, encoding="utf-8-sig") as f:
                j = json.load(f)
        except (OSError, ValueError) as erro:
            print(f"[AVISO] situacao_fiscal.json ilegível ({type(erro).__name__}: {erro})", file=sys.stderr)
            return {"fonte": None, "motivo": f"situacao_fiscal.json ilegível ({type(erro).__name__})"}
        linhas = [str(b) for s in (j.get("secoes") or []) if isinstance(s, dict) for b in (s.get("brutas") or [])]
        c = j.get("certidao") or {}
        return {"fonte": arq, "linhas": linhas, "certidao": (c.get("tipo"), c.get("validade")) if c.get("tipo") else None,
                "simples": exclusoes_simples(linhas)}
    return {"fonte": None, "motivo": "arquivo não encontrado (nem PDF no e-CAC, nem Dados/situacao_fiscal.json)"}


def rsf(pasta, L):
    sf = ler_situacao_fiscal(pasta)
    if not sf.get("fonte"):
        L.append(f"- Situação Fiscal: {sf.get('motivo')}"); return
    L.append(f"- Fonte: {'PDF do e-CAC' if sf['fonte'].lower().endswith('.pdf') else ARQ_SF_JSON.replace(os.sep, '/')}")
    L.append(f"- Certidão: {sf['certidao'][0]} até {sf['certidao'][1]}" if sf["certidao"] else "- Certidão: não identificada")
    for inc, exc in sf["simples"]:
        L.append(f"- Simples Nacional: incluída em {inc:%d/%m/%Y}" + (f", excluída em {exc:%d/%m/%Y}" if exc else ", sem exclusão"))
    for l in sf["linhas"]:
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
