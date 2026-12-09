# -*- coding: utf-8 -*-
"""Saída com suspensão de PIS/COFINS (CST 09) fora das condições da lei (29/11/2026; omissões da caso de referência e da
caso de referência).

Tabela `references/suspensoes_pis_cofins.json`: cada suspensão conferida no texto da lei, com os NCM, a condição do
adquirente e a vigência. Para cada item de saída (C170 da EFD-Contribuições) com CST 09:

1. **Suspensão objetiva** (sem condição de adquirente, ex.: Lei 12.865/2013, art. 29): admitida no NCM e na vigência.
2. **Suspensão condicionada ao adquirente** (ex.: Lei 10.925/2004, art. 9º: venda a PJ que apure o imposto no lucro real
   e produza as mercadorias do art. 8º):
   - adquirente pessoa física: a suspensão nunca se aplica -> classe A (risco do débito não pago);
   - adquirente PJ: a condição (lucro real, atividade e declaração do adquirente) não está no SPED -> classe D,
     valor teto e pedido das declarações dos adquirentes.
3. **Sem suspensão identificada** para o NCM ou o CFOP (ex.: industrialização por encomenda, CFOP x124/x125) -> classe B:
   a empresa tem de indicar a base legal (nota fiscal, 0450, parecer).

Remessas que não são receita (CFOP x116/x117 de entrega futura, x9xx de remessa, exceto o faturamento x922) e
devoluções ficam fora. Valor: Σ (valor do item − desconto) × (alíquotas do regime do mês pelo 0110: 1,65% + 7,6% no não
cumulativo; 0,65% + 3% no cumulativo). Rotina sinaliza e quantifica; não decide classe final nem grau.
"""
from __future__ import annotations

import json

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'suspensao_pis_cofins'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO']
FAMILIAS = ['CLASSIF_SAIDAS']
TABELA = c.REFERENCES / 'suspensoes_pis_cofins.json'
ALIQ = {'nao_cumulativo': 0.0925, 'cumulativo': 0.0365, 'misto': 0.0925}
REMESSA = ('116', '117', '901', '902', '903', '904', '905', '906', '907', '908', '909', '910', '911', '912', '913', '914',
           '915', '916', '917', '920', '921', '923', '924', '925', '949')
DEVOLUCAO = ('201', '202', '208', '209', '210', '410', '411', '412', '413', '553', '556')
ENCOMENDA = ('124', '125')


def _vigente(s, comp):
    return str(s.get('inicio', '0000'))[:7] <= comp <= str(s.get('fim') or '9999')[:7]


def executar(base, contexto=None, tabela=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    x = S.itens_saida(con, "lpad(trim(CAST(i.CST_PIS AS VARCHAR)), 2, '0') = '09'")
    if x is None:
        papel['motivo'] = 'Sem C100/C170 da EFD-Contribuições: suspensão de PIS/COFINS não verificada.'
        return c.gravar(ctx, papel)
    susp = json.loads((tabela or TABELA).read_text(encoding='utf-8')).get('suspensoes', [])
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_c170', ['C170']), ('efd_contrib_c100', ['C100']),
                                        ('efd_contrib_0150', ['0150']), ('efd_contrib_0200', ['0200']),
                                        ('efd_contrib_0110', ['0110'])])
    fim = x.CFOP.str[-3:]
    alvo = (x.CST_PIS == '09') & ~fim.isin(REMESSA) & ~fim.isin(DEVOLUCAO)
    n_univ = c.universo_add(papel, x[alvo], 'saidas CST 09')
    if not alvo.any():
        papel['estado'] = 'sem_ocorrencia'
        papel['universo'] = {'descricao': 'Nenhuma saída com CST 09 (suspensão) no C170 da EFD-Contribuições.',
                             'linhas': int(n_univ), 'competencias': []}
        papel['motivo'] = 'Sem saída com suspensão de PIS/COFINS.'
        return c.gravar(ctx, papel)
    regime = S.regime_pis_cofins(con)
    x['aliq_pis_cofins'] = x.competencia.map(lambda k: ALIQ.get(regime.get(k, 'nao_cumulativo'), 0.0925))
    x['suspensao'] = ''
    x['condicao'] = ''
    # todas as suspensões que podem amparar o item (NCM e vigência); objetiva prevalece; senão, as condicionadas
    x['objetiva'] = False
    x['admite_pf'] = False
    for s in susp:
        ncm = x.NCM.str.startswith(tuple(s['ncm_prefixos']))
        if s.get('ncm_excluidos'):
            ncm &= ~x.NCM.str.startswith(tuple(s['ncm_excluidos']))
        sel = alvo & ncm & x.competencia.map(lambda k: _vigente(s, k))
        x.loc[sel, 'suspensao'] = x.loc[sel, 'suspensao'].where(x.loc[sel, 'suspensao'] == '', x.loc[sel, 'suspensao'] + '; ') + s['id']
        if s['adquirente'] == 'qualquer':
            x.loc[sel, 'objetiva'] = True
        else:
            x.loc[sel, 'condicao'] = x.loc[sel, 'condicao'].where(x.loc[sel, 'condicao'] == '', x.loc[sel, 'condicao'] + ' | ') \
                + s['fonte'] + ': ' + s['adquirente']
            if s.get('admite_pf'):
                x.loc[sel, 'admite_pf'] = True
    linhas, indicios = [], []

    def _registra(sel, id_, categoria, regra, memoria, contraprova):
        s_ = x[sel].copy()
        if s_.empty:
            return
        s_['tributo_suspenso'] = s_.VL_LIQ * s_.aliq_pis_cofins
        s_['verificacao'], s_['categoria'], s_['regra'] = id_, categoria, regra
        total = float(s_.tributo_suspenso.sum())
        if total < c.TOL:
            return
        ind = c.indicio(id_, 'PIS/COFINS', s_.competencia, total,
                        memoria + f' Base {c.brl(s_.VL_LIQ.sum())} em {len(s_)} item(ns) de {s_.NUM_DOC.nunique()} nota(s) a '
                        f'{s_.CNPJ.where(s_.CNPJ != "", s_.CPF).nunique()} adquirente(s); PIS e COFINS às alíquotas do regime '
                        f'do mês (0110): {c.brl(total)}.', contraprova, len(s_))
        ind.update(categoria=categoria, regra=regra)
        indicios.append(ind)
        linhas.append(s_)

    cond = alvo & (x.suspensao != '') & ~x.objetiva
    _registra(cond & (x.destinatario == 'PF') & ~x.admite_pf, 'SUSPENSAO-A-PESSOA-FISICA-SEM-AMPARO', 'A',
              'sem_suspensao_para_pf',
              'Venda com suspensão (CST 09) a pessoa física de produto cuja suspensão só alcança adquirente pessoa jurídica: '
              'a receita é tributada.',
              'Conferir se a nota não é remessa ou devolução e se o adquirente não tem CNPJ; sem isso, recolher PIS/COFINS '
              'com os acréscimos ou retificar a EFD-Contribuições.')
    _registra(cond & (x.destinatario == 'PF') & x.admite_pf, 'SUSPENSAO-PESSOA-FISICA-A-COMPROVAR', 'D',
              'L12350-A54-I',
              'Venda com suspensão (CST 09) a pessoa física. A suspensão só vale se o comprador produz suínos ou aves (Lei '
              '12.350/2010, art. 54, I, c; IN RFB 2.121/2022, art. 569, §§ 1º e 2º); para os demais, é venda a varejo, sem '
              'suspensão, e a receita é tributada.',
              'Comprovar a atividade de cada comprador pessoa física (cadastro de produtor, nota de produtor, GTA de suínos '
              'ou aves); o valor cai na proporção dos que comprovarem. Valor é teto.')
    _registra(cond & (x.destinatario == 'PJ'), 'SUSPENSAO-ADQUIRENTE-PJ-A-COMPROVAR', 'D', 'L10925-A9-I; L12350-A54-I',
              'Venda com suspensão (CST 09) a pessoa jurídica: a condição do adquirente (lucro real e uso como insumo, ou '
              'produção de carnes ou ração de suínos e aves; nunca revenda) não está no SPED.',
              'Declaração do adquirente (IN RFB 2.121/2022, art. 565) e atividade de cada comprador; o valor cai na proporção '
              'dos que comprovarem a condição. Valor é teto.')
    sem_base = alvo & (x.suspensao == '')
    enc = sem_base & fim.isin(ENCOMENDA)
    _registra(enc, 'SUSPENSAO-SEM-BASE-INDUSTRIALIZACAO-POR-ENCOMENDA', 'B', 'sem_base_legal_identificada',
              'Receita de industrialização por encomenda (CFOP x124/x125) com CST 09, sem suspensão conferida para esse caso '
              'na tabela de suspensões.',
              'A empresa indica a base legal (nota fiscal, registro 0450, ato de habilitação): regimes especiais com suspensão '
              '(REPETRO-Industrialização, drawback, exportadora preponderante, ZFM) dependem de habilitação; sem base, a receita é tributada.')
    sem_ncm = x.NCM.str.strip('0') == ''
    _registra(sem_base & ~fim.isin(ENCOMENDA) & sem_ncm, 'SUSPENSAO-ITEM-SEM-NCM', 'B', 'cadastro_sem_ncm',
              'Venda com CST 09 de item sem NCM no cadastro (0200): a suspensão não pode ser conferida.',
              'Classificar o item (NCM) e conferir a suspensão pela tabela; a falha é de cadastro antes de ser de tributo.')
    _registra(sem_base & ~fim.isin(ENCOMENDA) & ~sem_ncm, 'SUSPENSAO-SEM-BASE-NCM', 'B', 'sem_base_legal_identificada',
              'Venda com CST 09 de produto (NCM) sem suspensão conferida na tabela de suspensões.',
              'Conferir o NCM e a base legal indicada na nota (inclusive regimes especiais com habilitação); produto sem '
              'suspensão gera débito de PIS/COFINS.')
    papel['universo'] = {'descricao': f'{int(alvo.sum())} item(ns) de saída com CST 09 (sem remessas e devoluções); '
                                      f'{len(susp)} suspensão(ões) conferida(s) na tabela.',
                         'linhas': int(n_univ), 'competencias': sorted(set(x[alvo].competencia))}
    if not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Saídas com CST 09 dentro das suspensões conferidas e com adquirente PJ.'
        return c.gravar(ctx, papel)
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(indicios)} indício(s) de suspensão de PIS/COFINS fora das condições.'
    base_l = pd.concat(linhas, ignore_index=True)[['arquivo', 'linha', 'competencia', 'NUM_DOC', 'CHV_NFE', 'NOME', 'CPF',
                                                    'CNPJ', 'NCM', 'DESCR', 'CFOP', 'CST_PIS', 'VL_LIQ', 'aliq_pis_cofins',
                                                    'tributo_suspenso', 'suspensao', 'verificacao', 'categoria', 'regra']]
    return c.gravar(ctx, papel, base_l)
