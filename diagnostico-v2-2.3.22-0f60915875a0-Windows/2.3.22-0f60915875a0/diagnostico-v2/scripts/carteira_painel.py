"""Carteira de oportunidades e riscos: contrato, validação, decisões do painel final e totais.

Uso:
  python -I carteira.py validar   "<carteira.json>"
  python -I carteira.py totais    "<carteira.json>" ["<decisoes_carteira.json>"]
  python -I carteira.py esqueleto "<pacote da versão do diagnóstico>" "<carteira.json a criar>"
  python -I carteira.py pendencias "<carteira.json>" "<pasta de saída>" ["<decisoes_carteira.json>"]

O contrato e as regras estão em references/carteira.md. Este módulo não lê consulta nem recalcula tributo:
confere a coerência do que a análise registrou, aplica as decisões do painel (manter, descartar, reabrir) e soma.
A revisão é editorial e comercial: manter não promove estimada a confirmada nem autoriza nada no Termo.
"""
from __future__ import annotations
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import uuid
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # CP03: estrategia_tributos com python -I

CENTAVO = Decimal('0.01')
TIPOS = ('Oportunidade', 'Risco')
CLASSES = ('confirmada', 'estimada', 'a_apurar', 'ja_aproveitada')
QUITACOES = ('pagamento', 'compensacao', 'parcelamento', 'aberto', 'retencao', 'saldo', 'nao_quitado')
EFEITOS = ('caixa', 'reduz_divida', 'recompoe_saldo', 'uso_futuro', 'monitoramento', 'sem_efeito', 'ja_aproveitado',
           'impedido')
ROTULO_EFEITO = {'caixa': 'Entra em caixa', 'reduz_divida': 'Reduz dívida', 'recompoe_saldo': 'Recompõe saldo',
                 'uso_futuro': 'Uso futuro', 'monitoramento': 'Monitoramento', 'sem_efeito': 'Sem benefício econômico',
                 'ja_aproveitado': 'Já aproveitado', 'impedido': 'Juridicamente impedida (valor teórico)'}
GRAUS = ('Baixo', 'Médio', 'Alto', 'Muito alto')
ESTADOS = ('a_revisar', 'mantida', 'descartada')
ACOES = {'manter': 'mantida', 'descartar': 'descartada', 'reabrir': 'a_revisar'}
ARQ_DECISOES = 'decisoes_carteira.json'
PASTA_BAK = 'BAK_decisoes'
MANTER_BAKS = 200
MESES_CAPACIDADE = 6
# crédito × débitos que ele pode extinguir (regra fixada pelo Diego): chave = natureza do crédito
COMPATIVEL = {'saldo_negativo': {'pis_cofins', 'irrf', 'csrf', 'irpj_csll'},
              'previdenciario': {'previdencia'},
              'pis_cofins': {'pis_cofins', 'irrf', 'csrf', 'irpj_csll'},
              'irrf': {'pis_cofins', 'irrf', 'csrf', 'irpj_csll'}}
RX_COMP = re.compile(r'^\d{4}-(0[1-9]|1[0-2])$')


def D(v):
    return Decimal(str(v if v is not None else 0))


def dinheiro(v):
    return float(D(v).quantize(CENTAVO, rounding=ROUND_HALF_UP))


def reais(v):
    s = f'{D(v).quantize(CENTAVO, rounding=ROUND_HALF_UP):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def agora():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def responsavel():
    return os.environ.get('USERNAME') or os.environ.get('USER') or 'desconhecido'


def sha_arquivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ler_json(p, padrao=None):
    p = Path(p)
    if not p.is_file():
        return padrao
    return json.loads(p.read_text(encoding='utf-8-sig'))


def gravar_atomico(destino, obj):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + '.' + uuid.uuid4().hex + '.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False))
        f.flush()
        os.fsync(f.fileno())
    # SMB/antivírus pode manter um handle de leitura por milissegundos.
    # Repete somente conflito transitório; nunca remove o arquivo anterior.
    import time
    for tentativa in range(8):
        try:
            os.replace(tmp, destino)
            break
        except PermissionError as erro:
            if getattr(erro, 'winerror', None) not in (5, 32, 33) or tentativa == 7:
                raise
            time.sleep(0.05 * (tentativa + 1))


# ---------------------------------------------------------------- leitura e localização
def carregar(arquivo):
    cart = ler_json(resolver_arquivo(arquivo))
    if not isinstance(cart, dict) or cart.get('versao') != 1 or not isinstance(cart.get('itens'), list):
        raise ValueError('carteira.json inválido: esperado {"versao": 1, "itens": [...]}')
    return cart


def raiz_cliente(pasta):
    """Pasta do cliente a partir de qualquer ponto dentro dela (a que contém '2. Diagnóstico')."""
    p = Path(pasta).resolve()
    for d in (p, *p.parents):
        if (d / '2. Diagnóstico').is_dir() or (d / '1. Documentos').is_dir():
            return d
    return p


def localizar(pasta):
    """Só a carteira do cliente nas duas posições oficiais. Nunca uma cópia dentro do histórico."""
    base = Path(pasta)
    diag = base / '2. Diagnóstico'
    alvo = arquivo_carteira(diag if diag.is_dir() else base)
    return alvo if alvo.is_file() else None


def modelo(cart, raiz=None):
    m = str((cart.get('cliente') or {}).get('modelo') or '').strip()
    if m:
        if m not in ('SK', 'Pool'):
            raise ValueError('cliente.modelo deve ser "SK" ou "Pool"')
        return m
    if not raiz:
        return None
    import modelos                                      # 2.2.13: escritório por evidência, sem palpite pelo nome
    esc = modelos.escritorio(raiz).get('escritorio')
    return modelos.ESCRITORIOS[esc]['formato'] if esc else None


# ---------------------------------------------------------------- capacidade
def capacidade(cart, meses=6):
    """Últimos seis meses completos. Ausência de dado nunca equivale a zero."""
    from datetime import date
    ref = date.fromisoformat(cart['data_analise'])
    indice = ref.year * 12 + ref.month - 1
    esperados = [f'{n // 12:04d}-{n % 12 + 1:02d}' for n in range(indice - meses, indice)]
    saida = {}
    for c in cart.get('capacidade') or []:
        por_mes = {m['competencia']: m for m in c.get('meses') or []}
        linhas, total, completos = [], Decimal(0), 0
        campos = ('debito', 'retencoes', 'deducoes', 'dcomps', 'creditos_concorrentes')
        for comp in esperados:
            m = por_mes.get(comp, {})
            completo = bool(m) and all(m.get(k) is not None for k in campos) and not m.get('pendente')
            liq = max(D(m['debito']) - sum((D(m[k]) for k in campos[1:]), Decimal(0)), Decimal(0)) if completo else None
            if liq is not None:
                total += liq
                completos += 1
            linhas.append(dict(m, competencia=comp, liquida=dinheiro(liq) if liq is not None else None, completo=completo))
        saida[c['via']] = {'via': c['via'], 'aceita': list(c.get('aceita') or []), 'meses': linhas,
                           'completos': completos, 'liquida_total': dinheiro(total) if completos == meses else None,
                           'liquida_parcial': dinheiro(total),
                           'media_mensal': dinheiro(total / meses) if completos == meses else None,
                           'observacao': c.get('observacao', '')}
    return saida


# ---------------------------------------------------------------- validação
def _achado_da_parcela(item, p):
    if p.get('achado'):
        return p['achado']
    ach = item.get('achados') or []
    return ach[0] if len(ach) == 1 else None


def competencias_da_parcela(p):
    if p.get('linhas_competencias'):
        return list(p['linhas_competencias'])
    return [p['competencia']] if RX_COMP.match(str(p.get('competencia') or '')) else []


def parcela_negativa_aceita(item, p):
    """AO06 (24/11/2026): numa quebra de cadeia de saldo as diferenças por competência alternam de sinal. A parcela
    negativa é aceita só como detalhe mensal de um cartão de valor positivo: classe confirmada ou estimada, competência
    AAAA-MM, sem etapa e sem efeito "caixa". O potencial do cartão continua fechando na soma das parcelas (conferido em
    validar) e o valor do achado não muda. A parcela negativa não é descartada sozinha (decidir recusa)."""
    return (item.get('potencial') is not None and D(item['potencial']) > 0 and p.get('classe') in ('confirmada', 'estimada')
            and bool(RX_COMP.match(str(p.get('competencia') or ''))) and not p.get('etapa_de') and p.get('efeito') != 'caixa')


CAMPOS_DCOMP = ('numero', 'credito_origem', 'debito', 'estado', 'procedimento')   # débito quitado por compensação


def validar_estrategia_pendencias(cart):
    """CP04: `estrategia_tributos[].pendencias` é lista de objetos {documento, destrava}. Texto solto quebrava a lista
    de pendências do [PF] (TypeError). Devolve os erros (função pura)."""
    erros = []
    for cfg in cart.get('estrategia_tributos') or []:
        trib = cfg.get('tributo') if isinstance(cfg, dict) else None
        pend = (cfg or {}).get('pendencias') if isinstance(cfg, dict) else None
        if pend is None:
            continue
        if not isinstance(pend, list):
            erros.append(f'Estratégia {trib}: pendencias deve ser lista de {{documento, destrava}}')
            continue
        for n, pd_ in enumerate(pend, 1):
            if not isinstance(pd_, dict) or not str(pd_.get('documento') or '').strip() or not str(pd_.get('destrava') or '').strip():
                erros.append(f'Estratégia {trib}: pendência {n} deve ser {{"documento": "...", "destrava": "..."}} '
                             f'(recebido {type(pd_).__name__})')
    return erros


def validar(cart):
    """Devolve (erros, avisos). Erro impede a geração; aviso aparece no painel."""
    erros, avisos = [], []
    ids, pids, debitos, chaves_doc = set(), set(), {}, set()
    cap = capacidade(cart)
    for it in cart['itens']:
        i = it.get('id') or '?'
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,23}', str(i)):
            erros.append(f'{i}: id inválido')
        if i in ids:
            erros.append(f'{i}: id repetido')
        ids.add(i)
        if it.get('tipo') not in TIPOS:
            erros.append(f'{i}: tipo deve ser {TIPOS}')
        if it.get('grau') not in GRAUS:
            erros.append(f'{i}: grau deve ser {GRAUS}')
        for campo in ('titulo', 'o_que_aconteceu', 'caminho'):
            if not str(it.get(campo) or '').strip():
                erros.append(f'{i}: falta "{campo}" (o cartão precisa responder sem abrir outro arquivo)')
        parcelas = it.get('parcelas') or []
        if not parcelas:
            erros.append(f'{i}: sem parcelas')
        soma = Decimal(0)
        for p in parcelas:
            pid = p.get('id') or '?'
            if pid in pids or pid in ids:
                erros.append(f'{pid}: id de parcela repetido')
            pids.add(pid)
            classe = p.get('classe')
            if classe not in CLASSES:
                erros.append(f'{pid}: classe deve ser {CLASSES}')
            if classe == 'a_apurar':
                if p.get('valor') is not None:
                    erros.append(f'{pid}: a apurar não leva valor (valor desconhecido não é R$ 0,00)')
                if not str(p.get('destrava') or '').strip():
                    erros.append(f'{pid}: a apurar exige "destrava" (o dado que permite calcular)')
            elif p.get('valor') is None or (D(p['valor']) < 0 and not parcela_negativa_aceita(it, p)):
                erros.append(f'{pid}: valor ausente ou negativo')
            else:
                if not p.get('etapa_de'):
                    soma += D(p['valor'])
            for campo in ('origem', 'providencia'):
                if not str(p.get(campo) or '').strip():
                    erros.append(f'{pid}: cadeia incompleta, falta "{campo}" (origem → quitação → providência → efeito → evidência)')
            if p.get('quitacao') not in QUITACOES:
                erros.append(f'{pid}: quitacao deve ser {QUITACOES}')
            if p.get('efeito') not in EFEITOS:
                erros.append(f'{pid}: efeito deve ser {EFEITOS}')
            if not p.get('evidencia') and not it.get('evidencias'):
                erros.append(f'{pid}: sem evidência (na parcela ou no cartão)')
            if p.get('etapa_de') and p['etapa_de'] not in {x.get('id') for x in parcelas}:
                erros.append(f'{pid}: etapa_de aponta para parcela inexistente no cartão')
            if classe == 'confirmada' and not _achado_da_parcela(it, p):
                erros.append(f'{pid}: parcela confirmada sem achado aprovado no recorte (campo "achado")')
            if classe == 'ja_aproveitada' and p.get('efeito') != 'ja_aproveitado':
                erros.append(f'{pid}: parcela já aproveitada leva efeito "ja_aproveitado"')
            # forma de quitação: o que precisa estar demonstrado
            q = p.get('quitacao')
            if q == 'pagamento' and p.get('efeito') == 'caixa':
                guias = p.get('guias') or []
                if not guias:
                    erros.append(f'{pid}: restituição de pagamento exige as guias vinculadas (valor nominal não comprova indébito)')
                else:
                    livre = sum((D(g.get('valor')) - D(g.get('vinculado')) - D(g.get('ja_utilizado')) for g in guias), Decimal(0))
                    if p.get('valor') is not None and D(p['valor']) > livre + CENTAVO:
                        erros.append(f'{pid}: valor {reais(p["valor"])} maior que o indevido e livre das guias ({reais(livre)})')
            if q == 'compensacao':
                dc = p.get('dcomp') or {}
                faltam = [k for k in CAMPOS_DCOMP if not str(dc.get(k) or '').strip()]
                if faltam:
                    erros.append(f'{pid}: débito compensado exige a DCOMP com {", ".join(faltam)}')
                elif re.search(r'cancel|retific', str(dc['procedimento']), re.I) and not str(dc.get('fundamento') or '').strip():
                    erros.append(f'{pid}: {dc["procedimento"]} da DCOMP {dc["numero"]} sem "fundamento" '
                                 f'(estado "{dc["estado"]}" não autoriza presumir o procedimento)')
                if p.get('efeito') == 'caixa':
                    erros.append(f'{pid}: saldo recomposto por DCOMP não é dinheiro recebido; use recompoe_saldo e a etapa seguinte')
            if q == 'parcelamento' and not (p.get('parcelamento') or {}).get('numero'):
                erros.append(f'{pid}: débito parcelado exige o parcelamento (número, situação e análise da revisão da consolidação)')
            if p.get('efeito') == 'reduz_divida':
                ref = str(p.get('debito_ref') or '').strip()
                if not ref:
                    erros.append(f'{pid}: redução de dívida exige "debito_ref" (o débito aberto atingido)')
                elif ref in debitos and not p.get('etapa_de'):
                    erros.append(f'{pid}: dívida {ref} já reduzida por {debitos[ref]} (dívida aberta conta uma única vez)')
                else:
                    debitos[ref] = pid
            if p.get('efeito') == 'monitoramento' and not str((it.get('monitoramento') or {}).get('condicao_retomada') or '').strip():
                erros.append(f'{pid}: monitoramento exige a condição objetiva de retomada no cartão')
            if p.get('efeito') == 'sem_efeito' and not str(p.get('observacao') or '').strip():
                erros.append(f'{pid}: parcela sem benefício precisa explicar o destino do valor em "observacao"')
            if str(p.get('prazo') or '').strip():
                via = cap.get(p.get('via'))
                if not p.get('demonstrado'):
                    erros.append(f'{pid}: prazo informado sem aproveitamento demonstrado')
                elif p.get('efeito') in ('uso_futuro', 'reduz_divida', 'recompoe_saldo') or p.get('providencia', '').lower().startswith('compens'):
                    if not via:
                        erros.append(f'{pid}: prazo exige a via "{p.get("via")}" em "capacidade" (seis meses completos)')
                    else:
                        if via['completos'] < MESES_CAPACIDADE:
                            erros.append(f'{pid}: capacidade da via "{via["via"]}" tem {via["completos"]} meses; são necessários seis completos')
                        nat = it.get('natureza')
                        if nat in COMPATIVEL and not (set(via['aceita']) & COMPATIVEL[nat]):
                            erros.append(f'{pid}: crédito de natureza {nat} não compensa os débitos da via "{via["via"]}"')
                        if p.get('valor') is not None and D(p['valor']) > D(via['liquida_total']) + CENTAVO:
                            erros.append(f'{pid}: valor {reais(p["valor"])} acima da capacidade líquida de seis meses da via '
                                         f'({reais(via["liquida_total"])}): sem prazo de monetização')
        if it.get('potencial') is not None and abs(D(it['potencial']) - soma) > CENTAVO:
            erros.append(f'{i}: parcelas somam {reais(soma)} e o potencial é {reais(it["potencial"])}: falta explicar o destino de '
                         f'{reais(D(it["potencial"]) - soma)}')
        for pd_ in it.get('pendencias') or []:
            if not str(pd_.get('documento') or '').strip() or not str(pd_.get('detentor') or '').strip():
                erros.append(f'{i}: pendência sem documento ou sem quem o detém')
            if not str(pd_.get('procurado_em') or '').strip():
                avisos.append(f'{i}: pendência "{pd_.get("documento")}" sem registro de onde foi procurada no acervo')
            chave = _chave_pendencia(pd_)
            if (i, chave) in chaves_doc:
                erros.append(f'{i}: pendência duplicada dentro do cartão ({pd_.get("documento")})')
            chaves_doc.add((i, chave))
            for ref in pd_.get('parcelas') or []:
                if ref not in {x.get('id') for x in parcelas}:
                    erros.append(f'{i}: pendência cita parcela inexistente {ref}')
    for it in cart['itens']:
        for outro in it.get('sobreposicao') or []:
            if outro not in ids:
                erros.append(f'{it.get("id")}: sobreposição com cartão inexistente {outro}')
    for b in (cart.get('email') or {}).get('blocos') or []:
        if b.get('item') and b['item'] not in ids:
            erros.append(f'e-mail: bloco cita cartão inexistente {b["item"]}')
        if b.get('parcela') and b['parcela'] not in pids:
            erros.append(f'e-mail: bloco cita parcela inexistente {b["parcela"]}')
    if cart.get('estrategia_tributos'):
        erros += validar_estrategia_pendencias(cart)
        import estrategia_tributos
        try:
            estrategia_tributos.calcular(cart, cart)
        except (ValueError, KeyError, TypeError) as e:
            erros.append('Estratégia por tributo: ' + str(e))
    return erros, avisos


def _chave_pendencia(p):
    if p.get('chave'):
        return ('chave', re.sub(r'\D', '', str(p['chave'])))
    if p.get('numero'):
        return ('nf', str(p.get('numero')).strip(), str(p.get('serie') or '').strip(), str(p.get('emitente') or '').strip().upper())
    return ('doc', str(p.get('documento') or '').strip().upper(), str(p.get('competencia') or ''), str(p.get('item') or '').strip().upper(), str(p.get('emitente') or '').strip().upper())


# ---------------------------------------------------------------- decisões (persistência a cada clique)
from arquivos_producao import fonte as fonte_cliente, controle as ctrl, carteira as arquivo_carteira, resolver as resolver_arquivo, tracker as pasta_tracker


def ler_decisoes(arquivo):
    d = ler_json(resolver_arquivo(arquivo), {}) or {}
    d.setdefault('versao', 1)
    if not isinstance(d.get('decisoes'), dict):
        d['decisoes'] = {}
    if not isinstance(d.get('historico'), list):
        d['historico'] = []
    return d


def _backup(arquivo):
    arquivo = Path(arquivo)
    if not arquivo.exists():
        return None
    pasta = arquivo.parent / PASTA_BAK
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / ('decisoes_carteira_%s_%s.json' % (datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'), uuid.uuid4().hex[:6]))
    destino.write_bytes(arquivo.read_bytes())
    for velho in sorted(pasta.glob('decisoes_carteira_*.json'))[:-MANTER_BAKS]:
        try:
            velho.unlink()
        except OSError:
            pass
    return destino


def alvos(cart):
    """{id: ('item'|'parcela', id do cartão)}"""
    m = {}
    for it in cart['itens']:
        m[it['id']] = ('item', it['id'])
        for p in it.get('parcelas') or []:
            m[p['id']] = ('parcela', it['id'])
    return m


def decidir(arquivo, cart, alvo, acao, motivo='', cliente='', *, documento=None):
    """Grava uma decisão (manter, descartar, reabrir) de um cartão ou de uma parcela e acrescenta ao histórico."""
    if acao not in ACOES:
        raise ValueError('ação deve ser manter, descartar ou reabrir')
    mapa = alvos(cart)
    if alvo not in mapa:
        raise KeyError('alvo inexistente na carteira: %s' % alvo)
    motivo = str(motivo or '').strip()[:2000]
    if acao == 'descartar' and not motivo:
        raise ValueError('informe o motivo do descarte')
    if acao == 'descartar' and mapa[alvo][0] == 'parcela':
        it = next(x for x in cart['itens'] if x['id'] == mapa[alvo][1])
        p = next(x for x in it.get('parcelas') or [] if x.get('id') == alvo)
        if p.get('valor') is not None and D(p['valor']) < 0:
            # descartar só a diferença negativa aumentaria o total: o painel nunca cria valor
            raise ValueError('parcela negativa é ajuste da cadeia de saldo: descarte o cartão inteiro ou as parcelas '
                             'positivas que ela compensa')
    doc = documento if documento is not None else ler_decisoes(arquivo)
    bak = None if documento is not None else _backup(arquivo)
    anterior = (doc['decisoes'].get(alvo) or {}).get('estado', 'a_revisar')
    novo = ACOES[acao]
    reg = {'estado': novo, 'motivo': motivo, 'quando': agora(), 'responsavel': responsavel(), 'nivel': mapa[alvo][0],
           'cartao': mapa[alvo][1]}
    item = next(i for i in cart['itens'] if i['id'] == mapa[alvo][1])
    if item.get('revisao_material'):
        reg['revisao_material'] = item['revisao_material']
    reg['canais'] = (doc['decisoes'].get(alvo) or {}).get('canais', {})
    if 'regularizacao' in (doc['decisoes'].get(alvo) or {}):
        reg['regularizacao'] = doc['decisoes'][alvo]['regularizacao']
    doc['decisoes'][alvo] = reg
    doc['historico'].append({'quando': reg['quando'], 'alvo': alvo, 'nivel': reg['nivel'], 'cartao': reg['cartao'],
                             'de': anterior, 'para': novo, 'motivo': motivo, 'responsavel': reg['responsavel']})
    doc['cliente'] = doc.get('cliente') or cliente
    doc['atualizado'] = reg['quando']
    if documento is None:
        gravar_atomico(arquivo, doc)
    return reg, bak



def decidir_canal(arquivo, cart, alvo, canal, incluir, cliente='', *, documento=None):
    """Escolha editorial por canal; não altera classificação, valor ou autorização."""
    if canal not in ('sumario', 'email', 'detalhar_email', 'radar') or type(incluir) is not bool:
        raise ValueError('Canal inválido ou escolha não booleana')
    mapa = alvos(cart)
    if alvo not in mapa:
        raise KeyError('alvo inexistente na carteira: ' + alvo)
    doc = documento if documento is not None else ler_decisoes(arquivo)
    bak = None if documento is not None else _backup(arquivo)
    reg = doc['decisoes'].setdefault(alvo, {})
    antes = (reg.get('canais') or {}).get(canal)
    reg.setdefault('canais', {})[canal] = incluir
    reg.update(quando=agora(), responsavel=responsavel(), nivel=mapa[alvo][0], cartao=mapa[alvo][1])
    if mapa[alvo][0] == 'item':
        for it in cart['itens']:
            if it['id'] == alvo:
                for p in it['parcelas']:
                    (doc['decisoes'].get(p['id'], {}).get('canais') or {}).pop(canal, None)
    doc['historico'].append({'quando':reg['quando'], 'alvo':alvo, 'canal':canal,
        'de':antes, 'para':incluir, 'responsavel':reg['responsavel'], 'nivel':mapa[alvo][0]})
    doc['cliente'] = doc.get('cliente') or cliente
    doc['atualizado'] = reg['quando']
    if documento is None:
        gravar_atomico(arquivo, doc)
    return reg, bak

def decidir_regularizacao(arquivo, cart, alvo, incluir, *, documento=None):
    """Registra a escolha para simulação. Não libera compensação nem muda a aprovação."""
    if type(incluir) is not bool:
        raise ValueError('Informe se o risco entra no cenário de regularização')
    doc = documento if documento is not None else ler_decisoes(arquivo)
    it = next((i for i in para_canal(cart, doc, 'email')['itens'] if i['id'] == alvo), None)
    if not it or it['tipo'] != 'Risco' or not it['ativo']:
        raise ValueError('Selecione um risco aprovado para o e-mail')
    reg = doc['decisoes'].setdefault(alvo, {})
    antes = reg.get('regularizacao', False)
    if antes == incluir:
        return reg, None
    bak = None if documento is not None else _backup(arquivo)
    reg['regularizacao'] = incluir
    evento = {'quando': agora(), 'alvo': alvo, 'nivel': 'item', 'cartao': alvo,
              'canal': 'cenário de regularização', 'de': antes, 'para': incluir, 'responsavel': responsavel()}
    doc['historico'].append(evento)
    doc['atualizado'] = evento['quando']
    if documento is None:
        gravar_atomico(arquivo, doc)
    return reg, bak


def selecao(cart, doc, operacao, ids, motivo='', *, lote=True):
    """Sobreposição editorial reversível. Não cria decisões de mérito nem altera as parcelas."""
    itens = {i['id']: i for i in aplicar(cart, doc)['itens']}
    mapa = doc.setdefault('apresentacao', {})
    if operacao == 'restaurar':
        ultimo = doc.get('ultimo_lote')
        if not ultimo:
            raise ValueError('Nenhum lote para restaurar.')
        if any(k not in itens or mapa.get(k) != v for k, v in ultimo['depois'].items()):
            raise ValueError('O lote tem alterações posteriores. Confira os cartões antes de restaurar.')
        mudancas = ultimo['antes']
    else:
        if operacao not in ('incluir', 'excluir', 'inverter') or not isinstance(ids, list) or not ids:
            raise ValueError('Selecione os itens e a operação.')
        if any(not isinstance(k, str) or k not in itens for k in ids) or len(ids) != len(set(ids)):
            raise ValueError('Cartão repetido ou desconhecido.')
        mudancas = {}
        for k in ids:
            i = itens[k]
            if not i['ativo']:
                continue
            canais = i['canais']
            alvo = not canais['sumario'] if operacao == 'inverter' else operacao == 'incluir'
            if any(p['ativo'] and (p['canais']['sumario'] != alvo or p['canais']['email'] != alvo)
                   for p in i['parcelas']):
                mudancas[k] = {'incluir': alvo}
    antes = {k: mapa.get(k) for k in mudancas}
    for k, v in mudancas.items():
        if v is None:
            mapa.pop(k, None)
        else:
            mapa[k] = v
    if mudancas:
        evento = dict(quando=agora(), responsavel=responsavel(), alvo=', '.join(mudancas),
                      motivo=str(motivo or '').strip()[:2000], operacao=operacao,
                      antes=antes, depois=mudancas, nivel='lote' if lote else 'comercial')
        doc['historico'].append(evento)
        if operacao == 'restaurar':
            doc.pop('ultimo_lote')
        elif lote:
            doc['ultimo_lote'] = {'antes': antes, 'depois': mudancas}
    return list(mudancas)


def aprovado(it, p):
    """Regra do Diego (04/12/2026): o diagnóstico traz tudo ao painel; só o que ele aprova vai às evidências e ao
    e-mail. Parcela aprovada quando ela mesma ou o cartão foi aprovado (mantido) e ela não foi descartada."""
    return p['estado'] == 'mantida' or (it['estado'] == 'mantida' and p['estado'] != 'descartada')


def para_canal(cart, decisoes, canal):
    if canal not in ('sumario', 'email', 'radar'):
        raise ValueError('Canal inválido')
    ef = aplicar(cart, decisoes)
    so_aprovado = bool(cart.get('aprovacao_obrigatoria'))
    for it in ef['itens']:
        for p in it['parcelas']:
            p['ativo'] = p['ativo'] and p['canais'][canal] and (not so_aprovado or aprovado(it, p))
        mortas = {p['id'] for p in it['parcelas'] if not p['ativo']}
        for p in it['parcelas']:
            if p.get('etapa_de') in mortas:
                p['ativo'] = False
        it['ativo'] = it['ativo'] and any(p['ativo'] for p in it['parcelas'])
    return ef

def aplicar(cart, decisoes):
    """Carteira efetiva: cada cartão e parcela ganham `estado` e `ativo`. Cartão descartado desativa todas as parcelas;
    cartão com todas as parcelas descartadas fica inativo. Não muda classe nem valor."""
    dec = (decisoes or {}).get('decisoes') or {}
    efetiva = json.loads(json.dumps(cart))
    for it in efetiva['itens']:
        d = dec.get(it['id']) or {}
        revisao = it.get('revisao_material')
        if revisao and ((cart.get('atualizacao_incremental') or {}).get('equivalentes') or {}).get(it['id'])==revisao:
            revisao = None
        if revisao and d.get('revisao_material') != revisao:
            d = dict(d, estado='a_revisar')
        it['estado'] = d.get('estado', 'a_revisar')
        it['decisao'] = d or None
        vivas = 0
        for p in it.get('parcelas') or []:
            dp = dec.get(p['id']) or {}
            if revisao and dp.get('revisao_material') != revisao and dp.get('estado') == 'mantida':
                dp = dict(dp, estado='a_revisar')
            p['estado'] = dp.get('estado', 'a_revisar')
            p['decisao'] = dp or None
            # padrão do cartão (25/11/2026): hipótese juridicamente impedida nasce fora do Sumário e do e-mail; o Diego decide
            # com aprovação obrigatória a escolha é do Diego no painel: aprovado vai, com o rótulo do item
            padrao = {} if efetiva.get('aprovacao_obrigatoria') else (it.get('canais_padrao') or {})
            p['canais'] = {c: (dp.get('canais') or {}).get(c, (d.get('canais') or {}).get(c, padrao.get(c, True)))
                           for c in ('sumario', 'email', 'radar')}
            filtro = (decisoes or {}).get('apresentacao', {}).get(it['id'])
            if filtro:
                incluir = filtro.get('parcelas', {}).get(p['id'], filtro['incluir'])
                p['canais'].update(sumario=incluir, email=incluir)
            p['canais']['radar'] &= p['canais']['sumario']
            p['canais']['email'] &= p['canais']['sumario']
            p['canais']['detalhar_email'] = bool(p['canais']['email'] and
                (dp.get('canais') or {}).get('detalhar_email', (d.get('canais') or {}).get('detalhar_email', False)))
            p['ativo'] = it['estado'] != 'descartada' and p['estado'] != 'descartada'
            vivas += p['ativo']
        it['ativo'] = it['estado'] != 'descartada' and vivas > 0
        it['canais'] = {c: all(p['canais'][c] for p in it['parcelas']) for c in ('sumario', 'email', 'detalhar_email', 'radar')}
        it['canais_parciais'] = {c: any(p['canais'][c] for p in it['parcelas']) and not it['canais'][c] for c in it['canais']}
        # etapa seguinte de parcela descartada cai junto
        mortas = {p['id'] for p in it.get('parcelas') or [] if not p['ativo']}
        for p in it.get('parcelas') or []:
            if p.get('etapa_de') in mortas:
                p['ativo'] = False
    return efetiva


# ---------------------------------------------------------------- totais
def _conta(p):
    return p.get('ativo', True) and not p.get('etapa_de') and p.get('valor') is not None


def resumo_item(it):
    """Números do cartão: por classe e por destino econômico. Etapas sucessivas contam uma vez."""
    ps = [p for p in it.get('parcelas') or [] if p.get('ativo', True) and not p.get('etapa_de')]
    por_classe = {c: Decimal(0) for c in CLASSES}
    por_efeito = {e: Decimal(0) for e in EFEITOS}
    demonstrado = Decimal(0)
    for p in ps:
        if p.get('valor') is None:
            continue
        por_classe[p['classe']] += D(p['valor'])
        por_efeito[p['efeito']] += D(p['valor'])
        if p.get('demonstrado') and p['efeito'] in ('caixa', 'reduz_divida', 'recompoe_saldo', 'uso_futuro'):
            demonstrado += D(p['valor'])
    comps = sorted({c for p in ps for c in (competencias_da_parcela(p) or [str(p.get('competencia') or '')]) if c})
    return {'confirmado': dinheiro(por_classe['confirmada']), 'estimado': dinheiro(por_classe['estimada']),
            'ja_aproveitado': dinheiro(por_classe['ja_aproveitada']),
            'a_apurar': sum(1 for p in ps if p['classe'] == 'a_apurar'),
            'demonstrado': dinheiro(demonstrado), 'efeitos': {e: dinheiro(v) for e, v in por_efeito.items()},
            'valor': dinheiro(por_classe['confirmada'] + por_classe['estimada']),
            'parcelas_ativas': len(ps), 'parcelas': len([p for p in it.get('parcelas') or [] if not p.get('etapa_de')]),
            'periodo': periodo_texto(comps), 'competencias': comps}


def periodo_texto(comps):
    meses = [c for c in comps if RX_COMP.match(c)]
    fmt = lambda c: f'{c[5:]}/{c[:4]}'
    if meses and len(meses) == len(comps):
        return fmt(meses[0]) if len(meses) == 1 else f'{fmt(meses[0])} a {fmt(meses[-1])}'
    return ', '.join(comps)


def totais(efetiva):
    """Primeira tela: confirmado, estimado (sem sobreposição), aproveitamento demonstrado, monitoramento e riscos.
    Confirmado nunca soma estimada; frentes sobrepostas ficam fora do subtotal estimado.

    Amplitude (Diego, 25/11/2026): `confirmado` e `estimado` são só de teses pacificadas (crédito comprovadamente
    disponível ou estimado por via pacificada). Tese não pacificada tem os próprios totais (`confirmado_nao_pacificado`,
    `estimado_nao_pacificado`) e hipótese juridicamente impedida (efeito `impedido`) soma só o valor teórico, segregado."""
    z = lambda: Decimal(0)
    t = {'confirmado': z(), 'estimado': z(), 'estimado_sobreposto': z(), 'a_apurar': 0, 'demonstrado': z(),
         'confirmado_nao_pacificado': z(), 'estimado_nao_pacificado': z(), 'impedido': z(),
         'monitoramento': z(), 'ja_aproveitado': z(), 'riscos_confirmados': z(), 'riscos_estimados': z(), 'riscos_a_apurar': 0,
         'caixa': z(), 'reduz_divida': z(), 'recompoe_saldo': z(), 'uso_futuro': z()}
    cont = {'itens': 0, 'ativos': 0, 'a_revisar': 0, 'mantidos': 0, 'descartados': 0, 'parcelas_descartadas': 0}
    # 2.3.0: valor por cartão em cada grupo, para a totalização única (bruto → ajustes de sobreposição → líquido)
    grupo = {'riscos_confirmados': {}, 'riscos_estimados': {}, 'estimado': {}}
    rel = {}
    for it in efetiva['itens']:
        cont['itens'] += 1
        cont['a_revisar'] += it.get('estado', 'a_revisar') == 'a_revisar'
        cont['mantidos'] += it.get('estado') == 'mantida'
        cont['descartados'] += it.get('estado') == 'descartada'
        cont['parcelas_descartadas'] += sum(1 for p in it.get('parcelas') or [] if p.get('estado') == 'descartada')
        if not it.get('ativo', True):
            continue
        cont['ativos'] += 1
        sobreposto = bool(it.get('sobreposicao') or it.get('sobreposicao_externa'))
        rel[it['id']] = it.get('sobreposicao_rel') or it.get('sobreposicao') or []
        for p in it.get('parcelas') or []:
            if not p.get('ativo', True) or p.get('etapa_de'):
                continue
            if p['classe'] == 'a_apurar':
                t['riscos_a_apurar' if it['tipo'] == 'Risco' else 'a_apurar'] += 1
                continue
            v = D(p['valor'])
            if it['tipo'] == 'Risco':
                g = 'riscos_confirmados' if p['classe'] == 'confirmada' else 'riscos_estimados'
                t[g] += v
                grupo[g][it['id']] = grupo[g].get(it['id'], Decimal(0)) + v
                continue
            if p['efeito'] == 'impedido':
                t['impedido'] += v                     # valor teórico: fora de qualquer total disponível
                continue
            if p['efeito'] == 'monitoramento':
                t['monitoramento'] += v
                continue
            if p['classe'] == 'ja_aproveitada':
                t['ja_aproveitado'] += v
                continue
            if it.get('natureza') == 'nao_pacificado':
                t['confirmado_nao_pacificado' if p['classe'] == 'confirmada' else 'estimado_nao_pacificado'] += v
                continue                                # tese não pacificada não entra no disponível nem por destino
            if p['classe'] == 'confirmada':
                t['confirmado'] += v
            elif sobreposto:
                t['estimado_sobreposto'] += v          # fora do subtotal por destino; no estimado, pelo líquido (abaixo)
                grupo['estimado'][it['id']] = grupo['estimado'].get(it['id'], Decimal(0)) + v
                continue
            else:
                t['estimado'] += v
                grupo['estimado'][it['id']] = grupo['estimado'].get(it['id'], Decimal(0)) + v
            if p['efeito'] in ('caixa', 'reduz_divida', 'recompoe_saldo', 'uso_futuro'):
                t[p['efeito']] += v
                if p.get('demonstrado'):
                    t['demonstrado'] += v
    if efetiva.get('estrategia_tributos'):
        import estrategia_tributos
        t['demonstrado'] = sum((D(x['alocado']) for x in estrategia_tributos.calcular(efetiva, efetiva)), Decimal(0))
    # 2.3.0 (112): totalização única. Riscos e estimado pelo líquido: sobreposição demonstrada sai uma vez; sobreposição
    # sem tipo conta só o maior do grupo ("a conciliar"). O bruto e os ajustes ficam visíveis.
    import totalizacao
    detalhe = {}
    for g, vals in grupo.items():
        tz = totalizacao.totalizar([{'id': i, 'valor': float(v), 'apresentacao': {'sobreposicao': rel.get(i) or []}}
                                    for i, v in vals.items()])
        detalhe[g] = tz
        if g == 'estimado':
            t['estimado_bruto'] = t['estimado'] + t['estimado_sobreposto']
        else:
            t[g + '_bruto'] = t[g]
        t[g] = Decimal(str(tz['liquido']))
    return dict({k: (dinheiro(v) if isinstance(v, Decimal) else v) for k, v in t.items()}, contagem=cont,
                totalizacao=detalhe)


def primeira_tela(cart, efetiva):
    """Quadros da primeira tela declarados na carteira (`primeira_tela`), recalculados pelas decisões; None sem a lista.
    Medidas: confirmado, estimado, demonstrado e monitoramento (dos totais), identificado (soma das parcelas ativas dos
    cartões listados, com o detalhe por destino) e a_apurar (cartões ativos sem valor)."""
    quadros = cart.get('primeira_tela')
    if not quadros:
        return None
    tot = totais(efetiva)
    por_id = {it['id']: it for it in efetiva['itens']}
    saida = []
    for q in quadros:
        med = q.get('medida', 'identificado')
        if med == 'a_apurar' and not q.get('itens'):
            ids = [it['id'] for it in efetiva['itens'] if it['tipo'] == 'Oportunidade'
                   and any(p['classe'] == 'a_apurar' for p in it.get('parcelas') or [])]
        else:
            ids = [i for i in q.get('itens') or [] if i in por_id]
        r = {'chave': q.get('chave', ''), 'rotulo': q.get('rotulo', ''), 'nota': q.get('nota', ''), 'medida': med,
             'itens': ids, 'valor': None, 'detalhe': [], 'ativos': [i for i in ids if por_id[i].get('ativo', True)]}
        if med in ('confirmado', 'estimado', 'demonstrado', 'monitoramento'):
            r['valor'] = tot[med]
        elif med != 'a_apurar':
            soma, por_classe = Decimal(0), {}
            for i in ids:
                for p in por_id[i].get('parcelas') or []:
                    if not p.get('ativo', True) or p.get('etapa_de') or p.get('valor') is None:
                        continue
                    soma += D(p['valor'])
                    chave = 'já recebido' if p['classe'] == 'ja_aproveitada' else (
                        'sem benefício' if p.get('efeito') == 'sem_efeito' else 'estimado')
                    por_classe[chave] = por_classe.get(chave, Decimal(0)) + D(p['valor'])
            r['valor'] = dinheiro(soma)
            if len(por_classe) > 1:
                r['detalhe'] = [{'rotulo': k, 'valor': dinheiro(v)} for k, v in por_classe.items()]
        saida.append(r)
    return saida


# ---------------------------------------------------------------- ponte com o motor oficial
def revisao_motor(efetiva):
    """{achado: {cancelado, motivo, competencias_descartadas}} para o `ctx.registrar` (levantamento.py)."""
    por = {}
    vivas = {}
    for it in efetiva['itens']:
        for p in it.get('parcelas') or []:
            ach = _achado_da_parcela(it, p)
            if ach and not p.get('etapa_de'):
                vivas[ach] = vivas.get(ach, 0) + int(p.get('ativo', True))
    for it in efetiva['itens']:
        for ach in it.get('achados') or []:
            por.setdefault(ach, {'cancelado': False, 'motivo': '', 'competencias_descartadas': [], '_vivas': 0, '_total': 0})
        motivo_item = (it.get('decisao') or {}).get('motivo', '')
        for p in it.get('parcelas') or []:
            ach = _achado_da_parcela(it, p)
            if not ach or p.get('etapa_de'):
                continue
            r = por.setdefault(ach, {'cancelado': False, 'motivo': '', 'competencias_descartadas': [], '_vivas': 0, '_total': 0})
            r['_total'] += 1
            if p.get('ativo', True):
                r['_vivas'] += 1
                continue
            motivo = (p.get('decisao') or {}).get('motivo') or motivo_item
            # parcela por linhas (lastro, grupo de itens) descarta as linhas; parcela por competência, as competências
            linhas = [int(x) for x in p.get('linhas_origem') or []]
            comps = [] if linhas else competencias_da_parcela(p)
            if it.get('estado') != 'descartada' and vivas.get(ach, 0) and not comps and not linhas:
                raise ValueError(f'{p["id"]}: parcela sem vínculo com as linhas do papel (competencia AAAA-MM, '
                                 f'linhas_competencias ou linhas_origem); descarte o cartão inteiro ou informe o vínculo')
            r['competencias_descartadas'] += comps
            r.setdefault('linhas_descartadas', [])
            r['linhas_descartadas'] += linhas
            r['motivo'] = r['motivo'] or motivo
        if it.get('estado') == 'descartada':
            for ach in it.get('achados') or []:
                por[ach]['cancelado'] = True
                por[ach]['motivo'] = motivo_item or por[ach]['motivo']
    saida = {}
    for ach, r in por.items():
        if r['_total'] and not r['_vivas']:
            r['cancelado'] = True
        if r['cancelado'] or r['competencias_descartadas'] or r.get('linhas_descartadas'):
            saida[ach] = {'cancelado': r['cancelado'], 'motivo': r['motivo'] or 'Descartado na revisão do painel',
                          'competencias_descartadas': sorted(set(r['competencias_descartadas']))}
            if r.get('linhas_descartadas'):
                saida[ach]['linhas_descartadas'] = sorted(set(r['linhas_descartadas']))
    return saida


def esperado_por_achado(efetiva):
    """Valor que o motor deve apurar em cada achado ativo (soma das parcelas ativas vinculadas)."""
    por = {}
    for it in efetiva['itens']:
        for p in it.get('parcelas') or []:
            ach = _achado_da_parcela(it, p)
            if ach and p.get('ativo', True) and not p.get('etapa_de') and p.get('valor') is not None:
                por[ach] = por.get(ach, Decimal(0)) + D(p['valor'])
    return {k: dinheiro(v) for k, v in por.items()}


# ---------------------------------------------------------------- pendências documentais (lista para o cliente)
COLUNAS_PENDENCIAS = ('Oportunidade', 'Documento', 'Chave de acesso', 'Número', 'Série', 'Emitente', 'Competência',
                      'Item / bem', 'Valor relacionado (R$)', 'Quem detém', 'Valor que destrava (R$)',
                      'Parcela(s) vinculada(s)', 'O que o documento comprova')


def pendencias(efetiva):
    """Pendências dos cartões ativos, sem duplicidade; a que só serve a parcelas descartadas sai da lista."""
    vistos, linhas = set(), []
    for it in efetiva['itens']:
        if not it.get('ativo', True):
            continue
        ativas = {p['id'] for p in it.get('parcelas') or [] if p.get('ativo', True)}
        for pd_ in it.get('pendencias') or []:
            if pd_.get('parcelas') and not (set(pd_['parcelas']) & ativas):
                continue
            pd_ = dict(pd_)
            if pd_.get('parcelas'):
                pd_['parcelas'] = [x for x in pd_['parcelas'] if x in ativas]
                ps = [p for p in it['parcelas'] if p['id'] in pd_['parcelas'] and not p.get('etapa_de')]
                pd_['destrava_valor'] = dinheiro(sum(D(p['valor']) for p in ps)) if ps and all(p.get('valor') is not None for p in ps) else None
                pd_['competencia'] = ', '.join(dict.fromkeys(str(p.get('competencia','')) for p in ps))
            chave = _chave_pendencia(pd_)
            if chave in vistos:
                anterior = next(p for p in linhas if _chave_pendencia(p) == chave)
                anterior['cartao'] += '; ' + it['id']
                anterior['titulo'] += '; ' + it['titulo']
                anterior['conferir'] = (anterior.get('conferir') or '') + ' | ' + it['id'] + ': ' + (pd_.get('conferir') or '')
                anterior['parcelas'] = list(dict.fromkeys((anterior.get('parcelas') or []) + (pd_.get('parcelas') or [])))
                if anterior.get('destrava_valor') != pd_.get('destrava_valor'):
                    anterior['destrava_valor'] = None  # parcelas possivelmente sobrepostas: nunca somar a mesma prova
                continue
            vistos.add(chave)
            linhas.append(dict(pd_, cartao=it['id'], titulo=it['titulo']))
    if efetiva.get('estrategia_tributos'):
        import estrategia_tributos
        for trib in estrategia_tributos.calcular(efetiva, efetiva):
            for pd in trib.get('pendencias') or []:
                if not isinstance(pd, dict):
                    # contrato violado (validar reprova); a lista não quebra: o texto vira documento e destrava
                    print(f"[AVISO] estratégia {trib['tributo']}: pendência em texto, esperado {{documento, destrava}}", file=sys.stderr)
                    pd = {'documento': str(pd), 'destrava': str(pd)}
                d = dict(pd, cartao='TRIBUTO_'+trib['tributo'], titulo='Monetização '+trib['tributo'],
                         conferir=pd.get('destrava') or '', detentor='cliente / extrato fiscal', destrava_valor=None,
                         parcelas=[], procurado_em='Acervo fiscal e conciliação por tributo; falta posição atual ou decisão integral')
                chave = _chave_pendencia(d)
                if chave not in vistos:
                    vistos.add(chave); linhas.append(d)
    return linhas


def exportar_pendencias(linhas, pasta, nome='Lista de documentos'):
    """Grava a lista em .xlsx (para o cliente) e .csv. Devolve os dois caminhos."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    def linha(p):
        comp = str(p.get('competencia') or '')
        if RX_COMP.match(comp):
            comp = f'{comp[5:]}/{comp[:4]}'
        return [p.get('titulo', ''), p.get('documento', ''), str(p.get('chave') or ''), str(p.get('numero') or ''),
                str(p.get('serie') or ''), p.get('emitente', ''), comp, p.get('item', ''),
                dinheiro(p['valor']) if p.get('valor') is not None else None, p.get('detentor', ''),
                dinheiro(p['destrava_valor']) if p.get('destrava_valor') is not None else None,
                '; '.join(p.get('parcelas') or []), p.get('conferir', '')]
    dados = [linha(p) for p in linhas]
    arq_csv = pasta / (nome + '.csv')
    with arq_csv.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(COLUNAS_PENDENCIAS)
        for d in dados:
            w.writerow(['' if v is None else (f'{v:.2f}'.replace('.', ',') if isinstance(v, float) else v) for v in d])
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Documentos'
    ws.append(list(COLUNAS_PENDENCIAS))
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='1F3864')
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for d in dados:
        ws.append(d)
        ws.cell(ws.max_row, 3).number_format = '@'          # chave de acesso como texto (44 dígitos)
        for col in (9, 11):
            ws.cell(ws.max_row, col).number_format = '#,##0.00'
    for col, larg in zip('ABCDEFGHIJKLM', (38, 44, 48, 12, 8, 32, 13, 32, 18, 18, 18, 38, 70)):
        ws.column_dimensions[col].width = larg
    ws.freeze_panes = 'A2'
    arq_xlsx = pasta / (nome + '.xlsx')
    wb.save(arq_xlsx)
    return arq_xlsx, arq_csv


# ---------------------------------------------------------------- textos (e-mail e linha do Sumário)
def render(texto, efetiva, tot=None):
    """Troca os marcadores {total_confirmado}, {valor:ID}, {n:ID}, {periodo:ID}, {titulo:ID}, {capacidade:VIA}…"""
    tot = tot or totais(efetiva)
    itens = {it['id']: it for it in efetiva['itens']}
    cap = capacidade(efetiva)

    def troca(m):
        nome, _, arg = m.group(1).partition(':')
        if nome == 'total_confirmado':
            return reais(tot['confirmado'])
        if nome == 'total_estimado':
            return reais(tot['estimado'])
        if nome == 'riscos_confirmados':
            return reais(tot['riscos_confirmados'])
        if nome == 'capacidade' and arg in cap:
            return reais(cap[arg]['liquida_total'])
        if arg in itens:
            r = resumo_item(itens[arg])
            if nome == 'valor':
                return reais(r['valor'])
            if nome == 'confirmado':
                return reais(r['confirmado'])
            if nome == 'estimado':
                return reais(r['estimado'])
            if nome == 'n':
                return str(r['parcelas_ativas'])
            if nome == 'periodo':
                return r['periodo']
            if nome == 'titulo':
                return itens[arg]['titulo']
        raise ValueError('marcador desconhecido no texto: ' + m.group(0))
    # {se:ID|frase}: a frase só entra se o cartão ou a parcela ID continuar ativo (frase no meio de um parágrafo)
    vivos = {it['id'] for it in efetiva['itens'] if it.get('ativo', True)}
    vivos |= {p['id'] for it in efetiva['itens'] for p in it.get('parcelas') or [] if p.get('ativo', True)}
    texto = re.sub(r'\{se:([^|{}]+)\|([^{}]*)\}', lambda m: m.group(2) if m.group(1) in vivos else '', texto)
    return re.sub(r'\{([a-z_]+(?::[^{}]+)?)\}', troca, texto)


def email_md(efetiva):
    """E-mail em Markdown a partir dos blocos da carteira; bloco de cartão ou parcela descartados não entra."""
    blocos = (efetiva.get('email') or {}).get('blocos') or []
    itens = {it['id']: it for it in efetiva['itens']}
    parcelas = {p['id']: p for it in efetiva['itens'] for p in it.get('parcelas') or []}
    tot = totais(efetiva)
    partes = []
    for b in blocos:
        if b.get('item') and not itens[b['item']].get('ativo', True):
            continue
        if b.get('parcela') and not parcelas[b['parcela']].get('ativo', True):
            continue
        if b.get('se') == 'tem_confirmado' and not tot['confirmado']:
            continue
        if b.get('se') == 'tem_estimado' and not tot['estimado']:
            continue
        texto = render(b['texto'], efetiva, tot)
        # "cola": linha de tabela ou de lista que continua o bloco anterior (sem linha em branco entre eles)
        partes.append(('\n' if b.get('cola') and partes else '\n\n' if partes else '') + texto)
    return ''.join(partes).rstrip() + '\n'


# ---------------------------------------------------------------- esqueleto a partir da versão do diagnóstico
def _relativo(arquivo, raiz):
    """Caminho relativo à pasta do cliente (é como o painel abre a evidência); fora dela, devolve como veio."""
    try:
        return Path(arquivo).resolve().relative_to(Path(raiz).resolve()).as_posix() if arquivo and raiz else arquivo
    except ValueError:
        return arquivo



def esqueleto(pacote, destino):
    """Cria a carteira inicial a partir de `achados.json` e das bases por achado: um cartão por achado, uma parcela por
    competência. A análise completa depois a cadeia (origem, quitação, providência, efeito, evidência) e as pendências."""
    import pandas as pd
    pacote = Path(pacote)
    reg = ler_json(pacote / 'achados.json')
    itens = []
    for a in reg['achados']:
        if a['status'] == 'cancelado':
            continue
        ap = a.get('apresentacao') or {}
        classe = 'confirmada' if a['status'] == 'aprovado' else ap.get('classe', 'estimada')
        calc = a['calculo']
        parcelas = []
        if classe == 'a_apurar':
            parcelas.append({'id': f"{a['id']}-apurar", 'competencia': ap.get('periodo', ''), 'valor': None, 'classe': 'a_apurar',
                             'destrava': ap.get('destrava', ''), 'linhas_competencias': a['competencias']})
        else:
            df = pd.read_excel(pacote / a['base'], sheet_name='Base')
            col_per = reg['consultas'][a['consulta']]['coluna_periodo']
            df['_c'] = pd.to_datetime(df[col_per], errors='coerce').dt.strftime('%Y-%m')
            if 'valor_coluna' in calc:
                df['_v'] = pd.to_numeric(df[calc['valor_coluna']], errors='coerce').fillna(0)
            elif 'base_coluna' in calc:
                df['_v'] = pd.to_numeric(df[calc['base_coluna']], errors='coerce').fillna(0) * (calc['aliquota_pis'] + calc['aliquota_cofins'])
            else:
                df['_v'] = pd.to_numeric(df[calc['pis_coluna']], errors='coerce').fillna(0) + pd.to_numeric(df[calc['cofins_coluna']], errors='coerce').fillna(0)
            for comp, grupo in df.groupby('_c', sort=True):
                valor = sum((D(v) for v in grupo['_v']), Decimal(0))
                parcelas.append({'id': f"{a['id']}-{comp}", 'competencia': comp, 'valor': float(valor.quantize(Decimal('0.000001'))),
                                 'classe': classe})
        for p in parcelas:
            p.update({'origem': '', 'quitacao': 'nao_quitado', 'providencia': '', 'efeito': 'uso_futuro', 'via': '',
                      'demonstrado': False})
        itens.append({'id': a['id'], 'tipo': a['tipo'], 'titulo': ap.get('titulo') or a['id'], 'tributo': '', 'natureza': '',
                      'grau': ap.get('grau') or 'Médio', 'achados': [a['id']], 'o_que_aconteceu': calc.get('descricao', ''),
                      'caminho': ap.get('efeito', ''), 'falta': ap.get('pendencia', ''),
                      'sobreposicao': __import__('totalizacao').ids({'apresentacao': ap}),
                      'sobreposicao_rel': __import__('totalizacao').relacoes({'apresentacao': ap}), 'sobreposicao_externa': ap.get('sobreposicao_externa', ''),
                      'evidencias': [{'rotulo': 'Fonte do achado', 'arquivo': _relativo(a['fonte'].get('arquivo', ''), reg.get('raiz_cliente'))}],
                      'parcelas': parcelas,
                      'pendencias': [{'documento': d['documento'], 'conferir': d['conferir'], 'detentor': '', 'procurado_em': ''}
                                     for d in ap.get('documentos') or []]})
    cart = {'versao': 1, 'cliente': {'nome': reg.get('cliente', ''), 'cnpj': '', 'modelo': ''},
            'data_analise': reg['data_analise'], 'versao_diagnostico': reg.get('versao_analise', pacote.name),
            'pipeline': {'especificacao': '', 'layout': '', 'saida': '', 'pos_montagem': []},
            'capacidade': [], 'itens': itens, 'email': {'arquivo': '', 'blocos': []}}
    gravar_atomico(destino, cart)
    return cart


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == 'esqueleto':
        c = esqueleto(argv[1], argv[2])
        print(f'Carteira inicial com {len(c["itens"])} cartão(ões) em {argv[2]}')
        return 0
    cart = carregar(argv[1])
    if cmd == 'validar':
        erros, avisos = validar(cart)
        for a in avisos:
            print('AVISO ' + a)
        for e in erros:
            print('FALHA ' + e)
        print(f'RESULTADO CARTEIRA: {len(erros)} falha(s)')
        return 1 if erros else 0
    if cmd == 'totais':
        ef = aplicar(cart, ler_decisoes(argv[2]) if len(argv) > 2 else None)
        print(json.dumps(totais(ef), ensure_ascii=False, indent=2))
        return 0
    if cmd == 'pendencias':
        ef = aplicar(cart, ler_decisoes(argv[3]) if len(argv) > 3 else None)
        x, c = exportar_pendencias(pendencias(ef), argv[2])
        print(x)
        print(c)
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
