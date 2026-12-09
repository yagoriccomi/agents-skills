# -*- coding: utf-8 -*-
"""DIFAL de ativo imobilizado e de uso e consumo não debitado (29/11/2026; omissões da caso de referência e da caso de referência; erro grave da 451: DIFAL de máquinas calculado sem a redução do Convênio ICMS 52/91).

Fundamento: CF, art. 155, § 2º, VII e VIII; LC 87/1996, art. 6º, § 1º, art. 12, XIII, e art. 13, IX e § 1º (redação da LC
190/2022): na entrada interestadual de bem para uso, consumo ou ativo de contribuinte, cabe ao destino a diferença entre
a alíquota interna e a interestadual. Alíquota interestadual: Resolução do Senado 22/1989 (7% das regiões Sul e Sudeste,
exceto ES, para Norte, Nordeste, Centro-Oeste e ES; 12% nos demais casos) e Resolução do Senado 13/2012 (4% para
importado, origem 1, 2, 3 e 8 do CST).

Por mês, nas entradas CFOP 2551, 2556, 2406 e 2407 (C170 + C100 + 0150 da EFD ICMS/IPI):
- itens fora dos capítulos 84, 85 e 87: DIFAL esperado pela base simples (valor × (interna − interestadual)) contra o
  débito lançado (C197 e E111 com código de DIFAL conferido ou descrição de diferencial de alíquota). Falta acima de
  R$ 100 no mês -> classe B; a base dupla (LC 190/2022 e lei estadual) entra como teto na memória;
- itens dos capítulos 84, 85 e 87 (máquinas, equipamentos e veículos): redução do Convênio ICMS 52/91 ou alíquota
  interna específica da UF podem zerar ou reduzir o DIFAL -> classe C, valor teto, separado.
A alíquota interna é a modal conferida da UF (references/aliquotas_modais_uf.json); UF sem alíquota conferida: rotina
inaplicável. Produtor rural com benefício (ex.: RO, item 18, Nota 14) e Simples Nacional não são tratados aqui.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from . import _comum as c
from . import _saidas as S
from .ciap_interrompido import PASSAGEIROS

ROTINA = 'difal_uso_ativo'
PONTOS = ['ICMS_APURACAO']
FAMILIAS = ['CLASSIF_REGIME']
CFOPS = ('2551', '2556', '2406', '2407')
SUL_SUDESTE = {'SP', 'RJ', 'MG', 'PR', 'SC', 'RS'}
CODIGOS_DIFAL = {'RO40000001', 'RO40000002'}       # descrição oficial no próprio C197 da 449
RX_DIFAL = re.compile(r'DIFAL|DIFERENC|DIF\.? ?(?:DE )?ALIQ', re.I)
RX_VEICULO = re.compile(r'VEICUL|CAMINHAO|AUTOMOVE|PASSAGEIRO|TRATOR|ONIBUS|MOTOCICL|REBOQUE|CARRETA|CAVALO MEC|MAQUINA|'
                        r'EMPILHADEIRA|ESCAVADEIRA|RETROESCAV|COLHEITADEIRA|PLANTADEIRA|PULVERIZADOR|COMPRESSOR|GERADOR')


def _metodos(uf):
    """Períodos do método de base do DIFAL da UF (references/difal_metodo_uf.json)."""
    try:
        t = json.loads((c.REFERENCES / 'difal_metodo_uf.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return (t.get('ufs') or {}).get(uf) or []


def metodo_da_competencia(periodos, comp):
    """(método, dispositivo) do período que contém a competência AAAA-MM; sem período, ('nao_confirmado', '')."""
    for p in periodos:
        if str(p['inicio'])[:7] <= comp and (not p.get('fim') or comp <= str(p['fim'])[:7]):
            return p['metodo'], p.get('dispositivo', '')
    return 'nao_confirmado', ''


def _interestadual(uf_origem, uf_destino, cst):
    if str(cst or '').strip()[:1] in ('1', '2', '3', '8'):
        return 0.04
    if uf_origem in SUL_SUDESTE and uf_destino not in SUL_SUDESTE:
        return 0.07
    return 0.12


def _debitos_lancados(con, uf):
    deb = {}
    if c.tem(con, 'efd_icms_c197'):
        d = c.df(con, 'SELECT competencia, campos FROM efd_icms_c197')
        for r in d.itertuples():
            cp = list(r.campos) if r.campos is not None else []
            if not cp:
                continue
            cod, desc = str(cp[0]).strip(), str(cp[1] if len(cp) > 1 else '')
            if cod in CODIGOS_DIFAL or RX_DIFAL.search(desc):
                # C197: COD_AJ, DESCR_COMPL_AJ, COD_ITEM, VL_BC_ICMS, ALIQ_ICMS, VL_ICMS, VL_OUTROS
                vals = S._num(pd.Series([cp[k] if len(cp) > k else '' for k in (5, 6)]))
                v = float(vals.iloc[0]) if float(vals.iloc[0]) else float(vals.iloc[1])
                deb[str(r.competencia)[:7]] = deb.get(str(r.competencia)[:7], 0.0) + v
    # E116 código 003 (antecipação do diferencial de alíquotas): guia própria do DIFAL, fora da apuração (29/11/2026:
    # a 451 tem 33 guias 003 que a primeira versão não lia). Mês de referência do MES_REF (MMAAAA) ou da competência.
    if c.tem(con, 'efd_icms_e116'):
        g = c.df(con, "SELECT competencia, COD_OR, VL_OR, MES_REF FROM efd_icms_e116 WHERE trim(CAST(COD_OR AS VARCHAR)) = '003'")
        ref = g.MES_REF.astype(str).str.replace(r'\D', '', regex=True)
        mes = (ref.str[2:6] + '-' + ref.str[:2]).where(ref.str.len() == 6, g.competencia.astype(str).str[:7])
        for comp, v in S._num(g.VL_OR).groupby(mes).sum().items():
            deb[comp] = deb.get(comp, 0.0) + float(v)
    if c.tem(con, 'efd_icms_e111'):
        e = c.df(con, 'SELECT competencia, COD_AJ_APUR, DESCR_COMPL_AJ, VL_AJ_APUR FROM efd_icms_e111')
        e = e[e.COD_AJ_APUR.astype(str).str.strip().isin(CODIGOS_DIFAL)
              | e.DESCR_COMPL_AJ.astype(str).str.contains(RX_DIFAL)]
        for comp, v in S._num(e.VL_AJ_APUR).groupby(e.competencia.astype(str).str[:7]).sum().items():
            deb[comp] = deb.get(comp, 0.0) + float(v)
    return deb


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    uf = S.uf_empresa(con)
    try:
        import st_periodos
        tab = st_periodos.carregar_tabela()
    except Exception:          # noqa: BLE001
        tab = None
    if not uf or tab is None or not any(x['uf'] == uf for x in tab):
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = f'UF {uf or "não identificada"} sem alíquota interna conferida em references/aliquotas_modais_uf.json.'
        return c.gravar(ctx, papel)
    if not (c.tem(con, 'efd_icms_c170') and c.tem(con, 'efd_icms_c100')):
        papel['motivo'] = 'Sem C100/C170 da EFD ICMS/IPI: entradas de uso, consumo e ativo não verificadas.'
        return c.gravar(ctx, papel)
    lista = ', '.join(f"'{x}'" for x in CFOPS)
    x = c.df(con, 'SELECT i.arquivo, i.linha, i.competencia, i.COD_ITEM, trim(CAST(i.CFOP AS VARCHAR)) AS CFOP, i.CST_ICMS, '
                  'i.VL_ITEM, i.VL_DESC, d.COD_PART, d.NUM_DOC FROM efd_icms_c170 i JOIN efd_icms_c100 d '
                  'ON d.arquivo = i.arquivo AND d.linha = i.pai_linha '
                  f'WHERE trim(CAST(i.CFOP AS VARCHAR)) IN ({lista})')
    papel['fontes'] = c.fontes_de(ctx, [('efd_icms_c170', ['C170']), ('efd_icms_c100', ['C100']), ('efd_icms_0150', ['0150']),
                                        ('efd_icms_c197', ['C197']), ('efd_icms_e111', ['E111'])])
    n_univ = c.universo_add(papel, x, 'entradas interestaduais de uso, consumo e ativo')
    if x.empty:
        papel['estado'] = 'sem_ocorrencia'
        papel['universo'] = {'descricao': 'Nenhuma entrada CFOP 2551/2556/2406/2407.', 'linhas': 0, 'competencias': []}
        papel['motivo'] = 'Sem entrada interestadual de uso, consumo ou ativo.'
        return c.gravar(ctx, papel)
    if c.tem(con, 'efd_icms_0150'):
        p = c.df(con, 'SELECT arquivo, COD_PART, NOME, COD_MUN FROM efd_icms_0150').drop_duplicates(['arquivo', 'COD_PART'])
        x = x.merge(p, on=['arquivo', 'COD_PART'], how='left')
    x['UF_ORIGEM'] = x.get('COD_MUN', pd.Series('', index=x.index)).astype(str).str[:2].map(S.UF_IBGE).fillna('')
    x = x[(x.UF_ORIGEM != uf) & (x.UF_ORIGEM != '')]
    cad = S._campos_0200(con, 'efd_icms_0200')
    x = x.merge(cad, on=['arquivo', 'COD_ITEM'], how='left')
    x['NCM'] = x.NCM.fillna('').astype(str).str.replace('.', '', regex=False)
    x['valor'] = (S._num(x.VL_ITEM) - S._num(x.VL_DESC)).clip(lower=0)
    x['inter'] = [_interestadual(o, uf, cst) for o, cst in zip(x.UF_ORIGEM, x.CST_ICMS)]
    interna = {}
    for m in set(x.competencia.astype(str).str[:7]):
        a, trans, _, _ = st_periodos.taxa_uf(tab, uf, m.replace('-', ''))
        interna[m] = float(a) if a is not None else (float(trans[2]) if trans else np.nan)
    x['comp'] = x.competencia.astype(str).str[:7]
    x['interna'] = x.comp.map(interna)
    x = x[x.interna > x.inter]
    x['difal_simples'] = x.valor * (x.interna - x.inter)
    x['difal_dupla'] = x.valor * (1 - x.inter) / (1 - x.interna) * x.interna - x.valor * x.inter
    x['difal_dentro'] = x.valor / (1 - x.interna) * x.interna - x.valor * x.inter
    periodos = _metodos(uf)
    met = {m: metodo_da_competencia(periodos, m) for m in set(x.comp)}
    x['metodo'] = x.comp.map(lambda m: met[m][0])
    # valor pelo método da lei da UF no mês; sem método confirmado, a base simples (menor) e a dupla como teto
    x['difal_lei'] = np.select([x.metodo == 'base_dupla', x.metodo == 'por_dentro_sem_excluir'],
                               [x.difal_dupla, x.difal_dentro], default=x.difal_simples)
    # sem NCM no cadastro, a descrição identifica veículo ou máquina (validação em 454 e 414: caminhão e automóveis)
    desc = x.get('DESCR_ITEM', pd.Series('', index=x.index)).fillna('').astype(str).map(c.sem_acento)
    x['maquina_veiculo'] = x.NCM.str[:2].isin(['84', '85', '87']) | ((x.NCM.str.strip('0') == '') & (desc.str.contains(RX_VEICULO) | desc.str.contains(PASSAGEIROS)))
    # ICMS com substituição tributária (CST x10, x30, x70), já cobrado por ST (x60) ou monofásico (x61, combustíveis):
    # o DIFAL do uso e consumo está no regime da ST ou não cabe (validação em 414 e 444: diesel e pneus)
    st = x.CST_ICMS.astype(str).str.strip().str[-2:].isin(['10', '30', '60', '61', '70']) | x.NCM.str.startswith(('2710', '2711'))
    n_st = int(st.sum())
    x = x[~st]
    deb = _debitos_lancados(con, uf)
    comum = x[~x.maquina_veiculo].groupby('comp')[['difal_simples', 'difal_dupla', 'difal_lei']].sum()
    linhas_b, linhas_c = [], []
    sobra = {}                       # débito/guia do mês que excede o esperado dos itens comuns (pode ser das máquinas)
    for m, r in comum.iterrows():
        falta = float(r.difal_lei) - deb.get(m, 0.0)
        sobra[m] = max(0.0, -falta)
        if falta > 100.0:
            linhas_b.append({'competencia': m, 'metodo': met[m][0], 'dispositivo': met[m][1],
                             'esperado_lei': round(float(r.difal_lei), 2), 'esperado_simples': round(float(r.difal_simples), 2),
                             'esperado_dupla': round(float(r.difal_dupla), 2), 'debitado': round(deb.get(m, 0.0), 2),
                             'falta': round(falta, 2), 'falta_teto_dupla': round(float(r.difal_dupla) - deb.get(m, 0.0), 2)})
    for m in set(x.comp) - set(comum.index):
        sobra[m] = deb.get(m, 0.0)
    mv = x[x.maquina_veiculo]
    papel['universo'] = {'descricao': f'{len(x)} item(ns) de entrada interestadual de uso, consumo e ativo (UF {uf}); '
                                      f'{int(x.maquina_veiculo.sum())} de máquinas, equipamentos e veículos (capítulos 84, 85, 87); '
                                      f'{n_st} com ST ou monofásico fora do cálculo.',
                         'linhas': int(n_univ), 'competencias': sorted(set(x.comp))}
    indicios = []
    if linhas_b:
        d = pd.DataFrame(linhas_b)
        nao_conf = d[d.metodo == 'nao_confirmado']
        metodos = '; '.join(f'{k}: {", ".join(sorted(set(g.competencia)))[:60]}' for k, g in d.groupby('metodo'))
        i1 = c.indicio('DIFAL-USO-ATIVO-NAO-DEBITADO', 'ICMS', d.competencia, float(d.falta.sum()),
                       f'{len(d)} mês(es) com DIFAL de uso, consumo e ativo (fora dos capítulos 84, 85 e 87) maior que o débito '
                       f'lançado e as guias E116 código 003: {c.brl(d.falta.sum())} pelo método de base da lei da UF ({metodos}). '
                       + (f'{len(nao_conf)} mês(es) sem método confirmado: base simples, com a dupla como teto '
                          f'({c.brl(nao_conf.falta_teto_dupla.sum())}). ' if len(nao_conf) else '')
                       + 'Alíquota interestadual pela origem (Res. Senado 22/1989 e 13/2012); interna modal conferida da UF; '
                       'método por UF em references/difal_metodo_uf.json.',
                       'Conferir guias de DIFAL pagas fora da EFD (DAE avulso); benefício do adquirente (produtor rural), '
                       'dispensa de ME/EPP da UF ou Simples do fornecedor podem mudar o valor.',
                       int((~x.maquina_veiculo).sum()))
        i1.update(categoria='B', regra='LC87-A13-PARAG1-LC190', natureza='indicio')   # valor calculado pela lei; o fato (não pago) depende de DAE fora da EFD
        indicios.append(i1)
    if not mv.empty and float(mv.difal_simples.sum()) > 100.0:
        g = (mv.groupby('comp').difal_simples.sum() - pd.Series(sobra)).dropna().clip(lower=0)
        g = g[g > 0]
        i2 = c.indicio('DIFAL-MAQUINAS-VEICULOS-A-VERIFICAR', 'ICMS', g.index, float(g.sum()),
                       f'{len(mv)} item(ns) de máquinas, equipamentos e veículos com DIFAL teto de {c.brl(g.sum())} (base simples, '
                       'sem redução). A redução de base do Convênio ICMS 52/91 (Anexos I e II) e a alíquota interna específica '
                       'da UF para veículos podem reduzir ou zerar o valor: não somar como confirmado.',
                       'Enquadrar cada NCM no Conv. ICMS 52/91 e na alíquota interna da UF; recalcular o DIFAL com a carga efetiva.',
                       int(len(mv)))
        i2.update(categoria='C', regra='CONV52-91')
        indicios.append(i2)
        linhas_c = mv
    if not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'DIFAL de uso, consumo e ativo debitado no mês (ou sem diferença de alíquota).'
        return c.gravar(ctx, papel)
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(indicios)} indício(s) de DIFAL de uso, consumo e ativo não debitado.'
    base_l = x[['arquivo', 'linha', 'competencia', 'NUM_DOC', 'NOME', 'UF_ORIGEM', 'NCM', 'DESCR_ITEM', 'CFOP', 'CST_ICMS',
                'valor', 'inter', 'interna', 'metodo', 'difal_lei', 'difal_simples', 'difal_dupla', 'maquina_veiculo']]
    return c.gravar(ctx, papel, base_l, extras={'Meses': pd.DataFrame(linhas_b)} if linhas_b else None)
