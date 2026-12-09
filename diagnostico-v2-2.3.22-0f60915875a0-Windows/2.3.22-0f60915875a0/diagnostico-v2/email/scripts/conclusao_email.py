"""Seção "Conclusão do diagnóstico", que abre o e-mail (2.3.14, reprovação do Diego na caso de referência, 28/11/2026).

Uso: python -I conclusao_email.py "<pacote da versão do diagnóstico>" [saida.md]

Lê `carteira.json` (ou a carteira gravada em `achados.json`) e `achados.json` do pacote e escreve, em Markdown, quatro
grupos nesta ordem, cada item com valor, o que falta e o prazo, e depois os riscos à parte, líquidos de sobreposição.
Tudo sai da carteira, dos achados e do campo `memoria` dos achados (quando existir); nada vem de texto livre do e-mail.
Não altera nenhum arquivo do pacote.

Critério de classificação (determinístico, nesta ordem de precedência; o primeiro que casar decide):

0. **Hipótese juridicamente impedida** (bloco próprio, depois dos quatro grupos): valor teórico, sem prazo de
   ajuizar, porque não é recomendação de ação (2.3.15).
1. **Exige decisão judicial** — `natureza == "nao_pacificado"`, ou `"acao_judicial"` entre as `vias`
   verdadeiro (ou `apresentacao.impedimento` no achado). A ação vem antes de qualquer outro passo, por isso precede.
2. **Depende de documentação** — classe `estimada` ou `a_apurar` com documento pendente (`apresentacao.documentos` do
   achado ou `pendencia_documental` da carteira). Também a `confirmada` que ainda tem documento pendente. O documento é
   dito pelo nome; se o item também exige retificação, ela aparece como o passo seguinte.
3. **Depende de retificação** — `confirmada` cuja via é `deducao_escrituracao`, `saldo_escritural` ou
   `retificacao_dcomp`, ou cuja `condicao` (ou `como`) cita retificação. A declaração a retificar (EFD, ECF, DCTFWeb,
   PER/DCOMP) é lida do próprio texto da carteira.
4. **Pode ser executado já** — `confirmada`, `pacificado`, `realizacao == "direta"`, sem documento pendente e sem
   retificação prévia.

Sem dado suficiente para casar um dos quatro, o item vai para "Itens sem dados para classificar", com a causa
(campo ausente, estimada sem documento indicado, realização condicionada de tese pacificada etc.). Não se chuta grupo.

Valores: com `memoria`, vale `memoria.liquido` (o `memoria.aproveitado` já sai do líquido e é dito); sem `memoria`,
vale o `valor` da carteira (ou do achado). Estimativas trazem "(estimativa)" na própria linha e nunca são somadas:
não há subtotal por grupo. Itens sobrepostos dizem com qual outro item não se somam.
Prazo: `prescricao.data_limite` (com `dias_ate_o_prazo`) e, quando a perspectiva está demonstrada, o prazo de uso.
"""
import json
import re
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

EXECUTAVEL, RETIFICACAO, DOCUMENTACAO, JUDICIAL, SEM_DADOS = 'executavel', 'retificacao', 'documentacao', 'judicial', 'sem_dados'
IMPEDIDA = 'impedida'   # 2.3.15 (revisão): hipótese juridicamente impedida não é tese a ajuizar; bloco próprio, sem prazo
TITULO_SECAO = 'Conclusão do diagnóstico'
GRUPOS = (
    (EXECUTAVEL, 'Pode ser executado já'),
    (RETIFICACAO, 'Depende de retificação (EFD, ECF, DCTFWeb)'),
    (DOCUMENTACAO, 'Depende de documentação'),
    (JUDICIAL, 'Exige decisão judicial'),
)
ROTULO_GRUPO = dict(GRUPOS)
ROTULO_GRUPO[SEM_DADOS] = 'Itens sem dados para classificar'
ROTULO_GRUPO[IMPEDIDA] = 'Hipóteses juridicamente impedidas (valor teórico; não recomendadas, fora de qualquer total)'
VIAS_RETIFICACAO = {'deducao_escrituracao', 'saldo_escritural', 'retificacao_dcomp'}
CITA_RETIFICACAO = re.compile(r'retific', re.I)
DECLARACOES = re.compile(r'EFD[- ]Contribui[cç][oõ]es|EFD ICMS(?:[- /]IPI)?|EFD|ECF|ECD|DCTFWeb|DCTF|PER/DCOMP|GIA|DIRF|eSocial', re.I)
SEM_DOCUMENTO = re.compile(r'^\s*nenhum\b', re.I)
VIA_ROTULO = {
    'deducao_escrituracao': 'abater na escrituração',
    'saldo_escritural': 'lançar como saldo credor na escrituração',
    'retificacao_dcomp': 'retificar a compensação em análise',
    'compensacao': 'compensar por PER/DCOMP',
    'restituicao': 'pedido de restituição',
    'ressarcimento': 'pedido de ressarcimento',
    'acao_judicial': 'ação judicial',
    'economia_futura': 'economia nos próximos períodos',
}
NATUREZA_ROTULO = {
    'repeticao_indebito': 'restituição de pagamento indevido',
    'credito_escritural': 'crédito escritural',
    'ressarcimento': 'ressarcimento',
    'saldo_negativo': 'saldo negativo de IRPJ/CSLL',
    'compensacao': 'compensação',
    'reducao_debito': 'redução de débito',
    'economia_futura': 'economia futura',
    'realizacao_condicionada': 'realização condicionada',
}


def reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def _data(iso):
    try:
        return date.fromisoformat(str(iso)[:10])
    except (TypeError, ValueError):
        return None


def pacote_da_v2(pacote):
    """A conclusão e as regras novas do e-mail (2.3.15) valem para o pacote da diagnostico-v2; a V1 segue como era."""
    import json as _json
    try:
        j = _json.loads((Path(pacote) / 'skill_versao.json').read_text(encoding='utf-8'))
        return (j.get('versao_skill') or {}).get('nome') == 'diagnostico-v2'
    except (OSError, ValueError, AttributeError):
        return False


def carteira_do_pacote(pacote, reg=None):
    """A carteira do pacote final: `carteira.json` quando existe; senão a gravada em `achados.json`."""
    arq = Path(pacote) / 'carteira.json'
    if arq.is_file():
        return json.loads(arq.read_text(encoding='utf-8-sig'))
    return (reg or {}).get('carteira') or {}


def _documentos(achado, item):
    """Documentos pendentes pelo nome: os do achado (sem "Nenhum…"); senão o texto da carteira."""
    docs = [d.get('documento') for d in ((achado or {}).get('apresentacao') or {}).get('documentos') or []
            if isinstance(d, dict) and d.get('documento') and not SEM_DOCUMENTO.match(d['documento'])]
    docs = list(dict.fromkeys(docs))
    if docs:
        return docs
    txt = (item.get('pendencia_documental') or '').strip() if isinstance(item.get('pendencia_documental'), str) else ''
    return [txt] if txt else []


def _impedida(item, achado):
    return bool(item.get('impedida')) or bool(((achado or {}).get('apresentacao') or {}).get('impedimento'))


def _precisa_retificacao(item):
    vias = set(item.get('vias') or [])
    return bool(vias & VIAS_RETIFICACAO) or bool(CITA_RETIFICACAO.search(item.get('condicao') or '')) \
        or bool(CITA_RETIFICACAO.search(item.get('como') or ''))


def classificar(item, achado=None):
    """(grupo, causa). Causa só é preenchida para SEM_DADOS. Critério no docstring do módulo."""
    classe = item.get('classe') or ((achado or {}).get('apresentacao') or {}).get('classe')
    natureza = item.get('natureza')
    vias = item.get('vias') or []
    if _impedida(item, achado):
        return IMPEDIDA, ''
    if natureza == 'nao_pacificado' or 'acao_judicial' in vias:
        return JUDICIAL, ''
    if not classe:
        return SEM_DADOS, 'a carteira não informa a classe (confirmada, estimada ou a apurar)'
    docs = _documentos(achado, item)
    if classe in ('estimada', 'a_apurar'):
        if docs:
            return DOCUMENTACAO, ''
        return SEM_DADOS, 'estimativa sem documento pendente indicado na carteira: falta dizer o que confirma o valor'
    if classe == 'pendente':
        return SEM_DADOS, 'item pendente de decisão técnica na carteira'
    if classe != 'confirmada':
        return SEM_DADOS, f'classe "{classe}" fora do critério'
    if docs:
        return DOCUMENTACAO, ''
    if _precisa_retificacao(item):
        return RETIFICACAO, ''
    if not natureza:
        return SEM_DADOS, 'a carteira não informa se a tese é pacificada'
    if not vias and not item.get('como'):
        return SEM_DADOS, 'a carteira não informa a via de recuperação'
    natureza_mem = (((achado or {}).get('memoria') or {}).get('recuperacao') or {}).get('natureza')
    if item.get('realizacao') == 'direta' and natureza_mem != 'realizacao_condicionada':
        return EXECUTAVEL, ''
    if not item.get('realizacao'):
        return SEM_DADOS, 'a carteira não informa se a realização é direta ou condicionada'
    return SEM_DADOS, 'tese pacificada com realização condicionada: ' + (item.get('condicao') or 'condição não descrita na carteira')


def _vias_texto(item, achado):
    vias = [VIA_ROTULO.get(v, str(v).replace('_', ' ')) for v in item.get('vias') or []]
    nat = (((achado or {}).get('memoria') or {}).get('recuperacao') or {}).get('natureza')
    base = ' ou '.join(dict.fromkeys(vias))
    if nat:
        base = NATUREZA_ROTULO.get(nat, nat.replace('_', ' ')) + (f' ({base})' if base else '')
    return base


def valor_texto(item, achado):
    """Valor do item: memória (líquido) quando existe; senão carteira/achado. Estimativa sempre qualificada."""
    mem = (achado or {}).get('memoria') or {}
    classe = item.get('classe') or ((achado or {}).get('apresentacao') or {}).get('classe')
    impedida = _impedida(item, achado)
    v = mem.get('liquido')
    if v is None:
        v = item.get('valor') if isinstance(item.get('valor'), (int, float)) else (achado or {}).get('valor')
    if v is None:
        return 'valor teórico a apurar' if impedida else 'valor a apurar'
    t = reais(v)
    if impedida:
        t += ' (valor teórico, estimativa fora dos totais)'
    elif classe == 'estimada':
        t += ' (estimativa)'
    elif classe == 'a_apurar':
        t += ' (valor a apurar)'
    if mem.get('liquido') is not None:
        partes = []
        if mem.get('bruto') is not None and Decimal(str(mem['bruto'])) != Decimal(str(mem['liquido'])):
            partes.append(f"bruto {reais(mem['bruto'])}")
        if mem.get('aproveitado'):
            partes.append(f"já aproveitado {reais(mem['aproveitado'])}, fora do líquido")
        if partes:
            t += ' — ' + '; '.join(partes)
    return t


def prazo_texto(item):
    """Prazo do item: data limite (prescrição) e, se demonstrada, o prazo estimado de uso. Nunca "não demonstrado"
    quando a carteira tem a data."""
    lim = _data((item.get('prescricao') or {}).get('data_limite'))
    persp = item.get('perspectiva') or {}
    partes = []
    if lim:
        dias = item.get('dias_ate_o_prazo')
        partes.append(f'até {lim:%d/%m/%Y}' + (f' ({dias} dias)' if isinstance(dias, int) else ''))
    if persp.get('monetizacao') == 'demonstrada' and persp.get('prazo_meses') is not None:
        partes.append(f"uso em {persp.get('prazo_texto')}")
    if partes:
        return '; '.join(partes)
    if item.get('economia_futura') or 'economia_futura' in (item.get('vias') or []):
        return 'no próprio exercício (economia futura, sem prazo prescricional)'
    prim = (item.get('prescricao') or {}).get('primeira_competencia')
    if prim:
        return f'data limite não calculada na carteira; o prazo de 5 anos conta da competência {prim}'
    return 'data limite não informada na carteira'


def _sobreposicao(item, titulos):
    ids = [s.get('id') if isinstance(s, dict) else s for s in (item.get('sobreposicao_rel') or [])] \
        + [s.get('id') if isinstance(s, dict) else s for s in (item.get('sobreposicao') or [])]
    nomes = [titulos.get(i) or '' for i in dict.fromkeys(i for i in ids if i)]
    nomes = [n for n in nomes if n]
    return f" Sobreposição: não somar com {'; '.join(nomes)}." if nomes else ''


def _uso(item):
    """Perspectiva de uso pelos débitos, em uma frase, sem "a verificar" genérico."""
    p = item.get('perspectiva') or {}
    m = p.get('monetizacao')
    if m == 'demonstrada':
        return f" Uso demonstrado: {p.get('via_aproveitamento') or 'via da carteira'}."
    if m == 'a_verificar':
        falta = p.get('checagem') or p.get('falta_na_outra_via') or ''
        return f' Falta demonstrar o uso pelos débitos: {falta.rstrip(".")}.' if falta else ''
    if m == 'sem_perspectiva':
        return f" Sem uso pelos débitos hoje; retomar se {p.get('retomar_se') or 'surgir via de uso'}."
    return ''


def o_que_falta(grupo, item, achado, titulos):
    como = (item.get('como') or '').strip().rstrip('.')
    if grupo == EXECUTAVEL:
        txt = f'Nada antes da execução. Executar: {como or _vias_texto(item, achado)}.'
    elif grupo == RETIFICACAO:
        alvo = ', '.join(dict.fromkeys(m.group(0) for m in DECLARACOES.finditer(f"{item.get('como') or ''} {item.get('condicao') or ''}")))
        vias = set(item.get('vias') or []) & VIAS_RETIFICACAO
        if not alvo:
            alvo = '; '.join(VIA_ROTULO[v] for v in sorted(vias)) or 'declaração indicada na carteira'
        txt = f'Retificar {alvo}. Como: {como or _vias_texto(item, achado)}.'
        if item.get('condicao'):
            txt += f" Condição: {item['condicao'].rstrip('.')}."
    elif grupo == DOCUMENTACAO:
        docs = _documentos(achado, item)
        lista = [d for d in (((achado or {}).get('apresentacao') or {}).get('documentos') or []) if isinstance(d, dict)]
        rot = 'Documento' if any(d.get('documento') in docs for d in lista) else 'Pendência indicada na carteira'
        txt = f'{rot}: ' + '; '.join(d.rstrip('.') for d in docs) + '.'
        if como:
            txt += f' Depois: {como}.'
    elif grupo == IMPEDIDA:
        imp = ((achado or {}).get('apresentacao') or {}).get('impedimento') or {}
        txt = ('Hipótese juridicamente impedida' + (f" ({imp['questao_decidida'].rstrip('.')})" if imp.get('questao_decidida') else '')
               + ': o precedente ou a norma decide contra; não é recomendação de ação e não entra em nenhum total.')
    elif grupo == JUDICIAL:
        txt = 'Tese não pacificada: só por ação judicial' + (f" ({item['condicao'].rstrip('.')})" if item.get('condicao') else '') + '.'
        lim = _data((item.get('prescricao') or {}).get('data_limite'))
        if lim:
            txt += f' Ajuizar até {lim:%d/%m/%Y} para preservar o período mais antigo.'
    else:
        txt = ''
    if grupo in (EXECUTAVEL, RETIFICACAO, DOCUMENTACAO):
        txt += _uso(item)
    return txt + _sobreposicao(item, titulos)


def _celula(t):
    return str(t or '').replace('|', '/').replace('\n', ' ').strip()


def montar(reg, cart):
    """Estrutura da conclusão: {grupo: [linha]} e os riscos. Cada linha: id, titulo, valor, falta, prazo, causa."""
    achados = {a['id']: a for a in reg.get('achados') or [] if a.get('status') != 'cancelado'}
    titulos = {i: ((a.get('apresentacao') or {}).get('titulo') or '') for i, a in achados.items()}
    for it in cart.get('itens') or []:
        titulos.setdefault(it.get('id'), it.get('titulo') or '')
        if not titulos.get(it.get('id')):
            titulos[it.get('id')] = it.get('titulo') or ''
    grupos = {g: [] for g in (EXECUTAVEL, RETIFICACAO, DOCUMENTACAO, JUDICIAL, IMPEDIDA, SEM_DADOS)}
    vistos = set()
    for it in cart.get('itens') or []:
        i = it.get('id')
        if not i or i in vistos or (i not in achados and any(a for a in reg.get('achados') or [] if a.get('id') == i)):
            continue        # cancelado no registro: fora
        a = achados.get(i)
        if a and a.get('tipo') == 'Risco':
            continue
        vistos.add(i)
        if (it.get('classe') or ((a or {}).get('apresentacao') or {}).get('classe')) == 'a_apurar' and not _impedida(it, a):
            continue        # R26/R27 (29/11/2026): sem valor não é oportunidade; vai ao bloco de pendências excepcionais
        g, causa = classificar(it, a)
        grupos[g].append({'id': i, 'titulo': titulos.get(i) or it.get('titulo') or '', 'valor': valor_texto(it, a),
                          'falta': o_que_falta(g, it, a, titulos), 'prazo': prazo_texto(it), 'causa': causa,
                          'ordem': -(it.get('valor') or 0) if isinstance(it.get('valor'), (int, float)) else 0})
    for g in grupos:
        grupos[g].sort(key=lambda x: x['ordem'])
    return grupos, riscos(reg, titulos)


TIPO_AJUSTE = {'exclusivo': 'contido em outro risco ou alternativo a ele; fora do líquido',
               'parcial': 'parte comum com outro risco, descontada uma vez'}


def riscos(reg, titulos):
    """Riscos à parte: cada um com valor e efeito da sobreposição; líquido da totalização do motor (não recalculado)."""
    lst = [a for a in reg.get('achados') or [] if a.get('tipo') == 'Risco' and a.get('status') != 'cancelado'
           and not (a.get('apresentacao') or {}).get('impedimento')]
    tz = (reg.get('totalizacao') or {}).get('Risco') or {}
    efeito = {}
    for cl in ('confirmado', 'estimado'):
        for aj in (tz.get(cl) or {}).get('ajustes') or []:
            for i in aj.get('entre') or []:
                if aj.get('tipo') == 'exclusivo' and i == aj.get('mantido'):
                    continue
                outro = titulos.get(aj.get('mantido')) if aj.get('tipo') == 'exclusivo' else \
                    '; '.join(titulos.get(x, '') for x in aj.get('entre') or [] if x != i)
                efeito[i] = f"{TIPO_AJUSTE.get(aj.get('tipo'), aj.get('tipo') or 'sobreposição')} ({outro})"
    linhas = []
    for a in sorted(lst, key=lambda a: -(a.get('valor') or 0)):
        ap = a.get('apresentacao') or {}
        v = reais(a['valor']) + (' (estimativa)' if a.get('status') != 'aprovado' else ' (aprovado)') \
            if a.get('valor') is not None else 'valor a apurar'
        sit = efeito.get(a['id'])
        if not sit:
            rel = [(s.get('id'), s.get('tipo')) if isinstance(s, dict) else (s, '') for s in ap.get('sobreposicao') or []]
            rel = [f"{t.replace('_', ' ') + ' de ' if t else ''}{titulos.get(i) or ''}" for i, t in rel if titulos.get(i)]
            sit = 'entra no líquido' + (f" (sem ajuste: {'; '.join(rel)})" if rel else '')
        linhas.append({'titulo': ap.get('titulo') or titulos.get(a['id']) or '', 'valor': v, 'situacao': sit})
    totais = []
    for cl, rot in (('confirmado', 'aprovados'), ('estimado', 'estimados')):
        x = tz.get(cl) or {}
        if not x.get('quantidade'):
            continue
        aj = sum(Decimal(str(y.get('valor') or 0)) for y in x.get('ajustes') or [])
        natureza_total = 'comprovado no acervo' if cl == 'confirmado' else 'estimativa'
        totais.append(f"Riscos {rot}: exposição líquida de sobreposição {reais(x['liquido'])} ({natureza_total}; bruto "
                      f"{reais(x['bruto'])}" + (f", sobreposição −{reais(aj)}" if aj else ', sem sobreposição') + ').')
    return {'linhas': linhas, 'totais': totais, 'sem_totalizacao': bool(lst) and not tz}


def gerar_md(reg, cart):
    grupos, rs = montar(reg, cart)
    n = sum(len(v) for v in grupos.values())
    out = [f'**{TITULO_SECAO}**', '',
           f'Das {n} oportunidade(s) da carteira, esta é a situação de cada uma, na ordem de execução. Os valores '
           'estimados aparecem um a um e não se somam; o que se sobrepõe está indicado na própria linha.', '']
    for g, rot in GRUPOS:
        out += [f'**{rot} ({len(grupos[g])})**', '']
        if not grupos[g]:
            out += ['- Nenhuma oportunidade nesta situação.', '']
            continue
        out += ['| Oportunidade | Valor | O que falta | Prazo |', '|---|---|---|---|']
        out += [f"| {_celula(x['titulo'])} | {_celula(x['valor'])} | {_celula(x['falta'])} | {_celula(x['prazo'])} |"
                for x in grupos[g]]
        out.append('')
    if grupos[IMPEDIDA]:
        out += [f'**{ROTULO_GRUPO[IMPEDIDA]} ({len(grupos[IMPEDIDA])})**', '']
        out += [f"- **{x['titulo']} — {x['valor']}.** {x['falta']}" for x in grupos[IMPEDIDA]]
        out.append('')
    if grupos[SEM_DADOS]:
        out += [f'**{ROTULO_GRUPO[SEM_DADOS]} ({len(grupos[SEM_DADOS])})**', '']
        out += [f"- **{x['titulo']} — {x['valor']}.** Não classificado: {x['causa']}. Prazo: {x['prazo']}."
                for x in grupos[SEM_DADOS]]
        out.append('')
    out += [f"**Riscos, à parte das oportunidades ({len(rs['linhas'])})** — exposição líquida de sobreposição, cada "
            'risco com a sua classe (aprovado ou estimativa); não é débito lançado.', '']
    if not rs['linhas']:
        out.append('- Nenhum risco identificado nesta versão.')
    else:
        out += ['| Risco | Valor | Sobreposição |', '|---|---|---|']
        out += [f"| {_celula(x['titulo'])} | {_celula(x['valor'])} | {_celula(x['situacao'])} |" for x in rs['linhas']]
        out.append('')
        out += [f'- {t}' for t in rs['totais']]
        if rs['sem_totalizacao']:
            out.append('- Totalização do motor ausente nesta versão: o líquido dos riscos não é apresentado.')
    trinta = itens_30s(reg, cart)
    if trinta:
        out += ['', f'**{TITULO_30S}**', '',
                'A situação identificada e a recomendação de cada item, com os mesmos textos, valores e classificações do '
                'Painel Final e do Sumário. A fundamentação técnica está no fim do e-mail.', '']
        out += [f"- **{x['titulo']}.** {x['texto']}" for x in trinta]
    return '\n'.join(out).rstrip() + '\n'


TITULO_30S = 'Cada item em 30 segundos'
TITULO_FUNDAMENTACAO = 'Fundamentação técnica'


def _comunicacao():
    """comunicacao.py e prazo_de da skill de diagnóstico irmã (P1-28); sem ela, o bloco não é gerado."""
    # a irmã da mesma versão primeiro (pasta fixada da execução); DIAGNOSTICO_SCRIPTS ou a skill publicada podem ser
    # anteriores ao P1-28 e não ter o módulo
    irma = Path(__file__).resolve().parents[2] / 'diagnostico-v2' / 'scripts'
    try:
        if (irma / 'comunicacao.py').is_file():
            if str(irma) not in sys.path:
                sys.path.insert(0, str(irma))
        else:
            from _irma import scripts_diagnostico
            scripts_diagnostico('comunicacao.py')
        import comunicacao
        return comunicacao, comunicacao.prazo_de
    except (ImportError, FileNotFoundError, AttributeError):
        return None, None


def _ordem_itens(reg, cart):
    itens = {it.get('id'): it for it in cart.get('itens') or [] if it.get('id')}
    vivos = [a for a in reg.get('achados') or [] if a.get('status') != 'cancelado'
             and not (a.get('apresentacao') or {}).get('impedimento')]
    vivos.sort(key=lambda a: (a.get('tipo') == 'Risco', -(a.get('valor') or 0)))
    return [(a, itens.get(a['id']) or {}) for a in vivos]


def itens_30s(reg, cart):
    """P1-28 (aprovação da caso de referência): cada oportunidade e cada risco nas seis perguntas do empresário, do texto que a
    frente escreveu em apresentacao.cliente; impacto, pendências e prazos do registro e da carteira."""
    CO, prazo_de = _comunicacao()
    if CO is None:
        return []
    CO.carregar_executivo(reg.get('raiz_cliente'))     # textos executivos de empresa já diagnosticada
    out = []
    for a, it in _ordem_itens(reg, cart):
        if not CO.valido(a):
            continue
        ap = a.get('apresentacao') or {}
        if a.get('tipo') == 'Oportunidade' and (ap.get('classe') == 'a_apurar' or a.get('valor') is None):
            continue        # R26/R27: pendência documental excepcional não é oportunidade
        # padrão executivo (29/11/2026): o mesmo texto do Painel Final e do Sumário (comunicacao.executivo)
        ex = CO.executivo(a, natureza=it.get('natureza', ''), prazo=prazo_de(it),
                          titulo=ap.get('titulo') or it.get('titulo') or a['id'])
        out.append({'id': a['id'], 'titulo': _celula(ex['titulo']),
                    'texto': f"{ex['tributo_origem']}. Situação identificada: {ex['situacao']} Recomendação: {ex['recomendacao']}"})
    return out


def fundamentacao_md(reg, cart):
    """Seção final do e-mail: a fundamentação técnica inteira de cada item, separada do texto ao empresário."""
    CO, _ = _comunicacao()
    if CO is None:
        return ''
    linhas = [f'**{TITULO_FUNDAMENTACAO}**', '']
    for a, it in _ordem_itens(reg, cart):
        titulo = (a.get('apresentacao') or {}).get('titulo') or it.get('titulo') or a['id']
        texto = CO.fundamentacao_tecnica(a, fundamento=it.get('fundamento') or '', via=it.get('como') or '')
        if texto:
            qual = '' if a.get('status') == 'aprovado' else ' (estimativa)'   # o valor citado na técnica é qualificado
            linhas.append(f'- **{_celula(titulo)}{qual}.** {texto}')
    return '\n'.join(linhas).rstrip() + '\n' if len(linhas) > 2 else ''


def gerar(pacote, fundamentacao=False):
    pacote = Path(pacote)
    reg = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))
    cart = carteira_do_pacote(pacote, reg)
    return fundamentacao_md(reg, cart) if fundamentacao else gerar_md(reg, cart)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [x for x in sys.argv[1:] if x != '--fundamentacao']
    texto = gerar(args[0], fundamentacao='--fundamentacao' in sys.argv)
    if len(args) > 1:
        Path(args[1]).write_text(texto, encoding='utf-8')
    print(texto)
