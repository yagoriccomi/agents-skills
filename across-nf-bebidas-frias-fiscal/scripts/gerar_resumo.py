#!/usr/bin/env python3
"""
Gera planilha resumo a partir da perspectiva do CREDITO.
Todas as 365k linhas do credito, com status de match.
Aba Detalhe + Aba Resumo por Fornecedor.
"""

import zipfile, re, time, os
import lxml.etree as ET
from openpyxl import Workbook

t0 = time.time()
base = r"C:\Users\Diego\Downloads\!Inbox\Bebidas Frias\Bebidas Frias - Ano 2023"
NOTAS_FILE = "865 - C100, C170 - Notas-Itens Sem Crédito - EFD-Contribuições e EFD-ICMS-IPI.xlsx"
CRED_FILE  = "Bebidas Frias CST 02.xlsx"
RESUMO_FILE = "RESUMO-Creditos-2023.xlsx"

# ═══════════════════════════════════════════════════════════════
# UTILIDADES
# ═══════════════════════════════════════════════════════════════

def load_ss(path):
    with zipfile.ZipFile(path) as z:
        if 'xl/sharedStrings.xml' not in z.namelist():
            return []
        xml = z.read('xl/sharedStrings.xml')
    NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    root = ET.fromstring(xml)
    return [
        (si.find(f'.//{NS}t').text if si.find(f'.//{NS}t') is not None and si.find(f'.//{NS}t').text else '')
        for si in root.findall(f'{NS}si')
    ]

def col_val(col, row_b, shared):
    col_b = col.encode()
    col_len = len(col_b)
    pos = 0
    while True:
        idx = row_b.find(b'<c r="' + col_b, pos)
        if idx < 0:
            return ''
        nc_pos = idx + 6 + col_len
        if nc_pos < len(row_b) and row_b[nc_pos:nc_pos+1].isdigit():
            break
        pos = idx + 1
    end = row_b.find(b'</c>', idx)
    if end < 0:
        return ''
    cell_b = row_b[idx:end + 4]
    t_m = re.search(rb't="([^"]*)"', cell_b)
    ctype = t_m.group(1).decode() if t_m else ''
    if ctype == 's':
        v_m = re.search(rb'<v>(\d+)</v>', cell_b)
        if v_m:
            i = int(v_m.group(1))
            return shared[i] if i < len(shared) else ''
    elif ctype == 'inlineStr':
        t2 = re.search(rb'<t>([^<]*)</t>', cell_b)
        return t2.group(1).decode('utf-8', errors='replace') if t2 else ''
    else:
        v_m = re.search(rb'<v>([^<]*)</v>', cell_b)
        return v_m.group(1).decode('utf-8', errors='replace') if v_m else ''
    return ''

def sfloat(v):
    try:
        return float(str(v).strip().replace(',', '.')) if v else 0.0
    except:
        return 0.0

ABBREV = {
    'cc': 'coca cola', 'cco': 'coca cola', 'ccsa': 'coca cola sem acucar',
    'hn': 'heineken', 'hnk': 'heineken',
    'dv': 'del valle', 'guaracrac': 'guarana crac',
    'ita': 'itaipava', 'lok': 'lokal',
}

STOPWORDS = {
    'ml', 'l', 'g', 'kg',
    '200ml', '220ml', '250ml', '269ml', '290ml', '310ml', '330ml', '350ml',
    '355ml', '473ml', '500ml', '600ml', '1l', '1,5l', '2l', '2,5l',
    'cx', 'caixa', 'un', 'unidade', 'unid', 'lt', 'lata', 'ln',
    'gf', 'gfa', 'garrafa', 'pet', 'tp', 'tpak', 'vnr', 'sq', 'fd',
    'pack', 'tetra', 'pak',
    '06un', '12un', '24un', '06', '12', '24', '6un', '4x6unpbr',
    '06unpbr', '12unpbr',
    'desc', 'descartavel', 'c/gas', 's/gas', 'c/', 's/',
    'wf', 'lmpm', 'ft', 'gt', 'gts', 'zr', 'sa',
    'puro', 'malte', 'premium', 'original', 'orig',
    's/acucar',
    'beb', 'bebida', 'refrig', 'refrigerante', 'ref',
    'cerv', 'cerveja', 'mista', 'alc', 'energetica',
    'isotonica', 'isotonico', 'mineral', 'min',
    'agua', 'ag', 'tonica',
    'pbr', 'brasil', 'cp', 'copo', 'lager', 'pilsen', 'pil', 'pils',
    'cx12', 'cx06', 'cx6', 'c/12', 'c/06', 'c/6',
    'cartao', 'npal', 'pac12', 'pm', 'pct',
}

def normalize_words(text):
    import re as _re
    words = set()
    tokens = _re.split(r'[\s\-/+]+', text.lower())
    for w in tokens:
        expanded = ABBREV.get(w, w)
        for part in expanded.split():
            if part not in STOPWORDS:
                words.add(part)
    return words

def val_proximity(a, b):
    d = abs(a - b)
    r = max(abs(a), abs(b), 0.01)
    return 1.0 - min(d / r, 1.0)

# ═══════════════════════════════════════════════════════════════
# 1. CARREGAR CREDITOS
# ═══════════════════════════════════════════════════════════════

print("=== Carregando creditos ===", flush=True)
cred_path = f"{base}\\{CRED_FILE}"
ss_cred = load_ss(cred_path)

# Cada item do credito: dict com todos os campos
all_cred = []  # lista de dicts
cred_by_chave = {}  # chave -> [indices em all_cred]

with zipfile.ZipFile(cred_path) as z:
    with z.open('xl/worksheets/sheet1.xml') as f:
        buf = bytearray()
        for raw in iter(lambda: f.read(65536), b''):
            buf.extend(raw)
            while True:
                rs = buf.find(b'<row ')
                if rs < 0:
                    del buf[:max(0, len(buf) - 20)]
                    break
                re_ = buf.find(b'</row>', rs)
                if re_ < 0:
                    break
                re_ += 6
                row_b = bytes(buf[rs:re_])
                rn_m = re.match(rb'<row r="(\d+)"', row_b)
                rn = int(rn_m.group(1)) if rn_m else 0
                if rn > 1:
                    item = {
                        'periodo':   col_val('A', row_b, ss_cred),
                        'chave':     col_val('B', row_b, ss_cred),
                        'num_doc':   col_val('D', row_b, ss_cred),
                        'cnpj_emit': col_val('F', row_b, ss_cred),
                        'nome_emit': col_val('G', row_b, ss_cred),
                        'emit_agrup':col_val('H', row_b, ss_cred),
                        'uf_emit':   col_val('I', row_b, ss_cred),
                        'cnpj_dest': col_val('J', row_b, ss_cred),
                        'cfop':      col_val('U', row_b, ss_cred),
                        'descr':     col_val('P', row_b, ss_cred),
                        'ncm':       col_val('R', row_b, ss_cred),
                        'vlr_prod':  col_val('Y', row_b, ss_cred),
                        'desconto':  col_val('AB', row_b, ss_cred),
                        'icms_st':   col_val('AC', row_b, ss_cred),
                        'fcp_st':    col_val('AD', row_b, ss_cred),
                        'ipi':       col_val('AE', row_b, ss_cred),
                        'cst_pis':   col_val('AF', row_b, ss_cred),
                        'base_pis':  col_val('AG', row_b, ss_cred),
                        'aliq_pis':  col_val('AH', row_b, ss_cred),
                        'vlr_pis':   col_val('AI', row_b, ss_cred),
                        'cst_cof':   col_val('AJ', row_b, ss_cred),
                        'base_cof':  col_val('AK', row_b, ss_cred),
                        'aliq_cof':  col_val('AL', row_b, ss_cred),
                        'vlr_cof':   col_val('AM', row_b, ss_cred),
                        'vlr_nf':    col_val('AN', row_b, ss_cred),
                        # campos preenchidos pelo match:
                        'status': 'CHAVE NAO ENCONTRADA',
                        'nota_fornecedor': '',
                        'nota_item': '',
                        'nota_cfop': '',
                        'nota_vlr_item': '',
                        'validacao': '',
                        'vlr_ajust': '',
                        'valid_ajust': '',
                        'valid_final': '',
                        'considera': '',
                    }
                    idx = len(all_cred)
                    all_cred.append(item)
                    chave = item['chave']
                    if chave:
                        cred_by_chave.setdefault(chave, []).append(idx)
                    if len(all_cred) % 100000 == 0:
                        print(f"  {len(all_cred):,} linhas | {time.time()-t0:.1f}s", flush=True)
                del buf[:re_]

print(f"  Total: {len(all_cred):,} linhas | {len(cred_by_chave):,} chaves | {time.time()-t0:.1f}s", flush=True)

# ═══════════════════════════════════════════════════════════════
# 2. CARREGAR NOTAS E FAZER MATCH (perspectiva do credito)
# ═══════════════════════════════════════════════════════════════

MAX_VAL_DIFF = 0.10

def match_from_credit(chave, cred_indices, descr_nota, vlr_nota, fornecedor, item_nota, cfop_nota, situacao_str, cfop_permite):
    """Tenta casar um item da nota com um item do credito. Marca o credito."""
    words_n = normalize_words(descr_nota)
    best_idx, best_score, best_jac, best_val_sc = None, -1.0, 0.0, 0.0

    for ci in cred_indices:
        c = all_cred[ci]
        if c['status'] == 'BATEU':
            continue  # ja foi consumido
        words_c = normalize_words(c['descr'])
        union = len(words_n | words_c)
        jac = len(words_n & words_c) / union if union else 0.0

        vlr_bruto = sfloat(c['vlr_prod'])
        ipi = sfloat(c['ipi'])
        icms_st = sfloat(c['icms_st'])
        fcp_st = sfloat(c['fcp_st'])
        desc = sfloat(c['desconto'])
        vlr_ajust = vlr_bruto + ipi + icms_st + fcp_st - desc

        val_sc = max(val_proximity(vlr_nota, vlr_bruto), val_proximity(vlr_nota, vlr_ajust))

        score = jac * 0.50 + val_sc * 0.50
        if score > best_score:
            best_score, best_jac, best_val_sc, best_idx = score, jac, val_sc, ci

    if best_idx is None or best_jac == 0.0 or best_val_sc < (1.0 - MAX_VAL_DIFF):
        return

    c = all_cred[best_idx]
    vlr_prod = sfloat(c['vlr_prod'])
    ipi = sfloat(c['ipi'])
    icms_st = sfloat(c['icms_st'])
    fcp_st = sfloat(c['fcp_st'])
    desc = sfloat(c['desconto'])
    vlr_ajust = vlr_prod + ipi + icms_st + fcp_st - desc

    considera = 'NAO' if situacao_str == 'com_credito' or cfop_permite == 'nao' else 'SIM'

    diff_bruta = vlr_prod - vlr_nota
    diff_ajust = vlr_ajust - vlr_nota
    valid_final = diff_bruta if abs(diff_bruta) <= abs(diff_ajust) else diff_ajust

    c['status'] = 'BATEU'
    c['nota_fornecedor'] = fornecedor
    c['nota_item'] = item_nota
    c['nota_cfop'] = cfop_nota
    c['nota_vlr_item'] = vlr_nota
    c['validacao'] = diff_bruta
    c['vlr_ajust'] = vlr_ajust
    c['valid_ajust'] = diff_ajust
    c['valid_final'] = valid_final
    c['considera'] = considera


def process_notas(path):
    ss = load_ss(path)
    SS_SIT = next((i for i, s in enumerate(ss) if s == 'Informado EFD-Contribuições C/ Crédito'), -1)
    SS_CFOP_NAO = next((i for i, s in enumerate(ss) if s == 'Não'), -1)

    n = 0
    with zipfile.ZipFile(path) as z:
        for _sheet_xml in [s for s in z.namelist() if s.startswith('xl/worksheets/sheet') and s.endswith('.xml')]:
         with z.open(_sheet_xml) as f:
            buf = bytearray()
            for raw in iter(lambda: f.read(65536), b''):
                buf.extend(raw)
                while True:
                    rs = buf.find(b'<row ')
                    if rs < 0:
                        del buf[:max(0, len(buf) - 20)]
                        break
                    re_ = buf.find(b'</row>', rs)
                    if re_ < 0:
                        break
                    re_ += 6
                    row_b = bytes(buf[rs:re_])
                    rn_m = re.match(rb'<row r="(\d+)"', row_b)
                    rn = int(rn_m.group(1)) if rn_m else 0
                    if rn > 1:
                        n += 1
                        chave = col_val('Q', row_b, ss)
                        if chave and chave in cred_by_chave:
                            descr = col_val('AO', row_b, ss)
                            vlr = sfloat(col_val('AW', row_b, ss))
                            forn = col_val('K', row_b, ss)
                            cfop = col_val('BA', row_b, ss)

                            sit_m = re.search(b'<c r="CG' + rb'\d+" t="s"><v>(\d+)</v></c>', row_b)
                            cfop_m = re.search(b'<c r="BC' + rb'\d+" t="s"><v>(\d+)</v></c>', row_b)
                            sit_i = int(sit_m.group(1)) if sit_m else -1
                            cfop_i = int(cfop_m.group(1)) if cfop_m else -1
                            sit_str = 'com_credito' if (SS_SIT >= 0 and sit_i == SS_SIT) else ''
                            cfop_str = 'nao' if (SS_CFOP_NAO >= 0 and cfop_i == SS_CFOP_NAO) else ''

                            match_from_credit(chave, cred_by_chave[chave], descr, vlr, forn, descr, cfop, sit_str, cfop_str)

                        if n % 200000 == 0:
                            print(f"  {n:,} linhas | {time.time()-t0:.1f}s", flush=True)
                    del buf[:re_]
    print(f"  Total: {n:,} linhas | {time.time()-t0:.1f}s", flush=True)


# Marcar chaves que existem nas notas (mesmo que nao bateram)
print("\n=== Marcando chaves presentes nas notas ===", flush=True)
# Primeiro, marcar todas as chaves encontradas como "NAO BATEU" (upgrade de "CHAVE NAO ENCONTRADA")
for _notas_file_loop in [NOTAS_FILE]:
    notas_path = f"{base}\\{_notas_file_loop}"
    ss_n = load_ss(notas_path)
    with zipfile.ZipFile(notas_path) as z:
        for _sheet_xml in [s for s in z.namelist() if s.startswith('xl/worksheets/sheet') and s.endswith('.xml')]:
         with z.open(_sheet_xml) as f:
            buf = bytearray()
            for raw in iter(lambda: f.read(65536), b''):
                buf.extend(raw)
                while True:
                    rs = buf.find(b'<row ')
                    if rs < 0:
                        del buf[:max(0, len(buf) - 20)]
                        break
                    re_ = buf.find(b'</row>', rs)
                    if re_ < 0:
                        break
                    re_ += 6
                    row_b = bytes(buf[rs:re_])
                    rn_m = re.match(rb'<row r="(\d+)"', row_b)
                    rn = int(rn_m.group(1)) if rn_m else 0
                    if rn > 1:
                        chave = col_val('Q', row_b, ss_n)
                        if chave and chave in cred_by_chave:
                            for ci in cred_by_chave[chave]:
                                if all_cred[ci]['status'] == 'CHAVE NAO ENCONTRADA':
                                    all_cred[ci]['status'] = 'NAO BATEU'
                    del buf[:re_]

print("=== Processando notas (match) ===", flush=True)
process_notas(f"{base}\\{NOTAS_FILE}")

# Contagem
status_counts = {}
for c in all_cred:
    s = c['status']
    status_counts[s] = status_counts.get(s, 0) + 1
print(f"\n=== Status ===")
for s, n in sorted(status_counts.items()):
    print(f"  {s}: {n:,}")

# ═══════════════════════════════════════════════════════════════
# 3. GERAR EXCEL
# ═══════════════════════════════════════════════════════════════

print(f"\n=== Gerando Excel ===", flush=True)
out_path = f"{base}\\{RESUMO_FILE}"

wb = Workbook(write_only=True)

# --- Aba Detalhe ---
ws = wb.create_sheet("Detalhe")
headers = [
    'Status', 'Fornecedor (Nota)', 'Fornecedor (Credito)', 'Item (Nota)', 'Item (Credito)',
    'NCM', 'CFOP (Nota)', 'CFOP (Credito)', 'Chave NF-e', 'Periodo',
    'Vlr Item (Nota)', 'Vlr Produtos (Credito)', 'Validacao',
    'IPI', 'ICMS-ST', 'FCP-ST', 'Vlr Ajustado', 'Valid. Ajustada',
    'Validacao Final',
    'Base PIS', 'Aliq PIS', 'Vlr PIS',
    'Base COFINS', 'Aliq COFINS', 'Vlr COFINS',
    'Considera', 'CST PIS', 'CST COFINS',
    'CNPJ Emitente', 'UF Emitente', 'CNPJ Destinatario',
]
ws.append(headers)

for i, c in enumerate(all_cred):
    vlr_prod = sfloat(c['vlr_prod'])
    ipi = sfloat(c['ipi'])
    icms_st = sfloat(c['icms_st'])
    fcp_st = sfloat(c['fcp_st'])

    row = [
        c['status'],
        c['nota_fornecedor'] if c['status'] == 'BATEU' else '',
        c['emit_agrup'] or c['nome_emit'],
        c['nota_item'] if c['status'] == 'BATEU' else '',
        c['descr'],
        c['ncm'],
        c['nota_cfop'] if c['status'] == 'BATEU' else '',
        c['cfop'],
        c['chave'],
        c['periodo'],
        c['nota_vlr_item'] if c['status'] == 'BATEU' else None,
        vlr_prod if vlr_prod else None,
        c['validacao'] if c['status'] == 'BATEU' else None,
        ipi if ipi else None,
        icms_st if icms_st else None,
        fcp_st if fcp_st else None,
        c['vlr_ajust'] if c['status'] == 'BATEU' else None,
        c['valid_ajust'] if c['status'] == 'BATEU' else None,
        c['valid_final'] if c['status'] == 'BATEU' else None,
        sfloat(c['base_pis']) or None,
        sfloat(c['aliq_pis']) or None,
        sfloat(c['vlr_pis']) or None,
        sfloat(c['base_cof']) or None,
        sfloat(c['aliq_cof']) or None,
        sfloat(c['vlr_cof']) or None,
        c['considera'] if c['status'] == 'BATEU' else '',
        c['cst_pis'],
        c['cst_cof'],
        c['cnpj_emit'],
        c['uf_emit'],
        c['cnpj_dest'],
    ]
    ws.append(row)
    if (i + 1) % 100000 == 0:
        print(f"  Detalhe: {i+1:,} linhas | {time.time()-t0:.1f}s", flush=True)

print(f"  Detalhe: {len(all_cred):,} linhas escritas", flush=True)

# --- Aba Resumo por Fornecedor ---
ws2 = wb.create_sheet("Resumo Fornecedor")
forn_data = {}
for c in all_cred:
    nome = c['emit_agrup'] or c['nome_emit'] or '(sem nome)'
    if nome not in forn_data:
        forn_data[nome] = {'bateu': 0, 'nao_bateu': 0, 'sem_chave': 0,
                           'vlr_prod': 0, 'pis': 0, 'cofins': 0,
                           'pis_bateu': 0, 'cof_bateu': 0}
    d = forn_data[nome]
    pis = sfloat(c['vlr_pis'])
    cof = sfloat(c['vlr_cof'])
    d['vlr_prod'] += sfloat(c['vlr_prod'])
    d['pis'] += pis
    d['cofins'] += cof
    if c['status'] == 'BATEU':
        d['bateu'] += 1
        d['pis_bateu'] += pis
        d['cof_bateu'] += cof
    elif c['status'] == 'NAO BATEU':
        d['nao_bateu'] += 1
    else:
        d['sem_chave'] += 1

ws2.append(['Fornecedor', 'Qtd Bateu', 'Qtd Nao Bateu', 'Qtd Sem Chave', 'Qtd Total',
            'Vlr Produtos', 'PIS Total', 'COFINS Total', 'PIS+COFINS Total',
            'PIS (Bateu)', 'COFINS (Bateu)', 'PIS+COFINS (Bateu)'])

for nome in sorted(forn_data.keys(), key=lambda x: -(forn_data[x]['pis'] + forn_data[x]['cofins'])):
    d = forn_data[nome]
    total = d['bateu'] + d['nao_bateu'] + d['sem_chave']
    ws2.append([
        nome, d['bateu'], d['nao_bateu'], d['sem_chave'], total,
        d['vlr_prod'], d['pis'], d['cofins'], d['pis'] + d['cofins'],
        d['pis_bateu'], d['cof_bateu'], d['pis_bateu'] + d['cof_bateu'],
    ])

wb.save(out_path)
size_mb = os.path.getsize(out_path) / 1e6
elapsed = round(time.time() - t0, 1)
print(f"\n{'='*60}")
print(f"CONCLUIDO | {size_mb:.1f}MB | {elapsed}s")
print(f"  {out_path}")
print(f"{'='*60}")
