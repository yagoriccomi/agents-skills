"""Exclusão do ISS da base do PIS e da COFINS (Tema 118/STF) — avaliação obrigatória, por competência.

Uso:  python iss_base.py "<pasta do cliente>" [--saida arquivo.json]

Lê a última escrituração válida de cada competência (EFD-Contribuições, `1. Documentos\\ReceitaBX`), os A100 de saída e TODOS os
A170 de cada nota. Calcula PIS e COFINS separados, pelas alíquotas efetivas de cada item, sobre o ISS que integrou a base
tributada. Grava `2. Diagnóstico\\_Análise das consultas\\iss_avaliacao.json`, com um resultado rastreável por competência:

  APURADO                  valor calculado com `VL_ISS` informado (nota de CST único) — entra no total confirmado;
  SEM_EFEITO_JUSTIFICADO   sem efeito, com a razão (ex.: receita só em alíquota zero, ISS já excluído da base);
  INAPLICAVEL_FUNDAMENTADO sem receita de serviços na competência, com a razão;
  PENDENTE                 falta dado (ISS vazio, nota mista rateada, ISS fora da nota): valor só como cenário, fora do total.

Regras: `VL_ISS` informado vale; nota com CST mistos recebe ISS por rateio proporcional ao valor líquido dos itens e o valor é
ESTIMADO; campo vazio gera pendência com estimativa (alíquota implícita do mesmo tomador em outras competências, ou DRE 082);
a DRE 082 (conta "(-) ISS S/FATURAMENTO") é só conferência. O efeito adicional à tese da própria base (O1/024) é
ISS × alíquota × (1 − alíquota), somente na interseção comprovada. O cálculo preliminar supõe coincidência integral.
Para fechar os recortes, aplicar intersecao_024 nas linhas efetivamente comuns e manter o efeito integral nas demais.
"""
from __future__ import annotations
import argparse
import collections
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

ALIQ_TETO_ISS = 5.0          # LC 116/2003, art. 8º, II
CST_TRIBUTADOS = ('01', '02')
COD_SIT_NAO_VALIDOS = ('02', '03', '04', '05')
LIMITE_VAZIO = 0.05          # acima de 5% da base tributada sem ISS na nota, o período fica PENDENTE
ARQ_EFD = re.compile(r'PISCOFINS_(\d{6})\d{2}_.*_(Original|Retificadora)_(\d{14})', re.I)
SUBPASTA = Path('2. Diagnóstico') / '_Análise das consultas'
NOME_AVALIACAO = 'iss_avaliacao.json'


def num(s):
    try:
        return float(str(s).replace('.', '').replace(',', '.')) if (',' in str(s) and '.' in str(s)) else float(str(s).replace(',', '.') or 0)
    except ValueError:
        return 0.0


def efd_validas(raiz):
    """Última transmissão de cada competência (retificadora vence a original; vale o carimbo de data e hora do nome)."""
    base = Path(raiz) / '1. Documentos' / 'ReceitaBX'
    por = {}
    for p in base.rglob('*.txt'):
        m = ARQ_EFD.search(p.name)
        if m and (m.group(1) not in por or m.group(3) > por[m.group(1)][0]):
            por[m.group(1)] = (m.group(3), p)
    return {k: v[1] for k, v in sorted(por.items())}


def impressao_digital(arquivos):
    itens = sorted((k, p.name, p.stat().st_size) for k, p in arquivos.items())
    return hashlib.sha256(json.dumps(itens).encode()).hexdigest()


def trimestre(comp):
    ano, mes = int(comp[:4]), int(comp[4:])
    return f'{ano}-T{(mes - 1) // 3 + 1}'



def intersecao_024(iss, aliquotas, base_integral, vinculo):
    """Efeito do ISS por item após prova da origem A100/A170 e do recorte comercial.

    vinculo é a chave conciliada da 024, False se fora do recorte ou None se inconclusivo.
    Base reduzida não prova o motivo da redução. Segregar até obter a composição.
    """
    from decimal import Decimal
    if vinculo is None or base_integral is not True:
        return None
    if not vinculo and vinculo is not False:
        raise ValueError('Vínculo com a 024 inconclusivo.')
    if len(aliquotas) != 2:
        raise ValueError('Informar PIS e Cofins do item.')
    taxas = [Decimal(str(v)) / 100 for v in aliquotas]
    valor = Decimal(str(iss))
    if valor < 0 or min(taxas) < 0 or not 0 < sum(taxas) < 1:
        raise ValueError('ISS ou alíquotas do item inválidos.')
    bruto = valor * sum(taxas)
    comum = bruto * sum(taxas) if vinculo else Decimal(0)
    return bruto, comum, bruto - comum


def ler_efd(caminho):
    """Devolve a lista de notas de saída: {cod, nome, iss, iss_vazio, itens:[{valor, cst, aliq_pis, aliq_cof, bc_cof}], nfse}."""
    nomes, notas, atual = {}, [], None
    with open(caminho, encoding='latin-1') as f:
        for linha in f:
            p = linha.rstrip('\n').split('|')
            if len(p) < 3:
                continue
            reg = p[1]
            if reg == '0150' and len(p) > 3:
                nomes[p[2]] = p[3]
            elif reg == 'A100':
                atual = None
                if len(p) > 12 and p[2] == '1' and p[5] not in COD_SIT_NAO_VALIDOS:
                    vazio_campo = len(p) <= 21 or p[21].strip() == ''
                    atual = {'cod': p[4], 'iss': 0.0 if vazio_campo else num(p[21]), 'iss_vazio': vazio_campo or num(p[21]) == 0.0,
                             'nfse': bool(len(p) > 9 and p[9].strip()), 'itens': []}
                    notas.append(atual)
            elif reg == 'A170' and atual is not None and len(p) > 15:
                atual['itens'].append({'valor': num(p[5]) - num(p[6]), 'cst': p[9], 'aliq_pis': num(p[11]), 'aliq_cof': num(p[15]),
                                       'bc_cof': num(p[14]), 'cst_cof': p[13]})
    for n in notas:
        n['nome'] = nomes.get(n['cod'], n['cod'])
    return notas


def menciona_iss(texto):
    return bool(re.search(r'\bISS(QN)?\b', str(texto or '').upper()))


AJUSTES_DE_REDUCAO = {'M215': ('pis', 'base'), 'M615': ('cofins', 'base'), 'M220': ('pis', 'contribuicao'), 'M620': ('cofins', 'contribuicao')}


def reducoes_base(caminho):
    """Ajustes de REDUÇÃO feitos na apuração: da base (M215 = PIS, M615 = COFINS) e da contribuição (M220, M620).
    Devolve [{tributo, natureza: base|contribuicao, registro, codigo, valor, descricao}].

    A empresa pode excluir o ISS aqui, e não no item da nota (18/11/2026): ora reduz a base, ora reduz a contribuição.
    Sem ler estes registros, o ISS que ela já excluiu aparece como crédito a recuperar."""
    saida = []
    with open(caminho, encoding='latin-1') as f:
        for linha in f:
            p = linha.rstrip('\n').split('|')
            if len(p) > 6 and p[1] in AJUSTES_DE_REDUCAO and p[2] == '0':     # |REG|IND_AJ|VL_AJ|COD_AJ|NUM_DOC|DESCR_AJ|DT_REF|
                tributo, natureza = AJUSTES_DE_REDUCAO[p[1]]
                saida.append({'tributo': tributo, 'natureza': natureza, 'registro': p[1], 'codigo': p[4], 'valor': num(p[3]),
                              'descricao': p[6].strip()})
    return saida


def ler_dre(raiz):
    """ISS despesa por trimestre na DRE (consulta 082, aba Base, conta com 'ISS' e 'FATURAMENTO')."""
    import openpyxl
    achados = sorted((Path(raiz) / '2. Diagnóstico').glob('082 - *.xlsx'))
    if not achados:
        return None, None
    wb = openpyxl.load_workbook(achados[0], read_only=True, data_only=True)
    try:
        ws = wb['Base'] if 'Base' in wb.sheetnames else wb.worksheets[0]
        it = ws.iter_rows(values_only=True)
        cab = [str(c) for c in next(it)]
        ix = {c: i for i, c in enumerate(cab)}
        col_d, col_s = ix.get('Data Final'), ix.get('Vlr Saldo Final')
        col_n = next((i for c, i in ix.items() if c.startswith('Descrição Conta')), None)
        col_c = ix.get('Conta')
        if None in (col_d, col_s, col_n):
            return None, None
        por, rec = collections.defaultdict(float), collections.defaultdict(float)
        for r in it:
            nome = str(r[col_n] or '')
            if col_c is not None and str(r[col_c] or '').startswith('311') and r[col_d] is not None:
                rec[f'{r[col_d].year}-T{(r[col_d].month - 1) // 3 + 1}'] += float(r[col_s] or 0)
            if re.search(r'\bISS(QN)?\b', nome, re.I) and re.search(r'FATUR|RECEITA|SERVI', nome, re.I) and r[col_d] is not None:
                d = r[col_d]
                por[f'{d.year}-T{(d.month - 1) // 3 + 1}'] += float(r[col_s] or 0)
        return dict(por), dict(rec)
    finally:
        wb.close()


def total_consulta_011(raiz):
    import openpyxl
    achados = sorted((Path(raiz) / '2. Diagnóstico').glob('011 - *.xlsx'))
    if not achados:
        return None
    wb = openpyxl.load_workbook(achados[0], read_only=True, data_only=True)
    try:
        if 'Base' not in wb.sheetnames:      # consulta bruta, sem a aba Base: fica sem a conciliação com a 011, mas a avaliação segue
            return None
        it = wb['Base'].iter_rows(values_only=True)
        cab = [str(c) for c in next(it, ())]
        ix = {c: i for i, c in enumerate(cab)}
        if not {'CST Cofins', 'Registros', 'Vlr Item'} <= set(ix):
            return None
        por = collections.defaultdict(float)
        for r in it:
            if str(r[ix['CST Cofins']]) == '01':
                por[str(r[ix['Registros']])[:4]] += float(r[ix['Vlr Item']] or 0)
        return {k: round(v, 2) for k, v in por.items()}
    finally:
        wb.close()


def avaliar(raiz):
    raiz = Path(raiz)
    arquivos = efd_validas(raiz)
    dre, dre_receita = ler_dre(raiz)
    consulta011 = total_consulta_011(raiz)
    periodos, taxa_tomador = {}, collections.defaultdict(list)
    indicios = []
    todas = {}
    for comp, arq in arquivos.items():
        todas[comp] = ler_efd(arq)
        for n in todas[comp]:
            tot = sum(i['valor'] for i in n['itens'])
            if n['iss'] > 0 and tot > 0:
                taxa_tomador[n['nome']].append(round(100 * n['iss'] / tot, 2))
    taxa_media = {k: sorted(v)[len(v) // 2] for k, v in taxa_tomador.items()}
    # Ajustes de redução da base (M215/M615) e da contribuição (M220/M620). É exclusão do ISS o ajuste cuja descrição o diz,
    # ou o de mesmo registro e código que a própria empresa descreve como ISS em outro mês (a descrição costuma vir vazia em parte dos meses).
    reducoes = {comp: reducoes_base(arq) for comp, arq in arquivos.items()}
    codigos_iss = {(r['registro'], r['codigo']) for lista in reducoes.values() for r in lista if menciona_iss(r['descricao'])}
    soma_base_a100_cst01 = 0.0
    for comp, notas in todas.items():
        a = dict(notas=len(notas), base_servicos=0.0, base_tributada=0.0, iss_informado=0.0, iss_dre_trimestre=None,
                 efeito_pis=0.0, efeito_cofins=0.0, efeito_adicional_o1=0.0, estimado_pis=0.0, estimado_cofins=0.0,
                 notas_mistas=0, notas_iss_vazio=0, base_iss_vazio=0.0, previa_vazio_pis=0.0, previa_vazio_cofins=0.0,
                 ja_excluido=0.0, teto_pis=0.0, teto_cofins=0.0, iss_trib=0.0, iss_zero=0.0, adic_pis=0.0, adic_cof=0.0)
        for n in notas:
            if n['nfse']:
                indicios.append('NFS-e (chave) em A100 de saída')
            itens = n['itens']
            tot = sum(i['valor'] for i in itens)
            if tot <= 0:
                continue
            csts = {(i['cst'], round(i['aliq_pis'], 4), round(i['aliq_cof'], 4)) for i in itens}
            misto = len(csts) > 1
            a['base_servicos'] += tot
            trib = [i for i in itens if i['cst'] in CST_TRIBUTADOS and (i['aliq_pis'] > 0 or i['aliq_cof'] > 0)]
            base_trib = sum(i['valor'] for i in trib)
            a['base_tributada'] += base_trib
            soma_base_a100_cst01 += sum(i['valor'] for i in itens if i['cst'] == '01')
            for i in trib:  # teto: ISS à alíquota máxima da LC 116 sobre toda a base tributada
                a['teto_pis'] += i['valor'] * ALIQ_TETO_ISS / 100 * i['aliq_pis'] / 100
                a['teto_cofins'] += i['valor'] * ALIQ_TETO_ISS / 100 * i['aliq_cof'] / 100
            if n['iss'] > 0:
                a['iss_informado'] += n['iss']
                a['iss_trib'] += n['iss'] * base_trib / tot
                a['iss_zero'] += n['iss'] * (tot - base_trib) / tot
                if misto:
                    a['notas_mistas'] += 1
                for i in trib:
                    iss_item = n['iss'] * i['valor'] / tot
                    if (i['valor'] - i['bc_cof']) >= 0.9 * iss_item and i['bc_cof'] > 0:
                        a['ja_excluido'] += iss_item          # a base já vem sem o ISS
                        continue
                    pis, cof = iss_item * i['aliq_pis'] / 100, iss_item * i['aliq_cof'] / 100
                    if misto:
                        a['estimado_pis'] += pis
                        a['estimado_cofins'] += cof
                    else:
                        a['efeito_pis'] += pis
                        a['efeito_cofins'] += cof
                    a['efeito_adicional_o1'] += (pis + cof) * (1 - (i['aliq_pis'] + i['aliq_cof']) / 100)
                    a['adic_pis'] += pis * (1 - (i['aliq_pis'] + i['aliq_cof']) / 100)
                    a['adic_cof'] += cof * (1 - (i['aliq_pis'] + i['aliq_cof']) / 100)
            elif base_trib > 0:
                a['notas_iss_vazio'] += 1
                a['base_iss_vazio'] += base_trib
                taxa = taxa_media.get(n['nome'])
                if taxa is not None:
                    for i in trib:
                        iss_item = i['valor'] * taxa / 100
                        a['previa_vazio_pis'] += iss_item * i['aliq_pis'] / 100
                        a['previa_vazio_cofins'] += iss_item * i['aliq_cof'] / 100
        zero = lambda: {'pis': 0.0, 'cofins': 0.0}
        red = {'base': zero(), 'contribuicao': zero()}
        red_outras = zero()
        for r in reducoes[comp]:
            if menciona_iss(r['descricao']) or (r['registro'], r['codigo']) in codigos_iss:
                red[r['natureza']][r['tributo']] += r['valor']
            elif r['natureza'] == 'base':
                red_outras[r['tributo']] += r['valor']
        a['reducao_iss_pis'], a['reducao_iss_cofins'] = red['base']['pis'], red['base']['cofins']
        a['reducao_contrib_iss_pis'], a['reducao_contrib_iss_cofins'] = red['contribuicao']['pis'], red['contribuicao']['cofins']
        a['outras_reducoes'] = max(red_outras['pis'], red_outras['cofins'])
        a['excluido_por_ajuste'], a['ajuste_a_confirmar'] = 0.0, False
        dentro = a['iss_trib'] - a['ja_excluido']          # ISS que, pelos itens das notas, ainda está na base
        if dentro > 0.005:
            cobertura = {}
            for t, chaves in (('pis', ('efeito_pis', 'estimado_pis', 'adic_pis')), ('cofins', ('efeito_cofins', 'estimado_cofins', 'adic_cof'))):
                f = min(1.0, red['base'][t] / dentro)                         # 1º: redução da base, em valor de base
                resto = (a[chaves[0]] + a[chaves[1]]) * (1 - f)               # 2º: redução da contribuição, em valor de contribuição
                g = min(1.0, red['contribuicao'][t] / resto) if resto > 0.005 else 0.0
                total = 1 - (1 - f) * (1 - g)
                total = 1.0 if total >= 0.99 else total                       # tolerância de arredondamento
                for k in chaves:
                    a[k] *= 1 - total
                cobertura[t] = total
            a['efeito_adicional_o1'] = a['adic_pis'] + a['adic_cof']
            a['excluido_por_ajuste'] = dentro * min(cobertura.values())
            # Redução da base sem descrição nem padrão, de valor compatível com o ISS: pode ser a exclusão. Confirmar antes de valorar.
            a['ajuste_a_confirmar'] = min(cobertura.values()) < 1.0 and 0.5 * dentro <= a['outras_reducoes'] <= 1.5 * dentro
        a['iss_dre_trimestre'] = (dre or {}).get(trimestre(comp))
        periodos[comp] = a
    resultados = []
    for comp, a in periodos.items():
        r = dict(competencia=f'{comp[:4]}-{comp[4:]}', notas=a['notas'], base_servicos=round(a['base_servicos'], 2), iss_em_base_tributada=round(a['iss_trib'], 2), iss_em_receita_sem_contribuicao=round(a['iss_zero'], 2),
                 base_tributada=round(a['base_tributada'], 2), iss_informado=round(a['iss_informado'], 2),
                 iss_dre_trimestre=a['iss_dre_trimestre'], notas_mistas=a['notas_mistas'], notas_iss_vazio=a['notas_iss_vazio'],
                 base_sem_iss_na_nota=round(a['base_iss_vazio'], 2), ja_excluido=round(a['ja_excluido'], 2),
                 efeito_pis=round(a['efeito_pis'], 2), efeito_cofins=round(a['efeito_cofins'], 2),
                 efeito_total=round(a['efeito_pis'] + a['efeito_cofins'], 2),
                 efeito_adicional_o1=round(a['efeito_adicional_o1'], 2), efeito_adicional_o1_pis=round(a['adic_pis'], 2),
                 efeito_adicional_o1_cofins=round(a['adic_cof'], 2),
                 estimado_rateio_pis=round(a['estimado_pis'], 2), estimado_rateio_cofins=round(a['estimado_cofins'], 2),
                 previa_iss_vazio_pis=round(a['previa_vazio_pis'], 2), previa_iss_vazio_cofins=round(a['previa_vazio_cofins'], 2),
                 teto_pis=round(a['teto_pis'], 2), teto_cofins=round(a['teto_cofins'], 2),
                 reducao_base_iss_pis=round(a['reducao_iss_pis'], 2), reducao_base_iss_cofins=round(a['reducao_iss_cofins'], 2),
                 reducao_contribuicao_iss_pis=round(a['reducao_contrib_iss_pis'], 2),
                 reducao_contribuicao_iss_cofins=round(a['reducao_contrib_iss_cofins'], 2),
                 outras_reducoes_base=round(a['outras_reducoes'], 2), excluido_por_ajuste_de_base=round(a['excluido_por_ajuste'], 2))
        if a['notas'] == 0 or a['base_servicos'] == 0:
            r.update(resultado='INAPLICAVEL_FUNDAMENTADO', justificativa='Sem nota de serviço de saída (A100) na competência.')
        elif a['base_tributada'] == 0:
            r.update(resultado='SEM_EFEITO_JUSTIFICADO',
                     justificativa='Toda a receita de serviços da competência está sem PIS/COFINS (alíquota zero ou não tributada): não há contribuição sobre o ISS.')
        elif a['iss_informado'] == 0:
            r.update(resultado='PENDENTE', dado_faltante='ISS próprio não informado nas notas (VL_ISS vazio): guias/NFS-e do ISS e alíquota do município por tomador.')
        elif a['base_iss_vazio'] > LIMITE_VAZIO * a['base_tributada']:
            r.update(resultado='PENDENTE', dado_faltante=f"VL_ISS vazio em {a['notas_iss_vazio']} nota(s), {a['base_iss_vazio']:.2f} de base tributada: "
                                                         'conferir NFS-e/guia do ISS; valor informado fica como piso.')
        elif a['excluido_por_ajuste'] > 0 and a['efeito_pis'] + a['efeito_cofins'] + a['estimado_pis'] + a['estimado_cofins'] < 0.005:
            r.update(resultado='SEM_EFEITO_JUSTIFICADO',
                     justificativa='O ISS foi excluído na própria apuração, por ajuste de redução da base (M215/M615) ou da contribuição '
                                   '(M220/M620): não há crédito novo.')
        elif a['ajuste_a_confirmar']:
            r.update(resultado='PENDENTE', dado_faltante=f"Há ajuste de redução da base (M215/M615) de {a['outras_reducoes']:.2f}, valor compatível com o ISS "
                                                         'e sem descrição que o identifique: confirmar se é a exclusão do ISS antes de valorar.')
        elif a['notas_mistas']:
            r.update(resultado='PENDENTE', dado_faltante='Nota com CST misto: ISS rateado pelo valor dos itens (estimado); confirmar o ISS por parcela na NFS-e.')
        elif a['efeito_pis'] + a['efeito_cofins'] == 0:
            r.update(resultado='SEM_EFEITO_JUSTIFICADO', justificativa='A base de cálculo escriturada já vem sem o ISS (exclusão feita pela empresa).')
        else:
            r.update(resultado='APURADO')
        resultados.append(r)
    sup = [x for x in resultados if x['resultado'] == 'APURADO']
    pend = [x for x in resultados if x['resultado'] == 'PENDENTE']
    soma = lambda lst, k: round(sum(x[k] for x in lst), 2)
    det_servico = bool(arquivos) and any(x['notas'] for x in resultados)
    if det_servico:
        indicios.append('A100 de saída (serviços) na EFD-Contribuições')
    if dre and any(abs(v) > 0 for v in dre.values()):
        indicios.append('Conta de ISS sobre faturamento na DRE (082)')
    piso = soma(resultados, 'efeito_pis') + soma(resultados, 'efeito_cofins')
    previa = piso + soma(resultados, 'estimado_rateio_pis') + soma(resultados, 'estimado_rateio_cofins') \
        + soma(resultados, 'previa_iss_vazio_pis') + soma(resultados, 'previa_iss_vazio_cofins')
    teto = soma(resultados, 'teto_pis') + soma(resultados, 'teto_cofins')
    conc = {'parser_a100_cst01_valor_itens': round(soma_base_a100_cst01, 2), 'consulta_011_cst01_por_registro': consulta011,
            'explicacao': 'O parser deve igualar a linha A100 da consulta 011; a diferença para o total da 011/024 são F550 e F100 (sem nota, logo sem ISS por nota).'}
    iss_dre_total = round(sum((dre or {}).values()), 2) if dre else None
    iss_nota_total = round(sum(x['iss_informado'] for x in resultados), 2)
    ano_dre = collections.defaultdict(float)
    for t, v in (dre or {}).items():
        ano_dre[t[:4]] += v
    ano_nota = collections.defaultdict(float)
    for x in resultados:
        ano_nota[x['competencia'][:4]] += x['iss_informado']
    ano_trib, ano_zero = collections.defaultdict(float), collections.defaultdict(float)
    for x in resultados:
        ano_trib[x['competencia'][:4]] += x['iss_em_base_tributada']
        ano_zero[x['competencia'][:4]] += x['iss_em_receita_sem_contribuicao']
    conc['iss_nota_x_dre_por_ano'] = {a: {'notas_total': round(ano_nota.get(a, 0), 2), 'notas_em_base_tributada': round(ano_trib.get(a, 0), 2),
                                           'notas_em_receita_sem_contribuicao': round(ano_zero.get(a, 0), 2), 'dre_082': round(ano_dre.get(a, 0), 2)}
                                      for a in sorted(set(ano_nota) | set(ano_dre))}
    ano_rec = collections.defaultdict(float)
    for tq, v in (dre_receita or {}).items():
        ano_rec[tq[:4]] += v
    conc['dre_aliquota_efetiva_iss_sobre_receita_por_ano'] = {a: round(100 * ano_dre[a] / ano_rec[a], 2) for a in sorted(ano_dre) if ano_rec.get(a)}
    conc['leitura_iss_dre'] = ('A DRE (082) acumula o ISS a uma alíquota efetiva única sobre a receita bruta (ver dre_aliquota_efetiva_iss_sobre_receita_por_ano); '
                               'quando ela é redonda (ex.: 2,00%), é provisão pela alíquota mínima e não prova o ISS das notas. Use a DRE só como ordem de grandeza.')
    ref = [x for x in resultados if x['resultado'] in ('APURADO', 'SEM_EFEITO_JUSTIFICADO', 'INAPLICAVEL_FUNDAMENTADO', 'PENDENTE')]
    return {'versao': 1, 'gerado_em': datetime.now().isoformat(timespec='seconds'), 'cliente': raiz.name,
            'entradas_hash': impressao_digital(arquivos), 'competencias_efd': list(arquivos),
            'receita_servicos': {'detectada': bool(indicios), 'indicios': sorted(set(indicios))},
            'periodos': resultados,
            'totais': {'apurado_pis': soma(sup, 'efeito_pis'), 'apurado_cofins': soma(sup, 'efeito_cofins'),
                       'apurado_total': round(soma(sup, 'efeito_pis') + soma(sup, 'efeito_cofins'), 2),
                       'adicional_ao_o1_apurado': soma(sup, 'efeito_adicional_o1'),
                       'pendente_informado_pis': soma(pend, 'efeito_pis'), 'pendente_informado_cofins': soma(pend, 'efeito_cofins'),
                       'periodos_apurados': len(sup), 'periodos_pendentes': len(pend), 'periodos': len(ref)},
            'cenarios': {'piso_iss_informado': round(piso, 2), 'previa': round(previa, 2), 'teto_aliquota_maxima_5pct': round(teto, 2),
                         'observacao': 'Cenários ficam fora do total confirmado do lote até a modulação do Tema 118 e a conferência do ISS.'},
            'conciliacao': conc, 'iss_nota_total': iss_nota_total, 'iss_dre_total': iss_dre_total,
            'aliquota_implicita_por_tomador': taxa_media}


def caminho_avaliacao(raiz):
    return Path(raiz) / SUBPASTA / NOME_AVALIACAO


def gravar(raiz, saida=None):
    dados = avaliar(raiz)
    destino = Path(saida) if saida else caminho_avaliacao(raiz)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
    return dados, destino


def linha_resumo(dados):
    t, c = dados['totais'], dados['cenarios']
    return (f"ISS (Tema 118/STF): {t['periodos_apurados']} de {t['periodos']} competências apuradas "
            f"(apurado pelas notas R$ {t['apurado_total']:.2f}; {t['periodos_pendentes']} pendentes); cenários: piso R$ {c['piso_iss_informado']:.2f}, "
            f"prévia R$ {c['previa']:.2f}, teto R$ {c['teto_aliquota_maxima_5pct']:.2f}, fora do total confirmado do lote.")


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError as erro:
        # D4 (F0): erro recuperável. Saída sem reconfigure (pythonw, objeto substituto): segue na codificação
        # que houver, com aviso; a avaliação gravada em JSON não depende do console.
        print(f'[AVISO] saída sem UTF-8 ({erro})', file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pasta')
    ap.add_argument('--saida', default='')
    a = ap.parse_args()
    d, destino = gravar(a.pasta, a.saida or None)
    print(linha_resumo(d))
    print(f'Gravado: {destino}')
