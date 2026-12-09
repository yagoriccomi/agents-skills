"""Tabela da seção 2 do e-mail (Capacidade de monetização): débitos federais declarados na DCTFWeb,
segregados por grupo, com total do período e média mensal.

Uso: python -I capacidade_monetizacao.py "<pasta do cliente>" [AAAA-MM inicial] [AAAA-MM final]
Sem período: usa os meses do ano mais recente presente em `1. Documentos/Dados/debitos_quitacao.json`.
Saída: tabela Markdown pronta para colar no e-mail (regra do Diego, 18/11/2026), seguida da tabela líquida:
o que sobra a quitar depois das deduções do próprio mês e como foi quitado (DARF ou compensação). É o líquido
que mede quanto crédito cada grupo absorve; o bruto superestima."""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
cliente = Path(sys.argv[1])
dados = json.loads((cliente / '1. Documentos' / 'Dados' / 'debitos_quitacao.json').read_text(encoding='utf-8'))
linhas = [x for x in dados['linhas'] if (x.get('declarado') or 0) > 0]
if len(sys.argv) >= 4:
    ini, fim = sys.argv[2], sys.argv[3]
else:
    ano = max(x['pa'][:4] for x in linhas)
    ini, fim = f'{ano}-01', max(x['pa'] for x in linhas if x['pa'].startswith(ano))
linhas = [x for x in linhas if ini <= x['pa'] <= fim]
meses = len({x['pa'] for x in linhas}) or 1

ORDEM = ['Previdenciário', 'PIS e COFINS', 'IRRF e retenções na fonte', 'IRRF sobre JCP (código 5706)', 'IRPJ e CSLL', 'Outros débitos']


def grupo(x):
    g, cod = x.get('grupo') or '', str(x.get('codigo') or '')
    if cod == '5706':
        return 'IRRF sobre JCP (código 5706)'
    if g == 'Previdenciário':
        return 'Previdenciário'
    if g == 'PIS e COFINS':
        return 'PIS e COFINS'
    if g == 'Retenções na fonte':
        return 'IRRF e retenções na fonte'
    if 'IRPJ' in g or 'CSLL' in g:
        return 'IRPJ e CSLL'
    return 'Outros débitos'


soma = defaultdict(float)
liq = defaultdict(lambda: {'deducoes': 0.0, 'pago': 0.0, 'compensado': 0.0})
for x in linhas:
    soma[grupo(x)] += x['declarado']
    for campo in ('deducoes', 'pago', 'compensado'):
        liq[grupo(x)][campo] += x.get(campo) or 0.0


def brl(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def media(v):
    m = v / meses
    if m == 0:
        return '—'
    if m >= 1_000_000:
        return 'R$ ' + f'{m / 1_000_000:.2f}'.replace('.', ',') + ' mi'
    return f'R$ {round(m / 1000):,} mil'.replace(',', '.')


p = lambda pa: f'{pa[5:]}/{pa[:4]}'
print(f'Débitos declarados na DCTFWeb, {p(ini)} a {p(fim)} ({meses} meses)\n')
print(f'| Grupo | Total em {meses} meses | Média mensal |')
print('|---|---|---|')
total = 0.0
for g in ORDEM:
    if g in ('Outros débitos',) and not soma.get(g):
        continue
    v = soma.get(g, 0.0)
    total += v
    print(f'| {g} | {brl(v)} | {media(v)} |')
print(f'| **Total** | **{brl(total)}** | **{media(total)}** |')

print(f'\nDepois das deduções do próprio mês (o que de fato precisa ser quitado e absorve crédito)\n')
print('| Grupo | A quitar no período | Média mensal | Quitado por DARF | Quitado por compensação |')
print('|---|---|---|---|---|')
tl = td = tc = 0.0
for g in ORDEM:
    if g not in soma and g == 'Outros débitos':
        continue
    a_quitar = max(0.0, soma.get(g, 0.0) - liq[g]['deducoes'])
    tl += a_quitar
    td += liq[g]['pago']
    tc += liq[g]['compensado']
    print(f"| {g} | {brl(a_quitar)} | {media(a_quitar)} | {brl(liq[g]['pago'])} | {brl(liq[g]['compensado'])} |")
print(f'| **Total** | **{brl(tl)}** | **{media(tl)}** | **{brl(td)}** | **{brl(tc)}** |')
