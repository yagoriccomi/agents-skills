"""Cabeçalho do Sumário SK com o dado do acervo (2.3.14; caso de referência: "Atividade (CNAE): —", "Período: — —",
"Capacidade ... aproximadamente — por mês").

Cada célula sai de uma fonte do acervo, com o critério escrito ao lado. Quando o dado não pode ser determinado, a
célula diz a causa; nunca fica o travessão do modelo.

- B3 CNAE: `1. Documentos/Dados/situacao_fiscal.json` (relatório de situação fiscal do e-CAC), depois o cabeçalho das
  consultas (`modelos.identidade`).
- B5 período e faturamento: competências da EFD-Contribuições (0000) e vendas do C190 da EFD ICMS/IPI (CFOP 5.1, 5.4,
  6.1, 6.4 e 7.1). Serviços próprios pelo A100 e transporte pelo D200 conferido com D100/D190.
- B7 capacidade de monetização: PIS e COFINS a recolher depois dos créditos próprios, média dos últimos 6 meses
  completos (`_base/papeis/capacidade_6m.json`).
"""
from __future__ import annotations

import sys
import json
import re
from pathlib import Path

MESES = ('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez')


def _reais(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def _mes(c):
    return f'{MESES[int(c[5:7]) - 1]}/{c[:4]}'


def cnae(raiz):
    sf = Path(raiz) / '1. Documentos' / 'Dados' / 'situacao_fiscal.json'
    if sf.is_file():
        m = re.search(r'CNAE:\s*([0-9]{4}-[0-9]/[0-9]{2}\s*[-–—]\s*[^"\n]+)', sf.read_text(encoding='utf-8', errors='replace'))
        if m:
            return m[1].strip().replace(' - ', ' — ', 1), 'situação fiscal do e-CAC'
    try:
        import modelos
        val = modelos.identidade(Path(raiz))[0]
        if val.get('cnae'):
            return val['cnae'], 'cabeçalho das consultas'
    except Exception as erro:                       # noqa: BLE001 — sem identidade, a causa vai na célula
        print(f'[AVISO] identidade indisponível para o cabeçalho: {type(erro).__name__}', file=sys.stderr)
        pass
    # ECF, registro 0030 (natureza jurídica, CNAE fiscal, endereço): o CNAE é o segundo campo, com 7 dígitos
    p = Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'ecf' / '0030.parquet'
    if p.is_file():
        try:
            import pandas as pd
            d = pd.read_parquet(p)
            ult = d.sort_values('competencia').iloc[-1]
            campos = list(ult['campos']) if not isinstance(ult['campos'], str) else re.findall(r"'([^']*)'", ult['campos'])
            cod = str(campos[1]).strip() if len(campos) > 1 else ''
            if re.fullmatch(r'\d{7}', cod):
                return f'{cod[:4]}-{cod[4]}/{cod[5:]} (ECF {str(ult["competencia"])[:4]}, registro 0030)', 'ECF'
        except (OSError, ValueError, KeyError, IndexError):
            pass
    return None, ('não identificado no acervo: sem relatório de situação fiscal do e-CAC (1. Documentos/Dados), sem '
                  'CNAE no cabeçalho das consultas e sem o registro 0030 da ECF')


def _servicos(b, janela):
    """Receita emitida, em centavos. O D190 confere o D200, nunca se soma a ele."""
    import pandas as pd
    from rotinas.integridade_sped import SIT_REGULAR

    def ler(fonte, campos):
        return pd.read_parquet(b / (fonte + '.parquet'), columns=campos.split())

    chave = ['competencia', 'cnpj_estab']
    comum = 'competencia cnpj_estab arquivo linha '
    vazio = pd.Series(dtype='int64')
    motivos = {}

    def restringir(meses, motivo):
        for mes in set(meses):
            motivos.setdefault(mes, []).append(motivo)

    def somar(df, campo):
        valor = pd.to_numeric(df[campo], errors='coerce') * 100
        ruim = valor.isna() | (valor < 0) | ((valor - valor.round()).abs() > 0.0001)
        restringir(df.loc[ruim, 'competencia'], 'valor fiscal inválido')
        return valor[~ruim].round().astype('int64').groupby([df[k] for k in chave]).sum()

    def saidas(df):
        return df.CFOP.str.fullmatch(r'[567]\d{3}', na=False)

    def conferir_origem(df, federal=True):
        C = df.cnpj_estab.astype(str)
        ruim = ~C.str.fullmatch(r'\d{14}') | ~C.str[:8].isin(raizes)
        if federal:
            ruim |= ~pd.MultiIndex.from_frame(df[['arquivo','competencia']]).isin(arquivos)
        restringir(df.loc[ruim | df.duplicated(['arquivo','linha'], False), 'competencia'],
                   'origem fiscal ambígua')

    a = d = controle = None
    if (b/'efd_contrib/A100.parquet').is_file():
        a = ler('efd_contrib/A100', comum + 'IND_OPER IND_EMIT COD_SIT SER SUB NUM_DOC CHV_NFSE VL_DOC')
        a = a[a.IND_OPER.eq('1') & a.IND_EMIT.eq('0') & a.COD_SIT.isin(SIT_REGULAR)]
    if (b/'efd_contrib/D200.parquet').is_file():
        d = ler('efd_contrib/D200', comum + 'CFOP COD_SIT COD_MOD SER SUB NUM_DOC_INI NUM_DOC_FIN VL_DOC')
        d = d[saidas(d) & d.COD_SIT.isin(SIT_REGULAR)]
    if (b/'efd_icms/D190.parquet').is_file():
        controle = ler('efd_icms/D190', comum + 'pai_linha CFOP VL_OPR')
        controle = controle[saidas(controle)]
    if all(x is None or x.empty for x in (a,d,controle)):
        return None

    z = ler('efd_contrib/0000', 'competencia arquivo cnpj_estab')
    raizes = set(z.cnpj_estab.str[:8])
    if len(raizes) != 1:
        raise ValueError('empresa não identificada na EFD-Contribuições')
    arquivos = pd.MultiIndex.from_frame(z[['arquivo','competencia']])
    restringir(z.loc[z.competencia.duplicated(False), 'competencia'], 'mais de uma EFD-Contribuições')
    nf = frete = vazio
    if a is not None and not a.empty:
        conferir_origem(a)
        repetida = a.CHV_NFSE.fillna('').ne('') & a.duplicated(['cnpj_estab','CHV_NFSE'], False)
        repetida |= a.NUM_DOC.fillna('').eq('') | a.duplicated(['cnpj_estab','SER','SUB','NUM_DOC'], False)
        restringir(a.loc[repetida, 'competencia'], 'NFS-e sem identidade única')
        nf = somar(a, 'VL_DOC').groupby(level=0).sum()

    if d is not None and not d.empty:
        conferir_origem(d)
        faixas = ['cnpj_estab','COD_MOD','SER','SUB','NUM_DOC_INI','NUM_DOC_FIN','CFOP']
        restringir(d.loc[d.duplicated(faixas, False), 'competencia'], 'faixa D200 repetida')
        frete = somar(d, 'VL_DOC')
    if controle is not None and not controle.empty and not (b/'efd_icms/D100.parquet').is_file():
        restringir(controle.competencia, 'D190 sem D100 para conferir a emissão')
        controle = None
    if controle is not None and not controle.empty:
        conferir_origem(controle, federal=False)
        pais = ler('efd_icms/D100', comum + 'IND_OPER IND_EMIT COD_SIT TP_CTE CHV_CTE CHV_CTE_REF COD_MOD VL_DOC')
        pais = pais.rename(columns={'linha':'pai_linha'})
        c = controle.merge(pais, how='left', on=chave+['arquivo','pai_linha'], validate='many_to_one')
        restringir(c.loc[c.COD_SIT.isna(), 'competencia'], 'D190 sem documento de origem')
        c = c[c.IND_OPER.eq('1') & c.IND_EMIT.eq('0') & c.COD_SIT.isin(SIT_REGULAR)]
        documento = ['arquivo','pai_linha']
        docs = c.drop_duplicates(documento)
        total = c.groupby(documento).VL_OPR.transform('sum')
        restringir(c.loc[c.VL_DOC.isna() | (total - c.VL_DOC).abs().gt(0.001), 'competencia'],
                   'valor do documento D100 diverge do D190')
        eletronico = docs.COD_MOD.isin(['57','67'])
        sem_chave = ~docs.CHV_CTE.str.fullmatch(r'\d{44}', na=False) | docs.CHV_CTE.duplicated(False)
        restringir(docs.loc[eletronico & sem_chave, 'competencia'], 'CT-e sem identidade única')
        if a is not None:
            comuns = (set(a.CHV_NFSE.dropna()) & set(docs.CHV_CTE.dropna())) - {''}
            restringir(a.loc[a.CHV_NFSE.isin(comuns), 'competencia'], 'chave comum a A100 e D100')
            restringir(docs.loc[docs.CHV_CTE.isin(comuns), 'competencia'], 'chave comum a A100 e D100')
        estadual = somar(c, 'VL_OPR')
        if frete.empty:
            restringir(estadual.index.get_level_values(0), 'sem D200 para conferir o D190')
            frete = vazio
        else:
            dif = frete.sub(estadual, fill_value=0) if len(estadual) else frete
            restringir(dif[dif != 0].index.get_level_values(0), 'D200 e D190 não conciliados por estabelecimento')
            # Só depois de conferir os brutos, retirar uma vez a emissão substituída, no mês original.
            sub = docs[eletronico & docs.TP_CTE.isin(['3','6'])]
            ref = sub.CHV_CTE_REF
            ok = ref.str.fullmatch(r'\d{44}', na=False) & ~ref.duplicated(False) & ref.ne(sub.CHV_CTE)
            emitentes = docs[eletronico & ~sem_chave].set_index('CHV_CTE').cnpj_estab
            ok &= ref.map(emitentes).eq(sub.cnpj_estab).fillna(False)
            restringir(sub.loc[~ok, 'competencia'], 'substituição sem vínculo individual')
            restringir(c.loc[c.CHV_CTE.isin(ref[~ok]), 'competencia'], 'original com substituição ambígua')
            orig = c[c.CHV_CTE.isin(ref[ok])]
            if not orig.empty:
                frete = frete.sub(somar(orig,'VL_OPR'), fill_value=0)
            frete = frete.groupby(level=0).sum()
    elif not frete.empty:
        restringir(frete.index.get_level_values(0), 'sem D190 para conferir o D200')
        frete = vazio

    meses = sorted(set(z.competencia))[-12:]
    if janela is not None:
        janela['conciliacao_servicos'] = {
            m: dict(transporte_centavos=int(frete[m]) if m in frete else None,
                    servicos_centavos=int(nf[m]) if m in nf else None,
                    restricoes=motivos.get(m, [])) for m in meses}
    return nf, frete, motivos, meses


def _intervalos(meses):
    import pandas as pd
    grupos = []
    for mes in meses:
        if not grupos or pd.Period(mes, 'M') != pd.Period(grupos[-1][-1], 'M') + 1:
            grupos.append([])
        grupos[-1].append(mes)
    return ', '.join(_mes(g[0]) + (' a ' + _mes(g[-1]) if len(g)>1 else '') for g in grupos)


def _vendas_c190(b):
    """Recorte de vendas menos devoluções. Não inclui documentos de prestação de serviços."""
    import pandas as pd
    caminho = b / 'efd_icms' / 'C190.parquet'
    colunas = ['competencia', 'CFOP', 'VL_OPR']
    d = pd.read_parquet(caminho, columns=colunas) if caminho.is_file() else pd.DataFrame(columns=colunas)
    cf = pd.to_numeric(d['CFOP'], errors='coerce')
    # vendas: 5.101-5.125, 5.401-5.405 e os mesmos em 6.xxx e 7.xxx (sem transferência 5.15x nem devolução 5.41x);
    # devoluções de venda (1.201/1.202/1.410/1.411 e 2.xxx) saem
    venda = (cf % 1000).between(101, 125) | (cf % 1000).between(401, 405)
    venda &= (cf // 1000).isin([5, 6, 7])
    devol = (cf // 1000).isin([1, 2, 3]) & (cf % 1000).isin([201, 202, 410, 411])
    val = pd.to_numeric(d['VL_OPR'], errors='coerce').fillna(0)
    vendas = val[venda].groupby(d['competencia'][venda]).sum()
    m = vendas.sub(val[devol].groupby(d['competencia'][devol]).sum(), fill_value=0)
    return vendas, m


def periodo_e_faturamento(raiz, *, janela=None):
    import pandas as pd
    if janela is not None:
        for campo in ('faturamento', 'meses_faturamento', 'periodo_receita', 'conciliacao_servicos',
                      'fontes_faturamento', 'competencias_faturamento', 'competencias_janela'):
            janela.pop(campo, None)
    b = Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped'
    per = fat = None
    causa_per = causa_fat = None
    try:
        z = pd.read_parquet(b / 'efd_contrib' / '0000.parquet', columns=['competencia'])
        comps = sorted(set(z['competencia'].astype(str)))
        if comps:
            per = f'{_mes(comps[0])} a {_mes(comps[-1])} ({len(comps)} meses de EFD-Contribuições)'
    except (OSError, ValueError, KeyError):
        causa_per = 'sem EFD-Contribuições extraída no acervo'
    try:
        servicos = _servicos(b, janela)
        vendas, m = _vendas_c190(b)
        if servicos is not None:
            nfs, frete, restricoes, meses = servicos
            receita = nfs.add(frete, fill_value=0)
            # Uma devolução isolada não comprova um mês de faturamento.
            m = m[m.index.isin(vendas.index) | m.index.isin(receita.index)]
            m = (m * 100).round().add(receita, fill_value=0).sort_index() / 100
            m = m[m.index.isin(meses) & ~m.index.isin(restricoes)]
            if m.empty:
                motivo = ', '.join(sorted({v for mes in meses for v in restricoes.get(mes, [])}))
                causa_fat = motivo or 'sem serviços conciliados na janela da EFD'
        else:
            m = m[m.index.isin(vendas.index)]
        if len(m):
            ultimos = m.sort_index().tail(12)
            fontes = []
            if ultimos.index.isin(vendas.index).any():
                fontes.append('EFD ICMS/IPI C190')
            if servicos is not None:
                if ultimos.index.isin(nfs.index).any():
                    fontes.append('EFD-Contribuições A100')
                if ultimos.index.isin(frete.index).any():
                    fontes.append('EFD-Contribuições D200 conciliado com D100/D190')
            if janela is not None:
                janela.update(faturamento=round(float(ultimos.sum()),2), meses_faturamento=len(ultimos),
                              periodo_receita=_intervalos(ultimos.index), fontes_faturamento=' e '.join(fontes),
                              competencias_faturamento=list(ultimos.index),
                              competencias_janela=meses if servicos is not None else list(ultimos.index))
            criterio = 'meses de vendas, menos devoluções de venda, no C190 da EFD ICMS/IPI'
            if servicos is not None:
                criterio = 'meses de faturamento conciliado nas EFD, sem somar documentos em duplicidade'
            fat = f'{_reais(float(ultimos.mean()))} (média de {len(ultimos)} {criterio})'
        elif not causa_fat:
            causa_fat = 'sem saída de venda no C190 da EFD ICMS/IPI'
    except (OSError, ValueError, KeyError) as erro:
        causa_fat = f'falha ao conferir as fontes de faturamento da EFD ({erro})'
    return per or f'não determinado ({causa_per})', fat or f'não determinado ({causa_fat})'


def comprovar_cobertura_legada(raiz, doc):
    """Vincula a fonte atual ao cabeçalho congelado somente se o valor e o período coincidirem."""
    if doc.get('fontes_faturamento') or not doc.get('meses_faturamento'):
        return {}
    janela = {}
    periodo_e_faturamento(raiz, janela=janela)
    chaves = ('faturamento', 'meses_faturamento', 'periodo_receita')
    if not all(k in janela and janela[k] == doc.get(k) for k in chaves):
        # Um livro congelado só com vendas pode anteceder a disponibilidade do A100.
        # Identificar a origem sem substituir sua janela pela de outras escriturações.
        b = Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped'
        vendas, liquido = _vendas_c190(b)
        serie = liquido[liquido.index.isin(vendas.index)].sort_index().tail(12)
        if (serie.empty or len(serie) != doc['meses_faturamento'] or
                _intervalos(serie.index) != doc.get('periodo_receita') or
                round(float(serie.sum()), 2) != doc.get('faturamento')):
            return {}
        return dict(fontes_faturamento='EFD ICMS/IPI C190', competencias_faturamento=list(serie.index),
                    competencias_janela=list(serie.index))
    return {k: janela[k] for k in ('fontes_faturamento', 'competencias_faturamento', 'competencias_janela')}


def capacidade(raiz):
    p = Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'papeis' / 'capacidade_6m.json'
    if not p.is_file():
        return ('Capacidade de monetização do cliente: não determinada (a rotina de capacidade dos últimos 6 meses não '
                'rodou neste acervo).')
    try:
        j = json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError) as erro:
        return f'Capacidade de monetização do cliente: não determinada (papel de capacidade ilegível: {erro}).'
    tot, meses = 0.0, set()
    for t in j.get('perspectiva_futuro') or []:
        if t.get('tributo') not in ('PIS', 'COFINS'):
            continue
        for c in t.get('competencias') or []:
            meses.add(c.get('competencia'))
            tot += float(c.get('a_recolher') or 0)
    if not meses:
        return 'Capacidade de monetização do cliente: não determinada (sem PIS/COFINS nos últimos 6 meses do acervo).'
    media = tot / len(meses)
    if media <= 0.005:
        return ('Capacidade de monetização do cliente: PIS e COFINS a recolher nos últimos 6 meses = R$ 0,00 por mês (os '
                'créditos próprios já absorvem o débito); a recuperação depende de ressarcimento ou de compensação com '
                'outros tributos federais.')
    return (f'Capacidade de monetização do cliente: aproximadamente {_reais(media)} por mês de PIS e COFINS a recolher '
            f'(média de {len(meses)} meses, EFD-Contribuições), absorvíveis por compensação.')


def calcular(raiz, registro=None):
    c, origem = cnae(raiz)
    per, fat = periodo_e_faturamento(raiz)
    return {'B3': f'Atividade (CNAE): {c}' if c else f'Atividade (CNAE): {origem}',
            'B5': f'Período: {per} — Faturamento médio mensal: {fat}',
            'B7': capacidade(raiz)}
