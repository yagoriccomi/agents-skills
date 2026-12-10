"""Controles determinísticos das conclusões tributárias (P0-13; catálogo `conhecimento/catalogo_regras.json`).

O que se verifica por cálculo, conciliação ou regra objetiva não fica para o julgamento do agente nem para a revisão. Cada
controle roda no validador real (`validar_especificacao.validar`), portanto no aceite da frente: o erro volta à frente
dona, que exclui, corrige ou comprova com documento. Justificativa textual não substitui conciliação: o controle só
aceita a exceção registrada em `calculo.memoria.justificativas.<chave>`, com pelo menos MIN_JUSTIFICATIVA caracteres, e
o auditor a examina.

  R11 LINHA_ATIPICA         crédito ou saldo de PIS/COFINS que usa competência com lançamento incompatível com o
                            documento (caso de referência: C191 de R$ 17,8 mi contra R$ 59 mil em notas do participante no mês)
  R12 SALDO_INDISPONIVEL    ressarcimento pedido acima do saldo final do 1100/1500 do tributo
  R13 REVENDA_RATEADA       crédito sobre aquisição para revenda com fator de rateio (caso de referência: DDG, torta e farelo)
  R15 SELIC_ESCRITURAL      Selic em crédito escritural, ressarcimento ou saldo (ADR 0001, generalizada)
      VALOR_ATUALIZADO_SEM_INDICE  "valor atualizado" sem índice e data-base na memória (caso de referência, 29/11/2026)
"""
from __future__ import annotations

import sys
import re
from pathlib import Path

MIN_JUSTIFICATIVA = 60
LIMITE_LINHA = 100_000.0          # valor mínimo da linha para ser examinada como atípica
FOLGA_DOC = 1.05                  # a linha pode exceder em 5% a soma das notas do participante (frete, despesas)
FATOR_MEDIANA = 20.0              # ou 20× a mediana das outras linhas do participante
MATERIAL = 3000.0
RX_EFD = re.compile(r'_(\d{14})')
CFOP_REVENDA = {'1102', '2102', '3102', '1403', '2403', '1117', '2117'}
# rateio pela receita (0111, REC_BRU_*, receita tributada); a fração que separa revenda de produção não é rateio
RX_RATEIO = re.compile(r'rateio|0111|REC_BRU|receita\s+tributada', re.I)
NAT_SALDO = {'ressarcimento', 'saldo', 'saldo_credor'}
NAT_ESCRITURAL = {'credito_escritural', 'ressarcimento', 'saldo', 'saldo_credor'}
_CACHE = {}


def _num(v):
    try:
        if isinstance(v, str):            # SPED: "1234,56" (vírgula decimal); "1234.5" só sem vírgula
            return float(v.replace('.', '').replace(',', '.')) if ',' in v else float(v or 0)
        return float(v or 0)
    except ValueError:
        return 0.0


def _base_sped(raiz) -> Path:
    return Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'


def _ultima_efd(df):
    """Só as linhas da última EFD (original ou retificadora) de cada competência."""
    ts = df['arquivo'].astype(str).map(lambda a: (RX_EFD.findall(a) or [''])[-1])
    df = df.assign(_ts=ts)
    ult = df.groupby('competencia')['_ts'].transform('max')
    return df[df['_ts'] == ult]


def linhas_atipicas(raiz) -> list:
    """Lançamentos de entrada com crédito de PIS/COFINS incompatíveis com os documentos (R11). Cada um:
    {competencia, registro, participante, cfop, valor, credito_pis, soma_notas_participante, mediana_participante}."""
    base = _base_sped(raiz)
    chave = str(base)
    if chave in _CACHE:
        return _CACHE[chave]
    out = []
    try:
        import pandas as pd
    except ImportError:
        return out
    if not (base / 'C100.parquet').is_file():
        _CACHE[chave] = out
        return out
    c100 = _ultima_efd(pd.read_parquet(base / 'C100.parquet'))
    c100 = c100[c100['IND_OPER'].astype(str) == '0']
    p150 = pd.read_parquet(base / '0150.parquet')[['arquivo', 'COD_PART', 'CNPJ', 'CPF']] if (base / '0150.parquet').is_file() else None
    if p150 is not None:
        p150 = p150.assign(doc=p150['CNPJ'].fillna('').astype(str).where(p150['CNPJ'].fillna('').astype(str) != '',
                                                                          p150['CPF'].fillna('').astype(str)))
        c100 = c100.merge(p150[['arquivo', 'COD_PART', 'doc']], on=['arquivo', 'COD_PART'], how='left')
    else:
        c100 = c100.assign(doc='')
    c100 = c100.assign(vl=pd.to_numeric(c100['VL_DOC'], errors='coerce').fillna(0))
    notas = c100.groupby(['competencia', 'doc'])['vl'].sum().to_dict()
    # consolidados de entrada (C191: PIS; o C195 espelha a COFINS) — campos: CNPJ_CPF_PART, CST, CFOP, VL_ITEM, VL_DESC,
    # VL_BC, ALIQ, QUANT_BC, ALIQ_QUANT, VL_PIS, COD_CTA
    if (base / 'C191.parquet').is_file():
        c191 = _ultima_efd(pd.read_parquet(base / 'C191.parquet'))
        reg = []
        for r in c191.itertuples(index=False):
            f = list(r.campos)
            if len(f) < 10:
                continue
            reg.append({'competencia': r.competencia, 'participante': str(f[0]), 'cfop': str(f[2]), 'valor': _num(f[3]),
                        'credito_pis': _num(f[9]), 'registro': 'C191', 'linha': int(r.linha)})
        df = pd.DataFrame(reg)
        if len(df):
            # só entrada com crédito (sem retorno, remessa e devolução sem crédito); importação tem DI e controle próprio
            cand = df[(df['valor'] >= LIMITE_LINHA) & (df['credito_pis'] > 0) & (~df['cfop'].str.startswith('3'))]
            for x in cand.itertuples(index=False):
                soma = float(notas.get((x.competencia, x.participante), 0.0))
                outras = df[(df['participante'] == x.participante) & (df['linha'] != x.linha)]['valor']
                mediana = float(outras.median()) if len(outras) else 0.0
                if soma > 0:              # há notas do participante no mês: a linha não pode exceder o que elas somam
                    atipica = x.valor > FOLGA_DOC * soma + 1 and (mediana == 0 or x.valor > FATOR_MEDIANA * mediana)
                else:                     # consolidado sem nota no C100: só o desvio extremo do histórico do participante
                    atipica = x.valor >= 10 * LIMITE_LINHA and mediana > 0 and x.valor > 2.5 * FATOR_MEDIANA * mediana
                if atipica:
                    out.append({'competencia': x.competencia, 'registro': 'C191', 'participante': x.participante,
                                'cfop': x.cfop, 'valor': round(x.valor, 2), 'credito_pis': round(x.credito_pis, 2),
                                'soma_notas_participante': round(soma, 2), 'mediana_participante': round(mediana, 2)})
    # itens de nota (C170): o item não pode valer mais que a própria nota
    if (base / 'C170.parquet').is_file():
        c170 = _ultima_efd(pd.read_parquet(base / 'C170.parquet', columns=['arquivo', 'linha', 'competencia', 'pai_linha',
                                                                            'VL_ITEM', 'CFOP']))
        c170 = c170.assign(vl=pd.to_numeric(c170['VL_ITEM'], errors='coerce').fillna(0))
        c170 = c170[c170['vl'] >= LIMITE_LINHA]
        if len(c170):
            pais = c100[['arquivo', 'linha', 'vl', 'doc']].rename(columns={'linha': 'pai_linha', 'vl': 'vl_doc'})
            j = c170.merge(pais, on=['arquivo', 'pai_linha'], how='inner')
            for x in j[j['vl'] > FOLGA_DOC * j['vl_doc'] + 1].itertuples(index=False):
                out.append({'competencia': x.competencia, 'registro': 'C170', 'participante': x.doc, 'cfop': str(x.CFOP),
                            'valor': round(x.vl, 2), 'credito_pis': None, 'soma_notas_participante': round(x.vl_doc, 2),
                            'mediana_participante': None})
    _CACHE[chave] = out
    return out


def _rec(a):
    return ((a.get('calculo') or {}).get('memoria') or {}).get('recuperacao') or {}


def _just(a, chave) -> str:
    return str((((a.get('calculo') or {}).get('memoria') or {}).get('justificativas') or {}).get(chave) or '').strip()


def _comps(a) -> list:
    return sorted(str(c)[:7] for c in (a.get('competencias') or []) if c)


def _eh_pis_cofins(a) -> bool:
    t = ' '.join(str(x) for x in (_rec(a).get('tributo'), (a.get('apresentacao') or {}).get('tributo'), a.get('id')))
    return bool(re.search(r'PIS|COF', t, re.I)) or a.get('pis') is not None or a.get('cofins') is not None


def controle_linha_atipica(achados, raiz):
    erros = []
    atip = [x for x in linhas_atipicas(raiz) if (x.get('credito_pis') or 0) * (1 + 7.6 / 1.65) >= MATERIAL
            or x['registro'] == 'C170']
    if not atip:
        return erros
    for a in achados:
        if a.get('tipo') != 'Oportunidade' or a.get('status') == 'cancelado' or not _eh_pis_cofins(a):
            continue
        cs = _comps(a)
        if not cs:
            continue
        saldo = str(_rec(a).get('natureza') or '') in NAT_SALDO
        afetam = [x for x in atip if (x['competencia'] <= cs[-1] if saldo else x['competencia'] in cs)]
        if afetam and len(_just(a, 'linha_atipica')) < MIN_JUSTIFICATIVA:
            ex = '; '.join(f"{x['competencia']} {x['registro']} participante {x['participante']} CFOP {x['cfop']}: "
                           f"R$ {x['valor']:,.2f} contra R$ {x['soma_notas_participante']:,.2f} em notas do participante"
                           for x in afetam[:3])
            erros.append(f'LINHA_ATIPICA: {a["id"]}: usa {"o saldo formado por" if saldo else "as"} competência(s) com '
                         f'lançamento incompatível com o documento ({ex}). Exclua o efeito do lançamento do valor, ou '
                         'comprove com o documento (NF-e) em calculo.memoria.justificativas.linha_atipica; valor atípico '
                         'não se descarta nem se aceita sem prova')
    return erros


def saldo_final(raiz) -> dict:
    """{'PIS': {'total', 'ressarcivel'}, 'COFINS': {...}} do último 1100/1500 (cestas 2xx e 3xx ressarcíveis)."""
    base = _base_sped(raiz)
    out = {}
    try:
        import pandas as pd
    except ImportError:
        return out
    for trib, reg in (('PIS', '1100'), ('COFINS', '1500')):
        p = base / f'{reg}.parquet'
        if not p.is_file():
            continue
        df = _ultima_efd(pd.read_parquet(p))
        ult = df[df['competencia'] == df['competencia'].max()]
        sld = pd.to_numeric(ult['SLD_CRED_FIM'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
        cod = ult['COD_CRED'].astype(str)
        out[trib] = {'total': round(float(sld.sum()), 2),
                     'ressarcivel': round(float(sld[cod.str[0].isin(['2', '3'])].sum()), 2),
                     'competencia': str(ult['competencia'].max())}
    return out


def controle_saldo_disponivel(achados, raiz):
    erros = []
    sld = saldo_final(raiz)
    if not sld:
        return erros
    soma = {}
    for a in achados:
        if a.get('tipo') != 'Oportunidade' or a.get('status') == 'cancelado' or a.get('valor') is None:
            continue
        r = _rec(a)
        if str(r.get('natureza') or '') != 'ressarcimento':
            continue
        t = str(r.get('tributo') or '').upper()
        trib = 'PIS' if t.startswith('PIS') and 'COF' not in t else 'COFINS' if t.startswith('COF') else None
        if trib:
            soma.setdefault(trib, []).append(a)
    for trib, lst in soma.items():
        if trib not in sld:
            continue
        total = sum(float(a['valor']) for a in lst)
        if total > sld[trib]['total'] + 1:
            erros.append(f'SALDO_INDISPONIVEL: ressarcimento de {trib} pedido por {", ".join(a["id"] for a in lst)} soma '
                         f'R$ {total:,.2f}, acima do saldo final do {"1100" if trib == "PIS" else "1500"} de '
                         f'{sld[trib]["competencia"]} (R$ {sld[trib]["total"]:,.2f}): o mesmo saldo não se pede duas vezes')
    return erros


def controle_revenda_rateada(achados):
    erros = []
    for a in achados:
        if a.get('tipo') != 'Oportunidade' or a.get('status') == 'cancelado' or not _eh_pis_cofins(a):
            continue
        params = ((a.get('calculo') or {}).get('memoria') or {}).get('parametros') or {}
        rateio = [k for k, v in params.items()
                  if RX_RATEIO.search(str(k) + ' ' + str((v or {}).get('como') if isinstance(v, dict) else v))]
        if not rateio or len(_just(a, 'revenda')) >= MIN_JUSTIFICATIVA:
            continue
        base = a.get('base')
        if not base or not Path(base).is_file():
            continue
        try:
            import pandas as pd
            df = pd.read_excel(base, sheet_name=0)
        except Exception as erro:                 # noqa: BLE001 — base ilegível: o motor já acusa
            print(f'[AVISO] base ilegível durante o controle tributário: {type(erro).__name__}', file=sys.stderr)
            continue
        col = next((c for c in df.columns if re.fullmatch(r'(?i)(c170_)?cfop', str(c).strip())), None)
        if col is None:
            continue
        cf = df[col].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
        n = int(cf.isin(CFOP_REVENDA).sum())
        if n:
            erros.append(f'REVENDA_RATEADA: {a["id"]}: {n} linha(s) de aquisição para revenda (CFOP '
                         f'{", ".join(sorted(set(cf[cf.isin(CFOP_REVENDA)])))}) com o fator de rateio '
                         f'{", ".join(rateio)}. O crédito da revenda segue a receita da própria revenda (apropriação direta: '
                         'integral se a revenda é tributada, nenhum se é suspensa ou isenta e vedada); separe as linhas de '
                         'revenda ou registre em calculo.memoria.justificativas.revenda por que o bem é custo comum')
    return erros


def controle_selic_escritural(achados):
    erros = []
    for a in achados:
        if a.get('status') == 'cancelado' or str(_rec(a).get('natureza') or '') not in NAT_ESCRITURAL:
            continue
        if str(a.get('consulta')) == '024':
            continue                       # a 024 tem controle próprio (ADR 0001)
        calc = a.get('calculo') or {}
        params = (calc.get('memoria') or {}).get('parametros') or {}
        selic = float(calc.get('selic') or 0) > 0 or any(re.search(r'selic', str(k), re.I) for k in params)
        if selic and len(_just(a, 'selic')) < MIN_JUSTIFICATIVA:
            erros.append(f'SELIC_ESCRITURAL: {a["id"]}: Selic em {(_rec(a).get("natureza"))}. Crédito escritural, saldo e '
                         'ressarcimento não se atualizam (Lei 10.833/2003, art. 13; ADR 0001); a exceção (oposição '
                         'ilegítima, STJ Tema 1.003) exige fundamento em calculo.memoria.justificativas.selic')
    return erros


RX_ATUALIZADO = re.compile(r'\b(?:valor|principal|cr[eé]dito|total)\s+(?:atualizad|corrigid)|\batualizad[oa]s?\s+(?:pela|at[eé]|monetariamente)', re.I)


def controle_valor_atualizado(achados):
    """Procedimento da caso de referência (29/11/2026): "valor atualizado" só com índice e data-base declarados. A pauta da caso de referência
    recusou os R$ 438 mil de "Totais Recuperar" da consulta 024 porque continham acréscimo compatível com Selic sem
    memória; o principal (R$ 332,5 mil) é que vai ao cliente. Texto do achado que chama o valor de atualizado/corrigido
    exige calculo.selic > 0 ou parâmetro de índice (selic, ipca, ufesp, indice) com data-base na memória."""
    erros = []
    for a in achados:
        if a.get('status') == 'cancelado':
            continue
        txt = ' '.join(str(a.get(k) or '') for k in ('titulo', 'descricao', 'oportunidade', 'resumo'))
        if not RX_ATUALIZADO.search(txt):
            continue
        calc = a.get('calculo') or {}
        params = (calc.get('memoria') or {}).get('parametros') or {}
        indice = float(calc.get('selic') or 0) > 0 or any(re.search(r'selic|ipca|ufesp|ufir|indice|índice', str(k), re.I)
                                                          for k in params)
        data_base = any(re.search(r'data.?base|ate|até|referencia|referência', str(k), re.I) for k in params) \
            or bool(calc.get('data_base'))
        if not (indice and data_base):
            erros.append(f'VALOR_ATUALIZADO_SEM_INDICE: {a["id"]}: o texto chama o valor de atualizado/corrigido, mas a memória '
                         'não traz o índice e a data-base (calculo.selic ou memoria.parametros com o índice e a data-base). '
                         'Sem eles, apresente o principal e diga que a atualização será calculada no pedido')
    return erros


RX_DOC_GENERICO = re.compile(r'comprobat|validar\s+(o\s+)?cr[eé]dito|documentos?\s+(necess|de\s+suporte|complement)|'
                             r'documenta[cç][aã]o\s+(de\s+suporte|necess|complement)|^\s*(xml|notas?\s+fiscais|nf-?e|contratos?|'
                             r'informes?)\s*\.?\s*$', re.I)


def controle_estimadas(achados):
    """R25 (regra do Diego, 29/11/2026, caso de referência): oportunidade estimada ou a apurar diz, para o cliente, por que ainda não
    está confirmada, qual documento específico precisamos (notas, fornecedores e período; quais contratos; quais bancos e
    exercícios) e o que faremos ao recebê-lo. "A apurar" sem valor só quando não há base de cálculo: com a base do achado
    em valores, estima-se."""
    erros = []
    for a in achados:
        if a.get('tipo') != 'Oportunidade' or a.get('status') in ('cancelado', 'aprovado'):
            continue
        ap = a.get('apresentacao') or {}
        classe = ap.get('classe')
        if classe not in ('estimada', 'a_apurar') or ap.get('impedimento'):
            continue
        if classe == 'estimada' and float(a.get('valor') or 0) < MATERIAL:
            continue
        docs = [d for d in (ap.get('documentos') or []) if isinstance(d, dict)]
        if not docs:
            erros.append(f'ESTIMADA_SEM_DOCUMENTO: {a["id"]}: diga qual documento confirma o valor (apresentacao.documentos), '
                         'com o que faremos ao recebê-lo (apos_receber)')
        for d in docs:
            nome = str(d.get('documento') or '').strip()
            if len(nome) < 20 or RX_DOC_GENERICO.search(nome):
                erros.append(f'DOCUMENTO_GENERICO: {a["id"]}: "{nome[:60]}" — identifique o documento (quais notas, '
                             'fornecedores e período; quais contratos; quais bancos e exercícios)')
            if len(str(d.get('apos_receber') or '').strip()) < 25:
                erros.append(f'DOCUMENTO_SEM_PROCEDIMENTO: {a["id"]}: "{nome[:60]}" sem apos_receber (o que faremos com o '
                             'documento: conferir o quê e confirmar ou ajustar qual valor)')
        if classe == 'a_apurar' or a.get('valor') is None:
            # R26/R27 (Diego, 29/11/2026): oportunidade sem valor não é oportunidade. Só se admite, como pendência documental
            # excepcional fora da carteira, com a demonstração objetiva de que nenhuma estimativa fundamentada é possível:
            # o motivo e as fontes examinadas. Nunca para encerrar investigação incompleta.
            motivo = str(ap.get('sem_base_de_calculo') or '').strip()
            fontes = [f for f in (ap.get('fontes_examinadas') or []) if str(f).strip()]
            if len(motivo) < 60 or not fontes:
                erros.append(f'OPORTUNIDADE_SEM_VALOR: {a["id"]}: toda oportunidade tem valor confirmado ou estimado. Estime com '
                             'as bases disponíveis (falta de XML, contrato, apólice ou informe bancário não impede a estimativa) '
                             'ou demonstre a impossibilidade: apresentacao.sem_base_de_calculo (por que nenhuma estimativa é '
                             'possível) e apresentacao.fontes_examinadas (o que foi esgotado). Assim ela sai da carteira de '
                             'oportunidades e vira pendência documental excepcional')
        if classe == 'a_apurar' and len(str(ap.get('sem_base_de_calculo') or '').strip()) < 60:
            base, calc = a.get('base'), a.get('calculo') or {}
            col = calc.get('valor_coluna') or calc.get('pis_coluna')
            if base and col and Path(base).is_file():
                try:
                    import pandas as pd
                    df = pd.read_excel(base, sheet_name=0)
                    soma = float(pd.to_numeric(df[col], errors='coerce').fillna(0).abs().sum()) if col in df.columns else 0.0
                except Exception:          # noqa: BLE001
                    soma = 0.0
                if soma > 0:
                    erros.append(f'A_APURAR_COM_BASE: {a["id"]}: a base tem valores na coluna "{col}" (R$ {soma:,.2f}); '
                                 'estime com a base disponível e classifique como estimada condicionada à validação '
                                 'documental, ou registre em apresentacao.sem_base_de_calculo por que não há estimativa')
    return erros


def controle_divergencia(achados, raiz):
    """P0-13: achado citado em divergência registrada (duas rodadas de correção sem solução) não é confirmado."""
    import json
    from arquivos_producao import tracker
    arq = tracker(Path(raiz) / '2. Diagnóstico') / 'divergencias.json'
    try:
        divs = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    except ValueError:
        divs = []
    ids = {i: d.get('rv') for d in divs if isinstance(d, dict) for i in d.get('achados') or []}
    return [f'DIVERGENCIA_NAO_CONFIRMADA: {a["id"]}: em divergência técnica ({ids[a["id"]]}), sem solução após duas rodadas '
            'de correção; fica pendente (estimada ou a apurar), nunca confirmada, até a decisão técnica'
            for a in achados if a.get('id') in ids and a.get('status') == 'aprovado']


RX_PRESUMIDO = re.compile(r'presumid', re.I)
RX_ART8 = re.compile(r'10\.?925|agroindustri|art\.? ?8', re.I)
RX_RACAO = re.compile(r'\b2309|ra[çc][ãa]o|rações|racoes', re.I)


def _excluidos_presumido():
    import json
    t = json.loads((Path(__file__).resolve().parent.parent / 'references' / 'suspensoes_pis_cofins.json').read_text(encoding='utf-8'))
    return [(x['prefixo'], x['fonte']) for x in (t.get('credito_presumido_excluidos') or {}).get('ncm_prefixos', [])]


def controle_presumido_excluido(achados):
    """Crédito presumido do art. 8º da Lei 10.925/2004 calculado sobre produto excluído (29/11/2026, caso de referência: a
    ração 23.09 está fora do art. 8º pela Lei 12.350/2010, art. 57, pela Lei 12.865/2013, art. 30, e pela IN RFB
    2.121/2022, art. 560, XI; a frente e as duas revisões calcularam o crédito sobre ela). Lê o NCM da base do achado;
    sem coluna de NCM, a menção a ração/2309 no texto. Exceção só com fundamento de outro regime (ex.: Lei 12.350/2010,
    art. 55) em apresentacao.excecao_presumido (60+ caracteres)."""
    erros = []
    excl = _excluidos_presumido()
    for a in achados:
        if a.get('tipo') != 'Oportunidade' or a.get('status') == 'cancelado':
            continue
        ap = a.get('apresentacao') or {}
        calc = a.get('calculo') or {}
        txt = ' '.join(str(x or '') for x in (ap.get('titulo'), ap.get('premissa'), ap.get('fundamento'), calc.get('descricao')))
        if not (RX_PRESUMIDO.search(txt) and RX_ART8.search(txt)):
            continue
        if len(str(ap.get('excecao_presumido') or '').strip()) >= 60 or ap.get('impedimento'):
            continue                   # impedida já fica fora dos totais: é a saída que a própria mensagem pede
        achou = []
        base = a.get('base')
        if base and Path(base).is_file():
            try:
                import pandas as pd
                df = pd.read_excel(base, sheet_name=0)
                col = next((k for k in df.columns if 'NCM' in str(k).upper()), None)
                if col is not None:
                    ncm = df[col].astype(str).str.replace('.', '', regex=False).str.strip()
                    achou = sorted({f for pre, f in excl if ncm.str.startswith(pre).any()})
            except Exception:          # noqa: BLE001
                achou = []
        if not achou and RX_RACAO.search(txt):
            achou = [f for pre, f in excl if pre == '2309']
        if achou:
            erros.append(f'PRESUMIDO_PRODUTO_EXCLUIDO: {a["id"]}: crédito presumido do art. 8º da Lei 10.925/2004 sobre produto '
                         f'excluído ({"; ".join(achou)}). Sem outro regime que o ampare (apresentacao.excecao_presumido), o '
                         'crédito não existe: registre a hipótese como impedida')
    return erros


_ASSUNTOS = None


def assuntos_bat():
    """Assuntos e consultas do BAT (references/assuntos_bat.json), com os padrões compilados."""
    global _ASSUNTOS
    if _ASSUNTOS is None:
        import json
        from pathlib import Path
        t = json.loads((Path(__file__).resolve().parent.parent / 'references' / 'assuntos_bat.json').read_text(encoding='utf-8'))
        _ASSUNTOS = [dict(x, rx=re.compile(x['padrao'], re.I)) for x in t['assuntos']]
    return _ASSUNTOS


def _sem_acento(t):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', str(t or '')) if unicodedata.category(c) != 'Mn').upper()


def assunto_de(a):
    """Assunto do achado; None quando nenhum padrão casa. Ordem das fontes: apresentacao.assunto declarado, título, id,
    consulta e, por último, a descrição do cálculo (texto longo, que cita outros assuntos de passagem)."""
    ap = a.get('apresentacao') or {}
    if ap.get('assunto'):
        return next((x for x in assuntos_bat() if x['id'] == ap['assunto']), None)
    for fonte in (ap.get('titulo') or a.get('titulo'), a.get('id'), a.get('consulta'), (a.get('calculo') or {}).get('descricao')):
        texto = _sem_acento(fonte).replace('_', ' ')
        if not texto.strip():
            continue
        achado = next((x for x in assuntos_bat() if x['rx'].search(texto)), None)
        if achado:
            return achado
    return None


def tributo_de(a):
    ap = a.get('apresentacao') or {}
    t = _sem_acento(ap.get('tributo') or a.get('tributo') or '')
    if not t:
        if a.get('pis') or a.get('cofins'):
            return 'PIS/COFINS'
        tit = _sem_acento(ap.get('titulo') or a.get('titulo') or a.get('id'))
        # o tributo afetado vem antes do que só é citado ("crédito presumido de ICMS fora da CSLL" é CSLL)
        t = next((k for k in ('IRPJ', 'CSLL', 'IRRF', 'PIS', 'COFINS', 'IPI', 'ICMS', 'INSS') if re.search(r'\b' + k + r'\b', tit)), '')
        if not t and re.search(r'IRPJ|CSLL|IR_?CSLL', _sem_acento(a.get('consulta'))):
            t = 'IRPJ'
    return {'COFINS': 'PIS/COFINS', 'PIS': 'PIS/COFINS', 'CSLL': 'IRPJ/CSLL', 'IRPJ': 'IRPJ/CSLL'}.get(t, t) if '/' not in t else t


def natureza_de_achado(a):
    ap = a.get('apresentacao') or {}
    txt = _sem_acento(' '.join(str(x or '') for x in (ap.get('natureza'), a.get('natureza'), ap.get('titulo'))))
    return 'nao_pacificado' if re.search(r'NAO PACIFICAD|NAO-PACIFICAD|TESE', txt) else 'pacificado'


def consultas_bat_presentes(raiz):
    """{código: arquivo} das consultas do BAT com conteúdo na pasta do diagnóstico (fora de "consultas vazias")."""
    from pathlib import Path
    pasta = Path(raiz) / '2. Diagnóstico'
    out = {}
    if not pasta.is_dir():
        return out
    for f in pasta.iterdir():
        m = re.match(r'^(\d{3})(?:, ?\d{3})? - ', f.name)
        if m and f.is_file() and f.suffix.lower() in ('.xlsx', '.xlsm') and f.stat().st_size > 0:
            out.setdefault(m.group(1), f)
    return out


def controle_fonte_bat(achados, raiz):
    """Padrão do Diego (04/12/2026, caso de referência: 67 itens com evidência montada do SPED, 0 dinâmicas): quando o
    assunto tem consulta do BAT presente, o achado é registrado sobre ela (`consulta` = código, evidência `tipo=consulta`
    com as dinâmicas). O SPED e o papel próprio (AP_*) só validam o BAT. Exceção: `conciliacao_bat` =
    {consulta: <código>, resultado: "bat_divergente" | "bat_sem_cobertura", motivo (40+ caracteres)}, quando o BAT está
    errado ou não cobre o fato; aí a divergência fica registrada e a fonte pode ser outra."""
    erros = []
    presentes = consultas_bat_presentes(raiz)
    if not presentes:
        return erros
    for a in achados:
        if a.get('status') == 'cancelado':
            continue
        asu = assunto_de(a)
        if not asu or not asu['consultas_bat']:
            continue
        codigos = [c for c in asu['consultas_bat'] if c in presentes]
        cons = str(a.get('consulta') or '').strip()
        if not codigos or cons in asu['consultas_bat'] or cons in presentes:   # sobre uma consulta do BAT: atende
            continue
        cb = a.get('conciliacao_bat') or {}
        if (str(cb.get('consulta')) in asu['consultas_bat'] and cb.get('resultado') in ('bat_divergente', 'bat_sem_cobertura')
                and len(str(cb.get('motivo') or '').strip()) >= 40):
            continue
        erros.append(f'EVIDENCIA_FORA_DO_BAT: {a["id"]}: assunto "{asu["titulo"]}" tem a consulta '
                     f'{" / ".join(codigos)} do BAT ({presentes[codigos[0]].name}), mas o achado usa "{a.get("consulta")}". '
                     'Registre o achado sobre a consulta do BAT (aba com as dinâmicas, tipo consulta) e use o SPED só para '
                     'validar; se o BAT estiver errado ou não cobrir o fato, declare conciliacao_bat {consulta, resultado: '
                     'bat_divergente|bat_sem_cobertura, motivo}')
    return erros


def controle_pontos_fragmentados(achados):
    """Padrão do Diego (04/12/2026): um assunto, um item. Achados ativos do mesmo assunto, tipo, tributo e natureza
    (pacificado ou não) viram um achado só, com a composição (período, causa, documento) dentro da base e uma evidência
    própria. Exceção declarada: apresentacao.agrupamento_separado = motivo (40+ caracteres)."""
    import collections
    grupos = collections.defaultdict(list)
    for a in achados:
        if a.get('status') == 'cancelado':
            continue
        asu = assunto_de(a)
        if not asu:
            continue
        ap = a.get('apresentacao') or {}
        if len(str(ap.get('agrupamento_separado') or '').strip()) >= 40:
            continue
        trib = tributo_de(a)
        nat = natureza_de_achado(a)
        grupos[(asu['id'], a.get('tipo'), trib, nat)].append(a['id'])
    erros = []
    for (asu, tipo, trib, nat), ids in sorted(grupos.items()):
        if len(ids) > 1:
            titulo = next(x['titulo'] for x in assuntos_bat() if x['id'] == asu)
            erros.append(f'PONTOS_FRAGMENTADOS: {len(ids)} achados de "{titulo}" ({tipo}, {trib or "tributo não informado"}, '
                         f'{nat.replace("_", " ")}): {", ".join(ids)}. Um assunto é um item: registre um achado só, com a '
                         'composição (período, causa, documento) numa coluna da base e uma evidência própria; ou declare '
                         'apresentacao.agrupamento_separado com o motivo')
    return erros


def controles(achados, raiz):
    """(erros, avisos) de todos os controles determinísticos."""
    erros, avisos = [], []
    for f, args in ((controle_linha_atipica, (achados, raiz)), (controle_saldo_disponivel, (achados, raiz)),
                    (controle_revenda_rateada, (achados,)), (controle_selic_escritural, (achados,)), (controle_valor_atualizado, (achados,)),
                    (controle_divergencia, (achados, raiz)), (controle_estimadas, (achados,)),
                    (controle_presumido_excluido, (achados,)), (controle_fonte_bat, (achados, raiz)),
                    (controle_pontos_fragmentados, (achados,))):
        try:
            erros += f(*args)
        except Exception as erro:          # noqa: BLE001 — controle indisponível não derruba o aceite, mas avisa
            avisos.append(f'[AVISO] controle {f.__name__} não rodou: {type(erro).__name__}: {erro}')
    return erros, avisos
