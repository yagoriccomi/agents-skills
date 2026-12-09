"""Prepara a empresa na Central e roda as análises 100, 101 e 098 sem coletar nada no e-CAC.

Uso:  python central_analises.py "<pasta do cliente>" <CNPJ> [--razao "NOME DA EMPRESA"] [--dry-run]

Passos (com autorização do Diego):
 1. cria `%LOCALAPPDATA%\\CeCAC\\clientes\\<CNPJ> - <RAZÃO sem ponto final>\\output` e copia o E-CAC do cliente;
 2. converte os informes de rendimentos de UTF-8 para latin-1 (a 098 lê em latin-1) — só nas cópias da Central;
 3. se os SPEDs estão em subpastas ou com `(1)` no nome (o localizador da Central desce só 3 níveis), monta uma pasta
    temporária com todos eles e a usa como CLIENTE_PASTA; os papéis saem com o nome do pool e são copiados para
    `2. Diagnóstico` (as cópias anteriores ficam em _Análise das consultas/Histórico/Backups);
 4. roda dctf_dec_exportar, perdcomp_saldo_credito_run (100), debitos_quitacao_run (101) e retencoes_fonte_run (098).
Requer Python 3.14 com pandas/openpyxl/pdfplumber no PATH e a instalação da Central em %LOCALAPPDATA%\\CeCAC.
A Central roda em cada computador; se a porta não for a 5678, defina CENTRAL_PORTA (por exemplo `setx CENTRAL_PORTA 5680`).
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from datetime import datetime
sys.stdout.reconfigure(encoding="utf-8")

CECAC = os.path.expandvars(r"%LOCALAPPDATA%\CeCAC")
SPED_RX = re.compile(r"(SPED-EFD(\(\d+\))?\.txt|SPED-ECD\.txt)$|^PISCOFINS_.*\.(txt|rec)$|^SPEDECF-.*\.txt$")


def url_central():
    """Endereço da Central neste computador. A porta é de cada PC: variável CENTRAL_PORTA (padrão 5678);
    CENTRAL_URL troca o endereço inteiro."""
    return (os.environ.get("CENTRAL_URL") or "http://127.0.0.1:%s" % os.environ.get("CENTRAL_PORTA", "5678")).rstrip("/")


def razao_do_cadastro(cnpj):
    url = url_central() + "/api/empresas"
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            for e in json.load(r):
                if e["cnpj"] == cnpj:
                    return e["razao_social"]
    except Exception as erro:
        # sem a Central no ar a razão social não vem do cadastro: avisa quem coordena em vez de seguir calado
        print("[AVISO] Central não respondeu em %s (%s: %s). Confira se ela está aberta e a porta em CENTRAL_PORTA; "
              "a razão social terá de vir por --razao." % (url, type(erro).__name__, erro))
    return ""


def pasta_speds_ok(pasta):
    """Mesma regra da Central: ReceitaBX com SPED direto, ou subpasta até 3 níveis abaixo da pasta do cliente."""
    rb = os.path.join(pasta, "1. Documentos", "ReceitaBX")
    tem = lambda p: os.path.isdir(p) and any(re.search(r"(SPED-EFD\.txt|SPEDECF-.*\.txt|^PISCOFINS_.*\.txt)$", n) for n in os.listdir(p))
    return tem(rb) and not any("(1)" in n for n in os.listdir(rb))


def copiar_ecac(pasta, out):
    docs = os.path.join(pasta, "1. Documentos")
    src = os.path.join(docs, "E-CAC")
    if not os.path.isdir(src):       # layout SK: DCTF, DCTF Web, Pagamentos etc. direto em 1. Documentos
        src = docs
    for d in ("DCTF", "DCTF Web", "Informe de Rendimento", "PERDCOMP", "Pagamentos"):
        dst = os.path.join(out, d); os.makedirs(dst, exist_ok=True)
        for f in glob.glob(os.path.join(src, d, "*")):
            if not os.path.exists(os.path.join(dst, os.path.basename(f))):
                shutil.copy2(f, dst)
        print(f"  {d}: {len(os.listdir(dst))}")
    sf = os.path.join(out, "Situacao Fiscal"); os.makedirs(sf, exist_ok=True)
    for f in glob.glob(os.path.join(src, "Relat*Situa*.pdf")):
        shutil.copy2(f, sf)


def converter_informes(out):
    n = 0
    for f in glob.glob(os.path.join(out, "Informe de Rendimento", "*.txt")):
        b = open(f, "rb").read()
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError:
            continue
        try:
            open(f, "wb").write(t.encode("latin-1")); n += 1
        except UnicodeEncodeError:
            print(f"  não converte: {f}")
    print(f"  informes convertidos para latin-1: {n}")


def montar_speds_temporarios(pasta, cnpj):
    base = os.path.join(tempfile.gettempdir(), f"{cnpj}_cliente")
    base = tempfile.mkdtemp(prefix=f"cecac-speds-{cnpj}-")
    rb = os.path.join(base, "1. Documentos", "ReceitaBX"); os.makedirs(rb); os.makedirs(os.path.join(base, "2. Diagnóstico"))
    n = 0
    for r, _, fs in os.walk(os.path.join(pasta, "1. Documentos", "ReceitaBX")):
        for f in fs:
            if SPED_RX.search(f):
                shutil.copy2(os.path.join(r, f), os.path.join(rb, f.replace("(1)", ""))); n += 1
    print(f"  pasta temporária de SPEDs: {base} ({n} arquivos)")
    return base


def rodar(script, env, out):
    r = subprocess.run(["node", os.path.join("src", script)], cwd=CECAC, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    linhas = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    for l in linhas[-8:]:
        print("   ", l[:230])
    return r.returncode


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("cnpj"); ap.add_argument("--razao", default=""); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--so-monetizacao", action="store_true",
                    help="roda só monetizacao_tributos_run.js (depois do motor, com a carteira nova); não refaz 098/100/101")
    a = ap.parse_args(); cnpj = re.sub(r"\D", "", a.cnpj)
    if a.so_monetizacao:
        # Fechamento integral (24/11/2026): a monetização lê a carteira; roda depois do motor e regrava só o JSON e os
        # papéis 104/105, que não são fonte de recibo nem de trilha (sem cascata de hashes). Sem coleta no e-CAC.
        env = {**os.environ, "EMPRESA_CNPJ": cnpj, "CLIENTE_PASTA": a.pasta, "PYTHONIOENCODING": "utf-8"}
        print(f"Monetização da Central para {cnpj} (carteira de {a.pasta}); workspace: {os.environ.get('WORKSPACE_DIR') or 'padrão da Central'}")
        if a.dry_run:
            print("(dry-run: nada foi feito)"); sys.exit(0)
        codigo = rodar("monetizacao_tributos_run.js", env, None)
        destino = os.path.join(a.pasta, "2. Diagnóstico", "_Análise das consultas", "Central")
        os.makedirs(destino, exist_ok=True)
        reg = os.path.join(destino, "execucao_analises.json")
        try:
            dados = json.load(open(reg, encoding="utf8")) if os.path.exists(reg) else {"cnpj": cnpj, "etapas": []}
        except ValueError as erro:
            print(f"[AVISO] execucao_analises.json ilegível ({erro}); recriado")
            dados = {"cnpj": cnpj, "etapas": []}
        dados.setdefault("etapas", []).append({"etapa": "monetizacao_tributos_run.js (após o motor)", "codigo": codigo,
                                              "estado": "concluida" if codigo == 0 else "falhou", "em": datetime.now().isoformat()})
        with open(reg, "w", encoding="utf8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        if codigo:
            print("[ERRO] monetização da Central falhou (detalhe acima)")
            sys.exit(1)
        print("Monetização atualizada com a carteira final.")
        sys.exit(0)
    razao = (a.razao or razao_do_cadastro(cnpj)).rstrip(". ").strip()
    if not razao:
        sys.exit("Informe --razao (a Central não devolveu o cadastro).")
    out = os.path.join(CECAC, "clientes", f"{cnpj} - {razao}", "output")
    usar_temp = not pasta_speds_ok(a.pasta)
    print(f"Empresa: {cnpj} - {razao}\nSaída da Central: {out}\nSPEDs: {'pasta temporária (subpastas ou (1) no nome)' if usar_temp else 'pasta do cliente'}")
    if a.dry_run:
        print("(dry-run: nada foi feito)"); sys.exit(0)
    os.makedirs(out, exist_ok=True)
    print("1. Copiando E-CAC"); copiar_ecac(a.pasta, out)
    print("2. Informes"); converter_informes(out)
    cliente = montar_speds_temporarios(a.pasta, cnpj) if usar_temp else a.pasta
    env = {**os.environ, "EMPRESA_CNPJ": cnpj, "CLIENTE_PASTA": cliente, "PYTHONIOENCODING": "utf-8"}
    print("3. Análises")
    resultados = []
    for s in ("dctf_dec_exportar.js", "perdcomp_saldo_credito_run.js", "debitos_quitacao_run.js", "retencoes_fonte_run.js"):
        print(f"  == {s}"); codigo = rodar(s, env, out)
        resultados.append({"etapa": s, "codigo": codigo, "estado": "concluida" if codigo == 0 else "falhou"})
    if usar_temp:
        dst = os.path.join(a.pasta, "2. Diagnóstico")
        backup = os.path.join(dst, "_Análise das consultas", "Histórico", "Backups",
                              "Central_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        os.makedirs(backup, exist_ok=True)
        pool = re.sub(r"\s*-\s*\d+$", "", os.path.basename(a.pasta.rstrip("\\/")))
        for f in glob.glob(os.path.join(cliente, "2. Diagnóstico", "*.xlsx")):
            nome = os.path.basename(f); alvo = os.path.join(dst, nome.replace(os.path.basename(cliente), pool))
            if os.path.exists(alvo):
                shutil.move(alvo, os.path.join(backup, os.path.basename(alvo)))
            shutil.copy2(f, alvo); print(f"  papel copiado: {os.path.basename(alvo)[:80]}")
    # Monetização lê a pasta real: inclui a carteira e não confunde temporário de SPED com cliente.
    env["CLIENTE_PASTA"] = a.pasta
    codigo = rodar("monetizacao_tributos_run.js", env, out)
    resultados.append({"etapa": "monetizacao_tributos_run.js", "codigo": codigo, "estado": "concluida" if codigo == 0 else "falhou"})
    destino = os.path.join(a.pasta, "2. Diagnóstico", "_Análise das consultas", "Central")
    os.makedirs(destino, exist_ok=True)
    with open(os.path.join(destino, "execucao_analises.json"), "w", encoding="utf8") as f:
        json.dump({"em": datetime.now().isoformat(), "cnpj": cnpj, "central": CECAC, "etapas": resultados}, f, ensure_ascii=False, indent=2)
    falhas = [r["etapa"] for r in resultados if r["codigo"]]
    if falhas:
        print("Análises independentes executadas. Resolver as etapas com falha: " + ", ".join(falhas))
        sys.exit(1)
    print("Análises concluídas. Monetização por tributo disponível na Central e no acervo do diagnóstico.")
