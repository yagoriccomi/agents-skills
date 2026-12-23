"""Perspectiva de monetização: quanto esforço cada oportunidade merece (regra de 19/11/2026, janela de 6 meses).

Toda oportunidade identificada entra na carteira. O que muda é a profundidade da investigação: ela depende da
possibilidade concreta de o achado virar dinheiro, reduzir um pagamento ou gerar economia futura PARA ESTE cliente.
A triagem acontece logo depois de identificar a oportunidade e ANTES de abrir investigação aprofundada, convocar
subagente, processar milhares de documentos ou pedir material ao cliente. Usa primeiro os dados já disponíveis.

A pergunta da capacidade atual é uma só: "Nos últimos seis meses, essa empresa efetivamente desembolsou esse tributo,
teve débitos que um crédito novo poderia absorver ou apenas aumentou saldo credor?". Ela é respondida com os ÚLTIMOS 6
MESES COMPLETOS disponíveis, por tributo e via de aproveitamento, mês a mês. Os seis meses são a janela para avaliar a
situação de hoje; não são limite de recuperação. Não há corte automático de prazo: a projeção mostra as premissas.

Contrato (`carteira.<id>.perspectiva` na especificação, ou `apresentacao.perspectiva`):

  "perspectiva": {
    "passado":   {"pagamento_menor": 0.0, "origem": "<ORIGENS>", "fonte": "..."},
    "futuro":    {"tributo": "PIS/COFINS", "via": "compensação com contribuição previdenciária",
                  "fonte": "apuração mensal × guias × compensações",
                  "competencias": [                                   # exatamente 6, consecutivas, a última = última apuração
                     {"competencia": "2026-04",
                      "debito_apurado": 0.0,          # débito bruto do mês
                      "creditos_utilizados": 0.0,     # créditos abatidos na própria apuração
                      "saldo_anterior": 0.0,          # saldo credor vindo do mês anterior
                      "saldo_transportado": 0.0,      # saldo credor levado ao mês seguinte
                      "a_recolher": 0.0,              # imposto a recolher depois dos créditos
                      "pago_dinheiro": 0.0,           # efetivamente pago em guia
                      "compensado": 0.0,              # quitado por compensação (já absorvido por outro crédito)
                      "origem_compensacao": "PER de PIS 2T/2026",   # obrigatório quando compensado > 0
                      "aberto": 0.0},                 # débito ainda em aberto
                     ...],
                  "creditos_existentes": null},       # opcional; padrão = saldo transportado do último mês
    "outra_via": {"situacao": "<VIA_SITUACOES>", "via": ["ressarcimento"], "falta": "o que falta comprovar"},
    "checagem":  "a verificação de MENOR esforço que resolve a dúvida",     # obrigatório em checagem pontual
    "motivo":    "por que a prioridade é baixa",                           # obrigatórios em registrar e seguir
    "retomar_se": "condição que justifica retomar a frente",
    "valor_referencia": 0.0                                                # opcional, para a apurar
  }

Campo ausente ou null numa competência é DADO AUSENTE, nunca zero: a janela fica incompleta e a frente vai para checagem.
Débito bruto, imposto a recolher e pagamento são coisas diferentes. Capacidade mensal = pago em dinheiro: o que já foi
quitado por compensação foi absorvido por outro crédito e não é capacidade para um crédito novo. Débito aberto é estoque:
entra uma vez, pelo saldo elegível do último mês (depois dos créditos existentes e da fila), nunca como capacidade
mensal, mesmo que o mesmo débito apareça em vários meses.

Recorrência: apuração mensal (padrão) = pagamento em dinheiro em pelo menos 4 das 6 competências. Apuração trimestral
(`futuro.periodicidade: "trimestral"`) = pagamento em todos os vencimentos que caíram na janela (`futuro.vencimentos`).

Guia paga (`passado.origem = guia_paga`) é a guia que TERIA SIDO MENOR por causa desta oportunidade (vínculo na fonte):
justifica aprofundar a recuperação do passado. Pagamento isolado da janela não projeta economia futura; a projeção usa
só a recorrência observada.

Decisão (por código):
  aprofundar          guia paga vinculada à oportunidade (passado), OU capacidade recorrente na janela, OU débito em
                      aberto disponível (uma vez), OU, sem absorção própria, outra via concreta.
  checagem_pontual    janela incompleta, passado a verificar, ou outra via possível ainda não comprovada: uma informação
                      resolve; começa pela verificação de menor esforço.
  registrar_e_seguir  sem absorção própria na janela e sem outra via demonstrada: registra com motivo e condição de
                      retomada, "prazo não demonstrado", sem pedido extenso de documentos, fora da soma monetizável.

Na projeção, o crédito novo entra depois dos créditos existentes e das oportunidades que disputam o mesmo tributo e via
(fila), cada valor contado uma vez. Estado técnico e perspectiva de monetização são informações independentes; falta de
monetização não apaga o achado nem o torna improcedente. Violação vira pendência (versão PRELIMINAR); nada levanta exceção.

Uso:  python -I monetizacao.py triagem "<especificacao.json>"
"""
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

ORIGENS = {
    'guia_paga': 'pagamento em guia (DARF, GPS, DAE) que teria sido menor',
    'debito_compensado': 'débito quitado por compensação: libera o crédito consumido, que só vale se tiver uso',
    'debito_apurado': 'só o débito apurado teria sido menor; não houve pagamento correspondente',
    'imposto_destacado': 'só o imposto destacado em nota muda; nenhum pagamento muda',
    'nenhum': 'nenhum pagamento teria sido menor',
    'a_verificar': 'ainda não verificado',
}
VIA_SITUACOES = {
    'concreta': 'via aplicável a este crédito e a esta empresa, com requisito atendido',
    'a_comprovar': 'via possível; falta comprovar requisito',
    'inexistente': 'sem outra via para este crédito',
    'a_verificar': 'ainda não verificado',
}
CAMPOS_MES = ('debito_apurado', 'creditos_utilizados', 'saldo_anterior', 'saldo_transportado', 'a_recolher',
              'pago_dinheiro', 'compensado', 'aberto')
JANELA = 6                 # últimos 6 meses completos: janela da situação atual, não limite de recuperação
MIN_MESES_CAPACIDADE = 4   # recorrência mensal: pagamento em dinheiro em pelo menos 4 das 6 competências
PERIODICIDADES = ('mensal', 'trimestral')   # trimestral: recorrência = pagamento em todos os vencimentos da janela
ESFORCOS = ('aprofundar', 'checagem_pontual', 'registrar_e_seguir')
ROTULO_ESFORCO = {'aprofundar': 'Aprofundar agora', 'checagem_pontual': 'Checagem pontual', 'registrar_e_seguir': 'Registrar e seguir'}
MONETIZACOES = ('demonstrada', 'a_verificar', 'sem_perspectiva')
ROTULO_MONETIZACAO = {'demonstrada': 'Via de monetização demonstrada', 'a_verificar': 'Monetização a verificar',
                      'sem_perspectiva': 'Sem perspectiva de uso demonstrada'}
PRAZO_NAO_DEMONSTRADO = 'prazo não demonstrado'
CENT = Decimal('0.01')
MESES = ('jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez')


def _texto(v):
    return '' if v is None else str(v).strip()


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v)


def _reais(v):
    s = f'{Decimal(str(v)).quantize(CENT):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def _mes(c):
    m = re.fullmatch(r'(\d{4})-(\d{2})', _texto(c))
    return (int(m[1]), int(m[2])) if m and 1 <= int(m[2]) <= 12 else None


def _rotulo_mes(c):
    a, m = _mes(c)
    return f'{MESES[m - 1]}/{a}'


def _seguinte(am):
    a, m = am
    return (a + 1, 1) if m == 12 else (a, m + 1)


def _pendencia(tipo, chave, mensagem):
    return {'tipo': tipo, 'chave': chave, 'mensagem': f'{tipo}: {mensagem}'}


def validar(ident, p):
    """Confere o formato. Devolve a lista de problemas de CONTRATO. Dado ausente na janela não é problema de contrato:
    é dúvida, tratada na decisão (checagem pontual)."""
    if not isinstance(p, dict):
        return ['bloco ausente']
    erros = []
    pas, fut, via = p.get('passado'), p.get('futuro'), p.get('outra_via')
    if not isinstance(pas, dict) or pas.get('origem') not in ORIGENS:
        erros.append(f'passado.origem em {sorted(ORIGENS)}')
    elif pas['origem'] not in ('nenhum', 'a_verificar') and (_num(pas.get('pagamento_menor')) is None or pas['pagamento_menor'] < 0):
        erros.append('passado.pagamento_menor (número >= 0) quando a origem indica efeito')
    if not isinstance(fut, dict):
        erros.append('futuro {tributo, via, competencias} (competencias pode ser null se ainda não levantadas)')
    else:
        if not _texto(fut.get('tributo')) or not _texto(fut.get('via')):
            erros.append('futuro.tributo e futuro.via (a capacidade é medida por tributo e via de aproveitamento)')
        comp = fut.get('competencias')
        if comp is not None:
            if not isinstance(comp, list) or len(comp) != JANELA:
                erros.append(f'futuro.competencias com exatamente {JANELA} meses completos (os últimos disponíveis)')
            else:
                meses = [_mes((c or {}).get('competencia')) for c in comp]
                if None in meses:
                    erros.append('futuro.competencias[].competencia no formato AAAA-MM')
                elif any(_seguinte(meses[k]) != meses[k + 1] for k in range(JANELA - 1)):
                    erros.append('futuro.competencias consecutivas e em ordem')
                for c in comp:
                    for campo in CAMPOS_MES:
                        v = (c or {}).get(campo)
                        if v is not None and (_num(v) is None or v < 0):
                            erros.append(f"{(c or {}).get('competencia')}: {campo} numérico e >= 0 (ou null se ausente)")
                    if (_num((c or {}).get('compensado')) or 0) > 0 and not _texto((c or {}).get('origem_compensacao')):
                        erros.append(f"{(c or {}).get('competencia')}: origem_compensacao do crédito usado na compensação")
        ce = fut.get('creditos_existentes')
        if ce is not None and (_num(ce) is None or ce < 0):
            erros.append('futuro.creditos_existentes numérico e >= 0')
        per = fut.get('periodicidade', 'mensal')
        if per not in PERIODICIDADES:
            erros.append(f'futuro.periodicidade em {list(PERIODICIDADES)}')
        elif per == 'trimestral' and isinstance(comp, list) and len(comp) == JANELA:
            na_janela = {_texto((c or {}).get('competencia')) for c in comp}
            venc = fut.get('vencimentos')
            if not isinstance(venc, list) or not venc or any(_texto(v) not in na_janela for v in venc):
                erros.append('futuro.vencimentos (AAAA-MM dos vencimentos trimestrais que caíram na janela) quando a '
                             'apuração é trimestral')
    if not isinstance(via, dict) or via.get('situacao') not in VIA_SITUACOES:
        erros.append(f'outra_via.situacao em {sorted(VIA_SITUACOES)}')
    elif via['situacao'] in ('concreta', 'a_comprovar'):
        if not [v for v in (via.get('via') or []) if _texto(v)]:
            erros.append('outra_via.via (lista) quando a via é concreta ou a comprovar')
        if via['situacao'] == 'a_comprovar' and not _texto(via.get('falta')):
            erros.append('outra_via.falta (o que falta comprovar)')
    return erros


def janela(fut, data_analise=None):
    """Lê as 6 competências: capacidade livre, frequência, evolução do saldo, ausências e defasagem."""
    comp = fut.get('competencias')
    if not comp:
        return {'informada': False, 'completa': False, 'ausentes': ['competências não levantadas']}
    ausentes = [f"{_rotulo_mes(c['competencia'])}: {campo}" for c in comp for campo in CAMPOS_MES if _num(c.get(campo)) is None]
    ini, fim = comp[0]['competencia'], comp[-1]['competencia']
    defasagem = None
    if data_analise:
        hoje = date.fromisoformat(str(data_analise)[:10])
        ultimo_completo = (hoje.year, hoje.month - 1) if hoje.month > 1 else (hoje.year - 1, 12)
        a, m = _mes(fim)
        defasagem = (ultimo_completo[0] - a) * 12 + ultimo_completo[1] - m
    r = {'informada': True, 'completa': not ausentes, 'ausentes': ausentes, 'inicio': ini, 'fim': fim,
         'periodo': f'{_rotulo_mes(ini)} a {_rotulo_mes(fim)}', 'data_base': fim, 'defasagem_meses': defasagem}
    if ausentes:
        return r
    # Capacidade mensal = só o pago em dinheiro (fluxo). Débito aberto é estoque: o mesmo débito reaparece mês a mês
    # enquanto não é pago, por isso entra uma vez, pelo saldo do último mês, e nunca como capacidade recorrente.
    pagos = [c['pago_dinheiro'] for c in comp]
    meses_cap = sum(1 for v in pagos if v > 0)
    periodicidade = fut.get('periodicidade', 'mensal')
    if periodicidade == 'trimestral':
        venc = [_texto(v) for v in fut.get('vencimentos') or []]
        pago_em = {c['competencia'] for c in comp if c['pago_dinheiro'] > 0}
        observados, esperados = sum(1 for v in venc if v in pago_em), len(venc)
        recorrente = esperados > 0 and observados == esperados
    else:
        observados, esperados = meses_cap, JANELA
        recorrente = meses_cap >= MIN_MESES_CAPACIDADE
    r.update({
        'periodicidade': periodicidade, 'pagamentos_observados': observados, 'pagamentos_esperados': esperados,
        'meses_com_capacidade': meses_cap,
        'capacidade_media': round(sum(pagos) / JANELA, 2),
        'desembolso_total': round(sum(pagos), 2),
        'aberto_disponivel': comp[-1]['aberto'],
        'compensado_total': round(sum(c['compensado'] for c in comp), 2),
        'debito_apurado_total': round(sum(c['debito_apurado'] for c in comp), 2),
        'saldo_inicial': comp[0]['saldo_anterior'], 'saldo_final': comp[-1]['saldo_transportado'],
        'recorrente': recorrente,
        'isolada': 0 < observados and not recorrente,
    })
    r['tendencia_saldo'] = ('crescente' if r['saldo_final'] > r['saldo_inicial'] else
                            'decrescente' if r['saldo_final'] < r['saldo_inicial'] else 'estável')
    return r


def decidir(p, valor, fila_antes=0.0, data_analise=None):
    """Aplica a regra a UMA oportunidade. `fila_antes` = oportunidades do mesmo tributo e via atendidas antes desta."""
    pas, fut, via = p['passado'], p['futuro'], p['outra_via']
    referencia = valor if valor is not None else _num(p.get('valor_referencia'))
    pago = _num(pas.get('pagamento_menor')) or 0.0
    guia_identificada = pas['origem'] == 'guia_paga' and pago > 0
    guia = guia_identificada and pas.get('disponibilidade_comprovada') is not False
    j = janela(fut, data_analise)
    existentes = _num(fut.get('creditos_existentes'))
    if existentes is None and j.get('completa'):
        existentes = j['saldo_final']
    absorve = bool(j.get('completa') and j.get('recorrente') and j['capacidade_media'] > 0)
    # débito aberto: estoque elegível, consumido uma vez, primeiro pelos créditos existentes e pela fila
    aberto = (j.get('aberto_disponivel') or 0.0) if j.get('completa') else 0.0
    aberto_livre = max(0.0, aberto - (existentes or 0.0) - fila_antes)
    no_aberto = (min(referencia, aberto_livre) if referencia is not None else None) if aberto_livre > 0 else 0.0
    prazo, premissas = None, ''
    unidade = ('vencimentos trimestrais' if j.get('periodicidade') == 'trimestral' else 'competências')
    if absorve:
        restante = max(0.0, (existentes or 0.0) + fila_antes + (referencia or 0.0) - aberto)
        prazo = round(restante / j['capacidade_media'], 1)
        premissas = (f"capacidade média de {_reais(j['capacidade_media'])}/mês em {fut['tributo']} ({fut['via']}), "
                     f"pagamento em dinheiro em {j['pagamentos_observados']} de {j['pagamentos_esperados']} {unidade} "
                     f"({j['periodo']}); antes deste crédito: saldo credor existente de {_reais(existentes or 0.0)} e "
                     f"{_reais(fila_antes)} de outras oportunidades na mesma fila"
                     + (f"; débito em aberto de {_reais(aberto)} contado uma vez" if aberto else ''))
    concreta = via['situacao'] == 'concreta'
    motivos = []
    if guia_identificada and not guia:
        motivos.append('pagamento identificado; disponibilidade operacional ainda não comprovada')
    if guia:
        motivos.append(f'guia paga que teria sido menor ({_reais(pago)})')
    if absorve:
        motivos.append('capacidade recorrente na janela: ' + premissas)
    if j.get('completa') and not absorve:
        if j.get('isolada'):
            motivos.append(f"pagamento em dinheiro em só {j['pagamentos_observados']} de {j['pagamentos_esperados']} "
                           f"{unidade}: pagamento isolado não demonstra capacidade recorrente")
        else:
            motivos.append(f"nenhum pagamento em dinheiro em {j['periodo']}; saldo credor {j['tendencia_saldo']} "
                           f"({_reais(j['saldo_inicial'])} para {_reais(j['saldo_final'])})")
        if aberto_livre > 0:
            motivos.append(f'débito em aberto de {_reais(aberto)} absorve o crédito uma vez (não é capacidade mensal)')
        elif aberto:
            motivos.append(f'débito em aberto de {_reais(aberto)} já consumido pelos créditos anteriores')
    unico = bool(not absorve and aberto_livre > 0)
    if guia or absorve or unico:
        esforco, monet = 'aprofundar', 'demonstrada'
    elif guia_identificada and not concreta:
        esforco, monet = 'aprofundar', 'a_verificar'
    elif not j.get('completa') or pas['origem'] == 'a_verificar':
        esforco, monet = 'checagem_pontual', 'a_verificar'
        if not j.get('completa'):
            motivos.append('janela incompleta (dado ausente não é zero): ' + '; '.join(j['ausentes'][:4]))
    elif concreta:
        esforco, monet = 'aprofundar', 'demonstrada'
        motivos.append('sem absorção própria, mas com outra via concreta: ' + ', '.join(via.get('via') or []))
    elif via['situacao'] in ('a_comprovar', 'a_verificar'):
        esforco, monet = 'checagem_pontual', 'a_verificar'
        motivos.append('sem absorção própria: verificar objetivamente a outra via' + (f" ({via['falta']})" if _texto(via.get('falta')) else ''))
    else:
        esforco, monet = 'registrar_e_seguir', 'sem_perspectiva'
        if pas['origem'] == 'debito_compensado':
            motivos.append('o débito foi quitado por compensação: só liberaria crédito, sem uso demonstrado')
    demonstrado = None
    if monet == 'demonstrada' and referencia is not None:
        # absorção recorrente ou outra via concreta realizam o valor todo; só a guia passada limita ao que foi pago
        demonstrado = referencia if (absorve or concreta) else min(referencia, max(pago if guia else 0.0, no_aberto or 0.0))
    vias = (['restituicao_do_pagamento'] if guia else []) + (['absorcao_por_debito_futuro'] if absorve else []) \
        + (['compensacao_do_debito_em_aberto'] if unico else []) \
        + (list(via.get('via') or []) if concreta and monet == 'demonstrada' else [])
    if prazo is not None:
        prazo_texto = f'cerca de {prazo:g} mês(es)'.replace('.', ',')
    elif unico and not (guia or concreta):
        prazo_texto = ('na compensação do débito em aberto' if referencia is not None and no_aberto >= referencia
                       else 'parte na compensação do débito em aberto; restante: ' + PRAZO_NAO_DEMONSTRADO)
    elif monet == 'demonstrada':
        prazo_texto = 'conforme o pedido' if concreta or guia else PRAZO_NAO_DEMONSTRADO
    else:
        prazo_texto = PRAZO_NAO_DEMONSTRADO
    return {'esforco': esforco, 'rotulo_esforco': ROTULO_ESFORCO[esforco], 'monetizacao': monet,
            'rotulo_monetizacao': ROTULO_MONETIZACAO[monet], 'vias_demonstradas': vias,
            'valor_identificado': referencia, 'valor_com_via_demonstrada': demonstrado,
            'pagamento_recuperavel': pago if guia else 0.0, 'origem_do_efeito': pas['origem'],
            'tributo': _texto(fut.get('tributo')) or None, 'via_aproveitamento': _texto(fut.get('via')) or None,
            'janela': j, 'creditos_existentes': existentes, 'fila_antes': fila_antes,
            'consumo_fila': (referencia or 0.0) if absorve else (no_aberto or 0.0) if unico else 0.0,
            'prazo_meses': prazo, 'prazo_texto': prazo_texto, 'premissas': premissas,
            'razao': '; '.join(motivos), 'checagem': _texto(p.get('checagem')), 'motivo': _texto(p.get('motivo')),
            'retomar_se': _texto(p.get('retomar_se')), 'falta_na_outra_via': _texto(via.get('falta'))}


def aplicar(itens, declaracoes, documentos_de=None, data_analise=None):
    """Triagem da carteira inteira. Grava `perspectiva` em cada item e devolve as pendências. A fila de cada tributo e
    via segue: quem tem guia paga a recuperar, depois o maior valor; cada valor entra na fila uma vez."""
    pend, validos = [], {}
    for x in itens:
        x['perspectiva'] = None
        if x.get('economia_futura') or x.get('classe') == 'pendente':
            continue
        i = x['id']
        p = declaracoes.get(i)
        if p is None:
            pend.append(_pendencia('PERSPECTIVA_AUSENTE', i,
                                   f'{i} entrou na carteira sem a triagem de monetização: responda passado, os últimos {JANELA} meses '
                                   'por tributo e via, e outra via, em carteira.<id>.perspectiva, antes de aprofundar ou pedir documento'))
            continue
        erros = validar(i, p)
        if erros:
            pend.append(_pendencia('PERSPECTIVA_INVALIDA', i, f'{i}: ' + '; '.join(erros)))
            continue
        validos[i] = p
    valor_de = lambda x: x['valor'] if x['valor'] is not None else (_num(validos[x['id']].get('valor_referencia')) or 0)
    ordem = sorted((x for x in itens if x['id'] in validos),
                   key=lambda x: (not (validos[x['id']]['passado']['origem'] == 'guia_paga'
                                       and (_num(validos[x['id']]['passado'].get('pagamento_menor')) or 0) > 0),
                                  -valor_de(x), x['id']))
    fila = {}
    for x in ordem:
        i, p = x['id'], validos[x['id']]
        chave = (_texto(p['futuro'].get('tributo')).casefold(), _texto(p['futuro'].get('via')).casefold())
        d = decidir(p, x['valor'], fila.get(chave, 0.0), data_analise)
        if d['consumo_fila']:
            fila[chave] = fila.get(chave, 0.0) + d['consumo_fila']
        x['perspectiva'] = d
        if d['esforco'] == 'checagem_pontual' and not d['checagem']:
            pend.append(_pendencia('CHECAGEM_SEM_VERIFICACAO', i,
                                   f'{i} depende de uma informação: informe perspectiva.checagem (a verificação de menor esforço que resolve)'))
        if d['esforco'] == 'registrar_e_seguir':
            if not d['motivo'] or not d['retomar_se']:
                pend.append(_pendencia('REGISTRO_SEM_MOTIVO', i,
                                       f'{i} fica registrada sem aprofundamento: informe perspectiva.motivo e perspectiva.retomar_se'))
            if (documentos_de or {}).get(i):
                pend.append(_pendencia('PEDIDO_EM_FRENTE_ENCERRADA', i,
                                       f'{i} não tem perspectiva de uso demonstrada: retire os pedidos de documento ao cliente '
                                       '(apresentacao.documentos) ou demonstre a via antes de pedir'))
    return pend


def totais(itens):
    """Três números que não se misturam: identificado, com via demonstrada e sem perspectiva (fora de soma monetizável)."""
    def soma(campo, cond):
        return float(sum((Decimal(str(x['perspectiva'][campo])).quantize(CENT) for x in itens
                          if x.get('perspectiva') and x['perspectiva'][campo] is not None and cond(x)), Decimal(0)))
    conta = lambda x: x.get('classe') in ('confirmada', 'estimada')
    prazos = [x['perspectiva']['prazo_meses'] for x in itens if x.get('perspectiva') and x['perspectiva']['prazo_meses'] is not None]
    jan = [x['perspectiva']['janela'] for x in itens if x.get('perspectiva') and x['perspectiva']['janela'].get('informada')]
    return {
        'identificado': soma('valor_identificado', conta),
        'com_via_demonstrada': soma('valor_com_via_demonstrada', lambda x: conta(x) and x['perspectiva']['monetizacao'] == 'demonstrada'),
        'confirmado_com_via_demonstrada': soma('valor_com_via_demonstrada',
                                               lambda x: x.get('classe') == 'confirmada' and x['perspectiva']['monetizacao'] == 'demonstrada'),
        'a_verificar': soma('valor_identificado', lambda x: conta(x) and x['perspectiva']['monetizacao'] == 'a_verificar'),
        'sem_perspectiva': soma('valor_identificado', lambda x: conta(x) and x['perspectiva']['monetizacao'] == 'sem_perspectiva'),
        'por_esforco': {e: sum(1 for x in itens if x.get('perspectiva') and x['perspectiva']['esforco'] == e) for e in ESFORCOS},
        'prazo_maximo_meses': max(prazos) if prazos else None,
        'janela': sorted({(j['periodo'], j['defasagem_meses']) for j in jan if j.get('periodo')}),
    }


def frase(d):
    """Uma linha para a carteira, o Sumário e o e-mail (sem jargão interno)."""
    if not d:
        return ''
    j = d['janela']
    defas = (f" Última apuração disponível: {_rotulo_mes(j['fim'])}, com defasagem de {j['defasagem_meses']} mês(es)."
             if j.get('informada') and j.get('defasagem_meses') else '')
    if d['monetizacao'] == 'demonstrada':
        partes = []
        if d['pagamento_recuperavel']:
            partes.append('houve guia paga que teria sido menor, com pedido de restituição possível')  # sem "a recuperar": o e-mail barra
        if d['prazo_meses'] is not None:
            partes.append(f"prazo estimado de {d['prazo_texto']}, considerando {d['premissas']}")
        if 'compensacao_do_debito_em_aberto' in d['vias_demonstradas']:
            partes.append(f"compensação do débito em aberto de {_reais(j['aberto_disponivel'])}, contado uma vez "
                          f"({d['prazo_texto']})")
        outras = [v for v in d['vias_demonstradas']
                  if v not in ('restituicao_do_pagamento', 'absorcao_por_debito_futuro', 'compensacao_do_debito_em_aberto')]
        if outras:
            partes.append('via disponível: ' + ', '.join(v.replace('_', ' ') for v in outras) + f" ({d['prazo_texto']})")
        return 'Via de monetização demonstrada: ' + '; '.join(partes) + '.' + defas
    if d['monetizacao'] == 'a_verificar':
        return ('Monetização a verificar (' + PRAZO_NAO_DEMONSTRADO + '): '
                + (d['checagem'] or d['falta_na_outra_via'] or 'falta uma verificação') + '.' + defas)
    base = f" Nos últimos seis meses ({j['periodo']}): {d['razao']}." if j.get('periodo') and d['razao'] else ''
    return ('Registrada sem aprofundamento, ' + PRAZO_NAO_DEMONSTRADO + ': hoje só aumentaria saldo credor'
            + (f" ({d['motivo']})" if d['motivo'] else '') + '.' + base + ' Retomar se: ' + (d['retomar_se'] or 'surgir via de uso') + '.' + defas)


def _triagem(caminho):
    spec = json.loads(Path(caminho).read_text(encoding='utf-8-sig'))
    decl = {k: v.get('perspectiva') for k, v in (spec.get('carteira') or {}).items() if isinstance(v, dict) and v.get('perspectiva') is not None}
    if not decl:
        print('[ERRO] nenhuma carteira.<id>.perspectiva na especificação: responda passado, os últimos 6 meses e outra via', file=sys.stderr)
        return 1
    itens = [{'id': k, 'valor': None, 'classe': 'estimada', 'economia_futura': False} for k in decl]
    pend = aplicar(itens, decl, data_analise=spec.get('data_analise'))
    for x in itens:
        d = x['perspectiva']
        if d:
            print(f"{x['id']}: {d['rotulo_esforco']} · {d['rotulo_monetizacao']} · {frase(d)}")
    for p in pend:
        print('[ERRO] ' + p['mensagem'], file=sys.stderr)
    return 1 if pend else 0


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    if len(sys.argv) != 3 or sys.argv[1] != 'triagem':
        print(__doc__)
        sys.exit(2)
    sys.exit(_triagem(sys.argv[2]))
