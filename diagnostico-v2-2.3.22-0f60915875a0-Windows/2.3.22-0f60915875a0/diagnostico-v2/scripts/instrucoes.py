"""Instrução vigente: nenhuma orientação de revisão, correção ou devolução se perde (P0 da homologação; caso de referência,
28/11/2026).

Na 112 (2.3.15), a retomada por versão mandou ao worker só as falhas do aceite. A orientação do coordenador
(`_devolucao.md`), a revisão crítica e a ADR 0016 ficaram fora do contexto. As 13 frentes passaram no aceite novo e
mantiveram valores e classes que a revisão tinha refeito na fonte, como o R14_CAFE de R$ 4,52 mi sobre café com alíquota
zero. Ter a instrução no contexto também não prova que ela foi cumprida.

O que este módulo garante, em toda modalidade de execução: despacho inicial, retomada parcial, reabertura, migração de
versão, reprocessamento e correção decorrente de auditoria. Todas passam por `supervisor.prompt_de`.

1. **Coleta** (`vigentes`): todas as instruções que valem para o ticket, cada uma com id estável, origem
   (arquivo e seção) e sha256:
   - as seções do coordenador no `saidas/NN/_devolucao.md` (cabeçalho com "Orientação", "Complemento" ou "rodada");
   - a revisão crítica registrada (`contraprova/revisao_critica/<grupo>/revisao.md`), uma por achado do ticket;
   - as ADRs do cliente (`docs/adr`) que citam um achado do ticket.
2. **Composição** (`compor`): o bloco vai inteiro ao worker, em qualquer modalidade, somado à orientação do momento e
   nunca no lugar dela. Seção marcada "(substitui DEV<k>)" deixa a anterior listada como substituída, nunca apagada.
   Texto longo é cortado só com aviso explícito e o caminho do texto completo.
3. **Rastro** (`registrar_entrega`): `saidas/NN/_instrucoes_entregues.json` acumula, por despacho, a modalidade, os ids
   e o sha256 de cada instrução que o worker recebeu.
4. **Cumprimento** (`conferir`): cada ponto material tem resposta em `saidas/NN/tratamento.json`:
   `{"<ponto>": {"estado": "acatado|divergente|nao_aplicavel", "resposta": "...", "evidencia": ["<arquivo>", ...]}}`.
   - "acatado" diz o que mudou e aponta a evidência (memória, resumo, papel);
   - "divergente" é aceito com fundamento técnico e prova na fonte; o agente não precisa concordar com os valores da
     revisão, mas responde a cada divergência;
   - "nao_aplicavel" diz por quê.
   O aceite da frente reprova o ponto sem resposta. A junção (90) e o fechamento não avançam com ponto material sem
   tratamento em nenhum produtor.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

ESTADOS = ('acatado', 'divergente', 'nao_aplicavel')
MIN_RESPOSTA = 40            # caracteres: resposta objetiva, não "ok"
MIN_FUNDAMENTO_DIVERGENTE = 80
LIMITE_PROMPT = 60000        # acima disso o texto vai cortado, com aviso e caminho (nunca em silêncio)
RX_AUTOMATICA = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?\s+—')   # seção gravada pelo supervisor (contrato)
RX_RV = re.compile(r'^\s*-\s*(RV-[A-Z]?\d+)\s*\[(Alto|Médio|Medio)\]\s*(.+)$', re.M)
RX_SUBSTITUI = re.compile(r'\(substitui\s+(DEV\d+)\)', re.I)
RX_ID = re.compile(r'^##\s+([A-Za-z][A-Za-z0-9_]{1,23})\b')


def _sha(txt: str) -> str:
    return hashlib.sha256(txt.encode('utf-8')).hexdigest()


def _secoes(txt: str):
    """[(cabeçalho, corpo)] das seções "## " na ordem do arquivo."""
    partes = re.split(r'(?m)^## ', txt)
    out = []
    for p in partes[1:]:
        cab, _, corpo = p.partition('\n')
        out.append((cab.strip(), corpo.strip()))
    return out


def _ids_do_ticket(tr, nn) -> set:
    import tickets as T
    s = tr.saida(nn)
    rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
    try:
        julg = json.loads((s / 'julgamento.json').read_text(encoding='utf-8')) if (s / 'julgamento.json').is_file() else {}
    except ValueError:
        julg = {}
    ids = set(T._ids_registrados(rec, julg)) if hasattr(T, '_ids_registrados') else set()
    ids |= {f.get('achado_id') for f in (julg.get('frentes') or []) if isinstance(f, dict) and f.get('achado_id')}
    return {i for i in ids if i}


def _cita(txt: str, i: str) -> bool:
    return re.search(r'(?<![A-Za-z0-9_])' + re.escape(i) + r'(?![A-Za-z0-9_])', txt) is not None


def vigentes(tr, nn) -> list:
    """Instruções que valem para o ticket NN, com pontos materiais. Cada item: {id, tipo, origem, titulo, texto, sha256,
    pontos: [{id, achado, texto}], substituida_por}."""
    nn = str(nn).zfill(2)
    out = []
    ids = _ids_do_ticket(tr, nn)
    # 1. devolução do coordenador: toda seção que não é a falha de contrato gravada pelo supervisor (essa o aceite recobra)
    dev = tr.saida(nn) / '_devolucao.md'
    if dev.is_file():
        k = 0
        substituidas = {}
        secoes = []
        for cab, corpo in _secoes(dev.read_text(encoding='utf-8')):
            if RX_AUTOMATICA.match(cab):
                continue             # falha de contrato devolvida pelo supervisor: o próprio aceite a recobra
            k += 1
            iid = f'DEV{k}'
            for velho in RX_SUBSTITUI.findall(cab):
                substituidas[velho.upper()] = iid
            secoes.append((iid, cab, corpo))
        for iid, cab, corpo in secoes:
            itens = [l[2:].strip() for l in corpo.splitlines() if l.startswith('- ')]
            pontos = ([{'id': f'{iid}.{n}', 'achado': next((i for i in sorted(ids) if _cita(t, i)), None), 'texto': t}
                       for n, t in enumerate(itens, 1)] if itens else
                      [{'id': iid, 'achado': next((i for i in sorted(ids) if _cita(corpo, i)), None), 'texto': cab}])
            sub = substituidas.get(iid)
            out.append({'id': iid, 'tipo': 'devolucao', 'origem': f'saidas/{nn}/_devolucao.md § {cab}', 'titulo': cab,
                        'texto': corpo, 'sha256': _sha(cab + '\n' + corpo), 'pontos': [] if sub else pontos,
                        'substituida_por': sub})
    # instrução já entregue continua vigente (o achado descartado ou renomeado não leva o ponto junto)
    hist = _entregues(tr, nn)
    ja = {i for i in hist}
    cita_ticket = re.compile(r'(?i)\b(?:ticket|frente)s?\W{0,4}(?:\d{2}\s*,\s*)*0*' + str(int(nn)) + r'\b')
    # 2. revisão crítica registrada: um ponto por achado do ticket
    rc = tr.raiz / 'contraprova' / 'revisao_critica'
    if rc.is_dir():
        for arq in sorted(rc.glob('*/revisao.md')):
            for cab, corpo in _secoes(arq.read_text(encoding='utf-8')):
                m = RX_ID.match('## ' + cab)
                eh_achado = bool(m) and bool(re.search(r'\d', m[1]))       # "## Resumo" e "## Achados" não são achado
                if eh_achado and (m[1] in ids or f'RC-{m[1]}' in ja or cita_ticket.search(corpo)):
                    iid = f'RC-{m[1]}'
                    out.append({'id': iid, 'tipo': 'revisao_critica', 'origem': f'{arq.relative_to(tr.raiz).as_posix()} § {cab}',
                                'titulo': cab, 'texto': corpo, 'sha256': _sha(cab + '\n' + corpo),
                                'pontos': [{'id': iid, 'achado': m[1], 'texto': f'revisão crítica de {m[1]}: {cab}'}],
                                'substituida_por': None})
    # 3. ADRs do cliente que citam achado do ticket
    adr = tr.raiz.parent.parent / 'docs' / 'adr'
    if adr.is_dir():
        for arq in sorted(adr.glob('*.md')):
            txt = arq.read_text(encoding='utf-8')
            num = (re.match(r'(\d+)', arq.name) or [None, arq.stem])[1]
            iid = f'ADR{num}'
            citados = sorted(i for i in ids | {p.split('-', 1)[1] for p in ja if p.startswith(iid + '-')} if _cita(txt, i))
            if not citados and not (cita_ticket.search(txt) or iid in ja):
                continue
            out.append({'id': iid, 'tipo': 'adr', 'origem': f'docs/adr/{arq.name}', 'titulo': txt.splitlines()[0].lstrip('# ').strip()
                        if txt.strip() else arq.name, 'texto': txt.strip(), 'sha256': _sha(txt),
                        'pontos': ([{'id': f'{iid}-{i}', 'achado': i, 'texto': f'{arq.name} decide sobre {i}'} for i in citados]
                                   or [{'id': iid, 'achado': None, 'texto': f'{arq.name} cita este ticket'}]),
                        'substituida_por': None})
    # 3b. correção decorrente de auditoria independente: cada RV Alto/Médio da revisão (92) é ponto do 93
    rv = tr.raiz / 'revisao.md'
    if nn == '93' and rv.is_file():
        txt = rv.read_text(encoding='utf-8')
        itens = RX_RV.findall(txt)
        if itens and '<!-- rodada-rv:' in txt:
            import auditoria_pareto as AP
            txt += '\n' + '\n'.join(rv['rv_sha'] for rv in AP.apontamentos(tr).values())
        if itens:
            out.append({'id': 'AUD', 'tipo': 'auditoria', 'origem': 'revisao.md', 'titulo': 'Revisão independente (92)',
                        'texto': '\n'.join(f'- {i} [{g}] {t}' for i, g, t in itens), 'sha256': _sha(txt),
                        'pontos': [{'id': i, 'achado': None, 'texto': f'[{g}] {t}'} for i, g, t in itens],
                        'substituida_por': None})
    # 3c. diagnóstico anterior reprovado: cada achado dele, da frente dona, exige justificativa de manutenção ou alteração
    import revisao_tributaria as RT
    reps = RT.reprovacoes(tr)
    if reps:
        por_ticket = {t.id: _ids_do_ticket(tr, t.id) for t in tr.tickets() if int(t.id) < 90}
        for k, rep in enumerate(reps, 1):
            meus = sorted(a for a in rep.get('achados') or {} if RT.dono_do_achado(tr, a, por_ticket) == nn)
            if not meus:
                continue
            iid = f'REPROV{k}'
            texto = (f'O diagnóstico {rep["pacote"]} foi reprovado ({rep.get("motivo") or "sem motivo registrado"}). '
                     'Para cada achado abaixo, justifique com fundamento e evidência a manutenção ou a alteração do valor e '
                     'da classe; manter o valor exige o campo "manutencao" com o porquê.\n' +
                     '\n'.join(f'- {a}: R$ {float(rep["achados"][a]["valor"] or 0):,.2f} ({rep["achados"][a]["classe"]})'
                               for a in meus))
            out.append({'id': iid, 'tipo': 'reprovacao', 'origem': f'reprovacoes.json § {rep["pacote"]}',
                        'titulo': f'Diagnóstico reprovado {rep["pacote"]}', 'texto': texto, 'sha256': _sha(texto),
                        'pontos': [{'id': f'{iid}-{a}', 'achado': a, 'texto': f'reprovado: {a} = R$ '
                                    f'{float(rep["achados"][a]["valor"] or 0):,.2f} ({rep["achados"][a]["classe"]})',
                                    'reprovado': rep['achados'][a]} for a in meus],
                        'substituida_por': None})
    # 4. entregue antes e não localizada agora: nunca some em silêncio; vira ponto a responder
    presentes = {x['id'] for x in out} | {p['id'] for x in out for p in x['pontos']}
    for i in sorted(ja - presentes):
        if i.startswith('DEV') or i == 'AUD' or not (i.startswith('RC-') or i.startswith('ADR') or i.startswith('RV-')):
            continue                 # a devolução só cresce (append); falha de contrato o aceite recobra
        out.append({'id': i, 'tipo': 'historico', 'origem': f'saidas/{nn}/_instrucoes_entregues.json', 'titulo': i,
                    'texto': f'A instrução {i} foi entregue antes e não está mais na fonte. Responda se ela foi cumprida, '
                             'superada (por qual instrução) ou não se aplica.', 'sha256': _sha(i),
                    'pontos': [{'id': i, 'achado': None, 'texto': f'instrução anterior {i} não localizada na fonte'}],
                    'substituida_por': None})
    # 5. instruções que mandam o contrário sobre o mesmo achado viram ponto de decisão
    out += _conflitos(out, ids)
    return out


def _entregues(tr, nn) -> set:
    """Ids de instrução e de ponto já entregues ao worker deste ticket (rastro)."""
    arq = tr.saida(nn) / '_instrucoes_entregues.json'
    try:
        hist = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    except ValueError:
        return set()
    out = set()
    for h in hist:
        for i in h.get('instrucoes') or []:
            out.add(i.get('id'))
            out |= set(i.get('pontos') or [])
    return {x for x in out if x}


def pontos(tr, nn) -> list:
    return [p for x in vigentes(tr, nn) if not x['substituida_por'] for p in x['pontos']]


# caminho absoluto e `.`: o worker roda na raiz do cliente, onde não há tickets.py (449, 10/12/2026)
REGISTRAR = f'`python "{Path(__file__).resolve().parent / "tickets.py"}" registrar-tratamento . NN respostas.json`'

FORMATO = ('Prepare respostas.json e registre com ' + REGISTRAR + ' '
           'após finalizar as saídas. O comando grava `saidas\\NN\\tratamento.json`. Copie a assinatura de cada ponto: {"<ponto>": '
           '{"assinatura": "<assinatura do ponto>", "estado": "acatado|divergente|nao_aplicavel", "resposta": "<o que '
           'você fez ou por que diverge, com o dado concreto da fonte: valor, registro, dispositivo, arquivo>", '
           '"evidencia": ["<arquivo da sua saída ou do acervo que prova a resposta>"]}}. Achado que você excluiu ou '
           'descartou leva também "descarte": {"motivo": "<fundamento>", "evidencia": ["<arquivo>"]}. Em conflito '
           'entre instruções, diga em "prevalece" qual vale e por quê. Você não precisa concordar com os valores da '
           'revisão: divergência com fundamento técnico e prova na fonte é aceita. Resposta genérica, repetida, sem '
           'evidência ou que cite só a própria instrução reprova o aceite e trava o fechamento.')
RX_CONCRETO = re.compile(r'\d{3,}|\bart\.|\bLei\b|\bIN\b|\bCST\b|\bNCM\b|\b[A-Z]\d{3}\b|\.(xlsx|xlsm|csv|json|parquet|pdf|txt|md)\b'
                         r'|R\$\s?\d', re.I)
CLASSES_DIRETIVA = {'descartar': re.compile(r'descart|exclu[ai]|elimin|cancel', re.I),
                    'manter': re.compile(r'\bmant(enha|er|ém|em)\b|confirm(e|ar)\b|preserv', re.I)}
CIRCULARES = ('tratamento.json', '_devolucao.md', '_instrucoes_entregues.json', '_instrucoes_vigentes.md')


def _assinatura(x) -> str:
    return x['sha256'][:12]


def _conflitos(vs, ids_atuais) -> list:
    """Instruções vigentes de origens diferentes que mandam o contrário sobre o mesmo achado (manter × descartar).
    Não decide quem vale: vira ponto para o agente dizer qual prevalece e por quê."""
    por_achado = {}
    for x in vs:
        if x['substituida_por']:
            continue
        for p in x['pontos']:
            if p['achado']:
                por_achado.setdefault(p['achado'], []).append(x)
    out = []
    for achado, xs in por_achado.items():
        classes = {}
        for x in xs:
            trecho = ' '.join(l for l in x['texto'].splitlines() if _cita(l, achado)) or x['texto']
            for c, rx in CLASSES_DIRETIVA.items():
                if rx.search(trecho):
                    classes.setdefault(c, set()).add(x['id'])
        if len(classes) > 1 and len(set().union(*classes.values())) > 1:
            envolvidas = sorted(set().union(*classes.values()))
            texto = (f'Instruções possivelmente conflitantes sobre {achado}: ' +
                     '; '.join(f'{c}: {", ".join(sorted(v))}' for c, v in classes.items()) +
                     '. Diga em "prevalece" qual instrução vale e por quê.')
            out.append({'id': f'CONF-{achado}', 'tipo': 'conflito', 'origem': ', '.join(envolvidas), 'titulo': texto,
                         'texto': texto, 'sha256': _sha(texto),
                         'pontos': [{'id': f'CONF-{achado}', 'achado': achado, 'texto': texto, 'conflito': envolvidas}],
                         'substituida_por': None})
    return out


def compor(tr, nns, compacto=False) -> tuple:
    """(texto, manifesto). Grava sempre o texto integral em saidas/NN/_instrucoes_vigentes.md. O prompt leva o texto
    inteiro enquanto couber; acima do limite, leva cada instrução resumida com o aviso e o caminho do texto integral, e
    NUNCA corta a lista de pontos (o que é material não é omitido por tamanho)."""
    blocos, manifesto = [], []
    for nn in nns:
        nn = str(nn).zfill(2)
        vs = vigentes(tr, nn)
        if not vs:
            continue
        hist = _historico(tr, nn)
        integral = [f'# Instruções vigentes do ticket {nn}']
        for x in vs:
            integral += [f'## {x["id"]} · {x["tipo"]} · {x["origem"]} · assinatura {_assinatura(x)}', x['texto']]
        arq_int = tr.saida(nn) / '_instrucoes_vigentes.md'
        arq_int.parent.mkdir(parents=True, exist_ok=True)
        arq_int.write_text('\n\n'.join(integral) + '\n', encoding='utf-8')
        total = sum(len(x['texto']) for x in vs)
        resumir = compacto or total > LIMITE_PROMPT
        linhas = [f'## Instruções vigentes do ticket {nn} (todas valem; nenhuma substitui a outra sem marca explícita)']
        if resumir:
            linhas.append(f'[As instruções somam {total} caracteres: o texto integral está em `{arq_int}`; LEIA-O INTEIRO antes '
                          'de responder. Abaixo, o início de cada uma e a lista completa de pontos.]')
        for x in vs:
            versoes = [h for h in hist.get(x['id'], []) if h != x['sha256']]
            versao = len(dict.fromkeys(versoes)) + 1
            maximo = 180 if compacto else 600
            corpo = x['texto'] if not resumir else (x['texto'][:maximo] + ' […]')
            est = f' — SUBSTITUÍDA por {x["substituida_por"]} (histórico; não é obrigação)' if x['substituida_por'] else ''
            linhas += [f'### {x["id"]} · {x["tipo"]} · {x["origem"]} · versão {versao} · assinatura {_assinatura(x)}{est}',
                       corpo]
            manifesto.append({'ticket': nn, 'id': x['id'], 'tipo': x['tipo'], 'origem': x['origem'], 'sha256': x['sha256'],
                              'versao': versao, 'resumida': resumir, 'substituida_por': x['substituida_por'],
                              'pontos': [p['id'] for p in x['pontos']]})
        pts = [(x, p) for x in vs if not x['substituida_por'] for p in x['pontos']]
        if pts:
            linhas.append(f'### Pontos a responder no ticket {nn} ({len(pts)})')
            linhas += [f'- {p["id"]} · assinatura {_assinatura(x)}' + (f' ({p["achado"]})' if p['achado'] else '')
                       + f': {p["texto"]}' for x, p in pts]
            linhas.append(FORMATO.replace('NN', nn))
        blocos.append('\n\n'.join(linhas))
    return '\n\n'.join(blocos), manifesto


def _historico(tr, nn) -> dict:
    """{id da instrução: [sha256 entregues, na ordem]}."""
    arq = tr.saida(nn) / '_instrucoes_entregues.json'
    try:
        hist = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    except ValueError:
        return {}
    out = {}
    for h in hist:
        for i in h.get('instrucoes') or []:
            out.setdefault(i.get('id'), []).append(i.get('sha256'))
    return out


def registrar_entrega(tr, nns, modalidade: str, manifesto: list, prompt: str):
    """Rastro do que o worker recebeu, por despacho (append): modalidade, id, versão e assinatura de cada instrução."""
    for nn in nns:
        nn = str(nn).zfill(2)
        arq = tr.saida(nn) / '_instrucoes_entregues.json'
        try:
            hist = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
        except ValueError:
            hist = []
        meus = [m for m in manifesto if m['ticket'] == nn]
        hist.append({'ts': datetime.now().isoformat(timespec='seconds'), 'modalidade': modalidade, 'instrucoes': meus,
                     'demonstracao_conjunta': nn.isdigit() and 10 <= int(nn) <= 79,
                     'prompt_sha256': _sha(prompt), 'conciliar_evidencias': 'references/conciliacao-evidencias.md' in prompt,
                     'prompt_contem_todas': all(m['id'] in prompt and m['sha256'][:12] in prompt for m in meus),
                     'pontos_no_prompt': all(p in prompt for m in meus if not m['substituida_por'] for p in m['pontos'])})
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding='utf-8')


def _evidencias(tr, nn, r, origem_instrucao: str):
    """(existentes, circulares): evidência que existe e não é a própria instrução, o tratamento ou o rastro."""
    evid = [e for e in (r.get('evidencia') or []) if isinstance(e, str) and e.strip()]
    origem = origem_instrucao.split(' § ')[0].replace('\\', '/')
    existentes, circulares = [], []
    for e in evid:
        nome = e.replace('\\', '/').split('#')[0].split(' § ')[0].strip()
        if not _existe(tr, nn, nome):
            continue
        if any(nome.endswith(c) for c in CIRCULARES) or (origem and nome.endswith(origem.split('/')[-1])
                                                         and origem.split('/')[-1] not in ('resumo.md',)):
            circulares.append(nome)
        else:
            existentes.append(nome)
    return existentes, circulares


def _menciona(tr, nn, arq: str, termos) -> bool:
    """Evidência em texto (md, txt, json) precisa tratar do ponto: citar o achado ou o ponto."""
    if not re.search(r'\.(md|txt|json)$', arq, re.I):
        return True
    try:
        txt = _origem(tr, nn, arq).read_text(encoding='utf-8', errors='replace')
    except (OSError, ValueError):
        return False
    return any(t and _cita(txt, t) for t in termos)


def _prova_adr(tr, nn, x):
    arquivo = tr.raiz.parent.parent / x['origem']
    return {'ticket': nn, 'adr': x['id'], 'origem': x['origem'],
            'sha256': hashlib.sha256(arquivo.read_bytes()).hexdigest()}


def registrar_tratamento(tr, nn, respostas):
    """Grava respostas e provas de saída juntas, sem importar provas do rascunho."""
    nn = str(nn).zfill(2)
    if not re.fullmatch(r'[0-9]{2}', nn):
        raise ValueError('ticket inválido')
    registro = {p: dict(r) for p, r in respostas.items()}
    for r in registro.values():
        r.pop('prova_adr', None)
    for x in vigentes(tr, nn):
        if x['tipo'] == 'adr':
            for p in x['pontos']:
                r = registro.get(p['id'], {})
                if x['origem'] in (r.get('evidencia') or []):
                    r['prova_adr'] = _prova_adr(tr, nn, x)
    destino = tr.saida(nn) / 'tratamento.json'
    if destino.exists():
        anterior = json.loads(destino.read_text(encoding='utf-8'))
        anterior.update(registro)
        registro = anterior
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding='utf-8')


def conferir(tr, nn) -> list:
    """Falhas de cumprimento por ponto material: sem resposta, sem vínculo com a instrução recebida, resposta genérica ou
    repetida, evidência inexistente ou circular, divergência sem fundamento, descarte sem justificativa, conflito sem
    decisão. O mérito (premissa tributária) é da revisão independente; aqui se exige resposta fundamentada e provada."""
    nn = str(nn).zfill(2)
    vs = vigentes(tr, nn)
    pts = [(x, p) for x in vs if not x['substituida_por'] for p in x['pontos']]
    if not pts:
        return []
    arq = tr.saida(nn) / 'tratamento.json'
    try:
        trat = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else {}
    except ValueError as erro:
        return [f'DEVOLUCAO_SEM_TRATAMENTO: tratamento.json ilegível ({erro})']
    historico = _historico(tr, nn)
    entregues = {s[:12] for v in historico.values() for s in v if s}
    ids_atuais = _ids_do_ticket(tr, nn)
    norm = {}
    for x, p in pts:
        r = trat.get(p['id'])
        if isinstance(r, dict):
            k = re.sub(r'\W+', ' ', str(r.get('resposta') or '').lower()).strip()
            if k:
                norm.setdefault(k, []).append(p['id'])
    falhas = []
    for x, p in pts:
        r = trat.get(p['id'])
        rot = p['id'] + (f' ({p["achado"]})' if p['achado'] else '')
        if not isinstance(r, dict) or r.get('estado') not in ESTADOS:
            falhas.append(f'DEVOLUCAO_SEM_TRATAMENTO: {rot} sem resposta em tratamento.json (acatado, divergente ou '
                          f'nao_aplicavel, com resposta e evidência): {p["texto"][:160]}')
            continue
        ass = str(r.get('assinatura') or '')[:12]
        if not ass:
            falhas.append(f'DEVOLUCAO_SEM_VINCULO: {rot}: a resposta não diz a assinatura da instrução que responde')
        elif ass != _assinatura(x):
            provada = False
            if (x['tipo'] == 'adr' and x['origem'] in (r.get('evidencia') or [])
                    and any(s and s[:12] == ass for s in historico.get(x['id'], [])) and r.get('prova_adr')):
                try:
                    provada = r['prova_adr'] == _prova_adr(tr, nn, x)
                except OSError:
                    pass
            if not provada:
                falhas.append(f'DEVOLUCAO_RESPOSTA_DESATUALIZADA: {rot}: assinatura {ass}, vigente {_assinatura(x)}; '
                              'necessário novo registro da resposta e das evidências')
        elif entregues and ass not in entregues:
            falhas.append(f'DEVOLUCAO_NAO_ENTREGUE: {rot}: a assinatura {ass} não consta do que foi entregue ao worker '
                          '(_instrucoes_entregues.json)')
        resp = str(r.get('resposta') or '').strip()
        existentes, circulares = _evidencias(tr, nn, r, x['origem'])
        termos = [t for t in (p['achado'], p['id']) if t]
        uteis = [e for e in existentes if _menciona(tr, nn, e, termos)]
        k = re.sub(r'\W+', ' ', resp.lower()).strip()
        if len(resp) < MIN_RESPOSTA or not RX_CONCRETO.search(resp):
            falhas.append(f'DEVOLUCAO_RESPOSTA_GENERICA: {rot}: a resposta tem de trazer o dado concreto (valor, registro, '
                          'dispositivo, arquivo) do que foi feito ou do porquê')
        elif len(norm.get(k, [])) >= 3:
            falhas.append(f'DEVOLUCAO_RESPOSTA_GENERICA: {rot}: a mesma resposta foi dada a {len(norm[k])} pontos '
                          f'({", ".join(norm[k][:4])}); responda a cada um')
        if circulares and not uteis:
            falhas.append(f'DEVOLUCAO_EVIDENCIA_CIRCULAR: {rot}: a evidência cita só a própria instrução ou o tratamento '
                          f'({", ".join(circulares)}); aponte o que prova (memória, papel, fonte)')
        elif r['estado'] in ('acatado', 'divergente') and not uteis:
            falhas.append(f'DEVOLUCAO_EVIDENCIA_INEXISTENTE: {rot}: nenhuma evidência existente que trate do ponto '
                          f'(arquivos citados: {", ".join(map(str, r.get("evidencia") or [])) or "nenhum"})')
        if r['estado'] == 'divergente' and len(resp) < MIN_FUNDAMENTO_DIVERGENTE:
            falhas.append(f'DEVOLUCAO_DIVERGENCIA_SEM_PROVA: {rot}: divergência exige fundamento técnico (o que a fonte mostra '
                          'e a regra aplicada)')
        if p['achado'] and p['achado'] not in ids_atuais and x['tipo'] != 'conflito':
            d = r.get('descarte') if isinstance(r.get('descarte'), dict) else {}
            ok_ev, _ = _evidencias(tr, nn, d, x['origem'])
            if len(str(d.get('motivo') or '').strip()) < MIN_RESPOSTA or not ok_ev:
                falhas.append(f'DEVOLUCAO_DESCARTE_SEM_JUSTIFICATIVA: {rot}: o achado não está mais registrado; o descarte '
                              'exige "descarte": {"motivo", "evidencia"} com o fundamento e a prova')
        if p.get('reprovado'):
            import revisao_tributaria as RT
            atual = RT.valor_atual(tr, nn, p['achado'])
            ant = p['reprovado']
            mantido = (atual is not None and atual['valor'] is not None and ant.get('valor') is not None
                       and abs(float(atual['valor']) - float(ant['valor'])) <= 0.01 and atual['classe'] == ant['classe'])
            if mantido and len(str(r.get('manutencao') or '').strip()) < MIN_FUNDAMENTO_DIVERGENTE:
                falhas.append(f'REPROVACAO_MANTIDA_SEM_JUSTIFICATIVA: {rot}: o valor e a classe são os mesmos do diagnóstico '
                              'reprovado; "manutencao" tem de dizer, com a fonte, por que se sustentam')
        if p.get('conflito') and r.get('prevalece') not in p['conflito']:
            falhas.append(f'DEVOLUCAO_CONFLITO_SEM_DECISAO: {rot}: diga em "prevalece" qual das instruções '
                          f'{", ".join(p["conflito"])} vale e por quê')
    return falhas


def _origem(tr, nn, arquivo):
    from arquivos_producao import fonte
    return fonte(tr.cli, arquivo, tr.saida(nn), tr.raiz, tr.raiz.parent.parent, tr.d)


def _existe(tr, nn, e: str) -> bool:
    e = e.split('#')[0].split(' § ')[0].strip()
    try:
        return _origem(tr, nn, e).is_file()
    except (OSError, ValueError):
        return False


def pendencias_fechamento(tr) -> list:
    """Pontos materiais sem tratamento em qualquer produtor abaixo de 90: a cadeia de fechamento não avança."""
    out = []
    for t in tr.tickets():
        if int(t.id) < 90:
            out += [f'ticket {t.id}: {m}' for m in conferir(tr, t.id)]
    return out
