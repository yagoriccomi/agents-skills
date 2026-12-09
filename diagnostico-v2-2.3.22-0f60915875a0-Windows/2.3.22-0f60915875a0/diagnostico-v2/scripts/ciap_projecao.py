"""Projeção do CIAP por bem (LC 87/96, art. 20, § 5º), para recortes do cliente.

Uso típico dentro de recortes.py:

    from ciap_projecao import projetar, carregar_fatores
    fatores = carregar_fatores(caminho_json)          # {'AAAA-MM': fator}
    r = projetar(bens, fatores, corte='2026-11')      # bens = [{'id', 'entrada', 'icms', 'baixa'?}]

Regras aplicadas (sem escolher alíquota: o ICMS de cada bem vem do recorte, com a premissa justificada):
- 1/48 por mês, a primeira fração no mês da entrada (art. 20, § 5º, I).
- Parcela do mês = ICMS/48 × fator CIAP da competência (art. 20, § 5º, II e III), arredondada por mês.
- Alienação antes de 48 meses: sem parcela a partir do mês da baixa (art. 20, § 5º, V).
- Três blocos separados: até o corte com fator disponível; até o corte com fator pendente
  (projetado, origem informada); após o corte, potencial BRUTO pelas parcelas restantes
  (nunca por diferença entre ICMS total e acumulado, que carregaria as reduções passadas).
"""
from __future__ import annotations
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

C = Decimal('0.01')


def _r(v):
    return Decimal(v).quantize(C, rounding=ROUND_HALF_UP)


def _mes(ym, n):
    a, m = map(int, ym.split('-'))
    t = a * 12 + (m - 1) + n
    return f'{t // 12:04d}-{t % 12 + 1:02d}'


def carregar_fatores(arquivo, chave='fatores'):
    dados = json.loads(Path(arquivo).read_text(encoding='utf-8-sig'))
    fatores = dados[chave] if chave in dados else dados
    for k, v in fatores.items():
        if len(k) != 7 or k[4] != '-' or not (0 <= float(v) <= 1):
            raise ValueError(f'Fator CIAP inválido: {k}={v} (esperado AAAA-MM com índice entre 0 e 1)')
    return {k: Decimal(str(v)) for k, v in fatores.items()}


def fator_projetado(fatores, ultimos=12):
    """Média simples dos últimos `ultimos` fatores disponíveis; devolve (fator, origem)."""
    meses = sorted(fatores)[-ultimos:]
    if not meses:
        raise ValueError('Sem fator CIAP para projetar')
    f = sum(fatores[m] for m in meses) / len(meses)
    return f, f'média dos fatores de {meses[0]} a {meses[-1]} ({len(meses)} meses)'


def projetar(bens, fatores, corte, projecao=None):
    """bens: [{'id', 'entrada': 'AAAA-MM', 'icms': Decimal, 'baixa': 'AAAA-MM' | None}]
    corte: último mês incluído no "até o corte" (mês solicitado ou o corrente).
    projecao: (fator, origem) para meses sem índice até o corte; padrão: média dos últimos 12.
    """
    if projecao is None:
        projecao = fator_projetado(fatores)
    fp, origem = Decimal(str(projecao[0])), projecao[1]
    ultimo_fator = max(fatores) if fatores else None
    saida = []
    for b in bens:
        icms = Decimal(str(b['icms']))
        parcela = icms / 48
        meses = [_mes(b['entrada'], i) for i in range(48)]
        baixa = b.get('baixa')
        if baixa:
            meses = [m for m in meses if m < baixa]
        disp = pend = Decimal(0)
        n_disp = n_pend = 0
        detalhe, sem_fator = [], []
        for m in meses:
            if m > corte:
                continue
            if m in fatores:
                v = _r(parcela * fatores[m]); disp += v; n_disp += 1
                detalhe.append({'mes': m, 'fator': float(fatores[m]), 'parcela': float(v), 'bloco': 'disponivel'})
            else:
                v = _r(parcela * fp); pend += v; n_pend += 1; sem_fator.append(m)
                detalhe.append({'mes': m, 'fator': float(fp), 'parcela': float(v), 'bloco': 'fator_pendente'})
        restantes = [m for m in meses if m > corte]
        apos = _r(parcela * len(restantes))
        saida.append({'id': b['id'], 'entrada': b['entrada'], 'icms': _r(icms), 'parcela_bruta': _r(parcela),
                      'ate_corte_fator_disponivel': _r(disp), 'parcelas_fator_disponivel': n_disp,
                      'ate_corte_fator_pendente': _r(pend), 'meses_fator_pendente': sem_fator,
                      'apos_corte_bruto': apos, 'parcelas_apos_corte': len(restantes),
                      'baixa': baixa, 'detalhe': detalhe})
    totais = {k: _r(sum(x[k] for x in saida)) for k in ('icms', 'ate_corte_fator_disponivel', 'ate_corte_fator_pendente', 'apos_corte_bruto')}
    return {'corte': corte, 'ultimo_fator': ultimo_fator, 'fator_projetado': float(fp), 'origem_fator_projetado': origem,
            'bens': saida, 'totais': totais}


if __name__ == '__main__':
    # Autoteste com dados fictícios.
    f = {f'2025-{m:02d}': Decimal('1') for m in range(1, 13)}
    f['2025-06'] = Decimal('0.5')
    r = projetar([{'id': 'X', 'entrada': '2025-01', 'icms': Decimal('4800')}], f, '2026-02', (Decimal('1'), 'teste'))
    b = r['bens'][0]
    assert b['ate_corte_fator_disponivel'] == Decimal('1150.00'), b   # 11×100 + 50
    assert b['ate_corte_fator_pendente'] == Decimal('200.00') and b['meses_fator_pendente'] == ['2026-01', '2026-02']
    assert b['apos_corte_bruto'] == Decimal('3400.00') and b['parcelas_apos_corte'] == 34
    r2 = projetar([{'id': 'Y', 'entrada': '2025-01', 'icms': Decimal('4800'), 'baixa': '2025-04'}], f, '2026-02', (Decimal('1'), 't'))
    assert r2['bens'][0]['ate_corte_fator_disponivel'] == Decimal('300.00') and r2['bens'][0]['apos_corte_bruto'] == 0
    print('ciap_projecao: autoteste OK')
