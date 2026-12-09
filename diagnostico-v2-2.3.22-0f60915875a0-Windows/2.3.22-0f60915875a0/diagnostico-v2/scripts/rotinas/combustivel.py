# -*- coding: utf-8 -*-
"""IT · Combustível (diesel) × receita, consumo e crédito ad rem — insumos para a frente de ICMS medir, não um limite.

Por que existe (444, 26/11/2026): a frente creditou todos os 464,6 mil L de diesel monofásico × ad rem × 70% (R$ 339,9
mil). O diesel custava 139% da receita de CT-e e o ICMS das prestações era R$ 104,9 mil: a premissa "todo litro foi
consumido em prestação tributada" não tinha sustentação e ninguém confrontou. Esta rotina entrega os números para a
investigação da causa; ela não reduz valor, não fixa faixa e não limita crédito ao débito.

Mede, das fontes do cliente:
1. Compras de diesel (C170 de entrada, NCM 2710.19.21/22): litros, valor, preço médio por competência, CST (60 ST,
   61 monofásico), UF do fornecedor, ICMS já creditado no item.
2. Teto teórico = litros do monofásico × ad rem da competência (`references/ad_rem_combustiveis.json`).
3. Receita de prestação (D190): total, com ICMS próprio (débito) e iniciada em outra UF (x932), no mesmo período.
4. Contábil (ECD): conta de combustível (consumo contábil × compras fiscais), receita contábil de frete, custo com frete
   de terceiros/agregados/subcontratação, frota (saldo das contas de veículos), CT-e tomados (D100 de entrada).
5. Estoque de combustível (H010), quando houver.
Indicadores de coerência são SINAIS para investigar (ver INDICADORES); nenhum é limite tributário.
"""
from __future__ import annotations

import json
import re

import pandas as pd

from . import _comum as c

ROTINA = 'combustivel'
PONTOS = ['COMBUSTIVEIS']
FAMILIAS = ['CRED_ICMS']
UF_IBGE = {'11': 'RO', '12': 'AC', '13': 'AM', '14': 'RR', '15': 'PA', '16': 'AP', '17': 'TO', '21': 'MA', '22': 'PI',
           '23': 'CE', '24': 'RN', '25': 'PB', '26': 'PE', '27': 'AL', '28': 'SE', '29': 'BA', '31': 'MG', '32': 'ES',
           '33': 'RJ', '35': 'SP', '41': 'PR', '42': 'SC', '43': 'RS', '50': 'MS', '51': 'MT', '52': 'GO', '53': 'DF'}
# Sinais (não limites): combustível maior que a receita do mesmo período; contábil × fiscal com divergência relevante.
INDICADORES = {'combustivel_sobre_receita': 1.0, 'divergencia_contabil_fiscal': 0.20, 'divergencia_receita': 0.10}
CONTA_COMB = re.compile(r'COMBUST|DIESEL|OLEO DIESEL|ABASTEC')
CONTA_TERC = re.compile(r'FRETE.*TERC|TERC.*FRETE|SUBCONTRAT|AGREGAD|CARRETEIR|AUTONOMO|TRANSPORTADOR')
CONTA_REC = re.compile(r'RECEITA.*(FRETE|TRANSPORT)|PRESTAC.*SERV.*TRANSP|SERVICOS? DE TRANSPORTE|FRETES?\b')
CONTA_FROTA = re.compile(r'CAMINH|VEIC|CARRETA|CAVALO|REBOQUE|SEMI-?REBOQUE|FROTA')


def _ad_rem():
    ref = json.loads((c.REFERENCES / 'ad_rem_combustiveis.json').read_text(encoding='utf-8'))
    tab = sorted(ref['diesel_b'], key=lambda x: x['desde'])
    return tab, tuple(ref.get('ncm_diesel') or ('27101921', '27101922'))


def _valor_ad_rem(tab, comp):
    v = None
    for x in tab:
        if comp >= x['desde']:
            v = x
    return v


def _ecd_contas(con, regra, natureza=None):
    if not c.tem(con, 'ecd_i050'):
        return {}
    contas = c.df(con, 'SELECT DISTINCT COD_CTA, CTA, COD_NAT, IND_CTA FROM ecd_i050')
    contas = contas[contas.IND_CTA.astype(str).str.upper() == 'A']
    if natureza:
        contas = contas[contas.COD_NAT.astype(str).str.zfill(2).isin(natureza)]
    return {r.COD_CTA: r.CTA for r in contas.itertuples() if regra.search(c.sem_acento(str(r.CTA)).upper())}


def _movimento(con, contas, dc):
    if not contas or not c.tem(con, 'ecd_i250'):
        return pd.DataFrame(columns=['ano', 'valor'])
    con.register('_cts', pd.DataFrame({'COD_CTA': list(contas)}))
    d = c.df(con, f'''SELECT substr(l.competencia, 1, 4) ano, sum(l.VL_DC) valor FROM ecd_i250 l
                      JOIN ecd_i200 h ON h.arquivo = l.arquivo AND h.linha = l.pai_linha
                      WHERE coalesce(h.IND_LCTO,'N') <> 'E' AND l.IND_DC = '{dc}'
                        AND l.COD_CTA IN (SELECT COD_CTA FROM _cts) GROUP BY 1 ORDER BY 1''')
    return d


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_icms_c170', 'efd_icms_c100', 'efd_icms_0200'):
        papel['motivo'] = 'EFD ICMS sem C100/C170/0200 na base: compras de combustível não medidas.'
        return c.gravar(ctx, papel)
    tab, ncms = _ad_rem()
    it = c.df(con, '''SELECT i.arquivo, i.linha, i.competencia, i.COD_ITEM, i.QTD, i.UNID, i.VL_ITEM, i.CST_ICMS, i.CFOP,
                             i.VL_ICMS, n.COD_PART, p.campos[2] descr, p.campos[7] ncm
                      FROM efd_icms_c170 i JOIN efd_icms_c100 n ON n.arquivo = i.arquivo AND n.linha = i.pai_linha
                      JOIN efd_icms_0200 p ON p.arquivo = i.arquivo AND p.campos[1] = i.COD_ITEM
                      WHERE n.IND_OPER = '0' AND coalesce(n.COD_SIT,'00') IN ('00','01','06','07','08')''')
    it['ncm'] = it.ncm.astype(str).str.replace(r'\D', '', regex=True)
    it = it[it.ncm.str.startswith(ncms)].copy()
    # NCM de diesel em item que não é diesel (444: ARLA cadastrado com 2710.19.21): fora da conta de litros
    it = it[~it.descr.astype(str).map(c.sem_acento).str.upper().str.contains(r'ARLA|AGENTE REDUTOR|UREIA', regex=True)]
    if not len(it):
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Sem compra de diesel (NCM 2710.19.21/22) nas entradas da EFD ICMS.'
        papel['fontes'] = c.fontes_de(ctx, [('efd_icms_c170', ['C170'])])
        return c.gravar(ctx, papel)
    fator = it.UNID.astype(str).str.upper().str.replace('³', '3').map(lambda u: 1000.0 if u in ('M3', 'M') else 1.0)
    it['litros'] = pd.to_numeric(it.QTD, errors='coerce').fillna(0) * fator
    it['valor'] = pd.to_numeric(it.VL_ITEM, errors='coerce').fillna(0)
    it['icms_creditado'] = pd.to_numeric(it.VL_ICMS, errors='coerce').fillna(0)
    it['cst'] = it.CST_ICMS.astype(str).str.replace('.0', '', regex=False).str.zfill(3).str[-2:]
    uf = pd.DataFrame(columns=['arquivo', 'COD_PART', 'uf'])
    if c.tem(con, 'efd_icms_0150'):
        uf = c.df(con, 'SELECT DISTINCT arquivo, COD_PART, COD_MUN FROM efd_icms_0150')
        uf['uf'] = uf.COD_MUN.astype(str).str[:2].map(UF_IBGE)
    it = it.merge(uf[['arquivo', 'COD_PART', 'uf']], on=['arquivo', 'COD_PART'], how='left')
    it['ad_rem'] = it.competencia.map(lambda k: (_valor_ad_rem(tab, str(k)) or {}).get('reais_por_litro'))
    mono = it[(it.cst == '61') & it.ad_rem.notna()]
    teto_bruto = float((mono.litros * mono.ad_rem).sum())
    # crédito do monofásico já escriturado: VL_ICMS do item CST 61 + ajuste de crédito no E111 com descrição de diesel/
    # convênio (módulo creditos_escriturados). O teto vira residual por mês (teto do mês − já creditado, nunca negativo).
    try:
        import creditos_escriturados as CE
        aj = CE.ajustes_icms(con, CE.RX_AJUSTE_DIESEL)
    except Exception:          # noqa: BLE001
        aj = {}
    mm = mono.assign(comp=mono.competencia.astype(str).str[:7], t=mono.litros * mono.ad_rem).groupby('comp') \
        .agg(teto=('t', 'sum'), item=('icms_creditado', 'sum'), litros=('litros', 'sum'))
    mm['ajuste_e111'] = mm.index.map(lambda k: aj.get(k, 0.0))
    mm['residual'] = (mm.teto - mm.item - mm.ajuste_e111).clip(lower=0)
    sem_credito = mm[(mm.item + mm.ajuste_e111) <= 0.01]
    # mês com crédito parcial: a empresa já aplicou a sua proporção (prestações tributadas × não tributadas, estorno);
    # a diferença não é oportunidade sem prova. O valor do indício é o teto dos meses SEM nenhum crédito.
    teto = float(sem_credito.teto.sum()) if len(sem_credito) else 0.0
    residual_parcial = float(mm.residual.sum()) - teto if len(mm) else 0.0
    ini = str(mono.competencia.min()) if len(mono) else str(it.competencia.min())
    janela = it[it.competencia >= ini]
    por_comp = it.groupby(['competencia', 'cst']).agg(litros=('litros', 'sum'), valor=('valor', 'sum'),
                                                      icms_creditado=('icms_creditado', 'sum')).reset_index()
    por_comp['preco_medio'] = (por_comp.valor / por_comp.litros.where(por_comp.litros > 0)).round(4)
    por_uf = janela.groupby(['cst', 'uf'], dropna=False).agg(litros=('litros', 'sum'), valor=('valor', 'sum')).reset_index()
    # CFOP declarado na entrada diz o destino escriturado (1556/2556 = uso e consumo; 1101/2101, 1653/2653 = insumo)
    por_cfop = janela.groupby(['cst', 'CFOP']).agg(litros=('litros', 'sum'), valor=('valor', 'sum')).reset_index()
    ind = {'periodo_monofasico_desde': ini if len(mono) else None,
           'litros_total': round(float(it.litros.sum()), 2), 'valor_total': round(float(it.valor.sum()), 2),
           'litros_janela': round(float(janela.litros.sum()), 2), 'valor_janela': round(float(janela.valor.sum()), 2),
           'preco_medio_janela': round(float(janela.valor.sum() / janela.litros.sum()), 4) if janela.litros.sum() else None,
           'litros_monofasico': round(float(mono.litros.sum()), 2), 'teto_teorico_ad_rem': round(teto_bruto, 2),
           'credito_monofasico_ja_escriturado': round(float(mm.item.sum() + mm.ajuste_e111.sum()), 2) if len(mm) else 0.0,
           'teto_meses_sem_credito': round(teto, 2), 'residual_meses_com_credito_parcial': round(residual_parcial, 2),
           'meses_monofasico_sem_credito': sorted(sem_credito.index)[:24],
           'icms_ja_creditado_nos_itens': round(float(it.icms_creditado.sum()), 2),
           'litros_por_cfop_janela': {str(k): round(float(v), 2) for k, v in janela.groupby('CFOP').litros.sum().items()},
           'ultima_competencia': str(it.competencia.max()),
           'ad_rem_a_conferir': sorted({x['desde'] for x in tab if x.get('situacao') != 'conferido'})}
    # receita das prestações no mesmo período (D190)
    if c.tem(con, 'efd_icms_d190'):
        d = c.df(con, 'SELECT competencia, CFOP, VL_OPR, VL_ICMS FROM efd_icms_d190 WHERE competencia >= ?', [ini])
        d['CFOP'] = d.CFOP.astype(str)
        prest = d[d.CFOP.str.match(r'^[567]3[5-6]\d$|^[567]932$')]
        ind.update(receita_prestacoes=round(float(prest.VL_OPR.sum()), 2),
                   receita_com_icms_proprio=round(float(prest[prest.VL_ICMS > 0].VL_OPR.sum()), 2),
                   debito_icms_prestacoes=round(float(prest.VL_ICMS.sum()), 2),
                   receita_iniciada_outra_uf=round(float(prest[prest.CFOP.str.endswith('932')].VL_OPR.sum()), 2))
        if ind['receita_prestacoes']:
            ind['combustivel_sobre_receita'] = round(ind['valor_janela'] / ind['receita_prestacoes'], 4)
    # contábil
    cc = _ecd_contas(con, CONTA_COMB, natureza=('04',))      # consumo: conta de resultado, nunca fornecedor
    ct = _ecd_contas(con, CONTA_TERC, natureza=('04',))
    cr = _ecd_contas(con, CONTA_REC, natureza=('04',))
    cf = _ecd_contas(con, CONTA_FROTA, natureza=('01',))
    fisc_ano = it.assign(ano=it.competencia.astype(str).str[:4]).groupby('ano').valor.sum()
    cont_ano = _movimento(con, cc, 'D').set_index('ano').valor if cc else pd.Series(dtype=float)
    terc_ano = _movimento(con, ct, 'D').set_index('ano').valor if ct else pd.Series(dtype=float)
    rec_ano = _movimento(con, cr, 'C').set_index('ano').valor if cr else pd.Series(dtype=float)
    anos = sorted(set(fisc_ano.index) | set(cont_ano.index) | set(rec_ano.index))
    recon = pd.DataFrame({'ano': anos, 'combustivel_fiscal': [fisc_ano.get(a, 0.0) for a in anos],
                          'combustivel_contabil': [cont_ano.get(a, 0.0) for a in anos],
                          'frete_terceiros_contabil': [terc_ano.get(a, 0.0) for a in anos],
                          'receita_frete_contabil': [rec_ano.get(a, 0.0) for a in anos]})
    ind.update(contas_combustivel=sorted(cc.values())[:8], contas_terceiros=sorted(ct.values())[:8],
               contas_receita_frete=sorted(cr.values())[:8], contas_frota=sorted(cf.values())[:8])
    if c.tem(con, 'efd_icms_d100'):
        tom = c.df(con, "SELECT count(*) n, sum(VL_DOC) v FROM efd_icms_d100 WHERE IND_OPER = '0'")
        ind['cte_tomados'] = {'documentos': int(tom.n.iloc[0] or 0), 'valor': round(float(tom.v.iloc[0] or 0), 2)}
    if c.tem(con, 'efd_icms_h010'):
        ind['estoque_h010'] = 'H010 presente: conferir os itens de combustível do inventário'
    else:
        ind['estoque_h010'] = 'sem H010 na base: estoque de combustível não medido (pedir controle de tanque, se houver)'
    sinais = []
    if ind.get('combustivel_sobre_receita') and ind['combustivel_sobre_receita'] >= INDICADORES['combustivel_sobre_receita']:
        sinais.append(f"combustível comprado = {ind['combustivel_sobre_receita']:.0%} da receita de prestações do mesmo período")
    tot_f, tot_c = float(recon.combustivel_fiscal.sum()), float(recon.combustivel_contabil.sum())
    if tot_c and abs(tot_f - tot_c) / max(tot_f, tot_c) >= INDICADORES['divergencia_contabil_fiscal']:
        sinais.append(f'combustível fiscal {c.brl(tot_f)} × contábil {c.brl(tot_c)}')
    rec_f = ind.get('receita_prestacoes')
    if rec_f and len(rec_ano):
        rc = float(recon[recon.ano >= ini[:4]].receita_frete_contabil.sum())
        if rc and abs(rc - rec_f) / max(rc, rec_f) >= INDICADORES['divergencia_receita']:
            sinais.append(f'receita de prestações fiscal {c.brl(rec_f)} × contábil {c.brl(rc)} (desde {ini[:4]})')
    if not ct and not ind.get('cte_tomados', {}).get('documentos'):
        sinais.append('nenhuma conta de frete de terceiros/agregados nem CT-e tomado: o diesel a mais não se explica '
                      'por subcontratação documentada')
    ind['sinais'] = sinais
    # SP: o crédito outorgado de 20% das transportadoras (RICMS-SP, Anexo III, art. 11, § 1º) veda o crédito do
    # combustível da atividade de transporte (29/11/2026, caso de referência). Opção pela descrição do E111 ou pelo código.
    uf_emp = None
    if c.tem(con, 'efd_icms_0000'):
        try:
            from . import _saidas as S
            uf_emp = S.uf_empresa(con)
        except Exception:          # noqa: BLE001
            uf_emp = None
    outorgado = pd.DataFrame()
    if uf_emp == 'SP' and c.tem(con, 'efd_icms_e111'):
        e = c.df(con, 'SELECT arquivo, linha, competencia, COD_AJ_APUR, DESCR_COMPL_AJ, VL_AJ_APUR FROM efd_icms_e111')
        outorgado = e[e.DESCR_COMPL_AJ.astype(str).map(c.sem_acento).str.upper().str.contains(r'OUTORGAD|ANEXO III.{0,12}ART\.? ?11\b',
                                                                                             regex=True)]
    ind['sp_credito_outorgado'] = bool(len(outorgado))
    indicios = []
    if len(outorgado):
        cred_sp = it[(it.competencia.astype(str) >= str(outorgado.competencia.min())) & (it.icms_creditado > 0)]
        if len(cred_sp):
            ir = c.indicio(
                'COMB-SP-OUTORGADO-COM-CREDITO-DE-DIESEL', 'ICMS', list(cred_sp.competencia), float(cred_sp.icms_creditado.sum()),
                f'Empresa de SP com crédito outorgado de transporte no E111 desde {outorgado.competencia.min()} e '
                f'{c.brl(cred_sp.icms_creditado.sum())} de ICMS creditado em itens de diesel no mesmo período. A opção pelo '
                'outorgado veda os demais créditos da atividade de transporte (RICMS-SP, Anexo III, art. 11, § 1º).',
                'Conferir se o diesel foi usado em outra atividade do contribuinte (crédito preservado) ou estornar.',
                len(cred_sp))
            ir.update(categoria='B', regra='RICMS-SP-AIII-A11-P1', natureza='indicio')
            indicios.append(ir)
        teto = 0.0          # optante: o teto ad rem não é oportunidade
    if teto > 0:
        indicios.append(c.indicio(
            'COMB-TETO-AD-REM', 'ICMS', list(mono.competencia), teto,
            f"Diesel monofásico desde {ini}: {ind['litros_monofasico']:,.2f} L × ad rem da competência = teto teórico "
            f"{c.brl(teto_bruto)}; já creditado no monofásico (item CST 61 e ajuste E111): "
            f"{c.brl(ind['credito_monofasico_ja_escriturado'])}. Valor deste indício = teto dos {len(sem_credito)} mês(es) "
            f"SEM nenhum crédito ({', '.join(sorted(sem_credito.index)[:6])}{'...' if len(sem_credito) > 6 else ''}): "
            f"{c.brl(teto)}. Nos meses com crédito parcial a diferença ({c.brl(residual_parcial)}) reflete a proporção já "
            'aplicada pela empresa e não é somada. '
            f"ICMS creditado em todos os itens de diesel (inclui o período anterior ao monofásico): "
            f"{c.brl(ind['icms_ja_creditado_nos_itens'])}. "
            f"Preço médio {ind['preco_medio_janela']} R$/L. Ad rem a conferir: {', '.join(ind['ad_rem_a_conferir']) or 'nenhum'}.",
            'Teto teórico, não crédito: o crédito depende dos litros consumidos em prestações cujo ICMS é devido à UF '
            '(regra da UF; no RS, RICMS/RS art. 31, notas 05 e 06). Prove o consumo (controle de abastecimento × viagem, '
            'MDF-e/CT-e, estoque) e separe teto, estimado e comprovado.', len(mono)))
        indicios[-1].update(natureza='indicio')
    if sinais:
        indicios.append(c.indicio(
            'COMB-COERENCIA', 'ICMS', list(janela.competencia), None,
            'Sinais de incoerência operacional a investigar antes de estimar o crédito: ' + '; '.join(sinais) + '.',
            'Investigar a causa antes de reduzir ou manter o valor: compras × consumo efetivo, estoque de combustível, '
            'frota própria × terceirizada, receitas fiscais × contábeis, viagens e UF competente, subcontratações, '
            'documentos disponíveis, créditos já apropriados e ad rem/alíquota por competência. Parâmetro setorial só '
            'se faltar dado da empresa, com fonte.', len(janela)))
    papel['fontes'] = c.fontes_de(ctx, [('efd_icms_c170', ['C170']), ('efd_icms_c100', ['C100']), ('efd_icms_0200', ['0200']),
                                        ('efd_icms_0150', ['0150']), ('efd_icms_d190', ['D190']), ('efd_icms_d100', ['D100']),
                                        ('ecd_i050', ['I050']), ('ecd_i250', ['I250'])])
    papel['universo'] = {'descricao': f'{len(it)} item(ns) de diesel na EFD ICMS (entradas).',
                         'linhas': c.universo_add(papel, it, 'compras_diesel'),
                         'competencias': sorted(set(it.competencia.dropna()))}
    papel['indicadores'] = ind
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s): teto ad rem e sinais de coerência para a frente investigar.' if indicios
                       else 'Diesel sem monofásico no período e sem sinal de incoerência.')
    base_df = it[['arquivo', 'linha', 'competencia', 'COD_ITEM', 'descr', 'ncm', 'cst', 'uf', 'litros', 'valor',
                  'icms_creditado', 'ad_rem']]
    return c.gravar(ctx, papel, base_df, extras={'Por competência': por_comp, 'Por UF': por_uf, 'Por CFOP': por_cfop,
                                                  'Contábil x fiscal': recon,
                                                  'Monofásico por mês': mm.reset_index() if len(mm) else None,
                                                  'Indicadores': pd.DataFrame([{'indicador': k, 'valor': str(v)}
                                                                               for k, v in ind.items()])})
