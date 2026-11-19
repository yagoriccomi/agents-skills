#!/usr/bin/env python3
"""
pipeline.py — Cruzamento Notas Fiscais × Créditos PIS/COFINS
=============================================================
Parte da skill across-nf-bebidas-frias-fiscal.

Uso:
    python3 pipeline.py <notas.xlsx> <output.xlsx> [creditos.xlsx]

Edite o bloco CONFIG abaixo para ajustar colunas e parâmetros.
Gera arquivo de SAÍDA separado — nunca altera o original.
"""

import zipfile, re, struct, gzip, time, os, shutil, sys
import lxml.etree as ET

# ── CONFIGURAÇÃO ──────────────────────────────────────────────────────────────
SRC_NOTAS  = sys.argv[1] if len(sys.argv) > 1 else "Notas.xlsx"
OUT_FILE   = sys.argv[2] if len(sys.argv) > 2 else "OUTPUT-Notas.xlsx"
SRC_CRED   = sys.argv[3] if len(sys.argv) > 3 else "Creditos.xlsx"
TMP        = os.environ.get('TEMP', os.environ.get('TMPDIR', '/tmp'))

N_ORIG_COLS = 85

# Letras de coluna no arquivo de NOTAS:
COL_N_CHAVE   = 'Q'    # Chave NF-e
COL_N_DESCR   = 'AO'   # Descrição do item (descr_item_0200)
COL_N_VLRTOT  = 'AW'   # Vlr do item (c170_vl_item)
COL_N_SITUAC  = 'CG'   # Situação EFD (para Considera)
COL_N_CFOP    = 'BC'   # CFOP permite crédito (para Considera)

# Letras de coluna no arquivo de CRÉDITOS:
COL_C_CHAVE   = 'B'    # Chave NF-e
COL_C_DESCR   = 'P'    # Descrição Item
COL_C_VLTOT   = 'Y'    # Vlr Total Produtos (valor do item)
COL_C_DESC    = 'AB'   # Vlr Desconto
COL_C_ICMSST  = 'AC'   # Vlr ICMS ST
COL_C_FCPST   = 'AD'   # Vlr FCP ST
COL_C_IPI     = 'AE'   # Vlr IPI
COL_C_CSTPIS  = 'AF'
COL_C_BCPIS   = 'AG'
COL_C_ALQPIS  = 'AH'
COL_C_VLPIS   = 'AI'
COL_C_CSTCOF  = 'AJ'
COL_C_BCCOF   = 'AK'
COL_C_ALQCOF  = 'AL'
COL_C_VLCOF   = 'AM'

# 18 novas colunas. Use inspecionar.py --calc-cols N para recalcular.
NEW_COLS = None  # preenchido automaticamente abaixo

TXT_SITUACAO_NAO = 'Informado EFD-Contribuições C/ Crédito'
TXT_CFOP_NAO     = 'Não'

MAX_VAL_DIFF = 0.10  # rejeita match se diferença de valor > 10%
# ─────────────────────────────────────────────────────────────────────────────

def idx_to_col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s

if NEW_COLS is None:
    NEW_COLS = [idx_to_col(N_ORIG_COLS + i + 1) for i in range(18)]

SPANS_STR = f'1:{N_ORIG_COLS + 18}'
t0 = time.time()

NEW_HEADERS_LABELS = [
    '[OUTPUT] CST PIS', '[OUTPUT] Vlr Base Calculo PIS', '[OUTPUT] Aliquota PIS', '[OUTPUT] Vlr PIS',
    '[OUTPUT] CST Cofins', '[OUTPUT] Vlr Base Calculo Cofins', '[OUTPUT] Aliquota Cofins', '[OUTPUT] Vlr Cofins',
    '[OUTPUT] Vlr Total Produtos', '[OUTPUT] Aplica', '[OUTPUT] Considera', '[OUTPUT] Validacao',
    '[OUTPUT] IPI', '[OUTPUT] ICMS-ST', '[OUTPUT] FCP-ST', '[OUTPUT] Vlr Ajustado', '[OUTPUT] Validacao Ajustada',
    '[OUTPUT] Validacao Final',
]

# ═══════════════════════════════════════════════════════════════════
# UTILITÁRIOS
# ═══════════════════════════════════════════════════════════════════

def load_ss(path):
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

def sfloat(v):
    try:
        return float(str(v).strip().replace(',', '.')) if v else 0.0
    except Exception:
        return 0.0

def col_val(col, row_b, shared):
    col_b   = col.encode()
    col_len = len(col_b)
    pos     = 0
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
    t_m   = re.search(rb't="([^"]*)"', cell_b)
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

def renumber_row(row_b, orig_rn, new_rn):
    orig_b = str(orig_rn).encode()
    new_b  = str(new_rn).encode()
    row_b  = row_b.replace(b'<row r="' + orig_b + b'"', b'<row r="' + new_b + b'"', 1)
    row_b  = re.sub(
        b'(<c r="[A-Z]+)' + orig_b + b'"',
        lambda m: m.group(1) + new_b + b'"',
        row_b
    )
    return row_b

def read_exact(f, n):
    buf = b''
    while len(buf) < n:
        chunk = f.read(n - len(buf))
        if not chunk:
            break
        buf += chunk
    return buf

# ═══════════════════════════════════════════════════════════════════
# NORMALIZAÇÃO DE DESCRIÇÕES
# ═══════════════════════════════════════════════════════════════════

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
    words = set()
    tokens = re.split(r'[\s\-/+]+', text.lower())
    for w in tokens:
        expanded = ABBREV.get(w, w)
        for part in expanded.split():
            if part not in STOPWORDS:
                words.add(part)
    return words

def val_proximity(vlr_a, vlr_b):
    vdiff = abs(vlr_a - vlr_b)
    vref  = max(abs(vlr_a), abs(vlr_b), 0.01)
    return 1.0 - min(vdiff / vref, 1.0)

# ═══════════════════════════════════════════════════════════════════
# CARREGAR SHARED STRINGS
# ═══════════════════════════════════════════════════════════════════

print(f"=== Arquivo de Notas: {os.path.basename(SRC_NOTAS)} ===", flush=True)
print(f"=== Arquivo de Creditos: {os.path.basename(SRC_CRED)} ===", flush=True)
print(f"=== Saida: {os.path.basename(OUT_FILE)} ===\n", flush=True)

print("=== Carregando shared strings ===", flush=True)
ss_cred  = load_ss(SRC_CRED)
ss_notas = load_ss(SRC_NOTAS)
print(f"  Creditos: {len(ss_cred):,} | Notas: {len(ss_notas):,}", flush=True)

SS_SITUACAO = next((i for i, s in enumerate(ss_notas) if s == TXT_SITUACAO_NAO), -1)
SS_CFOP_NAO = next((i for i, s in enumerate(ss_notas) if s == TXT_CFOP_NAO), -1)
print(f"  SS_SITUACAO={SS_SITUACAO} | SS_CFOP_NAO={SS_CFOP_NAO}", flush=True)
if SS_SITUACAO < 0:
    print(f"  AVISO: '{TXT_SITUACAO_NAO}' nao encontrado — Considera usara so CFOP", flush=True)
if SS_CFOP_NAO < 0:
    print(f"  AVISO: '{TXT_CFOP_NAO}' nao encontrado — Considera usara so Situacao", flush=True)

# ═══════════════════════════════════════════════════════════════════
# CARREGAR CREDITOS → LOOKUP
# ═══════════════════════════════════════════════════════════════════

print("\n=== Carregando arquivo de creditos ===", flush=True)
lookup = {}
n_cred = 0

with zipfile.ZipFile(SRC_CRED) as z:
    with z.open('xl/worksheets/sheet1.xml') as f:
        buf = bytearray()
        for raw in iter(lambda: f.read(65536), b''):
            buf.extend(raw)
            while True:
                rs_pos = buf.find(b'<row ')
                if rs_pos < 0:
                    del buf[:max(0, len(buf) - 20)]
                    break
                re_pos = buf.find(b'</row>', rs_pos)
                if re_pos < 0:
                    break
                re_pos += 6
                row_b = bytes(buf[rs_pos:re_pos])
                rn_m  = re.match(rb'<row r="(\d+)"', row_b)
                rn    = int(rn_m.group(1)) if rn_m else 0
                if rn > 1:
                    chave = col_val(COL_C_CHAVE, row_b, ss_cred)
                    if chave:
                        item = {
                            'descr':    col_val(COL_C_DESCR,  row_b, ss_cred).lower(),
                            'vlr_tot':  col_val(COL_C_VLTOT,  row_b, ss_cred),
                            'desconto': col_val(COL_C_DESC,   row_b, ss_cred),
                            'icms_st':  col_val(COL_C_ICMSST, row_b, ss_cred),
                            'fcp_st':   col_val(COL_C_FCPST,  row_b, ss_cred),
                            'ipi':      col_val(COL_C_IPI,    row_b, ss_cred),
                            'cst_pis':  col_val(COL_C_CSTPIS, row_b, ss_cred),
                            'bc_pis':   col_val(COL_C_BCPIS,  row_b, ss_cred),
                            'alq_pis':  col_val(COL_C_ALQPIS, row_b, ss_cred),
                            'vl_pis':   col_val(COL_C_VLPIS,  row_b, ss_cred),
                            'cst_cof':  col_val(COL_C_CSTCOF, row_b, ss_cred),
                            'bc_cof':   col_val(COL_C_BCCOF,  row_b, ss_cred),
                            'alq_cof':  col_val(COL_C_ALQCOF, row_b, ss_cred),
                            'vl_cof':   col_val(COL_C_VLCOF,  row_b, ss_cred),
                        }
                        lookup.setdefault(chave, []).append(item)
                        n_cred += 1
                        if n_cred % 100000 == 0:
                            print(f"  {n_cred:,} linhas | {time.time()-t0:.1f}s", flush=True)
                del buf[:re_pos]

print(f"  Total: {n_cred:,} linhas | {len(lookup):,} NFs unicas | {time.time()-t0:.1f}s", flush=True)

# ═══════════════════════════════════════════════════════════════════
# MATCH
# ═══════════════════════════════════════════════════════════════════

def find_match(chave, descr_notas, vlr_notas):
    cands = lookup.get(chave)
    if not cands:
        return None

    words_n = normalize_words(descr_notas)
    best, best_score, best_jac, best_val_sc = None, -1.0, 0.0, 0.0

    for c in cands:
        words_c = normalize_words(c['descr'])
        union   = len(words_n | words_c)
        jac     = len(words_n & words_c) / union if union else 0.0

        vlr_bruto   = sfloat(c['vlr_tot'])
        ipi         = sfloat(c['ipi'])
        icms_st     = sfloat(c['icms_st'])
        fcp_st      = sfloat(c['fcp_st'])
        desc        = sfloat(c['desconto'])
        vlr_ajust   = vlr_bruto + ipi + icms_st + fcp_st - desc

        val_sc = max(val_proximity(vlr_notas, vlr_bruto), val_proximity(vlr_notas, vlr_ajust))

        score = jac * 0.50 + val_sc * 0.50
        if score > best_score:
            best_score, best_jac, best_val_sc, best = score, jac, val_sc, c

    if best_jac == 0.0:
        return None
    if best_val_sc < (1.0 - MAX_VAL_DIFF):
        return None
    return best

# ═══════════════════════════════════════════════════════════════════
# CÉLULAS NOVAS
# ═══════════════════════════════════════════════════════════════════

def _make_header_cells(row_num=1):
    out = b''
    for col, label in zip(NEW_COLS, NEW_HEADERS_LABELS):
        safe = label.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        out += f'<c r="{col}{row_num}" t="inlineStr"><is><t>{safe}</t></is></c>'.encode('utf-8')
    return out

HEADER_CELLS = _make_header_cells(1)

def build_new_cells(rn, match, considera, vlr_notas_str):
    def nc(col, val):
        if val == '' or val is None:
            return b''
        return f'<c r="{col}{rn}"><v>{val}</v></c>'.encode()

    def sc(col, val):
        if val == '' or val is None:
            return b''
        safe = str(val).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return f'<c r="{col}{rn}" t="inlineStr"><is><t>{safe}</t></is></c>'.encode('utf-8')

    cols = NEW_COLS
    cells = b''

    if match:
        cells += sc(cols[0],  match['cst_pis'])
        cells += nc(cols[1],  match['bc_pis'])
        cells += nc(cols[2],  match['alq_pis'])
        cells += nc(cols[3],  match['vl_pis'])
        cells += sc(cols[4],  match['cst_cof'])
        cells += nc(cols[5],  match['bc_cof'])
        cells += nc(cols[6],  match['alq_cof'])
        cells += nc(cols[7],  match['vl_cof'])
        cells += nc(cols[8],  match['vlr_tot'])
        cells += sc(cols[9],  'SIM')
        cells += sc(cols[10], considera)
        vlr_prod = sfloat(match['vlr_tot'])
        vlr_nota = sfloat(vlr_notas_str)
        ipi      = sfloat(match['ipi'])
        icms_st  = sfloat(match['icms_st'])
        fcp_st   = sfloat(match['fcp_st'])
        desc     = sfloat(match['desconto'])
        diff_bruta = vlr_prod - vlr_nota
        if vlr_prod != 0 or vlr_nota != 0:
            cells += nc(cols[11], f'{diff_bruta:.4f}')
        if ipi:     cells += nc(cols[12], f'{ipi:.4f}')
        if icms_st: cells += nc(cols[13], f'{icms_st:.4f}')
        if fcp_st:  cells += nc(cols[14], f'{fcp_st:.4f}')
        vlr_ajust = vlr_prod + ipi + icms_st + fcp_st - desc
        cells += nc(cols[15], f'{vlr_ajust:.4f}')
        diff_ajust = vlr_ajust - vlr_nota
        cells += nc(cols[16], f'{diff_ajust:.4f}')
        validacao_final = diff_bruta if abs(diff_bruta) <= abs(diff_ajust) else diff_ajust
        cells += nc(cols[17], f'{validacao_final:.4f}')
    else:
        cells += sc(cols[9],  'NAO')
        cells += sc(cols[10], considera)

    return cells

def bucket_idx(aplica, considera):
    c = 0 if considera == 'SIM' else 2
    a = 0 if aplica    == 'SIM' else 1
    return c + a

# ═══════════════════════════════════════════════════════════════════
# PROCESSAR
# ═══════════════════════════════════════════════════════════════════

sep = os.sep
sheet_xml  = f"xl/worksheets/sheet{os.environ.get('SHEET_NUM', '1')}.xml"
bkt_paths  = [f'{TMP}{sep}piscofins_b{i}.bin.gz' for i in range(4)]
bkt_counts = [0, 0, 0, 0]
n_matched  = 0

print(f"\n=== Pass 1: processando linhas ===", flush=True)
bkt_files    = [gzip.open(p, 'wb', compresslevel=1) for p in bkt_paths]
header_row_b = None
pre_data_raw = None
total        = 0

with zipfile.ZipFile(SRC_NOTAS) as z:
    with z.open(sheet_xml) as f:
        buf = bytearray()
        for raw in iter(lambda: f.read(65536), b''):
            buf.extend(raw)
            while True:
                rs = buf.find(b'<row ')
                if rs < 0:
                    del buf[:max(0, len(buf) - 20)]
                    break
                if pre_data_raw is None:
                    pre_data_raw = bytes(buf[:rs])
                re_ = buf.find(b'</row>', rs)
                if re_ < 0:
                    break
                re_ += 6
                row_b = bytes(buf[rs:re_])

                rn_m = re.match(rb'<row r="(\d+)"', row_b)
                rn   = int(rn_m.group(1)) if rn_m else 0

                if rn == 1:
                    row_b = re.sub(rb'spans="[\d:]+"', f'spans="{SPANS_STR}"'.encode(), row_b)
                    row_b = row_b[:-6] + HEADER_CELLS + b'</row>'
                    header_row_b = row_b
                    del buf[:re_]
                    continue

                total += 1

                chave  = col_val(COL_N_CHAVE,  row_b, ss_notas)
                descr  = col_val(COL_N_DESCR,  row_b, ss_notas)
                vlr_ce = col_val(COL_N_VLRTOT, row_b, ss_notas)

                sit_m  = re.search(
                    b'<c r="' + COL_N_SITUAC.encode() + rb'\d+" t="s"><v>(\d+)</v></c>',
                    row_b
                )
                cfop_m = re.search(
                    b'<c r="' + COL_N_CFOP.encode() + rb'\d+" t="s"><v>(\d+)</v></c>',
                    row_b
                )
                sit_i  = int(sit_m.group(1))  if sit_m  else -1
                cfop_i = int(cfop_m.group(1)) if cfop_m else -1
                is_nao = (SS_SITUACAO >= 0 and sit_i == SS_SITUACAO) or \
                         (SS_CFOP_NAO >= 0 and cfop_i == SS_CFOP_NAO)
                considera = 'NAO' if is_nao else 'SIM'

                match  = find_match(chave, descr, sfloat(vlr_ce))
                aplica = 'SIM' if match else 'NAO'
                if match:
                    n_matched += 1

                new_cells = build_new_cells(rn, match, considera, vlr_ce)
                row_b = re.sub(rb'spans="[\d:]+"', f'spans="{SPANS_STR}"'.encode(), row_b)
                row_b = row_b[:-6] + new_cells + b'</row>'

                bi     = bucket_idx(aplica, considera)
                packed = struct.pack('<I', len(row_b))
                bkt_files[bi].write(packed)
                bkt_files[bi].write(row_b)
                bkt_counts[bi] += 1

                if total % 100000 == 0:
                    print(f"  {total:,} linhas | matched: {n_matched:,} | {time.time()-t0:.1f}s", flush=True)

                del buf[:re_]

for bf in bkt_files:
    bf.close()

pct = n_matched / max(total, 1) * 100
print(f"Pass 1 OK: {total:,} linhas | {n_matched:,} matched ({pct:.1f}%)", flush=True)
print(f"  Buckets: SIM/SIM={bkt_counts[0]:,} | SIM/NAO={bkt_counts[1]:,} | NAO/SIM={bkt_counts[2]:,} | NAO/NAO={bkt_counts[3]:,}", flush=True)

last_row = total + 1
pre_data = re.sub(
    rb'<dimension ref="[^"]*"',
    f'<dimension ref="A1:{NEW_COLS[-1]}{last_row}"'.encode(),
    pre_data_raw or b''
)
if not pre_data.rstrip().endswith(b'<sheetData>'):
    if b'<sheetData' not in pre_data:
        pre_data += b'<sheetData>'

post_data = (
    b'</sheetData>'
    b'<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75"'
    b' header="0.3" footer="0.3"/>'
    b'</worksheet>'
)

# ═══════════════════════════════════════════════════════════════════
# Pass 2: montar xlsx de saída
# ═══════════════════════════════════════════════════════════════════

print(f"\n=== Pass 2: montando {os.path.basename(OUT_FILE)} ===", flush=True)
SKIP_FILES = {'xl/calcChain.xml'}
META_FILES = {'[Content_Types].xml', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels'}

with zipfile.ZipFile(SRC_NOTAS, 'r') as z_src, \
     zipfile.ZipFile(OUT_FILE, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z_out:

    for info in z_src.infolist():
        fname = info.filename
        if fname in SKIP_FILES:
            print(f"  SKIP: {fname}", flush=True)
            continue
        if fname == sheet_xml:
            print(f"  GEN:  {fname}", flush=True)
            with z_out.open(info, 'w', force_zip64=True) as out_f:
                out_f.write(pre_data)
                out_f.write(header_row_b)
                written = 0
                new_rn  = 1
                for bi in range(4):
                    cnt = bkt_counts[bi]
                    if cnt == 0:
                        continue
                    print(f"    Bucket {bi}: {cnt:,} linhas...", flush=True)
                    with gzip.open(bkt_paths[bi], 'rb') as bf:
                        for _ in range(cnt):
                            hdr = read_exact(bf, 4)
                            if len(hdr) < 4:
                                break
                            row_len = struct.unpack('<I', hdr)[0]
                            row_b   = read_exact(bf, row_len)
                            orig_m  = re.match(rb'<row r="(\d+)"', row_b)
                            orig_rn = int(orig_m.group(1)) if orig_m else new_rn + 1
                            new_rn += 1
                            row_b   = renumber_row(row_b, orig_rn, new_rn)
                            out_f.write(row_b)
                            written += 1
                            if written % 100000 == 0:
                                print(f"      {written:,}/{total:,} | {time.time()-t0:.1f}s", flush=True)
                out_f.write(post_data)
            print(f"  => {written:,} linhas escritas", flush=True)
            continue
        if fname in META_FILES:
            data = z_src.read(fname)
            data = re.sub(rb'<Override[^>]*/xl/calcChain\.xml[^>]*/>', b'', data)
            data = re.sub(rb'<Relationship[^>]*calcChain[^>]*/>', b'', data)
            z_out.writestr(info, data)
            print(f"  META: {fname}", flush=True)
            continue
        with z_src.open(info) as src_f, z_out.open(info, 'w', force_zip64=True) as dst_f:
            shutil.copyfileobj(src_f, dst_f, length=1 << 20)

for p in bkt_paths:
    try:
        os.unlink(p)
    except Exception:
        pass

size_mb = os.path.getsize(OUT_FILE) / 1e6
elapsed = round(time.time() - t0, 1)
print(f"\n{'='*60}", flush=True)
print(f"CONCLUIDO | {size_mb:.1f}MB | {elapsed}s", flush=True)
print(f"  {OUT_FILE}", flush=True)
print(f"{'='*60}", flush=True)
