# -*- coding: utf-8 -*-
"""IT10 · Imobilizado da ECD × crédito sobre bens (F120/F130), CIAP (G125) e NF de entrada.

Contas: analíticas de natureza 01 cujo nome (ou o de uma conta superior) indica imobilizado, veículo, máquina,
equipamento, móveis, instalações, edificações etc. (sem acento), excluídas depreciação/amortização/exaustão.
1. Aquisições = partidas a débito nessas contas (sem encerramento). Cada uma é procurada em F130 (valor de aquisição
   e mês), F120 (existência de crédito sobre depreciação no período), G125 (CIAP, valor e data) e NF de entrada
   (C100 IND_OPER 0, mesmo valor ± JANELA dias).
2. Saldo inicial dessas contas sem nenhum F120/F130 na EFD-Contribuições.
3. Alerta de veículo de passeio (bem possivelmente alheio à atividade): nome da conta ou histórico.
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c

ROTINA = 'imobilizado'
PONTOS = ['F120_F130', 'ATIVO_ENTRADA', 'CIAP_NOTAS', 'CIAP_MOVIMENTO', '011_ATIVO']
FAMILIAS = ['CRED_PISCOFINS_NC', 'CRED_ICMS']
NOME_IMOB = re.compile(r'IMOBILIZ|VEIC|MAQUIN|EQUIPAMENT|MOVEIS|UTENSIL|INSTALAC|EDIFIC|BENFEITOR|COMPUTADOR|INFORMATIC|'
                       r'FERRAMENT|CAMINH|TRATOR|REBOQUE|SEMI-?REBOQUE|CONSTRUC|IMOVE|TERRENO|EMBARCAC|AERONAVE')
NOME_FORA = re.compile(r'DEPREC|AMORTIZ|EXAUST|\(-\)|INTANGIV|SOFTWARE|MARCA|CONSORCIO|ADIANTAMENTO|EM ANDAMENTO')
PASSEIO = re.compile(r'AUTOMOV|PASSEIO|CARRO\b|\bSEDAN|\bHATCH|\bSUV\b|CAMIONETA|UTILITARIO')
# homologação 24/11 (caso de referência): Jeep Compass e Volvo XC60 no CIAP não casavam com PASSEIO; modelo comum de automóvel
# ou NCM 8703 (automóvel de passageiros) identificam o bem; veículo de carga fica fora
PASSEIO_MODELO = re.compile(r'\bJEEP\b|COMPASS|RENEGADE|COMMANDER|\bXC ?(40|60|90)\b|COROLLA|\bCIVIC\b|\bHR-?V\b|\bCR-?V\b|'
                            r'TIGUAN|T-?CROSS|NIVUS|\bPOLO\b|VIRTUS|JETTA|\bONIX\b|TRACKER|CRUZE|EQUINOX|KICKS|SENTRA|'
                            r'\bHB20|CRETA|TUCSON|\bAUDI\b|\bBMW\b|PORSCHE|LAND ROVER|RANGE ROVER|EVOQUE|\bSW4\b|\bRAV ?4\b|'
                            r'PAJERO|OUTLANDER')
CARGA = re.compile(r'CAMINH|CARRETA|REBOQUE|CARROCERIA|TRATOR|CHASSI|\bBAU\b|FURGAO|ONIBUS')
JANELA = 30
MINIMO = 1000.0


def passeio_ciap(con):
    """{COD_IND_BEM: (descrição, critério)} dos bens do CIAP com cara de veículo de passeio (0300; NCM 8703 pela G140/0200)."""
    out = {}
    if c.tem(con, 'efd_icms_0300'):
        for r in c.df(con, 'SELECT DISTINCT COD_IND_BEM, DESCR_ITEM FROM efd_icms_0300').itertuples():
            d = c.sem_acento(r.DESCR_ITEM)
            if not CARGA.search(d) and (PASSEIO.search(d) or PASSEIO_MODELO.search(d)):
                out[str(r.COD_IND_BEM)] = (r.DESCR_ITEM, 'descrição do bem (0300)')
    if c.tem(con, 'efd_icms_g125', 'efd_icms_g130', 'efd_icms_g140', 'efd_icms_0200'):
        q = '''SELECT DISTINCT g.COD_IND_BEM, z.campos[2] descr, z.campos[7] ncm FROM efd_icms_g125 g
               JOIN efd_icms_g130 h ON h.arquivo = g.arquivo AND h.pai_linha = g.linha
               JOIN efd_icms_g140 p ON p.arquivo = h.arquivo AND p.pai_linha = h.linha
               JOIN efd_icms_0200 z ON z.arquivo = p.arquivo AND z.campos[1] = p.campos[2]'''
        for r in c.df(con, q).itertuples():
            if str(r.ncm or '').startswith('8703'):
                out[str(r.COD_IND_BEM)] = (r.descr, 'NCM 8703 do item (0200)')
    return out


def ciap_de_passeio(con, passeio):
    """Parcelas de CIAP apropriadas para bens de passeio: G125 por mês × fator do G110 do mês."""
    if not passeio or not c.tem(con, 'efd_icms_g125'):
        return None, None
    g = c.df(con, 'SELECT arquivo, linha, competencia, COD_IND_BEM, NUM_PARC, VL_PARC_PASS FROM efd_icms_g125 '
                  'WHERE coalesce(VL_PARC_PASS, 0) > 0')
    g = g[g.COD_IND_BEM.astype(str).isin(passeio)]
    if g.empty:
        return None, None
    fat = {}
    if c.tem(con, 'efd_icms_g110'):
        for comp, ap, som in con.execute('SELECT competencia, ICMS_APROP, SOM_PARC FROM efd_icms_g110').fetchall():
            fat[comp] = min(1.0, float(ap or 0) / float(som)) if som else 1.0
    g = g.assign(fator=g.competencia.map(fat).fillna(1.0), descricao=g.COD_IND_BEM.astype(str).map(lambda k: passeio[k][0]),
                 criterio=g.COD_IND_BEM.astype(str).map(lambda k: passeio[k][1]))
    g['valor'] = (g.VL_PARC_PASS * g.fator).round(2)
    por = g.groupby(['COD_IND_BEM', 'descricao']).agg(n=('valor', 'size'), v=('valor', 'sum')).reset_index()
    return c.indicio(
        'IM-CIAP-PASSEIO', 'ICMS', list(g.competencia), float(g.valor.sum()),
        f'{len(por)} bem(ns) com cara de veículo de passeio no CIAP, {len(g)} parcela(s) apropriada(s): ' +
        '; '.join(f'{r.COD_IND_BEM} {str(r.descricao)[:40]} {r.n} × parcela = {c.brl(r.v)}' for r in por.itertuples()) +
        f'. Total {c.brl(g.valor.sum())} (parcela × fator do mês).',
        'Conferir a destinação do veículo; automóvel de passeio alheio à atividade não dá crédito de ICMS no CIAP '
        '(estorno das parcelas dentro do prazo).', len(g)), g.assign(verificacao='CIAP de veículo de passeio')


def contas_imobilizado(con):
    d = c.df(con, 'SELECT DISTINCT COD_CTA, COD_CTA_SUP, CTA, COD_NAT, IND_CTA FROM ecd_i050')
    nome = dict(zip(d.COD_CTA, d.CTA))
    sup = dict(zip(d.COD_CTA, d.COD_CTA_SUP))
    out = {}
    for r in d[(d.COD_NAT == '01') & (d.IND_CTA == 'A')].itertuples():
        cadeia, k, n = [], r.COD_CTA, 0
        while k and n < 10:
            cadeia.append(c.sem_acento(nome.get(k, '')))
            k, n = sup.get(k), n + 1
        proprio = cadeia[0]
        if NOME_FORA.search(proprio):
            continue
        if NOME_IMOB.search(proprio) or any('IMOBILIZ' in x for x in cadeia[1:]):
            out[r.COD_CTA] = r.CTA
    return out


def ciap_interrompido(con, passeio=None):
    """Homologação 24/11 (caso de referência): o CIAP (G110/G125) some da EFD ICMS com bens ainda em parcelas e o crédito das
    parcelas seguintes deixa de ser apropriado. Bem de passeio fica fora. Devolve (indício, linhas) ou (None, None)."""
    passeio = passeio or {}
    if not c.tem(con, 'efd_icms_g125', 'efd_icms_e110'):
        return None, None
    ult_g = con.execute('SELECT max(competencia) FROM efd_icms_g125').fetchone()[0]
    ult_efd = con.execute('SELECT max(competencia) FROM efd_icms_e110').fetchone()[0]
    if not ult_g or not ult_efd or ult_g >= ult_efd:
        return None, None
    bens = c.df(con, 'SELECT arquivo, linha, competencia, COD_IND_BEM, NUM_PARC, VL_PARC_PASS FROM efd_icms_g125 '
                     'WHERE competencia = ? AND coalesce(VL_PARC_PASS, 0) > 0', [ult_g])
    fator = 1.0
    if c.tem(con, 'efd_icms_g110'):
        f = con.execute('SELECT ICMS_APROP, SOM_PARC FROM efd_icms_g110 WHERE competencia = ? LIMIT 1', [ult_g]).fetchone()
        if f and f[1]:
            fator = min(1.0, float(f[0] or 0) / float(f[1]))
    meses = c.meses_entre(c.mes_seguinte(ult_g), ult_efd)
    rows = []
    for b in bens.itertuples():
        if str(b.COD_IND_BEM) in passeio:
            continue
        try:
            parc = int(float(str(b.NUM_PARC).replace(',', '.')))
        except ValueError:
            continue
        n = min(max(0, 48 - parc), len(meses))
        if n:
            rows.append({'arquivo': b.arquivo, 'linha': b.linha, 'competencia': b.competencia, 'bem': b.COD_IND_BEM,
                         'ultima_parcela': parc, 'parcelas_sem_apropriacao': n, 'valor_parcela': float(b.VL_PARC_PASS),
                         'fator_ultimo_g110': round(fator, 4), 'valor': round(n * float(b.VL_PARC_PASS) * fator, 2),
                         'meses': f'{meses[0]} a {meses[n - 1]}'})
    if not rows:
        return None, None
    t = pd.DataFrame(rows)
    comps = meses[:int(t.parcelas_sem_apropriacao.max())]
    return c.indicio(
        'IM-CIAP-INTERROMPIDO', 'ICMS', comps, float(t.valor.sum()),
        f'Último CIAP (G110/G125) na EFD ICMS em {ult_g}; a EFD segue até {ult_efd} sem CIAP. {len(t)} bem(ns) com '
        f'parcelas por apropriar: ' + '; '.join(f'{r.bem} parcela {r.ultima_parcela}/48, {r.parcelas_sem_apropriacao} × '
                                               f'{c.brl(r.valor_parcela)}' for r in t.head(8).itertuples()) +
        f'. Fator do último G110 {fator:.4f}; estimativa {c.brl(t.valor.sum())}.',
        'Conferir baixa, venda ou perda dos bens e o livro CIAP; sem baixa, as parcelas não apropriadas são crédito '
        'extemporâneo (fator de cada mês, corte de 5 anos).', len(t)), t.assign(verificacao='CIAP interrompido')


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    passeio = passeio_ciap(con)
    ind_ciap, base_ciap = ciap_interrompido(con, passeio)
    ind_pas, base_pas = ciap_de_passeio(con, passeio)
    extra_ind = [i for i in (ind_ciap, ind_pas) if i]
    extra_base = pd.concat([b for b in (base_ciap, base_pas) if b is not None], ignore_index=True) if extra_ind else None
    if not c.tem(con, 'ecd_i050', 'ecd_i250', 'ecd_i200') or not contas_imobilizado(con):
        sem_ecd = not c.tem(con, 'ecd_i050', 'ecd_i250', 'ecd_i200')
        papel['motivo'] = ('Sem ECD (I050/I200/I250) na base.' if sem_ecd else
                           'Nenhuma conta de imobilizado identificada no plano da ECD.')
        if not sem_ecd:
            papel['estado'] = 'inaplicavel'
        if extra_ind:
            papel['fontes'] = c.fontes_de(ctx, [('efd_icms_g125', ['G125']), ('efd_icms_g110', ['G110']),
                                                ('efd_icms_0300', ['0300'])])
            papel['universo'] = {'descricao': 'Bens do CIAP (G125) da EFD ICMS.',
                                 'linhas': c.universo_add(papel, extra_base, 'ciap'),
                                 'competencias': sorted(set(extra_base.competencia))}
            papel['indicios'], papel['estado'] = extra_ind, 'com_indicio'
            papel['motivo'] += ' Indício no CIAP da EFD ICMS.'
            return c.gravar(ctx, papel, extra_base)
        return c.gravar(ctx, papel)
    contas = contas_imobilizado(con)
    con.register('_contas_imob', pd.DataFrame({'COD_CTA': list(contas)}))
    aq = c.df(con, '''SELECT l.arquivo, l.linha, l.competencia, h.DT_LCTO dt, h.NUM_LCTO, l.COD_CTA, l.VL_DC valor, l.HIST
                      FROM ecd_i250 l JOIN ecd_i200 h ON h.arquivo = l.arquivo AND h.linha = l.pai_linha
                      WHERE coalesce(h.IND_LCTO,'N') <> 'E' AND l.IND_DC = 'D' AND l.VL_DC >= ?
                        AND l.COD_CTA IN (SELECT COD_CTA FROM _contas_imob)''', [MINIMO])
    aq['conta_nome'] = aq.COD_CTA.map(contas)
    # saldo inicial (primeiro I155 de cada conta)
    sld = pd.DataFrame()
    if c.tem(con, 'ecd_i155'):
        sld = c.df(con, '''SELECT arquivo, linha, competencia, COD_CTA, VL_SLD_INI, IND_DC_INI FROM ecd_i155
                           WHERE COD_CTA IN (SELECT COD_CTA FROM _contas_imob)
                           QUALIFY row_number() OVER (PARTITION BY COD_CTA ORDER BY competencia, linha) = 1''')
        sld = sld[(sld.VL_SLD_INI > MINIMO) & (sld.IND_DC_INI == 'D')]
    f130 = c.df(con, 'SELECT arquivo, linha, competencia, MES_OPER_AQUIS, VL_OPER_AQUIS, DESC_BEM_IMOB FROM efd_contrib_f130') \
        if c.tem(con, 'efd_contrib_f130') else pd.DataFrame(columns=['VL_OPER_AQUIS', 'MES_OPER_AQUIS'])
    n120 = con.execute('SELECT count(*) FROM efd_contrib_f120').fetchone()[0] if c.tem(con, 'efd_contrib_f120') else 0
    g125 = c.df(con, 'SELECT arquivo, linha, DT_MOV, VL_IMOB_ICMS_OP FROM efd_icms_g125') \
        if c.tem(con, 'efd_icms_g125') else pd.DataFrame(columns=['DT_MOV', 'VL_IMOB_ICMS_OP'])
    nfe = pd.concat([c.df(con, f"SELECT '{v}' origem, arquivo, linha, NUM_DOC, coalesce(DT_E_S, DT_DOC) dt, VL_DOC FROM {v} "
                               f"WHERE IND_OPER = '0'") for v in ('efd_icms_c100', 'efd_contrib_c100') if c.tem(con, v)]
                    or [pd.DataFrame(columns=['origem', 'arquivo', 'linha', 'NUM_DOC', 'dt', 'VL_DOC'])], ignore_index=True)
    nfe['dt'] = pd.to_datetime(nfe.dt)
    g125['DT_MOV'] = pd.to_datetime(g125.DT_MOV)
    res = []
    for r in aq.itertuples():
        dt = pd.Timestamp(r.dt)
        em130 = bool(len(f130)) and ((f130.VL_OPER_AQUIS - r.valor).abs() <= max(1.0, 0.01 * r.valor)).any()
        em125 = bool(len(g125)) and (((g125.DT_MOV - dt).abs() <= pd.Timedelta(days=JANELA))).any()
        nf = nfe[((nfe.VL_DOC - r.valor).abs() <= 0.01) & ((nfe.dt - dt).abs() <= pd.Timedelta(days=JANELA))]
        res.append({'f130': em130, 'g125': em125, 'nf_entrada': (f"{nf.iloc[0].origem} NUM_DOC {nf.iloc[0].NUM_DOC} "
                                                                f"{nf.iloc[0].arquivo}:{nf.iloc[0].linha}") if len(nf) else None,
                    'passeio': bool(PASSEIO.search(c.sem_acento(f'{r.conta_nome} {r.HIST}')))})
    aq = pd.concat([aq.reset_index(drop=True), pd.DataFrame(res, columns=['f130', 'g125', 'nf_entrada', 'passeio'])], axis=1)
    indicios = []
    sem = aq[~aq.f130 & ~aq.g125] if len(aq) else aq
    if len(sem):
        indicios.append(c.indicio(
            'IM-AQUISICAO-SEM-CREDITO', 'PIS/COFINS/ICMS', list(sem.competencia), float(sem.valor.sum()),
            f'{len(sem)} aquisição(ões) de imobilizado na ECD (débito ≥ {c.brl(MINIMO)}) sem F130 de mesmo valor nem G125 '
            f'± {JANELA} dias; soma {c.brl(sem.valor.sum())}. Com NF de entrada de mesmo valor: '
            f'{int(sem.nf_entrada.notna().sum())}. F120 no período: {n120} linha(s). Por conta: ' +
            '; '.join(f'{k} {c.brl(v)}' for k, v in sem.groupby('conta_nome').valor.sum().items()) + '.',
            'Conferir se o bem é usado na produção/prestação (crédito sobre depreciação ou aquisição), se é veículo de '
            'passeio ou bem alheio, e se o crédito foi tomado por outro registro antes de tratar como não aproveitado.',
            len(sem)))
    # 2.2.7 (444): a aquisição sem G125 nem NF de entrada ficou como "pendente de documento" sem item na carteira e o
    # prazo (04/01/2027, 39 dias) só apareceu na auditoria. Cada parcela de 1/48 (LC 87/1996, art. 20, § 5º) prescreve
    # 5 anos depois do mês de entrada (art. 23, parágrafo único): o prazo da primeira parcela sai daqui, com o documento
    # que destrava, para virar item "a apurar" com data limite mesmo sem a NF.
    ciap = sem[~sem.passeio] if len(sem) else sem
    if len(ciap) and not len(g125):
        hoje = pd.Timestamp(ctx['hoje'])
        lim = ciap.assign(limite=pd.to_datetime(ciap.dt) + pd.DateOffset(years=5))
        vivos = lim[lim.limite > hoje]
        if len(vivos):
            prox = vivos.sort_values('limite').iloc[0]
            docs = sorted({str(d) for d in vivos.HIST.map(c.numero_documento) if d})
            ind = c.indicio(
                'IM-CIAP-PRAZO', 'ICMS', list(vivos.competencia), float(vivos.valor.sum()),
                f'{len(vivos)} aquisição(ões) de imobilizado na ECD sem G125 (CIAP vazio) e sem NF de entrada de mesmo valor '
                f'na EFD; soma {c.brl(vivos.valor.sum())}. A primeira parcela (1/48) da mais antiga prescreve em '
                f'{prox['limite']:%d/%m/%Y} (entrada {pd.Timestamp(prox['dt']):%d/%m/%Y}). Documentos citados no histórico: '
                f'{", ".join(docs) or "nenhum"}.',
                'Pedir o XML/DANFE da NF de aquisição (data, CFOP, CST e ICMS destacado) antes do prazo; conferir se o bem '
                'é usado na prestação tributada e o regime da empresa na data da NF (Simples na data da compra não dá '
                'crédito). Sem a NF o item fica "a apurar", nunca descartado, porque o prazo corre.', len(vivos))
            ind['data_limite'] = f"{prox['limite']:%Y-%m-%d}"
            indicios.append(ind)
    if len(sld) and n120 == 0 and len(f130) == 0:
        indicios.append(c.indicio(
            'IM-SALDO-SEM-F120-F130', 'PIS/COFINS', list(sld.competencia), float(sld.VL_SLD_INI.sum()),
            f'Saldo inicial de imobilizado sem nenhum F120/F130 na EFD-Contribuições: ' +
            '; '.join(f'{contas.get(r.COD_CTA)} {c.brl(r.VL_SLD_INI)}' for r in sld.itertuples()) + '.',
            'Localizar data e documento de aquisição dos bens do saldo inicial e a utilização na atividade; sem '
            'documento, o crédito não se sustenta.', len(sld)))
    pas = aq[aq.passeio] if len(aq) else aq
    if len(pas):
        indicios.append(c.indicio(
            'IM-VEICULO-PASSEIO', 'PIS/COFINS/ICMS', list(pas.competencia), float(pas.valor.sum()),
            f'{len(pas)} aquisição(ões) com indicação de veículo de passeio (conta ou histórico), soma '
            f'{c.brl(pas.valor.sum())}: bem possivelmente alheio à atividade.',
            'Conferir a destinação do veículo; bem alheio à atividade não gera crédito e pode exigir estorno.', len(pas)))
    # crédito de depreciação lançado como item do C170 e bem nas duas modalidades (29/11/2026, caso de referência: R$ 343 mil de
    # "Depreciações de Ativo Imobilizado" como item de nota, CFOP 1556). Módulo único de créditos escriturados.
    dup_base = None
    try:
        import creditos_escriturados as CE
        cr = CE.carregar(c.pasta_sped(ctx), nat={'09', '10', '11'})
    except Exception:          # noqa: BLE001
        cr = pd.DataFrame()
    if len(cr):
        item = cr[(cr.registro == 'C170') & cr.nat_inferida.astype(bool) & (cr.nat_bc_cred == '09') & (cr.credito > 0)]
        f120c = set(cr[cr.registro == 'F120'].competencia.astype(str))
        if len(item) and float(item.credito.sum()) > c.TOL:
            dupla = item[item.competencia.astype(str).isin(f120c)]
            ind = c.indicio(
                'IM-DEPRECIACAO-COMO-ITEM-C170', 'PIS/COFINS', list(item.competencia.astype(str)), float(item.credito.sum()),
                f'Crédito sobre depreciação escriturado como item de nota no C170 ({len(item)} linha(s), '
                f'{c.brl(item.credito.sum())} de PIS/COFINS; itens: '
                f'{"; ".join(sorted(set(item.descricao.astype(str).str[:40])))}), sem o bem identificado (F120 exige o bem '
                'e a parcela). '
                + (f'{len(dupla)} linha(s) em meses que também têm F120: {c.brl(dupla.credito.sum())} podem estar em dobro. '
                   if len(dupla) else 'Não há F120 nos mesmos meses. ')
                + 'Lei 10.833/2003, art. 3º, VI, e § 1º, III.',
                'Pedir o controle patrimonial (bem, data e valor de aquisição, taxa de depreciação, uso na atividade) e '
                'conciliar com as linhas do C170; o que não tiver bem identificado e uso na atividade não se sustenta.',
                len(item))
            ind.update(categoria='B' if len(dupla) else 'D', regra='L10833-A3-VI',
                       natureza='indicio' if len(dupla) else 'pendencia_documental')
            indicios.append(ind)
            # o saldo "sem nenhum F120/F130" é falso quando a depreciação foi creditada como item do C170
            indicios = [i for i in indicios if i['id'] != 'IM-SALDO-SEM-F120-F130']
            dup_base = item.assign(verificacao='depreciação como item C170', valor=item.credito)[
                ['arquivo', 'linha', 'competencia', 'valor', 'verificacao']]
        a = cr[cr.registro == 'F120'].assign(chave=lambda x: x.cod_item.astype(str).str.strip())
        b = cr[cr.registro == 'F130'].assign(chave=lambda x: x.cod_item.astype(str).str.strip())
        ambos = sorted(set(a.chave) & set(b.chave) - {'', 'None', 'nan'})
        if ambos:
            x = pd.concat([a[a.chave.isin(ambos)], b[b.chave.isin(ambos)]])
            ind = c.indicio(
                'IM-BEM-EM-F120-E-F130', 'PIS/COFINS', list(x.competencia.astype(str)), float(a[a.chave.isin(ambos)].credito.sum()),
                f'{len(ambos)} bem(ns) com crédito pela depreciação (F120) e pela aquisição (F130) ao mesmo tempo: '
                f'{", ".join(ambos[:8])}. A modalidade é uma por bem (Lei 10.833/2003, art. 3º, § 14, e Lei 11.774/2008).',
                'Conferir no controle patrimonial se são bens distintos com o mesmo código; sendo o mesmo bem, o crédito '
                'da depreciação é indevido.', len(x))
            ind.update(categoria='B', regra='L10833-A3-P14', natureza='indicio')
            indicios.append(ind)
    indicios.extend(extra_ind)
    papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050']), ('ecd_i200', ['I200']), ('ecd_i250', ['I250']),
                                        ('ecd_i155', ['I155']), ('efd_contrib_f120', ['F120']),
                                        ('efd_contrib_f130', ['F130']), ('efd_icms_g125', ['G125']),
                                        ('efd_icms_c100', ['C100']), ('efd_contrib_c100', ['C100'])])
    papel['universo'] = {'descricao': f'{len(aq)} aquisições (débitos ≥ {c.brl(MINIMO)}) em {len(contas)} contas de imobilizado '
                                      f'da ECD; {len(f130)} F130, {n120} F120, {len(g125)} G125.',
                         'linhas': c.universo_add(papel, aq, 'aquisicoes'), 'competencias': sorted(set(aq.competencia.dropna())) if len(aq) else []}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) sobre imobilizado sem crédito correspondente.' if indicios
                       else 'Aquisições de imobilizado com F130/G125 correspondente.')
    base_df = pd.concat([sem.assign(verificacao='aquisição sem F130/G125') if len(sem) else None,
                         sld.rename(columns={'VL_SLD_INI': 'valor'}).assign(verificacao='saldo inicial sem F120/F130')
                         if len(sld) and n120 == 0 and len(f130) == 0 else None,
                         pas.assign(verificacao='veículo de passeio') if len(pas) else None,
                         extra_base, dup_base], ignore_index=True) \
        if indicios else None
    return c.gravar(ctx, papel, base_df)
