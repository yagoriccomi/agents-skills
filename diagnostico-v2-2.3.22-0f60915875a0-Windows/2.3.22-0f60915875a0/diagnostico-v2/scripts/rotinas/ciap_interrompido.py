# -*- coding: utf-8 -*-
"""CIAP interrompido sem baixa do bem (29/11/2026; omissão da caso de referência: parcelas paradas em 12/2022).

Fundamento (nacional): LC 87/1996, art. 20, § 5º — o crédito do ativo imobilizado é apropriado à razão de 1/48 por
mês, multiplicado pelo índice das saídas tributadas (e exportações) sobre o total das saídas do período (inciso III),
até a 48ª parcela; a alienação do bem antes do fim do quadriênio encerra a apropriação (inciso V); no fim do 48º mês o
saldo não apropriado se cancela (inciso VI). Escrituração: EFD ICMS/IPI, registros G110 (índice) e G125 (bem,
parcela). Não depende da UF.

Por bem (G125):
- início do quadriênio = mês da entrada (IM/IA) ou, para saldo inicial (SI), o mês do registro − (NUM_PARC − 1);
- parcela = (ICMS da operação + ST + frete + diferencial de alíquota) ÷ 48;
- devido: cada mês do quadriênio em que há EFD transmitida, até a baixa (BA, AT, PE, OT);
- interrupção: mês devido sem G125 do bem.
Valor do mês = parcela × índice. O índice vem do G110 do mês; sem G110 (CIAP parado), das saídas do C190 pela mesma
definição: (tributadas, CST 00/10/20/70/90, + exportação CFOP 7xxx) ÷ total, sem devoluções e remessas.
Prazo: LC 87/1996, art. 23, parágrafo único — o direito ao crédito extingue-se em 5 anos contados da emissão do
documento (G130 DT_DOC; sem G130 no acervo, o início do quadriênio). Leitura literal no valor (classe A/B); a contagem
por parcela, defendida por parte da doutrina, fica em indício separado de classe C (prazo controvertido), sem somar.
Bem de uso alheio provável (automóvel de passageiros, NCM 8703, pelo G140 + 0200) fica fora do valor: o próprio crédito
é questionável (LC 87/1996, art. 20, § 1º; risco à parte).
Classe A quando não há saída de ativo (CFOP x551) no período; B quando há (o bem pode ter sido vendido sem baixa).
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'ciap_interrompido'
PONTOS = ['ICMS_APURACAO']
FAMILIAS = ['CRED_ICMS']
BAIXA = ('BA', 'AT', 'PE', 'OT')
ENTRADA = ('IM', 'IA')
# automóvel de passageiros pela descrição do bem (0300) quando o NCM não está no acervo: heurística (limitação no catálogo)
PASSAGEIROS = __import__('re').compile(r'AUTOMOVEL|PASSEIO|SEDAN|\bSUV\b|COMPASS|XC ?60|XC ?90|COROLLA|CIVIC|SW4|TIGUAN|'
                                       r'COMMANDER|RENEGADE|\bONIX\b|HB20|\bPOLO\b|VIRTUS|T-?CROSS|KICKS|CRETA|EQUINOX|TRACKER')
TRIB = ('00', '10', '20', '70', '90')
FORA = ('201', '202', '208', '209', '210', '410', '411', '412', '413', '553', '556', '901', '902', '903', '904', '905',
        '906', '907', '908', '909', '910', '911', '912', '913', '914', '915', '916', '917', '949')


def _mes(v):
    return str(v)[:7]


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_icms_g125'):
        papel['estado'] = 'inaplicavel' if c.tem(con, 'efd_icms_0000') else 'sem_fonte'
        papel['motivo'] = 'Sem registro G125 na EFD ICMS/IPI: a empresa não escritura CIAP no acervo.'
        return c.gravar(ctx, papel)
    g = c.df(con, 'SELECT arquivo, linha, competencia, COD_IND_BEM, TIPO_MOV, VL_IMOB_ICMS_OP, VL_IMOB_ICMS_ST, '
                  'VL_IMOB_ICMS_FRT, VL_IMOB_ICMS_DIF, NUM_PARC, VL_PARC_PASS FROM efd_icms_g125')
    for k in ('VL_IMOB_ICMS_OP', 'VL_IMOB_ICMS_ST', 'VL_IMOB_ICMS_FRT', 'VL_IMOB_ICMS_DIF', 'VL_PARC_PASS'):
        g[k] = S._num(g[k])
    g['NUM_PARC'] = pd.to_numeric(g.NUM_PARC, errors='coerce').fillna(0).astype(int)
    g['TIPO_MOV'] = g.TIPO_MOV.astype(str).str.strip().str.upper()
    g['COD_IND_BEM'] = g.COD_IND_BEM.astype(str).str.strip()
    meses_efd = sorted(set(c.df(con, 'SELECT DISTINCT competencia FROM efd_icms_0000').competencia.map(_mes)))
    papel['fontes'] = c.fontes_de(ctx, [('efd_icms_g125', ['G125']), ('efd_icms_g110', ['G110']), ('efd_icms_c190', ['C190'])])
    n_univ = c.universo_add(papel, g, 'G125')
    hoje = ctx['hoje']
    limite = f'{hoje.year - 5:04d}-{hoje.month:02d}'           # competência mais antiga dentro dos 5 anos
    # índice do mês: G110; sem ele, C190
    indice = {}
    if c.tem(con, 'efd_icms_g110'):
        i = c.df(con, 'SELECT competencia, VL_TRIB_EXP, VL_TOTAL FROM efd_icms_g110')
        for r in i.itertuples():
            tot = float(S._num(pd.Series([r.VL_TOTAL])).iloc[0])
            if tot > 0:
                indice[_mes(r.competencia)] = float(S._num(pd.Series([r.VL_TRIB_EXP])).iloc[0]) / tot
    venda_ativo = set()
    if c.tem(con, 'efd_icms_c190'):
        s = c.df(con, 'SELECT competencia, CST_ICMS, CFOP, VL_OPR FROM efd_icms_c190 '
                      "WHERE substr(trim(CAST(CFOP AS VARCHAR)), 1, 1) IN ('5', '6', '7')")
        s['CFOP'] = s.CFOP.astype(str).str.strip()
        s['CST'] = s.CST_ICMS.astype(str).str.strip().str[-2:]
        s['VL'] = S._num(s.VL_OPR)
        s['competencia'] = s.competencia.map(_mes)
        venda_ativo = set(s[s.CFOP.str[-3:] == '551'].competencia)
        s = s[~s.CFOP.str[-3:].isin(FORA)]
        tot = s.groupby('competencia').VL.sum()
        trib = s[s.CST.isin(TRIB) | s.CFOP.str.startswith('7')].groupby('competencia').VL.sum()
        for m, t in tot.items():
            if m not in indice and t > 0:
                indice[m] = float(trib.get(m, 0.0)) / float(t)
    # documento e NCM de cada bem: G125 -> G130 (pai_linha) -> G140 (pai_linha) -> 0200 (COD_ITEM)
    doc, ncm = {}, {}
    if c.tem(con, 'efd_icms_g130'):
        g130 = c.df(con, 'SELECT arquivo, linha, pai_linha, DT_DOC FROM efd_icms_g130')
        x = g130.merge(g[['arquivo', 'linha', 'COD_IND_BEM']].rename(columns={'linha': 'pai_linha'}), on=['arquivo', 'pai_linha'])
        for r in x.itertuples():
            d_ = _mes(r.DT_DOC)
            doc[r.COD_IND_BEM] = min(doc.get(r.COD_IND_BEM, d_), d_)
        if c.tem(con, 'efd_icms_g140') and c.tem(con, 'efd_icms_0200'):
            g140 = c.df(con, 'SELECT arquivo, pai_linha, campos FROM efd_icms_g140')
            g140['COD_ITEM'] = g140.campos.map(lambda v: str(list(v)[1]).strip() if v is not None and len(v) > 1 else '')
            y = g140.merge(x[['arquivo', 'linha', 'COD_IND_BEM']].rename(columns={'linha': 'pai_linha'}), on=['arquivo', 'pai_linha'])
            cad = S._campos_0200(con, 'efd_icms_0200')
            y = y.merge(cad, on=['arquivo', 'COD_ITEM'], how='left')
            # item do bem cadastrado em outro mês: o mesmo código em qualquer 0200 do acervo
            outro = cad[cad.NCM.astype(str).str.strip() != ''].drop_duplicates('COD_ITEM').set_index('COD_ITEM').NCM
            y['NCM'] = y.NCM.where(y.NCM.notna() & (y.NCM.astype(str).str.strip() != ''), y.COD_ITEM.map(outro))
            for r in y.itertuples():
                if isinstance(r.NCM, str) and r.NCM:
                    ncm[r.COD_IND_BEM] = r.NCM.replace('.', '')
    descr = {}
    if c.tem(con, 'efd_icms_0300'):
        try:
            z = c.df(con, 'SELECT COD_IND_BEM, DESCR_ITEM FROM efd_icms_0300')
            descr = {str(r.COD_IND_BEM).strip(): c.sem_acento(r.DESCR_ITEM) for r in z.itertuples()}
        except Exception:          # noqa: BLE001  (0300 em lista de campos)
            descr = {}
    linhas = []
    for bem, b in g.groupby('COD_IND_BEM'):
        b = b.sort_values('competencia')
        icms = b[b.TIPO_MOV.isin(ENTRADA + ('SI',))][['VL_IMOB_ICMS_OP', 'VL_IMOB_ICMS_ST', 'VL_IMOB_ICMS_FRT',
                                                      'VL_IMOB_ICMS_DIF']].sum(axis=1)
        if icms.empty or float(icms.max()) <= 0:
            continue
        ent = b[b.TIPO_MOV.isin(ENTRADA)]
        if not ent.empty:
            inicio = _mes(ent.competencia.iloc[0])
        else:
            si = b[b.TIPO_MOV == 'SI'].iloc[0]
            inicio = c.mes_seguinte(_mes(si.competencia), -(max(int(si.NUM_PARC), 1) - 1))
        total = float(icms.max())
        parcela = total / 48.0
        fim = c.mes_seguinte(inicio, 47)
        baixa = b[b.TIPO_MOV.isin(BAIXA)]
        if not baixa.empty:
            fim = min(fim, c.mes_seguinte(_mes(baixa.competencia.iloc[0]), -1))
        registrados = set(b[b.TIPO_MOV.isin(ENTRADA + ('SI',))].competencia.map(_mes))
        emissao = doc.get(bem, inicio)
        for m in meses_efd:
            if inicio <= m <= fim and m not in registrados:
                ind = indice.get(m)
                linhas.append({'bem': bem, 'ncm': ncm.get(bem, ''), 'emissao_documento': emissao, 'competencia': m,
                               'inicio_quadrienio': inicio, 'icms_bem': round(total, 2), 'parcela': round(parcela, 2),
                               'indice': None if ind is None else round(ind, 6), 'credito': round(parcela * (ind or 0.0), 2),
                               'prescrita': emissao < limite, 'prescrita_por_parcela': m < limite,
                               'descricao': descr.get(bem, ''),
                               'alheio_provavel': ncm.get(bem, '').startswith('8703') or bool(PASSAGEIROS.search(descr.get(bem, ''))),
                               'venda_ativo_no_periodo': bool(venda_ativo & {x for x in meses_efd if m <= x <= fim})})
    papel['universo'] = {'descricao': f"{g.COD_IND_BEM.nunique()} bem(ns) no G125; {len(meses_efd)} mês(es) de EFD; "
                                      'parcelas devidas sem registro até a baixa ou a 48ª.',
                         'linhas': int(n_univ), 'competencias': sorted(set(g.competencia.map(_mes)))}
    if not linhas:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'CIAP sem interrupção: todo mês devido de cada bem tem parcela no G125.'
        return c.gravar(ctx, papel)
    d = pd.DataFrame(linhas)
    # uso alheio pela descrição ou NCM 8703 é heurística (29/11/2026): não exclui o crédito; vai em indício próprio
    alheios = d[d.alheio_provavel & ~d.prescrita]
    d_ok = d[~d.alheio_provavel]
    vivas = d_ok[~d_ok.prescrita]
    # o prazo controvertido vale para todo bem, inclusive o de uso alheio provável (a heurística não exclui)
    controv = d[d.prescrita & ~d.prescrita_por_parcela]
    # mesmo bem cadastrado duas vezes no 0300/G125 (mesma descrição, emissão e ICMS): sinalizar, não excluir
    chave = d.descricao.astype(str).str.upper().str.replace(r'\s+', ' ', regex=True).str.strip() + '|' \
        + d.emissao_documento.astype(str) + '|' + d.icms_bem.round(2).astype(str)
    bens_chave = d.assign(chave=chave).drop_duplicates('bem').groupby('chave').bem.agg(list)
    duplos = [b for b in bens_chave if len(b) > 1 and b[0] and str(b[0]).strip()]
    nota_dup = ('Possível cadastro em duplicidade: ' + '; '.join(' e '.join(map(str, b)) for b in duplos)
                + ' (mesma descrição, emissão e ICMS); conferir antes de somar as duas. ') if duplos else ''
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f"{d.bem.nunique()} bem(ns) com parcelas de CIAP não apropriadas sem baixa."
    sem_ind = int(vivas.indice.isna().sum())
    if not vivas.empty and vivas.credito.sum() > c.TOL:
        cat = 'B' if vivas.venda_ativo_no_periodo.any() else 'A'
        ind = c.indicio('CIAP-INTERROMPIDO-SEM-BAIXA', 'ICMS', vivas.competencia, float(vivas.credito.sum()),
                        f"{vivas.bem.nunique()} bem(ns) com {len(vivas)} parcela(s) devidas e não apropriadas, sem baixa no G125: "
                        f"{c.brl(vivas.credito.sum())} (parcela de 1/48 × índice de saídas tributadas do mês, G110 ou C190). "
                        + (f'{sem_ind} mês(es) sem índice calculável. ' if sem_ind else '')
                        + (f"{len(controv)} parcela(s) de bem com documento emitido há mais de 5 anos estão em indício à "
                           "parte (prazo controvertido). " if len(controv) else '')
                        + (f"{alheios.bem.nunique()} bem(ns) de uso alheio provável (automóvel) em indício à parte. " if len(alheios) else '')
                        + nota_dup + 'LC 87/1996, art. 20, § 5º, e art. 23, parágrafo único.',
                        'Conferir se o bem saiu do estabelecimento (venda, perda, transferência) sem o registro de baixa'
                        + (' — há saída de ativo (CFOP x551) no período' if cat == 'B' else '')
                        + '; sem saída, a parcela é crédito extemporâneo a apropriar no prazo.', len(vivas))
        ind.update(categoria=cat, regra='LC87-A20-P5')
        papel['indicios'] = [ind]
    if len(controv) and controv.credito.sum() > c.TOL:
        ic = c.indicio('CIAP-INTERROMPIDO-PRAZO-CONTROVERTIDO', 'ICMS', controv.competencia, float(controv.credito.sum()),
                       f"{controv.bem.nunique()} bem(ns) com documento emitido há mais de 5 anos e parcelas dentro de 5 anos "
                       f"contados de cada parcela: {c.brl(controv.credito.sum())}. Pela LC 87/1996, art. 23, parágrafo único "
                       '(5 anos da emissão do documento), o crédito está extinto; a contagem por parcela é controvertida. '
                       + (f"Inclui {controv[controv.alheio_provavel].bem.nunique()} bem(ns) de uso alheio provável. "
                          if controv.alheio_provavel.any() else '') + nota_dup,
                       'Decisão jurídica sobre a contagem do prazo; não somar ao indício principal.', len(controv))
        ic.update(categoria='C', regra='LC87-A23-PU')
        papel['indicios'].append(ic)
        papel['estado'] = 'com_indicio'
    if len(alheios) and alheios.credito.sum() > c.TOL:
        ia = c.indicio('CIAP-INTERROMPIDO-BEM-USO-ALHEIO-PROVAVEL', 'ICMS', alheios.competencia, float(alheios.credito.sum()),
                       f"{alheios.bem.nunique()} bem(ns) com descrição ou NCM de automóvel de passageiro "
                       f"({'; '.join(sorted(set(alheios.descricao.astype(str).str[:40])))}): {c.brl(alheios.credito.sum())} de "
                       'parcelas não apropriadas. Bem alheio à atividade não dá crédito (LC 87/1996, art. 20, § 1º, e art. 21, '
                       '§ 1º, III); a classificação é pela descrição, não pela prova do uso.',
                       'Conferir o uso do bem (frota de vendas, entrega, diretoria) antes de incluir ou excluir.', len(alheios))
        ia.update(categoria='B', regra='LC87-A20-P1', natureza='heuristica')
        papel['indicios'].append(ia)
        papel['estado'] = 'com_indicio'
    if not papel['indicios']:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Parcelas de CIAP não apropriadas só fora do prazo.'
    base_l = d.merge(g.drop_duplicates('COD_IND_BEM')[['COD_IND_BEM', 'arquivo', 'linha']], left_on='bem', right_on='COD_IND_BEM')
    return c.gravar(ctx, papel, base_l.drop(columns=['COD_IND_BEM']))
