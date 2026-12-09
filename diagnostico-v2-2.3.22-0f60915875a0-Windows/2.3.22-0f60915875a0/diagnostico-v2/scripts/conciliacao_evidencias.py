"""Regras de sustentação para novas frentes e projeção comercial sem gravação."""
from decimal import Decimal

FAMILIAS = {
    'TESE_ICMS_BASE': ('icms',), 'TESE_PROPRIA_BASE': ('propria',),
    'PAG_DUPLICIDADE': ('guias',), 'SALDO_CREDITOS_FISCAIS': ('saldo',),
    'CRED_PISCOFINS_NC': ('estoque', 'ativo', 'energia', 'aluguel', 'outro'),
    'CRED_ICMS': ('difal', 'ciap', 'outro'), 'PAG_A_MAIOR': ('prejuizo', 'outro'),
}
PROVAS = {
    'guias': 'declaracao pagamentos vinculos acrescimos compensacoes',
    'icms': 'regimes aliquotas reducoes devolucoes destinacao',
    'propria': 'regimes aliquotas exclusao_anterior devolucoes destinacao',
    'saldo': 'origens usos pedidos processamento cobertura',
    'estoque': 'inventario aquisicoes apropriacoes parcelas',
    'prejuizo': 'lalur lacs trimestres pagamentos risco saldo_futuro',
    'ciap': 'bens difal_liquido indices parcelas apropriacoes',
    'difal': 'fundamento documentos ciap riscos',
    'ativo': 'fornecedor novo uso base apropriacoes alternativas',
    'energia': 'faturas icms apropriacoes',
    'aluguel': 'contrato locador razao apropriacoes irrf',
    'outro': 'justificativa',
}


def validar(carteira, exigir=False):
    erros = []
    for chave, item in carteira.items():
        if not isinstance(item, dict):
            continue
        tipos = FAMILIAS.get(item.get('familia'))
        c = item.get('conciliacao')
        if not tipos or (c is None and not exigir):
            continue
        if not isinstance(c, dict) or c.get('tipo') not in tipos:
            erros.append(f'{chave}: conciliacao.tipo esperado {tipos}')
            continue
        for campo in PROVAS[c['tipo']].split():
            if not isinstance(c.get(campo), str) or not c[campo].strip():
                erros.append(f'{chave}: falta fonte e resultado de {campo}')
        if c.get('pendencia') and any(p.get('prova') in ('externa', 'interna') and p.get('valor')
                                      for p in item.get('composicao') or [] if isinstance(p, dict)):
            erros.append(f'{chave}: isole a parcela condicionada antes de confirmar')
    return erros


def validar_irrf_aluguel(chamadas, julgamento):
    """Valida recortes novos de IRRF sobre imóveis, inclusive riscos fora da carteira de créditos."""
    import ast
    import re
    erros = []
    provas = julgamento.get('irrf_alugueis') or {}
    if not isinstance(provas, dict):
        return ['irrf_alugueis deve identificar a conciliação por achado']
    for texto, _ in chamadas:
        if not re.search(r'alugu[eé]|locaç[ãõ]|locador', texto, re.I):
            continue
        no = ast.parse(texto, mode='eval').body
        kw = {x.arg: x.value for x in no.keywords}
        def literal(campo):
            valor = kw.get(campo)
            return valor.value if isinstance(valor, ast.Constant) else None
        if literal('tipo') != 'Risco' or literal('decisao') == 'cancelado':
            continue
        chave = literal('id')
        ap = kw.get('apresentacao')
        campos = {k.value: v for k, v in zip(ap.keys, ap.values) if isinstance(k, ast.Constant)} if isinstance(ap, ast.Dict) else {}
        titulo = getattr(campos.get('titulo'), 'value', '') or ''
        descricao = str(titulo or texto)
        if chave not in provas:
            if re.search(r'máquinas?|veículos?|equipamentos?', descricao, re.I) and not re.search(
                    r'im[oó]ve|predial|galpão|imobiliária', descricao, re.I):
                continue
            if not (re.search(r'irrf|imposto de renda|retenç|3208', descricao, re.I)
                    and re.search(r'alugu[eé]|locaç[ãõ]|locador', texto, re.I)):
                continue
        prova = provas.get(chave)
        if not isinstance(prova, dict):
            erros.append(f'{chave}: documentar julgamento.irrf_alugueis por beneficiário e pagamento')
            continue
        faltas = [k for k in ('contrato', 'beneficiarios', 'quinhoes', 'pagamentos', 'dirf', 'reinf',
                               'darfs', 'tabela', 'deducoes', 'multa', 'pis_cofins')
                  if not isinstance(prova.get(k), str) or not prova[k].strip()]
        if faltas:
            erros.append(f'{chave}: identificar fonte, resultado ou lacuna de ' + ', '.join(faltas))
        if prova.get('locador') not in ('PF', 'PJ', 'indefinido'):
            erros.append(f'{chave}: separar as quotas por natureza do locador')
        if prova.get('locador') == 'PJ':
            erros.append(f'{chave}: afastar IRRF de aluguel da parcela da PJ em nome próprio')
        if prova.get('locador') != 'PF' or prova.get('conciliado') is not True or prova.get('pendencia'):
            if getattr(campos.get('classe'), 'value', None) != 'a_apurar' or literal('decisao') == 'aprovado':
                erros.append(f'{chave}: sem PF e conciliação comprovadas, usar a_apurar e manter o cenário fora dos totais')
    return erros


def saldo_disponivel(gerado, usado, destinos):
    """Cada chave identifica a origem. Execuções dentro da reserva não a consomem novamente."""
    d = lambda v: Decimal(str(v))
    saldo = d(gerado) - d(usado)
    for reserva, compensado, recebido in destinos.values():
        if min(map(d, (reserva, compensado, recebido))) < 0:
            raise ValueError('reconstruir origem após retificação ou cancelamento')
        saldo -= max(d(reserva), d(compensado) + d(recebido))
    if saldo < 0:
        raise ValueError('consumo excede saldo de origem')
    return saldo


def consolidar_radar(linhas):
    """Uma tese por escopo, natureza e tratamento, com chaves documentais disjuntas."""
    grupos, pendentes, usados = {}, [], set()
    for x in linhas:
        if x['valor'] is None or x.get('somente_referencia'):
            pendentes.append(x['id'])
            continue
        k = (x['escopo'], x['natureza'], x['tributo'], x['tese'], x['tratamento'])
        docs = list(x['parcelas'])
        chaves = {(k, p) for p in docs}
        if not docs or len(chaves) != len(docs) or usados & chaves:
            raise ValueError('recorte ausente ou sobreposto: ' + str(x['id']))
        usados.update(chaves)
        g = grupos.setdefault(k, {'origens': [], 'valor': Decimal(0)})
        g['origens'].append(x['id'])
        valor = Decimal(str(x['valor']))
        if not valor.is_finite() or valor <= 0:
            raise ValueError('valor ausente ou inválido para importação')
        g['valor'] += valor
    return list(grupos.values()), pendentes
