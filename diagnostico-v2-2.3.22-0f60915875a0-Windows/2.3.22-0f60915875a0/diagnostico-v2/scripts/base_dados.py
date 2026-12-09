# -*- coding: utf-8 -*-
"""Base de dados única do cliente (D-02): lê uma vez as fontes e grava parquet por registro/aba, com manifesto.

Uso:  python -I base_dados.py "<pasta do cliente>" [--saida <dir>] [--processos N] [--forcar]

Grava em `<cliente>/2. Diagnóstico/_Análise das consultas/_base/` (ou em `--saida`):
  sped/<tipo>/<REGISTRO>.parquet   tipo em efd_contrib, efd_icms, ecd, ecf; só a última transmissão de cada período
                                   (retificadora/substituta vence; depois o carimbo de data e hora do nome; depois o mtime).
                                   Colunas: arquivo, linha, competencia, cnpj_estab, pai_linha + campos do leiaute
                                   (registros sem leiaute aqui: coluna `campos` = lista de textos).
  consultas/<codigo>__<aba>.parquet  cada aba com conteúdo de cada consulta .xlsx de `2. Diagnóstico` e subpastas
                                   (pastas iniciadas por `_` ficam fora). Datas texto dd/mm/aaaa viram data (formato explícito).
  manifesto.json                   por fonte: caminho relativo, tamanho, mtime, sha256 e parquets derivados.

Rodar de novo só reprocessa a fonte que mudou (tamanho/mtime e, se mudaram, sha256). API: `abrir(cliente)` devolve uma
conexão DuckDB com uma view por parquet (`efd_contrib_m200`, `ecd_i250`, `cons_004__apuracao_pis`...); `sha_fonte(base, rel)`.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

VERSAO = '1'
SUBPASTA_BASE = Path('2. Diagnóstico') / '_Análise das consultas' / '_base'
PASTA_SPED = Path('1. Documentos') / 'ReceitaBX'
PASTA_CONSULTAS = Path('2. Diagnóstico')
MAX_PROCESSOS = 8
TIPOS_SPED = ('efd_contrib', 'efd_icms', 'ecd', 'ecf')

# ---------------------------------------------------------------- leiautes (Guia Prático; campos após REG)
_C100 = ('IND_OPER IND_EMIT COD_PART COD_MOD COD_SIT SER NUM_DOC CHV_NFE DT_DOC DT_E_S VL_DOC IND_PGTO VL_DESC VL_ABAT_NT '
         'VL_MERC IND_FRT VL_FRT VL_SEG VL_OUT_DA VL_BC_ICMS VL_ICMS VL_BC_ICMS_ST VL_ICMS_ST VL_IPI VL_PIS VL_COFINS '
         'VL_PIS_ST VL_COFINS_ST')
_C170 = ('NUM_ITEM COD_ITEM DESCR_COMPL QTD UNID VL_ITEM VL_DESC IND_MOV CST_ICMS CFOP COD_NAT VL_BC_ICMS ALIQ_ICMS VL_ICMS '
         'VL_BC_ICMS_ST ALIQ_ST VL_ICMS_ST IND_APUR CST_IPI COD_ENQ VL_BC_IPI ALIQ_IPI VL_IPI CST_PIS VL_BC_PIS ALIQ_PIS '
         'QUANT_BC_PIS ALIQ_PIS_QUANT VL_PIS CST_COFINS VL_BC_COFINS ALIQ_COFINS QUANT_BC_COFINS ALIQ_COFINS_QUANT VL_COFINS '
         'COD_CTA VL_ABAT_NT')
_D100 = ('IND_OPER IND_EMIT COD_PART COD_MOD COD_SIT SER SUB NUM_DOC CHV_CTE DT_DOC DT_A_P TP_CTE CHV_CTE_REF VL_DOC '
         'VL_DESC IND_FRT VL_SERV VL_BC_ICMS VL_ICMS VL_NT COD_INF COD_CTA COD_MUN_ORIG COD_MUN_DEST')
_0150 = 'COD_PART NOME COD_PAIS CNPJ CPF IE COD_MUN SUFRAMA END NUM COMPL BAIRRO'
_M100 = ('COD_CRED IND_CRED_ORI VL_BC_{t} ALIQ_{t} QUANT_BC_{t} ALIQ_{t}_QUANT VL_CRED VL_AJUS_ACRES VL_AJUS_REDUC '
         'VL_CRED_DIF VL_CRED_DISP IND_DESC_CRED VL_CRED_DESC SLD_CRED')
_M105 = 'NAT_BC_CRED CST_{t} VL_BC_{t}_TOT VL_BC_{t}_CUM VL_BC_{t}_NC VL_BC_{t} QUANT_BC_{t}_TOT QUANT_BC_{t} DESC_CRED'
_M200 = ('VL_TOT_CONT_NC_PER VL_TOT_CRED_DESC VL_TOT_CRED_DESC_ANT VL_TOT_CONT_NC_DEV VL_RET_NC VL_OUT_DED_NC '
         'VL_CONT_NC_REC VL_TOT_CONT_CUM_PER VL_RET_CUM VL_OUT_DED_CUM VL_CONT_CUM_REC VL_TOT_CONT_REC')
_M210N = ('COD_CONT VL_REC_BRT VL_BC_CONT VL_AJUS_ACRES_BC_{t} VL_AJUS_REDUC_BC_{t} VL_BC_CONT_AJUS ALIQ_{t} QUANT_BC_{t} '
          'ALIQ_{t}_QUANT VL_CONT_APUR VL_AJUS_ACRES VL_AJUS_REDUC VL_CONT_DIFER VL_CONT_DIFER_ANT VL_CONT_PER')
_M210V = ('COD_CONT VL_REC_BRT VL_BC_CONT ALIQ_{t} QUANT_BC_{t} ALIQ_{t}_QUANT VL_CONT_APUR VL_AJUS_ACRES VL_AJUS_REDUC '
          'VL_CONT_DIFER VL_CONT_DIFER_ANT VL_CONT_PER')
_1100 = ('PER_APU_CRED ORIG_CRED CNPJ_SUC COD_CRED VL_CRED_APU VL_CRED_EXT_APU VL_TOT_CRED_APU VL_CRED_DESC_PA_ANT '
         'VL_CRED_PER_PA_ANT VL_CRED_DCOMP_PA_ANT SD_CRED_DISP_EFD VL_CRED_DESC_EFD VL_CRED_PER_EFD VL_CRED_DCOMP_EFD '
         'VL_CRED_TRANS VL_CRED_OUT SLD_CRED_FIM')
_F1x0 = 'CST_PIS VL_BC_PIS ALIQ_PIS VL_PIS CST_COFINS VL_BC_COFINS ALIQ_COFINS VL_COFINS COD_CTA COD_CCUS DESC_BEM_IMOB'

LEIAUTES = {
    'efd_contrib': {
        '0000': ['COD_VER TIPO_ESCRIT IND_SIT_ESP NUM_REC_ANTERIOR DT_INI DT_FIN NOME CNPJ UF COD_MUN SUFRAMA IND_NAT_PJ IND_ATIV'],
        '0110': ['COD_INC_TRIB IND_APRO_CRED COD_TIPO_CONT IND_REG_CUM'],
        '0111': ['REC_BRU_NCUM_TRIB_MI REC_BRU_NCUM_NT_MI REC_BRU_NCUM_EXP REC_BRU_CUM REC_BRU_TOTAL'],
        '0140': ['COD_EST NOME CNPJ UF IE COD_MUN IM SUFRAMA'],
        '0150': [_0150],
        '0500': ['DT_ALT COD_NAT_CC IND_CTA NIVEL COD_CTA NOME_CTA COD_CTA_REF CNPJ_EST'],
        'A010': ['CNPJ'], 'C010': ['CNPJ IND_ESCRI'], 'D010': ['CNPJ'], 'F010': ['CNPJ'],
        'A100': ['IND_OPER IND_EMIT COD_PART COD_SIT SER SUB NUM_DOC CHV_NFSE DT_DOC DT_EXE_SERV VL_DOC IND_PGTO VL_DESC '
                 'VL_BC_PIS VL_PIS VL_BC_COFINS VL_COFINS VL_PIS_RET VL_COFINS_RET VL_ISS'],
        'A170': ['NUM_ITEM COD_ITEM DESCR_COMPL VL_ITEM VL_DESC NAT_BC_CRED IND_ORIG_CRED CST_PIS VL_BC_PIS ALIQ_PIS VL_PIS '
                 'CST_COFINS VL_BC_COFINS ALIQ_COFINS VL_COFINS COD_CTA COD_CCUS'],
        'C100': [_C100], 'C170': [_C170],
        'C175': ['CFOP VL_OPR VL_DESC CST_PIS VL_BC_PIS ALIQ_PIS QUANT_BC_PIS ALIQ_PIS_QUANT VL_PIS CST_COFINS VL_BC_COFINS '
                 'ALIQ_COFINS QUANT_BC_COFINS ALIQ_COFINS_QUANT VL_COFINS COD_CTA INFO_COMPL'],
        'C180': ['COD_MOD DT_DOC_INI DT_DOC_FIN COD_ITEM COD_NCM EX_IPI VL_TOT_ITEM'],
        'C181': ['CST_PIS CFOP VL_ITEM VL_DESC VL_BC_PIS ALIQ_PIS QUANT_BC_PIS ALIQ_PIS_QUANT VL_PIS COD_CTA'],
        'C185': ['CST_COFINS CFOP VL_ITEM VL_DESC VL_BC_COFINS ALIQ_COFINS QUANT_BC_COFINS ALIQ_COFINS_QUANT VL_COFINS COD_CTA'],
        'D100': [_D100],
        'D101': ['IND_NAT_FRT VL_ITEM CST_PIS NAT_BC_CRED VL_BC_PIS ALIQ_PIS VL_PIS COD_CTA'],
        'D105': ['IND_NAT_FRT VL_ITEM CST_COFINS NAT_BC_CRED VL_BC_COFINS ALIQ_COFINS VL_COFINS COD_CTA'],
        'D200': ['COD_MOD COD_SIT SER SUB NUM_DOC_INI NUM_DOC_FIN CFOP DT_REF VL_DOC VL_DESC'],
        'D201': ['CST_PIS VL_ITEM VL_BC_PIS ALIQ_PIS VL_PIS COD_CTA'],
        'D205': ['CST_COFINS VL_ITEM VL_BC_COFINS ALIQ_COFINS VL_COFINS COD_CTA'],
        'F100': ['IND_OPER COD_PART COD_ITEM DT_OPER VL_OPER CST_PIS VL_BC_PIS ALIQ_PIS VL_PIS CST_COFINS VL_BC_COFINS '
                 'ALIQ_COFINS VL_COFINS NAT_BC_CRED IND_ORIG_CRED COD_CTA COD_CCUS DESC_DOC_OPER'],
        'F120': ['NAT_BC_CRED IDENT_BEM_IMOB IND_ORIG_CRED IND_UTIL_BEM_IMOB VL_OPER_DEP PARC_OPER_NAO_BC_CRED ' + _F1x0],
        'F130': ['NAT_BC_CRED IDENT_BEM_IMOB IND_ORIG_CRED IND_UTIL_BEM_IMOB MES_OPER_AQUIS VL_OPER_AQUIS '
                 'PARC_OPER_NAO_BC_CRED VL_BC_CRED IND_NR_PARC ' + _F1x0],
        'F600': ['IND_NAT_RET DT_RET VL_BC_RET VL_RET COD_REC IND_NAT_REC CNPJ VL_RET_PIS VL_RET_COFINS IND_DEC'],
        'M100': [_M100.format(t='PIS')], 'M500': [_M100.format(t='COFINS')],
        'M105': [_M105.format(t='PIS')], 'M505': [_M105.format(t='COFINS')],
        'M200': [_M200], 'M600': [_M200],
        'M205': ['NUM_CAMPO COD_REC VL_DEBITO'], 'M605': ['NUM_CAMPO COD_REC VL_DEBITO'],
        'M210': [_M210N.format(t='PIS'), _M210V.format(t='PIS')],
        'M610': [_M210N.format(t='COFINS'), _M210V.format(t='COFINS')],
        'M400': ['CST_PIS VL_TOT_REC COD_CTA DESC_COMPL'], 'M800': ['CST_COFINS VL_TOT_REC COD_CTA DESC_COMPL'],
        'M410': ['NAT_REC VL_REC COD_CTA DESC_COMPL'], 'M810': ['NAT_REC VL_REC COD_CTA DESC_COMPL'],
        '1100': [_1100], '1500': [_1100],
    },
    'efd_icms': {
        '0000': ['COD_VER COD_FIN DT_INI DT_FIN NOME CNPJ CPF UF IE COD_MUN IM SUFRAMA IND_PERFIL IND_ATIV'],
        '0150': [_0150],
        '0300': ['COD_IND_BEM IDENT_MERC DESCR_ITEM COD_PRNC COD_CTA NR_PARC'],
        'C100': [_C100], 'C170': [_C170],
        'C190': ['CST_ICMS CFOP ALIQ_ICMS VL_OPR VL_BC_ICMS VL_ICMS VL_BC_ICMS_ST VL_ICMS_ST VL_RED_BC VL_IPI COD_OBS'],
        'D100': [_D100],
        'D190': ['CST_ICMS CFOP ALIQ_ICMS VL_OPR VL_BC_ICMS VL_ICMS VL_RED_BC COD_OBS'],
        'E100': ['DT_INI DT_FIN'],
        'E110': ['VL_TOT_DEBITOS VL_AJ_DEBITOS VL_TOT_AJ_DEBITOS VL_ESTORNOS_CRED VL_TOT_CREDITOS VL_AJ_CREDITOS '
                 'VL_TOT_AJ_CREDITOS VL_ESTORNOS_DEB VL_SLD_CREDOR_ANT VL_SLD_APURADO VL_TOT_DED VL_ICMS_RECOLHER '
                 'VL_SLD_CREDOR_TRANSPORTAR VL_DEB_ESP'],
        'E111': ['COD_AJ_APUR DESCR_COMPL_AJ VL_AJ_APUR'],
        'E116': ['COD_OR VL_OR DT_VCTO COD_REC NUM_PROC IND_PROC PROC TXT_COMPL MES_REF'],
        'G110': ['DT_INI DT_FIN SALDO_IN_ICMS SOM_PARC VL_TRIB_EXP VL_TOTAL IND_PER_SAI ICMS_APROP SOM_ICMS_OC'],
        'G125': ['COD_IND_BEM DT_MOV TIPO_MOV VL_IMOB_ICMS_OP VL_IMOB_ICMS_ST VL_IMOB_ICMS_FRT VL_IMOB_ICMS_DIF NUM_PARC '
                 'VL_PARC_PASS'],
        'G130': ['IND_EMIT COD_PART COD_MOD SERIE NUM_DOC CHV_NFE_CTE DT_DOC NUM_DA'],
    },
    'ecd': {
        '0000': ['LECD DT_INI DT_FIN NOME CNPJ UF IE COD_MUN IM IND_SIT_ESP IND_SIT_INI_PER IND_NIRE IND_FIN_ESC COD_HASH_SUB '
                 'IND_GRANDE_PORTE TIP_ECD COD_SCP IDENT_MF IND_ESC_CONS IND_CENTRALIZADA IND_MUDANC_PC COD_PLAN_REF'],
        'I010': ['IND_ESC COD_VER_LC'],
        'I050': ['DT_ALT COD_NAT IND_CTA NIVEL COD_CTA COD_CTA_SUP CTA'],
        'I051': ['COD_CCUS COD_CTA_REF', 'COD_PLAN_REF COD_CCUS COD_CTA_REF'],
        'I150': ['DT_INI DT_FIN'],
        'I155': ['COD_CTA COD_CCUS VL_SLD_INI IND_DC_INI VL_DEB VL_CRED VL_SLD_FIN IND_DC_FIN'],
        'I200': ['NUM_LCTO DT_LCTO VL_LCTO IND_LCTO DT_LCTO_EXT'],
        'I250': ['COD_CTA COD_CCUS VL_DC IND_DC NUM_ARQ COD_HIST_PAD HIST COD_PART'],
        'I350': ['DT_RES'],
        'I355': ['COD_CTA COD_CCUS VL_CTA IND_DC'],
    },
    'ecf': {
        '0000': ['LECF COD_VER CNPJ NOME IND_SIT_INI_PER SIT_ESPECIAL PAT_REMAN_CIS DT_SIT_ESP DT_INI DT_FIN RETIFICADORA '
                 'NUM_REC TIP_ECF COD_SCP'],
        '0010': ['HASH_ECF_ANTERIOR OPT_REFIS OPT_PAES FORMA_TRIB FORMA_APUR COD_QUALIF_PJ FORMA_TRIB_PER MES_BAL_RED '
                 'TIP_ESC_PRE TIP_ENT FORMA_APUR_I APUR_CSLL OPT_EXT_RTT DIF_FCONT'],
    },
}
LEIAUTES = {t: {r: [v.split() for v in vs] for r, vs in regs.items()} for t, regs in LEIAUTES.items()}

# filho -> pai (o pai é a última ocorrência do registro pai antes da linha)
PAIS = {
    'efd_contrib': {'A170': 'A100', 'C170': 'C100', 'C175': 'C100', 'C181': 'C180', 'C185': 'C180', 'D101': 'D100',
                    'D105': 'D100', 'D201': 'D200', 'D205': 'D200', 'M105': 'M100', 'M505': 'M500', 'M205': 'M200',
                    'M605': 'M600', 'M410': 'M400', 'M810': 'M800', 'M210': 'M200', 'M610': 'M600', '1101': '1100',
                    '1501': '1500', 'C100': 'C010', 'A100': 'A010', 'D100': 'D010', 'D200': 'D010', 'F100': 'F010'},
    'efd_icms': {'C170': 'C100', 'C190': 'C100', 'D190': 'D100', 'E110': 'E100', 'E111': 'E110', 'E116': 'E110',
                 'G125': 'G110', 'G126': 'G125', 'G130': 'G125', 'G140': 'G130'},
    'ecd': {'I051': 'I050', 'I052': 'I050', 'I155': 'I150', 'I250': 'I200', 'I355': 'I350'},
    'ecf': {},
}
REG_VALIDO = re.compile(r'^[0-9A-Z]{4}$')
IGNORAR = re.compile(r'^(.001|.990|9900|9999)$')
NUMERICO = re.compile(r'^(VL|ALIQ|QUANT|QTD|SLD|SD|REC_BRU|PARC_OPER|SALDO|SOM|ICMS_APROP|VL_DEB_ESP)')


def _e_numerico(campo):
    return bool(NUMERICO.match(campo)) and not campo.startswith('QTD_LIN')


def _e_data(campo):
    return campo.startswith('DT_') and campo not in ('DT_LCTO_EXT',)


# ---------------------------------------------------------------- utilidades
def caminho_longo(p):
    s = str(Path(p).resolve())
    if os.name == 'nt' and len(s) > 240 and not s.startswith('\\\\?\\'):
        if s.startswith('\\\\'):  # UNC (unidade mapeada resolve para \\servidor\share): prefixo \\?\UNC\
            return '\\\\?\\UNC\\' + s[2:]
        return '\\\\?\\' + s
    return s


def sha256_arquivo(p):
    h = hashlib.sha256()
    with open(caminho_longo(p), 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def pasta_base(cliente, saida=None):
    return Path(saida) if saida else Path(cliente) / SUBPASTA_BASE


def slug(txt, n=40):
    t = unicodedata.normalize('NFKD', str(txt)).encode('ascii', 'ignore').decode()
    t = re.sub(r'[^0-9A-Za-z]+', '_', t).strip('_').lower()
    return t[:n] or 'x'


def competencia_de(d8):
    """ddmmaaaa -> aaaa-mm (ou None)."""
    d8 = (d8 or '').strip()
    return f'{d8[4:8]}-{d8[2:4]}' if len(d8) == 8 and d8.isdigit() else None


def _ler_texto(caminho):
    with open(caminho_longo(caminho), 'rb') as f:
        dados = f.read()
    try:
        return dados.decode('utf-8')
    except UnicodeDecodeError:
        return dados.decode('latin-1')


def _primeira_linha(caminho):
    with open(caminho_longo(caminho), 'rb') as f:
        return f.readline(4096).decode('latin-1').strip()


# ---------------------------------------------------------------- classificação das fontes SPED
def classificar_sped(caminho, nome):
    """Lê só o 0000. Devolve {tipo, cnpj, dt_ini, dt_fin, retif, carimbo, chave, competencia} ou None."""
    linha = _primeira_linha(caminho)
    p = linha.split('|')
    if len(p) < 5 or p[1] != '0000':
        return None
    if p[2] == 'LECD':
        tipo, ini, fim, cnpj, retif = 'ecd', p[3], p[4], p[6], p[14] if len(p) > 14 else '0'
        livro = (re.search(r'-([GRABZ])-', nome) or [None, 'G'])[1]
        chave_extra = livro
        retif = 1 if retif.strip() not in ('', '0') else 0
    elif p[2] == 'LECF':
        tipo, ini, fim, cnpj = 'ecf', p[10], p[11], p[4]
        retif = 1 if (p[12] if len(p) > 12 else 'N').strip().upper() in ('S', 'F') else 0
        chave_extra = ''
    elif len(p) >= 16 and len(p[6]) == 8 and p[6].isdigit() and len(p[9]) == 14:
        tipo, ini, fim, cnpj = 'efd_contrib', p[6], p[7], p[9]
        retif = 1 if p[3].strip() == '1' else 0
        chave_extra = ''
    elif len(p[4]) == 8 and p[4].isdigit():
        tipo, ini, fim, cnpj = 'efd_icms', p[4], p[5], p[7]
        retif = 1 if p[3].strip() not in ('', '0') else 0
        chave_extra = ''
    else:
        return None
    carimbos = [c for c in re.findall(r'(?<!\d)(\d{14})(?!\d)', nome) if c != cnpj and c[:2] in ('19', '20')]
    raiz = cnpj[:8] if tipo in ('efd_contrib', 'ecd', 'ecf') else cnpj
    return {'tipo': tipo, 'cnpj': cnpj, 'dt_ini': ini, 'dt_fin': fim, 'retif': retif,
            'carimbo': max(carimbos) if carimbos else '', 'competencia': competencia_de(ini),
            'chave': f'{tipo}|{raiz}|{ini}|{fim if tipo in ("ecd", "ecf") else ""}|{chave_extra}'}


def escolher_validas(fontes):
    """fontes: {rel: info}. Marca `valida` e `substituida_por` (última transmissão por chave de período)."""
    por_chave = {}
    for rel, f in fontes.items():
        c = f.get('sped')
        if not c:
            continue
        ordem = (c['retif'], c['carimbo'], f['mtime'], rel)
        if c['chave'] not in por_chave or ordem > por_chave[c['chave']][0]:
            por_chave[c['chave']] = (ordem, rel)
    vencedores = {v[1] for v in por_chave.values()}
    for rel, f in fontes.items():
        c = f.get('sped')
        if c:
            f['valida'] = rel in vencedores
            f['substituida_por'] = None if f['valida'] else por_chave[c['chave']][1]


# ---------------------------------------------------------------- leitura de um SPED (processo filho)
def _colunas(tipo, reg, n):
    alts = LEIAUTES.get(tipo, {}).get(reg)
    if not alts:
        return None
    for a in alts:
        if len(a) == n:
            return a
    base = max(alts, key=len)
    return base + [f'CAMPO_{i + 1}' for i in range(len(base), n)] if n > len(base) else base


def ler_sped(caminho, rel, tipo):
    """Devolve {REG: pyarrow.Table} com as colunas de rastreio e os campos do leiaute."""
    import pandas as pd
    import pyarrow as pa
    texto = _ler_texto(caminho)
    cnpj0, comp0 = '', None
    est_bloco = {}
    ultimo = {}
    pais = PAIS.get(tipo, {})
    comp_atual = None
    acum = {}
    for n, linha in enumerate(texto.splitlines(), 1):
        if not linha.startswith('|'):
            continue
        p = linha.split('|')
        if len(p) < 3:
            continue
        reg = p[1]
        if not REG_VALIDO.match(reg):
            continue
        if reg == '0000':
            info = classificar_sped(caminho, Path(rel).name) or {}
            cnpj0, comp0 = info.get('cnpj', ''), info.get('competencia')
            comp_atual = comp0
        ultimo[reg] = n
        if IGNORAR.match(reg):
            continue
        vals = p[2:-1] if p[-1].strip() == '' else p[2:]
        bloco = reg[0]
        if tipo == 'efd_contrib' and reg in ('A010', 'C010', 'D010', 'F010', 'I010', 'P010') and vals:
            est_bloco[bloco] = vals[0]
        if tipo == 'ecd':
            if reg == 'I150' and vals:
                comp_atual = competencia_de(vals[0]) or comp_atual
            elif reg == 'I200' and len(vals) > 1:
                comp_atual = competencia_de(vals[1]) or comp_atual
            elif reg == 'I350' and vals:
                comp_atual = competencia_de(vals[0]) or comp_atual
        cnpj = est_bloco.get(bloco, cnpj0) if (tipo == 'efd_contrib' and bloco in 'ACDFIP') else cnpj0
        pai = ultimo.get(pais[reg]) if reg in pais else None
        comp = comp_atual if tipo == 'ecd' else comp0
        acum.setdefault(reg, []).append((n, comp, cnpj, pai, vals))
    tabelas = {}
    for reg, linhas in acum.items():
        base = {'arquivo': [rel] * len(linhas), 'linha': [x[0] for x in linhas], 'competencia': [x[1] for x in linhas],
                'cnpj_estab': [x[2] for x in linhas], 'pai_linha': [x[3] for x in linhas]}
        df = pd.DataFrame(base)
        df['linha'] = df['linha'].astype('int64')
        df['pai_linha'] = pd.array(df['pai_linha'], dtype='Int64')
        ncamp = max(len(x[4]) for x in linhas)
        cols = _colunas(tipo, reg, ncamp)
        if cols is None:
            df['campos'] = [x[4] for x in linhas]
        else:
            matriz = [list(x[4]) + [None] * (len(cols) - len(x[4])) for x in linhas]
            dados = pd.DataFrame(matriz, columns=cols)
            for c in cols:
                s = dados[c]
                if _e_numerico(c):
                    dados[c] = pd.to_numeric(s.str.strip().str.replace(',', '.', regex=False).replace('', None),
                                             errors='coerce').astype('float64')
                elif _e_data(c):
                    dados[c] = pd.to_datetime(s.str.strip().replace('', None), format='%d%m%Y', errors='coerce')
                else:
                    dados[c] = s.astype('string')
            df = pd.concat([df, dados], axis=1)
        tabelas[reg] = pa.Table.from_pandas(df, preserve_index=False)
    return tabelas


def _tarefa_sped(args):
    caminho, rel, tipo = args
    t0 = time.time()
    try:
        return rel, ler_sped(caminho, rel, tipo), None, time.time() - t0
    except Exception as e:  # o erro volta ao processo principal, que também registra [ERRO]
        print(f'[ERRO] {rel}: {type(e).__name__}: {e}', file=sys.stderr)
        return rel, None, f'{type(e).__name__}: {e}', time.time() - t0


# ---------------------------------------------------------------- consultas xlsx (processo filho)
def codigo_consulta(nome):
    m = re.match(r'^\s*(\d{3}(?:\s*(?:,|e|E|-)\s*\d{3}(?=\D))*)', nome)
    if m:
        return '_'.join(re.findall(r'\d{3}', m.group(1)))
    return 'x_' + slug(Path(nome).stem, 30)


def _cabecalho(linhas):
    """Índice da linha de cabeçalho nas primeiras 30 (ou None): muitas células de texto distintas e linha seguinte com dado."""
    largura = max((sum(1 for v in r if v not in ('', None)) for r in linhas[:200]), default=0)
    if largura < 2:
        return None
    for i, r in enumerate(linhas[:30]):
        cel = [v for v in r if v not in ('', None)]
        if len(cel) >= max(2, int(0.6 * largura)) and all(isinstance(v, str) for v in cel) \
                and len(set(cel)) == len(cel) and i + 1 < len(linhas):
            return i
    return None


DATA_TXT = re.compile(r'^\d{2}/\d{2}/\d{4}$')


def _tipar(col):
    import pandas as pd
    vals = [v for v in col if v not in ('', None)]
    if not vals:
        return pd.Series([None] * len(col), dtype='string')
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
        return pd.Series([float(v) if v not in ('', None) else None for v in col], dtype='float64')
    if all(isinstance(v, (datetime, date)) or (isinstance(v, str) and DATA_TXT.match(v.strip())) for v in vals):
        out = []
        for v in col:
            if isinstance(v, datetime):
                out.append(v.date())
            elif isinstance(v, date):
                out.append(v)
            elif isinstance(v, str) and DATA_TXT.match(v.strip()):
                out.append(datetime.strptime(v.strip(), '%d/%m/%Y').date())
            else:
                out.append(None)
        return pd.Series(out, dtype='object')
    return pd.Series([None if v in ('', None) else (v.isoformat() if isinstance(v, (datetime, date)) else str(v))
                      for v in col], dtype='string')


def ler_consulta(caminho, rel, destino, codigo):
    """Grava um parquet por aba com conteúdo. Devolve {aba: {parquet, linhas, colunas, cabecalho}}."""
    import pandas as pd
    import python_calamine as pc
    with open(caminho_longo(caminho), 'rb') as f:
        wb = pc.CalamineWorkbook.from_filelike(io.BytesIO(f.read()))
    out, usados = {}, set()
    for aba in wb.sheet_names:
        brutas = wb.get_sheet_by_name(aba).to_python(skip_empty_area=False)
        pares = [(i + 1, list(r)) for i, r in enumerate(brutas) if any(v not in ('', None) for v in r)]
        if not pares:
            continue
        ncol = max(len(r) for _, r in pares)
        numeros = [i for i, _ in pares]
        linhas = [r + [''] * (ncol - len(r)) for _, r in pares]
        h = _cabecalho(linhas)
        if h is not None:
            nomes, vistos = [], {}
            for j, v in enumerate(linhas[h]):
                nm = str(v).strip() if v not in ('', None) else f'col_{j + 1}'
                vistos[nm] = vistos.get(nm, 0) + 1
                nomes.append(nm if vistos[nm] == 1 else f'{nm}_{vistos[nm]}')
            corpo, nums = linhas[h + 1:], numeros[h + 1:]
        else:
            nomes, corpo, nums = [f'col_{j + 1}' for j in range(ncol)], linhas, numeros
        df = pd.DataFrame({'_linha_xlsx': pd.Series(nums, dtype='int64')})
        for j, nm in enumerate(nomes):
            df[nm] = _tipar([r[j] for r in corpo]).values
        nome = f'{codigo}__{slug(aba)}'
        while nome in usados:
            nome += '_'
        usados.add(nome)
        alvo = Path(destino) / f'{nome}.parquet'
        df.to_parquet(caminho_longo(alvo), index=False)
        out[aba] = {'parquet': f'consultas/{nome}.parquet', 'linhas': len(df), 'colunas': len(nomes), 'cabecalho': h}
    return out


def _tarefa_consulta(args):
    caminho, rel, destino, codigo = args
    t0 = time.time()
    try:
        return rel, ler_consulta(caminho, rel, destino, codigo), None, time.time() - t0
    except Exception as e:  # o erro volta ao processo principal, que também registra [ERRO]
        print(f'[ERRO] {rel}: {type(e).__name__}: {e}', file=sys.stderr)
        return rel, None, f'{type(e).__name__}: {e}', time.time() - t0


# ---------------------------------------------------------------- varredura e manifesto
def arquivos_sped(cliente, padrao='*.txt') -> list:
    """SPED de `1. Documentos/ReceitaBX`, inclusive em subpastas (Escrituração Fiscal Digital etc.): a regra única de
    localização do motor. D14 (440, 2.2.10): f100_documental, f100_razao e documentos_operacoes liam só o primeiro
    nível e acusavam "nenhuma EFD-Contribuições" com os arquivos na subpasta."""
    sped = Path(cliente) / PASTA_SPED
    return sorted(sped.rglob(padrao)) if sped.exists() else []


def varrer(cliente):
    cliente = Path(cliente)
    achados = []
    for p in arquivos_sped(cliente):
        achados.append(('sped', p))
    cons = cliente / PASTA_CONSULTAS
    if cons.exists():
        for p in sorted(cons.rglob('*.xlsx')):
            partes = p.relative_to(cons).parts
            if p.name.startswith('~$') or any(x.startswith('_') for x in partes[:-1]):
                continue
            achados.append(('consulta', p))
    return achados


def ler_manifesto(base):
    m = Path(base) / 'manifesto.json'
    if m.exists():
        try:
            return json.loads(m.read_text(encoding='utf-8'))
        except (OSError, ValueError) as e:
            print(f'[AVISO] manifesto ilegível, base refeita do zero: {e}')
    return {'versao': VERSAO, 'fontes': {}, 'sped': {}}


def _gravar_json(caminho, dados):
    tmp = Path(str(caminho) + '.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    os.replace(tmp, caminho)


def preparar(cliente, saida=None, processos=None, forcar=False, verbose=True):
    """Atualiza a base. Devolve o resumo {tempo, reprocessados, ...}."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    t0 = time.time()
    cliente = Path(cliente)
    base = pasta_base(cliente, saida)
    (base / 'consultas').mkdir(parents=True, exist_ok=True)
    for t in TIPOS_SPED:
        (base / 'sped' / t).mkdir(parents=True, exist_ok=True)
    velho = {'versao': VERSAO, 'fontes': {}, 'sped': {}} if forcar else ler_manifesto(base)
    if velho.get('versao') != VERSAO:
        velho = {'versao': VERSAO, 'fontes': {}, 'sped': {}}
    fontes, erros = {}, []
    hashes = 0
    for tipo, p in varrer(cliente):
        rel = p.relative_to(cliente).as_posix()
        st = os.stat(caminho_longo(p))
        ant = velho['fontes'].get(rel)
        f = {'tipo_fonte': tipo, 'tamanho': st.st_size, 'mtime': round(st.st_mtime, 3)}
        if ant and ant.get('tamanho') == f['tamanho'] and ant.get('mtime') == f['mtime'] and ant.get('sha256'):
            f['sha256'] = ant['sha256']
            if tipo == 'sped':
                f['sped'] = ant.get('sped')
        else:
            f['sha256'] = sha256_arquivo(p)
            hashes += 1
            if tipo == 'sped':
                f['sped'] = classificar_sped(p, p.name)
        if tipo == 'sped' and not f.get('sped'):
            f['tipo_fonte'] = 'ignorado'
        fontes[rel] = f
    escolher_validas(fontes)

    max_proc = max(1, min(MAX_PROCESSOS, processos or os.cpu_count() or 1))
    tarefas_sped, tarefas_cons = [], []
    sped_novo = {}
    # SPED: o que entra e sai de cada tipo
    for t in TIPOS_SPED:
        atuais = {rel: f['sha256'] for rel, f in fontes.items() if f.get('valida') and f['sped']['tipo'] == t}
        anteriores = velho.get('sped', {}).get(t, {}).get('arquivos', {})
        faltam = [r for r in (velho.get('sped', {}).get(t, {}).get('registros') or {})
                  if not (base / 'sped' / t / f'{r}.parquet').exists()]
        if faltam:
            anteriores = {}
        ler = [r for r, s in atuais.items() if anteriores.get(r) != s]
        tirar = {r for r, s in anteriores.items() if atuais.get(r) != s}
        sped_novo[t] = {'atuais': atuais, 'ler': ler, 'tirar': tirar | set(ler), 'reconstruir': bool(faltam) or not anteriores}
        for r in ler:
            tarefas_sped.append((str(cliente / r), r, t))
    # consultas
    cons_ant = {rel: f for rel, f in velho['fontes'].items() if f.get('tipo_fonte') == 'consulta'}
    codigos = {}
    for rel, f in fontes.items():
        if f['tipo_fonte'] != 'consulta':
            continue
        cod = codigo_consulta(Path(rel).name)
        codigos[cod] = codigos.get(cod, 0) + 1
        if codigos[cod] > 1:
            cod = f'{cod}_{codigos[cod]}'
        f['codigo'] = cod
        ant = cons_ant.get(rel)
        derivados_ok = ant and ant.get('sha256') == f['sha256'] and ant.get('codigo') == cod and \
            all((base / d).exists() for d in ant.get('derivados', []))
        if derivados_ok:
            f['abas'], f['derivados'] = ant.get('abas', {}), ant.get('derivados', [])
            if ant.get('erro'):
                f['erro'] = ant['erro']
        else:
            for d in (ant or {}).get('derivados', []):
                (base / d).unlink(missing_ok=True)
            tarefas_cons.append((str(cliente / rel), rel, str(base / 'consultas'), cod))
    # fontes que sumiram: apagar derivados de consulta
    for rel, ant in cons_ant.items():
        if rel not in fontes:
            for d in ant.get('derivados', []):
                (base / d).unlink(missing_ok=True)

    lidos, tempos = {}, {}
    tarefas = sorted(tarefas_cons, key=lambda a: -os.path.getsize(caminho_longo(a[0])))
    if tarefas_sped or tarefas:
        with ProcessPoolExecutor(max_workers=max_proc) as ex:
            fut_c = [ex.submit(_tarefa_consulta, a) for a in tarefas]
            fut_s = [ex.submit(_tarefa_sped, a) for a in tarefas_sped]
            for fu in fut_c:
                rel, abas, erro, dt = fu.result()
                tempos[rel] = round(dt, 2)
                f = fontes[rel]
                if erro:
                    erros.append(f'{rel}: {erro}')
                    f['erro'], f['abas'], f['derivados'] = erro, {}, []
                else:
                    f['abas'] = abas
                    f['derivados'] = [a['parquet'] for a in abas.values()]
            for fu in fut_s:
                rel, tabs, erro, dt = fu.result()
                tempos[rel] = round(dt, 2)
                if erro:
                    erros.append(f'{rel}: {erro}')
                    fontes[rel]['erro'] = erro
                else:
                    lidos[rel] = tabs
    # mescla dos SPED por tipo/registro
    for t, s in sped_novo.items():
        if not s['ler'] and not s['tirar']:
            continue
        pasta = base / 'sped' / t
        regs = set(velho.get('sped', {}).get(t, {}).get('registros') or {})
        for rel in s['ler']:
            regs |= set((lidos.get(rel) or {}).keys())
        if s['reconstruir']:
            for x in pasta.glob('*.parquet'):
                x.unlink()
        contagem = {}
        for reg in sorted(regs):
            partes = []
            alvo = pasta / f'{reg}.parquet'
            if alvo.exists() and not s['reconstruir']:
                tab = pq.read_table(alvo)
                if s['tirar']:
                    import pyarrow.compute as pc
                    mask = pc.invert(pc.is_in(tab['arquivo'], value_set=pa.array(sorted(s['tirar']))))
                    tab = tab.filter(mask)
                if tab.num_rows:
                    partes.append(tab)
            for rel in s['ler']:
                tab = (lidos.get(rel) or {}).get(reg)
                if tab is not None:
                    partes.append(tab)
            if not partes:
                alvo.unlink(missing_ok=True)
                continue
            tab = pa.concat_tables(partes, promote_options='permissive') if len(partes) > 1 else partes[0]
            pq.write_table(tab, alvo)
            contagem[reg] = tab.num_rows
        s['registros'] = contagem
    # derivados dos SPED por fonte e manifesto
    manif_sped = {}
    for t, s in sped_novo.items():
        regs = s.get('registros')
        if regs is None:
            regs = velho.get('sped', {}).get(t, {}).get('registros', {})
        ok = {r: s['atuais'][r] for r in s['atuais'] if not fontes[r].get('erro')}
        manif_sped[t] = {'arquivos': ok, 'registros': regs}
        for rel in ok:
            fontes[rel]['derivados'] = [f'sped/{t}/{r}.parquet' for r in sorted(regs)]
    for rel, f in fontes.items():
        if f['tipo_fonte'] == 'sped' and not f.get('valida'):
            f['derivados'] = []
    manifesto = {'versao': VERSAO, 'atualizado_em': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                 'fontes': fontes, 'sped': manif_sped}
    _gravar_json(base / 'manifesto.json', manifesto)
    resumo = {'base': str(base), 'segundos': round(time.time() - t0, 2), 'fontes': len(fontes), 'hash_calculados': hashes,
              'sped_lidos': len(tarefas_sped), 'consultas_lidas': len(tarefas_cons), 'erros': erros,
              'sped_validos': {t: len(s['arquivos']) for t, s in manif_sped.items()},
              'tamanho_mb': round(sum(x.stat().st_size for x in base.rglob('*.parquet')) / 1e6, 1),
              'mais_lentos': sorted(tempos.items(), key=lambda x: -x[1])[:3]}
    return resumo


# ---------------------------------------------------------------- API de consulta
def nome_view(rel_parquet):
    p = Path(rel_parquet)
    if p.parts[0] == 'sped':
        return f'{p.parts[1]}_{p.stem.lower()}'
    return 'cons_' + re.sub(r'[^0-9a-z_]', '_', p.stem.lower())


def abrir(cliente=None, base=None):
    """Conexão DuckDB em memória com uma view por parquet da base. `base` tem prioridade sobre `cliente`."""
    import duckdb
    b = Path(base) if base else pasta_base(cliente)
    con = duckdb.connect()
    linhas = []
    for p in sorted(b.glob('sped/*/*.parquet')) + sorted(b.glob('consultas/*.parquet')):
        rel = p.relative_to(b).as_posix()
        v = nome_view(rel)
        con.execute(f'CREATE OR REPLACE VIEW "{v}" AS SELECT * FROM read_parquet(\'{p.as_posix()}\')')
        linhas.append((v, rel))
    con.execute('CREATE OR REPLACE TABLE catalogo (view VARCHAR, parquet VARCHAR)')
    if linhas:
        con.executemany('INSERT INTO catalogo VALUES (?, ?)', linhas)
    return con


def sha_fonte(base, rel):
    """sha256 de uma fonte pelo manifesto (None se ausente)."""
    m = ler_manifesto(base)
    return (m.get('fontes', {}).get(rel) or {}).get('sha256')


def desatualizada(cliente, saida=None):
    """True se alguma fonte mudou (tamanho/mtime), surgiu ou sumiu desde o último manifesto."""
    base = pasta_base(cliente, saida)
    m = Path(base) / 'manifesto.json'
    if not m.exists():
        return True
    velho = ler_manifesto(base).get('fontes', {})
    atuais = set()
    for _, p in varrer(cliente):
        rel = p.relative_to(Path(cliente)).as_posix()
        atuais.add(rel)
        st = os.stat(caminho_longo(p))
        f = velho.get(rel)
        if not f or f.get('tamanho') != st.st_size or f.get('mtime') != round(st.st_mtime, 3):
            return True
    return atuais != set(velho)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('cliente')
    ap.add_argument('--saida')
    ap.add_argument('--processos', type=int)
    ap.add_argument('--forcar', action='store_true')
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if not Path(a.cliente).is_dir():
        print(f'[ERRO] pasta do cliente não encontrada: {a.cliente}')
        return 2
    try:
        r = preparar(a.cliente, a.saida, a.processos, a.forcar)
    except Exception as e:
        print(f'[ERRO] base_dados: {type(e).__name__}: {e}')
        return 1
    print(f"base {r['segundos']}s | fontes {r['fontes']} | sha novos {r['hash_calculados']} | SPED lidos {r['sped_lidos']} "
          f"{r['sped_validos']} | consultas lidas {r['consultas_lidas']} | {r['tamanho_mb']} MB")
    for e in r['erros'][:10]:
        print(f'[ERRO] {e[:200]}')
    return 1 if r['erros'] else 0


if __name__ == '__main__':
    sys.exit(main())
