"""Estratégia por tributo, independente da seleção editorial e da classe técnica.

Recebe a carteira já filtrada para o canal. Não calcula direito tributário a partir
de pagamento, saldo ou pedido. Aloca somente parcelas confirmadas a recursos
líquidos individualizados, sem reutilizar o mesmo recurso em outra rota/tributo.
"""
from collections import Counter
from copy import deepcopy
from itertools import combinations
import re
from decimal import Decimal

def numero(v): return Decimal(str(v or 0))
def moeda(v): return float(round(v, 2))
def reais(v):
    if v is None: return 'a apurar'
    return 'R$ ' + f'{v:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')
def nome_tributo(t):
    if t in ('IRPJ', 'CSLL', 'IRPJ/CSLL'): return 'IRPJ/CSLL'
    return t or 'Outros'


def tributo_executivo(it):
    """O tributo no título executivo prevalece sobre a etiqueta técnica de origem."""
    titulo = (it.get('executivo') or {}).get('titulo') or it['titulo']
    tokens = set(re.findall(r'\b(IRPJ|CSLL|PIS|COFINS|ICMS|IPI|ISS|IRRF)\b', titulo.upper()))
    if tokens == {'IRPJ', 'CSLL'} or tokens == {'PIS', 'COFINS'} or tokens == {'ICMS', 'IPI'}:
        return '/'.join(t for t in ('IRPJ', 'CSLL', 'PIS', 'COFINS', 'ICMS', 'IPI') if t in tokens)
    if len(tokens) == 1:
        return next(iter(tokens))
    return it.get('tributo') or (it.get('executivo') or {}).get('tributo_origem') or 'Outros tributos'


# Vocabulário econômico da grade. O tributo técnico continua disponível para cálculos.
GRUPOS_COMERCIAIS = ('PIS/COFINS', 'IRPJ/CSLL', 'Previdenciário', 'ICMS', 'IPI', 'ISS',
                     'IRRF', 'FGTS', 'IPTU', 'ITBI', 'IBS/CBS', 'Simples Nacional', 'Outros')


def grupo_legado(it, familia=None):
    """Reconhece o efeito declarado quando o motor antigo gravou uma coluna de contribuição como tributo."""
    if (it.get('tipo') != 'Oportunidade' or it.get('executivo') or
            it.get('tributo') not in ('', 'COFINS', 'PIS') or not it.get('fundamento')):
        return None
    titulo = it.get('titulo') or ''
    if re.search(r'\b(PIS|COFINS)\b', titulo, re.I):
        return None
    for familias, padrao, grupo in (
        (('CRED_IPI',), r'\bIPI\b', 'IPI'),
        (('IRPJ_ADICOES_EXCLUSOES', 'IRPJ_DEDUCOES_INCENTIVOS', 'IRPJ_SALDO_NEGATIVO'),
         r'\b(IRPJ|CSLL|lucro presumido|juros sobre capital próprio)\b', 'IRPJ/CSLL'),
        (('RET_INSS',), r'\bINSS\b', 'Previdenciário'),
        (('RET_IRRF',), r'\bIRRF\b.*\bIRPJ\b', 'IRPJ/CSLL'),
    ):
        if (familia in familias if familia else it.get('grupo_comercial') == grupo) and re.search(padrao, titulo, re.I):
            return grupo
    return None


def grupo_comercial(it):
    ex = it.get('executivo') or {}
    titulo = (ex.get('titulo') or it.get('titulo') or '').upper()
    tecnico = (it.get('tributo') or '').strip()
    origem = (ex.get('tributo_origem') or '').strip()
    aliases = {'PIS': 'PIS/COFINS', 'COFINS': 'PIS/COFINS', 'IRPJ': 'IRPJ/CSLL',
               'CSLL': 'IRPJ/CSLL', 'CP': 'Previdenciário', 'INSS': 'Previdenciário',
               'INSS E RETENÇÕES': 'Previdenciário', 'OBRIGAÇÕES ACESSÓRIAS': 'Outros'}
    def normalizar(t):
        t = re.sub(r'^ICMS-[A-Z]{2}$', 'ICMS', t.upper())
        return aliases.get(t) or next((g for g in GRUPOS_COMERCIAIS if g.upper() == t), None)
    declarado = normalizar(it.get('grupo_comercial') or '')
    if declarado and grupo_legado(it) == declarado:
        return declarado
    if not tecnico and not origem:
        return declarado
    grupo, fonte = normalizar(tecnico), normalizar(origem)
    if origem.upper() == 'ICMS/IPI' and re.search(r'\b(DIFAL|CIAP|ICMS)\b', titulo) and 'IPI' not in titulo:
        return 'ICMS'
    if fonte and grupo and grupo != fonte:
        # Etiquetas legadas de PIS em créditos de IR retido e INSS. Exigir confirmação no texto.
        if fonte == 'IRPJ/CSLL' and re.search(r'\b(IRPJ|CSLL|IRRF|IR RETIDO)\b', titulo):
            return fonte
        if fonte == 'Previdenciário' and re.search(r'\b(INSS|PREVIDENCIÁRI\w*)\b', titulo):
            return fonte
        return None
    if fonte:
        return fonte
    if origem and not fonte:
        if 'TRIBUTOS FEDERAIS' in origem.upper():
            if re.search(r'\b(IRPJ|CSLL)\b', titulo):
                return 'IRPJ/CSLL'
            if grupo == 'Previdenciário' and re.search(r'\b(folha|INSS)\b', ex.get('situacao') or '', re.I):
                return grupo
        return None
    return grupo


def composicao_separavel(itens):
    for a, b in combinations(itens, 2):
        if set(a.get('achados') or []) & set(b.get('achados') or []):
            return False
        for x, y in ((a, b), (b, a)):
            relacoes = [r for r in x.get('sobreposicao_rel') or [] if r['id'] == y['id']]
            if y['id'] not in (x.get('sobreposicao') or []) and not relacoes:
                continue
            if not relacoes or any(r['tipo'] not in ('periodos_distintos', 'complementares')
                                   or r.get('valor_ajuste') for r in relacoes):
                return False
    return True

def calcular(cart, efetiva):
    confs={x['tributo']:x for x in cart.get('estrategia_tributos') or []}
    limites_unicos={}
    for cfg in confs.values():
        for rota in cfg.get('rotas',[]):
            for recurso in rota.get('recursos',[]):
                rid=recurso['id']; valor=recurso.get('liquido')
                if rid in limites_unicos and limites_unicos[rid] != valor:
                    raise ValueError('Recurso com limites conflitantes: '+rid)
                limites_unicos[rid]=valor
    grupos={}
    for it in efetiva.get('itens', []):
        if not it.get('ativo', True): continue
        grupos.setdefault(nome_tributo(tributo_executivo(it)), []).append(it)
    saida=[]; gasto_recurso={}; gasto_parcela={}
    # Ordem estável da análise, sem prioridade inferida pelo valor do cartão.
    ordem=list(dict.fromkeys([*confs, *grupos]))
    for tributo in ordem:
        itens=grupos.get(tributo, [])
        if not itens: continue
        cfg=confs.get(tributo,{})
        ops=[i for i in itens if i['tipo']=='Oportunidade']
        parcelas={p['id']:p for i in ops for p in i.get('parcelas', [])
                  if p.get('ativo',True) and not p.get('etapa_de')}
        ids={i['id'] for i in ops}; por_id={i['id']:i for i in ops}
        soma=lambda its,classe=None: moeda(sum((numero(p.get('valor')) for it in its for p in it.get('parcelas',[])
            if p.get('ativo',True) and not p.get('etapa_de') and (classe is None or p.get('classe')==classe)),Decimal(0)))
        confirmado=soma(ops,'confirmada'); composicoes=[]
        grupos_cfg = cfg.get('composicoes', [])
        usos = Counter(i for comp in grupos_cfg for i in comp['itens'])
        for comp in grupos_cfg:
            selecionados = [por_id[i] for i in comp['itens'] if i in ids]
            if not selecionados:
                continue
            # Um cartão reutilizado entre composições precisa de recorte explícito por parcela.
            # Os grupos históricos só indicam cartões. As frentes seguem discriminadas na tabela.
            separavel = all(usos[i['id']] == 1 for i in selecionados) and composicao_separavel(selecionados)
            tem_valor = any(p.get('valor') is not None for i in selecionados for p in i['parcelas']
                            if p.get('ativo', True) and not p.get('etapa_de'))
            composicoes.append(dict(comp, valor=soma(selecionados) if separavel and tem_valor else None,
                                    confirmado=soma(selecionados, 'confirmada') if separavel else 0,
                                    itens=[i['id'] for i in selecionados], separavel=separavel))
        rotas=[]
        for rota in cfg.get('rotas',[]) if ops else []:
            if rota.get('itens') and not ids.intersection(rota['itens']): continue
            r=deepcopy(rota); total=Decimal(0); limites=r.get('recursos') or []
            recursos={x['id']:x for x in limites}
            for a in r.get('alocacoes',[]):
                p=parcelas.get(a['parcela']); recurso=recursos.get(a['recurso'])
                if not p: continue # exclusão editorial não pode reaparecer na rota
                if not recurso or recurso.get('liquido') is None or not recurso.get('provas'):
                    raise ValueError('Alocação sem recurso líquido e prova: '+r['id'])
                if p.get('classe')!='confirmada' or p.get('valor') is None:
                    raise ValueError('Alocação exige crédito confirmado: '+p['id'])
                v=numero(a['valor']); pid=p['id']; rid=recurso['id']
                if v<0 or gasto_parcela.get(pid,Decimal(0))+v>numero(p['valor']):
                    raise ValueError('Parcela alocada acima do crédito: '+pid)
                if gasto_recurso.get(rid,Decimal(0))+v>numero(recurso['liquido']):
                    raise ValueError('Recurso reutilizado ou excedido: '+rid)
                gasto_parcela[pid]=gasto_parcela.get(pid,Decimal(0))+v
                gasto_recurso[rid]=gasto_recurso.get(rid,Decimal(0))+v;total+=v
            r['alocado']=moeda(total);rotas.append(r)
        alocado=moeda(sum((numero(r['alocado']) for r in rotas),Decimal(0)))
        detalhes=[]
        for it in itens:
            pr=it.get('prova_grupo') or {}
            ps=[p for p in it.get('parcelas',[]) if p.get('ativo',True) and not p.get('etapa_de')]
            ds=[d for d in it.get('pendencias',[]) if not d.get('parcelas') or set(d['parcelas']).intersection(p['id'] for p in ps)]
            detalhes.append({'id':it['id'],'titulo':it['titulo'],'tipo':it['tipo'],
                'valor':soma([it]) if any(p.get('valor') is not None for p in ps) else None,
                'confirmado':soma([it],'confirmada'),'usado':it.get('ja_aproveitado_referencia'),
                'uso_nota':it.get('aproveitamento_nota',''),
                'impedimento':pr.get('impedimento') or it.get('falta') or 'Ver evidência e condição da parcela.',
                'documento':('; '.join(dict.fromkeys(d.get('documento','') for d in ds[:3])) or pr.get('documento') or '') + ' — apenas competências selecionadas: ' + ', '.join(dict.fromkeys(str(p.get('competencia','')) for p in ps)),
                'destrava':pr.get('destrava') or 'A parcela selecionada, após validação do direito e exclusão do uso anterior.',
                'documentos_qtd':len(ds),'fonte':pr.get('fonte') or '; '.join(e.get('rotulo') or e.get('arquivo','') for e in it.get('evidencias',[])),
                'sobreposicao':bool(it.get('sobreposicao') or it.get('sobreposicao_externa'))})
        saida.append({'tributo':tributo,'confirmado':confirmado,'alocado':alocado,'restante_confirmado':moeda(numero(confirmado)-numero(alocado)),
            'conclusao':cfg.get('conclusao') if ops else 'Riscos selecionados neste tributo; nenhuma oportunidade selecionada.',
            'motivo_zero':cfg.get('motivo_zero') or 'Nenhuma parcela de crédito novo atingiu os requisitos de confirmação técnica. A revisão editorial não promove a classe.',
            'composicoes':composicoes,'rotas':rotas,'grupos':[g for g in detalhes if g['tipo']=='Oportunidade'],
            'riscos':[g for g in detalhes if g['tipo']=='Risco'],
            'capacidade':cfg.get('capacidade') if ops else None,'fontes':cfg.get('fontes',[]) if ops else [],
            'tabelas':cfg.get('tabelas',[]) if ops else [],'pendencias':cfg.get('pendencias',[]) if ops else []})
    return saida


def linha_composicao(c):
    if not c['separavel']:
        return (f"- {c['rotulo']}: valores discriminados por frente, sem subtotal para evitar dupla contagem. "
                     f"{c.get('nota', '')}").rstrip()
    qualificacao = ('Estimativa ou referência condicionada; fora do total confirmado.' if not c['confirmado']
                    else f"Parcela confirmada: {reais(c['confirmado'])}; eventual restante é estimativa condicionada.")
    return f"- {c['rotulo']}: **{reais(c['valor'])}**. {qualificacao} {c.get('nota', '')}"


def linhas_composicoes_conferidas(cart, efetiva, registro):
    """Autoriza só a linha do grupo cujos membros e soma constam do pacote revisado."""
    cards = {i['id']: i for i in efetiva['itens']}
    valores = {a['id']: numero(a['valor']) for a in registro['achados']
               if a['status'] != 'cancelado' and a.get('valor') is not None}
    for tributo in calcular(cart, efetiva):
        for comp in tributo['composicoes']:
            if not comp['separavel'] or comp['valor'] is None or len(comp['itens']) < 2:
                continue
            membros = [cards[i].get('achados') or [] for i in comp['itens']]
            if any(len(m) != 1 or m[0] not in valores for m in membros):
                continue
            if sum(valores[m[0]] for m in membros) == numero(comp['valor']):
                yield linha_composicao(comp), reais(comp['valor'])

def email(cart,efetiva):
    linhas=['**Estratégia de aproveitamento por tributo**','']
    for t in calcular(cart,efetiva):
        if not any(g['tipo']=='Oportunidade' for g in t['grupos']):continue
        linhas += [f"**{t['tributo']}**",'','\n'.join('Leitura técnica condicionada (valores não confirmados são estimativas). ' + l
                              if 'R$' in l else l for l in (t['conclusao'] or 'Estratégia ainda sem prova específica.').splitlines()),
                   f"Crédito novo confirmado: {reais(t['confirmado'])}. Destinação comprovada: {reais(t['alocado'])}. Saldo confirmado não alocado: {reais(t['restante_confirmado'])}."]
        if not t['confirmado']:linhas.append(t['motivo_zero'])
        linhas.extend(linha_composicao(c) for c in t['composicoes'])
        linhas += ['', 'Contexto documental do tributo: pagamentos, pedidos e saldos concorrentes abaixo não são valores de oportunidade selecionados.', '', '| Destino | Conclusão documental | Alocado | Condição e prazo |','|---|---|---:|---|']
        clean=lambda x:str(x or '').replace('|',' / ').replace('\n',' ')
        for r in t['rotas']:
            linhas.append('| '+' | '.join(map(clean,[r.get('titulo') or r.get('destino') or r.get('id',''),r.get('conclusao',''),reais(r['alocado']),r.get('destrava','')+' '+r.get('prazo','')]))+' |')
        if t['capacidade']:linhas+=['',t['capacidade']]
        linhas+=['','| Grupo / frente selecionada | Valor identificado | Impedimento e documento |','|---|---:|---|']
        for g in t['grupos']:
            if g['tipo']!='Oportunidade':continue
            qualificacao='Estimativa/referência condicionada, fora do total confirmado. ' if not g['confirmado'] else f"Parcela confirmada: {reais(g['confirmado'])}; eventual restante estimado. "
            linhas.append('| '+' | '.join(map(clean,[g['titulo'],reais(g['valor']),qualificacao+g['impedimento']+' Documento: '+g['documento']]))+' |')
        if t['fontes']:linhas+=['','Fontes: '+'; '.join(t['fontes'])+'.']
        linhas+=['']
    return '\n'.join(linhas)



GRUPOS_FINANCEIROS = ('PIS/COFINS', 'IRPJ/CSLL', 'INSS e retenções', 'ICMS', 'IPI')


def grupo_financeiro(nome):
    chave = (nome or '').upper().strip()
    if chave in ('PIS', 'COFINS', 'PIS/COFINS', 'PIS E COFINS'):
        return 'PIS/COFINS'
    if chave in ('IRPJ', 'CSLL', 'IRPJ/CSLL', 'IRPJ E CSLL'):
        return 'IRPJ/CSLL'
    if chave in ('INSS', 'PREVIDENCIÁRIO', 'RETENÇÕES NA FONTE', 'INSS E RETENÇÕES', 'IRRF'):
        return 'INSS e retenções'
    if chave in ('ICMS', 'IPI'):
        return chave
    return None


def _competencia_do_pedido(data):
    d = str(data or '')[:10]
    if re.fullmatch(r'\d{2}/\d{2}/\d{4}', d):
        return d[6:] + '-' + d[3:5]
    return d[:7]


def capacidade_executiva(cart, raiz=None):
    """Cruza papéis já emitidos, sem somar apuração fiscal e declaração do mesmo débito."""
    from pathlib import Path
    import carteira_painel as C
    import quitacao_debitos as Q
    from monetizacao import MIN_MESES_CAPACIDADE

    ano, mes = (int(x) for x in cart['data_analise'][:7].split('-'))
    fim = ano * 12 + mes - 1
    meses = [f'{i // 12:04d}-{i % 12 + 1:02d}' for i in range(fim - 12, fim)]
    quitacoes, livros, pedidos = [], [], []
    if raiz:
        raiz = Path(raiz)
        try:
            quitacoes, _ = Q.carregar_com_fonte(raiz)
        except FileNotFoundError:
            quitacoes = []
        base = raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'papeis'
        livros = (C.ler_json(base / 'capacidade_6m.json', {}) or {}).get('perspectiva_futuro') or []
        saldos = C.ler_json(raiz / '1. Documentos' / 'Dados' / 'perdcomp_saldo_credito.json', {}) or {}
        pedidos = saldos.get('docs') or []

    por_grupo = {g: [x for x in quitacoes if grupo_financeiro(x.get('grupo')) == g or
                     not grupo_financeiro(x.get('grupo')) and grupo_financeiro(x.get('tributo')) == g]
                 for g in GRUPOS_FINANCEIROS}
    caps = {n: C.capacidade(cart, n) for n in (6, 12)}
    resultado = []
    for grupo in GRUPOS_FINANCEIROS:
        fontes_fiscais = [f for f in livros if grupo_financeiro(f.get('tributo')) == grupo]
        lancamentos = por_grupo[grupo]
        documentos = {}
        for d in pedidos:
            tipo = d.get('tipo_credito') or ''
            alvo = ('IPI' if tipo == 'Ressarcimento de IPI' else
                    'INSS e retenções' if tipo == 'Contribuição Previdenciária Indevida ou a Maior' else None)
            if alvo == grupo and d.get('numero') and d.get('identidade_ok') and str(d.get('situacao') or '').lower() in ('ativo', 'ativa'):
                documentos[d['numero']] = d
        if grupo == 'IPI' and not (fontes_fiscais or lancamentos or documentos or
                                   any(grupo_financeiro(x.get('tributo')) == grupo for x in cart.get('estrategia_tributos') or [])):
            continue
        grupo_resultado = {'grupo': grupo, 'janelas': {}}
        for n in (12, 6):
            janela = meses[-n:]
            selecionados = [x for x in lancamentos if x.get('pa') in janela]
            dados = Q.avaliar(selecionados)['totais'] if selecionados else {}
            pagos = [x.get('pago') for x in selecionados if x.get('pago') is not None and
                     (x['pago'] == 0 or x.get('darfs'))]
            # A escrituração é fonte do apurado. A declaração fornece a conciliação de quitação em paralelo.
            fiscais = [x for f in fontes_fiscais for x in (f.get('competencias_12') or f.get('competencias') or [])
                       if x.get('competencia') in janela and x.get('debito_apurado') is not None]
            fim_fiscal = max((x['competencia'] for x in fiscais), default=None)
            saldos_proprios = [x['saldo_transportado'] for x in fiscais
                               if x['competencia'] == fim_fiscal and x.get('saldo_transportado') is not None]
            vias = [c for v, c in caps[n].items() if grupo_financeiro(v) == grupo or
                    any(x.get('via') == v and grupo_financeiro(x.get('tributo')) == grupo for x in cart.get('capacidade') or [])]
            completos = len({x['pa'] for x in selecionados})
            capacidade = vias[0] if len(vias) == 1 else {}
            versao = capacidade.get('via')
            base_liquida = next((x.get('base_debito') for x in cart.get('capacidade') or [] if x.get('via') == versao), None)
            if base_liquida != 'bruta':
                capacidade = {}  # a série deve identificar o bruto antes das deduções, evitando abatimento em duplicidade
            ultimos = [x for x in documentos.values() if _competencia_do_pedido(x.get('data')) in janela
                       and x.get('tipo_documento') in ('Pedido de Restituição', 'Pedido de Ressarcimento')]
            grupo_resultado['janelas'][n] = {
                'inicio': janela[0], 'fim': janela[-1], 'meses_declarados': completos,
                'meses_apurados': len({x['competencia'] for x in fiscais}),
                'apurado': moeda(sum(numero(x['debito_apurado']) for x in fiscais)) if fiscais else None,
                'declarado': dados.get('declarado'), 'deduzido': dados.get('deducoes'),
                'recolhido': moeda(sum(map(numero, pagos))) if pagos else None,
                'media_recolhida': (moeda(sum(map(numero, pagos)) / n)
                                    if completos == n and len(pagos) == len(selecionados) else None),
                'compensado': dados.get('compensado'), 'aberto_informado': dados.get('aberto'),
                'aberto_elegivel': (capacidade.get('meses') or [{}])[-1].get('aberto_elegivel')
                                   if (capacidade.get('meses') or [{}])[-1].get('prova_aberto_elegivel') else None,
                'recuperado': moeda(sum(numero(x.get('restituido')) for x in selecionados)) if selecionados else None,
                'guias_em_pedido_ou_restituidas': dados.get('guia_ja_pedida'),
                'pedidos_documentados': len(ultimos),
                'valor_pedido': (moeda(sum(numero(x['pedido_ressarcimento']) for x in ultimos))
                                 if ultimos and all(x.get('pedido_ressarcimento') is not None for x in ultimos) else None),
                'saldo_escritural': moeda(sum(map(numero, saldos_proprios))) if fontes_fiscais and len(saldos_proprios) == len(fontes_fiscais) else None,
                'saldo_competencia': fim_fiscal,
                'capacidade_liquida': capacidade.get('liquida_total'),
                'media_mensal': capacidade.get('media_mensal'),
                'recorrente': (sum((m.get('liquida') or 0) > 0 for m in capacidade.get('meses') or []) >= MIN_MESES_CAPACIDADE
                               if n == 6 and capacidade.get('liquida_total') is not None else False),
                'via_capacidade': capacidade.get('via'),
            }
        resultado.append(grupo_resultado)
    return resultado


def plano_executivo(cart, efetiva, raiz=None, *, pontos=None):
    """Projeção de apresentação das alocações já provadas e da seleção comercial de riscos."""
    from collections import defaultdict
    from math import ceil
    import carteira_painel as C
    from conferir_canais import valor_canal, classe_canal

    if raiz:
        from pathlib import Path
        pasta = Path(raiz) / '2. Diagnóstico'
        dados = ler_conciliacao(pasta,cart,True)
        if dados:
            return _plano_conciliado(cart,efetiva,dados,pontos)
        if cart.get('gerada_automaticamente') or cart.get('pipeline'):
            return None
    ativos = {i['id']: i for i in efetiva['itens'] if i.get('ativo', True)}
    oportunidades = {i: it for i, it in ativos.items() if it['tipo'] == 'Oportunidade' and not it.get('impedida')}
    selecionados = {i: it for i, it in ativos.items() if it['tipo'] == 'Risco' and
                    (it.get('decisao') or {}).get('regularizacao') is True}
    dono = {p['id']: i for i, it in oportunidades.items() for p in it['parcelas']
            if p.get('ativo', True) and not p.get('etapa_de')}
    dados_capacidade = capacidade_executiva(cart, raiz)
    recentes = {x['grupo']: x['janelas'][6] for x in dados_capacidade}
    vias, provisoes, proposta = defaultdict(list), defaultdict(list), []
    sem_consumo = defaultdict(set)
    aplicados = defaultdict(lambda: Decimal(0))
    for tributo in calcular(cart, efetiva):
        for rota in tributo['rotas']:
            titulo = rota.get('titulo') or rota.get('destino') or ''
            for i in rota.get('itens') or []:
                if i in oportunidades and titulo and titulo not in vias[i]:
                    vias[i].append(titulo)
            recursos = {r['id']: r for r in rota.get('recursos') or []}
            for a in rota.get('alocacoes') or []:
                i, recurso = dono.get(a['parcela']), recursos.get(a['recurso']) or {}
                if not i or not a.get('valor'):
                    continue
                if recurso.get('risco'):
                    risco = recurso['risco']
                    if (risco in selecionados and classe_canal(selecionados[risco]) == 'confirmada'
                            and recurso.get('debito_id') and recurso.get('compatibilidade_comprovada') is True
                            and recurso.get('fundamento') and recurso.get('provas')):
                        proposta.append((risco, i, recurso['debito_id'], recurso['id'], numero(a['valor'])))
                elif titulo:
                    if recurso.get('debito_id'):
                        sem_consumo[recurso['debito_id']].add(recurso['id'])
                    provisoes[i].append({'via': titulo, 'valor': a['valor']})
                    aplicados[i] += numero(a['valor'])

    vinculos_debito, gasto_risco = defaultdict(set), defaultdict(lambda: Decimal(0))
    for risco, _, debito, recurso, valor in proposta:
        vinculos_debito[debito].add((risco, recurso))
        gasto_risco[risco] += valor
    seguras = all(len(v) == 1 and d not in sem_consumo for d, v in vinculos_debito.items()) and all(
        v <= numero(valor_canal(selecionados[i])) for i, v in gasto_risco.items())
    seguras = seguras and all(len(v) == 1 for v in sem_consumo.values())
    alocadas = {i for _, i, _, _, _ in proposta} | set(aplicados)
    seguras = seguras and composicao_separavel([oportunidades[i] for i in alocadas]) and composicao_separavel(
        [selecionados[i] for i in gasto_risco])
    if not seguras:
        gasto_risco.clear()
        provisoes.clear()

    tot = C.totais(efetiva)
    credito = numero(tot['confirmado'])
    consumido = sum(gasto_risco.values(), Decimal(0))
    if consumido > credito:
        gasto_risco.clear()
        consumido = Decimal(0)
    riscos = []
    for i, it in selecionados.items():
        declaracao = it.get('regularizacao') or {}
        caixa = declaracao.get('desembolso') if declaracao.get('prova_desembolso') else None
        v = valor_canal(it)
        if caixa is not None and (v is None or numero(caixa) < 0 or numero(caixa) + gasto_risco[i] > numero(v)):
            caixa = None
        riscos.append({'titulo': (it.get('executivo') or {}).get('titulo') or it['titulo'],
                       'compensavel': moeda(gasto_risco[i]) if gasto_risco[i] else None, 'desembolso': caixa,
                       'obrigacoes': declaracao.get('obrigacoes') or []})
    restante = credito - consumido
    grupos_credito = {grupo_financeiro(tributo_executivo(oportunidades[i])) for i in oportunidades
                      if classe_canal(oportunidades[i]) == 'confirmada'}
    prazo = None
    if len(grupos_credito) == 1 and credito > 0 and seguras:
        grupo = next(iter(grupos_credito))
        cap = recentes.get(grupo) or {}
        # Só projeta saldo na via recorrente expressamente conciliada. A prova vale para o crédito e a mesma via.
        direto = cap.get('via_capacidade')
        itens_confirmados = [it for it in oportunidades.values() if classe_canal(it) == 'confirmada']
        if (direto and cap.get('recorrente') and cap.get('media_mensal') and
                all((p.get('via') == direto and p.get('demonstrado') and p.get('efeito') in ('uso_futuro', 'recompoe_saldo'))
                    for it in itens_confirmados for p in it['parcelas']
                    if p.get('ativo', True) and not p.get('etapa_de') and p.get('valor') is not None)):
            prazo = [ceil(credito / numero(cap['media_mensal'])), ceil(restante / numero(cap['media_mensal']))]
    return {'capacidade': dados_capacidade, 'vias': dict(vias), 'alocacoes': dict(provisoes),
            'confirmado': moeda(credito), 'consumido': moeda(consumido), 'saldo': moeda(restante),
            'destinacao_comprovada': moeda(sum((numero(a['valor']) for v in provisoes.values() for a in v), Decimal(0))),
            'prazo': prazo, 'riscos': riscos, 'selecionados': list(selecionados),
            'riscos_disponiveis': [i for i, it in ativos.items() if it['tipo'] == 'Risco'],
            'estimado': tot['estimado'], 'condicionado': tot['estimado_nao_pacificado']}



def linhas_plano_executivo(plano):
    if plano.get('conclusao'):
        return ['**Recuperação e regularização**','',plano['conclusao'][0],'',plano['conclusao'][1],'']
    def valor(v):
        return reais(v) if v is not None else 'a confirmar'

    linhas = ['**5. Capacidade de monetização**', '',
              'Os valores históricos mostram o que foi apurado, declarado e quitado. A capacidade projetada exige '
              'débitos elegíveis na mesma via, livres de deduções, compensações e créditos concorrentes.', '']
    for n in (12, 6):
        inicio = plano['capacidade'][0]['janelas'][n]['inicio']
        fim = plano['capacidade'][0]['janelas'][n]['fim']
        linhas += [f'**{n} meses fechados ({inicio} a {fim})**', '',
                   '| Tributo | Meses apurados / declarados | Apurado / declarado | Recolhido / compensado | Deduções | Capacidade líquida / média mensal |',
                   '|---|---|---|---|---|---|']
        for g in plano['capacidade']:
            c = g['janelas'][n]
            linhas += [f"| {g['grupo']} | {c['meses_apurados']} / {c['meses_declarados']} | "
                       f"{valor(c['apurado'])} / {valor(c['declarado'])} | "
                       f"{valor(c['recolhido'])} / {valor(c['compensado'])} | {valor(c['deduzido'])} | "
                       f"{valor(c['capacidade_liquida'])} / {valor(c['media_mensal'])} |"]
        linhas += ['', 'A cobertura é informada por fonte. Nos períodos incompletos, os valores abrangem apenas os meses documentados.', '']
        medias = [f"{g['grupo']}: {valor(g['janelas'][n]['media_recolhida'])}" for g in plano['capacidade']
                  if g['janelas'][n]['media_recolhida'] is not None]
        if medias:
            linhas += ['Recolhimento histórico médio por mês, nas séries completas: ' + ' · '.join(medias) + '.', '']
    linhas += ['**Saldos e utilizações anteriores**', '',
               '| Tributo | Último saldo escritural | Guias em pedido ou restituídas | Recuperado | Pedidos documentados | Débitos em aberto / elegíveis |',
               '|---|---|---|---|---|---|']
    for g in plano['capacidade']:
        c = g['janelas'][12]
        saldo = f"{valor(c['saldo_escritural'])} ({c['saldo_competencia']})" if c['saldo_escritural'] is not None else 'a confirmar'
        pedidos = (f"{c['pedidos_documentados']} ({valor(c['valor_pedido'])})"
                   if c['pedidos_documentados'] else 'sem pedido vinculado na fonte')
        linhas += [f"| {g['grupo']} | {saldo} | {valor(c['guias_em_pedido_ou_restituidas'])} | "
                   f"{valor(c['recuperado'])} | {pedidos} | {valor(c['aberto_informado'])} / {valor(c['aberto_elegivel'])} |"]
    prazo = plano['prazo'] or [None, None]
    tempo = lambda n: f'{n} mês(es)' if n is not None else 'a confirmar'
    linhas += ['', 'O saldo escritural depende da via aplicável. Os pedidos e as recuperações anteriores aparecem '
               'para conciliação e ficam fora da capacidade futura.', '',
               '**6. Estratégia de recuperação e regularização**', '',
               f"Das oportunidades confirmadas, {reais(plano['confirmado'])} compõem a base de planejamento. "
               f"A destinação comprovada soma {reais(plano['destinacao_comprovada'])}. Estimativas e teses condicionadas "
               'permanecem no resumo em grupos separados.', '',
               '| Cenário | Créditos usados na regularização | Base confirmada remanescente | Prazo de aproveitamento |',
               '|---|---|---|---|',
               f"| A — Recuperação sem regularização | {reais(0)} | {reais(plano['confirmado'])} | {tempo(prazo[0])} |"]
    if not plano['riscos']:
        linhas += ['| B — Recuperação com regularização | Aguardando seleção dos riscos | A confirmar | A confirmar |', '',
                   'O cenário B depende da escolha dos passivos, da confirmação dos débitos em aberto e da compatibilidade '
                   'entre cada crédito e cada débito.', '']
    else:
        linhas += [f"| B — Recuperação com regularização | {reais(plano['consumido'])} comprovados | "
                   f"{reais(plano['saldo'])} após usos comprovados | {tempo(prazo[1])} |", '',
                   '| Risco selecionado | Valor passível de compensação | Desembolso | Obrigações a corrigir |',
                   '|---|---|---|---|']
        for r in plano['riscos']:
            obrigacoes = ', '.join(r['obrigacoes']) or 'ver próximo passo do risco'
            linhas += [f"| {r['titulo']} | {valor(r['compensavel'])} | {valor(r['desembolso'])} | {obrigacoes} |"]
        linhas += ['', 'O saldo considera apenas as utilizações comprovadas. A execução depende da validação e da autorização do cliente.', '']
    return linhas


# --- Conciliar antes do painel ---
# A assinatura identifica o diagnóstico, as memórias e as fontes, nunca a seleção.
def _fontes_financeiras(d, cart):
    from pathlib import Path
    d = Path(d)
    docs = d.parent / '1. Documentos'
    base = d / '_Análise das consultas' / '_base'
    pacote = base.parent / 'Execucoes PF' / 'diagnosticos' / cart['versao_diagnostico']
    if not pacote.resolve().is_relative_to(base.parent.resolve()):
        raise ValueError('Pacote fora da empresa')
    a = {'achados': pacote / 'achados.json', 'julgamento': base.parent / 'julgamento.json'}
    from arquivos_producao import consulta_financeira
    for k in ('098','100','101','104','105'):
        a[k] = consulta_financeira(d, k, pacote, (cart.get('cliente') or {}).get('nome'))
    for k in ('debitos_quitacao','perdcomp_saldo_credito','dctfweb_pdf_apuracao','parcelamentos_debitos',
              'situacao_fiscal','perdcomp_parsed'):
        a[k] = docs / 'Dados' / (k + '.json')
    for livro, regs in [('ecf','0010'),('efd_icms','E110 E520'),('efd_contrib','M100 M500 1100 1500 M200 M600')]:
        for k in regs.split():
            a[k] = base / 'sped' / livro / (k + '.parquet')
    for p in (docs / 'PERDCOMP').glob('consulta_processamento_*.xlsx'):
        if not p.stem.endswith('_triagem'):
            a[p.name] = p
    for p in (docs / 'PERDCOMP').glob('LEIA-ME*.txt'):
        a['coleta'] = p
    for p in (docs / 'PERDCOMP').glob('*.pdf'):
        a[p.name] = p
    return a


def _marca_financeira(cart, arquivos):
    import qualidade_comercial as Q
    import monetizacao as M
    from pathlib import Path
    marca = {k: (p.name, s.st_size, s.st_mtime_ns) if p.is_file() and (s := p.stat()) else None
             for k,p in arquivos.items()}
    if arquivos.get('julgamento') and arquivos['julgamento'].is_file():
        import carteira_painel as C
        revisoes = C.ler_json(arquivos['julgamento']).get('carteira') or {}
        marca['julgamento'] = {k: v['classificacao_financeira'] for k,v in revisoes.items()
                               if v.get('classificacao_financeira')}
        if marca['julgamento'] and arquivos['achados'].is_file():
            pacote = arquivos['achados'].parent.resolve()
            bases = {}
            for achado in C.ler_json(arquivos['achados']).get('achados', []):
                if achado.get('id') in marca['julgamento']:
                    caminho = (pacote / (achado.get('base') or '')).resolve()
                    if not caminho.is_relative_to(pacote):
                        raise ValueError('Base da classificação financeira fora do pacote')
                    bases[achado['id']] = Q.sha(caminho) if caminho.is_file() else None
            marca['bases_revisadas'] = bases
    return Q.assinatura([cart['versao_diagnostico'], cart.get('data_analise'), cart.get('cliente',{}).get('cnpj'),
                         [(i['id'],i.get('parcelas'),i.get('natureza'),i.get('tributo'),i.get('regularizacao'),
                           i.get('monetizacao'),i.get('sobreposicao_rel'),i.get('grupo_comercial')) for i in cart['itens']],
                         cart.get('estrategia_tributos'), marca, Q.sha(Path(__file__)), Q.sha(Path(M.__file__))])


def ler_conciliacao(d, cart, verificar=False):
    import carteira_painel as C
    import qualidade_comercial as Q
    p = C.ctrl(d) / 'monetizacao.json'
    v = C.ler_json(p,{}) or {}
    if not v or v.get('pacote') != cart.get('versao_diagnostico'):
        return None
    if verificar and v['marca'] != _marca_financeira(cart, _fontes_financeiras(d, cart)):
        return None
    if v.get('assinatura') != Q.assinatura(v['dados']):
        raise ValueError('Conciliação financeira alterada')
    return v['dados']


def _trimestre(pa):
    return pa[:4] + '-T' + str((int(pa[5:7])-1)//3 + 1)


def _origem_ipi(p, numero_per, cnpj):
    if not p or not p.is_file():
        return None
    import fitz
    with fitz.open(p) as pdf:
        texto = ' '.join(' '.join(pdf[i].get_text().split()) for i in range(min(5,len(pdf))))
    tri = re.search(r'Trimestre do Cr.dito\s+([1-4])\D{1,26}(\d{4})', texto, re.I)
    if tri and numero_per in texto and cnpj and cnpj in re.sub(r'\D','',texto):
        return tri[2] + '-T' + tri[1]
    return None


def _historico(serie):
    from monetizacao import media_projetavel
    r = {}
    for n in (12,6):
        meses = sorted(serie)[-n:]
        val = sum((numero(serie[m]) for m in meses), Decimal(0))
        r[str(n)] = dict(meses=meses, soma=moeda(val), media=moeda(val/len(meses)) if meses else None)
    r['projecao'] = media_projetavel(serie)
    return r


def _demanda(quita, web, fim, regimes):
    from collections import defaultdict
    import quitacao_debitos as Q
    rubricas = {'1082':'Segurados','1099':'Segurados','1138':'Patronal','1646':'GILRAT',
                '1162':'Retenção previdenciária','0561':'IRRF','1708':'IRRF','8045':'IRRF','3208':'IRRF',
                '5952':'CSRF','5979':'CSRF','5960':'CSRF','5987':'CSRF'}
    rubricas.update(dict.fromkeys('1170 1176 1181 1184 1200 1191 1196 1213 1218 1221 1225 1230'.split(),'Terceiros'))
    meses = sorted(m for m,x in web.items() if re.fullmatch(r'\d{4}-(0[1-9]|1[012])',m) and m < fim and m != '1980-01'
                   and x.get('ponte_ok'))[-12:]
    linhas = []
    for x in quita:
        m, cod = x['pa'], str(x['codigo']).zfill(4)
        if m not in meses or not x.get('declarado'):
            continue
        rub = rubricas.get(cod) or grupo_financeiro(x['grupo']) or x['tributo']
        if 'CBS' in x['tributo'].upper():
            rub = 'CBS'
        # A consulta 101 já separou 13º e deduções. Pagar duas vezes não duplica a demanda.
        v = Q.avaliar([x])['totais']
        conc = max(numero(x.get('comp_web')), numero(v['compensado']))
        livre = max(Decimal(0),numero(v['declarado'])-numero(v['deducoes'])-conc-numero(x.get('parcelado')))
        pago = min(livre,numero(v['pago_livre'])) if x.get('darfs') else Decimal(0)
        codweb = [y for y in web[m]['codigos'] if y['codigo'].split('-')[0]==cod and not y['codigo'].endswith('-21')]
        ok = bool(codweb) and abs(sum(numero(y['debito']) for y in codweb)-numero(v['declarado'])) < Decimal('.01')
        if not ok or x.get('nao_vinculadas') or x.get('sem_lastro'):
            pago = Decimal(0)
        if rub=='IRPJ/CSLL':
            mod = regimes.get(m[:4],{})
            if not (mod.get('forma')=='T' and cod in ('0220','6012','2089','2372')):
                pago = Decimal(0)
        linhas.append(dict(pa=m,codigo=cod,grupo=rub,recorrente=cod in rubricas,conferido=ok,
                           dia20=cod in rubricas,declarado=v['declarado'],deducoes=v['deducoes'],
                           pago=v['pago'],compensado=moeda(conc),parcelado=x.get('parcelado') or 0,
                           aberto=v['aberto'],absorvido=moeda(pago)))
    def serie(k,grupo=None):
        return {m:moeda(sum(numero(x[k]) for x in linhas if x['pa']==m and
                    (x['grupo']==grupo if grupo else x['recorrente']))) for m in meses if any(
                     x['recorrente'] and x['pa']==m for x in linhas)}
    r = {k:_historico(serie(k)) for k in ('declarado','deducoes','pago','compensado','parcelado','aberto','absorvido')}
    r['linhas'] = linhas
    r['grupos'] = {g:{k:_historico(serie(k,g)) for k in ('declarado','absorvido')} for g in sorted({x['grupo'] for x in linhas})}
    return r


def consolidar_financeiro(d, cart):
    """Somente no fechamento ou na atualização solicitada. Nenhum novo processamento fiscal."""
    from pathlib import Path
    import openpyxl
    import pyarrow.parquet as pq
    from collections import defaultdict
    import carteira_painel as C
    import qualidade_comercial as Q
    d = Path(d)
    a = _fontes_financeiras(d, cart)
    marca = _marca_financeira(cart,a)
    anterior = ler_conciliacao(d,cart,True)
    if anterior:
        return anterior
    ausentes = [k for k,f in a.items() if not f.is_file()]
    def dados(k):
        return C.ler_json(a[k],{}) or {}
    def reg(k):
        return pq.read_table(a[k]).to_pylist() if a[k].is_file() else []
    def plan(k,aba):
        if k in ausentes:
            return []
        livro = openpyxl.load_workbook(a[k],read_only=True,data_only=True)
        try:
            if aba not in livro.sheetnames:
                ausentes.append(k+' / '+aba)
                return []
            return list(livro[aba].values)
        finally:
            livro.close()
    fim = cart['data_analise'][:7]
    cnpj = re.sub(r'\D','',''+str(cart.get('cliente',{}).get('cnpj','')))
    geral = plan('105','Resumo')
    fontes_cnpj = [cnpj, dados('situacao_fiscal').get('cabecalho',{}).get('cnpj'),
                    dados('parcelamentos_debitos').get('empresa'), str(geral[0][0]).split(' ')[0] if geral else None]
    ids = {re.sub(r'\D','',str(x)) for x in fontes_cnpj if x and len(re.sub(r'\D','',str(x)))==14}
    if len({x[:8] for x in ids}) > 1:
        raise ValueError('Titulares diferentes entre carteira, 105 e situação fiscal')
    cnpj = cnpj or (next(iter(ids)) if len(ids)==1 else '')
    resumo = {r[0]:r[3] for r in geral[3:] if r[0] and isinstance(r[3],(float,int))}
    base105 = {(str(r[2]),str(r[3]).zfill(4),r[1]):r for r in plan('105','Pagamentos')[1:] if r[2]}
    pedidos105 = {r[0]:r for r in plan('105','Pedidos')[1:] if r[0]}
    docs100 = {str(r[1]):r for r in plan('100','Documentos')[1:] if r[1]}
    saldo100 = dados('perdcomp_saldo_credito')
    docs = {x['numero']:x for x in saldo100.get('docs',[])}
    adicionais = {}
    for nome in sorted(a):
        if nome.startswith('consulta_processamento_'):
            for linha in plan(nome,'data')[1:]:
                if linha[0] and linha[0] not in docs100:
                    adicionais[linha[0]] = dict(data=linha[1],credito=linha[2],tipo=linha[3],situacao=linha[4])
    coleta = a['coleta'].read_text(encoding='utf-8-sig',errors='replace').splitlines()[0] if 'coleta' in a else None
    pedidos = {}
    for x in saldo100.get('creditos',[]):
        k = x['chave']
        if k in pedidos:
            raise ValueError('Origem repetida na consulta 100')
        raiz = x.get('raiz')
        z = docs.get(raiz,{})
        tri = None
        if x.get('tributo') == 'Ressarcimento de IPI':
            tri = _origem_ipi(a.get(z.get('arquivo')),raiz,cnpj)
        conferido = (k in pedidos105 and pedidos105[k][7]==x.get('saldo_final')
                     and all(u in docs100 and docs.get(u,{}).get('identidade_ok') for u in x['docs']))
        pedidos[k] = dict(raiz=raiz,tributo=x.get('tributo'),trimestre=tri,periodo=x.get('periodo'),
                          original=x.get('valor_original'),compensado=x.get('consumido'),pedido=x.get('restituicao_pedida'),
                          residual=x.get('saldo_final'),situacao=x.get('situacao_receita'),recebido=None,
                          prazo=x.get('prazo'),conferido=conferido,livre=None,
                          documentos=[dict(numero=u,estado=docs.get(u,{}).get('situacao'),
                          receita=docs.get(u,{}).get('situacao_receita'),data=docs.get(u,{}).get('data')) for u in x['docs']])
    ret = {str(r[0]):dict(regime=r[1],ir_informado=moeda(numero(r[2])+numero(r[3])),ir_deduzido=r[4],
           csll_retida=r[7],csll_deduzida=r[8],negativo_ir=r[10],negativo_cs=r[11])
           for r in plan('098','IR e CSLL') if re.fullmatch(r'20\d\d',str(r[0]))}
    for x in reg('0010'):
        # Alguns lotes do conversor deslocam FORMA_APUR para a coluna anterior.
        forma = x.get('FORMA_APUR')
        if forma not in ('A','T'):
            forma = x.get('FORMA_TRIB')
        ret.setdefault(x['competencia'][:4],{})['forma'] = forma if forma in ('A','T') else None
    quita = dados('debitos_quitacao').get('linhas',[])
    debit = {(x['pa'],str(x['codigo']).zfill(4)):x for x in quita}
    demanda = _demanda(quita,dados('dctfweb_pdf_apuracao'),fim,ret)
    acordos = [dict(id=r[0],situacao=r[2],competencias=r[3],principal=r[5],consolidado=r[6])
               for r in plan('101','Parcelamentos') if r[0] and isinstance(r[5],(int,float))]
    guias = []
    for r in plan('104','Pagamentos')[1:]:
        if not r[2] or not isinstance(r[5],(int,float)):
            continue
        pa, t, doc, cod = r[0],r[1],str(r[2]),str(r[3]).zfill(4)
        v = base105.get((doc,cod,pa))
        q = debit.get((pa,cod),{})
        guias.append(dict(pa=pa,tributo=t,darf=doc,codigo=cod,data=r[4],pago=r[5],
            utilizado=r[6],pedido=r[7],oficial=r[12],livre=r[13],estado=r[11],
            declarado=q.get('declarado'),restituido=q.get('restituido'),reservado=max(r[6] or 0,v[5] or 0) if v else r[6],
            confere105=bool(v and v[4]==r[5]),confere101=doc in str(q.get('darfs','')).split()))
    fiscal, trimestres = defaultdict(dict), {}
    for k,t,campo in [('M200','PIS','VL_TOT_CONT_REC'),('M600','COFINS','VL_TOT_CONT_REC'),
                      ('E110','ICMS','VL_ICMS_RECOLHER')]:
        for x in reg(k):
            m = x['competencia']
            if m < fim and x.get(campo) is not None:
                fiscal[t][m] = moeda(numero(fiscal[t].get(m))+numero(x[campo]))
                if t=='ICMS':
                    fiscal['Saldo ICMS'][m] = x.get('VL_SLD_CREDOR_TRANSPORTAR',x.get('VL_SLD_CREDOR_TRANSP'))
    for x in reg('E520'):
        m = x['competencia']
        if m>=fim:
            continue
        campos = x.get('campos') or []
        if len(campos)==7:
            ant,deb,cred,od,oc,saldo,pagar = [numero(str(z or '0').replace(',','.')) for z in campos]
            tr = trimestres.setdefault('IPI '+_trimestre(m),dict(gerado=0,consumido=0,pedido=0,compensado=0,recebido=None))
            tr['gerado'] = moeda(numero(tr['gerado'])+cred+oc)
            tr['consumido'] = moeda(numero(tr['consumido'])+min(ant+cred+oc,deb+od))
            if m >= tr.get('fim',''):
                tr.update(fim=m,escritural=moeda(saldo))
            fiscal['IPI'][m] = moeda(pagar)
    for z in pedidos.values():
        if z['trimestre']:
            tr = trimestres.setdefault('IPI '+z['trimestre'],{})
            for campo,fonte in [('pedido','original'),('compensado','compensado'),('residual','residual')]:
                tr[campo] = moeda(numero(tr.get(campo))+numero(z[fonte]))
    for k,aux,t in [('M100','1100','PIS'),('M500','1500','COFINS')]:
        for x in reg(k):
            m, cod = x['competencia'],str(x['COD_CRED'])
            if m>=fim:
                continue
            tr = trimestres.setdefault(t+' '+_trimestre(m)+' '+cod,dict(gerado=0,consumido=0,
                natureza={'1':'tributada','2':'não tributada','3':'exportação'}.get(cod[:1],'verificar fundamento')))
            tr['gerado'] = moeda(numero(tr['gerado'])+numero(x['VL_CRED_DISP']))
            tr['consumido'] = moeda(numero(tr['consumido'])+numero(x['VL_CRED_DESC']))
        # O saldo transportado não é geração nova. Manter a última posição por origem.
        ult = {}
        for x in sorted(reg(aux),key=lambda v:v['competencia']):
            if x['competencia']<fim:
                ult[(x['PER_APU_CRED'],x['COD_CRED'],x.get('cnpj_estab'),x.get('CNPJ_SUC'))]=x
        for (pa,cod,_,_),x in ult.items():
            if not re.fullmatch(r'\d{6}',str(pa)):
                continue
            tr = trimestres.setdefault(t+' '+_trimestre(pa[2:]+'-'+pa[:2])+' '+cod,{})
            for campo,col in [('pedido','PER'),('compensado','DCOMP'),('desconto_acumulado','DESC')]:
                tr[campo]=moeda(numero(tr.get(campo))+numero(x.get('VL_CRED_'+col+'_PA_ANT'))+numero(x.get('VL_CRED_'+col+'_EFD')))
    rsf = dados('situacao_fiscal')
    padrao = re.compile(r'^(\d{4})-\d{2} .*? (\d{2})/(\d{4}) (\d{2}/\d{2}/\d{4}) ')
    vencimentos = {}
    for secao in rsf.get('secoes',[]):
        for linha in secao.get('brutas',[]):
            m = padrao.search(linha)
            if m:
                vencimentos[m[3]+'-'+m[2]+'/'+m[1]] = m[4]
    for linha in demanda['linhas']:
        linha['vencimento'] = vencimentos.get(linha['pa']+'/'+linha['codigo'])
    origens = _vincular_memorias(cart,dados('achados').get('achados',[]),a['achados'].parent,guias,fiscal,
                                 revisoes=dados('julgamento').get('carteira') or {})
    r = dict(cnpj=cnpj,resumo105=resumo,adicionais=adicionais,coleta=coleta,guias=guias,pedidos=pedidos,demanda=demanda,parcelamentos=acordos,
             fiscal=fiscal,trimestres=trimestres,regimes=ret,origens=origens,ausentes=ausentes,
             corte100=saldo100.get('resumo',{}).get('referencia'),corte_fiscal=rsf.get('referencia'),
             situacao=rsf.get('resumo',{}),parcelas=dados('parcelamentos_debitos').get('negociacoes',[]),
             pendencias105=[list(x[:5]) for x in plan('105','Pendências (resumo)')[1:] if x[0]])
    r['capacidade'] = capacidade_executiva(cart)
    for g in r['capacidade']:
        nome = g['grupo']
        for n in (6,12):
            j = g['janelas'][n]
            ch = str(n)
            if nome=='INSS e retenções':
                ms = demanda['declarado'][ch]['meses']
                if ms:
                    j.update(inicio=ms[0],fim=ms[-1],meses_declarados=len(ms),
                             declarado=demanda['declarado'][ch]['soma'],recolhido=demanda['pago'][ch]['soma'],
                             deduzido=demanda['deducoes'][ch]['soma'],compensado=demanda['compensado'][ch]['soma'],
                             capacidade_liquida=demanda['absorvido'][ch]['soma'],media_mensal=demanda['absorvido'][ch]['media'])
            elif nome in ('ICMS','IPI','PIS/COFINS'):
                fontes = [fiscal.get(t,{}) for t in nome.split('/')]
                comuns = sorted(set.intersection(*(set(x) for x in fontes)))[-n:]
                if comuns:
                    serie = {m:moeda(sum(numero(x[m]) for x in fontes)) for m in comuns}
                    h = _historico(serie)[ch]
                    j.update(inicio=comuns[0],fim=comuns[-1],meses_apurados=len(comuns),
                             apurado=h['soma'],capacidade_liquida=None,media_mensal=None)
                    if nome=='ICMS':
                        j.update(saldo_escritural=fiscal['Saldo ICMS'].get(comuns[-1]),capacidade_liquida=h['soma'],media_mensal=h['media'])
    if marca != _marca_financeira(cart,_fontes_financeiras(d,cart)):
        raise ValueError('As fontes mudaram durante a conciliação')
    import json
    r = json.loads(json.dumps(r,default=str))
    C.gravar_atomico(C.ctrl(d)/'monetizacao.json',dict(pacote=cart['versao_diagnostico'],marca=marca,
                     dados=r,assinatura=Q.assinatura(r)))
    return r


def _derivadas_aceitas(pasta, a, registros):
    """Reproduz as expressões da memória sem confundir coluna ausente com valor zero."""
    import memoria as M
    import qualidade_comercial as Q
    from decimal import ROUND_HALF_UP
    m, c = a['memoria'], a['calculo']
    arquivo = (pasta/'bases'/(a['id']+'_memoria.xlsx')).resolve()
    if (not arquivo.is_relative_to(pasta.resolve()) or m.get('problemas') or a.get('deducoes')
            or m['pasta']['valor_formula'] != a['valor'] or Q.sha(arquivo)!=m['pasta']['sha256']):
        raise ValueError('Assinatura ou valor da memória divergente')
    ordem, arvs = M._ordem(m['colunas'])
    params = {k:v['valor'] for k,v in m['parametros'].items()}
    total = Decimal(0)
    for row in registros:
        for h in ordem:
            if any(row.get(col) is None for col in M.referencias(arvs[h],'col')):
                raise ValueError('Falta insumo da fórmula '+h)
            calculado = M.avaliar(arvs[h],row,params)
            if h in row and row[h]!=calculado:
                raise ValueError('Coluna da consulta diverge da fórmula '+h)
            row[h] = calculado
        if any(type(row.get(h)) not in (int,float) for h in M.colunas_do_valor(c)):
            raise ValueError('Medida da memória não demonstrada')
        total += sum(numero(v) for v in M._tributos_linha(c,row,m.get('recuperacao') or {}).values())
    if not registros or total.quantize(Decimal('.01'),ROUND_HALF_UP)!=numero(a['valor']):
        raise ValueError('A soma das fórmulas diverge do valor aceito')
    return registros


def _vincular_memorias(cart, achados, pasta, guias, fiscal, *, revisoes=None):
    import openpyxl
    from collections import defaultdict
    from datetime import datetime
    import qualidade_comercial as Q
    from monetizacao import espaco_pedido
    origem = {}
    por_id = {x['id']:x for x in achados}
    por_pa = defaultdict(list)
    for g in guias:
        if g.get('pa') == '1980-01':
            g.update(pa_indeterminado=True, livre=None, limite_referencia=None, confere101=False)
            continue
        por_pa[g['pa'],g['tributo']].append(g)
        try:
            data = datetime.strptime(str(g['data'])[:10],'%d/%m/%Y')
            g['limite_referencia'] = data.replace(year=data.year+5).date().isoformat()
        except ValueError:
            g['limite_referencia'] = None
    ajustes = defaultdict(list)
    for i in cart['itens']:
        if i['tipo']!='Oportunidade':
            continue
        k = i['id']
        a = por_id.get(k,{})
        m = (a.get('memoria') or {}).get('recuperacao') or {}
        c = a.get('calculo') or {}
        natureza = m.get('natureza')
        grupo = grupo_comercial(i)
        info = origem[k] = dict(natureza=natureza,grupo=grupo,linhas=[],disponivel=0,via='pendente')
        revisao = ((revisoes or {}).get(k) or {}).get('classificacao_financeira') or {}
        natureza_revista = revisao.get('natureza')
        retencoes = {'retencao_previdenciaria_lei_9711': ('Previdenciário', 'INSS'),
                     'retencao_irrf_vinculada_irpj': ('IRPJ/CSLL', 'IRPJ')}
        if natureza_revista in retencoes:
            arquivo = (pasta / (a.get('base') or '')).resolve()
            if (a.get('tipo') != 'Oportunidade' or a.get('status') not in ('aprovado','pendente')
                    or not arquivo.is_relative_to(pasta.resolve()) or not arquivo.is_file()
                    or not str(revisao.get('fundamento') or '').strip()
                    or (grupo, i.get('tributo')) != retencoes[natureza_revista]
                    or (revisao.get('grupo'), revisao.get('tributo')) != retencoes[natureza_revista]
                    or not revisao.get('base_sha256') or revisao['base_sha256'] != a.get('base_sha256')
                    or Q.sha(arquivo) != revisao['base_sha256']):
                raise ValueError(f'{k}: confirmar origem, tributo e assinatura da classificação financeira')
            # Retenção dedutível não constitui, por si só, saldo negativo ou crédito livre.
            info.update(natureza_anterior=natureza, natureza=natureza_revista,
                        classificacao_financeira=dict(revisao), limite='Conciliar deduções e usos anteriores')
            continue
        if i.get('natureza')=='nao_pacificado':
            info['via']='judicial'
        elif natureza=='credito_escritural':
            info['via']='escritural'
        elif c.get('pago_coluna')=='compensado':
            info['via']='recomposicao'
        elif natureza=='repeticao_indebito':
            info['via']='pagamento'
        prova = i.get('monetizacao') or {}
        if prova.get('chave') and prova.get('fontes'):
            montante = espaco_pedido(prova)
            if montante is not None:
                info.update(chave=prova['chave'],via=prova['via'],disponivel=montante,prova=prova)
        if not a.get('base') or info['via'] not in ('recomposicao','pagamento','escritural'):
            continue
        pc = grupo=='PIS/COFINS' and (c.get('pis_coluna') and c.get('cofins_coluna') or
                                     c.get('aliquota_pis') and c.get('aliquota_cofins') and c.get('base_coluna'))
        if info['via']=='escritural' and not (pc and any(p.get('quitacao')=='pagamento' for p in i['parcelas'])):
            continue
        f = (pasta/a['base']).resolve()
        if not f.is_relative_to(pasta.resolve()) or not f.is_file() or Q.sha(f)!=a.get('base_sha256'):
            info['limite']='Base sem assinatura válida'
            continue
        livro = openpyxl.load_workbook(f,read_only=True,data_only=True)
        acum = defaultdict(Decimal)
        try:
            base = livro.active.values
            cab = next(base)
            registros = (dict(zip(cab,valores)) for valores in base)
            campos = [c['base_coluna']] if c.get('base_coluna') else [c.get('pis_coluna'),c.get('cofins_coluna')]
            if pc and any(h not in cab for h in campos):
                try:
                    registros = _derivadas_aceitas(pasta,a,list(registros))
                except (KeyError,ValueError,ArithmeticError,TypeError,OSError) as exc:
                    info.update(via='pendente',disponivel=0,limite='Conferir memória derivada: '+str(exc))
                    continue
                if not i.get('parcelas') or any(p.get('classe')!='confirmada' or p.get('quitacao')!='pagamento'
                                                for p in i['parcelas']):
                    info.update(via='pendente',disponivel=0,limite='Memória reproduzida. Confirmar enquadramento e quitação por competência.')
                    continue
            for row in registros:
                if pc and row.get('Período'):
                    dt = row['Período']
                    pa = dt.strftime('%Y-%m') if hasattr(dt,'strftime') else str(dt)[:7]
                    for t in ('PIS','COFINS'):
                        if not por_pa.get((pa,t)) or fiscal.get(t,{}).get(pa) is None:
                            continue
                        v = (numero(row[c['base_coluna']])*numero(c['aliquota_'+t.lower()])
                             if c.get('base_coluna') and c.get('aliquota_'+t.lower()) else numero(row[c[t.lower()+'_coluna']]))
                        acum[pa,t]+=v
                elif row.get('documento') or row.get('darf'):
                    codigo = str(row.get('codigo') or '').zfill(4)
                    docs = re.findall(r'\b\d{8,20}\b',str(row.get('documento') or row.get('darf')))
                    match = [g for g in guias if g['darf'] in docs and
                             (codigo==g['codigo'] if row.get('codigo') else row.get('tributo')==g['tributo'])]
                    pago = numero(row.get('pago'))
                    valor = numero(row.get('valor',a.get('valor') if len(docs)==1 else None))
                    original = numero(row.get('devido',pago))
                    revisto = original-numero(row.get('reducao',valor))
                    principal = min(max(Decimal(0),pago-revisto),valor-numero(row.get('acrescimos')))
                    info['linhas'].append(dict(pa=row.get('competencia'),tributo=row.get('tributo'),
                          guias=docs,pago=moeda(pago),original=moeda(original),revisto=moeda(revisto),
                          principal=moeda(max(0,principal)),encargos=row.get('acrescimos',0),
                          coincidente=moeda(min(pago,numero(row.get('compensado')))),
                          valor=moeda(valor),vinculado=bool(docs) and set(docs)=={g['darf'] for g in match} and all(not g.get('reservado') and not g.get('restituido') for g in match),
                          limites=[g['limite_referencia'] for g in match]))
        finally:
            livro.close()
        for chave,v in acum.items():
            ajustes[chave].append((k,v))
    for (pa,t),itens in sorted(ajustes.items()):
        pagamentos = por_pa[pa,t]
        original = numero(fiscal[t][pa])
        pago = sum(numero(g['pago']) for g in pagamentos)
        reserva = sum(numero(g['reservado']) for g in pagamentos)
        for k,ajuste in sorted(itens,key=lambda x:origem[x[0]]['via']!='pagamento'):
            novo = max(Decimal(0), original-ajuste)
            valor = max(Decimal(0),min(pago-reserva,original)-novo)
            origem[k]['linhas'].append(dict(pa=pa,tributo=t,guias=[g['darf'] for g in pagamentos],
                  pago=moeda(pago),original=moeda(original),revisto=moeda(novo),principal=moeda(valor),
                  valor=moeda(valor),vinculado=all(g['confere101'] and g['confere105'] for g in pagamentos),
                  limites=[g['limite_referencia'] for g in pagamentos]))
            original=novo
    return origem


def destinar_conciliacao(dados, cart, efetiva, pontos=None):
    """Somente soma linhas persistidas. A seleção nunca altera glosas ou recursos da base."""
    from collections import defaultdict
    from monetizacao import impedimento_compensacao
    itens = {i['id']:i for i in efetiva['itens'] if i.get('ativo',True)}
    grupos = defaultdict(lambda:defaultdict(Decimal))
    fontes, origens, reservas, aplicacoes = set(),set(),{},[]
    limites, classificados = {},{}
    if pontos is not None:
        for p in pontos:
            if p['type']!='Oportunidade':
                continue
            for k in p['origens']:
                if k in classificados:
                    raise ValueError('Origem comercial repetida')
                classificados[k]=p
            limites[p['id']]=numero(p['v'])-numero(p.get('abatimento') or 0) if p['totalizar'] else Decimal(0)
    for k,i in itens.items():
        if i['tipo']!='Oportunidade' or i.get('impedida'):
            continue
        ponto = classificados.get(k)
        if pontos is not None and not ponto:
            continue
        o = dados['origens'].get(k,{})
        grupo = ponto['tax'] if ponto else o.get('grupo') or grupo_comercial(i) or 'Outros'
        ps = [p for p in i['parcelas'] if p.get('ativo',True) and not p.get('etapa_de')]
        total = sum((numero(p['valor']) for p in ps),Decimal(0))
        if ponto:
            total = min(total,limites[ponto['id']])
            limites[ponto['id']]-=total
        if total <= 0:
            continue
        g = grupos[grupo]
        g['nominal']+=total
        via = o.get('via')
        if via=='judicial' or (ponto and ponto['jur']=='Não Pacificado'):
            g['judicial']+=total
            continue
        if via=='recomposicao':
            g['recomposicao']+=total
            continue
        if len(ps)!=sum(not p.get('etapa_de') for p in i['parcelas']):
            g['pendente']+=total
            continue
        linhas = o.get('linhas',[])
        valor = min(total,sum((numero(l['valor']) for l in linhas if l['vinculado'] and
                    all(t and t>=cart['data_analise'] for t in l['limites'])),Decimal(0)))
        if via in ('ressarcimento','restituicao'):
            prova = o['prova']
            chave = o['chave']
            if chave in origens:
                raise ValueError('Uma origem de crédito foi utilizada mais de uma vez')
            origens.add(chave)
            if not prova.get('adicional_segregado') and (chave in dados['pedidos'] or any(
                    z.get('raiz')==chave or (prova.get('trimestre') and z.get('trimestre')==prova['trimestre']
                    and grupo=='IPI' and z.get('tributo')=='Ressarcimento de IPI') for z in dados['pedidos'].values())):
                g['pendente']+=total
                continue
            livre = min(total,numero(o['disponivel']),sum(numero(p['valor']) for p in ps if p['classe']=='confirmada'))
            if (not prova.get('glosas_conciliadas') or not prova.get('disponibilidade_comprovada')
                    or not dados.get('cnpj') or prova.get('titular') != dados['cnpj']
                    or not prova.get('validade') or prova['validade'] < cart['data_analise']):
                livre=Decimal(0)
            g[via]+=livre
            g['pendente']+=total-livre
            if livre:
                reservas[k] = (livre,prova)
        else:
            g['potencial_pagamento']+=valor
            g['escritural' if via=='escritural' else 'pendente']+=total-valor
    for p in pontos or []:
        if p['type']=='Oportunidade' and limites[p['id']]>0:
            grupos[p['tax']]['pendente']+=limites[p['id']]
            grupos[p['tax']]['nominal']+=limites[p['id']]
    selecionados = {k:i for k,i in itens.items() if i['tipo']=='Risco' and
                    (i.get('decisao') or {}).get('regularizacao') is True}
    cruzada = Decimal(0)
    gastos = defaultdict(Decimal)
    usados = defaultdict(Decimal)
    mapa = {p['id']:k for k,i in itens.items() for p in i['parcelas'] if p.get('ativo',True)}
    for cfg in calcular(cart,efetiva):
        for rota in cfg['rotas']:
            recursos = {x['id']:x for x in rota.get('recursos',[])}
            for al in rota.get('alocacoes',[]):
                k = mapa.get(al['parcela'])
                d = recursos[al['recurso']]
                risco = d.get('risco')
                if k not in reservas or risco not in selecionados:
                    continue
                saldo,c = reservas[k]
                debito = d.get('debito_id')
                if not debito or not d.get('compatibilidade_comprovada') or not d.get('fundamento') or impedimento_compensacao(c,d):
                    continue
                if debito in fontes:
                    raise ValueError('Débito reservado em duplicidade')
                v = numero(al['valor'])
                if v>numero(d['liquido']) or gastos[k]+v>saldo:
                    raise ValueError('Crédito ou débito excedido')
                limite = sum(numero(p['valor']) for p in selecionados[risco]['parcelas'] if p.get('ativo',True)
                             and p['classe']=='confirmada' and not p.get('etapa_de'))
                if usados[risco]+v>limite:
                    continue
                if bool(c.get('previdenciario')) != bool(d.get('previdenciario')):
                    cruzada+=v
                fontes.add(debito)
                gastos[k]+=v
                usados[risco]+=v
                aplicacoes.append(dict(origem=k,risco=risco,debito=debito,valor=moeda(v)))
    if not composicao_separavel([itens[k] for k in reservas]) or not composicao_separavel([selecionados[k] for k in usados]):
        raise ValueError('Sobreposição de recursos na destinação')
    total = lambda chave:moeda(sum(g.get(chave,0) for g in grupos.values()))
    livre = numero(total('restituicao'))+numero(total('ressarcimento'))
    gasto = sum(gastos.values(),Decimal(0))
    from math import ceil
    media = dados['demanda']['absorvido']['projecao']
    prazo = None
    if livre and media and all(p.get('demanda_recorrente_validada') and p.get('concorrencia_conciliada')
                               for v,p in reservas.values()):
        prazo = [ceil(livre/numero(media)),ceil((livre-gasto)/numero(media))]
    return dict(prazo=prazo,cruzada=moeda(cruzada),grupos={k:{ch:moeda(v) for ch,v in g.items()} for k,g in grupos.items()},
                disponivel=moeda(livre),potencial=total('potencial_pagamento'),escritural=total('escritural'),
                restituicao=total('restituicao'),ressarcimento=total('ressarcimento'),aplicacoes=aplicacoes,
                consumido=moeda(gasto),saldo=moeda(livre-gasto),selecionados=list(selecionados),
                por_risco={k:moeda(v) for k,v in usados.items()})


def cenarios_prazo(dados, dest):
    """Sensibilidade da seleção, sem admitir saldo livre ou somar vias alternativas."""
    from math import ceil
    saida = {}
    media = numero(dados['demanda']['absorvido']['projecao'])
    novos = numero(dest['potencial'])
    if media > 0 and novos > 0 and not dest['disponivel']:
        origens = {}
        for chave, p in dados['pedidos'].items():
            if not (p.get('conferido') and p.get('tributo') == 'Ressarcimento de IPI'
                    and re.search(r'em an[aá]lise|intimad|pendente', str(p.get('situacao')), re.I)):
                continue
            saldo = numero(p.get('residual')) - numero(p.get('recebido'))
            raiz = p.get('raiz') or chave
            if saldo > 0:
                if raiz in origens and origens[raiz] != saldo:
                    raise ValueError('Saldos conflitantes para o mesmo pedido de IPI')
                origens[raiz] = saldo
        fila = sum(origens.values(), Decimal(0))
        saida['federal'] = dict(isolado=ceil(novos/media), anterior=moeda(fila),
                                conjunto=moeda(novos+fila), meses=ceil((novos+fila)/media), media=moeda(media))
    fiscal = dados.get('fiscal') or {}
    serie = fiscal.get('ICMS') or {}
    meses = sorted(serie)[-6:]
    adicional = numero(dest['grupos'].get('ICMS', {}).get('escritural'))
    if adicional > 0 and len(meses) == 6:
        indices = [int(m[:4])*12 + int(m[5:]) for m in meses]
        saldo = fiscal.get('Saldo ICMS', {}).get(meses[-1])
        if (indices[-1]-indices[0] == 5 and saldo is not None and numero(saldo) >= 0
                and all(serie[m] is not None and numero(serie[m]) >= 0 for m in meses)):
            soma = sum(numero(serie[m]) for m in meses)
            if soma > 0:
                total = adicional + numero(saldo)
                zeros = next(i for i,m in enumerate(reversed(meses)) if numero(serie[m]))
                saida['icms'] = dict(media=moeda(soma/6), saldo=saldo, meses=ceil(total*6/soma),
                                    duracao=moeda(total*6/soma), total=moeda(total), zeros=zeros)
    return saida


def conclusao_financeira(dados, dest):
    def br(v):
        return reais(v) if v is not None else 'sem base suficiente'
    saldos = {}
    for p in dados['pedidos'].values():
        if numero(p.get('residual')) > 0:
            nome = str(p.get('tributo') or 'origem a conferir').replace('Ressarcimento de ','')
            saldos[nome]=saldos.get(nome,Decimal(0))+numero(p['residual'])
    anteriores = ' e '.join(f"{br(v)} de {g}" for g,v in saldos.items())
    d = dados['demanda']['absorvido']
    media = d['projecao']
    frase = (f"Há {br(dest['potencial'])} em pagamentos potencialmente recuperáveis. "
             "A validação depende das condições de cada apuração e do saldo das guias no PER/DCOMP Web ou SISTAD. "
             if dest['potencial'] else '')
    frase += (f"Com prova suficiente hoje, a restituição soma {br(dest['restituicao'])} e o novo ressarcimento "
              f"soma {br(dest['ressarcimento'])}. ")
    if dest['escritural']:
        frase += f"Os {br(dest['escritural'])} de efeitos escriturais dependem da revisão das apurações. "
    if anteriores:
        frase += (f"Os documentos anteriores têm saldos matemáticos de {anteriores}. "
                  "É preciso conferir decisões, pagamentos e usos posteriores antes de reutilizá-los.")
    elif not dest['ressarcimento']:
        frase += "Falta saldo ressarcível comprovado por origem e trimestre."
    if dados['ausentes']:
        frase += " Faltam fontes para fechar a conciliação."
    recente = d['6']['media']
    uso = (f"A parcela mensal da folha e das retenções paga sem utilizações concorrentes foi de {br(recente)} "
           f"nos {len(d['6']['meses'])} meses observados. " if recente is not None else
           "A série da folha não permite estimar a absorção mensal. ")
    if dados['parcelamentos']:
        uso += "Excluímos as parcelas negociadas. "
    uso += (f"A compensação cruzada validada soma {br(dest['cruzada'])}. " if dest['cruzada'] else
            "A compensação cruzada depende de saldo livre, titularidade e períodos compatíveis com o eSocial. ")
    uso += (f"Com autorização, {br(dest['consumido'])} podem regularizar os passivos selecionados, "
            f"restando {br(dest['saldo'])}. " if dest['consumido'] else
            "Nenhum valor foi destinado aos passivos. ")
    cenarios = cenarios_prazo(dados, dest)
    if dest.get('prazo'):
        uso += f"O saldo pode ser absorvido em cerca de {dest['prazo'][1]} meses a partir da disponibilidade."
    elif 'federal' in cenarios:
        f = cenarios['federal']
        uso += (f"Se os novos créditos forem liberados e puderem compensar esses débitos, a {br(f['media'])} "
                f"por mês, levariam {f['isolado']} meses isoladamente.")
        if f['anterior']:
            uso += (f" Se os {br(f['anterior'])} de pedidos anteriores de IPI disputarem os mesmos débitos, "
                    f"o conjunto de {br(f['conjunto'])} ocuparia {f['meses']} meses nessa média. "
                    "É uma simulação. Não há confirmação de saldo livre nem de data de liberação.")
    else:
        uso += "Não há prazo comprovado de utilização."
    if 'icms' in cenarios:
        i = cenarios['icms']
        duracao = f"{i['duracao']:.2f}".replace('.', ',')
        uso += (f" No ICMS, somando o saldo existente de {br(i['saldo'])} aos ajustes selecionados, "
                f"os {br(i['total'])} levariam {duracao} meses em tese (até a {i['meses']}ª competência) "
                f"à média das seis competências de {br(i['media'])} por mês.")
        if i['zeros']:
            uso += (f" Competências finais sem ICMS a recolher: {i['zeros']}. "
                    "O prazo só começa se os débitos voltarem a esse ritmo, sem data garantida.")
    elif dest['grupos'].get('ICMS', {}).get('escritural'):
        uso += " Não há base suficiente para estimar o prazo de uso do ICMS."
    return [frase.strip(),uso]


def _plano_conciliado(cart, efetiva, dados, pontos):
    from conferir_canais import valor_canal
    dest = destinar_conciliacao(dados,cart,efetiva,pontos)
    ativos = {i['id']:i for i in efetiva['itens'] if i.get('ativo',True) and i['tipo']=='Risco'}
    riscos = []
    for k in dest['selecionados']:
        i=ativos[k]
        reg=i.get('regularizacao') or {}
        caixa=reg.get('desembolso') if reg.get('prova_desembolso') else None
        alocado=dest['por_risco'].get(k,0)
        if caixa is not None and (caixa<0 or numero(caixa)+numero(alocado)>numero(valor_canal(i))):
            caixa=None
        riscos.append(dict(titulo=(i.get('executivo') or {}).get('titulo') or i['titulo'],compensavel=alocado,
                           desembolso=caixa,obrigacoes=reg.get('obrigacoes') or []))
    return dict(capacidade=dados['capacidade'],confirmado=dest['disponivel'],consumido=dest['consumido'],
                saldo=dest['saldo'],destinacao_comprovada=dest['consumido'],prazo=dest['prazo'],riscos=riscos,
                selecionados=dest['selecionados'],riscos_disponiveis=list(ativos),estimado=dest['potencial'],
                condicionado=dest['escritural'],vias={},alocacoes={},conciliacao=dest,
                conclusao=conclusao_financeira(dados,dest))
