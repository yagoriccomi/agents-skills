"""Gera os blocos do e-mail para oportunidades estimadas e "a apurar" (regra de 16/11/2026).

Uso: python -I estimadas_email.py "<pacote da versão do diagnóstico>" [saida.md] [--sem-conclusao]

Lê achados.json da versão concluída e escreve, em Markdown:
- Seção 3: total confirmado, quadro e um parágrafo por oportunidade estimada/identificada
  (o que encontramos, quanto pode representar, efeito esperado, o que falta).
- Seção 4: pedidos específicos por nota, período ou documento, com o que será conferido. Oportunidade registrada sem
  perspectiva de uso (esforço "registrar e seguir") aparece na seção 3 e não gera pedido ao cliente.
- Antes de tudo, a "Conclusão do diagnóstico" (`conclusao_email.py`), que abre o e-mail: quatro grupos (executável já,
  retificação, documentação, decisão judicial) e os riscos à parte, líquidos de sobreposição (2.3.14).
- Por linha: valor identificado, via de recuperação da carteira (com o uso demonstrado ou o que falta demonstrar) e o
  prazo pela data limite da carteira (2.3.14: nunca "a verificar" genérico nem "prazo não demonstrado" com data limite).
Sobrepostas não entram em subtotal conjunto. Não altera o diagnóstico.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cobertura_email import faixa as faixa_cobertura
import conclusao_email as CONC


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


def frase_perspectiva(d):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _irma import scripts_diagnostico
    scripts_diagnostico('monetizacao.py')
    import monetizacao
    # 2.3.14 (119): a premissa traz "R$ X de outras oportunidades na mesma fila", que é soma de estimativas e reprova
    # como subtotal conjunto; ao parceiro vai só que há outras oportunidades antes na fila, sem o valor somado
    if d.get('premissas') and 'antes deste crédito' in d['premissas']:
        d = dict(d, premissas=d['premissas'].split('; antes deste crédito')[0]
                 + '; depois das demais oportunidades do mesmo tributo na fila de uso')
    return monetizacao.frase(d)


def via_celula(it, a):
    """Coluna da via (2.3.14): a via da carteira, dita pelo nome, e o estado do uso pelos débitos. Nunca só "a verificar"."""
    via = CONC._vias_texto(it, a) or 'via não informada na carteira'
    m = (it.get('perspectiva') or {}).get('monetizacao')
    if m == 'demonstrada':
        return f'{via} — uso demonstrado'
    if m == 'sem_perspectiva':
        return f'{via} — sem uso pelos débitos hoje'
    if m == 'a_verificar':
        return f'{via} — uso pelos débitos ainda não demonstrado'
    return via


def frase_sem_demonstracao(it, a):
    """Perspectiva não demonstrada (2.3.14): a via, o que falta para demonstrar o uso e, sem perspectiva, quando retomar.
    Substitui a frase "Monetização a verificar (prazo não demonstrado)", que repetia o mesmo texto em todo item."""
    d = it.get('perspectiva') or {}
    via = CONC._vias_texto(it, a)
    if d.get('monetizacao') == 'sem_perspectiva':
        return (f"Via: {via or 'não informada na carteira'}; hoje só aumentaria saldo credor"
                + (f" ({d['motivo']})" if d.get('motivo') else '') + f". Retomar se: {d.get('retomar_se') or 'surgir via de uso'}.")
    falta = (d.get('checagem') or d.get('falta_na_outra_via') or '').rstrip('.')
    return f"Via: {via or 'não informada na carteira'}." + (f' Para demonstrar o uso pelos débitos: {falta}.' if falta else '')


def gerar(pacote, conclusao=False):
    """Blocos do e-mail. `conclusao=True` (padrão da linha de comando) põe a "Conclusão do diagnóstico" no topo, pronta
    para abrir o e-mail; a função sem ela devolve só os blocos das seções 3 e 4 (agenda de 90 dias sem outras datas)."""
    pacote = Path(pacote)
    meta = json.loads((pacote / 'diagnostico.json').read_text(encoding='utf-8-sig'))
    if meta.get('estado') != 'concluído':
        raise SystemExit('Versão não concluída: use um pacote com estado concluído')
    reg = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))
    _co, _ = CONC._comunicacao()
    if _co is not None:
        _co.carregar_executivo(reg.get('raiz_cliente'))     # textos executivos de empresa já diagnosticada
    # hipótese juridicamente impedida (25/11/2026) não é oportunidade pendente de validação: fica fora do e-mail
    # 2.3.9 (112): os riscos têm bloco próprio (blocos_riscos) e a impedida vai segregada (bloco_impedidas); aqui só
    # oportunidades, para que nenhum risco apareça numa tabela chamada "Oportunidade"
    titulos = {a['id']: (a.get('apresentacao') or {}).get('titulo') or a['id'] for a in reg['achados']}
    itens = [a for a in reg['achados'] if a['status'] == 'pendente' and a['tipo'] == 'Oportunidade'
             and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar')
             and not (a.get('apresentacao') or {}).get('impedimento')]
    itens.sort(key=lambda a: (a['tipo'] != 'Oportunidade', a['apresentacao']['classe'] != 'estimada', -(a['valor'] or 0)))
    # R26/R27 (Diego, 29/11/2026): oportunidade sem valor não é oportunidade. Com a impossibilidade de estimar demonstrada,
    # vai a um bloco próprio de pendências documentais excepcionais, fora das oportunidades e de qualquer total.
    excepcionais = [a for a in itens if a['apresentacao']['classe'] == 'a_apurar' or a.get('valor') is None]
    itens = [a for a in itens if a not in excepcionais]
    out = []
    aviso = faixa_cobertura(reg)
    if aviso:
        out.append('> ' + aviso)
        out.append('')
    # 2.3.14 (112, reprovação de 28/11/2026): o e-mail abre pela conclusão, gerada da carteira e dos achados
    cart = CONC.carteira_do_pacote(pacote, reg)
    if conclusao:
        out += CONC.gerar_md(reg, cart).rstrip().split('\n') + ['']
    itens_cart = {x.get('id'): x for x in cart.get('itens') or [] if x.get('id')}
    conf = reg['totais_por_status']['Oportunidade']
    ap_tot = conf.get('apresentacao', {})
    # Regra de entrega do Diego (29/11/2026, caso de referência): o total confirmado é o aprovado e pacificado; a tese não
    # pacificada aprovada tem subtotal próprio e nunca entra nele.
    nat = {x['id']: x.get('natureza') or ('nao_pacificado' if x.get('classificacao') == 'Não pacificado' else '')
           for x in list((reg.get('carteira') or {}).get('itens', [])) + list(cart.get('itens') or []) if x.get('id')}
    aprovadas = [a for a in reg['achados'] if a['status'] == 'aprovado' and a['tipo'] == 'Oportunidade'
                 and not (a.get('apresentacao') or {}).get('impedimento')]
    teses = [a for a in aprovadas if nat.get(a['id']) == 'nao_pacificado']
    pacificadas = [a for a in aprovadas if a not in teses]
    v_pac = round(sum(float(a.get('valor') or 0) for a in pacificadas), 2)
    if abs(v_pac + sum(float(a.get('valor') or 0) for a in teses) - float(conf['aprovado']['valor'])) > 0.01:
        v_pac, pacificadas, teses = float(conf['aprovado']['valor']), aprovadas, []      # registro sem carteira: como antes
    out.append(f"Total confirmado: {reais(v_pac)} ({len(pacificadas)} oportunidade(s) aprovada(s), tese pacificada).")
    if teses:
        out.append(f"Teses não pacificadas aprovadas (via judicial; subtotal próprio, fora do total confirmado): "
                   f"{reais(sum(float(a.get('valor') or 0) for a in teses))} ({len(teses)} tese(s)).")
    if itens:
        n_est = sum(1 for a in itens if a['apresentacao']['classe'] == 'estimada')
        out.append('')
        # Sem subtotal conjunto das estimativas no texto ao cliente: misturaria tese, administrativo e itens sobrepostos.
        out.append(f"**Oportunidades estimadas — pendentes de validação documental ({len(itens)}).** Calculamos o valor com "
                   f"as bases que já temos; os documentos pedidos confirmam ou ajustam cada estimativa. Os valores abaixo são "
                   f"estimativas, um a um, e não integram o total confirmado.")
        out.append('')
        # Regra de 18/11/2026: ao cliente, a classificação é "Pacificado" ou "Não pacificado" (vem da carteira do registro).
        # Registro anterior à carteira mantém a coluna de risco, como antes.
        classif = {x['id']: x['classificacao'] for x in (reg.get('carteira') or {}).get('itens', []) if x.get('classificacao')}
        # Regra de 19/11/2026: valor identificado, via de monetização demonstrada e prazo estimado são três informações.
        # Sem soma de estimativas: a via e o prazo vão por linha. Registro anterior à triagem sai como antes.
        persp = {x['id']: x['perspectiva'] for x in (reg.get('carteira') or {}).get('itens', []) if x.get('perspectiva')}
        persp.update({i: x['perspectiva'] for i, x in itens_cart.items() if x.get('perspectiva')})
        out.append(f"| Oportunidade | Período | Valor identificado | {'Classificação' if classif else 'Risco'} | Situação |"
                   + (' Via de monetização | Prazo |' if persp else ''))
        out.append('|---|---|---|---|---|' + ('---|---|' if persp else ''))
        for a in itens:
            ap = a['apresentacao']
            sit = 'Estimada — pendente de validação' if ap['classe'] == 'estimada' else 'Identificada — valor a apurar'
            linha = f"| {ap['titulo']} | {ap['periodo']} | {valor_texto(a)} | {classif.get(a['id']) or ap['grau']} | {sit} |"
            if persp:
                d = persp.get(a['id'])
                it = dict(itens_cart.get(a['id']) or {}, perspectiva=d) if d else (itens_cart.get(a['id']) or {})
                linha += f' {via_celula(it, a)} | {CONC.prazo_texto(it) if it else "—"} |'
            out.append(linha)
        out.append('')
        CO, prazo_de = CONC._comunicacao()
        for a in itens:
            ap = a['apresentacao']
            rotulo = ' (estimativa)' if ap['classe'] == 'estimada' else ''  # cada linha com valor diz que é estimativa
            if CO is not None and CO.valido(a):
                # padrão executivo (29/11/2026): situação identificada e recomendação, os mesmos textos do Painel Final e
                # do Sumário; a premissa técnica fica na fundamentação técnica, no fim do e-mail
                it_c = itens_cart.get(a['id']) or {}
                ex = CO.executivo(a, natureza=it_c.get('natureza', ''), prazo=prazo_de(it_c), titulo=ap['titulo'])
                p = f"- **{ex['titulo']} — {valor_texto(a)}{rotulo}.** Situação identificada: {ex['situacao']} Recomendação: {ex['recomendacao']}"
                sobre = [titulos.get(i) or _trocar_ids(i, titulos) for i in _ids_sobreposicao(ap)]
                if sobre:
                    p += ' Pode representar o mesmo crédito de outro item (' + '; '.join(sobre) + '); por isso não somamos os dois até a conciliação.'
                out.append(p)
                continue
            p = f"- **{ap['titulo']} — {valor_texto(a)}{rotulo}.** {ap['premissa']}"
            for s in ap.get('subtotais') or []:
                p += f" {s['rotulo'][0].upper() + s['rotulo'][1:]}: {reais(s['valor'])}."
            if ap['classe'] == 'a_apurar':
                p += f" O valor depende de: {ap['destrava']}."
            docs_r25 = [d for d in ap.get('documentos') or [] if isinstance(d, dict) and d.get('documento')]
            if docs_r25:      # R25: documento específico e o que faremos ao recebê-lo
                p += ' Documentos: ' + '; '.join(str(d['documento']).rstrip('.') for d in docs_r25) + '.'
                apos = '; '.join(dict.fromkeys(str(d['apos_receber']).strip().rstrip('.') for d in docs_r25 if str(d.get('apos_receber') or '').strip()))
                if apos:
                    p += f' Ao receber, vamos {apos[:1].lower() + apos[1:]}.'
            if ap.get('efeito'):
                p += ' ' + ap['efeito']
            sobre = [titulos.get(i) or _trocar_ids(i, titulos) for i in _ids_sobreposicao(ap)]
            if sobre:      # 2.3.9: pelo título do outro item (o id é interno) e com a lista de {id, tipo} da 2.3.x
                p += ' Pode representar o mesmo crédito de outro item (' + '; '.join(sobre) + '); por isso não somamos os dois até a conciliação.'
            d = persp.get(a['id'])
            if d:
                it = dict(itens_cart.get(a['id']) or {}, perspectiva=d)
                p += ' ' + (frase_perspectiva(d) if d.get('monetizacao') == 'demonstrada' else frase_sem_demonstracao(it, a))
                p += f' Prazo: {CONC.prazo_texto(it)}.'
            if not d or d['esforco'] != 'registrar_e_seguir':      # frente registrada e encerrada não gera pedido de confirmação
                p += f" Para confirmar: {ap['pendencia']}"
            out.append(p)
    if excepcionais:
        out.append('')
        out.append(f"**Pendências documentais excepcionais ({len(excepcionais)}) — não são oportunidades.** Não há base para "
                   f"estimar o valor; ficam fora das oportunidades e de qualquer total até recebermos os documentos abaixo.")
        out.append('')
        for a in excepcionais:
            ap = a['apresentacao']
            docs_r25 = '; '.join(str(d['documento']).rstrip('.') for d in ap.get('documentos') or [] if isinstance(d, dict) and d.get('documento'))
            out.append(f"- **{ap['titulo']}.** {str(ap.get('sem_base_de_calculo') or ap.get('pendencia') or '').strip()}"
                       + (f" Documentos: {docs_r25}." if docs_r25 else ''))
        itens = itens + excepcionais      # os documentos delas entram no pedido da seção 4
    pedidos = {}
    paradas = {x['id'] for x in (reg.get('carteira') or {}).get('itens', [])
               if (x.get('perspectiva') or {}).get('esforco') == 'registrar_e_seguir'}
    for a in itens:
        if a['id'] in paradas:      # sem perspectiva de uso demonstrada: nada se pede ao cliente por esta frente
            continue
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
    out += [''] + bloco_aprovadas(reg) + [''] + blocos_totais(reg) + [''] + blocos_riscos(reg, titulos) + [''] \
        + bloco_impedidas(reg) + [''] + bloco_prazos(pacote, reg, titulos)
    return '\n'.join(out) + '\n'


def _trocar_ids(texto, titulos):
    """Texto livre de sobreposição (sobreposicao_externa): id de achado vira o título; "(ticket NN)" sai (2.3.9, 112)."""
    import re
    t = re.sub(r'\s*\(ticket \d{2}\)', '', str(texto or ''))
    for i in sorted((k for k in titulos if k), key=len, reverse=True):
        if titulos[i] and titulos[i] != i:
            t = re.sub(r'(?<![\w])' + re.escape(i) + r'(?![\w])', f'"{titulos[i]}"', t)
    return t


def _ids_sobreposicao(ap):
    """Ids das relações de sobreposição: lista de {id, tipo} (2.3.x), id solto (forma antiga) e sobreposicao_externa."""
    out = []
    for s in ap.get('sobreposicao') or []:
        i = s.get('id') if isinstance(s, dict) else s
        if i and isinstance(i, str):
            out.append(i)
    if ap.get('sobreposicao_externa'):
        out.append(str(ap['sobreposicao_externa']))
    return list(dict.fromkeys(out))


TIPO_AJUSTE = {'exclusivo': 'contido em outro item ou alternativo a ele: entra só o maior',
               'parcial': 'parte comum com outro item: descontada uma vez'}


def blocos_totais(reg):
    """2.3.9 (112): a mesma totalização do motor, da carteira, do PF e da entrega (bruto → ajustes → líquido)."""
    tz = reg.get('totalizacao') or {}
    titulos = {a['id']: (a.get('apresentacao') or {}).get('titulo') or a['id'] for a in reg.get('achados') or []}
    out = ['**Totais (mesma metodologia da carteira, do PF e da entrega: bruto, ajustes de sobreposição e líquido)**', '']
    for tipo, rot in (('Oportunidade', 'Oportunidades'), ('Risco', 'Riscos')):
        for cl, rcl in (('confirmado', 'confirmado'), ('estimado', 'estimado')):
            x = (tz.get(tipo) or {}).get(cl) or {}
            if not x.get('quantidade'):
                continue
            ajustes = x.get('ajustes') or []
            linha = f"- {rot} — {rcl}: bruto {reais(x['bruto'])}"
            for aj in ajustes:
                mantido = titulos.get(aj.get('mantido'), aj.get('mantido') or '')
                saem = [titulos.get(i, i) for i in aj.get('entre') or [] if i != aj.get('mantido')]
                linha += (f"; ajuste de sobreposição −{reais(aj['valor'])} ({'; '.join(saem)} — "
                          f"{TIPO_AJUSTE.get(aj.get('tipo'), aj.get('tipo') or '')}; mantido: {mantido})")
            linha += f"; **líquido {reais(x['liquido'])}**."
            out.append(linha)
    if len(out) == 2:
        out.append('- Sem valores a totalizar nesta versão.')
    return out


def bloco_aprovadas(reg):
    """2.3.9 (453): a oportunidade aprovada também sai daqui pelo título, para a reconciliação ver todo achado."""
    apr = [a for a in reg['achados'] if a['tipo'] == 'Oportunidade' and a['status'] == 'aprovado'
           and not (a.get('apresentacao') or {}).get('impedimento')]
    out = [f'**Oportunidades aprovadas ({len(apr)})** — compõem o total confirmado.', '']
    if not apr:
        return out + ['- Nenhuma oportunidade aprovada nesta versão.']
    classif = {x['id']: x.get('classificacao') for x in (reg.get('carteira') or {}).get('itens', [])}
    out += ['| Oportunidade | Período | Valor | Classificação |', '|---|---|---|---|']
    for a in sorted(apr, key=lambda a: -(a.get('valor') or 0)):
        ap = a.get('apresentacao') or {}
        out.append(f"| {ap.get('titulo') or a['id']} | {ap.get('periodo') or ''} | {valor_texto(a)} | "
                   f"{classif.get(a['id']) or ap.get('grau') or ''} |")
    return out


def blocos_riscos(reg, titulos):
    """2.3.9 (112): os riscos saem em bloco próprio, um a um, com o efeito da sobreposição; nenhum some."""
    riscos = [a for a in reg['achados'] if a['tipo'] == 'Risco' and a['status'] != 'cancelado'
              and not (a.get('apresentacao') or {}).get('impedimento')]
    out = [f'**Riscos identificados ({len(riscos)})** — estimativas de exposição, pendentes de validação; não são débito '
           'confirmado.', '']
    if not riscos:
        return out + ['- Nenhum risco identificado nesta versão.']
    out += ['| Risco | Período | Valor estimado | Situação |', '|---|---|---|---|']
    for a in sorted(riscos, key=lambda a: -(a.get('valor') or 0)):
        ap = a.get('apresentacao') or {}
        sit = 'Aprovado' if a['status'] == 'aprovado' else (
            'Estimado — pendente de validação' if ap.get('classe') == 'estimada' else 'Identificado — valor a apurar')
        sobre = [titulos.get(i) or _trocar_ids(i, titulos) for i in _ids_sobreposicao(ap)]
        if sobre:
            sit += ' (sobreposto a: ' + '; '.join(sobre) + ')'
        out.append(f"| {ap.get('titulo') or titulos[a['id']]} | {ap.get('periodo') or ''} | {valor_texto(a)} | {sit} |")
    return out


def bloco_impedidas(reg):
    """2.3.9 (112): a hipótese juridicamente impedida aparece segregada, com valor teórico, fora de qualquer total."""
    imp = [a for a in reg['achados'] if (a.get('apresentacao') or {}).get('impedimento') and a['status'] != 'cancelado']
    out = [f'**Hipóteses juridicamente impedidas ({len(imp)})** — valor teórico, fora de qualquer total; só se '
           'perseguem por decisão de litigar.', '']
    if not imp:
        return out + ['- Nenhuma nesta versão.']
    for a in sorted(imp, key=lambda a: -(a.get('valor') or 0)):
        ap = a['apresentacao']
        i = ap.get('impedimento') or {}
        v = reais(a['valor']) + ' (valor teórico, estimativa)' if a.get('valor') is not None else 'valor teórico não apurado'
        out.append(f"- **{ap.get('titulo') or a['id']} — {v}.** Impedimento: {i.get('questao_decidida') or ''}"
                   f"{' (' + i['precedente_ou_norma'] + ')' if i.get('precedente_ou_norma') else ''}.")
    return out


PRAZO_PROXIMO_DIAS = 90


def bloco_prazos(pacote, reg, titulos):
    """2.3.9 (112: o e-mail e o resumo do 98 repetiram a agenda de uma rodada anterior): os prazos saem só da carteira
    do pacote final (item com valor, data limite em até 90 dias da análise e medida do item), nunca de texto anterior."""
    from datetime import date
    cart = json.loads((Path(pacote) / 'carteira.json').read_text(encoding='utf-8-sig')) \
        if (Path(pacote) / 'carteira.json').is_file() else (reg.get('carteira') or {})
    try:
        base = date.fromisoformat(str(cart.get('data_analise') or reg.get('data_analise'))[:10])
    except ValueError:
        base = None
    linhas = []
    achados = {a.get('id'): a for a in reg.get('achados') or []}
    for it in cart.get('itens') or []:
        lim = (it.get('prescricao') or {}).get('data_limite')
        valor = it.get('valor') if isinstance(it.get('valor'), (int, float)) else None
        if not lim or not valor or not base:
            continue
        try:
            d = date.fromisoformat(str(lim)[:10])
        except ValueError:
            continue
        if 0 <= (d - base).days <= PRAZO_PROXIMO_DIAS:
            # 2.3.14: medida pela via da carteira (sem rótulo "Monetização a verificar"); estimativa dita na linha
            medida = (it.get('como') or CONC._vias_texto(it, None) or 'a medida da via do item').rstrip('.')
            classe = it.get('classe') or ((achados.get(it.get('id')) or {}).get('apresentacao') or {}).get('classe')
            qual = 'valor teórico, estimativa de ' if it.get('impedida') else ('estimativa de ' if classe != 'confirmada' else '')
            linhas.append((d, f"- **{d:%d/%m/%Y}** — {titulos.get(it.get('id'), it.get('titulo') or '')} "
                              f"({qual}{reais(valor)}): {medida}."))
    out = ['## Prazos em até 90 dias', '']
    return out + ([t for _, t in sorted(linhas)] or ['- Nenhum item da carteira vence em até 90 dias da análise.'])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if a != '--sem-conclusao']
    texto = gerar(args[0], conclusao='--sem-conclusao' not in sys.argv and CONC.pacote_da_v2(args[0]))
    if len(args) > 1:
        Path(args[1]).write_text(texto, encoding='utf-8')
    print(texto)
