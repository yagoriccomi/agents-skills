# -*- coding: utf-8 -*-
"""Análise econômica de tese tributária controvertida (Diego, 25/11/2026). Cálculo determinístico; premissas do analista.

Uso:  python -I -X utf8 analise_economica.py "<premissas.json>"   (imprime o resultado em JSON)
Na carteira: `carteira.<id>.analise_economica = {"premissas": {...}}`; o resultado é recalculado aqui (carteira.py).

Premissas (toda taxa e custo com `fonte`; nada é presumido):
  valor_principal                      crédito ou exposição em discussão, sem Selic (R$)
  horizonte_anos                       horizonte da simulação (ex.: 4); não presume duração de processo nem cobrança
  selic_anual        {taxa, fonte}     taxa usada para atualizar crédito e débito (mesma regra para os dois lados)
  custo_capital_anual {taxa, fonte}    custo de capital da empresa (perfil financeiro); null = sem comparação de VPL
  cenarios           [{nome, probabilidade, fracao_recuperada, ano_caixa}]  êxito integral, parcial e perda; somam 1
  perda              {principal_exigivel, multa_percentual, fonte_multa, ano_exigencia}  o que é exigido se perder
                       (crédito já usado e glosado); conservador: sem desconto, pagamento integral, multa legal cheia
  custos             {honorarios_percentual_exito, custas, garantia_percentual_anual, fonte}
  transacao          {elegivel: bool, desconto_percentual, fonte}  só informativo: nunca entra no cenário conservador

Resultado: fluxo por cenário e ano, VPL de cada cenário ao custo de capital, valor esperado ponderado, exposição na perda
(principal + multa + Selic até o ano da exigência), custo efetivo anual equivalente e o cenário conservador. Nada disso
autoriza crédito juridicamente indevido; não homologação provocada ou transação futura não são financiamento garantido.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOL = 0.001


class PremissaInvalida(ValueError):
    pass


def _taxa(d, nome, obrigatoria=True):
    if d is None and not obrigatoria:
        return None
    if not isinstance(d, dict) or not isinstance(d.get('taxa'), (int, float)) or not str(d.get('fonte') or '').strip():
        raise PremissaInvalida(f'{nome} exige taxa numérica e fonte (não se presume taxa)')
    if not -0.5 < d['taxa'] < 2:
        raise PremissaInvalida(f'{nome}: taxa anual fora do razoável ({d["taxa"]}); use fração (0,1225 = 12,25%)')
    return float(d['taxa'])


def validar(p: dict) -> dict:
    if not isinstance(p, dict):
        raise PremissaInvalida('premissas devem ser um objeto')
    v = p.get('valor_principal')
    if not isinstance(v, (int, float)) or v <= 0:
        raise PremissaInvalida('valor_principal positivo obrigatório')
    h = p.get('horizonte_anos')
    if not isinstance(h, int) or not 1 <= h <= 15:
        raise PremissaInvalida('horizonte_anos inteiro entre 1 e 15')
    cen = p.get('cenarios') or []
    if len(cen) < 2:
        raise PremissaInvalida('informe ao menos dois cenários (êxito e perda)')
    if abs(sum(float(c.get('probabilidade', -1)) for c in cen) - 1) > TOL:
        raise PremissaInvalida('probabilidades dos cenários devem somar 1')
    for c in cen:
        if not str(c.get('nome') or '').strip() or not 0 <= float(c.get('fracao_recuperada', -1)) <= 1:
            raise PremissaInvalida('cenário exige nome e fracao_recuperada entre 0 e 1')
        a = c.get('ano_caixa')
        if c['fracao_recuperada'] > 0 and (not isinstance(a, int) or not 0 <= a <= h):
            raise PremissaInvalida(f"cenário {c['nome']}: ano_caixa dentro do horizonte (o momento legal do caixa)")
    perda = p.get('perda') or {}
    if any(c['fracao_recuperada'] == 0 for c in cen):
        if not isinstance(perda.get('principal_exigivel'), (int, float)) or not str(perda.get('fonte_multa') or '').strip():
            raise PremissaInvalida('cenário de perda exige perda.principal_exigivel (0 se nada foi usado) e fonte_multa')
        if not isinstance(perda.get('ano_exigencia'), int) or not 0 <= perda['ano_exigencia'] <= h:
            raise PremissaInvalida('perda.ano_exigencia dentro do horizonte')
    custos = p.get('custos') or {}
    if custos and not str(custos.get('fonte') or '').strip():
        raise PremissaInvalida('custos exigem fonte (contrato, tabela de honorários, custas do tribunal)')
    return {'selic': _taxa(p.get('selic_anual'), 'selic_anual'),
            'capital': _taxa(p.get('custo_capital_anual'), 'custo_capital_anual', obrigatoria=False)}


def calcular(p: dict) -> dict:
    t = validar(p)
    v, h = float(p['valor_principal']), p['horizonte_anos']
    selic, capital = t['selic'], t['capital']
    custos = p.get('custos') or {}
    hon = float(custos.get('honorarios_percentual_exito') or 0)
    custas = float(custos.get('custas') or 0)
    garantia = float(custos.get('garantia_percentual_anual') or 0)
    perda = p.get('perda') or {}
    cenarios = []
    for c in p['cenarios']:
        fluxo = [0.0] * (h + 1)
        fluxo[0] -= custas
        if c['fracao_recuperada'] > 0:
            a = c['ano_caixa']
            bruto = v * c['fracao_recuperada'] * (1 + selic) ** a          # crédito atualizado pela Selic até o caixa
            fluxo[a] += bruto * (1 - hon)
        else:
            a = perda['ano_exigencia']
            principal = float(perda['principal_exigivel'])
            multa = principal * float(perda.get('multa_percentual') or 0)
            fluxo[a] -= (principal * (1 + selic) ** a + multa)          # conservador: sem desconto, pagamento integral
        for ano in range(1, h + 1):                                      # garantia (seguro ou fiança) enquanto discute
            if garantia and ano <= (c.get('ano_caixa') or perda.get('ano_exigencia') or h):
                fluxo[ano] -= v * garantia
        vpl = sum(f / (1 + capital) ** i for i, f in enumerate(fluxo)) if capital is not None else None
        cenarios.append({'nome': c['nome'], 'probabilidade': c['probabilidade'], 'fluxo_por_ano': [round(x, 2) for x in fluxo],
                         'resultado_nominal': round(sum(fluxo), 2), 'vpl': round(vpl, 2) if vpl is not None else None})
    esperado = sum(c['probabilidade'] * c['resultado_nominal'] for c in cenarios)
    vpl_esp = (sum(c['probabilidade'] * c['vpl'] for c in cenarios) if capital is not None else None)
    exposicao = 0.0
    if perda:
        principal = float(perda.get('principal_exigivel') or 0)
        exposicao = principal * (1 + selic) ** int(perda.get('ano_exigencia') or 0) + principal * float(perda.get('multa_percentual') or 0)
    conservador = min(cenarios, key=lambda c: c['resultado_nominal'])
    r = {'versao': 1, 'taxas': {'selic_anual': selic, 'custo_capital_anual': capital},
         'cenarios': cenarios, 'valor_esperado_nominal': round(esperado, 2),
         'vpl_esperado': round(vpl_esp, 2) if vpl_esp is not None else None,
         'exposicao_na_perda': round(exposicao, 2), 'cenario_conservador': conservador['nome'],
         'resultado_conservador': conservador['resultado_nominal'],
         'avisos': ['Simulação com premissas do analista; não presume prazo de processo, cobrança ou desconto.',
                    'Vantagem econômica não autoriza crédito juridicamente indevido.']}
    if capital is None:
        r['avisos'].append('Sem custo de capital comprovado: VPL e comparação com financiamento não calculados.')
    else:
        r['comparacao_financiamento'] = (
            f'Ao custo de capital de {capital:.2%} a.a., o VPL esperado é R$ {vpl_esp:,.2f}; '
            f'na perda, a exposição é R$ {exposicao:,.2f} (principal, multa e Selic, sem desconto).')
    tr = p.get('transacao') or {}
    if tr.get('elegivel'):
        r['transacao_informativa'] = {'desconto_percentual': tr.get('desconto_percentual'), 'fonte': tr.get('fonte'),
                                      'nota': 'fora do cenário conservador; transação futura não é garantida'}
    return r


def resumo(r: dict) -> str:
    if r.get('vpl_esperado') is not None:
        return (f"VPL esperado R$ {r['vpl_esperado']:,.2f} a {r['taxas']['custo_capital_anual']:.2%} a.a.; "
                f"exposição na perda R$ {r['exposicao_na_perda']:,.2f}; conservador ({r['cenario_conservador']}) "
                f"R$ {r['resultado_conservador']:,.2f}")
    return (f"Valor esperado nominal R$ {r['valor_esperado_nominal']:,.2f}; exposição na perda R$ {r['exposicao_na_perda']:,.2f}; "
            'sem custo de capital comprovado')


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 1:
        print(__doc__)
        return 1
    try:
        r = calcular(json.loads(Path(a[0]).read_text(encoding='utf-8-sig')))
    except (OSError, ValueError) as erro:
        print(f'[ERRO] {erro}')
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
