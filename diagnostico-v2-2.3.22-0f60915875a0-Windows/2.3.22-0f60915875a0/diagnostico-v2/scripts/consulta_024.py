"""024 (PIS/COFINS na própria base): principal, Selic permitida e segregação da extinção do débito, por competência.

Uso:  python -I consulta_024.py "<pasta do cliente>" [--corte AAAAMM] [--saida <arquivo.json>]

Regra definitiva (ADR 0001, `docs/adr/0001-selic-na-024.md`; Diego, 29/11/2026). Ela substitui a "regra do pool", em
que o valor da linha era o "Total a Recuperar" da Metodologia 01 e embutia Selic sobre toda a diferença.
  principal δ   = Vlr Diferença PIS / Cofins (devoluções abatidas), por tributo e competência
  fator Selic   = Total a Recuperar ÷ Diferença da própria 024 (do vencimento à data da análise)
  a recolher R  = VL_TOT_CONT_REC do M200 (PIS) / M600 (COFINS), última EFD da competência
A redução abate primeiro R (os créditos são descontados antes do recolhimento):
  min(δ, R)     segue a extinção de R em `debitos_quitacao.json`, na proporção de cada forma:
                  DARF → indébito de pagamento, com Selic; DCOMP → crédito de origem preservado (natureza da origem),
                  sem outra atualização; parcelado → à parte, sem Selic da 024; em aberto → redução de débito não pago;
                  sem quitação identificada → a identificar, sem Selic
  δ − min(δ, R) recomposição escritural, sem Selic. O saldo recomposto absorve, nas competências seguintes do mesmo
                tributo, o que restou a recolher; a parte paga em DARF vira indébito com a Selic daquela competência
                (repercussão).
Valor da linha = principal + Selic permitida. O "Total a Recuperar" fica só como referência (`valor_atualizado_pool`).
A 024 continua tese judicial não pacificada (Tema 1.067), fora do subtotal administrativo executável.

Corte: competência >= AAAAMM (padrão: 5 anos antes do mês atual, a mesma regra do corte da skill).
Sem a 024, ou sem as colunas: estado SEM_FONTE, código 0. Erro de leitura: [ERRO] e código 1.
Saída padrão: `_Análise das consultas/_base/saidas/024_principal_atualizado.json`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from localizar import localizar  # noqa: E402

COLUNAS = {'pis_dif': 'Vlr Diferença PIS', 'cof_dif': 'Vlr Diferença Cofins',
           'pis_tot': 'Vlr Total PIS Recuperar', 'cof_tot': 'Vlr Total Cofins Recuperar', 'periodo': 'Período',
           'tipo': 'CFOP Faturamento'}
# A Base traz a devolução com valor positivo e "CFOP Faturamento" = "Devolução Faturamento": ela é abatida
# (conferido em 24/11/2026: líquido = valor usado na análise e conferido pela revisão independente).
DEVOLUCAO = 'devolu'
CENT = Decimal('0.01')
D0 = Decimal(0)


def corte_padrao(hoje=None):
    hoje = hoje or date.today()
    return f'{hoje.year - 5}{hoje.month:02d}'


def _dec(v):
    if v is None or v == '':
        return Decimal(0)
    try:
        return Decimal(str(v))
    except ArithmeticError:
        return Decimal(0)


def _comp(v):
    """AAAAMM a partir de data, texto dd/mm/aaaa ou aaaa-mm-dd."""
    if hasattr(v, 'year'):
        return f'{v.year}{v.month:02d}'
    s = str(v or '').strip()
    if len(s) >= 10 and s[2] == '/' and s[5] == '/':
        return s[6:10] + s[3:5]
    if len(s) >= 7 and s[4] == '-':
        return s[:4] + s[5:7]
    return ''


def ler_base(caminho):
    import openpyxl
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    try:
        nome = 'Base' if 'Base' in wb.sheetnames else ('Base1' if 'Base1' in wb.sheetnames else None)
        if not nome:
            return None, 'aba Base ausente'
        ws = wb[nome]
        ws.reset_dimensions()
        linhas = ws.iter_rows(values_only=True)
        cab = [str(c).strip() if c is not None else '' for c in next(linhas, [])]
        faltam = [c for c in COLUNAS.values() if c not in cab]
        if faltam:
            return None, 'colunas ausentes: ' + ', '.join(faltam)
        idx = {k: cab.index(v) for k, v in COLUNAS.items()}
        return [{k: r[i] if i < len(r) else None for k, i in idx.items()} for r in linhas if r and any(r)], nome
    finally:
        wb.close()


CODIGOS = {'PIS': ('6912', '8109'), 'COFINS': ('5856', '2172')}
REGISTRO = {'PIS': 'M200', 'COFINS': 'M600'}
RX_EFD = re.compile(r'_(\d{14})')
CAMPOS = ('principal', 'selic', 'indebito_pagamento', 'repercussao', 'selic_repercussao', 'recomposicao_escritural',
          'parcelado', 'reducao_debito_nao_pago', 'a_identificar', 'repercussao_sem_fator')


def _f(d):
    return float(Decimal(str(d)).quantize(CENT, ROUND_HALF_UP))



def confronto_mensal_024(bases, apuracao):
    """Recalcula a exclusão simultânea em grupo homogêneo, após conciliar M210 e M610.

    bases contém as parcelas originais comuns às duas contribuições. apuracao contém,
    por tributo, (base após ajustes, alíquota em %, contribuição apurada antes dos créditos).
    Não substitui a carteira nem autoriza atualização sobre crédito escritural.
    """
    if set(apuracao) != {'PIS', 'COFINS'} or not bases:
        raise ValueError('Faltam os dois registros de apuração ou o recorte da 024.')
    centavos = lambda valor: valor.quantize(CENT, ROUND_HALF_UP)
    base = sum((Decimal(str(v)) for v in bases), D0)
    taxas, debitos = {}, {}
    for tributo, valores in apuracao.items():
        bc, taxa, debito = (Decimal(str(v)) for v in valores)
        if (bc != base or base <= 0 or taxa <= 0 or
                centavos(bc * taxa / 100) != debito):
            raise ValueError('Base, alíquota ou débito não conciliado com o bloco M.')
        taxas[tributo], debitos[tributo] = taxa, debito
    revista = base - sum(debitos.values())
    if revista < 0:
        raise ValueError('Base revista negativa.')
    return {t: (debitos[t], centavos(revista * taxas[t] / 100),
                debitos[t] - centavos(revista * taxas[t] / 100)) for t in taxas}


def segregar(por, recolher, quitacao, origens):
    """Segrega a redução da 024 pela forma de extinção do débito (ADR 0001).

    por:      {(tributo, AAAAMM): {'principal': Decimal, 'atualizado': Decimal}} (diferença e Total a Recuperar da 024)
    recolher: {(tributo, AAAAMM): valor a recolher no bloco M}
    quitacao: {(tributo, AAAAMM): {'pago', 'compensado', 'parcelado', 'aberto', 'comp_por_doc'}}
    origens:  {número do PER/DCOMP: natureza do crédito de origem}
    Invariante: indébito de pagamento + DCOMP + parcelado + débito não pago + a identificar + recomposição = principal.
    """
    tot = {k: D0 for k in CAMPOS}
    dcomp, comps, saldo = {}, [], {}

    def formas(chave, valor, fator, linha, repercussao):
        """Distribui `valor` (redução do que havia a recolher) pela extinção de R; Selic só no que foi pago em DARF."""
        if valor <= 0:
            return
        qd = quitacao.get(chave) or {}
        partes = {k: Decimal(str(max(float(qd.get(k) or 0), 0))) for k in ('pago', 'compensado', 'parcelado', 'aberto')}
        base = sum(partes.values(), D0)
        if base <= 0:                                      # sem quitação identificada: não se presume pagamento
            tot['a_identificar'] += valor
            linha['a_identificar'] += valor
            return
        pago = valor * partes['pago'] / base
        selic = pago * (fator - 1) if fator is not None and fator > 1 else D0
        for alvo in (tot, linha):
            alvo['indebito_pagamento'] += pago
            alvo['selic'] += selic
        if repercussao:
            tot['selic_repercussao'] += selic
            if fator is None and pago > 0:          # competência sem fator na 024: Selic a calcular, não presumida
                tot['repercussao_sem_fator'] += pago
        comp = valor * partes['compensado'] / base
        if comp > 0:
            docs = {str(k): Decimal(str(v)) for k, v in (qd.get('comp_por_doc') or {}).items() if float(v or 0) > 0}
            soma_docs = sum(docs.values(), D0)
            for doc, v in (docs.items() if soma_docs > 0 else [('', Decimal(1))]):
                nat = origens.get(doc) or 'origem não identificada'
                parte = comp * (v / soma_docs if soma_docs > 0 else 1)
                dcomp[nat] = dcomp.get(nat, D0) + parte
                linha['dcomp'] += parte
        for k, campo in (('parcelado', 'parcelado'), ('aberto', 'reducao_debito_nao_pago')):
            v = valor * partes[k] / base
            tot[campo] += v
            linha[campo] += v

    # o saldo recomposto percorre todo o bloco M do tributo, inclusive competências sem linha na 024
    tributos = {t for t, _ in por}
    chaves = set(por) | {k for k in recolher if k[0] in tributos}
    for chave in sorted(chaves, key=lambda k: (k[1], k[0])):
        trib, comp = chave
        x = por.get(chave) or {'principal': D0, 'atualizado': D0}
        delta, atual = x['principal'], x['atualizado']
        fator = (atual / delta) if delta else None
        linha = {k: D0 for k in ('indebito_pagamento', 'selic', 'dcomp', 'parcelado', 'reducao_debito_nao_pago',
                                 'a_identificar', 'recomposicao', 'repercussao')}
        tot['principal'] += delta
        r = recolher.get(chave)
        if r is None:                                      # sem bloco M da competência: não se presume pagamento
            if delta > 0:
                tot['a_identificar'] += delta
                linha['a_identificar'] += delta
            else:
                tot['recomposicao_escritural'] += delta
                linha['recomposicao'] += delta
        else:
            r = Decimal(str(max(float(r), 0)))
            direto = min(max(delta, D0), r)
            formas(chave, direto, fator, linha, False)
            e = delta - direto
            # repercussão: o saldo recomposto antes desta competência absorve o que ainda restou a recolher
            disp, resto = saldo.get(trib, D0), r - direto
            u = min(disp, resto) if disp > 0 and resto > 0 else D0
            if u > 0:
                tot['repercussao'] += u
                linha['repercussao'] += u
                tot['recomposicao_escritural'] -= u
                saldo[trib] = disp - u
                formas(chave, u, fator, linha, True)
            tot['recomposicao_escritural'] += e
            linha['recomposicao'] += e
            saldo[trib] = saldo.get(trib, D0) + e
        if chave not in por and not any(linha.values()):
            continue
        comps.append(dict(tributo=trib, competencia=comp, principal=_f(delta),
                          fator=float(fator.quantize(Decimal('0.0001'))) if fator is not None else None,
                          a_recolher=None if recolher.get(chave) is None else round(float(recolher[chave]), 2),
                          **{k: _f(v) for k, v in linha.items()}))
    out = {k: _f(v) for k, v in tot.items()}
    out['dcomp'] = {k: _f(v) for k, v in sorted(dcomp.items())}
    out['valor_linha'] = _f(tot['principal'] + tot['selic'])
    return {'totais': out, 'competencias': comps}


def _bloco_m(diag):
    """{(tributo, AAAAMM): VL_TOT_CONT_REC} da última EFD-Contribuições de cada competência."""
    base = diag / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'
    out = {}
    try:
        import pandas as pd
    except ImportError:
        return out
    for trib, reg in REGISTRO.items():
        arq = base / f'{reg}.parquet'
        if not arq.is_file():
            continue
        df = pd.read_parquet(arq, columns=['arquivo', 'competencia', 'VL_TOT_CONT_REC'])
        df['_ts'] = df['arquivo'].astype(str).map(lambda a: (RX_EFD.findall(a) or [''])[-1])
        for comp, g in df.groupby('competencia'):
            ult = g[g['_ts'] == g['_ts'].max()]
            out[(trib, str(comp).replace('-', '')[:6])] = float(
                pd.to_numeric(ult['VL_TOT_CONT_REC'], errors='coerce').fillna(0).sum())
    return out


def _quitacao(pasta):
    """{(tributo, AAAAMM): forma de extinção} de `1. Documentos/Dados/debitos_quitacao.json` (papel da Central)."""
    arq = Path(pasta) / '1. Documentos' / 'Dados' / 'debitos_quitacao.json'
    out = {}
    try:
        linhas = (json.loads(arq.read_text(encoding='utf-8')).get('linhas') or []) if arq.is_file() else []
    except (OSError, ValueError, AttributeError):
        return out
    for x in linhas:
        trib = next((t for t, cods in CODIGOS.items() if str(x.get('codigo')) in cods), None)
        if not trib:
            continue
        k = (trib, str(x.get('pa') or '').replace('-', '')[:6])
        acc = out.setdefault(k, {'pago': 0.0, 'compensado': 0.0, 'parcelado': 0.0, 'aberto': 0.0, 'comp_por_doc': {}})
        for c in ('pago', 'compensado', 'parcelado'):
            acc[c] += float(x.get(c) or 0)
        acc['aberto'] += max(float(x.get('aberto') or 0), 0)
        for doc, v in (x.get('comp_por_doc') or {}).items():
            acc['comp_por_doc'][str(doc)] = acc['comp_por_doc'].get(str(doc), 0.0) + float(v or 0)
    return out


def _origens(pasta):
    """{número do PER/DCOMP: natureza do crédito de origem} de `perdcomp_origem_credito.json`."""
    arq = Path(pasta) / '1. Documentos' / 'Dados' / 'perdcomp_origem_credito.json'
    try:
        d = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    except (OSError, ValueError):
        return {}
    d = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [])
    return {str(x.get('numero')): str(x.get('tipo_credito') or '') for x in d if isinstance(x, dict) and x.get('numero')}


def apurar(pasta_cliente, corte=None):
    diag = Path(pasta_cliente) / '2. Diagnóstico'
    corte = corte or corte_padrao()
    c = localizar(diag, '024')
    if c is None or c.vazia:
        return dict(estado='SEM_FONTE', motivo='024 ausente' if c is None else '024 vazia', corte=corte)
    linhas, aba = ler_base(c.abrir)
    if linhas is None:
        return dict(estado='SEM_FONTE', motivo=aba, corte=corte, arquivo=c.caminho.name)
    por, trib = {}, {}
    for r in linhas:
        comp = _comp(r['periodo'])
        if not comp or comp < corte:
            continue
        p = por.setdefault(comp, dict(principal=Decimal(0), atualizado=Decimal(0), linhas=0,
                                      dev_principal=Decimal(0), dev_atualizado=Decimal(0)))
        sinal = -1 if DEVOLUCAO in str(r['tipo'] or '').lower() else 1
        pr, at = _dec(r['pis_dif']) + _dec(r['cof_dif']), _dec(r['pis_tot']) + _dec(r['cof_tot'])
        p['principal'] += sinal * pr
        p['atualizado'] += sinal * at
        if sinal < 0:
            p['dev_principal'] += pr
            p['dev_atualizado'] += at
        p['linhas'] += 1
        for t, dif, tot in (('PIS', 'pis_dif', 'pis_tot'), ('COFINS', 'cof_dif', 'cof_tot')):
            x = trib.setdefault((t, comp), {'principal': Decimal(0), 'atualizado': Decimal(0)})
            x['principal'] += sinal * _dec(r[dif])
            x['atualizado'] += sinal * _dec(r[tot])
    q = lambda d: float(d.quantize(CENT, ROUND_HALF_UP))
    comps = []
    for comp in sorted(por):
        p = por[comp]
        comps.append(dict(competencia=comp, principal=q(p['principal']), atualizado_pool=q(p['atualizado']),
                          atualizacao_pool=q(p['atualizado'] - p['principal']), linhas=p['linhas'],
                          fator=float((p['atualizado'] / p['principal']).quantize(Decimal('0.0001')))
                          if p['principal'] else None))
    soma = lambda campo: sum((por[k][campo] for k in por), Decimal(0))
    principal, atualizado = soma('principal'), soma('atualizado')
    seg = segregar(trib, _bloco_m(diag), _quitacao(pasta_cliente), _origens(pasta_cliente))
    return dict(estado='APURADO' if comps else 'SEM_OCORRENCIA', corte=corte, arquivo=c.caminho.name,
                pasta=c.pasta or '.', aba=aba,
                regra='ADR 0001: valor da linha = principal + Selic só do indébito de pagamento efetivo',
                valor_principal=q(principal), selic=seg['totais']['selic'], valor_linha=seg['totais']['valor_linha'],
                valor_atualizado_pool=q(atualizado), atualizacao_pool=q(atualizado - principal),
                devolucoes=dict(principal=q(soma('dev_principal')), atualizado_pool=q(soma('dev_atualizado'))),
                segregacao=seg['totais'], competencias=comps, competencias_segregadas=seg['competencias'])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('pasta')
    ap.add_argument('--corte', default='')
    ap.add_argument('--saida', default='')
    a = ap.parse_args(argv)
    try:
        r = apurar(a.pasta, a.corte or None)
    except (OSError, ValueError, KeyError) as erro:
        print(f'[ERRO] 024: {type(erro).__name__}: {erro}')
        return 1
    destino = Path(a.saida) if a.saida else (Path(a.pasta) / '2. Diagnóstico' / '_Análise das consultas' / '_base'
                                              / 'saidas' / '024_principal_atualizado.json')
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    if r['estado'] == 'APURADO':
        g = r['segregacao']
        print(f"024 desde {r['corte']}: principal {r['valor_principal']:.2f} · Selic permitida {r['selic']:.2f} · "
              f"valor da linha {r['valor_linha']:.2f} (ADR 0001) · {len(r['competencias'])} competências")
        print(f"  indébito de pagamento {g['indebito_pagamento']:.2f} (repercussão {g['repercussao']:.2f}) · recomposição "
              f"escritural {g['recomposicao_escritural']:.2f} · DCOMP {sum(g['dcomp'].values()):.2f} · parcelado "
              f"{g['parcelado']:.2f} · débito não pago {g['reducao_debito_nao_pago']:.2f} · a identificar "
              f"{g['a_identificar']:.2f} · Total a Recuperar do pool (referência) {r['valor_atualizado_pool']:.2f}")
    print(f"ESTADO: {r['estado']}" + (f" · {r.get('motivo')}" if r.get('motivo') else '') + f' (gravado em {destino.name})')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
