"""Comunicação com o empresário (P1-28; aprovação da caso de referência, 29/11/2026).

Os cartões do Painel Final, o Sumário e o e-mail traziam o texto técnico da frente (premissa, dispositivos, registros do
SPED): longo e inadequado para o empresário. O padrão: cada oportunidade ou risco se entende em cerca de 30 segundos,
respondendo a seis perguntas; a fundamentação técnica vai inteira numa seção separada.

A frente escreve, em `apresentacao.cliente`, quatro frases em linguagem de empresário:
  o_que     O que identificamos?
  por_que   Por que isso é uma oportunidade (ou um risco)?
  como      Como recuperar (ou regularizar)?
  acao      O que precisamos fazer?
O impacto financeiro (valor e classe) e as pendências e prazos saem do registro e da carteira, nunca do texto livre.

Linguagem: sem dispositivo legal, tema, súmula, registro do SPED, campo, código de situação tributária, id interno ou
número de consulta; isso vai na fundamentação técnica. Cada frase com 25 a 240 caracteres; as quatro, até 700.

Padrão definitivo do Sumário executivo interativo (Diego, 29/11/2026; modelo visual da caso de referência): cada item tem
um título objetivo, a SITUAÇÃO IDENTIFICADA (o que aconteceu na empresa, compreensível sem conhecer o diagnóstico) e a
RECOMENDAÇÃO (o que fazer para recuperar ou regularizar; na estimada, os documentos e o procedimento de validação).
A frente pode escrevê-las direto em `apresentacao.situacao` e `apresentacao.recomendacao` (e `documentos[].finalidade`);
sem elas, saem de `apresentacao.cliente`. `executivo()` é a fonte única desses textos para o Painel Final, o Sumário,
as abas de evidência e o e-mail: os mesmos textos, valores e classificações em todos os canais.
"""
from __future__ import annotations

import datetime
import re

CAMPOS = (('o_que', 'O que identificamos'), ('por_que', 'Por que é'), ('como', 'Como'), ('acao', 'O que precisamos fazer'))
MIN_FRASE, MAX_FRASE, MAX_TOTAL = 25, 240, 700
RX_TECNICO = re.compile(
    r'\bart(?:igo)?s?\.?\s*\d'                     # art. 3º
    r'|\bLeis?\s+(?:n[º°o.]\s*)?\d'                 # Lei 10.833
    r'|\b(?:IN|RE|REsp|ADI|ADE|RICMS|RIPI|CARF|Cosit|COSIT|Súmula|Tema|Decreto|Convênio|Conv\.)\s*(?:n[º°o.]\s*)?\d'
    r'|\b(?:CST|CFOP|NCM|EFD|SPED|ECF|ECD|CIAP|DCTF|COD_\w+)\b'
    r'|\b[A-Z]\d{3}\b'                              # registros: C170, M200, E110, F100, N670
    r'|\b[01]\d{3}\b(?![.,]\d)'                     # registros 0111, 1100 (não valores como 1.234,56)
    r'|\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b'               # ids e campos: T10_PROPRIA_BASE, VL_TOT_CONT_REC
    r'|\bconsulta\s+\d{3}\b')


# Empresa já diagnosticada (revisão de entrega, 29/11/2026): os textos executivos podem vir de
# `2. Diagnóstico/executivo.json` ({"itens": {id: {titulo, tributo_origem, situacao, recomendacao,
# documentos: [{documento, finalidade}]}}}), o mesmo formato do modelo da caso de referência. Eles prevalecem sobre o registro
# na apresentação, sem alterar o registro selado da versão, valor, classe ou decisão.
ARQ_EXECUTIVO = 'executivo.json'
_OVR: dict = {}


def carregar_executivo(raiz) -> int:
    """Lê `<raiz>/2. Diagnóstico/executivo.json` (se houver) para os textos executivos; devolve quantos itens leu."""
    import json
    from pathlib import Path
    _OVR.clear()
    if not raiz:
        return 0
    arq = Path(raiz) / '2. Diagnóstico' / ARQ_EXECUTIVO
    try:
        itens = json.loads(arq.read_text(encoding='utf-8-sig')).get('itens') or {}
    except (OSError, ValueError, AttributeError):
        return 0
    _OVR.update({k: v for k, v in itens.items() if isinstance(v, dict)})
    return len(_OVR)


def _ap(achado) -> dict:
    """apresentacao do achado com os textos executivos de `executivo.json`, quando houver."""
    ap = achado.get('apresentacao') or {}
    o = _OVR.get(achado.get('id'))
    if not o:
        return ap
    ap = dict(ap)
    for k in ('situacao', 'recomendacao'):
        if str(o.get(k) or '').strip():
            ap[k] = o[k]
    if str(o.get('titulo') or '').strip():
        ap['titulo_executivo'] = o['titulo']
    if str(o.get('tributo_origem') or '').strip():
        ap['tributo'] = o['tributo_origem']
    if isinstance(o.get('documentos'), list):
        fin = {str(d.get('documento') or '').strip().lower(): d.get('finalidade') for d in o['documentos'] if isinstance(d, dict)}
        docs = [dict(d, finalidade=d.get('finalidade') or fin.get(str(d.get('documento') or '').strip().lower()))
                for d in ap.get('documentos') or [] if isinstance(d, dict)]
        vistos = {str(d.get('documento') or '').strip().lower() for d in docs}
        docs += [dict(d) for d in o['documentos'] if isinstance(d, dict) and d.get('documento')
                 and str(d['documento']).strip().lower() not in vistos]
        ap['documentos'] = docs
    return ap


def apresentavel(achado) -> bool:
    """Item que vai à apresentação comercial: não cancelado, não hipótese impedida e não pendência documental
    excepcional (oportunidade sem valor, R26/R27)."""
    ap = _ap(achado)
    if achado.get('status') == 'cancelado' or ap.get('impedimento'):
        return False
    return not (achado.get('tipo') == 'Oportunidade' and (ap.get('classe') == 'a_apurar' or achado.get('valor') is None))


def pendentes_executivo(registro) -> list:
    """Itens apresentáveis sem texto executivo válido (situação e recomendação, ou as quatro frases), qualquer que seja o
    valor (regra do Diego, 29/11/2026: o limite de R$ 3 mil não dispensa a qualidade da comunicação)."""
    return [a['id'] for a in registro.get('achados') or [] if apresentavel(a) and not valido(a)]


def prazo_de(item_carteira) -> str:
    """Prazo para agir, da carteira econômica (data limite da primeira competência)."""
    lim = ((item_carteira or {}).get('prescricao') or {}).get('data_limite')
    try:
        d = datetime.date.fromisoformat(str(lim)[:10])
    except ValueError:
        return ''
    return f'prazo para agir: até {d:%d/%m/%Y}'


def _reais(v) -> str:
    return 'R$ ' + f'{float(v):,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def _frase(t: str) -> str:
    t = ' '.join(str(t or '').split())
    return t if not t or t[-1] in '.!?' else t + '.'


def cliente(achado) -> dict:
    c = _ap(achado).get('cliente')
    return c if isinstance(c, dict) else {}


MIN_EXEC, MAX_EXEC = 60, 900


def _exec_direto(achado) -> bool:
    ap = _ap(achado)
    return bool(str(ap.get('situacao') or '').strip() and str(ap.get('recomendacao') or '').strip())


def checar(achado) -> list:
    """Falhas do texto ao empresário de um achado material (o aceite da frente recusa)."""
    i = achado.get('id')
    if _exec_direto(achado):
        # padrão executivo: situação e recomendação escritas pela frente
        ap, falhas = _ap(achado), []
        for k, rot in (('situacao', 'situação identificada'), ('recomendacao', 'recomendação')):
            t = ' '.join(str(ap.get(k) or '').split())
            if not MIN_EXEC <= len(t) <= MAX_EXEC:
                falhas.append(f'CLIENTE_TEXTO_LONGO: {i}: apresentacao.{k} ({rot}) com {len(t)} caracteres '
                              f'({MIN_EXEC} a {MAX_EXEC}): o revisor entende o assunto sem conhecer o diagnóstico; o detalhe vai '
                              'na fundamentação técnica')
            m = RX_TECNICO.search(t)
            if m:
                falhas.append(f'CLIENTE_TEXTO_TECNICO: {i}: apresentacao.{k} cita "{m.group(0)}": dispositivo, registro, '
                              'código ou id vão na fundamentação técnica')
        return falhas
    c = cliente(achado)
    if not c:
        return [f'CLIENTE_TEXTO_AUSENTE: {i}: escreva apresentacao.cliente com {", ".join(k for k, _ in CAMPOS)} '
                '(o que identificamos, por que é oportunidade ou risco, como recuperar ou regularizar, o que precisamos '
                'fazer), em linguagem de empresário; a fundamentação técnica fica na premissa e no fundamento']
    falhas, total = [], 0
    for k, rot in CAMPOS:
        t = ' '.join(str(c.get(k) or '').split())
        total += len(t)
        if len(t) < MIN_FRASE:
            falhas.append(f'CLIENTE_TEXTO_AUSENTE: {i}: apresentacao.cliente.{k} ({rot}) vazio ou curto demais')
        elif len(t) > MAX_FRASE:
            falhas.append(f'CLIENTE_TEXTO_LONGO: {i}: apresentacao.cliente.{k} com {len(t)} caracteres (até {MAX_FRASE}): '
                          'uma frase que se lê em segundos; o detalhe vai na fundamentação técnica')
        m = RX_TECNICO.search(t)
        if m:
            falhas.append(f'CLIENTE_TEXTO_TECNICO: {i}: apresentacao.cliente.{k} cita "{m.group(0)}": dispositivo, registro, '
                          'código ou id vão na fundamentação técnica (premissa, fundamento); escreva para o empresário')
    tit = ' '.join(str(c.get('titulo') or '').split())      # opcional: título ao empresário (cartão, e-mail)
    if tit and (len(tit) > 90 or RX_TECNICO.search(tit)):
        falhas.append(f'CLIENTE_TEXTO_TECNICO: {i}: apresentacao.cliente.titulo com até 90 caracteres e sem dispositivo, '
                      'registro, código ou id')
    if total > MAX_TOTAL:
        falhas.append(f'CLIENTE_TEXTO_LONGO: {i}: apresentacao.cliente soma {total} caracteres (até {MAX_TOTAL})')
    return falhas


def valido(achado) -> bool:
    return (_exec_direto(achado) or bool(cliente(achado))) and not checar(achado)


def impacto(achado, natureza: str = '') -> str:
    ap = _ap(achado)
    risco = achado.get('tipo') == 'Risco'
    v = achado.get('valor')
    if v is None or ap.get('classe') == 'a_apurar':
        base = 'valor a apurar (depende dos documentos pedidos)'
    else:
        if achado.get('status') == 'aprovado':
            qual = 'comprovados'
        else:
            qual = 'estimados'
        base = f'{_reais(v)} {qual}' + (' de exposição' if risco else '')
    if risco and isinstance(ap.get('sem_exposicao'), dict):
        base += ', sem desembolso previsto'
    if not risco and natureza == 'nao_pacificado':
        base += ', que dependem de decisão judicial'
    return base


def pendencias_prazos(achado, prazo: str = '') -> str:
    """R25: o documento que confirma a estimativa, pelo nome, e o que faremos com ele; depois o prazo."""
    docs = [d for d in (_ap(achado).get('documentos') or []) if isinstance(d, dict) and d.get('documento')]
    if docs:
        d = docs[0]
        doc = str(d['documento']).rstrip('.')
        doc = doc[:1].lower() + doc[1:] if doc[1:2].islower() else doc     # "Notas fiscais" -> "notas fiscais"; "XML" fica
        pend = (f"valor estimado, a confirmar com {doc}"
                + (f"; ao receber, vamos {str(d['apos_receber']).rstrip('.')}" if d.get('apos_receber') else '')
                + (f' (mais {len(docs) - 1} documento(s))' if len(docs) > 1 else ''))
    else:
        pend = 'nenhum documento pendente'
    return pend + ('; ' + prazo if prazo else '; sem prazo crítico identificado')


ROTULO_DOMINIO = {'PISCOFINS': 'PIS/COFINS', 'FEDERAIS': 'IRPJ/CSLL e tributos federais', 'ICMSIPI': 'ICMS/IPI'}


def tributo_de_origem(achado) -> str:
    rec = ((achado.get('calculo') or {}).get('memoria') or {}).get('recuperacao') or {}
    t = str(rec.get('tributo') or _ap(achado).get('tributo') or '').strip()
    if t and t.lower() not in ('tributo', 'tributo_coluna'):
        return 'PIS/COFINS' if re.fullmatch(r'(?i)pis|cofins', t) else t
    import auditoria
    return ROTULO_DOMINIO.get(auditoria.dominio(achado), 'Outros')


def texto_cartao(achado, natureza: str = '', prazo: str = '') -> str:
    """Os seis pontos no contrato do painel compacto do BAT (caso de referência, 29/11/2026): "Tributo de origem: X • Campo: texto •
    ...". O painel agrupa pelo tributo de origem, mostra um campo por linha e deixa a técnica recolhida."""
    c = cliente(achado)
    risco = achado.get('tipo') == 'Risco'
    limpa = lambda t: _frase(t).replace(' • ', ', ')
    if not c and _exec_direto(achado):
        # padrão executivo sem as quatro frases: o painel compacto do BAT ativo recebe situação e recomendação
        return ' • '.join(['Tributo de origem: ' + tributo_de_origem(achado),
                           'Situação identificada: ' + limpa(situacao(achado, natureza)),
                           'Recomendação: ' + limpa(recomendacao(achado, prazo))])
    return ' • '.join([
        'Tributo de origem: ' + tributo_de_origem(achado),
        'O que identificamos: ' + limpa(c.get('o_que')),
        ('Por que é um risco: ' if risco else 'Por que é uma oportunidade: ') + limpa(c.get('por_que')),
        'Impacto financeiro: ' + limpa(impacto(achado, natureza)),
        ('Como regularizar: ' if risco else 'Como recuperar: ') + limpa(c.get('como')),
        'O que precisamos fazer: ' + limpa(c.get('acao')),
        'Pendências e prazos: ' + limpa(pendencias_prazos(achado, prazo)),
    ])


def _docs(achado) -> list:
    return [d for d in (_ap(achado).get('documentos') or []) if isinstance(d, dict) and d.get('documento')]


def _estimada(achado) -> bool:
    return achado.get('status') != 'aprovado' and achado.get('valor') is not None


def situacao(achado, natureza: str = '') -> str:
    """Situação identificada: o que aconteceu na empresa, por que é oportunidade ou risco, e o impacto."""
    ap = _ap(achado)
    if str(ap.get('situacao') or '').strip():
        base = _frase(ap['situacao'])
    else:
        c = cliente(achado)
        risco = achado.get('tipo') == 'Risco'
        base = ' '.join([_frase(c.get('o_que')), ('Risco: ' if risco else 'Oportunidade: ') + _frase(c.get('por_que'))])
    return base + ' Impacto: ' + _frase(impacto(achado, natureza))


def recomendacao(achado, prazo: str = '') -> str:
    """Recomendação: o que fazer para recuperar ou regularizar; na estimada, os documentos e o procedimento de validação
    após o recebimento (R25); depois o prazo."""
    ap = _ap(achado)
    if str(ap.get('recomendacao') or '').strip():
        t = _frase(ap['recomendacao'])
    else:
        c = cliente(achado)
        t = ' '.join(x for x in (_frase(c.get('como')), _frase(c.get('acao'))) if x)
    docs = _docs(achado)
    if _estimada(achado) and docs:
        baixo = t.lower()
        faltam = [d for d in docs if str(d['documento']).strip().lower()[:40] not in baixo]
        if faltam:
            t += ' Documentos: ' + '; '.join(str(d['documento']).strip().rstrip('.') for d in faltam) + '.'
        apos = '; '.join(dict.fromkeys(str(d.get('apos_receber') or '').strip().rstrip('.') for d in docs
                                       if str(d.get('apos_receber') or '').strip()))
        if apos and apos.lower()[:40] not in baixo:
            t += f' Ao receber, vamos {apos[:1].lower() + apos[1:]}.'
    if prazo and prazo.lower() not in t.lower():
        t += ' ' + _frase(prazo[:1].upper() + prazo[1:])
    return t


def titulo_executivo(t: str) -> str:
    """Título sem fundamentação legal: tira o parêntese ou o trecho final com dispositivo, tema ou registro
    ("... (tese não pacificada, Tema 1.067)" -> "..."). A referência fica na fundamentação técnica."""
    t = ' '.join(str(t or '').split())
    t = re.sub(r'\s*\(([^()]*)\)', lambda m: '' if RX_TECNICO.search(m.group(1)) else m.group(0), t)
    t = re.sub(r'\s*[,;:—–-]\s*[^,;:—–-]*$', lambda m: '' if RX_TECNICO.search(m.group(0)) else m.group(0), t)
    return t.strip()


def executivo(achado, natureza: str = '', prazo: str = '', titulo: str = '') -> dict:
    """Fonte única do texto executivo (Painel Final, Sumário, abas de evidência e e-mail)."""
    ap = _ap(achado)
    return {'titulo': titulo_executivo(ap.get('titulo_executivo') or cliente(achado).get('titulo') or titulo or ap.get('titulo')
                                       or achado.get('id')),
            'tributo_origem': tributo_de_origem(achado),
            'situacao': situacao(achado, natureza), 'recomendacao': recomendacao(achado, prazo),
            'documentos': [{'documento': str(d['documento']).strip(),
                            'finalidade': str(d.get('finalidade') or d.get('apos_receber') or d.get('conferir') or '').strip()}
                           for d in _docs(achado)]}


def situacao_sumario(achado, natureza: str = '') -> str:
    """Coluna Situação do Sumário: a situação identificada do padrão executivo."""
    return situacao(achado, natureza)


def recomendacao_sumario(achado, prazo: str = '') -> str:
    """Coluna Recomendação do Sumário: a recomendação do padrão executivo."""
    return recomendacao(achado, prazo)


def fundamentacao_tecnica(achado, fundamento: str = '', via: str = '') -> str:
    """A fundamentação técnica inteira, separada do texto ao empresário."""
    ap = _ap(achado)
    partes = [('Fundamento', fundamento or ap.get('fundamento')), ('Premissa e cálculo', ap.get('premissa')
                                                                      or (achado.get('calculo') or {}).get('descricao')),
              ('Via', via or ap.get('efeito')), ('Pendência técnica', ap.get('pendencia')), ('Período', ap.get('periodo'))]
    return ' '.join(f'{r}: {_frase(t)}' for r, t in partes if str(t or '').strip())
