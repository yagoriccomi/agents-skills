#!/usr/bin/env python3
"""
inspecionar.py — Mapeia colunas dos arquivos de Notas e Créditos
================================================================
Parte da skill pis-cofins-credito.

Uso:
    # Inspecionar os dois arquivos e mapear colunas:
    python3 inspecionar.py --notas "Notas.xlsx" --creditos "Creditos.xlsx"

    # Calcular letras das novas colunas dado N colunas originais:
    python3 inspecionar.py --calc-cols 83
"""

import zipfile, re, sys, argparse
import lxml.etree as ET


def idx_to_col(n):
    """Converte índice 1-based para letra de coluna Excel (A, B, ..., ZZ)."""
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def col_to_idx(col):
    """Converte letra de coluna Excel para índice 1-based."""
    n = 0
    for c in col.upper():
        n = n * 26 + (ord(c) - 64)
    return n


def load_ss(path):
    """Carrega sharedStrings.xml → lista de strings."""
    with zipfile.ZipFile(path) as z:
        if 'xl/sharedStrings.xml' not in z.namelist():
            return []
        xml = z.read('xl/sharedStrings.xml')
    NS   = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    root = ET.fromstring(xml)
    ss   = []
    for si in root.findall(f'{NS}si'):
        t = si.find(f'.//{NS}t')
        ss.append(t.text if t is not None and t.text else '')
    return ss


def read_header_row(path, sheet_n=1):
    """Lê a primeira linha do xlsx e retorna lista de (col_letter, value)."""
    sheet_xml = f'xl/worksheets/sheet{sheet_n}.xml'
    ss        = load_ss(path)
    headers   = []

    with zipfile.ZipFile(path) as z:
        with z.open(sheet_xml) as f:
            buf = bytearray()
            found = False
            for raw in iter(lambda: f.read(65536), b''):
                buf.extend(raw)
                rs = buf.find(b'<row r="1"')
                if rs < 0:
                    del buf[:max(0, len(buf) - 20)]
                    continue
                re_ = buf.find(b'</row>', rs)
                if re_ < 0:
                    continue
                row_b = bytes(buf[rs:re_ + 6])
                found = True

                # Encontrar todas as células
                for m in re.finditer(rb'<c r="([A-Z]+)1"[^>]*>(.*?)</c>', row_b, re.DOTALL):
                    col_letter = m.group(1).decode()
                    cell_b     = m.group(0)

                    t_m   = re.search(rb't="([^"]*)"', cell_b)
                    ctype = t_m.group(1).decode() if t_m else ''

                    if ctype == 's':
                        v_m = re.search(rb'<v>(\d+)</v>', cell_b)
                        val = ss[int(v_m.group(1))] if v_m and int(v_m.group(1)) < len(ss) else ''
                    elif ctype == 'inlineStr':
                        t2  = re.search(rb'<t>([^<]*)</t>', cell_b)
                        val = t2.group(1).decode('utf-8', errors='replace') if t2 else ''
                    else:
                        v_m = re.search(rb'<v>([^<]*)</v>', cell_b)
                        val = v_m.group(1).decode('utf-8', errors='replace') if v_m else ''

                    headers.append((col_letter, val))
                break

    return headers


def print_headers(label, headers, highlight_names):
    """Imprime cabeçalhos com destaque para os mais relevantes."""
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")
    print(f"  {'Col':<6} {'Índice':>6}  Valor")
    print(f"  {'-'*52}")
    for col, val in headers:
        idx  = col_to_idx(col)
        mark = '  ◄' if any(h.lower() in val.lower() for h in highlight_names) else ''
        print(f"  {col:<6} {idx:>6}  {val}{mark}")


def find_col(headers, keywords):
    """Encontra a letra da coluna cujo cabeçalho contém qualquer keyword."""
    for col, val in headers:
        if any(k.lower() in val.lower() for k in keywords):
            return col
    return '?'


def calc_new_cols(n_orig, n_new=18):
    """Retorna lista de letras para as N novas colunas após n_orig originais."""
    return [idx_to_col(n_orig + i + 1) for i in range(n_new)]


# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════

parser = argparse.ArgumentParser(description='Inspeciona colunas para a skill pis-cofins-credito')
parser.add_argument('--notas',     help='Caminho do arquivo de Notas (.xlsx)')
parser.add_argument('--creditos',  help='Caminho do arquivo de Créditos (.xlsx)')
parser.add_argument('--calc-cols', type=int, metavar='N',
                    help='Calcula letras das 12 novas colunas dado N colunas originais')
args = parser.parse_args()

# Modo --calc-cols
if args.calc_cols:
    cols = calc_new_cols(args.calc_cols)
    print(f"\nPara {args.calc_cols} colunas originais, as 12 novas colunas serão:")
    print(f"  NEW_COLS = {cols}")
    print(f"\n  Cabeçalhos:")
    labels = ['CST PIS', 'Base PIS', 'Aliq PIS', 'Vlr PIS',
              'CST Cofins', 'Base Cofins', 'Aliq Cofins', 'Vlr Cofins',
              'Vlr Total Produtos', 'Aplica', 'Considera', 'Validacao',
              'IPI', 'ICMS-ST', 'FCP-ST', 'Vlr Ajustado', 'Valid. Ajustada', 'Valid. Final']
    for col, lbl in zip(cols, labels):
        print(f"    {col}: {lbl}")
    sys.exit(0)

if not args.notas or not args.creditos:
    parser.print_help()
    sys.exit(1)

# ── Inspecionar arquivo de Notas ─────────────────────────────────
print(f"\nLendo cabeçalhos: {args.notas}")
hdr_notas = read_header_row(args.notas, sheet_n=1)
n_orig    = len(hdr_notas)

highlight_notas = ['chave', 'nfe', 'descr', 'vlr total', 'situacao', 'situação', 'cfop']
print_headers(f"NOTAS — {n_orig} colunas", hdr_notas, highlight_notas)

# Sugestões automáticas para Notas
c_chave  = find_col(hdr_notas, ['chv_nfe', 'chave nf', 'chave_nf'])
c_descr  = find_col(hdr_notas, ['descr_item', 'descrição', 'descricao'])
c_vlrtot = find_col(hdr_notas, ['vlr total nf', 'vl_item', 'valor total'])
c_situac = find_col(hdr_notas, ['situacao', 'situação'])
c_cfop   = find_col(hdr_notas, ['cfop_permite', 'cfop permite'])

print(f"\n  Sugestão de mapeamento para pipeline.py (NOTAS):")
print(f"    COL_N_CHAVE   = '{c_chave}'   # Chave NF-e")
print(f"    COL_N_DESCR   = '{c_descr}'   # Descrição do item")
print(f"    COL_N_VLRTOT  = '{c_vlrtot}'  # Vlr Total NF")
print(f"    COL_N_SITUAC  = '{c_situac}'  # Situação EFD (Considera)")
print(f"    COL_N_CFOP    = '{c_cfop}'    # CFOP permite crédito (Considera)")

new_cols = calc_new_cols(n_orig)
print(f"\n  Novas colunas (após {n_orig} originais):")
print(f"    NEW_COLS = {new_cols}")

# ── Inspecionar arquivo de Créditos ──────────────────────────────
print(f"\nLendo cabeçalhos: {args.creditos}")
hdr_cred = read_header_row(args.creditos, sheet_n=1)

highlight_cred = ['chave', 'descr', 'vlr total', 'cst', 'base', 'aliq', 'pis', 'cofin']
print_headers(f"CRÉDITOS — {len(hdr_cred)} colunas", hdr_cred, highlight_cred)

# Sugestões automáticas para Créditos
cc_chave  = find_col(hdr_cred, ['chave nf', 'chv_nfe'])
cc_descr  = find_col(hdr_cred, ['descrição', 'descricao', 'descr'])
cc_vltot  = find_col(hdr_cred, ['vlr total produtos', 'vlr total prod', 'vlr total nf'])
cc_cstpis = find_col(hdr_cred, ['cst pis'])
cc_bcpis  = find_col(hdr_cred, ['base cálculo pis', 'base calculo pis', 'vlr base pis'])
cc_alqpis = find_col(hdr_cred, ['alíquota pis', 'aliquota pis'])
cc_vlpis  = find_col(hdr_cred, ['vlr pis'])
cc_cstcof = find_col(hdr_cred, ['cst cofins'])
cc_bccof  = find_col(hdr_cred, ['base cálculo cofins', 'base calculo cofins'])
cc_alqcof = find_col(hdr_cred, ['alíquota cofins', 'aliquota cofins'])
cc_vlcof  = find_col(hdr_cred, ['vlr cofins'])

print(f"\n  Sugestão de mapeamento para pipeline.py (CRÉDITOS):")
print(f"    COL_C_CHAVE   = '{cc_chave}'")
print(f"    COL_C_DESCR   = '{cc_descr}'")
print(f"    COL_C_VLTOT   = '{cc_vltot}'")
print(f"    COL_C_CSTPIS  = '{cc_cstpis}'")
print(f"    COL_C_BCPIS   = '{cc_bcpis}'")
print(f"    COL_C_ALQPIS  = '{cc_alqpis}'")
print(f"    COL_C_VLPIS   = '{cc_vlpis}'")
print(f"    COL_C_CSTCOF  = '{cc_cstcof}'")
print(f"    COL_C_BCCOF   = '{cc_bccof}'")
print(f"    COL_C_ALQCOF  = '{cc_alqcof}'")
print(f"    COL_C_VLCOF   = '{cc_vlcof}'")

print(f"\n{'='*60}")
print(f"Pronto! Copie os mapeamentos acima para o bloco CONFIG do pipeline.py.")
print(f"{'='*60}\n")
