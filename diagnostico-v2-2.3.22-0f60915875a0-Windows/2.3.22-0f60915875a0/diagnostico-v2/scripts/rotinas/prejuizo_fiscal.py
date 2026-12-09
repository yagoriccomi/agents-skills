# -*- coding: utf-8 -*-
"""Prejuízo fiscal e base negativa: estoque da Parte B e limite de 30% (Lei 9.065/1995, art. 15 e 16).

Por que existe (homologação de 24/11/2026): a análise conferiu só se a compensação passava do limite de 30% (risco) e
não o contrário (compensação abaixo do limite com estoque disponível: IRPJ e CSLL pagos a maior), nem se o estoque da
Parte B continuava de um ano para o outro (estoque que some na ECF seguinte é economia futura perdida).

Recompõe o estoque verificável pela Parte A da ECF (M300 do IRPJ e M350 da CSLL: linha 171 lucro antes da compensação
de períodos anteriores, 173/174 compensação, 175 lucro real/base) e compara com o estoque declarado na Parte B
(M010/M500 das contas de prejuízo e base negativa). Saldo de abertura vindo de ano em que a ECF não é de lucro real fica
fora do estoque verificável e vira alerta próprio (pode ser de lucro real anterior: o analista confere).
Não decide classe nem monetização: o valor de referência do estoque omitido é teto de economia futura.
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c

ROTINA = 'prejuizo_fiscal'
PONTOS = ['IRPJ_PREJUIZO', 'CSLL_PREJUIZO']
FAMILIAS = ['IRPJ_ADICOES_EXCLUSOES', 'ECONOMIA_FUTURA']
PERIODOS = {'A00': (12, 12), 'T01': (3, 3), 'T02': (6, 3), 'T03': (9, 3), 'T04': (12, 3)}   # mês final, meses do período
LUCRO_REAL = {'1', '2', '3', '4'}            # ECF 0010 FORMA_TRIB com apuração pelo lucro real
TOL = 1000.0
ALIQ_TETO = {'I': 0.25, 'C': 0.09}           # teto de economia futura: IRPJ 15% + adicional 10%; CSLL 9% (alíquota geral)
NOME = {'I': 'IRPJ (prejuízo fiscal)', 'C': 'CSLL (base negativa)'}
PERDA = re.compile(r'PREJU|NEGATIV')
SQL_PER = """
WITH b AS (SELECT arquivo, linha, campos[3] AS per FROM ecf_m030)
SELECT x.arquivo, x.linha, x.competencia, x.campos,
       (SELECT per FROM b WHERE b.arquivo = x.arquivo AND b.linha < x.linha ORDER BY b.linha DESC LIMIT 1) AS per
FROM {v} x
"""


def _num(v):
    s = str(v if v is not None else '').strip()
    if not s:
        return 0.0
    try:
        return float(s.replace(',', '.'))
    except ValueError:
        return 0.0


def _campo(campos, i):
    campos = list(campos) if campos is not None else []
    return campos[i] if i < len(campos) else None


def _irpj(base, meses):
    base = max(0.0, base)
    return 0.15 * base + 0.10 * max(0.0, base - 20000.0 * meses)


def _formas(con):
    if not c.tem(con, 'ecf_0010'):
        return {}
    f = c.df(con, "SELECT competencia, CASE WHEN regexp_matches(FORMA_TRIB, '^[1-9]$') THEN FORMA_TRIB "
                  "ELSE OPT_PAES END FORMA_TRIB FROM ecf_0010")    # leiautes sem OPT_PAES deslocam o campo
    return {str(r.competencia)[:4]: str(r.FORMA_TRIB) for r in f.itertuples()}


def _contas_perda(con):
    """{(arquivo, cod_cta_b, tributo)}: contas da Parte B de prejuízo fiscal ou base negativa (M010)."""
    out = set()
    for r in c.df(con, 'SELECT arquivo, campos FROM ecf_m010').itertuples():
        desc = c.sem_acento(_campo(r.campos, 1))
        cod_rfb = str(_campo(r.campos, 3) or '')
        if PERDA.search(desc) or cod_rfb in ('1.000', '1.003'):
            trib = str(_campo(r.campos, 5) or '').strip().upper()
            out.add((r.arquivo, str(_campo(r.campos, 0)), trib))
    return out


def _parte_a(con, view):
    """{(ano, per): {cod: (valor, arquivo, linha)}} das linhas 171, 173, 174 e 175 do período de apuração."""
    d = c.df(con, SQL_PER.format(v=view))
    out = {}
    for r in d.itertuples():
        if r.per not in PERIODOS:
            continue
        cod = str(_campo(r.campos, 0) or '')
        if cod in ('171', '173', '174', '175'):
            out.setdefault((str(r.competencia)[:4], r.per), {})[cod] = (_num(_campo(r.campos, 4)), r.arquivo, int(r.linha))
    return out


def _parte_b(con, contas):
    """{(ano, per, tributo): {'ini': x, 'fim': y, 'contas': {cod: (ini, fim)}}} das contas de perda (D = +, C = −)."""
    d = c.df(con, SQL_PER.format(v='ecf_m500'))
    out = {}
    for r in d.itertuples():
        if r.per not in PERIODOS:
            continue
        cod, trib = str(_campo(r.campos, 0)), str(_campo(r.campos, 1) or '').strip().upper()
        if (r.arquivo, cod, trib) not in contas:
            continue
        sinal = lambda v, ind: _num(v) * (-1 if str(ind or '').strip().upper() == 'C' else 1)  # noqa: E731
        ini, fim = sinal(_campo(r.campos, 2), _campo(r.campos, 3)), sinal(_campo(r.campos, 8), _campo(r.campos, 9))
        g = out.setdefault((str(r.competencia)[:4], r.per, trib), {'ini': 0.0, 'fim': 0.0, 'contas': {}})
        g['ini'] += ini
        g['fim'] += fim
        g['contas'][cod] = (ini, fim)
    return out


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'ecf_m030', 'ecf_m300'):
        papel['motivo'] = 'ECF de lucro real (M030/M300) ausente na base.'
        return c.gravar(ctx, papel)
    formas = _formas(con)
    pa = {'I': _parte_a(con, 'ecf_m300'), 'C': _parte_a(con, 'ecf_m350') if c.tem(con, 'ecf_m350') else {}}
    pb = _parte_b(con, _contas_perda(con)) if c.tem(con, 'ecf_m010', 'ecf_m500') else {}
    periodos = sorted(set(pa['I']) | set(pa['C']), key=lambda k: (k[0], PERIODOS[k[1]][0], k[1]))
    if not periodos:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Nenhum período de apuração pelo lucro real na ECF (sem M300 com linha 175).'
        return c.gravar(ctx, papel)

    linhas, indicios = [], []
    for trib in ('I', 'C'):
        estoque, primeiro, quebras = None, True, []
        ganhos, excessos, acima = [], [], []
        otimo = None
        teve_pb = False          # 2.3.11 (CLIENTE_910 119): depois de existir Parte B, período sem registro declara saldo zero
        for ano, per in periodos:
            a = pa[trib].get((ano, per))
            if not a or '175' not in a:
                continue
            decl = pb.get((ano, per, trib))
            if decl:
                teve_pb = True
            # saldo declarado disponível no período: o inicial, salvo estorno dentro do próprio período (fim + compensação
            # abaixo do inicial; na CLIENTE_910 o M410 zerou 11,1 mi no 1T/2024, que abriu cheio)
            comp_decl = a.get('173', (0.0,))[0] + a.get('174', (0.0,))[0]
            decl_ini = (min(decl['ini'], decl['fim'] + comp_decl) if decl else (0.0 if (pb and teve_pb) else None))
            ref = a['175']
            comp_ = f"{ano}-{PERIODOS[per][0]:02d}"
            if primeiro:
                ant = formas.get(str(int(ano) - 1))
                abertura = decl['ini'] if decl else 0.0
                if ant is not None and ant not in LUCRO_REAL and abs(abertura) > TOL:
                    indicios.append(c.indicio(
                        f'PF-ABERTURA-SEM-ORIGEM-{trib}', 'IRPJ' if trib == 'I' else 'CSLL', [comp_], None,
                        f'{NOME[trib]}: saldo de abertura de {c.brl(abertura)} na Parte B de {ano} ({per}), mas a ECF de '
                        f'{int(ano) - 1} não é de lucro real (forma {ant}). Fica fora do estoque verificável desta rotina. '
                        'Contas: ' + '; '.join(f'{k} {c.brl(v[0])}' for k, v in sorted(decl['contas'].items())
                                               if abs(v[0]) > TOL) + '.',
                        'Conferir se o saldo vem de lucro real anterior (Parte B mantida no presumido); sem essa prova, o '
                        'saldo não sustenta compensação.', 1))
                    estoque = 0.0
                else:
                    estoque = abertura          # sem ECF anterior na base: aceita a abertura declarada
                primeiro = False
            elif decl and decl['ini'] < estoque - TOL:
                quebras.append((ano, per, estoque, decl['ini']))      # Parte B abre abaixo do estoque verificável
            if otimo is None:
                otimo = estoque
            base171 = a.get('171', (ref[0] + a.get('173', (0.0,))[0] + a.get('174', (0.0,))[0], None, None))[0]
            comp = a.get('173', (0.0,))[0] + a.get('174', (0.0,))[0]
            limite = 0.30 * max(0.0, base171)
            inicio = estoque
            if base171 > 0:
                # cenário ótimo: o estoque é consumido em sequência, então a soma dos ganhos nunca passa do estoque
                possivel = min(limite, max(0.0, otimo), base171)
                if possivel - comp > 100:
                    ganho = possivel - comp
                    meses = PERIODOS[per][1]
                    tributo = lambda g: (_irpj(ref[0], meses) - _irpj(ref[0] - g, meses)) if trib == 'I' else 0.09 * g  # noqa: E731
                    valor = tributo(ganho)
                    # 2.3.11 (CLIENTE_910 119: estorno integral da Parte B no 1T/2024 e o valor saiu do saldo refeito): o que se
                    # sustenta hoje é limitado ao saldo DECLARADO na Parte B do período; o resto depende de restabelecê-lo
                    ganho_decl = ganho if decl_ini is None else max(0.0, min(limite, max(0.0, decl_ini), base171) - comp)
                    valor_decl = tributo(ganho_decl) if ganho_decl > 0 else 0.0
                    ganhos.append((f'{ano} {per}', comp_, ganho, valor, comp, limite, otimo, valor_decl, decl_ini))
                otimo -= max(possivel, comp)
                if comp > max(0.0, inicio) + TOL:
                    excessos.append((f'{ano} {per}', comp_, comp - max(0.0, inicio)))
                if comp > limite + TOL:
                    acima.append((f'{ano} {per}', comp_, comp - limite))
            otimo += max(0.0, -ref[0])
            estoque = inicio - comp + max(0.0, -ref[0])
            linhas.append({'arquivo': ref[1], 'linha': ref[2], 'competencia': comp_, 'periodo': f'{ano} {per}',
                           'tributo': NOME[trib], 'base_antes_compensacao': c.r2(base171), 'compensacao': c.r2(comp),
                           'limite_30': c.r2(limite), 'resultado_final_175': c.r2(ref[0]),
                           'estoque_verificavel_inicio': c.r2(inicio), 'estoque_verificavel_fim': c.r2(estoque),
                           'parte_b_inicio': c.r2(decl['ini']) if decl else None,
                           'parte_b_fim': c.r2(decl['fim']) if decl else None})
        if not linhas or estoque is None:
            continue
        ult = [x for x in linhas if x['tributo'] == NOME[trib]]
        if not ult:
            continue
        ult = ult[-1]
        decl_fim = ult['parte_b_fim']
        t = 'IRPJ' if trib == 'I' else 'CSLL'
        if decl_fim is not None and estoque - decl_fim > TOL:
            gap = estoque - decl_fim
            onde = (f' A Parte B abre {quebras[0][0]} ({quebras[0][1]}) com {c.brl(quebras[0][3])}, abaixo do estoque '
                    f'verificável de {c.brl(quebras[0][2])}.') if quebras else ''
            indicios.append(c.indicio(
                f'PF-ESTOQUE-OMITIDO-{trib}', t,
                [ult['competencia']] + [f'{q[0]}-{PERIODOS[q[1]][0]:02d}' for q in quebras[:1]], gap * ALIQ_TETO[trib],
                f'{NOME[trib]}: estoque verificável pela Parte A em {ult["periodo"]} = {c.brl(estoque)}; Parte B declara '
                f'{c.brl(decl_fim)}. Diferença {c.brl(gap)} × {ALIQ_TETO[trib]:.0%} = {c.brl(gap * ALIQ_TETO[trib])} '
                f'(teto de economia futura).{onde}',
                'Conferir no e-Lalur/e-Lacs a origem de cada conta; a economia é futura (depende de lucro e do limite de '
                '30%); a correção é a retificação da ECF desde o ano da quebra.', len(quebras) or 1))
        elif decl_fim is not None and decl_fim - estoque > TOL:
            exc = decl_fim - estoque
            indicios.append(c.indicio(
                f'PF-ESTOQUE-SEM-ORIGEM-{trib}', t, [ult['competencia']], exc * ALIQ_TETO[trib],
                f'{NOME[trib]}: Parte B declara {c.brl(decl_fim)} em {ult["periodo"]}, acima do estoque verificável '
                f'pela Parte A ({c.brl(estoque)}): {c.brl(exc)} sem origem nas ECF da base.',
                'Conferir a origem (ECF anteriores, incorporação, decisão); saldo sem origem não sustenta compensação.', 1))
        if ganhos:
            sust = sum(g[7] for g in ganhos)
            cond = sum(g[3] for g in ganhos) - sust
            sem_saldo = [g[0] for g in ganhos if g[8] is not None and g[7] < g[3] - 0.01]
            indicios.append(c.indicio(
                f'PF-COMPENSACAO-ABAIXO-{trib}', t, [g[1] for g in ganhos], sust,
                f'{NOME[trib]}: compensação abaixo do possível (menor entre 30% da linha 171 e o estoque verificável, '
                'consumido em sequência). ' + '; '.join(
                    f'{p}: compensou {c.brl(cp)}, limite {c.brl(lm)}, estoque {c.brl(es)}, Parte B declarada '
                    f'{c.brl(di) if di is not None else "não informada"}, a mais {c.brl(g)}, tributo apurado a maior '
                    f'{c.brl(v)} (sustentado pela Parte B declarada: {c.brl(vd)})'
                    for p, _, g, v, cp, lm, es, vd, di in ganhos) +
                f'. Sustentado pela Parte B declarada: {c.brl(sust)}.' +
                (f' Condicional ao restabelecimento da Parte B (estorno ou saldo ausente em {", ".join(sem_saldo)}): '
                 f'{c.brl(cond)} — não é valor disponível; exige provar a origem do prejuízo e retificar a ECF.'
                 if cond > 0.01 else ''),
                'Conferir o estoque no início de cada período (Parte B), a base antes da compensação (linha 171) e o '
                'DARF: se o tributo foi pago a maior, a recuperação é pela retificação da ECF (saldo negativo) dentro do '
                'prazo de 5 anos; se o DARF já foi calculado com a compensação, não há indébito e o efeito é corrigir a '
                'ECF e a DCTF para a diferença não virar cobrança.',
                len(ganhos)))
        if excessos:
            indicios.append(c.indicio(
                f'PF-COMPENSACAO-SEM-ESTOQUE-{trib}', t, [e[1] for e in excessos],
                sum(e[2] for e in excessos) * ALIQ_TETO[trib],
                f'{NOME[trib]}: compensação acima do estoque verificável no início do período: ' +
                '; '.join(f'{p} {c.brl(x)}' for p, _, x in excessos) + '.',
                'Conferir a origem do estoque usado; sem origem, a compensação é glosável.', len(excessos)))
        if acima:
            indicios.append(c.indicio(
                f'PF-COMPENSACAO-ACIMA-LIMITE-{trib}', t, [e[1] for e in acima], sum(e[2] for e in acima) * ALIQ_TETO[trib],
                f'{NOME[trib]}: compensação acima do limite de 30%: ' + '; '.join(f'{p} {c.brl(x)}' for p, _, x in acima) + '.',
                'Conferir exceções legais (atividade rural, decisão judicial); sem exceção, é glosável.', len(acima)))

    t = pd.DataFrame(linhas)
    papel['fontes'] = c.fontes_de(ctx, [('ecf_m300', ['M300']), ('ecf_m350', ['M350']), ('ecf_m010', ['M010']),
                                        ('ecf_m500', ['M500']), ('ecf_0010', ['0010'])])
    papel['universo'] = {'descricao': 'Períodos de apuração pelo lucro real da ECF (IRPJ e CSLL): Parte A × Parte B.',
                         'linhas': c.universo_add(papel, t, 'ecf_parte_a'), 'competencias': list(t.competencia) if len(t) else []}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) de estoque ou limite de compensação.' if indicios else
                       'Estoque da Parte B coerente com a Parte A e compensação no limite possível.')
    return c.gravar(ctx, papel, t if indicios else None)
