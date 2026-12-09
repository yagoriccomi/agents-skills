# -*- coding: utf-8 -*-
"""Isenção de ICMS na saída interna aplicada fora das condições da norma (29/11/2026; omissões da caso de referência).

Regra geral, parametrizada por UF em `references/beneficios_icms_saida.json` (só normas conferidas no texto oficial; UF
sem linha = rotina inaplicável, sem suposição):

1. **Produto fora do rol** (`rol`): saída interna com CST 40/41 de produto de uma família listada cuja descrição não é a
   do item isento (ex.: RO, Tabela 5, item 06 isenta "sal mineralizado", não o sal comum; "farelo de quirera de
   milho", não a quirera). Classe A quando a própria empresa também vendeu a mesma família tributada no período
   (tratamento inconsistente); B quando não.
2. **Destinatário fora da condição** (`beneficios`): isenção que exige destinatário qualificado (ex.: RO, item 12:
   milho a produtor, cooperativa de produtores, indústria de ração ou órgão oficial).
   - PF com inscrição estadual: produtor rural, admitido.
   - PF sem inscrição estadual: qualidade de produtor não provada no acervo -> D (cadastro de produtor ou declaração).
   - PJ cujo nome indica cooperativa, indústria de ração ou órgão oficial: admitida.
   - Demais PJ: B (Python identifica e calcula; a qualidade do destinatário se confirma pelo CNAE/contrato social).
3. **Dedução obrigatória do imposto dispensado** (`deducao_obrigatoria`): sem `Vlr ICMS Desonerado` no XML da saída
   isenta -> C (risco condicionado à leitura do fisco; a omissão pode custar o benefício). Só com o XML (consulta 038).

Valor: Σ (valor do item − desconto) × alíquota interna. A alíquota é a que a própria empresa aplica nas saídas internas
tributadas do mês (modal); sem ela, a do mês observado mais próximo. Não decide classe, grau nem monetização; o
estorno de crédito das entradas vinculadas a saídas isentas é outra frente (não somar).
"""
from __future__ import annotations

import json
import re

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'beneficio_icms_saida'
PONTOS = ['ICMS_APURACAO']
FAMILIAS = ['CLASSIF_SAIDAS', 'BENEF_FISCAL']
TABELA = c.REFERENCES / 'beneficios_icms_saida.json'
# Qualificação do destinatário PJ pelo nome (classe B: confirma-se pelo CNAE). O nome que indica comércio, representação
# ou outra atividade prevalece sobre o que indica produção (ex.: "negociações agropecuárias" é intermediação).
PJ_ADMITIDA = re.compile(r'COOP|\bRACA|RACOES|NUTRI|NUT\.? ?ANIMAL|SUPLEMENT|AGRO ?INDUSTR|GRANJA|FAZENDA|CRIACAO|AVICOLA|'
                         r'SUINO|FRIGORIF|PECUARIA|FOMENTO|EMATER|IDARON|SECRETARIA|PREFEITURA|GOVERNO|ESTADO DE')
PJ_NAO_QUALIFICADA = re.compile(r'AUTOPECA|HIDRO|REPRESENTA|SUPERMERC|MERCADO|COMERCIO|COMERCIAL|CEREAIS|ARMAZEM|LOJA|'
                                r'\bCASA D|VAREJ|ASSOCIA|DISTRIBUI|ATACAD|NEGOCIA|PECUARISTA')


def _aliquota(obs, comp, uf=None, tabela=None):
    """Alíquota interna do mês: a que a empresa aplicou nas saídas internas tributadas; sem ela, a modal conferida da
    UF (references/aliquotas_modais_uf.json); sem as duas, a do mês observado mais próximo."""
    if comp in obs:
        return obs[comp]
    if uf and tabela is not None:
        import st_periodos
        a, trans, _, _ = st_periodos.taxa_uf(tabela, uf, comp.replace('-', ''))
        if a is not None:
            return float(a)
        if trans:
            return float(trans[2])
    if not obs:
        return None
    antes = [k for k in obs if k <= comp]
    return obs[max(antes)] if antes else obs[min(obs)]


def _vigente(b, comp):
    return str(b.get('inicio', '0000'))[:7] <= comp <= str(b.get('fim') or '9999')[:7]


def _ncm(x, prefixos):
    return x.NCM.str.startswith(tuple(prefixos)) if prefixos else pd.Series(False, index=x.index)


def executar(base, contexto=None, tabela=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    uf = S.uf_empresa(con)
    regras = json.loads((tabela or TABELA).read_text(encoding='utf-8'))
    ben = [b for b in regras.get('beneficios', []) if b['uf'] == uf]
    rol = [b for b in regras.get('rol', []) if b['uf'] == uf]
    if not ben and not rol:          # antes de ler os itens: UF sem norma conferida não custa leitura nenhuma
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = f'UF {uf or "não identificada"} sem benefício de saída conferido em references/beneficios_icms_saida.json.'
        return c.gravar(ctx, papel)
    # só saídas internas (5xxx) isentas ou tributadas interessam: isentas para a regra, tributadas para a coerência
    x = S.itens_saida(con, "trim(CAST(i.CFOP AS VARCHAR)) LIKE '5%' AND right(trim(CAST(i.CST_ICMS AS VARCHAR)), 2) "
                           "IN ('40', '41', '00', '20')")
    if x is None:
        papel['motivo'] = 'Sem C100/C170 da EFD-Contribuições: saídas isentas não verificadas.'
        return c.gravar(ctx, papel)
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_c170', ['C170']), ('efd_contrib_c100', ['C100']),
                                        ('efd_contrib_0150', ['0150']), ('efd_contrib_0200', ['0200'])])
    interna = x.CFOP.str.startswith('5') & ((x.UF_DEST == uf) | (x.UF_DEST == ''))
    isenta = interna & x.CST_ICMS.isin(['40', '41'])
    tributada = interna & x.CST_ICMS.isin(['00', '20'])
    obs = S.aliquota_interna_observada(con, uf)
    try:
        import st_periodos
        tab_uf = st_periodos.carregar_tabela()
    except Exception:          # noqa: BLE001
        tab_uf = None
    aliq = {k: _aliquota(obs, k, uf, tab_uf) for k in set(x.competencia)}
    x['aliq_interna'] = x.competencia.map(aliq)
    n_univ = c.universo_add(papel, x[isenta], 'saidas internas isentas')
    linhas, indicios = [], []

    def _registra(sel, id_, categoria, regra, memoria, contraprova, natureza=None):
        s = x[sel].copy()
        if s.empty:
            return
        s['icms_dispensado'] = s.VL_LIQ * s.aliq_interna.fillna(0.0)
        s['verificacao'], s['regra'], s['categoria'] = id_, regra, categoria
        total = float(s.icms_dispensado.sum())
        if total < c.TOL:
            return
        sem_aliq = int(s.aliq_interna.isna().sum())
        ind = c.indicio(id_, 'ICMS', s.competencia, total,
                        memoria + f' Base {c.brl(s.VL_LIQ.sum())} em {len(s)} item(ns) de {s.NUM_DOC.nunique()} nota(s); '
                        f'ICMS à alíquota interna aplicada pela própria empresa no mês: {c.brl(total)}.'
                        + (f' {sem_aliq} item(ns) sem alíquota observada.' if sem_aliq else ''),
                        contraprova, len(s))
        ind.update(categoria=categoria, regra=regra)
        if natureza:
            ind['natureza'] = natureza
        indicios.append(ind)
        linhas.append(s)

    for r in rol:
        fam = isenta & _ncm(x, r['ncm_prefixos'])
        if r.get('descricao_regex'):
            fam &= x.DESCR.str.contains(r['descricao_regex'], regex=True)
        fora = fam & ~x.DESCR.str.contains(r['admitido_se_descricao'], regex=True)
        mesma_familia_tributada = (tributada & _ncm(x, r['ncm_prefixos'])).any()
        _registra(fora, f"ICMS-ISENCAO-FORA-DO-ROL-{r['familia'].upper().replace(' ', '-')}",
                  'A' if mesma_familia_tributada else 'B', r['id'],
                  f"Saída interna com CST 40/41 de {r['familia']} que não é o produto isento ({r['texto']}; {r['fonte']})."
                  + (' A empresa também vendeu a mesma família tributada no período (tratamento inconsistente).'
                     if mesma_familia_tributada else ''),
                  'Conferir na nota se o produto é o do rol (descrição, composição) e se outra norma da UF isenta a saída.')
    for b in ben:
        alvo = isenta & _ncm(x, b['ncm_prefixos']) & x.competencia.map(lambda k: _vigente(b, k))
        if b.get('descricao_regex'):
            alvo &= x.DESCR.str.contains(b['descricao_regex'], regex=True) | x.NCM.str.startswith(tuple(b['ncm_prefixos']))
        pf_sem_ie = alvo & (x.destinatario == 'PF') & (x.IE.str.replace(r'\D', '', regex=True).isin(['', '0']))
        nome = x.NOME.map(c.sem_acento)
        pj_forte = alvo & (x.destinatario == 'PJ') & nome.str.contains(PJ_NAO_QUALIFICADA)
        pj = (alvo & (x.destinatario == 'PJ') & ~nome.str.contains(PJ_ADMITIDA)) | pj_forte
        # nome que sugere destinatário admitido (cooperativa, ração, granja) é heurística: não exclui o risco, só o
        # rebaixa para conferência por amostra (29/11/2026)
        pj_nome_admitido = alvo & (x.destinatario == 'PJ') & ~pj
        cond = '; '.join(b['destinatarios_admitidos'])
        _registra(pj_forte, f"ICMS-ISENCAO-DESTINATARIO-PJ-{b['produto'].upper()}", 'B', b['id'],
                  f"Saída interna isenta de {b['produto']} a PJ cujo nome indica comércio, representação ou outra atividade "
                  f"fora da condição ({cond}; {b['fonte']}).",
                  'Confirmar a atividade do destinatário (cartão CNPJ/CNAE, contrato social); se não for produtor, cooperativa, '
                  'indústria de ração ou órgão oficial, o ICMS é devido.', natureza='heuristica')
        _registra(pj & ~pj_forte, f"ICMS-ISENCAO-DESTINATARIO-PJ-A-QUALIFICAR-{b['produto'].upper()}", 'B', b['id'],
                  f"Saída interna isenta de {b['produto']} a PJ sem qualificação aparente no nome ({cond}).",
                  'Qualificar cada destinatário pelo CNAE (cartão CNPJ) antes de concluir; valor é teto.')
        _registra(pj_nome_admitido, f"ICMS-ISENCAO-DESTINATARIO-PJ-ADMITIDO-PELO-NOME-{b['produto'].upper()}", 'B', b['id'],
                  f"Saída interna isenta de {b['produto']} a PJ cujo nome sugere destinatário admitido ({cond}); a "
                  'condição não está provada no acervo, só sugerida pelo nome.',
                  'Conferir o CNAE dos maiores destinatários (amostra por valor); confirmado, o indício cai.',
                  natureza='heuristica')
        _registra(pf_sem_ie, f"ICMS-ISENCAO-DESTINATARIO-PF-SEM-IE-{b['produto'].upper()}", 'D', b['id'],
                  f"Saída interna isenta de {b['produto']} a pessoa física sem inscrição estadual: a qualidade de produtor "
                  f"exigida ({cond}) não está provada no acervo.",
                  'Cadastro de produtor rural do adquirente na SEFAZ ou declaração de destinação; o valor cai na proporção '
                  'dos adquirentes que provarem a condição.')
    # dedução obrigatória do imposto dispensado (só com o XML da saída)
    ded = [d for d in regras.get('deducao_obrigatoria', []) if d['uf'] == uf]
    if ded and c.tem(con, 'cons_038__planilha'):
        try:
            xm = c.df(con, 'SELECT "Chave NF-e" AS chave, "CST ICMS" AS cst, "CFOP" AS cfop, "Vlr Total Produtos" AS vprod, '
                           '"Vlr ICMS Desonerado" AS deson, "Período" AS periodo, "Tipo Operação" AS tipo FROM cons_038__planilha')
            xm['cst'] = xm.cst.astype(str).str.strip().str[-2:]
            xm['cfop'] = xm.cfop.astype(str).str.strip()
            for k in ('vprod', 'deson'):
                xm[k] = S._num(xm[k])
            sem = xm[xm.cst.isin(['40', '41']) & xm.cfop.str.startswith('5') & (xm.deson <= 0)]
            chaves = set(sem.chave.astype(str))
            sel = isenta & x.CHV_NFE.astype(str).isin(chaves)
            _registra(sel, 'ICMS-ISENCAO-SEM-DEDUCAO-DO-IMPOSTO', 'C', ded[0]['id'],
                      f"Saída isenta sem o ICMS dispensado deduzido e demonstrado no XML (vICMSDeson zerado). {ded[0]['texto']}",
                      'Risco condicionado: conferir se o abatimento está demonstrado de outra forma (informações complementares, '
                      'preço líquido). Sobrepõe-se aos demais indícios desta rotina: não somar.')
        except Exception as e:          # noqa: BLE001
            papel['motivo'] = f'XML de saída sem as colunas esperadas: {str(e)[:120]}. '
    papel['universo'] = {'descricao': f'{int(isenta.sum())} item(ns) de saída interna com CST 40/41 (UF {uf}); '
                                      f'{len(ben)} benefício(s) condicionado(s) e {len(rol)} família(s) do rol conferidos.',
                         'linhas': int(n_univ), 'competencias': sorted(set(x[isenta].competencia))}
    if not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] += 'Saídas isentas dentro do rol e das condições de destinatário conferidas.'
        return c.gravar(ctx, papel)
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] += f'{len(indicios)} indício(s) de isenção fora das condições da norma (UF {uf}).'
    base_l = pd.concat(linhas, ignore_index=True)[['arquivo', 'linha', 'competencia', 'NUM_DOC', 'CHV_NFE', 'NOME', 'CPF',
                                                    'CNPJ', 'IE', 'NCM', 'DESCR', 'CFOP', 'CST_ICMS', 'VL_LIQ',
                                                    'aliq_interna', 'icms_dispensado', 'verificacao', 'categoria', 'regra']]
    return c.gravar(ctx, papel, base_l)
