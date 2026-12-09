# -*- coding: utf-8 -*-
"""Perfil econômico-financeiro pelo ECD da base (Diego, 25/11/2026: inteligência financeira).

Uso:  python -I -X utf8 perfil_financeiro.py "<pasta do cliente>"
Lê `_base/sped/ecd` (I050 plano, I155 saldos, I355 resultado antes do encerramento) e grava
`_Análise das consultas/perfil_financeiro.json` e `.md`, por ano civil:

  dívida bancária no início e no fim (passivo: empréstimo, financiamento, capital de giro, BNDES/FINAME, conta garantida,
  arrendamento, CCB, desconto e antecipação de recebíveis), despesas financeiras bancárias (resultado devedor: juros,
  encargos, IOF, tarifas), custo implícito = despesas financeiras bancárias / dívida bancária média, disponibilidades
  (caixa, bancos, aplicações), passivos tributários no balanço, juros e multas sobre tributos, receita e resultado
  aproximados pelas contas de resultado.

Classificação pela descrição da conta: aproximada por natureza. Cada conta usada é listada com o valor para o analista
conferir; nenhum indicador sem base vira número (dívida média zero = custo não identificável). Não inventa taxa.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

ANALISE = Path('2. Diagnóstico') / '_Análise das consultas'
RX_DIVIDA = re.compile(r'EMPREST|FINANCIAM|CAPITAL DE GIRO|BNDES|FINAME|CONTA GARANTIDA|LEASING|ARRENDAMENTO MERC|'
                       r'CEDULA DE CREDITO|\bCCB\b|DESCONTO DE (DUPLICATA|TITULO)|ANTECIPACAO DE (RECEBIVE|CARTAO)')
RX_NAO_DIVIDA = re.compile(r'JUROS A (APROPRIAR|PAGAR)|ENCARGOS A APROPRIAR|SOCIO|COLIGAD|CONTROLAD|PARTES RELAC')
RX_DESP_FIN = re.compile(r'JUROS|ENCARGOS FINANC|DESPESAS? FINANCEIRA|DESPESAS? BANCARIA|TARIFA|\bIOF\b|DESCONTO DE (DUPLICATA|TITULO)')
RX_NAO_FINANCEIRA = re.compile(r'CAPITAL PROPRIO|COMISS|ADM(INISTRA)?\S*\s*(DE\s*)?CART|MDR')   # JCP e custo de venda por cartão
RX_TRIB = re.compile(r'TRIBUT|IMPOST|MULTA|INSS|ICMS|\bPIS\b|COFINS|IRPJ|CSLL|\bISS\b|PARCELAMENTO|RECEITA FEDERAL|FISC')
RX_DISP = re.compile(r'^CAIXA|BANCO|APLICAC|DISPONIB|NUMERARIO')
RX_PASSIVO_TRIB = re.compile(r'A RECOLHER|PARCELAMENTO|IMPOST|TRIBUT|INSS|ICMS|\bPIS\b|COFINS|IRPJ|CSLL|\bISS\b|IRRF')
RX_RECEITA = re.compile(r'RECEITA|VENDA|FATURAMENTO')
RX_DEDUCAO = re.compile(r'DEDU|DEVOL|CANCEL|ABATIM|\(-\)|IMPOSTOS? S/? ?VENDA')


def norm(s):
    return unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()


def _assinado(v, dc, natural):
    v = float(str(v or 0).replace(',', '.'))
    return v if (dc or natural) == natural else -v


def calcular(pasta: Path) -> dict:
    import duckdb
    base = Path(pasta) / ANALISE / '_base' / 'sped' / 'ecd'
    faltam = [t for t in ('I050', 'I155', 'I355') if not (base / f'{t}.parquet').is_file()]
    if faltam:
        return {'versao': 1, 'estado': 'sem_fonte', 'motivo': f'ECD sem {", ".join(faltam)} na base', 'anos': {}}
    con = duckdb.connect()
    plano = {(a, c): (norm(n), nat) for a, c, n, nat in con.execute(
        f"select arquivo, COD_CTA, CTA, COD_NAT from read_parquet('{base / 'I050.parquet'}') where IND_CTA = 'A'").fetchall()}
    saldos = con.execute(f"""select arquivo, competencia, COD_CTA, VL_SLD_INI, IND_DC_INI, VL_SLD_FIN, IND_DC_FIN
                             from read_parquet('{base / 'I155.parquet'}')""").fetchall()
    result = con.execute(f"select arquivo, competencia, COD_CTA, VL_CTA, IND_DC from read_parquet('{base / 'I355.parquet'}')").fetchall()
    anos = {}

    def ano(a):
        return anos.setdefault(a, {'divida_inicio': {}, 'divida_fim': {}, 'disp_fim': {}, 'passivo_trib_fim': {},
                                   'desp_fin': {}, 'juros_multas_trib': {}, 'receita': {}, 'deducoes': {}, 'resultado': 0.0,
                                   'primeira': None, 'ultima': None})
    # saldos patrimoniais: início = primeiro mês do ano; fim = último mês do ano
    for arq, comp, cod, vi, dci, vf, dcf in saldos:
        nome, nat = plano.get((arq, cod), ('', ''))
        if nat not in ('01', '02') or not nome:
            continue
        y = ano(comp[:4])
        y['primeira'] = min(y['primeira'] or comp, comp)
        y['ultima'] = max(y['ultima'] or comp, comp)
    for arq, comp, cod, vi, dci, vf, dcf in saldos:
        nome, nat = plano.get((arq, cod), ('', ''))
        if nat not in ('01', '02') or not nome:
            continue
        y = anos[comp[:4]]
        chave = f'{cod} {nome[:60]}'
        if nat == '02' and RX_DIVIDA.search(nome) and not RX_NAO_DIVIDA.search(nome):
            if comp == y['primeira']:
                y['divida_inicio'][chave] = _assinado(vi, dci, 'C')
            if comp == y['ultima']:
                y['divida_fim'][chave] = _assinado(vf, dcf, 'C')
        elif nat == '02' and RX_PASSIVO_TRIB.search(nome) and comp == y['ultima']:
            y['passivo_trib_fim'][chave] = _assinado(vf, dcf, 'C')
        elif nat == '01' and RX_DISP.search(nome) and comp == y['ultima']:
            y['disp_fim'][chave] = _assinado(vf, dcf, 'D')
    # resultado: soma dos encerramentos do ano (trimestral ou anual)
    for arq, comp, cod, v, dc in result:
        nome, nat = plano.get((arq, cod), ('', ''))
        if not nome:
            continue
        y = ano(comp[:4])
        valor_d = _assinado(v, dc, 'D')                                     # despesa positiva
        y['resultado'] -= valor_d                                           # receita (C) aumenta o resultado
        chave = f'{cod} {nome[:60]}'
        if valor_d > 0 and RX_DESP_FIN.search(nome) and not RX_NAO_FINANCEIRA.search(nome):
            alvo = 'juros_multas_trib' if RX_TRIB.search(nome) else 'desp_fin'
            y[alvo][chave] = y[alvo].get(chave, 0.0) + valor_d
        elif valor_d < 0 and RX_RECEITA.search(nome) and not RX_DEDUCAO.search(nome) and 'FINANC' not in nome:
            y['receita'][chave] = y['receita'].get(chave, 0.0) - valor_d
        elif valor_d > 0 and RX_DEDUCAO.search(nome) and RX_RECEITA.search(nome):
            y['deducoes'][chave] = y['deducoes'].get(chave, 0.0) + valor_d
    saida = {}
    for a, y in sorted(anos.items()):
        di, df = sum(y['divida_inicio'].values()), sum(y['divida_fim'].values())
        desp = sum(y['desp_fin'].values())
        media = (di + df) / 2
        saida[a] = {
            'periodo': f"{y['primeira'] or '?'} a {y['ultima'] or '?'}",
            'divida_bancaria_inicio': round(di, 2), 'divida_bancaria_fim': round(df, 2),
            'despesas_financeiras_bancarias': round(desp, 2),
            'custo_implicito_anual': round(desp / media, 4) if media > 0 else None,
            'disponibilidades_fim': round(sum(y['disp_fim'].values()), 2),
            'passivos_tributarios_fim': round(sum(y['passivo_trib_fim'].values()), 2),
            'juros_multas_tributarios': round(sum(y['juros_multas_trib'].values()), 2),
            'receita_aproximada': round(sum(y['receita'].values()), 2),
            'resultado_aproximado': round(y['resultado'], 2),
            'contas': {k: {c: round(v, 2) for c, v in sorted(y[k].items(), key=lambda x: -abs(x[1]))[:15]}
                       for k in ('divida_fim', 'desp_fin', 'passivo_trib_fim', 'juros_multas_trib', 'disp_fim')}}
    return {'versao': 1, 'estado': 'calculado' if saida else 'sem_ocorrencia', 'anos': saida,
            'limitacoes': ['Classificação pela descrição da conta (conferir as contas listadas).',
                           'Custo implícito inclui tarifas e IOF e usa a média simples dos saldos do ano.',
                           'Receita e resultado aproximados pelas contas de resultado antes do encerramento.']}


def markdown(r: dict) -> str:
    if r.get('estado') != 'calculado':
        return f"# Perfil financeiro\n\n{r.get('motivo') or 'Sem dados de ECD suficientes.'}\n"
    br = lambda v: '—' if v is None else f'R$ {v:,.2f}'.replace(',', '§').replace('.', ',').replace('§', '.')
    pct = lambda v: 'não identificável' if v is None else f'{v:.2%}'.replace('.', ',')
    linhas = ['# Perfil econômico-financeiro (ECD)', '',
              '| Ano | Dívida bancária (fim) | Despesas financeiras | Custo implícito | Disponível (fim) | Passivo tributário (fim) | Receita (aprox.) | Resultado (aprox.) |',
              '|---|---|---|---|---|---|---|---|']
    for a, y in r['anos'].items():
        linhas.append(f"| {a} | {br(y['divida_bancaria_fim'])} | {br(y['despesas_financeiras_bancarias'])} | "
                      f"{pct(y['custo_implicito_anual'])} | {br(y['disponibilidades_fim'])} | {br(y['passivos_tributarios_fim'])} | "
                      f"{br(y['receita_aproximada'])} | {br(y['resultado_aproximado'])} |")
    linhas += ['', 'Limitações: ' + ' '.join(r['limitacoes']), '']
    return '\n'.join(linhas)


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 1:
        print(__doc__)
        return 1
    pasta = Path(a[0])
    r = calcular(pasta)
    destino = pasta / ANALISE
    destino.mkdir(parents=True, exist_ok=True)
    (destino / 'perfil_financeiro.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    (destino / 'perfil_financeiro.md').write_text(markdown(r), encoding='utf-8')
    print(f"Perfil financeiro: {r['estado']}; anos {', '.join(r['anos']) or '—'}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
