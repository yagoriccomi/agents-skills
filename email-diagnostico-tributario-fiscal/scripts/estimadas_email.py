"""Gera os blocos do e-mail para oportunidades estimadas e "a apurar" (regra de 16/11/2026).

Uso: python -I estimadas_email.py "<pacote da versão do diagnóstico>" [saida.md]

Lê achados.json da versão concluída e escreve, em Markdown:
- Seção 3: total confirmado, quadro e um parágrafo por oportunidade estimada/identificada
  (o que encontramos, quanto pode representar, efeito esperado, o que falta).
- Seção 4: pedidos específicos por nota, período ou documento, com o que será conferido.
Sobrepostas não entram em subtotal conjunto. Não altera o diagnóstico.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path


def reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def valor_texto(a):
    ap = a['apresentacao']
    if ap['classe'] == 'a_apurar':
        return 'valor a apurar'
    t = reais(a['valor'])
    if ap.get('faixa'):
        t += f" (faixa de {reais(ap['faixa'][0])} a {reais(ap['faixa'][1])})"
    return t


def gerar(pacote):
    pacote = Path(pacote)
    meta = json.loads((pacote / 'diagnostico.json').read_text(encoding='utf-8-sig'))
    if meta.get('estado') != 'concluído':
        raise SystemExit('Versão não concluída: use um pacote com estado concluído')
    reg = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))
    itens = [a for a in reg['achados'] if a['status'] == 'pendente'
             and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar')]
    itens.sort(key=lambda a: (a['tipo'] != 'Oportunidade', a['apresentacao']['classe'] != 'estimada', -(a['valor'] or 0)))
    out = []
    conf = reg['totais_por_status']['Oportunidade']
    ap_tot = conf.get('apresentacao', {})
    out.append(f"Total confirmado: {reais(conf['aprovado']['valor'])} ({conf['aprovado']['quantidade']} oportunidade(s) aprovada(s)).")
    if itens:
        n_est = sum(1 for a in itens if a['apresentacao']['classe'] == 'estimada')
        out.append('')
        # Sem subtotal conjunto das estimativas no texto ao cliente: misturaria tese, administrativo e itens sobrepostos.
        out.append(f"**Oportunidades estimadas e identificadas — pendentes de validação ({len(itens)}: {n_est} estimada(s), "
                   f"{len(itens) - n_est} com valor a apurar).** Encontramos indícios concretos que ainda dependem de documentos "
                   f"para confirmação. Os valores abaixo são estimativas, um a um, e não integram o total confirmado.")
        out.append('')
        out.append('| Oportunidade | Período | Valor estimado | Risco | Situação |')
        out.append('|---|---|---|---|---|')
        for a in itens:
            ap = a['apresentacao']
            sit = 'Estimada — pendente de validação' if ap['classe'] == 'estimada' else 'Identificada — valor a apurar'
            out.append(f"| {ap['titulo']} | {ap['periodo']} | {valor_texto(a)} | {ap['grau']} | {sit} |")
        out.append('')
        for a in itens:
            ap = a['apresentacao']
            p = f"- **{ap['titulo']} — {valor_texto(a)}.** {ap['premissa']}"
            for s in ap.get('subtotais') or []:
                p += f" {s['rotulo'][0].upper() + s['rotulo'][1:]}: {reais(s['valor'])}."
            if ap['classe'] == 'a_apurar':
                p += f" O valor depende de: {ap['destrava']}."
            if ap.get('efeito'):
                p += ' ' + ap['efeito']
            sobre = list(ap.get('sobreposicao') or []) + ([ap['sobreposicao_externa']] if ap.get('sobreposicao_externa') else [])
            if sobre:
                p += ' Pode representar o mesmo crédito de outro item (' + '; '.join(sobre) + '); por isso não somamos os dois até a conciliação.'
            p += f" Para confirmar: {ap['pendencia']}"
            out.append(p)
    pedidos = {}
    for a in itens:
        for d in a['apresentacao'].get('documentos') or []:
            pedidos.setdefault(d['documento'], []).append((a['apresentacao']['titulo'], d['conferir']))
    out.append('')
    out.append('**Documentos para confirmar as oportunidades estimadas (seção 4)**')
    out.append('')
    for doc, usos in pedidos.items():
        conferir = '; '.join(dict.fromkeys(c for _, c in usos))
        afeta = '; '.join(dict.fromkeys(t for t, _ in usos))
        out.append(f"- **{doc}.** Vamos conferir: {conferir}. Afeta: {afeta}.")
    if not pedidos:
        out.append('- Nenhum documento adicional para as oportunidades estimadas.')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    texto = gerar(sys.argv[1])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(texto, encoding='utf-8')
    print(texto)
