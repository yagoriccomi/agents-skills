"""Carteira econômica: quanto cada oportunidade vale, por que existe o direito, como vira dinheiro e até quando.

Achar o crédito não basta: o cliente decide pelo que consegue recuperar. Para cada oportunidade registrada e não
cancelada, a especificação informa em `carteira.<id>` (ou, com as mesmas chaves, em `apresentacao` no `registrar`):

  "familia":     "<id do catálogo de famílias>"              # opcional se a matriz "familias" já cita o achado
  "natureza":    "pacificado" | "nao_pacificado"             # a única classificação que vai ao cliente
  "fundamento":  "norma e precedente, em uma linha"
  "monetizacao": {"via": ["deducao_escrituracao", ...],      # ver VIAS
                  "como": "o que será feito, em linguagem do cliente",
                  "absorve_em": "grupo de débito que absorve o crédito",          # opcional
                  "condicao": "de que decisão de terceiro a realização depende"}   # obrigatório se houver parcela condicional
  "prescricao":  {"primeira_competencia": "AAAA-MM", "data_limite": "AAAA-MM-DD"}
  "composicao":  [{"parcela": "o que é", "valor": 0.0, "situacao": "<código de SITUACOES>", "prova": "externa|interna|estimativa"}]

A composição é a pergunta que evita superavaliar: de que é feito o valor e em que situação está cada parte. Só entram
no valor as parcelas cuja situação CONTA (pago em DARF livre, retenção não deduzida, crédito reconhecido…). Compensação
não homologada não é pagamento; compensação já homologada não devolve o crédito; acessório de crédito não reconhecido
cai com o principal. As parcelas que não contam ficam listadas: são o registro do que foi descartado e por quê.

Três dimensões que não se fundem (e nenhuma delas é o grau Baixo/Médio/Alto, que fica só para uso interno):
  validação do valor: confirmada | estimada | a_apurar      (do registro do achado)
  natureza jurídica:  pacificado | nao_pacificado           (não pacificado depende de ação judicial e não entra no Termo)
  realização:         direta | condicionada                 (condicionada depende de decisão de terceiro, descrita em `condicao`)
Economia futura não é recuperação: nunca entra no total confirmado e é apresentada por ano.

Quarta dimensão, independente das três (19/11/2026): a PERSPECTIVA DE MONETIZAÇÃO (`perspectiva`, contrato e regra em
monetizacao.py). Responde passado, futuro e outra via e decide o esforço: aprofundar, checagem pontual ou registrar e
seguir. Não muda classe, natureza nem valor; quem não tem uso demonstrado fica na carteira, fora da soma monetizável.

Violação vira pendência e deixa a versão PRELIMINAR (mesmo caminho do gate de cobertura); nada aqui levanta exceção.

Uso isolado:  python -I carteira.py "<achados.json>"        # imprime a carteira de uma versão já gravada
"""
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frentes import _texto
import judicial
import monetizacao

NATUREZAS = ('pacificado', 'nao_pacificado')
ROTULO_NATUREZA = {'pacificado': 'Pacificado', 'nao_pacificado': 'Não pacificado'}
ROTULO_CLASSE = {'confirmada': 'Confirmada', 'estimada': 'Estimada', 'a_apurar': 'A apurar', 'pendente': 'Pendente de decisão'}
VIAS = {
    'deducao_escrituracao': 'abater do próprio tributo na apuração, com retificação da escrituração',
    'compensacao': 'compensar com outros tributos federais (PER/DCOMP)',
    'restituicao': 'pedir restituição em dinheiro',
    'ressarcimento': 'pedir ressarcimento de crédito escritural',
    'retificacao_dcomp': 'retificar ou cancelar compensação ainda em análise, liberando o crédito usado sem necessidade',
    'saldo_escritural': 'aumentar saldo negativo, saldo credor ou prejuízo fiscal (efeito indireto)',
    'acao_judicial': 'depende de ação judicial',
    'economia_futura': 'reduz o tributo daqui para frente (não é recuperação)',
}
SITUACOES = {
    'pago_darf': ('firme', 'pago em DARF ou GPS livre, sem uso em pedido anterior'),
    'retido_nao_deduzido': ('firme', 'retenção sofrida ainda não deduzida, compensada ou pedida'),
    'credito_nao_tomado': ('firme', 'crédito escritural não apropriado'),
    'credito_reconhecido': ('firme', 'crédito de origem reconhecido ou homologado'),
    'saldo_disponivel': ('firme', 'saldo de crédito já reconhecido e ainda sem uso'),
    'compensado_em_analise': ('condicional', 'débito quitado por compensação ainda em análise'),
    'credito_em_analise': ('condicional', 'crédito de origem ainda em análise'),
    'compensado_homologado': ('nao', 'compensação já homologada: o crédito usado nela não volta'),
    'compensacao_nao_homologada': ('nao', 'compensação não homologada: o débito não foi quitado por ela'),
    'nao_pago': ('nao', 'débito em aberto ou em cobrança'),
    'credito_nao_reconhecido': ('nao', 'crédito de origem negado ou não reconhecido'),
    'ja_aproveitado': ('nao', 'já deduzido, compensado ou restituído'),
    'ja_pedido': ('nao', 'já consta de pedido anterior'),
    'prescrito': ('nao', 'fora do prazo de cinco anos'),
    'sobreposto': ('nao', 'mesmo crédito contado em outra oportunidade'),
    'sem_direito': ('nao', 'período ou parcela sem o fundamento'),
}
PROVAS = ('externa', 'interna', 'estimativa')
CHAVES = ('familia', 'natureza', 'fundamento', 'monetizacao', 'prescricao', 'composicao', 'verificacao_judicial', 'perspectiva')
CENT = Decimal('0.01')


def _pendencia(tipo, chave, mensagem):
    return {'tipo': tipo, 'chave': chave, 'mensagem': f'{tipo}: {mensagem}'}


def _dec(v):
    return Decimal(str(v)).quantize(CENT)


def _data(texto):
    return date.fromisoformat(texto) if re.fullmatch(r'\d{4}-\d{2}-\d{2}', _texto(texto)) else None


def reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def rotulo_classificacao(natureza):
    """Texto único que vai ao cliente (Sumário, Termo e e-mail)."""
    return ROTULO_NATUREZA.get(natureza)


def avaliar_carteira(spec, achados, investigacao=None, catalogo_familias=None):
    """Monta a carteira e confere o contrato econômico, jurídico e de monetização de cada oportunidade."""
    decl = spec.get('carteira') or {}
    familia_de = dict((investigacao or {}).get('familia_de') or {})
    exige = {f['id'] for f in (catalogo_familias or {}).get('familias', []) if f.get('exige_composicao')}
    hoje = _data(spec.get('data_analise')) or date.today()
    pend, avisos, itens = [], [], []
    perspectivas, pedidos = {}, {}       # triagem de monetização (monetizacao.py): respostas e pedidos ao cliente por achado
    ativos = {a['id'] for a in achados}
    for chave in sorted(set(decl) - ativos):
        pend.append(_pendencia('CARTEIRA_ACHADO_INEXISTENTE', chave, f'"carteira.{chave}" não corresponde a achado registrado'))

    for a in achados:
        if a['tipo'] != 'Oportunidade' or a['status'] == 'cancelado':
            continue
        i = a['id']
        ap = a.get('apresentacao') or {}
        d = {k: ap[k] for k in CHAVES if ap.get(k) is not None}
        d.update({k: v for k, v in (decl.get(i) or {}).items() if not str(k).startswith('_')})
        if d.get('perspectiva') is not None:
            perspectivas[i] = d['perspectiva']
        pedidos[i] = ap.get('documentos') or []
        classe = 'confirmada' if a['status'] == 'aprovado' else (ap.get('classe') if ap.get('classe') in ('estimada', 'a_apurar') else 'pendente')
        valor = a.get('valor')
        mon = d.get('monetizacao') if isinstance(d.get('monetizacao'), dict) else {}
        vias = [v for v in (mon.get('via') or []) if isinstance(v, str)]
        natureza = d.get('natureza')
        item = {'id': i, 'titulo': ap.get('titulo') or i, 'familia': d.get('familia') or familia_de.get(i), 'classe': classe,
                'natureza': natureza if natureza in NATUREZAS else None, 'classificacao': rotulo_classificacao(natureza),
                'fundamento': _texto(d.get('fundamento')), 'valor': valor, 'vias': vias, 'como': _texto(mon.get('como')),
                'absorve_em': _texto(mon.get('absorve_em')), 'condicao': _texto(mon.get('condicao')),
                # 2.3.0 (112, RV-R3): só via judicial = realização condicionada por natureza, sem parcela artificial;
                # 29/11/2026 (451, O11_PB): tese não pacificada também é condicionada, qualquer que seja a via declarada
                'realizacao': 'condicionada' if (vias and set(vias) == {'acao_judicial'}) or natureza == 'nao_pacificado' else 'direta',
                'economia_futura': 'economia_futura' in vias, 'prescricao': None, 'dias_ate_o_prazo': None,
                'judicial': None, 'judicial_frase': '', 'composicao': None, 'bruto': valor, 'nao_conta': 0.0, 'prova': {}, 'sobreposicao': __import__('totalizacao').ids(a), 'sobreposicao_rel': __import__('totalizacao').relacoes(a),
                'pendencia_documental': _texto(ap.get('pendencia')) if classe in ('estimada', 'a_apurar') else ''}
        if ap.get('impedimento'):
            item['impedida'] = True
        ae = d.get('analise_economica')
        if ae:
            # inteligência financeira (25/11/2026): recalculada aqui a partir das premissas (analise_economica.py)
            import analise_economica
            try:
                item['analise_economica'] = analise_economica.calcular(ae.get('premissas') if isinstance(ae, dict) and 'premissas' in ae else ae)
                item['analise_economica_resumo'] = analise_economica.resumo(item['analise_economica'])
            except ValueError as erro:
                pend.append(_pendencia('CARTEIRA_ANALISE_ECONOMICA_INVALIDA', i, f'{i}: análise econômica: {erro}'))
        itens.append(item)
        if classe == 'pendente':
            avisos.append(f'CARTEIRA_AGUARDA_DECISAO: {i} está pendente sem classe; entra na carteira quando for aprovado, estimado ou a apurar')
            continue

        # natureza jurídica e fundamento
        if natureza not in NATUREZAS:
            pend.append(_pendencia('CARTEIRA_SEM_NATUREZA', i, f'{i} exige natureza: pacificado ou nao_pacificado'))
        if not item['fundamento']:
            pend.append(_pendencia('CARTEIRA_SEM_FUNDAMENTO', i, f'{i} exige fundamento (norma e precedente em uma linha)'))
        grau = ap.get('grau')
        if natureza in NATUREZAS and grau and (natureza == 'nao_pacificado') != (grau in ('Alto', 'Muito alto')):
            pend.append(_pendencia('CARTEIRA_NATUREZA_GRAU_INCOERENTE', i,
                                   f'{i}: natureza {natureza} com grau interno {grau}; não pacificado usa grau Alto ou Muito alto e pacificado, '
                                   'Baixo ou Médio'))
        if ap.get('impedimento') and natureza != 'nao_pacificado':
            pend.append(_pendencia('CARTEIRA_IMPEDIDA_PACIFICADA', i, f'{i}: hipótese juridicamente impedida é não pacificada'))
        # Tese que depende de ação ou decisão judicial: a verificação processual vem antes da recomendação (skill pesquisa-processos-oportunidades).
        jud, p_jud, a_jud = judicial.avaliar(i, d.get('verificacao_judicial'), spec.get('processos_judiciais'), vias,
                                             judicial.exige_verificacao(item['familia'], natureza, vias, catalogo_familias))
        item['judicial'], item['judicial_frase'] = jud, judicial.frase(jud)
        pend += p_jud
        avisos += a_jud
        if classe == 'a_apurar':
            continue

        # monetização
        invalidas = [v for v in vias if v not in VIAS]
        if not vias or invalidas or not item['como']:
            pend.append(_pendencia('CARTEIRA_SEM_MONETIZACAO', i,
                                   f'{i} exige monetizacao {{via: [...], como: texto}}; vias aceitas {sorted(VIAS)}'
                                   + (f'; inválidas {invalidas}' if invalidas else '')))
        if natureza == 'nao_pacificado' and vias and 'acao_judicial' not in vias:
            pend.append(_pendencia('CARTEIRA_NAO_PACIFICADO_SEM_VIA_JUDICIAL', i, f'{i} é não pacificado: a via inclui acao_judicial'))
        if item['economia_futura']:
            if set(vias) != {'economia_futura'}:
                pend.append(_pendencia('ECONOMIA_FUTURA_MISTURADA', i, f'{i} mistura economia futura com recuperação: registre em achados separados'))
            if classe == 'confirmada':
                pend.append(_pendencia('ECONOMIA_FUTURA_NO_TOTAL', i, f'{i} é economia futura e não entra no total confirmado: registre como estimada'))

        # prazo
        pr = d.get('prescricao') if isinstance(d.get('prescricao'), dict) else {}
        limite = _data(pr.get('data_limite'))
        if limite:
            item['prescricao'] = {'primeira_competencia': _texto(pr.get('primeira_competencia')), 'data_limite': limite.isoformat()}
            item['dias_ate_o_prazo'] = (limite - hoje).days
            if limite < hoje:
                avisos.append(f'PRAZO_VENCIDO: {i} tem data-limite {limite.isoformat()} anterior à análise; confira se há competência prescrita no valor')
        elif pr.get('a_confirmar') is True and _texto(pr.get('documento')) and _texto(pr.get('criterio')):
            item['prescricao'] = dict(pr, data_limite=None)
            avisos.append(f'PRAZO_DEPENDE_PROVA: {i}: {pr["documento"]}')
        elif not item['economia_futura']:
            pend.append(_pendencia('CARTEIRA_SEM_PRAZO', i, f'{i} exige prescricao.data_limite (AAAA-MM-DD): o dia em que a primeira competência prescreve'))

        # composição do valor
        comp = d.get('composicao')
        if comp is None:
            if item['familia'] in exige:
                pend.append(_pendencia('COMPOSICAO_AUSENTE', i,
                                       f'{i} (família {item["familia"]}) exige composicao: de que é feito o valor e a situação de cada parcela'))
            continue
        problemas, conta, fora, prova, condicional, linhas = [], Decimal(0), Decimal(0), {}, False, []
        for n, p in enumerate(comp if isinstance(comp, list) else [None], 1):
            if (not isinstance(p, dict) or not _texto(p.get('parcela')) or p.get('situacao') not in SITUACOES
                    or isinstance(p.get('valor'), bool) or not isinstance(p.get('valor'), (int, float)) or p['valor'] < 0
                    or p.get('prova', 'interna') not in PROVAS):
                problemas.append(n)
                continue
            if p['situacao'] == 'sobreposto' and p.get('ref') not in ativos:
                pend.append(_pendencia('SOBREPOSICAO_SEM_REFERENCIA', i, f'{i}: parcela sobreposta exige "ref" com o achado que já conta esse crédito'))
            modo = SITUACOES[p['situacao']][0]
            v = _dec(p['valor'])
            linhas.append({'parcela': _texto(p['parcela']), 'valor': float(v), 'situacao': p['situacao'], 'conta': modo != 'nao',
                           'prova': p.get('prova', 'interna') if modo != 'nao' else None})
            if modo == 'nao':
                fora += v
                continue
            conta += v
            condicional = condicional or modo == 'condicional'
            tipo_prova = p.get('prova', 'interna')
            prova[tipo_prova] = float(_dec(prova.get(tipo_prova, 0)) + v)
        if problemas or not linhas:
            pend.append(_pendencia('COMPOSICAO_INVALIDA', i,
                                   f'{i}: parcela(s) {problemas or "ausentes"} fora do contrato {{parcela, valor >= 0, situacao, prova}}; '
                                   f'situações {sorted(SITUACOES)}; provas {list(PROVAS)}'))
            continue
        item.update(composicao=linhas, bruto=float(conta + fora), nao_conta=float(fora), prova=prova)
        if valor is not None and abs(_dec(valor) - conta) > CENT:
            pend.append(_pendencia('COMPOSICAO_NAO_FECHA', i,
                                   f'{i}: valor registrado {reais(valor)}, mas as parcelas que contam somam {reais(conta)} '
                                   f'(fora do valor: {reais(fora)}). Corrija o valor ou a situação das parcelas'))
        if condicional:
            item['realizacao'] = 'condicionada'
            if not item['condicao']:
                pend.append(_pendencia('REALIZACAO_CONDICIONADA_SEM_CONDICAO', i,
                                       f'{i} tem parcela em análise: informe monetizacao.condicao (de que decisão a realização depende)'))
        if classe == 'confirmada' and prova.get('estimativa'):
            pend.append(_pendencia('CONFIRMADA_COM_PARCELA_ESTIMADA', i,
                                   f'{i} é confirmada, mas {reais(prova["estimativa"])} do valor é estimativa: separe em achado estimado'))

    # Triagem de monetização: decide o esforço de cada frente (aprofundar, checagem pontual, registrar e seguir).
    # É independente do estado técnico: não muda classe, natureza nem valor do achado.
    pend += monetizacao.aplicar(itens, perspectivas, pedidos, hoje.isoformat())
    for item in itens:
        sem_prova = (item.get('perspectiva') or {}).get('pagamento_sem_prova')
        if sem_prova:
            avisos.append(f"PAGAMENTO_SEM_PROVA: {item['id']}: pago_dinheiro declarado sem prova_pagamento em "
                          f"{', '.join(sem_prova)}; tratado como dado ausente na triagem de monetização")
    itens.sort(key=_prioridade)
    for n, item in enumerate(itens, 1):
        item['prioridade'] = n
    corpo = {'versao': 1, 'data_analise': hoje.isoformat(), 'itens': itens, 'totais': _totais(itens), 'pendencias': pend, 'avisos': avisos}
    corpo['resumo'] = _resumo(corpo)
    return corpo


def em_monitoramento(item):
    """Frente registrada sem uso demonstrado (registrar e seguir): continua visível, em seção própria
    'Monitoramento — prazo não demonstrado', e fica fora de qualquer total disponível, monetizável, de execução
    imediata, de projeção de caixa e de prazo de recuperação."""
    return (item.get('perspectiva') or {}).get('esforco') == 'registrar_e_seguir'


def _prioridade(item):
    """Ordem de trabalho: prazo que vence em até 12 meses, depois pacificado, confirmada, realização direta e valor."""
    dias = item['dias_ate_o_prazo']
    urgente = dias is not None and dias <= 365
    parada = (item.get('perspectiva') or {}).get('esforco') == 'registrar_e_seguir'   # sem uso demonstrado: fim da fila de trabalho
    return (item['classe'] == 'pendente', parada, item['economia_futura'], not urgente, dias if urgente else 0, item['natureza'] != 'pacificado',
            item['classe'] != 'confirmada', item['realizacao'] != 'direta', -(item['valor'] or 0))


def _totalizacao(itens):
    import totalizacao
    return totalizacao.totalizar([{'id': x['id'], 'valor': x['valor'],
                                   'apresentacao': {'sobreposicao': x.get('sobreposicao_rel') or x.get('sobreposicao') or []}}
                                  for x in itens if x['valor'] is not None])


def _totais(itens):
    soma = lambda cond: float(sum((_dec(x['valor']) for x in itens if x['valor'] is not None and cond(x)), Decimal(0)))
    # hipótese juridicamente impedida (25/11/2026): valor teórico, fora de todo total e da monetização
    rec = lambda x: not x['economia_futura'] and not x.get('impedida') and x['classe'] in ('confirmada', 'estimada')
    return {
        'impedido_valor_teorico': soma(lambda x: x.get('impedida')),
        'confirmado_pacificado': soma(lambda x: rec(x) and x['classe'] == 'confirmada' and x['natureza'] == 'pacificado'),
        'confirmado_nao_pacificado': soma(lambda x: rec(x) and x['classe'] == 'confirmada' and x['natureza'] == 'nao_pacificado'),
        'estimado_fora_do_total': soma(lambda x: rec(x) and x['classe'] == 'estimada'),
        # o estimado se divide em executável (sem as frentes em monitoramento) e em monitoramento (só visível, nunca somado);
        # 2.3.0 (112, contratos §14): não pacificado fica fora do executável, em chave própria
        'estimado_executavel': soma(lambda x: rec(x) and x['classe'] == 'estimada' and not em_monitoramento(x)
                                    and x['natureza'] != 'nao_pacificado'),
        'estimado_nao_pacificado': soma(lambda x: rec(x) and x['classe'] == 'estimada' and x['natureza'] == 'nao_pacificado'),
        # totalização única (totalizacao.py): bruto, ajustes de sobreposição demonstrados e líquido do executável
        'totalizacao_executavel': _totalizacao([x for x in itens if rec(x) and x['classe'] == 'estimada'
                                                and not em_monitoramento(x) and x['natureza'] != 'nao_pacificado']),
        'em_monitoramento': soma(lambda x: rec(x) and em_monitoramento(x)),
        'realizacao_condicionada': soma(lambda x: rec(x) and x['realizacao'] == 'condicionada'),
        'economia_futura_por_ano': soma(lambda x: x['economia_futura']),
        'a_apurar': sum(1 for x in itens if x['classe'] == 'a_apurar'),
        'prova': {p: float(sum((_dec(x['prova'].get(p, 0)) for x in itens if rec(x)), Decimal(0))) for p in PROVAS},
        'sem_composicao': soma(lambda x: rec(x) and x['composicao'] is None),
        # identificado × com via de monetização demonstrada × sem perspectiva (fora de qualquer soma monetizável)
        'monetizacao': monetizacao.totais([x for x in itens if not x['economia_futura'] and not x.get('impedida')]),
    }


def _resumo(c):
    t = c['totais']
    prazos = [x for x in c['itens'] if x['dias_ate_o_prazo'] is not None and not em_monitoramento(x)]
    proximo = min(prazos, key=lambda x: x['dias_ate_o_prazo']) if prazos else None
    estimado = f"estimado (fora do total) {reais(t['estimado_fora_do_total'])}"
    if t.get('em_monitoramento'):
        estimado = (f"estimado executável (fora do total) {reais(t['estimado_executavel'])} · em monitoramento, prazo não "
                    f"demonstrado (não somado) {reais(t['em_monitoramento'])}")
    linha = (f"Carteira: {len(c['itens'])} oportunidade(s) · confirmado pacificado {reais(t['confirmado_pacificado'])} · "
             f"confirmado não pacificado {reais(t['confirmado_nao_pacificado'])} · {estimado} · "
             f"realização condicionada {reais(t['realizacao_condicionada'])} · economia futura {reais(t['economia_futura_por_ano'])}/ano · "
             f"a apurar {t['a_apurar']}")
    if proximo:
        linha += f" · prazo mais próximo {proximo['prescricao'].get('data_limite')} ({proximo['id']})"
    linhas = [linha + '.']
    if t.get('estimado_nao_pacificado'):
        linhas.append(f"Estimado não pacificado (fora do executável): {reais(t['estimado_nao_pacificado'])}.")
    tz = t.get('totalizacao_executavel')
    if tz and tz.get('ajustes'):
        import totalizacao
        linhas.append('Estimado executável — ' + totalizacao.texto(tz) + '.')
    impedidas = [x['id'] for x in c['itens'] if x.get('impedida')]
    if impedidas:                         # 25/11/2026: valor teórico segregado, nunca somado a confirmado ou disponível
        linhas.append(f"Hipóteses juridicamente impedidas: {len(impedidas)} ({', '.join(impedidas)}) · valor teórico "
                      f"{reais(t['impedido_valor_teorico'])}, fora de qualquer total: não é crédito confirmado nem disponível.")
    m = t['monetizacao']
    if any(m['por_esforco'].values()):
        linhas.append(f"Monetização: identificado {reais(m['identificado'])} · com via demonstrada {reais(m['com_via_demonstrada'])} "
                      f"(confirmado {reais(m['confirmado_com_via_demonstrada'])}) · a verificar {reais(m['a_verificar'])} · "
                      f"sem perspectiva de uso {reais(m['sem_perspectiva'])} (fora da projeção de recuperação) · "
                      f"aprofundar {m['por_esforco']['aprofundar']}, checagem pontual {m['por_esforco']['checagem_pontual']}, "
                      f"registrar e seguir {m['por_esforco']['registrar_e_seguir']}"
                      + (f" · prazo estimado de realização até {m['prazo_maximo_meses']:g} mês(es)" if m['prazo_maximo_meses'] is not None else '')
                      + (' · janela de 6 meses: ' + '; '.join(p + (f' (defasagem de {d} mês(es))' if d else '') for p, d in m['janela']) if m['janela'] else '')
                      + '.')
    if c['pendencias']:
        linhas.append(f"Carteira INCOMPLETA: {len(c['pendencias'])} pendência(s).")
        linhas += [' - ' + p['mensagem'] for p in c['pendencias'][:6]]
        if len(c['pendencias']) > 6:
            linhas.append(f" - … mais {len(c['pendencias']) - 6} em carteira.json")
    return '\n'.join(linhas)


def tabela_markdown(c):
    """Carteira em Markdown, na ordem de prioridade, com as quatro dimensões separadas: situação jurídica, risco de
    realização, potencial econômico e monetização. É o quadro que alimenta o e-mail e a conversa com o cliente."""
    saida = ['| Nº | Oportunidade | Situação jurídica | Risco de realização | Potencial econômico | Monetização | Perspectiva de monetização | Esforço | Prazo |',
             '|---|---|---|---|---|---|---|---|---|']
    monitor = [x for x in c['itens'] if em_monitoramento(x)]
    for x in c['itens']:
        if em_monitoramento(x):
            continue
        juridica = x['classificacao'] or '—'
        if x.get('judicial'):
            juridica += '; ' + x['judicial']['rotulo'].lower()
        risco = ROTULO_CLASSE[x['classe']] + ('; realização direta' if x['realizacao'] == 'direta'
                                              else '; condicionada: ' + (x['condicao'] or 'condição não informada'))
        valor = 'A apurar' if x['valor'] is None else reais(x['valor']) + ('/ano' if x['economia_futura'] else '')
        if x['composicao'] and x['nao_conta']:
            valor += f" (bruto {reais(x['bruto'])}; fora {reais(x['nao_conta'])})"
        como = x['como'] or '; '.join(VIAS[v] for v in x['vias'] if v in VIAS) or '—'
        if x['absorve_em']:
            como += '; absorve em ' + x['absorve_em']
        d = x.get('perspectiva')
        persp = (d['rotulo_monetizacao'] + '; ' + d['prazo_texto']) if d else '—'
        saida.append(f"| {x['prioridade']} | {x['titulo']} | {juridica} | {risco} | {valor} | {como} | {persp} | {d['rotulo_esforco'] if d else '—'} | "
                     f"{(x['prescricao'] or {}).get('data_limite', '—')} |")
    # IT17: judicial.avaliar devolve um resumo para todo item; a tabela só lista as teses cuja via é acao_judicial.
    teses = [x for x in c['itens'] if x.get('judicial') and 'acao_judicial' in (x.get('vias') or [])]
    if teses:
        saida += ['', 'Teses que dependem de ação ou decisão judicial:', '',
                  '| Tese | Processo localizado | Situação | Potencial econômico | Caminho de monetização | Próxima ação |', '|---|---|---|---|---|---|']
        for x in teses:
            j = x['judicial']
            procs = '; '.join(f"{p['numero']} ({p.get('tribunal', '')})" for p in j['processos']) or 'nenhum'
            situacao = j['rotulo'] + ('; ' + '; '.join(p.get('situacao', '') for p in j['processos']) if j['processos'] else '')
            caminho = (judicial.EFEITOS[j['efeito']] if j['efeito'] else '') or x['como'] or '—'
            valor = 'A apurar' if x['valor'] is None else reais(x['valor'])
            saida.append(f"| {x['titulo']} | {procs} | {situacao} | {valor} | {caminho} | {j['proxima_acao'] or '—'} |")
    if monitor:
        saida += ['', 'Monitoramento — prazo não demonstrado (visível; fora dos totais disponíveis, monetizáveis, de execução imediata, '
                      'da projeção de caixa e do prazo de recuperação):', '',
                  '| Oportunidade | Valor estimado | Monetizável hoje | Prazo | Motivo | Retomar se |', '|---|---|---|---|---|---|']
        for x in monitor:
            d = x['perspectiva']
            valor = 'A apurar' if x['valor'] is None else reais(x['valor'])
            saida.append(f"| {x['titulo']} | {valor} | {reais(0)} | {monetizacao.PRAZO_NAO_DEMONSTRADO.capitalize()} | "
                         f"{d['motivo'] or d['razao'] or '—'} | {d['retomar_se'] or '—'} |")
        saida += ['', f"Total em monitoramento (meramente estimado, não somado ao executável): {reais(c['totais'].get('em_monitoramento', 0))}."]
    triagem = [x for x in c['itens'] if x.get('perspectiva')]
    if triagem:
        m = c['totais']['monetizacao']
        saida += ['', f"Valor identificado {reais(m['identificado'])}; com via de monetização demonstrada {reais(m['com_via_demonstrada'])}; "
                      f"a verificar {reais(m['a_verificar'])}; sem perspectiva de uso {reais(m['sem_perspectiva'])} (fora da projeção de recuperação)."]
        for esforco, titulo in (('aprofundar', 'Aprofundar agora'), ('checagem_pontual', 'Checagem pontual (a verificação de menor esforço primeiro)'),
                                ('registrar_e_seguir', 'Em monitoramento — prazo não demonstrado (visíveis; fora de qualquer soma monetizável)')):
            grupo = [x for x in triagem if x['perspectiva']['esforco'] == esforco]
            if grupo:
                saida += ['', titulo + ':']
                for x in grupo:
                    d = x['perspectiva']
                    ref = 'valor a apurar' if d['valor_identificado'] is None else reais(d['valor_identificado'])
                    saida.append(f"- **{x['titulo']}** ({ROTULO_CLASSE[x['classe']].lower()}; {ref}): {monetizacao.frase(d)}"
                                 + (f" Base: {d['razao']}." if d['razao'] else ''))
    detalhes = []
    for x in c['itens']:
        if x['composicao']:
            fora = [p for p in x['composicao'] if not p['conta']]
            if fora:
                detalhes.append(f"- **{x['titulo']}**: valor bruto {reais(x['bruto'])}; fora do valor {reais(x['nao_conta'])} — "
                                + '; '.join(f"{p['parcela']} ({reais(p['valor'])}: {SITUACOES[p['situacao']][1]})" for p in fora) + '.')
    if detalhes:
        saida += ['', 'O que ficou fora do valor e por quê:'] + detalhes
    return '\n'.join(saida) + '\n'


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    _reg = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    _c = _reg.get('carteira')
    if not _c:
        print('[ERRO] versão sem carteira (anterior ao controle): rode o diagnóstico de novo', file=sys.stderr)
        sys.exit(1)
    print(_c['resumo'])
    print()
    print(tabela_markdown(_c))
