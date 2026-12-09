"""PER/DCOMP pela consulta de processamento do e-CAC (`1. Documentos/PERDCOMP/consulta_processamento_*.xlsx`).

Por que existe (P0-07, CLIENTE_910 119): a frente previdenciária e o 80 deram como "crédito de origem desconhecida" as
compensações previdenciárias de 2022-2023 e de 2026 (R$ 708.666,06 e R$ 308.352,41 na DCTFWeb). A consulta de
processamento do e-CAC, que estava no acervo, lista 108 DCOMP com tipo de crédito "Pagamento Indevido ou a Maior eSocial"
e a situação de cada uma; só 12 PER/DCOMP tinham PDF, e só os PDFs eram lidos. Esta rotina lê a consulta inteira e
entrega, por PER/DCOMP: tipo de crédito (a origem), tipo de documento, situação, data de transmissão e se há PDF.

Sinaliza; não decide classe nem valor (a consulta não traz valor). Situação com despacho decisório emitido (resultado a conferir
no despacho), não homologação, indeferimento ou discussão administrativa é indício de risco de não homologação: o risco é o débito compensado com multa e juros de mora. A multa isolada de 50% do
art. 74, § 17, da Lei 9.430/1996 sobre a mera não homologação foi declarada inconstitucional pelo STF (Tema 736,
RE 796.939, 2023) e não entra no risco, salvo má-fé comprovada (fora do alcance desta rotina).
"""
from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from . import _comum as c

ROTINA = 'perdcomp_processamento'
PONTOS = []
FAMILIAS = []

# situação do e-CAC → grupo (o que a situação diz sobre o crédito e o débito compensado)
GRUPOS = (
    ('substituido', ('RETIFICAD', 'CANCELAD', 'CANCELAMENTO')),     # antes de "deferido": cancelamento deferido
    ('decisao_ou_litigio', ('DESPACHO DECISORIO', 'NAO HOMOLOGAD', 'INDEFERID', 'DISCUSSAO ADMINISTRATIVA', 'MANIFESTACAO DE '
                      'INCONFORMIDADE', 'RECURSO', 'DRJ', 'CARF', 'PARCIALMENTE')),
    ('favoravel', ('HOMOLOGADO', 'DEFERIDO', 'RECONHECID')),
    ('em_andamento', ('EM ANALISE', 'ANALISE PRELIMINAR', 'ANALISE CONCLUIDA', 'EM PROCESSAMENTO', 'AGUARDANDO')),
)


def grupo_situacao(sit: str) -> str:
    s = c.sem_acento(sit)
    for g, chaves in GRUPOS:
        if any(k in s for k in chaves):
            return g
    return 'outra'


def origem_credito(tipo: str) -> str:
    s = c.sem_acento(tipo)
    if 'ESOCIAL' in s:
        return 'pagamento indevido ou a maior no eSocial (contribuição previdenciária, DCTFWeb)'
    if 'PREVIDENCI' in s:
        return 'contribuição previdenciária indevida ou a maior (GFIP/GPS)'
    if 'JUDICIAL' in s:
        return 'crédito de ação judicial (exige habilitação prévia e trânsito em julgado)'
    if 'PAGAMENTO INDEVIDO' in s:
        return 'pagamento indevido ou a maior (DARF)'
    if 'SALDO NEGATIVO' in s:
        return 'saldo negativo de IRPJ/CSLL'
    if 'RESSARCIMENTO' in s or 'NAO-CUMULATIV' in s or 'NAO CUMULATIV' in s:
        return 'ressarcimento de crédito de PIS/COFINS ou IPI'
    if 'RETENC' in s:
        return 'retenção na fonte'
    return 'outra'


def consultas(cliente) -> list:
    """Planilhas da consulta de processamento no acervo (a triagem é derivada; fica fora)."""
    if not cliente:
        return []
    docs = Path(cliente) / '1. Documentos'
    if not docs.is_dir():
        return []
    return sorted((p for p in docs.rglob('consulta_processamento_*.xlsx')
                   if not p.stem.lower().endswith('_triagem') and not p.name.startswith('~$')), key=lambda p: p.name)


def _data(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    m = re.match(r'(\d{2})/(\d{2})/(\d{4})', str(v or ''))
    return date(int(m[3]), int(m[2]), int(m[1])) if m else None


def ler(p: Path) -> list:
    import openpyxl
    ws = openpyxl.load_workbook(p, read_only=True, data_only=True).worksheets[0]
    linhas = list(ws.iter_rows(values_only=True))
    cab = None
    for i, r in enumerate(linhas[:20]):
        t = [c.sem_acento(x) for x in r]
        if any('PER/DCOMP' in x or 'PERDCOMP' in x for x in t) and any('SITUACAO' in x for x in t):
            cab = i
            idx = {}
            for k, x in enumerate(t):
                for nome, chave in (('numero', 'NUMERO'), ('data', 'TRANSMISS'), ('tipo_credito', 'TIPO DE CREDITO'),
                                    ('tipo_documento', 'TIPO DE DOCUMENTO'), ('situacao', 'SITUACAO')):
                    if chave in x and nome not in idx:
                        idx[nome] = k
            break
    if cab is None or not {'numero', 'situacao', 'tipo_credito'} <= set(idx):
        raise ValueError(f'{p.name}: cabeçalho da consulta de processamento não reconhecido')
    out = []
    for n, r in enumerate(linhas[cab + 1:], cab + 2):
        num = str(r[idx['numero']] or '').strip()
        if not re.match(r'\d{5}\.\d{5}\.\d{6}\.\d\.\d\.\d{2}-\d{4}$', num):
            continue
        d = _data(r[idx['data']]) if 'data' in idx else None
        out.append({'linha': n, 'numero': num, 'data_transmissao': d.isoformat() if d else None,
                    'competencia': c.comp_de_data(d), 'tipo_credito': str(r[idx['tipo_credito']] or '').strip(),
                    'tipo_documento': str(r[idx['tipo_documento']] or '').strip() if 'tipo_documento' in idx else '',
                    'situacao': str(r[idx['situacao']] or '').strip()})
    return out


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    arqs = consultas(ctx.get('cliente'))
    if not arqs:
        papel['motivo'] = ('Consulta de processamento de PER/DCOMP do e-CAC (consulta_processamento_*.xlsx) não encontrada '
                           'no acervo: a origem e a situação dos PER/DCOMP sem PDF ficam sem fonte.')
        return c.gravar(ctx, papel)
    p = arqs[-1]                                   # a mais recente (data no nome)
    fonte = c.fonte_arquivo(ctx, p, ['PER/DCOMP'])
    registros = ler(p)
    pdfs = {m[0] for f in p.parent.glob('*.pdf') for m in [re.findall(r'\d{5}\.\d{5}\.\d{6}\.\d\.\d\.\d{2}-\d{4}', f.name)] if m}
    df = pd.DataFrame(registros)
    papel['fontes'] = [fonte]
    n = 0
    if len(df):
        df.insert(0, 'arquivo', fonte['arquivo'])
        df['origem_credito'] = df.tipo_credito.map(origem_credito)
        df['grupo_situacao'] = df.situacao.map(grupo_situacao)
        df['tem_pdf'] = df.numero.isin(pdfs)
        n = c.universo_add(papel, df, 'consulta_processamento_ecac')
    papel['universo'] = {'descricao': f'PER/DCOMP da consulta de processamento do e-CAC ({p.name}).', 'linhas': n,
                         'competencias': sorted({x for x in df.get('competencia', []) if x}) if n else []}
    if not n:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = f'{p.name} sem PER/DCOMP.'
        return c.gravar(ctx, papel)
    vig = df[df.grupo_situacao != 'substituido']
    resumo = '; '.join(f'{o}: {k}' for o, k in vig.groupby('origem_credito').size().sort_values(ascending=False).items())
    sem_pdf = int((~vig.tem_pdf).sum())
    papel['resumo'] = {'consulta': p.name, 'total': int(len(df)), 'vigentes': int(len(vig)), 'sem_pdf': sem_pdf,
                       'por_origem': {k: int(v) for k, v in vig.groupby('origem_credito').size().items()},
                       'por_situacao': {k: int(v) for k, v in df.groupby('situacao').size().items()}}
    indicios = []
    esoc = vig[vig.origem_credito.str.startswith('pagamento indevido ou a maior no eSocial')]
    if len(esoc):
        indicios.append(c.indicio(
            'PERDCOMP-ORIGEM-ESOCIAL', 'previdenciario', list(esoc.competencia), None,
            f'{len(esoc)} DCOMP vigente(s) com crédito de pagamento indevido ou a maior no eSocial (transmitidas de '
            f'{esoc.data_transmissao.min()} a {esoc.data_transmissao.max()}); {int((~esoc.tem_pdf).sum())} sem PDF no '
            f'acervo. Situação: ' + '; '.join(f'{k} {v}' for k, v in esoc.groupby('situacao').size().items()) + '. '
            'É a origem das compensações previdenciárias da DCTFWeb: não tratar como crédito de origem desconhecida.',
            'Conciliar cada DCOMP com a compensação da DCTFWeb na competência do débito; obter o recibo ou o PDF das DCOMP '
            'sem PDF e o demonstrativo do pagamento indevido no eSocial (rubrica, competência, valor); verificar se o '
            'crédito decorre de ação judicial (inscrição com exigibilidade suspensa) antes de classificar.', len(esoc)))
    desf = vig[vig.grupo_situacao == 'decisao_ou_litigio']
    if len(desf):
        indicios.append(c.indicio(
            'PERDCOMP-RISCO-NAO-HOMOLOGACAO', 'federal', list(desf.competencia), None,
            f'{len(desf)} PER/DCOMP com despacho decisório emitido (resultado a conferir no despacho), não homologação, '
            f'indeferimento ou discussão administrativa: '
            + '; '.join(f'{k} {v}' for k, v in desf.groupby('situacao').size().items()) + '. '
            'Risco: o débito compensado, com multa e juros de mora, se a não homologação se mantiver. A multa isolada de '
            '50% (Lei 9.430/1996, art. 74, § 17) pela mera não homologação não entra: STF, Tema 736 (RE 796.939).',
            'Obter o despacho decisório e o débito vinculado de cada DCOMP (valor e competência) e o andamento da '
            'manifestação de inconformidade; sem esses documentos o risco é a apurar, nunca zero.', len(desf)))
    prev = vig[vig.origem_credito.str.startswith('contribuição previdenciária indevida')]
    if len(prev):
        indicios.append(c.indicio(
            'PERDCOMP-ORIGEM-PREVIDENCIARIA', 'previdenciario', list(prev.competencia), None,
            f'{len(prev)} PER/DCOMP vigente(s) com crédito de contribuição previdenciária indevida ou a maior (transmitidas '
            f'de {prev.data_transmissao.min()} a {prev.data_transmissao.max()}). Situação: '
            + '; '.join(f'{k} {v}' for k, v in prev.groupby('situacao').size().items()) + '. É a origem das compensações '
            'previdenciárias: não tratar como crédito de origem desconhecida.',
            'Conciliar com as compensações declaradas (GFIP/DCTFWeb) e obter o demonstrativo do recolhimento indevido.',
            len(prev)))
    jud = vig[vig.origem_credito.str.startswith('crédito de ação judicial')]
    if len(jud):
        indicios.append(c.indicio(
            'PERDCOMP-ORIGEM-JUDICIAL', 'federal', list(jud.competencia), None,
            f'{len(jud)} PER/DCOMP vigente(s) com crédito de ação judicial. Situação: '
            + '; '.join(f'{k} {v}' for k, v in jud.groupby('situacao').size().items()) + '. A compensação exige trânsito '
            'em julgado e habilitação prévia do crédito (Lei 9.430/1996, art. 74; CTN, art. 170-A).',
            'Obter o processo, a certidão de trânsito em julgado e o despacho de habilitação; conferir o saldo do crédito '
            'habilitado contra as compensações já transmitidas.', len(jud)))
    andam = vig[vig.grupo_situacao == 'em_andamento']
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(df)} PER/DCOMP na consulta ({len(vig)} vigentes, {sem_pdf} sem PDF). Por origem: {resumo}. '
                       f'Em andamento: {len(andam)}.')
    papel['indicios'] = indicios
    return c.gravar(ctx, papel, df)
