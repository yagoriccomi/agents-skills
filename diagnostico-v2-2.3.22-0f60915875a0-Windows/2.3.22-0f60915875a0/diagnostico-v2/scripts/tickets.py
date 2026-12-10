# -*- coding: utf-8 -*-
"""Tracker de tickets do diagnóstico (diagnostico-v2): fronteira, status com aceite, cobertura e junção das saídas.

Uso:  python -I -X utf8 tickets.py <comando> "<pasta do cliente>" [args]

  iniciar               cria o tracker e os tickets fixos (01–07 e 80–97); recusa se já existir
  universo              o que o diagnóstico tem de cobrir, lido dos arquivos (consultas, indícios, famílias, teses)
  listar                todos os tickets com status
  fronteira             tickets prontos para pegar (todos os bloqueadores em done)
  status NN <estado>    ready-for-agent | claimed | aguardando-diego | done (done só com o aceite verde)
  aceite NN             confere o critério do ticket; código 0 = aceito
  juntar [--substituir] junta as saídas dos tickets nos insumos do motor e monta a especificação
  pendentes             tickets abaixo de 90 que não estão done (o fechar.py recusa enquanto houver)

O tracker segue o setup do Matt (tracker local markdown): <cliente>/2. Diagnóstico/_Análise das consultas/.scratch/diagnostico/
  issues/NN-<slug>.md   um ticket por arquivo; campos **Blocked by:**, **Status:**, **Tipo:**, **Frente:**, **Escopo:**
  saidas/NN/            a saída de cada ticket (resumo.md, julgamento.json, recortes.py, checklist.json, aprendizado.json)
  plano.md, decisoes.md, revisao.md, entrega.md, pedido-documentos.md

Só a sessão orquestradora muda status. Cada ticket escreve só na sua saída; quem junta é o ticket 90 (`juntar`).
"""
from __future__ import annotations

import argparse
import ast
import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REFERENCIAS = AQUI.parent / 'references'
sys.path.insert(0, str(AQUI))
from arquivos_producao import fonte as fonte_cliente
import contrato_tickets as C  # noqa: E402  (contratos entre tickets: proveniência, itens do validador, guarda)

ESTADOS = ('ready-for-agent', 'claimed', 'aguardando-diego', 'done')
ANALISE = Path('2. Diagnóstico') / '_Análise das consultas'
FRENTE_MIN, FRENTE_MAX = 10, 79
FECHAMENTO_MIN = 90

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrato_saida as CS  # noqa: E402  (2.3.10)

CHAVES_JULGAMENTO = {
    'escopo', 'perfil', 'limitacoes', 'materialidade', 'consultas', 'consultas_nao_analisadas', 'consultas_inventario',
    'frentes', 'familias', 'carteira', 'painel', 'arquivos_analise', 'indicios_descartados', 'indicios_pendentes',
    'triagens_por_linha', 'arquivos_triagem_por_linha', 'processos_judiciais', 'resultados_checklist',
    'consultas_esperadas', 'descoberta_consultas', 'parametros_uf'}
CHAVES_DICT = ('consultas', 'consultas_nao_analisadas', 'consultas_inventario', 'familias', 'carteira', 'painel',
               'indicios_descartados', 'indicios_pendentes', 'resultados_checklist', 'processos_judiciais', 'parametros_uf')
CHAVES_LISTA = ('frentes', 'limitacoes', 'arquivos_analise', 'triagens_por_linha', 'arquivos_triagem_por_linha',
                'consultas_esperadas')
# mesmo conjunto do montar_especificacao.ESTADOS_DECIDIDOS (o teste test_universo_segue_o_montador confere)
ESTADOS_DECIDIDOS = {'analisada', 'analisada_sem_apontamentos', 'parcial', 'nao_executada', 'inaplicavel', 'apoio'}
TESTAR_NO_ACEITE = True         # o aceite roda o recorte no motor (tickets.py testar); os testes unitários desligam
MATERIALIDADE = 3000.0          # regra do pool: achado até R$ 3.000 (sem Selic) é imaterial
# Fora de saidas/NN, o que um subagente de frente pode gravar (o despacho permite): melhorias, avaliação do ISS e a base.
ESCRITA_PERMITIDA = ('_Análise das consultas/melhorias.md', '_Análise das consultas/iss_avaliacao.json',
                     # produtos da junção (ticket 90, a sessão grava): não são escrita de subagente
                     '_Análise das consultas/julgamento.json', '_Análise das consultas/recortes.py',
                     '_Análise das consultas/checklist_conclusoes.json', '_Análise das consultas/aprendizado.json',
                     '_Análise das consultas/especificacao.json')
ESCRITA_IGNORADA = ('_Análise das consultas/.scratch/', '_Análise das consultas/_controle_fluxo/',
                    '_Análise das consultas/docs/adr/', '.scratch/', '_Análise das consultas/_base/', '_controle_fluxo/', 'docs/adr/')
SECOES_80 = ('Negócio', 'Operação × escrituração', 'Processos do acervo', 'Inteligência financeira', 'Hipóteses novas')
SECOES_PLANO = ('Problema', 'Solução', 'Hipóteses', 'Decisões', 'Pontos de prova', 'Fora de escopo')


class ErroTicket(Exception):
    pass


# ----------------------------------------------------------------------------------------------------------------- base

def _sem_acento(s: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()


def _ler_json(p: Path, padrao=None):
    if not p.is_file():
        return padrao
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except ValueError as erro:
        raise ErroTicket(f'{p.name}: JSON inválido ({erro})')


def _gravar(p: Path, txt: str):
    """Gravação atômica (temporário + replace). 2.3.16 (P1-12): o temporário é único por processo e thread (dois
    gravadores do mesmo arquivo não disputam o mesmo .parte), e o replace tenta de novo quando o Windows ou a rede
    recusa por compartilhamento (outro processo lendo o arquivo naquele instante)."""
    import threading as _th
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f'{p.name}.{os.getpid()}.{_th.get_ident()}.parte')
    tmp.write_text(txt, encoding='utf-8')
    espera = 0.05
    for tentativa in range(12):
        try:
            tmp.replace(p)
            return
        except PermissionError:
            if tentativa == 11:
                tmp.unlink(missing_ok=True)
                raise
            time.sleep(espera)
            espera = min(espera * 2, 1.0)


def _sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def _cita(txt: str, item: str) -> bool:
    return re.search(r'(?<![\w-])' + re.escape(item) + r'(?![\w-])', txt) is not None


@dataclass
class Ticket:
    id: str
    arquivo: Path
    titulo: str
    status: str
    tipo: str
    bloqueadores: list
    frente: str = ''
    escopo: dict = field(default_factory=dict)
    agente: str = ''
    desde: str = ''


def _campo(txt: str, nome: str) -> str:
    m = re.search(r'^\*\*' + re.escape(nome) + r':\*\*\s*(.*)$', txt, re.M)
    return m[1].strip() if m else ''


def _escopo(valor: str) -> dict:
    out = {'consultas': [], 'indicios': [], 'familias': [], 'teses': [], 'pontos': [], 'hipoteses': []}
    for parte in valor.split(';'):
        parte = parte.strip()
        if not parte:
            continue
        cab, _, resto = parte.partition(' ')
        chave = _sem_acento(cab)
        if chave not in out:
            raise ErroTicket(f'Escopo com categoria desconhecida: "{cab}" (use consultas, indícios, famílias, teses, pontos, hipóteses)')
        out[chave] += [x for x in re.split(r'[,\s]+', resto) if x]
    return out


def _bloqueadores(valor: str) -> list:
    valor = re.sub(r'\(.*?\)', '', valor)
    if not valor or _sem_acento(valor).startswith(('nenhum', 'none')):
        return []
    return [x for x in re.split(r'[,\s]+', valor) if x]


def ler_ticket(p: Path) -> Ticket:
    txt = p.read_text(encoding='utf-8')
    m = re.search(r'^#\s*(\d+)\s*[:·]\s*(.+)$', txt, re.M)
    if not m:
        raise ErroTicket(f'{p.name}: falta o título "# NN: título"')
    nn = m[1].zfill(2)
    if not p.name.startswith(nn + '-'):
        raise ErroTicket(f'{p.name}: número do arquivo diferente do título ({nn})')
    agente, _, desde = _campo(txt, 'Agente').partition(' · ')
    return Ticket(id=nn, arquivo=p, titulo=m[2].strip(), status=_campo(txt, 'Status') or 'ready-for-agent',
                  tipo=_sem_acento(_campo(txt, 'Tipo') or 'investigacao'), bloqueadores=_bloqueadores(_campo(txt, 'Blocked by')),
                  frente=_campo(txt, 'Frente'), escopo=_escopo(_campo(txt, 'Escopo')), agente=agente.strip(),
                  desde=desde.strip())


class Tracker:
    def __init__(self, cliente):
        self.cli = Path(cliente)
        self.d = self.cli / '2. Diagnóstico'
        self.an = self.cli / ANALISE
        self.base = self.an / '_base'
        from arquivos_producao import tracker
        self.raiz = tracker(self.d)
        self.issues = self.raiz / 'issues'
        self.saidas = self.raiz / 'saidas'

    def existe(self) -> bool:
        return self.issues.is_dir()

    def tickets(self) -> list:
        if not self.existe():
            return []
        ts = [ler_ticket(p) for p in sorted(self.issues.glob('*.md'))]
        vistos = {}
        for t in ts:
            if t.id in vistos:
                raise ErroTicket(f'dois tickets com o número {t.id}: {vistos[t.id].name} e {t.arquivo.name}')
            vistos[t.id] = t.arquivo
        return sorted(ts, key=lambda t: int(t.id))

    def ticket(self, nn: str) -> Ticket:
        nn = str(nn).zfill(2)
        for t in self.tickets():
            if t.id == nn:
                return t
        raise ErroTicket(f'ticket {nn} não existe')

    def frentes(self) -> list:
        return [t for t in self.tickets() if FRENTE_MIN <= int(t.id) <= FRENTE_MAX]

    def resolver(self, t: Ticket, ts: list | None = None) -> list:
        """Bloqueadores do ticket. `ts`: a mesma foto dos tickets do chamador (o token "frentes" relia a pasta; com
        frente criada durante a execução entre as duas leituras, o grafo levantava KeyError e derrubava o supervisor)."""
        ids = []
        for b in t.bloqueadores:
            if _sem_acento(b) == 'frentes':
                fr = [x for x in ts if FRENTE_MIN <= int(x.id) <= FRENTE_MAX] if ts is not None else self.frentes()
                ids += [f.id for f in fr if f.id != t.id]
            else:
                ids.append(b.zfill(2))
        return ids

    def validar_grafo(self):
        foto = self.tickets()
        ts = {t.id: t for t in foto}
        for t in ts.values():
            for b in self.resolver(t, foto):
                if b not in ts:
                    raise ErroTicket(f'ticket {t.id} bloqueado por {b}, que não existe')
        cor = {}

        def visita(i, pilha):
            cor[i] = 1
            for b in self.resolver(ts[i], foto):
                if cor.get(b) == 1:
                    raise ErroTicket('ciclo de bloqueio: ' + ' → '.join(pilha + [b]))
                if not cor.get(b):
                    visita(b, pilha + [b])
            cor[i] = 2
        for i in ts:
            if not cor.get(i):
                visita(i, [i])

    def reconferencia_pendente(self) -> dict:
        """2.3.16 (P1-06): tickets done marcados para reconferir ({ticket: [quem mudou]}), em reconferir.json."""
        return _ler_json(self.raiz / 'reconferir.json', {}) or {}

    def bloqueado_por(self, t: Ticket, foto: list | None = None) -> list:
        foto = foto if foto is not None else self.tickets()
        st = {x.id: x.status for x in foto}
        ts = {x.id: x for x in foto}
        memo = {}
        # done com reconferência pendente ainda não serve de insumo (o resultado pode mudar quando for reconferido)
        pend = set(self.reconferencia_pendente())

        def pronto(i, pilha=()):
            """done; na cadeia de entrega (90 em diante), também toda a cadeia acima dele done. 2.2.13 (440, rc1): a
            reconferência reabriu 94 e 98 mas não o 96; o 98 (Blocked by 96) rodou sobre o pacote velho antes do 94.
            Abaixo de 90 continua o bloqueio direto (investigações podem correr em paralelo com o plano)."""
            if i in memo:
                return memo[i]
            if i in pend:
                memo[i] = False
                return False
            if st.get(i) != 'done' or i in pilha or i not in ts or int(i) < FECHAMENTO_MIN:
                memo[i] = st.get(i) == 'done' and i in ts and i not in pilha
                return memo[i]
            memo[i] = all(pronto(b, pilha + (i,)) for b in self.resolver(ts[i], foto))
            return memo[i]
        return [b for b in self.resolver(t, foto) if not pronto(b)]

    def fronteira(self) -> list:
        self.validar_grafo()
        foto = self.tickets()
        return [t for t in foto if t.status == 'ready-for-agent' and not self.bloqueado_por(t, foto)]

    def gravar_status(self, nn: str, estado: str, agente: str = ''):
        t = self.ticket(nn)
        txt = t.arquivo.read_text(encoding='utf-8')
        if re.search(r'^\*\*Status:\*\*', txt, re.M):
            txt = re.sub(r'^\*\*Status:\*\*.*$', f'**Status:** {estado}', txt, count=1, flags=re.M)
        else:
            txt = txt.replace('\n\n', f'\n\n**Status:** {estado}\n', 1)
        if agente:
            linha = f"**Agente:** {agente} · {datetime.now().isoformat(timespec='seconds')}"
            if re.search(r'^\*\*Agente:\*\*', txt, re.M):
                txt = re.sub(r'^\*\*Agente:\*\*.*$', linha, txt, count=1, flags=re.M)
            else:
                txt = re.sub(r'^(\*\*Status:\*\*.*)$', r'\1\n' + linha.replace('\\', '\\\\'), txt, count=1, flags=re.M)
        _gravar(t.arquivo, txt)

    def dependentes(self, nn: str) -> list:
        """Tickets que dependem de NN, direta ou indiretamente (pelo grafo de Blocked by, inclusive o token frentes)."""
        ts = self.tickets()
        achados, fila = [], [str(nn).zfill(2)]
        while fila:
            atual = fila.pop(0)
            for t in ts:
                if t.id not in achados and atual in self.resolver(t):
                    achados.append(t.id)
                    fila.append(t.id)
        return sorted(achados, key=int)

    def saida(self, nn: str) -> Path:
        return self.saidas / str(nn).zfill(2)


# ------------------------------------------------------------------------------------------------------------- universo

def indicios_por_rotina(tr: 'Tracker') -> dict:
    """{rotina: [ids]} dos papéis com_indicio (o mesmo `indicios[].id` que validar_especificacao.controles_indicios cobra)."""
    out = {}
    for p in sorted((tr.base / 'papeis').glob('*.json')):
        papel = _ler_json(p, {}) or {}
        if papel.get('estado') == 'com_indicio':
            out[papel.get('rotina') or p.stem] = [i['id'] for i in papel.get('indicios') or []
                                                  if isinstance(i, dict) and i.get('id')]
    return out


def universo(cliente) -> dict:
    """O que o diagnóstico tem de cobrir, lido dos arquivos e nunca da memória do agente."""
    tr = Tracker(cliente)
    proposta = (_ler_json(tr.base / 'consultas_inventario.proposta.json', {}) or {}).get('consultas', {})
    consultas = []
    for codigo, item in sorted(proposta.items()):
        sug = (item or {}).get('estado_sugerido') or {}
        # mesmo teste do montar_especificacao.montar: só é automática a proposta com estado decidido e sem ação do analista
        automatica = sug.get('estado') in ESTADOS_DECIDIDOS and not str(sug.get('acao', '')).startswith('analista declara')
        if not automatica:
            consultas.append(codigo)
    indicios = [i for ids in indicios_por_rotina(tr).values() for i in ids]
    fam = (_ler_json(REFERENCIAS / 'familias_oportunidades.json', {}) or {}).get('familias') or []
    teses = (_ler_json(REFERENCIAS / 'teses_obrigatorias.json', {}) or {}).get('pontos') or {}
    pontos = [p for p in _pontos_abertos(tr) if p not in teses]
    return {'consultas': consultas, 'indicios': sorted(set(indicios)),
            'familias': sorted(f['id'] for f in fam), 'teses': sorted(teses), 'pontos': sorted(set(pontos))}


def _pontos_abertos_real(tr: 'Tracker') -> list:
    """Pontos do roteiro do checklist que exigem conclusão do analista nesta pasta: os que a rotina determinística ou o
    inventário (consulta vazia, ausente) NÃO fecham sozinhos. Usa as próprias funções do motor (recibos_checklist) sobre
    uma especificação provisória, sem ler conclusões — o universo não encolhe conforme o trabalho anda. Teste real da 414:
    sem isto, 116 pontos só apareceram no 1º fechamento."""
    prep = tr.base / 'preparacao.json'
    if not prep.is_file():              # antes do preparar (ticket 02) não há universo de pontos a calcular
        return []
    import os
    pasta = tr.raiz / '_universo'
    arq_cache = pasta / 'pontos.json'
    chave = [_sha(prep), _sha(tr.base / 'consultas_inventario.proposta.json')]
    guardado = _ler_json(arq_cache, {}) or {}
    if guardado.get('chave') == chave:      # mesma preparação, mesmo universo: não recalcula a cada aceite
        return guardado.get('pontos') or []
    sys.path.insert(0, str(AQUI))
    import montar_especificacao as M
    import recibos_checklist as RC
    pasta.mkdir(parents=True, exist_ok=True)
    spec, _ = M.montar(tr.cli, {})
    spec['raiz_cliente'] = Path(os.path.relpath(tr.cli, pasta)).as_posix()
    spec['saida'] = (pasta / 'saida').relative_to(tr.cli).as_posix()
    arq = pasta / 'especificacao.json'
    _gravar(arq, json.dumps(spec, ensure_ascii=False, indent=1))
    try:
        spec_, raiz, saida, an, d, base = RC.pastas(arq)
        cache = RC.Cache(base, raiz)
        inv = RC.inventario(d, raiz, cache, (spec_.get('descoberta_consultas') or {}).get('subpastas', []))
        controles = RC.roteiro(spec_, AQUI.parent / 'references')
        por_ponto = {}
        for papel in RC.ler_papeis(base).values():
            for k in papel.get('pontos_checklist') or []:
                por_ponto.setdefault(k, []).append(papel)
        abertos = []
        for chave, (origens, _crit) in controles.items():
            pp = por_ponto.get(chave, [])
            r, _motivo = RC.das_rotinas(pp, raiz, base, cache, saida) if pp else RC.do_inventario(origens, inv, raiz, base, cache)
            if not r:
                abertos.append(chave)
    except Exception as erro:          # universo incompleto é pior que nenhum: o plano não pode seguir sem ele
        raise ErroTicket(f'universo dos pontos do checklist não calculado: {type(erro).__name__}: {erro}')
    _gravar(arq_cache, json.dumps({'chave': chave, 'pontos': sorted(abertos)}, ensure_ascii=False, indent=1))
    return sorted(abertos)


_pontos_abertos = _pontos_abertos_real


def distribuir_pontos(cliente) -> dict:
    """Sugestão para o ticket 07: cada ponto aberto do universo vai à frente dona da consulta do prefixo (010_F100 → a
    frente com 010 no escopo). Ponto sem dono aparece em `sem_dono` (cria frente ou entra numa existente pelo assunto).
    Só sugere: quem grava o Escopo é o plano."""
    tr = Tracker(cliente)
    u = universo(cliente)
    dono = {c: t.id for t in tr.frentes() for c in t.escopo['consultas']}
    ja = {p: t.id for t in tr.frentes() for p in t.escopo.get('pontos', []) + t.escopo['teses']}
    out = {'por_frente': {}, 'sem_dono': [], 'ja_no_escopo': sorted(ja)}
    for p in u['pontos'] + u['teses']:
        if p in ja:
            continue
        nn = dono.get(p.split('_', 1)[0])
        if nn:
            out['por_frente'].setdefault(nn, []).append(p)
        else:
            out['sem_dono'].append(p)
    return out


# ------------------------------------------------------------------------------------------------------ tickets fixos

FIXOS = [
    ('01', 'setup', 'Setup do tracker', 'Nenhum', 'orquestração',
     'O tracker do diagnóstico configurado pelo setup do Matt na pasta do cliente e as decisões de alcance e modelo registradas.',
     ['Setup do Matt rodado: tracker local markdown, domain docs single-context, bloco "Agent skills" no CLAUDE.md do cliente, sem rótulos de triagem',
      'decisoes.md com o alcance da rodada, o modelo dos subagentes e se o Diego delegou as confirmações']),
    ('02', 'preparar', 'Preparar a base', '01', 'máquina',
     'O F1 do BAT completo (sem consulta bruta), a base única do cliente, as rotinas determinísticas e a Central rodadas uma vez, com cache.',
     ['F1 do BAT conferido: nenhuma consulta bruta, ou cada uma registrada como limitação com o motivo',
      'Relatório da preparação sem erro, ou cada erro com a causa registrada como limitação na saída do ticket']),
    ('03', 'inventario', 'Inventário e Central', '02', 'máquina',
     'Inventário conferido: SPEDs por período, documentos do e-CAC, consultas presentes, vazias, ausentes e brutas; papéis 098/100/101 da Central.',
     ['inventario.md conferido', 'papéis 098, 100 e 101 presentes, ou a falta registrada como limitação com o motivo']),
    ('04', 'contexto', 'Contexto da atividade', '03', 'investigação',
     'O vocabulário do negócio do cliente no glossário e o perfil da empresa no julgamento.',
     ['GLOSSARY.md do cliente com os termos do negócio',
      'contexto.md com CNAE, tomadores, modelo da receita, principais custos e cenários setoriais aplicados e não aplicados',
      'estabelecimentos e atividade confirmados no SPED (0000/0140 da EFD ICMS-IPI e da EFD-Contribuições), não só no cadastro',
      'perfil gravado no julgamento da saída']),
    ('05', 'portoes', 'Portões', '03', 'investigação',
     'Regime por trimestre cruzando as quatro fontes, forma de tributação, corte de 5 anos e Situação Fiscal, cada decisão numa ADR.',
     ['uma ADR de regime (0110/003, ECF, M200/M600 e códigos da DCTF por trimestre), divergência registrada como achado',
      'ADRs de forma de tributação, corte de 5 anos e Situação Fiscal', 'escopo gravado no julgamento da saída']),
    ('06', 'plano', 'Plano do diagnóstico', '04, 05', 'orquestração',
     'O plano (to-spec): toda consulta, família, indício de rotina, tese obrigatória e ponto do checklist (tickets.py universo) vira hipótese numerada ou fica fora de escopo com fundamento.',
     ['plano.md com as seções Problema, Solução, Hipóteses, Decisões, Pontos de prova e Fora de escopo',
      'todo item do universo citado no plano', 'item fora de escopo com destino gravado na saída deste ticket']),
    ('07', 'tickets', 'Tickets das frentes', '06', 'orquestração',
     'Os tickets de frente (to-tickets), numerados de 10 a 79, cada um com Frente, Escopo e as hipóteses que prova.',
     ['toda hipótese do plano citada no escopo de algum ticket', 'todo item do universo no escopo de um ticket ou com destino do plano',
      'consulta, família, tese e ponto do checklist com um dono só',
      'bloqueios sem ciclo e sem ticket inexistente']),
    ('80', 'investigacao-aberta', 'Investigação aberta', '07, frentes', 'investigação',
     'Camada 3: a operação real confrontada com a escrituração; hipótese nova vira ticket de frente novo ou é descartada com motivo.',
     ['resumo com as seções Negócio, Operação × escrituração, Processos do acervo, Inteligência financeira e Hipóteses novas',
      'hipótese nova com ticket criado ou descarte fundamentado']),
    ('81', 'estrategia', 'Estratégia por tributo', '80, frentes', 'investigação',
     'A estratégia consolidada por tributo: composição sem dupla contagem, recursos, alocações e pendências.',
     ['estratégia por tributo gravada no painel do julgamento da saída']),
    ('90', 'registrar', 'Registrar', '81', 'máquina',
     'As saídas de todos os tickets juntas nos insumos do motor e a especificação montada.',
     ['junção sem conflito entre tickets', 'validação prévia do contrato sem erro']),
    ('91', 'fechar', 'Fechar, primeira execução do motor', '90', 'máquina',
     'A primeira versão gerada pelo motor, com cobertura completa.',
     ['fechamento com código 0 e motor executado']),
    ('92', 'revisao', 'Revisão independente', '91', 'orquestração',
     'Dois revisores que não investigaram, em paralelo: eixo Regras e eixo Plano, relatórios lado a lado.',
     ['revisao.md com as seções Regras, Plano e Assertividade; cada achado como "RV-<R|P|A><n> [Alto|Médio|Baixo]" (letra do eixo)']),
    ('93', 'correcao', 'Correção única', '92', 'investigação',
     'Todos os achados Alto e Médio da revisão corrigidos numa rodada só, nas saídas dos tickets afetados.',
     ['cada RV Alto ou Médio citado no resumo como resolvido ou "não procede:" com o motivo',
      'aceite de todos os tickets de 04 a 81 verde de novo']),
    ('94', 'fechar-final', 'Fechar final', '93', 'máquina',
     'A versão final: segunda execução do motor, Central de novo para a monetização.',
     ['fechamento com código 0, motor executado depois da revisão']),
    ('95', 'pedido-documentos', 'Pedido de documentos', '94', 'investigação',
     'As pendências externas num pedido de documentos ao cliente (to-questionnaire).',
     ['pedido-documentos.md com cada documento pendente, a parcela e o valor que ele destrava, ou "sem pendência externa"']),
    ('96', 'conferencia', 'Conferência e PF', '94', 'orquestração',
     'Um agente que não investigou confere cada número da entrega contra a prova; o PF é aberto.',
     ['entrega.md com "Conferido por:"', 'lançador do PF gravado e caminho informado ao Diego']),
    ('97', 'retro', 'Retro', '95, 96', 'orquestração',
     'O que falhou nesta rodada vira check automático proposto ou item de melhoria da skill.',
     ['melhorias.md com a seção "## Retro"']),
]


ENTRADAS = {
    '01': 'pasta do cliente; skill setup-matt-pocock-skills',
    '02': 'consultas do MA e SPEDs da pasta do cliente; BAT (F1) e _controle_fluxo/manifesto_bat.json (2.3.5)',
    '03': 'saída do 02 (_base)',
    '04': '_base (SPED, papéis), consultas, inventario.md',
    '05': '_base, consultas 003/071, ECF, DCTF, Situação Fiscal',
    '06': 'tickets.py universo; saídas do 04 e do 05; ADRs; inventario.md',
    '07': 'plano.md; tickets.py universo; tickets.py distribuir',
    '80': 'acervo do cliente; saídas das frentes',
    '81': 'saídas das frentes e do 80; papéis de capacidade',
    '90': 'saídas de todos os tickets abaixo de 90',
    '91': 'especificacao.json da junção',
    '92': 'pacote do motor do 91; acervo; sem os resumos das frentes antes da própria leitura',
    '93': 'revisao.md; saídas dos tickets apontados',
    '94': 'junção refeita depois do 93',
    '95': 'pendências externas das saídas e do pacote final',
    '96': 'pacote final do motor; provas',
    '97': 'eventos.jsonl, aceites reprovados, melhorias.md',
    '98': 'decisões do PF',
}
SAIDAS_FIXAS = {
    '01': 'decisoes.md; CLAUDE.md e docs do cliente', '02': '_base; _base/f1.json; _base/bat_leitura.json; _base/papeis/bat_manifesto.json', '03': 'inventario.md',
    '04': 'GLOSSARY.md; contexto.md; saidas/04', '05': 'docs/adr; saidas/05', '06': 'plano.md; saidas/06',
    '07': 'issues/10..79', '90': 'julgamento.json, recortes.py, checklist_conclusoes.json, especificacao.json',
    '91': 'pacote do motor (Execucoes PF)', '92': 'revisao.md', '94': 'pacote final do motor', '95': 'pedido-documentos.md',
    '96': 'entrega.md; abrir_pf.cmd', '97': 'melhorias.md (## Retro)', '98': 'Sumário, evidências e e-mail; saidas/98',
}


def _texto_ticket(nn, titulo, bloq, tipo, entrega, criterios, frente='', escopo=''):
    linhas = [f'# {nn}: {titulo}', '', f'**O que entrega:** {entrega}', f'**Blocked by:** {bloq}',
              '**Status:** ready-for-agent', f'**Tipo:** {tipo}']
    if frente:
        linhas.append(f'**Frente:** {frente}')
    if escopo:
        linhas.append(f'**Escopo:** {escopo}')
    if nn in ENTRADAS:
        linhas.append(f'**Entradas:** {ENTRADAS[nn]}')
    linhas.append(f'**Saída:** {SAIDAS_FIXAS.get(nn, "saidas/" + nn)}')
    linhas.append('**Retomada:** tickets.py retomar passa a saída pelo aceite: verde fecha; reprovado volta à fronteira')
    return '\n'.join(linhas + [''] + [f'- [ ] {c}' for c in criterios]) + '\n'


def iniciar(cliente):
    tr = Tracker(cliente)
    if tr.existe() and any(tr.issues.glob('*.md')):
        raise ErroTicket(f'tracker já existe em {tr.issues}; para retomar, use fronteira')
    tr.issues.mkdir(parents=True, exist_ok=True)
    tr.saidas.mkdir(parents=True, exist_ok=True)
    for nn, slug, titulo, bloq, tipo, entrega, criterios in FIXOS:
        _gravar(tr.issues / f'{nn}-{slug}.md', _texto_ticket(nn, titulo, bloq, tipo, entrega, criterios))
    return tr


def criar_apresentacao(cliente):
    tr = Tracker(cliente)
    _gravar(tr.issues / '98-apresentacao.md', _texto_ticket(
        '98', 'Sumário, evidências e e-mail', '96', 'máquina',
        'Sumário, evidências e e-mail gerados pelo motor a partir das decisões do PF (só sob pedido do Diego).',
        ['saída da conferência da entrega gravada, com saida=0',
         f'e-mail cita cada prazo de prescrição da carteira que vence em até {PRAZO_PROXIMO_DIAS} dias, com os itens']))


# ---------------------------------------------------------------------------------------------------------------- aceite

@dataclass
class Resultado:
    falhas: list = field(default_factory=list)

    @property
    def ok(self):
        return not self.falhas


def _checar_iss(tr: Tracker):
    """A frente do ISS só fecha com a avaliação por competência aprovada pelo validar_iss.py do motor."""
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AQUI / 'validar_iss.py'), str(tr.cli)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace',
                       stdin=subprocess.DEVNULL)
    if r.returncode == 0:
        return []
    return [f'frente iss_base: validar_iss.py reprovou (código {r.returncode}): {(r.stdout + r.stderr).strip()[-500:]}']


FRENTES_EXTRA = {'iss_base': _checar_iss}


def _checar_recortes(nn: str, fonte: str, julg: dict, raiz: Path | None = None) -> list:
    falhas = []
    try:
        arvore = ast.parse(fonte)
    except SyntaxError as erro:
        return [f'recortes.py não compila: {erro}']
    funcao, prefixo = f'levantar_t{nn}', f'_t{nn}_'
    achou = False
    for no in arvore.body:
        if isinstance(no, ast.ImportFrom) and no.module == '__future__':
            falhas.append('recortes.py: "from __future__" não pode (o fragmento é juntado no meio de um módulo único)')
            continue
        if isinstance(no, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant) and isinstance(no.value.value, str):
            continue
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if no.name == funcao:
                achou = True
            elif not no.name.startswith(prefixo):
                falhas.append(f'recortes.py: "{no.name}" no nível do módulo precisa do prefixo {prefixo} (ou ser {funcao})')
            continue
        if isinstance(no, (ast.Assign, ast.AnnAssign)):
            alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
            for a in alvos:
                for n in ast.walk(a):
                    if isinstance(n, ast.Name) and not n.id.startswith(prefixo):
                        falhas.append(f'recortes.py: variável "{n.id}" no nível do módulo precisa do prefixo {prefixo}')
            continue
        falhas.append(f'recortes.py: código solto no nível do módulo (linha {no.lineno}); só imports, {funcao} e nomes {prefixo}*')
    if not achou:
        falhas.append(f'recortes.py: falta a função {funcao}(ctx)')
    carteira = julg.get('carteira') or {}
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == 'registrar':
            if any(k.arg is None for k in no.keywords):
                continue                      # chamada com **kw: a validação prévia do motor confere
            kw = {k.arg: k.value for k in no.keywords if k.arg}
            rid = kw['id'].value if isinstance(kw.get('id'), ast.Constant) else '?'
            if 'bloco_m' not in kw:
                falhas.append(f'achado {rid}: registrar sem bloco_m (o bloco M tem de ser confrontado antes de propor)')
            elif raiz is not None and isinstance(kw['bloco_m'], ast.Dict):
                for k, v in zip(kw['bloco_m'].keys, kw['bloco_m'].values):
                    if isinstance(k, ast.Constant) and k.value == 'fonte' and isinstance(v, ast.Constant):
                        try:
                            existe = fonte_cliente(raiz, v.value).is_file()
                        except (OSError, ValueError):
                            existe = False
                        if not existe:
                            falhas.append(f'achado {rid}: bloco_m.fonte tem de ser um arquivo do cliente (o motor faz o hash): '
                                          f'use "2. Diagnóstico/_Análise das consultas/_base/saidas/ajustes_bloco_m.txt" '
                                          'e ponha a explicação em bloco_m.nota')
            ap = kw.get('apresentacao')
            # impedido fica fora dos totais e a tese obrigatória exige registrá-lo "mesmo imaterial" (449, ticket 12, 10/12/2026)
            impedido = isinstance(ap, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == 'impedimento'
                                                        for k in ap.keys)
            if isinstance(ap, ast.Dict) and not impedido:
                for k, v in zip(ap.keys, ap.values):
                    if isinstance(k, ast.Constant) and k.value == 'faixa':
                        try:
                            faixa = [float(x) for x in ast.literal_eval(v)]
                        except (ValueError, TypeError, SyntaxError):
                            faixa = []
                        if faixa and max(faixa) <= MATERIALIDADE:
                            falhas.append(f'achado {rid}: valor até R$ {MATERIALIDADE:,.0f} é imaterial pela regra do pool: '
                                          'encerre como frente imaterial, sem linha (ou registre a decisão do Diego numa ADR)')
            tipo = kw['tipo'].value if isinstance(kw.get('tipo'), ast.Constant) else None
            if tipo == 'Oportunidade' and rid != '?' and not (carteira.get(rid) or {}).get('perspectiva'):
                falhas.append(f'achado {rid}: oportunidade sem carteira.{rid}.perspectiva (triagem de monetização antes de aprofundar)')
    return falhas


def _checar_saida(tr: Tracker, t: Ticket, exigir=True) -> list:
    s = tr.saida(t.id)
    if not s.is_dir():
        return [f'saída do ticket ausente ({s.name}/)'] if exigir else []
    falhas = []
    resumo = s / 'resumo.md'
    if not resumo.is_file() or not resumo.read_text(encoding='utf-8').strip():
        falhas.append('resumo.md ausente ou vazio na saída')
    try:
        julg = _ler_json(s / 'julgamento.json', {})
    except ErroTicket as erro:
        return falhas + [str(erro)]
    if not isinstance(julg, dict):
        return falhas + ['julgamento.json não é um objeto']
    for k in sorted(set(julg) - CHAVES_JULGAMENTO):
        falhas.append(f'julgamento.json: chave "{k}" não é do analista (o montador completa)')
    ck = _ler_json(s / 'checklist.json', {}) or {}
    if set(ck) - {'pontos', 'trilhas', 'transferencias'}:
        falhas.append('checklist.json: só "pontos", "trilhas" e "transferencias"')
    ap = _ler_json(s / 'aprendizado.json', {}) or {}
    if ap and not isinstance(ap.get('itens'), list):
        falhas.append('aprendizado.json: precisa de "itens" (lista)')
    rec = s / 'recortes.py'
    if rec.is_file():
        falhas += _checar_recortes(t.id, rec.read_text(encoding='utf-8'), julg, tr.cli)
        if TESTAR_NO_ACEITE and not falhas:
            try:
                codigo, saida, _ = testar(tr.cli, t.id)
            except (ErroTicket, OSError, ValueError) as erro:
                codigo, saida = 1, str(erro)
            if codigo != 0:
                falhas.append(f'o recorte não roda no motor (tickets.py testar {t.id}, código {codigo}): {saida[-400:]}')
    return falhas


def _chamadas_registrar(fonte: str) -> list:
    """[(texto da chamada, consulta)] de cada ctx.registrar: o validador procura o indício no texto do achado."""
    try:
        arvore = ast.parse(fonte)
    except SyntaxError:
        return []
    out = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == 'registrar':
            kw = {k.arg: k.value for k in no.keywords if k.arg}
            cons = kw['consulta'].value if isinstance(kw.get('consulta'), ast.Constant) else ''
            out.append((ast.get_source_segment(fonte, no) or '', cons))
    return out


def _ids_registrados(rec: str, julg: dict) -> set:
    ids = set((julg.get('carteira') or {}))
    ids |= {f.get('achado_id') for f in julg.get('frentes') or [] if isinstance(f, dict) and f.get('achado_id')}
    try:
        arvore = ast.parse(rec) if rec else None
    except SyntaxError:
        arvore = None
    for no in ast.walk(arvore) if arvore else []:
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == 'registrar':
            for k in no.keywords:
                if k.arg == 'id' and isinstance(k.value, ast.Constant):
                    ids.add(k.value.value)
    return ids


def _checar_destinos(t: Ticket, resumo: str, rec: str, julg: dict) -> list:
    """Cada hipótese do escopo tem, no resumo, uma linha "Destino:" (na própria linha da hipótese ou nas 3 seguintes)
    com o id de um achado registrado, ou "descartada"/"pendente"/"sem achado"/"inaplicável" com o motivo. Prosa sem
    destino some na junção (teste real da 414, ticket 11)."""
    falhas, linhas = [], resumo.splitlines()
    conhecidos = _ids_registrados(rec, julg)
    for h in t.escopo['hipoteses']:
        trechos = []
        for i, ln in enumerate(linhas):
            if _cita(ln, h):
                trechos += [x for x in linhas[i:i + 4] if 'Destino:' in x]
        if not trechos:
            falhas.append(f'hipótese {h} sem "Destino:" no resumo.md (id do achado registrado, ou descartada/pendente com o motivo)')
            continue
        destino = ' '.join(x.split('Destino:', 1)[1] for x in trechos)
        valores = [float(v.replace('.', '').replace(',', '.')) for v in re.findall(r'R\$\s*([\d.]+,\d{2})', destino)]
        if re.search(r'pendente', _sem_acento(destino)) and any(v > MATERIALIDADE for v in valores) \
                and not (set(re.findall(r'\b[A-Za-z][A-Za-z0-9_]{1,23}\b', destino)) & conhecidos):
            falhas.append(f'hipótese {h}: destino "pendente" com valor calculado — registre o achado estimado (com o '
                          'documento faltante em apresentacao.documentos) em vez de deixar o valor só no texto')
            continue
        if re.search(r'descartad|pendente|sem achado|inaplic', _sem_acento(destino)):
            continue
        citados = set(re.findall(r'\b[A-Za-z][A-Za-z0-9_]{1,23}\b', destino))
        if not citados & conhecidos:
            candidatos = sorted(x for x in citados if re.search(r'\d|_', x)) or sorted(citados)
            falhas.append(f'hipótese {h}: o destino cita {", ".join(candidatos[:5])}, que não está registrado '
                          '(recortes.py, carteira ou frentes da saída)')
    return falhas


# Arquivos (prefixos relativos a 2. Diagnóstico/) que são saída fixa de um ticket fora de saidas/NN.
SAIDAS_FIXAS_ARQUIVOS = {
    '03': ('_Análise das consultas/inventario.md',),
    '04': ('GLOSSARY.md', '_Análise das consultas/GLOSSARY.md', '_Análise das consultas/contexto.md'),
    '91': ('_Análise das consultas/Execucoes PF/', '_Análise das consultas/abrir_pf.cmd', 'carteira.json', '_Análise das consultas/carteira.json'),
    '94': ('_Análise das consultas/Execucoes PF/', '_Análise das consultas/abrir_pf.cmd', 'carteira.json', '_Análise das consultas/carteira.json'),
    '96': ('_Análise das consultas/abrir_pf.cmd',),
    '98': ('E-mail Diagnóstico', '_Análise das consultas/Execucoes PF/', 'BAK/'),
}


def _eventos_desde(tr: Tracker, desde: str) -> list:
    p = tr.raiz / 'eventos.jsonl'
    if not (desde and p.is_file()):
        return []
    out = []
    for ln in p.read_text(encoding='utf-8').splitlines():
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if str(e.get('ts', '')) >= desde:
            out.append(e)
    return out


def _checar_escrita_fora(tr: Tracker, t: Ticket) -> list:
    """Arquivo da pasta 2. Diagnóstico alterado depois que o ticket foi pego, fora de saidas/ e do permitido. Só vale
    enquanto o ticket está claimed (a janela do subagente): depois de fechado, quem grava é a junção ou o fechamento."""
    if not t.desde or t.status != 'claimed':
        return []
    try:
        desde = datetime.fromisoformat(t.desde).timestamp()
    except ValueError:
        return []
    # Arquivo que é saída fixa de outro ticket que trabalhou na mesma janela não é escrita deste (com o supervisor, 04 e
    # 13 rodaram juntos e o GLOSSARY.md/contexto.md do 04 reprovou o 13 três vezes; equivalência de 25/11/2026).
    ativos = {e.get('ticket') for e in _eventos_desde(tr, t.desde) if e.get('ticket') != t.id}
    alheios = tuple(pref for nn, prefs in SAIDAS_FIXAS_ARQUIVOS.items() if nn in ativos for pref in prefs)
    fora = []
    for p in tr.d.rglob('*'):
        if not p.is_file():
            continue
        rel = p.relative_to(tr.d).as_posix()
        if rel.startswith(ESCRITA_IGNORADA) or rel in ESCRITA_PERMITIDA or (alheios and rel.startswith(alheios)):
            continue
        try:
            if p.stat().st_mtime >= desde:
                fora.append(rel)
        except OSError:
            continue
    if not fora:
        return []
    return [f'arquivo gravado fora da saída do ticket depois de pegá-lo: {", ".join(sorted(fora)[:5])}'
            + (f' (+{len(fora) - 5})' if len(fora) > 5 else '') + ' — mova para saidas/NN/papeis ou apague']


def _abas(p: Path) -> list:
    import zipfile
    try:
        with zipfile.ZipFile(p) as z:
            return re.findall(r'<sheet\b[^>]*\bname="([^"]+)"', z.read('xl/workbook.xml').decode('utf-8', 'replace'))
    except (OSError, KeyError, zipfile.BadZipFile):
        return []


def _arquivo_fonte(tr: Tracker, f: dict):
    """Mesmo critério do motor (recibos_checklist.resolver): relativo à raiz do cliente ou à pasta de análise."""
    p = fonte_cliente(tr.cli, (f or {}).get('arquivo', ''), tr.an, sha256=(f or {}).get('sha256'))
    return p if p.is_file() else None


DICA_EVIDENCIA = ('toda fonte e todo universo: arquivo existente (relativo à raiz do cliente ou a "_Análise das '
                  'consultas") com localizador (aba exata da planilha; registro ou tabela do parquet/csv), sem a mesma '
                  'fonte repetida no universo; nunca .md, papel 104/105 ou pacote do motor')


_CONTAGENS_EVIDENCIA = {}


def _checar_fontes_checklist(tr: Tracker, ck: dict) -> list:
    """Evidência de cada ponto concluído pela MESMA função do fechamento (recibos_checklist.da_conclusao: arquivo,
    localizador, regra de evidência, universo contável, inaplicável com fato e fundamento, pendente com documento), na
    saída do ticket que a produziu. D11 (440, 2.2.9): o aceite tinha resolvedor próprio, que só exigia localizador de
    planilha; 58 pontos passaram nas frentes e voltaram do 91 com "fonte inexistente ou sem localizador". O cache de
    hash e contagem não é gravado (o aceite não escreve na _base)."""
    sys.path.insert(0, str(AQUI))
    try:
        import recibos_checklist as rc
    except ImportError:
        return []
    pontos = {k: v for k, v in (ck or {}).items() if isinstance(v, dict) and v.get('estado')}
    if not pontos:
        return []
    cache = rc.Cache(tr.base, tr.cli)
    # contagem por (arquivo, sha256 de agora, aba): reaproveita no processo só o conteúdo idêntico (a mesma chave do
    # cache do motor); o sha é recalculado a cada aceite, então arquivo alterado é recontado
    cache.contagem.update(_CONTAGENS_EVIDENCIA)
    por_ponto = {}
    for papel in rc.ler_papeis(tr.base).values():
        for k in papel.get('pontos_checklist') or []:
            por_ponto.setdefault(k, []).append(papel)
    falhas = []
    for pid, c in sorted(pontos.items()):
        try:
            r, motivo = rc.da_conclusao(pid, c, tr.cli, tr.an, tr.an / 'Execucoes PF', tr.base, cache,
                                        por_ponto.get(pid, []))
        except Exception as erro:          # o fechamento também pararia: mostra a causa na frente
            r, motivo = None, f'conclusão que o motor não consegue ler ({type(erro).__name__}: {erro})'
        if not r:
            # explicação (não é regra): localizador de planilha que não é aba, a causa mais comum de universo ilegível
            abas = []
            for f in (c.get('fontes') or []) + (c.get('universo') or []):
                arq = _arquivo_fonte(tr, f)
                if arq is not None and arq.suffix.lower() in ('.xlsx', '.xlsm') and                         str(f.get('localizador', '')) not in _abas(arq):
                    abas.append(f'o localizador "{str(f.get("localizador", ""))[:40]}" não é aba de {arq.name} (use o '
                                'nome exato da aba; tickets.py normalizar)')
            falhas.append(f'ponto {pid}: o fechamento recusa esta conclusão ({motivo})'
                          + (f'; {"; ".join(abas)}' if abas else '') + f' — {DICA_EVIDENCIA}')
    _CONTAGENS_EVIDENCIA.update(cache.contagem)
    # D19 (460, 2.2.12): a contagem vai para o cache do próprio motor (_base/cache_universo.json, por conteúdo): o
    # aceite seguinte e o fechamento não recontam a mesma aba (na 460, 4 min no aceite da 14 e 10 min no 91)
    try:
        cache.salvar()
    except OSError:
        pass
    return falhas


_CRITERIOS = None


def _criterio_do_ponto(pid: str) -> str:
    """Critério do roteiro do motor (checklist_pontos.txt) que o recibo do ponto carrega em `criterio`."""
    global _CRITERIOS
    if _CRITERIOS is None:
        sys.path.insert(0, str(AQUI))
        try:
            import checklist_execucao as ce
            _CRITERIOS = {k: v[1] for k, v in ce.roteiro(REFERENCIAS / 'checklist_pontos.txt').items()}
        except Exception:
            _CRITERIOS = {}
    return str(_CRITERIOS.get(pid) or '')


def _oportunidades_registradas(tr: Tracker) -> set:
    """Ids da carteira de todas as saídas (a carteira só tem Oportunidade): o motor só aceita a citação de um id que
    exista como Oportunidade registrada."""
    ids = set()
    if tr.saidas.is_dir():
        for j in tr.saidas.glob('*/julgamento.json'):
            ids |= set((CS.julgamento_alheio(j.parent).get('carteira') or {}).keys())
    return ids


def _checar_teses_juridicas(tr: Tracker, t: Ticket, ck: dict, rec: str) -> list:
    """Paridade exata com o motor (validar_especificacao.controles_amplitude sobre spec.resultados_checklist): o texto
    lido é resultado (+ fato e fundamento, se inaplicável) + o critério do roteiro do ponto, e a citação só vale para id
    no formato que o motor reconhece (\\b[OR]\\d+[A-Z]?\\b) e registrado como Oportunidade. Na 451, FRETE_MONOFASICO
    passou no aceite da frente (o texto só do resultado foi reescrito sem "monofásico") e reprovou no 90, porque o
    critério do roteiro traz "monofásicos" e o motor lê o critério."""
    sys.path.insert(0, str(AQUI))
    try:
        from validar_especificacao import RX_JURIDICO
    except ImportError:
        return []
    teses = (_ler_json(REFERENCIAS / 'teses_obrigatorias.json', {}) or {}).get('pontos') or {}
    oportunidades = None
    falhas = []
    for pid, c in ck.items():
        if pid not in teses or (c or {}).get('estado') not in ('sem_achado', 'inaplicavel'):
            continue
        campos = ('resultado',) if c.get('estado') == 'sem_achado' else ('resultado', 'fato', 'fundamento')
        texto = ' '.join([str(c.get(k) or '') for k in campos] + [_criterio_do_ponto(pid)])
        if not RX_JURIDICO.search(texto):
            continue
        if oportunidades is None:
            oportunidades = _oportunidades_registradas(tr)
        citadas = {i for i in re.findall(r'\b[OR]\d+[A-Z]?\b', texto) if i in oportunidades}
        if not citadas:
            falhas.append(f'tese obrigatória {pid} encerrada sem hipótese registrada: o motor lê o resultado junto com o '
                          'critério do roteiro, que é jurídico; registre a Oportunidade (não pacificada ou juridicamente '
                          'impedida, com o valor teórico, mesmo imaterial) com id no formato O<número><letra> (ex.: O16M; '
                          'id com sublinhado o motor não reconhece) e cite o id no resultado do ponto')
    return falhas


def _checar_linguagem_cliente(tr: Tracker, t: Ticket, julg: dict) -> list:
    """Texto que vai ao cliente nasce na saída da frente: fundamento e monetização da carteira, a perspectiva (motivo,
    retomar_se, checagem, que o motor põe na Situação do Sumário) e a apresentação dos achados. Aplica a regra do próprio
    motor (conferir_entrega.linguagem_cliente) e os padrões de bastidor (TEXTO_INTERNO) aqui, no ticket que escreve o
    texto. Na 451, "Triagem do motor"/"decisão do Diego" (15) e ids internos na premissa (18, 22) só apareceram no 98,
    que não pode editar saída de frente."""
    sys.path.insert(0, str(AQUI))
    try:
        from conferir_entrega import linguagem_cliente
    except ImportError:
        return []
    ids = set(_oportunidades_registradas(tr))
    if tr.saidas.is_dir():
        for o in tr.saidas.iterdir():
            if o.is_dir() and (o / 'recortes.py').is_file():
                ids |= _ids_registrados((o / 'recortes.py').read_text(encoding='utf-8'), CS.julgamento_alheio(o))
    textos, _bastidor = [], []
    for i, c in (julg.get('carteira') or {}).items():
        if not isinstance(c, dict):
            continue
        textos.append((f'carteira.{i}.fundamento', c.get('fundamento')))
        for campo in ('como', 'condicao', 'absorve_em'):
            textos.append((f'carteira.{i}.monetizacao.{campo}', (c.get('monetizacao') or {}).get(campo)))
        for campo in ('motivo', 'retomar_se', 'checagem', 'falta_na_outra_via'):
            textos.append((f'carteira.{i}.perspectiva.{campo}', (c.get('perspectiva') or {}).get(campo)))
    reg = _ler_json(tr.saida(t.id) / '_teste' / 'achados.json', {}) or {}
    for a in reg.get('achados') or []:
        if a.get('status') == 'cancelado':
            continue
        for campo in ('titulo', 'premissa', 'pendencia', 'efeito', 'destrava'):
            textos.append((f'{a.get("id")}.apresentacao.{campo}', (a.get('apresentacao') or {}).get(campo)))
        # 2.3.16 (caso de referência): a descrição do cálculo e o "como" dos parâmetros vão à aba de memória do Sumário; com
        # "frente 22" ou "levada ao Diego" ali, o 98 esgotava sem poder devolver à frente. Aqui só o texto de bastidor.
        bastidor = [(f'{a.get("id")}.calculo.descricao', (a.get('calculo') or {}).get('descricao'))]
        for k, prm in (((a.get('memoria') or {}).get('parametros')) or {}).items():
            if isinstance(prm, dict):
                bastidor.append((f'{a.get("id")}.memoria.parametros.{k}.como', prm.get('como')))
        for n, e in enumerate(a.get('exclusoes') or []):
            bastidor.append((f'{a.get("id")}.exclusoes[{n}].motivo', (e or {}).get('motivo')))
        for n, d in enumerate(a.get('deducoes') or []):
            bastidor.append((f'{a.get("id")}.deducoes[{n}].motivo', (d or {}).get('motivo')))
        for n, x in enumerate(((a.get('memoria') or {}).get('aproveitamento')) or []):
            bastidor.append((f'{a.get("id")}.memoria.aproveitamento[{n}].descricao', (x or {}).get('descricao')))
        for onde, texto in bastidor:
            m = TEXTO_INTERNO.search(str(texto or ''))
            if m:
                textos.append((onde, None))
                _bastidor.append((onde, m.group(0)))
    falhas = [f'texto ao cliente em {onde}: texto de bastidor "{x}" (vai à memória do Sumário) — escreva para o cliente, '
              'sem frente, ticket, pessoa da equipe ou caminho interno' for onde, x in _bastidor]
    # P1-28 (aprovação da caso de referência): cada achado material traz o texto ao empresário (seis perguntas em ~30 s) em
    # apresentacao.cliente; a fundamentação técnica continua na premissa e no fundamento
    import comunicacao as CO
    # 29/11/2026: todo item apresentável, qualquer que seja o valor (o limite de R$ 3 mil não dispensa a comunicação)
    for a in reg.get('achados') or []:
        if CO.apresentavel(a):
            falhas += CO.checar(a)
    for onde, texto in textos:
        if not str(texto or '').strip():
            continue
        problemas = linguagem_cliente(texto, sorted(i for i in ids if i))
        m = TEXTO_INTERNO.search(str(texto))
        if m:
            problemas.append(f'texto de bastidor: "{m.group(0)}"')
        for p in problemas:
            falhas.append(f'texto ao cliente em {onde}: {p} — escreva para o cliente (o item pelo nome, sem id nem termo '
                          'interno)')
    return falhas


def _checar_familias_cruzadas(tr: Tracker, t: Ticket, julg: dict) -> list:
    """Família encerrada (sem_achado ou inaplicável) por um ticket e com achado registrado por outro: o motor recusa
    (FAMILIA_ESTADO_INCOERENTE). Acusa no aceite de quem fecha por último, com os dois tickets. Família pendente_prova ou
    não investigada que recebe achado de outra frente a junção promove a investigada (é coerente: há achado provado)."""
    falhas = []
    donos, estados, achados_de = {}, {}, {}
    if tr.saidas.is_dir():
        for j in tr.saidas.glob('*/julgamento.json'):
            nn = j.parent.name
            d = julg if nn == t.id else CS.julgamento_alheio(j.parent)
            for fid, f in (d.get('familias') or {}).items():
                if isinstance(f, dict) and f.get('estado'):
                    donos[fid], estados[fid] = nn, f['estado']
            for aid, c in (d.get('carteira') or {}).items():
                if isinstance(c, dict) and c.get('familia'):
                    achados_de.setdefault(c['familia'], []).append((aid, nn))
    for fid, lista in achados_de.items():
        if estados.get(fid) not in ('sem_achado', 'inaplicavel'):
            continue
        for aid, nn in lista:
            if t.id in (nn, donos.get(fid)):
                falhas.append(f'família {fid} está como {estados[fid]} no ticket {donos[fid]}, mas o achado {aid} do ticket '
                              f'{nn} pertence a ela: o dono muda o estado (investigada, com o achado) ou o achado vai para '
                              'a família certa')
    return falhas


def _filtrar_contrato(mensagens: list, itens: set) -> list:
    """Do que o validador do motor acusa na especificação parcial do ticket, fica só o que cita item do escopo do ticket
    ou achado dele (o resto é de outras frentes e aparece no aceite delas)."""
    return [m for m in mensagens if any(_cita(m, i) for i in itens if i)]


def _validar_contrato_real(tr: Tracker, t: Ticket) -> list:
    """Roda o validador real do motor (validar_especificacao.py) sobre a especificação parcial do ticket montada pelo
    `testar` e devolve erros e pendências que citam o escopo do ticket. Na 414, 28 pendências só apareceram no 90."""
    s = tr.saida(t.id)
    arq = s / '_teste' / 'especificacao.json'
    feitos = [p.stat().st_mtime for p in s.rglob('*') if p.is_file() and '_teste' not in p.relative_to(s).parts]
    # Conteúdo, não só data: saída restaurada com data antiga (cópia) reaproveitava a especificação parcial velha.
    fonte = hashlib.sha256(b''.join(((s / n).read_bytes() if (s / n).is_file() else b'-') for n in
                                    ('julgamento.json', 'recortes.py', 'checklist.json'))).hexdigest()
    arq_fonte = s / '_teste' / 'fonte.chave'
    mudou = not (arq_fonte.is_file() and arq_fonte.read_text(encoding='utf-8') == fonte)
    if not arq.is_file() or mudou or arq.stat().st_mtime < max(feitos, default=0):
        try:                            # a especificação parcial tem de refletir a saída atual (o teste do recorte já a monta)
            testar(tr.cli, t.id)
        except (ErroTicket, OSError, ValueError) as erro:
            return [f'especificação parcial não montada: {erro}']
        _gravar(arq_fonte, fonte)
    saida = s / '_teste' / 'validacao.json'
    _ids_externos(tr, t.id, s / '_teste')     # 2.3.8: a lista acompanha o estado atual dos outros produtores
    # A validação só muda se a especificação parcial, o validador ou as referências que ele lê mudarem. A reconferência
    # dos dependentes (mudar_status done) roda o aceite de dezenas de tickets em série; sem isto, cada um repetia o
    # validador (30 a 60 s) com a mesma entrada (medido na 451, 25/11/2026).
    # 2.3.5 (auditoria da 112): a chave cobre todo script do motor e o que ele lê de _base (papéis e leitura do BAT),
    # não só o validador; mudança em frentes.py, carteira.py ou levantamento.py reusava o veredito velho
    deps = [arq, REFERENCIAS / 'teses_obrigatorias.json', REFERENCIAS / 'checklist_pontos.txt'] + sorted(AQUI.glob('*.py'))         + sorted((tr.base / 'papeis').glob('*.json')) + [tr.base / 'bat_leitura.json', s / '_teste' / 'ids_externos.json']
    chave = hashlib.sha256(b''.join(p.read_bytes() for p in deps if p.is_file())).hexdigest()
    arq_chave = s / '_teste' / 'validacao.chave'
    import metricas as MET
    if not (saida.is_file() and arq_chave.is_file() and arq_chave.read_text(encoding='utf-8') == chave):
        with MET.medir('validador', ticket=t.id, cache='miss',
                       motivo='sem veredito' if not saida.is_file() else 'chave mudou'):
            subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AQUI / 'validar_especificacao.py'), str(arq), '--json',
                            str(saida)], capture_output=True, text=True, encoding='utf-8', errors='replace',
                           stdin=subprocess.DEVNULL)
        if saida.is_file():
            _gravar(arq_chave, chave)
    else:
        MET.registrar('validador', ticket=t.id, cache='hit', segundos=0)
    r = _ler_json(saida, {}) or {}
    # 2.3.10 (CLIENTE_910 119): validação interrompida por exceção reprova sem filtro (antes a mensagem não citava item do
    # ticket e era descartada; a saída inválida passou e só o 90 quebrou)
    interrompida = [m for m in (r.get('erros') or []) if 'validação interrompida' in str(m)]
    if (r.get('etapas') or {}).get('gates') == 'interrompida' or interrompida or not saida.is_file():
        return [f'validação do motor interrompida: {(interrompida or ["validacao.json não gerado"])[0]}; corrija a causa '
                'na saída deste ticket (contrato estrutural) ou, se a causa estiver em outra saída, ela aparece no aceite '
                'do dono']
    julg = _ler_json(s / 'julgamento.json', {}) or {}
    rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
    itens = set().union(*[set(v) for k, v in t.escopo.items() if k != 'hipoteses']) | _ids_registrados(rec, julg)
    itens |= {f.get('chave') for f in julg.get('frentes') or [] if isinstance(f, dict)}
    for campo in C.CAMPOS:           # tudo o que o ticket grava em campo de contrato é dele (06: famílias do plano)
        if isinstance(julg.get(campo), dict):
            itens |= set(julg[campo])
    # Item com chave do gate do motor: é do ticket se a chave é dele. Sem chave (texto solto): se o texto cita item dele.
    msgs = []
    for it in C.itens_validacao(r):
        cands = C._candidatas(it)
        if (cands and any(c in itens for c in cands)) or (not cands and _filtrar_contrato([it['mensagem']], itens)):
            msgs.append(it['mensagem'])
    # A especificação parcial só tem a saída deste ticket. O que depende de outra frente não é falha deste ticket (o
    # aceite do dono e a junção cobram): achado de outra frente citado na família; consulta ou indício de outro escopo;
    # consulta "analisada" deste escopo cujo achado é de outra frente. Regressão da 414: 6 falsos positivos sem isto.
    de_outros, consultas_outros = set(), set()
    for o in tr.saidas.iterdir() if tr.saidas.is_dir() else []:
        if o.is_dir() and o.name != t.id:
            rec_o = (o / 'recortes.py').read_text(encoding='utf-8') if (o / 'recortes.py').is_file() else ''
            de_outros |= _ids_registrados(rec_o, CS.julgamento_alheio(o))
            consultas_outros |= {c for _, c in _chamadas_registrar(rec_o) if c}

    proprias = {c for _, c in _chamadas_registrar(rec) if c} | {p.stem for p in (s / 'papeis').glob('AP_*')}

    def de_outra_frente(m):
        x = re.search(r'FAMILIA_ACHADO_INEXISTENTE: .*?cita o achado (\S+?),', m)
        if x:
            return x[1] in de_outros
        x = re.search(r'ANALISADA_SEM_FRENTE: (\S+) foi', m)
        if x:
            return x[1] not in t.escopo['consultas'] or x[1] in consultas_outros
        x = re.search(r'CONSULTA_NAO_CLASSIFICADA: (\S+)', m)
        if x:                        # 2.3.5 (112): a AP_ que a própria frente cria e registra é dela
            return x[1] not in t.escopo['consultas'] and x[1] not in proprias
        x = re.search(r'INDICIO_SEM_DESTINO: (?:[^/\s]+/)?(\S+)', m)
        if x:
            return x[1] not in t.escopo['indicios']
        return False
    return [m for m in msgs if not de_outra_frente(m)]


_validar_contrato = _validar_contrato_real



# --------------------------------------------------------------------- sustentação (2.2.7, aprendizados da 444)
# A auditoria de assertividade da 444 achou, depois do fechamento: diesel creditado sobre todos os litros sem investigar
# por que o combustível custava 139% da receita; CIAP com prazo em 39 dias deixado só como "pendente de documento";
# tese pendente no STF marcada sem achado com o fato presente. As regras abaixo não julgam valor (alto ou baixo): cobram
# que a premissa tenha fonte, que o sinal de incoerência tenha causa investigada, que teto, estimado e comprovado sejam
# distintos, que prazo correndo vire item e que tese controvertida com fato seja registrada.
TIPOS_PREMISSA = ('dado_da_empresa', 'norma', 'parametro_setorial')


def _indicios_papeis(tr: Tracker) -> dict:
    out = {}
    pasta = tr.base / 'papeis'
    for arq in sorted(pasta.glob('*.json')) if pasta.is_dir() else []:
        if arq.stem == 'indice':
            continue
        for i in (_ler_json(arq, {}) or {}).get('indicios') or []:
            if isinstance(i, dict) and i.get('id'):
                out[i['id']] = dict(i, rotina=arq.stem)
    return out


def _citantes(julg: dict, rec: str, iid: str) -> set:
    cart = julg.get('carteira') or {}
    out = {aid for aid, cc in cart.items() if _cita(json.dumps(cc, ensure_ascii=False), iid)}
    for txt, _ in _chamadas_registrar(rec):
        if _cita(txt, iid):
            out |= {aid for aid in cart if _cita(txt, aid)}
    return out


def _valor_estimado(cc: dict) -> float:
    return sum(float(x.get('valor') or 0) for x in (cc.get('composicao') or [])
               if isinstance(x, dict) and str(x.get('prova', '')).startswith('estim'))


def _checar_sustentacao(tr: Tracker, t: Ticket, julg: dict, rec: str, chamadas=None) -> list:
    falhas = []
    ind = _indicios_papeis(tr)
    cart = julg.get('carteira') or {}
    pend = julg.get('indicios_pendentes') or {}
    for iid in t.escopo['indicios']:
        i = ind.get(iid) or {}
        cit = _citantes(julg, rec, iid)
        if 'COERENCIA' in iid:
            for aid in sorted(cit):
                co = (cart.get(aid) or {}).get('coerencia') or {}
                if not (co.get('causa_investigada') and co.get('fontes') and co.get('conclusao')):
                    falhas.append(f'{aid} usa o indício {iid} (sinal de incoerência operacional) sem carteira.{aid}.coerencia '
                                  '{causa_investigada, fontes, conclusao}: investigue a causa nas fontes da empresa antes '
                                  'de manter ou reduzir o valor (o sinal não é limite)')
        if 'TETO' in iid:
            for aid in sorted(cit):
                v = (cart.get(aid) or {}).get('valores') or {}
                if not all(k in v for k in ('teto_teorico', 'estimado', 'comprovado')):
                    falhas.append(f'{aid} usa o teto teórico {iid} sem carteira.{aid}.valores {{teto_teorico, estimado, '
                                  'comprovado}}: as três grandezas são distintas (comprovado pode ser 0 ou null)')
        if i.get('data_limite') and not cit and iid in pend:
            falhas.append(f'indício {iid} tem prazo correndo ({i["data_limite"]}) e ficou só como pendência: registre item '
                          '"a apurar" com prescricao.data_limite e o documento que destrava; pendência sozinha esconde o prazo')
    for aid, cc in cart.items():
        if not isinstance(cc, dict) or _valor_estimado(cc) < MATERIALIDADE:
            continue
        pr = cc.get('premissas')
        if not isinstance(pr, list) or not pr:
            falhas.append(f'{aid}: valor estimado material sem carteira.{aid}.premissas [{{premissa, fonte, tipo}}] '
                          f'(tipo: {", ".join(TIPOS_PREMISSA)}); premissa sem fonte não sustenta o valor')
            continue
        for k, x in enumerate(pr):
            if not (isinstance(x, dict) and x.get('premissa') and x.get('fonte') and x.get('tipo') in TIPOS_PREMISSA):
                falhas.append(f'{aid}: premissas[{k}] incompleta (premissa, fonte e tipo em {TIPOS_PREMISSA})')
            elif x['tipo'] == 'parametro_setorial' and not (x.get('fundamento') and x.get('por_que_nao_dado_da_empresa')):
                falhas.append(f'{aid}: premissas[{k}] é parâmetro setorial sem fundamento e sem por_que_nao_dado_da_empresa '
                              '(parâmetro só quando falta dado da empresa, com fonte)')
    from conciliacao_evidencias import validar
    hist = _ler_json(tr.saida(t.id) / '_instrucoes_entregues.json', []) or []
    exigir = bool(hist and hist[-1].get('conciliar_evidencias'))
    falhas += validar(cart, exigir)
    if exigir and re.search(r'alugu[eé]|locaç[ãõ]|locador', rec, re.I):
        from conciliacao_evidencias import validar_irrf_aluguel
        falhas += validar_irrf_aluguel(chamadas if chamadas is not None else _chamadas_registrar(rec), julg)
    falhas += _checar_teses_sem_fato(t, julg)
    return falhas


def _checar_teses_sem_fato(t: Ticket, julg: dict) -> list:
    reg = _ler_json(REFERENCIAS / 'teses_controvertidas.json', {}) or {}
    fam = julg.get('familias') or {}
    falhas = []
    for x in reg.get('teses') or []:
        f = fam.get(x.get('familia') or '')
        if x.get('situacao') != 'em_controversia' or not isinstance(f, dict) or f.get('estado') != 'sem_achado':
            continue
        if not (f.get('verificacao') or {}).get('sem_fato'):
            falhas.append(f'família {x["familia"]} sem achado, mas a tese {x["id"]} está em controvérsia ({x["fontes"][0]}): '
                          'se a empresa tem o fato, registre como não pacificada com o valor teórico (fora do total); se não '
                          'tem, grave familias.' + x['familia'] + '.verificacao.sem_fato = true com a prova')
    return falhas


def _pacote_final_id(tr: Tracker) -> str:
    reg = _ler_json(tr.base / 'fechamento.json', {}) or {}
    m = re.search(r'\d{8}T\d{6}Z-[0-9a-f]{12}', str(reg.get('pacote') or (reg.get('resultado') or {}).get('pacote') or ''))
    return m[0] if m else ''


def _checar_pacote_citado(tr: Tracker, arquivos: list, rotulo: str) -> list:
    """O entregável cita o identificador exato do pacote final (não só a data): na 444 o pedido saiu sem identificador e
    a entrega citava também o pacote anterior."""
    pid = _pacote_final_id(tr)
    if not pid:
        return []
    txt = ' '.join(p.read_text(encoding='utf-8', errors='replace') for p in arquivos if p.is_file())
    if pid not in txt:
        return [f'{rotulo} não cita o pacote final {pid} (identificador exato, não só a data)']
    return []


def _dono_checklist(tr: Tracker) -> dict:
    """{ponto: ticket responsável}. O dono é o ticket que tem o ponto (ou a tese) no escopo; o ponto FRENTE_<chave> é de
    quem declara a frente. Transferência formal: o receptor grava checklist.transferencias.<PONTO> = {de, motivo}; vale
    se `de` é o dono pelo escopo e não concluiu o ponto (D12, 440)."""
    dono = {}
    for t in tr.tickets():
        for p in list(t.escopo.get('pontos') or []) + list(t.escopo.get('teses') or []):
            dono.setdefault(p, t.id)
    cks = {}
    if tr.saidas.is_dir():
        for o in sorted(tr.saidas.iterdir()):
            if not (o.is_dir() and o.name.isdigit()):
                continue
            cks[o.name] = _ler_json(o / 'checklist.json', {}) or {}
            for f in CS.julgamento_alheio(o).get('frentes') or []:
                if isinstance(f, dict) and f.get('chave'):
                    dono.setdefault('FRENTE_' + f['chave'], o.name)
    for nn, ck in cks.items():
        for p, x in (ck.get('transferencias') or {}).items():
            de = str((x or {}).get('de', '')).zfill(2) if isinstance(x, dict) else ''
            if de and dono.get(p) == de and p not in ((cks.get(de) or {}).get('pontos') or {}):
                dono[p] = nn
    return dono


def _dono_trilha(tr: Tracker, arquivo: str):
    """Trilha de cobertura de uma planilha: é do ticket que tem a consulta do arquivo (código no nome) no escopo."""
    sys.path.insert(0, str(AQUI))
    from recibos_checklist import codigos_do_nome          # o mesmo critério do motor para o código no nome
    cods = set(codigos_do_nome(Path(str(arquivo)).name))
    donos = {t.id for t in tr.tickets() if cods & set(t.escopo.get('consultas') or [])}
    return donos.pop() if len(donos) == 1 else None


def _checar_dono_checklist(tr: Tracker, t: Ticket, ck: dict) -> list:
    """Um responsável por ponto (D12, 440): a 12 gravou TEMA69_ITEM, do escopo da 15; a junção só acusou no 90 e devolveu
    à dona legítima, que não podia desfazer o registro alheio. Aqui o aceite de quem grava fora do escopo reprova, e
    o conteúdo divergente de outra saída para o mesmo ponto ou trilha é acusado em quem não é o dono."""
    falhas = []
    dono = _dono_checklist(tr)
    trans = ck.get('transferencias') or {}
    meus = ck.get('pontos') or {}
    if any(t.escopo.values()):                  # frentes: o escopo diz o que é seu; ticket sem escopo só cai no conflito
        for p in sorted(meus):
            d = dono.get(p)
            if d and d != t.id:
                falhas.append(f'ponto {p} gravado no checklist, mas o responsável é o ticket {d} (escopo): não grave ponto '
                              f'de outra frente — cite-o no resumo; se o ponto precisa mesmo mudar de responsável, '
                              f'registre checklist.transferencias.{p} = {{"de": "{d}", "motivo": ...}} (vale só se o '
                              f'{d} não o concluiu)')
    for p, x in sorted(trans.items()):
        de = str((x or {}).get('de', '')).zfill(2) if isinstance(x, dict) else ''
        if dono.get(p) != t.id:
            falhas.append(f'transferência de {p} inválida: "de" tem de ser o ticket responsável pelo ponto no escopo '
                          f'({dono.get(p) or "nenhum"}) e ele não pode ter concluído o ponto (informado: {de or "vazio"})')
        elif not str((x or {}).get('motivo') or '').strip():
            falhas.append(f'transferência de {p} sem motivo')
    for nome in ('pontos', 'trilhas'):
        mine = ck.get(nome) or {}
        if not mine or not tr.saidas.is_dir():
            continue
        for o in sorted(tr.saidas.iterdir()):
            if not (o.is_dir() and o.name.isdigit()) or o.name == t.id:
                continue
            outro = (_ler_json(o / 'checklist.json', {}) or {}).get(nome) or {}
            for k in sorted(set(mine) & set(outro)):
                if mine[k] == outro[k]:
                    continue
                d = dono.get(k) if nome == 'pontos' else _dono_trilha(tr, k)
                if d != t.id:
                    falhas.append(f'{nome}.{k} com conteúdo diferente do gravado na saída {o.name} (responsável: '
                                  f'{d or "nenhum pelo escopo"}): a junção recusaria; deixe só um registro, no responsável')
    return falhas


def _outras_saidas(tr: Tracker, t: Ticket) -> list:
    if not tr.saidas.is_dir():
        return []
    return [o for o in sorted(tr.saidas.iterdir()) if o.is_dir() and o.name.isdigit() and o.name != t.id
            and int(o.name) < FECHAMENTO_MIN]


def _checar_juncao_previa(tr: Tracker, t: Ticket, julg: dict, rec: str) -> list:
    """O que a junção recusaria, verificado no produtor com as MESMAS funções da junção (2.2.9): conteúdo diferente
    para o mesmo item de julgamento em duas saídas (_juntar_julgamento, par a par) e consulta fechada por uma saída e
    usada em achado de outra (_consultas_fechadas_usadas). O dono pelo escopo não responde pelo registro alheio."""
    meus = {x for v in t.escopo.values() for x in v}
    falhas = []
    for o in _outras_saidas(tr, t):
        jo = CS.julgamento_alheio(o)          # 2.3.10: saída alheia inválida não derruba este aceite
        try:
            _juntar_julgamento([(o.name, jo), (t.id, julg)])
        except ErroTicket as erro:
            m = re.match(r'conflito (?:em|na frente) "?([\w.]+?)"?[:.]', str(erro))
            item = m[1].split('.', 1)[-1] if m else ''
            ot = _ticket_ou_none(tr, o.name)
            dono_outro = bool(item) and ot is not None and item in {x for v in ot.escopo.values() for x in v}
            if not (item in meus and not dono_outro):
                falhas.append(f'{erro} — a junção recusaria: deixe o item só na saída do responsável (escopo), ou grave o '
                              'mesmo conteúdo')
        if (o / 'recortes.py').is_file() or rec:
            recs = [(o.name, (o / 'recortes.py').read_text(encoding='utf-8'))] if (o / 'recortes.py').is_file() else []
            recs += [(t.id, rec)] if rec else []
            par = [(o.name, jo), (t.id, julg)]
            try:
                falhas += [m for m in _consultas_fechadas_usadas(par, recs) if f'ticket {t.id}' in m]
            except ErroTicket:
                pass                                    # conflito já acusado acima
    return falhas


def _ticket_ou_none(tr: Tracker, nn: str):
    try:
        return tr.ticket(nn)
    except ErroTicket:
        return None


def _checar_trilhas(tr: Tracker, t: Ticket, ckfull: dict) -> list:
    """Trilha declarada ("<arquivo>" ou "<arquivo>|<aba>" → PONTO) só vale no motor (trilhas_auto.destino_por_ponto) se
    o arquivo é planilha da pasta de consultas e o ponto tem conclusão; senão a aba volta como COBERTURA_DE_LINHAS no
    91 (2.2.9: antes só o fechamento olhava as trilhas)."""
    trilhas = ckfull.get('trilhas') or {}
    if not trilhas:
        return []
    sys.path.insert(0, str(AQUI))
    try:
        from linhas_consultas import fontes
        planilhas = {p.name.casefold(): p for p in fontes(tr.d, (), ()) if p.suffix.lower() in ('.xlsx', '.xlsm')}
    except Exception:
        planilhas = None
    roteiro = _pontos_do_roteiro()
    concluidos = {k for k, v in (ckfull.get('pontos') or {}).items() if isinstance(v, dict) and v.get('estado')}
    for o in _outras_saidas(tr, t):
        concluidos |= {k for k, v in ((_ler_json(o / 'checklist.json', {}) or {}).get('pontos') or {}).items()
                       if isinstance(v, dict) and v.get('estado')}
    falhas = []
    for chave, ponto in sorted(trilhas.items()):
        nome, _, aba = str(chave).partition('|')
        if not isinstance(ponto, str) or not ponto.strip():
            falhas.append(f'trilha "{chave}": o destino é o id de um ponto do checklist (texto), não {type(ponto).__name__}')
            continue
        # O motor só consulta a trilha de planilha da pasta de consultas; a de outro arquivo fica sem efeito (451:
        # AP_t19_saldo_credor.xlsx) e não é cobrada aqui, para o aceite não ser mais rígido que o fechamento.
        arq = planilhas.get(Path(nome).name.casefold()) if planilhas is not None else None
        if arq is None:
            continue
        if roteiro and ponto not in roteiro:         # 2.3.0 (112): FRENTE_* não tem recibo no motor
            falhas.append(f'trilha "{chave}" aponta para {ponto}, que não é ponto do roteiro do motor (ROTEIRO_<código> fica '
                          'sempre aberto e conclusão fora do roteiro é ignorada): aponte para o ponto do roteiro que examinou '
                          'a planilha')
        elif ponto not in concluidos:
            falhas.append(f'trilha "{chave}" aponta para o ponto {ponto}, que nenhuma saída concluiu: o motor só usa trilha '
                          'de ponto com recibo fechado, e a aba volta como cobertura de linhas no fechamento')
        if aba and aba not in _abas(arq):
            falhas.append(f'trilha "{chave}": a aba "{aba}" não existe em {arq.name}')
    return falhas


DESCARTE_HIPOTESE = re.compile(r'descartad|sem achado|inaplic|já coberta|ja coberta|coberta pela frente', re.I)


def _checar_hipoteses_80(tr: Tracker, resumo: str) -> list:
    """D20 (460, 2.2.12): hipótese nova do 80 (a dele e as de `## Achado novo` das frentes) vira frente que o próprio 80
    cria (`tickets.py frente-nova`) ou descarte com motivo, antes de o 80 fechar. Na 460, H20 e H21 ficaram "pendente:
    ticket a abrir pelo coordenador" e, sem coordenador na execução, ninguém investigou."""
    sec = _secoes(resumo).get('Hipóteses novas', '')
    escopos = {h for x in tr.frentes() for h in x.escopo.get('hipoteses') or []}
    falhas = []
    for linha in sec.splitlines():
        ids = re.findall(r'\bH\d+\b', linha)
        if not ids:
            continue
        h = ids[0]
        if h in escopos or DESCARTE_HIPOTESE.search(linha):
            continue
        falhas.append(f'hipótese nova {h} sem frente nem descarte: crie a frente agora (tickets.py frente-nova "<cliente>" '
                      f'--titulo ... --frente ... --escopo "hipóteses {h}; consultas ...") ou descarte com o motivo; '
                      '"a abrir pelo coordenador" não vale (o supervisor não abre ticket)')
    return falhas


def frente_nova(cliente, titulo: str, frente: str, escopo: str, entrega: str = '') -> Path:
    """Cria o ticket de frente nova (próximo número livre de 10 a 79, Blocked by 07, ready-for-agent). O escopo é o do
    formato dos tickets ("hipóteses H20; consultas 038"); o supervisor registra o ticket novo e o despacha."""
    tr = Tracker(cliente)
    novo = _escopo(escopo)                            # valida o formato antes de gravar
    # 2.2.13 (460): as frentes 21 e 22 repetiram as consultas 038 e 100, que já tinham dono. Um item do escopo tem um
    # responsável só (o destino dele). Usar a mesma fonte para outra finalidade é livre: a frente nova lê a consulta no
    # recorte (ctx.consulta) sem tê-la no escopo; o destino da consulta continua com o dono.
    donos = {}
    for t in tr.tickets():
        for cat, itens in t.escopo.items():
            for i in itens:
                donos.setdefault((cat, i), t.id)
    repetidos = [(cat, i, donos[(cat, i)]) for cat, itens in novo.items() for i in itens if (cat, i) in donos]
    if repetidos:
        cons = [f'{i} (ticket {d})' for cat, i, d in repetidos if cat == 'consultas']
        outros = [f'{cat} {i} (ticket {d})' for cat, i, d in repetidos if cat != 'consultas']
        raise ErroTicket('frente nova com item que já tem responsável: '
                         + '; '.join(([f'consultas {", ".join(cons)}: leia a consulta no recorte da frente nova '
                                       '(ctx.consulta), sem pô-la no escopo; o destino continua com o dono'] if cons else [])
                                     + ([f'{", ".join(outros)}: investigação já atribuída, não duplique; cite o '
                                         'ticket no resumo'] if outros else [])))
    if not any(novo.values()):
        raise ErroTicket('frente nova sem escopo: informe ao menos a hipótese (hipóteses H<n>)')
    usados = {int(t.id) for t in tr.tickets()}
    livre = next((n for n in range(FRENTE_MIN, FRENTE_MAX + 1) if n not in usados), None)
    if livre is None:
        raise ErroTicket('sem número livre de frente (10 a 79)')
    slug = re.sub(r'[^a-z0-9]+', '_', _sem_acento(frente).lower()).strip('_')[:30] or 'frente'
    arq = tr.issues / f'{livre}-{slug}.md'
    _gravar(arq, f'# {livre}: {titulo}\n\n**O que entrega:** {entrega or "destino de cada item do escopo."}\n'
                 f'**Blocked by:** 07\n**Status:** ready-for-agent\n**Tipo:** investigação\n**Frente:** {frente}\n'
                 f'**Escopo:** {escopo}\n\n## Critérios de aceite\n- [ ] destino para cada item do escopo\n')
    return arq


CONSUMIDORES_DE_CARTEIRA = ('81', '92')    # estratégia por tributo e revisão independente leem a carteira de todos


def _carteira_atual(tr: Tracker, exceto: str = '') -> dict:
    """{id: ticket produtor} de toda Oportunidade/Risco gravada nas saídas abaixo de 90."""
    ids = {}
    if tr.saidas.is_dir():
        for o in sorted(tr.saidas.iterdir()):
            if o.is_dir() and o.name.isdigit() and int(o.name) < FECHAMENTO_MIN and o.name != exceto:
                for i in (CS.julgamento_alheio(o).get('carteira') or {}):
                    ids[i] = o.name
    return ids


def gravar_insumo(tr: Tracker, nn: str):
    """No claim de quem consome a carteira: a lista de itens que ele recebe (comparada no aceite)."""
    if nn in CONSUMIDORES_DE_CARTEIRA:
        s = tr.saida(nn)
        s.mkdir(parents=True, exist_ok=True)
        _gravar(s / '_insumo.json', json.dumps({'ts': datetime.now().isoformat(timespec='seconds'),
                                                'carteira': _carteira_atual(tr, nn)}, ensure_ascii=False, indent=1))


def _inicio_executado(tr: Tracker, nn: str) -> str:
    """Hora do último claim em que o ticket de fato executou. O claim da revalidação sem execução (seguido do evento
    'revalidado') não conta: a saída é a da execução anterior."""
    p = tr.raiz / 'eventos.jsonl'
    linhas = [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()] if p.is_file() else []
    meus = [e for e in linhas if e.get('ticket') == nn]
    inicio = ''
    for k, e in enumerate(meus):
        if e.get('para') != 'claimed':
            continue
        ate = next((j for j in range(k + 1, len(meus)) if meus[j].get('para') == 'claimed'), len(meus))
        if any(x.get('tipo') == 'revalidado' for x in meus[k + 1:ate]):
            continue                         # claim da revalidação: done sem execução antes do próximo claim
        inicio = e.get('ts', '')
    return inicio


def insumo_base(tr: Tracker, nn: str):
    """Carteira que o consumidor recebeu quando executou: a foto do claim (_insumo.json) ou, sem ela (rodada anterior à
    2.2.13, só o 81), a carteira atual sem os itens de produtor fechado depois do claim executado. None: sem base.
    Foto gravada por claim de revalidação (sem execução; rc1) não vale."""
    ins = _ler_json(tr.saida(nn) / '_insumo.json', None)
    if isinstance(ins, dict) and isinstance(ins.get('carteira'), dict):
        if ins.get('origem') == 'execucao_anterior':
            return ins['carteira']
        inicio = _inicio_executado(tr, nn)
        try:
            dif = abs((datetime.fromisoformat(str(ins.get('ts'))) - datetime.fromisoformat(inicio)).total_seconds())
        except ValueError:
            dif = None
        if dif is None or dif <= 10:          # foto do claim em que executou
            return ins['carteira']
    if nn != '81':
        return None
    inicio = _inicio_executado(tr, nn)
    if not inicio:
        return None
    p = tr.raiz / 'eventos.jsonl'
    fechados = {}
    for x in p.read_text(encoding='utf-8').splitlines() if p.is_file() else []:
        e = json.loads(x) if x.strip() else {}
        if e.get('para') == 'done':
            fechados[e.get('ticket')] = e.get('ts', '')
    return {i: n for i, n in _carteira_atual(tr, nn).items() if not fechados.get(n, '') > inicio}


def _checar_insumo_atual(tr: Tracker, t: Ticket, texto: str) -> list:
    """2.2.13 (460): item de carteira que surgiu depois que o consumidor começou (frente nova do 80, correção posterior)
    e que ele não considerou. O aceite formal do 81 passava com a estratégia desatualizada (R22_SELIC_PISCOFINS ficou
    fora). Sem a lista do claim (rodada anterior à 2.2.13), o 81 usa os eventos: produtor fechado depois do seu claim
    executado (o claim da revalidação sem execução não renova a base: 440, 2.2.13-rc1)."""
    atual = _carteira_atual(tr, t.id)
    base = insumo_base(tr, t.id)
    novos = {i: n for i, n in atual.items() if i not in base} if base is not None else {}
    falta = sorted(i for i in novos if not _cita(texto, i))
    if not falta:
        return []
    return [f'itens da carteira que surgiram depois deste ticket começar e não foram considerados: '
            + ', '.join(f'{i} (ticket {novos[i]})' for i in falta[:12])
            + ' — incorpore cada um (ou registre por que fica fora) e refaça só o que muda']


def _checar_dcomp(julg: dict) -> list:
    """D21 (460, 2.2.12): "débito compensado" no passado (perspectiva.passado.origem) vira parcela de compensação no
    painel, que exige a DCOMP (carteira_painel.CAMPOS_DCOMP). Sem ela o painel reprovava no 91, uma frente por volta."""
    sys.path.insert(0, str(AQUI))
    try:
        from carteira_painel import CAMPOS_DCOMP
    except ImportError:
        return []
    falhas = []
    for i, c in (julg.get('carteira') or {}).items():
        pas = ((c or {}).get('perspectiva') or {}).get('passado') if isinstance(c, dict) else None
        if not isinstance(pas, dict) or pas.get('origem') != 'debito_compensado':
            continue
        dc = pas.get('dcomp') if isinstance(pas.get('dcomp'), dict) else {}
        faltam = [k for k in CAMPOS_DCOMP if not str(dc.get(k) or '').strip()]
        if faltam:
            falhas.append(f'carteira.{i}: passado "debito_compensado" exige perspectiva.passado.dcomp com '
                          f'{", ".join(faltam)} (a DCOMP lida no acervo); sem a DCOMP, use a origem que o acervo prova '
                          '("a_verificar", com o que falta)')
    return falhas


def _consultas_lidas(rec: str):
    """Códigos lidos pelo recorte: ctx.consulta('NNN') ou ctx.consulta(CONSTANTE_DO_MODULO). None quando alguma leitura
    só se resolve executando: o motor vê a leitura real; aqui não se acusa o que não se pode provar."""
    try:
        arvore = ast.parse(rec) if rec else None
    except SyntaxError:
        return None
    if arvore is None:
        return set()
    consts = {alvo.id: no.value.value for no in arvore.body if isinstance(no, ast.Assign)
              and isinstance(no.value, ast.Constant) and isinstance(no.value.value, str)
              for alvo in no.targets if isinstance(alvo, ast.Name)}
    lidas = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == 'consulta' and no.args:
            arg = no.args[0]
            if isinstance(arg, ast.Constant):
                lidas.add(str(arg.value))
            elif isinstance(arg, ast.Name) and arg.id in consts:
                lidas.add(consts[arg.id])
            else:
                return None
    return lidas


def _checar_consultas_lidas(tr: Tracker, t: Ticket, julg: dict, rec: str) -> list:
    """D18 (440, 2.2.12): consulta declarada em `consultas` que nenhum recorte lê e sem motivo em
    consultas_nao_analisadas: o motor recusa (diagnosticar.consultas_fora_da_leitura, a mesma função). Lê os recortes e
    os motivos de todas as saídas (a consulta pode ser lida por outra frente)."""
    declaradas = julg.get('consultas') or {}
    if not declaradas:
        return []
    sys.path.insert(0, str(AQUI))
    try:
        from diagnosticar import consultas_fora_da_leitura
    except Exception as erro:
        print(f'[AVISO] consultas fora da leitura indisponíveis: {type(erro).__name__}', file=sys.stderr)
        return []
    lidas, motivos = _consultas_lidas(rec), dict(julg.get('consultas_nao_analisadas') or {})
    for o in _outras_saidas(tr, t):
        if (o / 'recortes.py').is_file() and lidas is not None:
            outra = _consultas_lidas((o / 'recortes.py').read_text(encoding='utf-8'))
            lidas = None if outra is None else lidas | outra
        motivos.update(CS.julgamento_alheio(o).get('consultas_nao_analisadas') or {})
    if lidas is None:
        return []
    try:
        consultas_fora_da_leitura({'consultas': declaradas, 'consultas_nao_analisadas': motivos}, lidas)
    except ValueError as erro:
        return [f'{erro} — leia a consulta num recorte (ctx.consulta) ou registre o motivo em '
                'consultas_nao_analisadas; a declaração sem leitura para o motor']
    return []


def _checar_produtor_comum(tr: Tracker, t: Ticket) -> list:
    """As checagens de checklist e de junção do produtor (as mesmas do fechamento) para ticket sem escopo de frente."""
    s = tr.saida(t.id)
    ckfull = _ler_json(s / 'checklist.json', {}) or {}
    ck = ckfull.get('pontos') or {}
    julg = _ler_json(s / 'julgamento.json', {}) or {}
    rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
    falhas = _checar_dono_checklist(tr, t, ckfull) + _checar_trilhas(tr, t, ckfull)
    if julg:
        falhas += _checar_juncao_previa(tr, t, julg, rec) + _checar_dcomp(julg) + _checar_consultas_lidas(tr, t, julg, rec)
        # 2.2.13 (440): o 06 gravou "iss_avaliacao.json" no fundamento do O6I; só a conferência da entrega acusou
        falhas += _checar_linguagem_cliente(tr, t, julg)
    if ck:
        falhas += _checar_teses_juridicas(tr, t, ck, rec) + _checar_fontes_checklist(tr, ck)
    return falhas


def _pontos_do_roteiro() -> set:
    """Pontos que geram recibo no motor: os do roteiro comum (checklist_pontos.txt). FRENTE_<chave> vem das frentes."""
    sys.path.insert(0, str(AQUI))
    try:
        import checklist_execucao as ce
        return set(ce.roteiro(REFERENCIAS / 'checklist_pontos.txt'))
    except Exception as erro:
        print(f'[AVISO] roteiro de checklist indisponível: {type(erro).__name__}', file=sys.stderr)
        return set()


def _checar_escopo(tr: Tracker, t: Ticket) -> list:
    s = tr.saida(t.id)
    julg = _ler_json(s / 'julgamento.json', {}) or {}
    ckfull = _ler_json(s / 'checklist.json', {}) or {}
    ck = ckfull.get('pontos') or {}
    rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
    resumo = (s / 'resumo.md').read_text(encoding='utf-8') if (s / 'resumo.md').is_file() else ''
    falhas = _checar_dono_checklist(tr, t, ckfull)
    falhas += _checar_trilhas(tr, t, ckfull)
    falhas += _checar_juncao_previa(tr, t, julg, rec)
    falhas += _checar_dcomp(julg) + _checar_consultas_lidas(tr, t, julg, rec)
    if t.id == '80':
        falhas += _checar_hipoteses_80(tr, resumo)
    inv = julg.get('consultas_inventario') or {}
    # Cada família e cada consulta tem um dono: a frente que a tem no escopo. Gravar a de outra frente gera conflito na
    # junção (ou sobrescreve o dono). Consulta de apoio de rotina (AP_*) é livre.
    for f in sorted(set(julg.get('familias') or {}) - set(t.escopo['familias'])):
        falhas.append(f'família {f} gravada fora do escopo do ticket (é de outra frente; cite no resumo, não grave)')
    for c in sorted(set(inv) - set(t.escopo['consultas'])):
        if not c.startswith('AP_'):
            falhas.append(f'consulta {c} gravada fora do escopo do ticket (é de outra frente; cite no resumo, não grave)')
    for c in t.escopo['consultas']:
        if not (inv.get(c) or {}).get('estado'):
            falhas.append(f'consulta {c} sem destino (consultas_inventario.{c}.estado; o motor só lê esse campo)')
    chamadas = _chamadas_registrar(rec)
    unico = {ids[0]: rot for rot, ids in indicios_por_rotina(tr).items() if len(ids) == 1}
    desc, pend = julg.get('indicios_descartados') or {}, julg.get('indicios_pendentes') or {}
    if desc and _exige_demonstracao(tr.saida(t.id)):
        from checklist_execucao import fonte_valida
        hashes = {}
        for codigo, descarte in desc.items():
            provas = descarte.get('fontes') if isinstance(descarte, dict) else None
            if not (isinstance(provas, list) and provas and descarte.get('motivo') and descarte.get('contraprova')
                    and all(fonte_valida(p, tr.cli, hashes) and p.get('resultado') for p in provas)):
                falhas.append(f'indício {codigo}: descarte técnico exige contraprova vinculada à fonte e resultado')
    for i in t.escopo['indicios']:
        d, p = desc.get(i) or {}, pend.get(i) or {}
        no_achado = any(_cita(txt, i) for txt, _ in chamadas)
        via_apoio = i in unico and any(cons == f'AP_{unico[i]}' for _, cons in chamadas)
        if no_achado or via_apoio or (d.get('motivo') and d.get('contraprova')):
            continue
        if p.get('documento') and p.get('destrava') and p.get('fontes_lidas') and p.get('trabalho_local_esgotado') is True:
            continue
        falhas.append(f'indício {i} sem destino (achado que o cite, descarte com motivo e contraprova, ou pendência externa completa)')
    fam = julg.get('familias') or {}
    for f in t.escopo['familias']:
        if not (fam.get(f) or {}).get('estado'):
            falhas.append(f'família {f} sem estado (familias.{f}.estado)')
    for p in t.escopo['teses']:
        if not ((ck.get(p) or {}).get('estado') or _cita(rec, p)):
            falhas.append(f'tese obrigatória {p} sem conclusão (checklist.pontos.{p} ou achado que a cite)')
    transferidos = {p for p, d in _dono_checklist(tr).items() if d != t.id} if t.escopo.get('pontos') else set()
    for p in t.escopo.get('pontos', []):
        if p in transferidos:
            continue
        if not (ck.get(p) or {}).get('estado'):
            falhas.append(f'ponto do checklist {p} sem conclusão (checklist.pontos.{p}: estado, resultado, fato, fundamento, fontes)')
    # Frente declarada com consulta (e que não nasce de achado) vira o ponto FRENTE_<chave> no roteiro do motor
    # (recibos_checklist.roteiro). Sem conclusão no checklist, o motor procura a consulta no inventário e, se ela é de
    # apoio (AP_), deixa o ponto aberto: o 94 da 451 (25/11/2026) parou assim.
    for f in julg.get('frentes') or []:
        if isinstance(f, dict) and f.get('chave') and f.get('consulta') and (f.get('origem') or {}).get('tipo') != 'achado':
            p = 'FRENTE_' + f['chave']
            if not (ck.get(p) or {}).get('estado'):
                falhas.append(f'frente {f["chave"]} sem conclusão do ponto {p} no checklist.json (o motor cria esse ponto '
                              'para toda frente com consulta; use o mesmo formato das outras FRENTE_ da saída)')
    # "parcial" é trabalho local pendente (contratos.md §1); documento externo vai na família (pendente_prova), no achado
    # (apresentacao.documentos) e nas limitações. Na 414, 5 parciais por documento travaram o fechamento.
    for c, e in inv.items():
        if (e or {}).get('estado') == 'parcial':
            falhas.append(f'consulta {c} "parcial": parcial é trabalho local pendente — termine o trabalho local; o documento '
                          'externo vai em familias.<ID>.pendente_prova, em apresentacao.documentos e nas limitacoes')
    falhas += _checar_teses_juridicas(tr, t, ck, rec)
    falhas += _checar_sustentacao(tr, t, julg, rec, chamadas)
    falhas += _checar_familias_cruzadas(tr, t, julg)
    falhas += _checar_fontes_checklist(tr, ck)
    falhas += _checar_destinos(t, resumo, rec, julg)
    if TESTAR_NO_ACEITE or _validar_contrato is not _validar_contrato_real:
        falhas += [f'contrato do motor: {m}' for m in _validar_contrato(tr, t)]
    falhas += _checar_linguagem_cliente(tr, t, julg)    # depois do contrato: usa o _teste/achados.json atualizado
    falhas += _checar_escrita_fora(tr, t)
    extra = FRENTES_EXTRA.get(t.frente)
    if extra:
        falhas += extra(tr)
    return falhas


def _secoes(txt: str) -> dict:
    partes, atual = {}, None
    for linha in txt.splitlines():
        m = re.match(r'^##\s+(.+?)\s*$', linha)
        if m:
            atual = m[1]
            partes[atual] = []
        elif atual:
            partes[atual].append(linha)
    return {k: '\n'.join(v) for k, v in partes.items()}


def _hipoteses(plano: str) -> list:
    sec = _secoes(plano).get('Hipóteses', plano)
    return re.findall(r'^\s*[-*]?\s*(H\d+)[.:)]', sec, re.M)


def _itens_universo(u: dict, com_pontos=False):
    """Itens do universo. O plano (06) cita consultas, indícios, famílias e teses; os pontos do checklist (granulares)
    são distribuídos pelos tickets no 07 (tickets.py distribuir-pontos) e cobrados ali."""
    for cat in ('consultas', 'indicios', 'familias', 'teses') + (('pontos',) if com_pontos else ()):
        for item in u.get(cat, []):
            yield cat, item


def _destino_do_plano(tr: Tracker, cat: str, item: str) -> bool:
    s = tr.saida('06')
    j = _ler_json(s / 'julgamento.json', {}) or {}
    if cat == 'consultas':
        return bool(((j.get('consultas_inventario') or {}).get(item) or {}).get('estado'))
    if cat == 'familias':
        return bool(((j.get('familias') or {}).get(item) or {}).get('estado'))
    if cat == 'indicios':
        return item in (j.get('indicios_descartados') or {}) or item in (j.get('indicios_pendentes') or {})
    ck = (_ler_json(s / 'checklist.json', {}) or {}).get('pontos') or {}
    return bool((ck.get(item) or {}).get('estado'))


def _fechamento_ok(tr: Tracker, depois_de: Path | None = None) -> list:
    reg = _ler_json(tr.base / 'fechamento.json', None)
    if not reg:
        return ['fechamento.json ausente: o fechamento não rodou']
    res = reg.get('resultado') or {}
    if res.get('codigo') != 0:
        return [f"fechamento com código {res.get('codigo')}: {str(res.get('mensagem', ''))[:300]}"]
    if '--validar-so' in str(res.get('mensagem', '')):
        return ['o último fechamento foi só validação; o motor não rodou']
    if depois_de and depois_de.is_file() and (tr.base / 'fechamento.json').stat().st_mtime < depois_de.stat().st_mtime:
        return [f'o fechamento é anterior a {depois_de.name}: rode de novo depois da correção']
    return []


def _juncao_atual(tr: Tracker) -> list:
    """A junção (ticket 90) tem de ser mais nova que toda saída de ticket; senão o motor valida um julgamento velho
    (teste real da 414: a junção falhou por conflito e o 90 fechou sobre a especificação anterior)."""
    jj = tr.raiz / 'juntar.json'
    if not jj.is_file():
        return ['a junção nunca rodou: rode tickets.py juntar']
    lidos = ('julgamento.json', 'recortes.py', 'checklist.json', 'aprendizado.json')     # só o que a junção lê
    saidas = [p for p in tr.saidas.glob('*/*') if p.is_file() and p.name in lidos] if tr.saidas.is_dir() else []
    # 2.2.17 (454): o papel de trabalho (saidas/NN/papeis) é fonte do motor; a frente 15 corrigiu o papel e o pacote
    # ficou velho (a junção não reabriu)
    # só de produtor (abaixo de 90): a pasta papeis do 98 guarda a planilha montada e notas, que são saída (2.2.20, 453)
    saidas += [p for p in tr.saidas.glob('*/papeis/*') if p.is_file() and not p.name.startswith('~$')
               and p.parent.parent.name.isdigit() and int(p.parent.parent.name) < FECHAMENTO_MIN] \
        if tr.saidas.is_dir() else []
    if saidas and max(p.stat().st_mtime for p in saidas) > jj.stat().st_mtime:
        return ['há saída de ticket alterada depois da última junção: rode tickets.py juntar de novo']
    return []


def _aceite_fixo(tr: Tracker, t: Ticket) -> list:
    if t.id in ('04', '05'):
        dados = _ler_json(tr.saida(t.id) / 'julgamento.json', {}) or {}
        produto = dados.get('perfil' if t.id == '04' else 'escopo')
        if isinstance(produto, dict) and 'preparacao_documental' in produto:
            from preparar_contexto import conferir
            try:
                conferir(tr.an.parent.parent)
            except Exception as erro:
                return [f'Preparação documental incompleta ou divergente em {t.id}: {erro}']
            return [f'Preparação documental de {t.id} conferida. Falta julgamento tributário fundamentado.']
    nn, f = t.id, []
    lim = (_ler_json(tr.saida(nn) / 'julgamento.json', {}) or {}).get('limitacoes') or []
    if nn == '01':
        for p in (tr.raiz.parent.parent / 'docs' / 'agents' / 'issue-tracker.md', tr.raiz.parent.parent / 'docs' / 'agents' / 'domain.md'):
            if not p.is_file():
                f.append(f'{p.name} ausente: o setup do Matt não rodou na pasta 2. Diagnóstico')
        cl = tr.raiz.parent.parent / 'CLAUDE.md'
        if not (cl.is_file() and '## Agent skills' in cl.read_text(encoding='utf-8')):
            f.append('CLAUDE.md do cliente sem o bloco "## Agent skills"')
        dec = tr.raiz / 'decisoes.md'
        txt = _sem_acento(dec.read_text(encoding='utf-8')) if dec.is_file() else ''
        for k in ('alcance', 'modelo'):
            if k not in txt:
                f.append(f'decisoes.md sem "{k}"')
    elif nn == '02':
        f1 = _ler_json(tr.base / 'f1.json', None)
        if f1 is None:
            f.append('f1.json ausente: rode rodar_f1.py antes da preparação (confere consulta bruta e o F1 do BAT)')
        else:
            texto_lim = ' '.join(str(x) for x in lim)
            for c in f1.get('brutas') or []:
                if not re.search(r'(?<!\d)' + re.escape(c) + r'(?!\d)', texto_lim):
                    f.append(f'consulta {c} continua bruta depois do F1 e não está nas limitações da saída')
        prep = tr.base / 'PREPARACAO.md'
        if not prep.is_file():
            f.append('PREPARACAO.md ausente: a preparação não rodou')
        else:
            erros = prep.read_text(encoding='utf-8').count('[ERRO]')
            if erros > len(lim):
                f.append(f'{erros} erro(s) na preparação e {len(lim)} limitação(ões) registrada(s) na saída')
    elif nn == '03':
        if not (tr.an / 'inventario.md').is_file():
            f.append('inventario.md ausente')
        presentes = {m[1] for p in tr.d.glob('*.xlsx') if (m := re.match(r'^(\d{3})\b', p.name))}
        for c in ('098', '100', '101'):
            if c not in presentes and not any(c in str(x) for x in lim):
                f.append(f'papel {c} da Central ausente e sem limitação registrada')
    elif nn == '04':
        g = tr.raiz.parent.parent / 'GLOSSARY.md'
        if not (g.is_file() and g.read_text(encoding='utf-8').strip()):
            f.append('GLOSSARY.md do cliente ausente ou vazio')
        ctx = tr.an / 'contexto.md'
        txt = _sem_acento(ctx.read_text(encoding='utf-8')) if ctx.is_file() else ''
        if not txt:
            f.append('contexto.md ausente (passo 0 de atividade.md)')
        else:
            for termo, nome in (('cnae', 'CNAE'), ('tomador', 'tomadores'), ('cenario', 'cenários setoriais'),
                                ('nao aplicad', 'cenários não aplicados'), ('0140', 'estabelecimentos confirmados no SPED (0140)')):
                if termo not in txt:
                    f.append(f'contexto.md sem {nome}')
        if not (_ler_json(tr.saida(nn) / 'julgamento.json', {}) or {}).get('perfil'):
            f.append('perfil não gravado no julgamento da saída')
    elif nn == '05':
        adrs = ' '.join(_sem_acento(p.read_text(encoding='utf-8')) for p in (tr.raiz.parent.parent / 'docs' / 'adr').glob('*.md'))
        for termos, nome in ((('regime',), 'regime'), (('forma de tributacao', 'lucro real', 'lucro presumido'), 'forma de tributação'),
                             (('corte', '5 anos', 'cinco anos'), 'corte de 5 anos'), (('situacao fiscal',), 'Situação Fiscal')):
            if not any(t in adrs for t in termos):
                f.append(f'nenhuma ADR de {nome} em docs/adr/')
        if not (_ler_json(tr.saida(nn) / 'julgamento.json', {}) or {}).get('escopo'):
            f.append('escopo não gravado no julgamento da saída')
    elif nn == '06':
        p = tr.raiz / 'plano.md'
        txt = p.read_text(encoding='utf-8') if p.is_file() else ''
        if not txt:
            return ['plano.md ausente']
        sec = _secoes(txt)
        f += [f'plano.md sem a seção "## {s}"' for s in SECOES_PLANO if s not in sec]
        if not _hipoteses(txt):
            f.append('plano.md sem hipóteses numeradas (H1., H2., ...)')
        f += [f'{cat[:-1]} {item} não aparece no plano' for cat, item in _itens_universo(universo(tr.cli)) if not _cita(txt, item)]
    elif nn == '07':
        try:
            tr.validar_grafo()
        except ErroTicket as erro:
            f.append(str(erro))
        frentes = tr.frentes()
        if not frentes:
            f.append('nenhum ticket de frente (10 a 79)')
        cobertos = {c: set() for c in ('consultas', 'indicios', 'familias', 'teses', 'pontos', 'hipoteses')}
        for fr in frentes:
            for c in cobertos:
                cobertos[c] |= set(fr.escopo[c])
        # Consulta, família, tese e ponto têm um dono só: dois donos gravam valores diferentes e a junção recusa no fim.
        for cat in ('consultas', 'familias', 'teses', 'pontos'):
            donos = {}
            for fr in frentes:
                for item in fr.escopo[cat]:
                    donos.setdefault(item, []).append(fr.id)
            f += [f'{cat[:-1]} {i} no escopo de mais de uma frente ({", ".join(d)}): deixe um dono' for i, d in donos.items() if len(d) > 1]
        plano = (tr.raiz / 'plano.md').read_text(encoding='utf-8') if (tr.raiz / 'plano.md').is_file() else ''
        f += [f'hipótese {h} sem ticket' for h in _hipoteses(plano) if h not in cobertos['hipoteses']]
        for cat, item in _itens_universo(universo(tr.cli), com_pontos=True):
            if item not in cobertos[cat] and not _destino_do_plano(tr, cat, item):
                f.append(f'{cat[:-1]} {item} sem ticket e sem destino gravado pelo plano (06)')
    elif nn == '80':
        resumo = tr.saida(nn) / 'resumo.md'
        sec = _secoes(resumo.read_text(encoding='utf-8')) if resumo.is_file() else {}
        for s in SECOES_80:
            if not sec.get(s, '').strip():
                f.append(f'resumo da investigação aberta sem a seção "## {s}" preenchida')
    elif nn == '81':
        painel = (_ler_json(tr.saida(nn) / 'julgamento.json', {}) or {}).get('painel') or {}
        if not isinstance(painel.get('estrategia_tributos'), list):
            f.append('painel.estrategia_tributos ausente no julgamento da saída')
        else:
            resumo81 = tr.saida(nn) / 'resumo.md'
            f += _checar_insumo_atual(tr, t, json.dumps(painel.get('estrategia_tributos'), ensure_ascii=False) + (
                resumo81.read_text(encoding='utf-8') if resumo81.is_file() else ''))
    elif nn == '90':
        f += _juncao_atual(tr)
        for n in ('julgamento.json', 'recortes.py', 'checklist_conclusoes.json', 'especificacao.json'):
            if not (tr.an / n).is_file():
                f.append(f'{n} ausente: rode a junção')
        if not f:
            # Validador do motor sobre uma CÓPIA da especificação com saída em .scratch: não regrava o registro do motor
            # (na 414, fechar --validar-so no aceite forçava nova execução completa).
            import os
            pasta = tr.raiz / '_validacao90'
            pasta.mkdir(parents=True, exist_ok=True)
            pasta = pasta.resolve()          # 2.3.0 (112): S: × \\TRUENAS — relpath exige o mesmo "mount" nos dois lados
            spec = _ler_json(tr.an / 'especificacao.json', {}) or {}
            raiz = (tr.an / spec.get('raiz_cliente', '.')).resolve()      # recortes e saida são relativos à raiz
            spec['raiz_cliente'] = Path(os.path.relpath(raiz, pasta)).as_posix()
            spec['saida'] = (pasta / 'saida').resolve().relative_to(raiz).as_posix()
            arq = pasta / 'especificacao.json'
            _gravar(arq, json.dumps(spec, ensure_ascii=False, indent=1))
            r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AQUI / 'validar_especificacao.py'), str(arq),
                                '--json', str(pasta / 'validacao.json')], capture_output=True, text=True, encoding='utf-8',
                               errors='replace', stdin=subprocess.DEVNULL)
            if r.returncode != 0:
                its = C.itens_validacao(_ler_json(pasta / 'validacao.json', {}) or {})
                if its:              # cada erro e pendência inteiro, com tipo e chave (os avisos não entram)
                    f += [f"validação prévia: [{i['nivel'].upper()}] {i['mensagem']}" for i in its]
                else:
                    f.append(f'validação prévia reprovou (código {r.returncode}) sem lista estruturada: '
                             f'{(r.stdout + r.stderr)[:1500]}')
    elif nn == '91':
        f += _fechamento_ok(tr)
    elif nn == '92':
        p = tr.raiz / 'revisao.md'
        txt92 = p.read_text(encoding='utf-8') if p.is_file() else ''
        sec = _secoes(txt92)
        f += [f'revisao.md sem a seção "## {s}"' for s in ('Regras', 'Plano', 'Assertividade') if s not in sec]
        f += _checar_rv_unicos(txt92)
        if (tr.saida(nn) / '_insumo.json').is_file():          # só com a lista do claim (2.2.13): sem heurística
            f += _checar_insumo_atual(tr, t, txt92)
        # P0-2 (2.3.16): o eixo Assertividade examina cada achado material nas dez dimensões, com a fonte consultada
        import revisao_tributaria as RT
        import encerramento
        # P0-13: o pacote revisado é o mais recente do 91; pacote_final exige revisão registrada e, na primeira rodada,
        # devolvia None: o gate não rodava e o 92 passava sem exame (achado na validação da auditoria, 449)
        pac = encerramento.pacote_mais_recente(tr.an)
        if pac is None or not (pac / 'achados.json').is_file():
            f.append('92 sem pacote do 91 para revisar (Execucoes PF/diagnosticos/*/achados.json)')
        if pac is not None and (pac / 'achados.json').is_file():
            reg = _ler_json(pac / 'achados.json', {}) or {}
            import auditoria as AUD
            res = {d: _ler_json(tr.saida('92') / f'auditoria_{d}.json', None) for d in AUD.DOMINIOS}
            res = {d: r for d, r in res.items() if r is not None}
            if res:
                # P0-13: auditoria por tributo, conferida de forma determinística (cobertura, reconstrução, fontes abertas,
                # coerência entre valor, classe e veredito, ausências examinadas)
                mats = AUD.materiais(reg.get('achados') or [], MATERIALIDADE)
                for d in sorted({AUD.dominio(a) for a in mats}):
                    r = res.get(d)
                    if not isinstance(r, dict):
                        f.append(f'AUDITORIA_AUSENTE: domínio {d} sem saidas/92/auditoria_{d}.json')
                        continue
                    r.setdefault('dominio', d)
                    acesso = _ler_json(tr.saida('92') / f'acesso_{d}.json', None)
                    f += AUD.conferir(tr.cli, [a for a in mats if AUD.dominio(a) == d], r,
                                      set(acesso) if isinstance(acesso, list) else None)
            else:
                ass = tr.saida('92') / 'Assertividade.md'
                txt_a = ass.read_text(encoding='utf-8') if ass.is_file() else sec.get('Assertividade', '')
                f += RT.conferir_assertividade(txt_a, reg.get('achados') or [], MATERIALIDADE)
    elif nn == '93':
        f += _checar_verificacao_93(tr)
        rv = tr.raiz / 'revisao.md'
        txt = rv.read_text(encoding='utf-8') if rv.is_file() else ''
        resumo = tr.saida(nn) / 'resumo.md'
        rtxt = resumo.read_text(encoding='utf-8') if resumo.is_file() else ''
        bloqueio = _ler_json(tr.saida(nn) / 'bloqueio-aprovacao.json', {}) or {}
        import auditoria_pareto as AP
        escopo = AP.apontamentos(tr)
        divergentes = {r.get('id') for r in bloqueio.get('bloqueios') or [] if r.get('estado') == 'divergencia'
                       and AP.vigente(tr, escopo.get(r.get('id')), r)}
        verificados = AP.verificados(tr, (_ler_json(tr.saida(nn) / 'verificacao.json', {}) or {}).get('itens') or {}, escopo)
        for n in re.findall(r'(RV-[A-Z]?\d+)\s*\[(?:Alto|Médio|Medio)\]', txt):   # RV-1, RV-R1 (Regras), RV-P1 (Plano)
            if (n in divergentes and (verificados.get(n) or {}).get('estado') == 'divergencia') or (
                    (verificados.get(n) or {}).get('estado') == 'pendencia_externa' and
                    (verificados.get(n) or {}).get('falta')):
                continue
            linhas = [ln for ln in rtxt.splitlines() if _cita(ln, n)]
            if not any(re.search(r'resolvido|não procede:|nao procede:', ln, re.I) for ln in linhas):
                f.append(f'{n} (Alto/Médio) sem "resolvido" ou "não procede:" no resumo da correção')
        for x in tr.tickets():
            if 4 <= int(x.id) <= 81 and x.id not in ('06', '07'):
                f += [f'ticket {x.id} deixou de passar no aceite: {m}' for m in aceite(tr.cli, x.id).falhas]
    elif nn == '94':
        f += _fechamento_ok(tr, depois_de=tr.saida('93') / 'resumo.md')
        jj = tr.raiz / 'juntar.json'
        f += _juncao_atual(tr)
        if not f and (tr.base / 'fechamento.json').is_file() and (tr.base / 'fechamento.json').stat().st_mtime < jj.stat().st_mtime:
            f.append('o fechamento é anterior à última junção: rode o fechamento de novo')
    elif nn in ('95', '96', '98'):
        f += _depois_do_fechamento(tr, nn)
    if nn == '95':
        if not any(p.is_file() for p in (tr.raiz / 'pedido-documentos.md', tr.saida('95') / 'pedido-documentos.md')):
            f.append('pedido-documentos.md ausente (escreva "sem pendência externa" se não houver)')
        f += _checar_pacote_citado(tr, [tr.raiz / 'pedido-documentos.md', tr.saida('95') / 'pedido-documentos.md'],
                                   'pedido-documentos.md')
    elif nn == '96':
        e = tr.raiz / 'entrega.md'
        if not (e.is_file() and 'Conferido por:' in e.read_text(encoding='utf-8')):
            f.append('entrega.md sem "Conferido por:"')
        if not (tr.an / 'abrir_pf.cmd').is_file():
            f.append('abrir_pf.cmd ausente: o fechamento não gravou o lançador do PF')
        f += _checar_pacote_citado(tr, [e], 'entrega.md')
        f += checar_assinatura_96(tr)
        f += [f'memória: {m}' for m in (recompor_96(tr).get('memorias') or {}).get('problemas') or []]
    elif nn == '97':
        m = tr.an / 'melhorias.md'
        if not (m.is_file() and '## Retro' in m.read_text(encoding='utf-8')):
            f.append('melhorias.md sem a seção "## Retro"')
    elif nn == '98':
        # 2.2.13: o 98 só fecha com o Sumário, as evidências e o e-mail do pacote final comprovados (encerramento.py);
        # pendência externa (parceiro, documento) não reprova, fica registrada
        sys.path.insert(0, str(AQUI))
        import encerramento
        try:
            ent = encerramento.verificar(tr.cli, 'sumario', exigir_98=False)   # 2.3.12: sem circularidade
        except Exception as erro:            # noqa: BLE001 — erro do verificador reprova, não derruba o supervisor
            ent = {k: {'ok': False, 'evidencia': f'verificador do encerramento falhou: {type(erro).__name__}: {erro}'}
                   for k in ('sumario', 'evidencias', 'email')}
        for k in ('sumario', 'evidencias', 'email'):
            x = ent.get(k) or {}
            if not x.get('ok'):
                f.append(f'{k}: {x.get("evidencia")}' + (f' — {"; ".join(map(str, x.get("detalhe") or []))[:600]}'
                                                         if x.get('detalhe') else ''))
        c = tr.saida(nn) / 'conferencia.txt'
        txt = c.read_text(encoding='utf-8') if c.is_file() else ''
        if 'saida=0' not in txt.replace(' ', ''):
            f.append('conferencia.txt sem a saída do conferir_entrega.py com "saida=0"')
        f += _checar_prazos_no_email(tr)
        emails = sorted(tr.an.parent.glob('E-mail Diagnóstico*.md'))
        rec98 = recompor_96(tr)
        if emails:                       # 2.3.7 (112): prazo do e-mail também tem item da carteira com valor
            f += [f'e-mail: {m}' for m in checar_prazos_entrega(emails[-1].read_text(encoding='utf-8'), rec98, com_ids=False)]
        res98 = tr.saida(nn) / 'resumo.md'
        if res98.is_file():              # 2.3.9 (112): o resumo do 98 copiou a agenda de prazos de uma rodada anterior
            f += [f'resumo do 98: {m}' for m in checar_prazos_entrega(res98.read_text(encoding='utf-8'), rec98, com_ids=False)]
        f += _checar_pacote_citado(tr, [c, tr.saida(nn) / 'resumo.md'], 'conferência do 98 (conferencia.txt ou resumo.md)')
        f += _checar_anexos_citados(tr)
        f += _checar_texto_interno(tr)
    return f


# Texto de bastidor que não pode chegar ao cliente (na 451: "Triagem do motor" na aba Oportunidades e Riscos e
# "decisão do Diego" no Sumário). A assinatura com o nome do Diego é legítima; o padrão pega o Diego como agente.
from conferir_entrega import TEXTO_INTERNO  # noqa: E402  (2.3.11: uma lista só, também na linguagem ao cliente)
# Abas do modelo que não são texto do diagnóstico (catálogo e instruções do modelo da planilha).
ABAS_DO_MODELO = ('Catálogo', 'Catalogo', 'Instruções', 'Instrucoes')


def _apresentacao_atual(tr):
    """Planilha apresentada da versão mais recente (apresentar.py grava em Execucoes PF/apresentacoes/<versão>/<id>/)."""
    pastas = sorted((tr.an / 'Execucoes PF' / 'apresentacoes').glob('*'))
    for v in reversed(pastas):
        arqs = sorted(v.glob('*/*.xls*'), key=lambda p: p.stat().st_mtime)
        if arqs:
            return arqs[-1]
    return None


def _abas_planilha(arq) -> dict:
    try:
        import warnings
        import openpyxl
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)
        return {ws.title: ws for ws in wb.worksheets}
    except Exception as erro:
        print(f'[AVISO] abas indisponíveis para conferência: {type(erro).__name__}', file=sys.stderr)
        return {}


def _email_md(tr):
    emails = sorted(tr.an.parent.glob('E-mail Diagnóstico*.md'))
    return emails[-1] if emails else None


def _checar_anexos_citados(tr) -> list:
    """O e-mail só cita documento que existe. Na 451 o e-mail anunciou Sumário Executivo e Termo de Autorização, que o
    modelo Pool não gera (a entrega é a Planilha de Cálculo com as abas de evidência)."""
    em = _email_md(tr)
    if em is None:
        return []
    txt = em.read_text(encoding='utf-8')
    plan = _apresentacao_atual(tr)
    abas = set(_abas_planilha(plan)) if plan else set()
    diag = tr.an.parent

    def existe_arquivo(padrao):
        return any(p for p in diag.rglob(padrao) if 'PRELIMINAR' not in p.name.upper() and 'BAK' not in p.parts)

    falhas = []
    if re.search(r'Sum[áa]rio Executivo', txt, re.I) and not (
            any(re.search(r'sum[áa]rio', a, re.I) for a in abas) or existe_arquivo('*Sum*rio Executivo*')):
        falhas.append('e-mail cita o Sumário Executivo, que não foi gerado (nem arquivo nem aba na planilha apresentada): '
                      'cite o documento que existe ou gere o Sumário')
    if re.search(r'Termo de Autoriza', txt, re.I) and not (
            any(re.search(r'termo', a, re.I) for a in abas) or existe_arquivo('*Termo*Autoriza*')):
        falhas.append('e-mail cita o Termo de Autorização, que não foi gerado (nem arquivo nem aba na planilha '
                      'apresentada): cite o documento que existe ou gere o Termo')
    if re.search(r'\bplanilha\b', txt, re.I) and plan is None:
        falhas.append('e-mail cita a planilha, mas não há planilha apresentada em Execucoes PF/apresentacoes')
    return falhas


def _tabela_memoria(ws):
    """(linha do cabeçalho, última linha) da tabela de linhas da aba de memória: o cabeçalho tem colunas "(fórmula)"; a
    tabela vai até a primeira linha vazia na coluna A."""
    linhas = list(ws.iter_rows(min_row=1, max_row=min(ws.max_row or 0, 400), max_col=60, values_only=True))
    cab = next((i for i, r in enumerate(linhas, start=1) if any(str(v or '').endswith('(fórmula)') for v in r)), None)
    if not cab:
        return None, None
    fim = cab
    for i, r in enumerate(ws.iter_rows(min_row=cab + 1, max_col=1, values_only=True), start=cab + 1):
        if r[0] in (None, ''):
            break
        fim = i
    return cab, fim


def _checar_texto_interno(tr) -> list:
    """Nenhum texto de bastidor no e-mail nem nas abas do diagnóstico da planilha apresentada."""
    falhas = []
    em = _email_md(tr)
    if em is not None:
        for m in TEXTO_INTERNO.finditer(em.read_text(encoding='utf-8')):
            falhas.append(f'texto interno no e-mail: "{m.group(0)}" — reescreva para o cliente')
            break
    plan = _apresentacao_atual(tr)
    for nome, ws in (_abas_planilha(plan).items() if plan else []):
        if nome in ABAS_DO_MODELO:
            continue
        achou = None
        # 2.3.16 (caso de referência): na aba de memória, as linhas da tabela são dados da fonte (descrição de item, histórico;
        # "MICRO RV-163" é nome de produto); a checagem vale para o texto da memória, não para os dados
        cab, fim = (_tabela_memoria(ws) if str(nome).startswith('Mem ') else (None, None))
        for n_l, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if cab and cab < n_l <= fim:
                continue
            for v in row:
                if isinstance(v, str):
                    m = TEXTO_INTERNO.search(v)
                    if m:
                        achou = (m.group(0), v[max(0, m.start() - 60):m.end() + 60].replace('\n', ' '))
                        break
            if achou:
                break
        if achou:
            falhas.append(f'texto interno na aba "{nome}" da planilha apresentada: "{achou[0]}" em "…{achou[1]}…" — '
                          'corrija no layout (layout_manual) e apresente de novo')
    return falhas


def _depois_do_fechamento(tr, nn) -> list:
    """Entrega feita sobre a versão final: pedido (95), entrega (96) e conferência do Sumário/e-mail (98) mais novos que
    o fechamento; a conferência do 98 também mais nova que o pedido e a entrega. Na correção da 451 o 95 citava o pacote
    anterior porque o fechamento rodou de novo e o aceite do 95 não olhava a data."""
    fech = tr.base / 'fechamento.json'
    if not fech.is_file():
        return []
    arq = {'95': [tr.saida('95') / 'pedido-documentos.md', tr.raiz / 'pedido-documentos.md'],
           '96': [tr.raiz / 'entrega.md'], '98': [tr.saida('98') / 'conferencia.txt']}[nn]
    arq = [p for p in arq if p.is_file()]
    if not arq:
        return []
    feito = max(p.stat().st_mtime for p in arq)
    antes = [fech] + ([p for p in (tr.saida('95') / 'pedido-documentos.md', tr.raiz / 'entrega.md') if p.is_file()]
                      if nn == '98' else [])
    velhos = [p.name for p in antes if p.stat().st_mtime > feito]
    return [f'{arq[0].name} é anterior a {", ".join(velhos)}: refaça sobre a versão final'] if velhos else []


PRAZO_PROXIMO_DIAS = 90
VERIFICACAO_OK = ('resolvido', 'nao_procede', 'pendencia_externa', 'divergencia')   # P0-13: divergência após 2 rodadas


def _checar_verificacao_93(tr) -> list:
    """O auditor devolve os apontamentos e verifica a resolução. Cada RV Alto/Médio da revisão (inclusive os da
    Assertividade, que recalcula números, prazos e classificação a partir da fonte) precisa de veredito do verificador
    em saidas/93/verificacao.json: resolvido, nao_procede (motivo aceito pelo verificador) ou pendencia_externa (com o
    documento). O verificador não pode ser o agente que corrigiu. Erro material conhecido não fica para o Diego."""
    rv = tr.raiz / 'revisao.md'
    txt = rv.read_text(encoding='utf-8') if rv.is_file() else ''
    exigidos = sorted(set(re.findall(r'(RV-[A-Z]?\d+)\s*\[(?:Alto|Médio|Medio)\]', txt)))
    if not exigidos:
        return []
    v = _ler_json(tr.saida('93') / 'verificacao.json', None)
    if not isinstance(v, dict):
        return ['saidas/93/verificacao.json ausente: o auditor (agente que não corrigiu) verifica cada RV Alto/Médio']
    falhas = []
    corretor = {e.get('agente') for e in _eventos(tr, '93') if e.get('para') == 'claimed'} - {'', None}
    if not v.get('verificador') or v.get('verificador') in corretor:
        falhas.append('verificacao.json sem "verificador" independente (não pode ser o agente que corrigiu o 93)')
    import auditoria_pareto as AP
    itens = AP.verificados(tr, v.get('itens') or {})
    for eixo, n in _rvs_por_eixo(txt):
        e = itens.get(n, {})
        if e.get('estado') not in VERIFICACAO_OK or not str(e.get('evidencia') or '').strip():
            falhas.append(f'{n} ({eixo}): verificador não confirmou a resolução ({e.get("estado") or "sem veredito"}); '
                          f'{str(e.get("falta") or "").strip() or "corrija e peça nova verificação"}')
    return falhas


def _rvs_por_eixo(txt: str) -> list:
    """[(eixo, RV)] dos apontamentos Alto/Médio, pela seção da revisão (Regras, Plano, Assertividade)."""
    out, eixo = [], ''
    for linha in txt.splitlines():
        m = re.match(r'^#{1,3}\s+(Regras|Plano|Assertividade)\b', linha)     # subseções numeradas ficam no eixo
        if m:
            eixo = m[1]
            continue
        for n in re.findall(r'(RV-[A-Z]?\d+)\s*\[(?:Alto|Médio|Medio)\]', linha):
            if (eixo, n) not in out:
                out.append((eixo, n))
    if not out:
        out = [('', n) for n in sorted(set(re.findall(r'(RV-[A-Z]?\d+)\s*\[(?:Alto|Médio|Medio)\]', txt)))]
    return out


def _checar_rv_unicos(txt: str) -> list:
    """2.3.0 (449): cada eixo numera os próprios apontamentos (RV-R*, RV-P*, RV-A*); o mesmo id em dois eixos deixa o
    verificador sem como dar veredito."""
    vistos, f = {}, []
    for eixo, n in _rvs_por_eixo(txt):
        if n in vistos and vistos[n] != eixo:
            f.append(f'{n} aparece em {vistos[n]} e em {eixo}: numere por eixo (Regras RV-R*, Plano RV-P*, '
                     'Assertividade RV-A*)')
        vistos.setdefault(n, eixo)
    return f


def _eventos(tr, nn) -> list:
    p = tr.raiz / 'eventos.jsonl'
    if not p.is_file():
        return []
    out = []
    for ln in p.read_text(encoding='utf-8').splitlines():
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if e.get('ticket') == nn:
            out.append(e)
    return out


def _checar_prazos_no_email(tr) -> list:
    """Prescrição próxima precisa chegar ao cliente. O motor põe item sem perspectiva de uso em "monitoramento" e o
    Sumário mostra "prazo não demonstrado" mesmo com prescrição em dias (homologação 451: 30/11/2026 a 5 dias da
    análise, e-mail só com 31/12/2026). O aceite lê a carteira do pacote mais recente e exige no e-mail cada data
    limite que vence em até PRAZO_PROXIMO_DIAS da data da análise."""
    pacotes = sorted((tr.an / 'Execucoes PF' / 'diagnosticos').glob('*/carteira.json'))
    if not pacotes:
        return []
    cart = json.loads(pacotes[-1].read_text(encoding='utf-8'))
    try:
        base = _dt.date.fromisoformat(str(cart.get('data_analise'))[:10])
    except ValueError:
        base = _dt.date.today()
    prazos = {}
    for it in cart.get('itens') or []:
        lim = (it.get('prescricao') or {}).get('data_limite')
        try:
            d = _dt.date.fromisoformat(str(lim)[:10])
        except ValueError:
            continue
        if 0 <= (d - base).days <= PRAZO_PROXIMO_DIAS:
            prazos.setdefault(d, []).append(it.get('id'))
    if not prazos:
        return []
    emails = sorted(tr.an.parent.glob('E-mail Diagnóstico*.md'))
    if not emails:
        return [f'e-mail do diagnóstico (2. Diagnóstico/E-mail Diagnóstico*.md) ausente; a carteira tem prazo em até '
                f'{PRAZO_PROXIMO_DIAS} dias']
    txt = emails[-1].read_text(encoding='utf-8')
    return [f'e-mail não cita o prazo {d:%d/%m/%Y} ({", ".join(ids)}; vence em {(d - base).days} dias da análise): '
            f'ponha a data e o que fazer até ela' for d, ids in sorted(prazos.items()) if f'{d:%d/%m/%Y}' not in txt]


def _sha_arquivos(*arqs) -> str:
    h = hashlib.sha256()
    for a in arqs:
        h.update(Path(a).read_bytes() if Path(a).is_file() else b'-')
    return h.hexdigest()


def _reais(v) -> str:
    from decimal import Decimal
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def recompor_96(tr: Tracker, *, conferido=None) -> dict:
    """Recomposição independente da entrega pelo pacote final (2.3.0; 112: o conferente só comparou a soma com o
    resumo do motor e assinou o total errado): totais pela totalização única (bruto, ajustes de sobreposição, líquido),
    estado dos achados, confirmado × estimado, impedidos e monetização da carteira."""
    sys.path.insert(0, str(AQUI))
    import encerramento
    import totalizacao
    from levantamento import achado_impedido
    pac = encerramento.pacote_final(tr.an)
    if pac is None:
        return {'pacote': None}
    reg = _ler_json(pac / 'achados.json', {}) or {}
    cart = _ler_json(pac / 'carteira.json', {}) or {}
    ach = reg.get('achados') or []
    vivos = [a for a in ach if a['status'] != 'cancelado' and not achado_impedido(a)]
    tz = reg.get('totalizacao') or {t: {
        'confirmado': totalizacao.totalizar([a for a in vivos if a['tipo'] == t and a['status'] == 'aprovado']),
        'estimado': totalizacao.totalizar([a for a in vivos if a['tipo'] == t and a['status'] == 'pendente'
                                          and (a.get('apresentacao') or {}).get('classe') == 'estimada'])}
        for t in ('Oportunidade', 'Risco')}
    estados = {}
    for a in ach:
        k = f"{a['tipo']} · {a['status']}" + (' · impedido' if achado_impedido(a) else '')
        estados[k] = estados.get(k, 0) + 1
    t = cart.get('totais') or {}
    obrig = []
    for tipo, g in tz.items():
        for cl, x in g.items():
            if x.get('quantidade') and x.get('liquido'):
                obrig.append({'grupo': f'{tipo} {cl} líquido', 'valor': _reais(x['liquido']),
                              'bruto': _reais(x['bruto']), 'ajustes': x.get('ajustes') or []})
            # P1-25: o risco sem exposição de caixa sai da soma, mas a entrega o mostra à parte, com o valor
            for s in x.get('fora_da_soma') or []:
                obrig.append({'grupo': f'{tipo} {cl} fora da soma (sem exposição de caixa) {s["id"]}',
                              'valor': _reais(s['valor']), 'bruto': _reais(s['valor']), 'ajustes': []})
    mon = t.get('monetizacao') or {}
    # 2.3.7 (112): a agenda de prazos sai da carteira (item, valor, data limite, medida), não de texto de entrega anterior
    prazos = []
    for it in cart.get('itens') or []:
        lim = (it.get('prescricao') or {}).get('data_limite')
        if not lim:
            continue
        try:
            d = _dt.date.fromisoformat(str(lim)[:10])
        except ValueError:
            continue
        valor = it.get('valor') if isinstance(it.get('valor'), (int, float)) else None
        prazos.append({'id': it.get('id'), 'data_limite': d.isoformat(), 'data': f'{d:%d/%m/%Y}', 'valor': valor,
                       'competencia': str((it.get('prescricao') or {}).get('primeira_competencia') or ''),
                       'medida': it.get('como') or ((it.get('perspectiva') or {}).get('rotulo_monetizacao')) or ''})
    # 2.3.14 (caso de referência): o conferente recalcula cada valor a partir da memória entregue (fórmulas da pasta), não
    # compara o valor da IA com ele mesmo; o que não reconstrói reprova mesmo batendo com a carteira
    import memoria as MEM
    # Na conferência comercial, reaproveitar somente a recomposição já assinada,
    # com o mesmo pacote e os mesmos bytes de todas as memórias e bases.
    anterior = (conferido or {}).get('recomposicao', {}).get('memorias') or {}
    recalc = anterior.get('recalculo') or {}
    ativos = [a for a in ach if a.get('status') != 'cancelado' and a.get('valor') is not None]
    if (conferido and conferido.get('pacote') == pac.name and anterior.get('problemas') == []
            and conferido.get('sha_pacote') == _sha_arquivos(pac / 'achados.json', pac / 'carteira.json')
            and len(ativos) == len(recalc) and all(recalc.get(a['id']) == a['valor'] for a in ativos)):
        prob_mem = []
        for a in ativos:
            for arq, esperado in ((pac/'bases'/(a['id'] + '_memoria.xlsx'),
                                   ((a.get('memoria') or {}).get('pasta') or {}).get('sha256')),
                                  (pac/(a.get('base') or ''), a.get('base_sha256'))):
                if (not esperado or not arq.is_file() or not arq.resolve().is_relative_to(pac.resolve())
                        or _sha(arq) != esperado):
                    prob_mem.append(f"{a['id']}: base ou memória diferente da conferência assinada")
    else:
        prob_mem, recalc = MEM.conferir_pacote(pac)
    return {'pacote': pac.name, 'totalizacao': tz, 'estados': estados, 'liquidos_obrigatorios': obrig,
            'memorias': {'recalculo': recalc, 'problemas': prob_mem},
            'prazos': sorted(prazos, key=lambda x: x['data_limite']), 'data_analise': cart.get('data_analise'),
            'ids_carteira': [it.get('id') for it in cart.get('itens') or [] if it.get('id')],
            'impedido_valor_teorico': reg.get('totais_impedido') or {},
            'carteira': {k: t.get(k) for k in ('confirmado_pacificado', 'confirmado_nao_pacificado', 'estimado_executavel',
                                               'estimado_nao_pacificado', 'em_monitoramento', 'realizacao_condicionada')},
            'monetizacao': {k: mon.get(k) for k in ('identificado', 'com_via_demonstrada', 'sem_perspectiva')}}


def assinar_96(cliente, conferente: str) -> dict:
    """Grava saidas/96/conferencia.json: recomposição + hash da entrega.md assinada e do pacote final. Qualquer mudança
    depois disso invalida o aceite do 96 (corrige-se na origem e regera-se o pacote e o que depende dele)."""
    tr = Tracker(cliente)
    e = tr.raiz / 'entrega.md'
    if not (e.is_file() and 'Conferido por:' in e.read_text(encoding='utf-8')):
        raise ErroTicket('entrega.md sem "Conferido por:": confira, assine a linha e rode assinar-96 depois')
    rec = recompor_96(tr)
    if not rec.get('pacote'):
        raise ErroTicket('sem pacote final com revisão independente')
    pac = tr.an / 'Execucoes PF' / 'diagnosticos' / rec['pacote']
    r = {'conferente': conferente, 'em': datetime.now().isoformat(timespec='seconds'), 'pacote': rec['pacote'],
         'sha_entrega': _sha_arquivos(e), 'sha_pacote': _sha_arquivos(pac / 'achados.json', pac / 'carteira.json'),
         'recomposicao': rec}
    tr.saida('96').mkdir(parents=True, exist_ok=True)
    _gravar(tr.saida('96') / 'conferencia.json', json.dumps(r, ensure_ascii=False, indent=1))
    return r


def checar_assinatura_96(tr: Tracker, *, comercial=False) -> list:
    """Assinatura do 96 válida: mesma entrega.md, mesmo pacote final, e a entrega traz cada líquido recomposto."""
    c = _ler_json(tr.saida('96') / 'conferencia.json', None)
    e = tr.raiz / 'entrega.md'
    if not isinstance(c, dict):
        return ['conferência do 96 sem saidas/96/conferencia.json: confira, assine e rode '
                '`tickets.py assinar-96 "<cliente>" --conferente <ident>`']
    f = []
    rec = recompor_96(tr, conferido=c) if comercial else recompor_96(tr)
    if comercial:
        f.extend((rec.get('memorias') or {}).get('problemas') or [])
    if rec.get('pacote') != c.get('pacote'):
        f.append(f"a conferência assinou o pacote {c.get('pacote')}, o final é {rec.get('pacote')}: confira de novo")
    else:
        pac = tr.an / 'Execucoes PF' / 'diagnosticos' / rec['pacote']
        if _sha_arquivos(pac / 'achados.json', pac / 'carteira.json') != c.get('sha_pacote'):
            f.append('o pacote mudou depois da assinatura do 96: confira de novo')
    if not e.is_file() or _sha_arquivos(e) != c.get('sha_entrega'):
        f.append('entrega.md mudou depois da assinatura do 96 (correção manual não vale: corrija na origem, regere e '
                 'confira de novo)')
    txt = e.read_text(encoding='utf-8') if e.is_file() else ''
    for o in rec.get('liquidos_obrigatorios') or []:
        if o['valor'] not in txt:
            f.append(f"entrega.md não traz o {o['grupo']} recomposto {o['valor']} (bruto {o['bruto']}; "
                     f"{len(o['ajustes'])} ajuste(s) de sobreposição): corrija o texto pela recomposição")
    return f + checar_prazos_entrega(txt, rec)


RX_DATA_PRAZO = re.compile(r'\b(\d{2}/\d{2}/\d{4}|\d{2}/\d{4}|[1-4]T\s?\d{2,4})\b')


def checar_prazos_entrega(txt: str, rec: dict, com_ids: bool = True) -> list:
    """2.3.7 (112: a retomada do 96 copiou da entrega anterior prazos "vencendo" de 11/2021, 12/2021 e 4T21, sem item,
    com PER/DCOMP como remédio geral, e o conferente assinou). Na seção de prazos da entrega, toda linha com data ou
    competência cita um item da carteira com valor, e a data dd/mm/aaaa é a data limite desse item; todo item da
    carteira que vence em até PRAZO_PROXIMO_DIAS da análise aparece na seção."""
    linhas, dentro = [], False
    for ln in txt.splitlines():
        if re.match(r'\s*#{1,4}\s', ln):
            dentro = 'prazo' in _sem_acento(ln).lower()
            continue
        if dentro:
            linhas.append(ln)
    prazos = rec.get('prazos') or []
    por_id = {p['id']: p for p in prazos}
    try:
        base = _dt.date.fromisoformat(str(rec.get('data_analise'))[:10])
    except ValueError:
        base = None

    def futura(d):                       # 2.3.11: data anterior à análise é referência (NF, competência), não prazo
        try:
            x = _dt.datetime.strptime(d, '%d/%m/%Y').date()
        except ValueError:
            return True
        return base is None or x >= base
    ids_carteira = [i for i in (rec.get('ids_carteira') or []) if i]
    f = []
    for ln in linhas:
        datas = [d for d in RX_DATA_PRAZO.findall(ln) if not re.fullmatch(r'\d{2}/\d{2}/\d{4}', d) or futura(d)]
        if not com_ids:                  # e-mail ao cliente não cita id interno: cada data dd/mm/aaaa é data limite
            com_valor = [p for p in prazos if (p.get('valor') or 0) > 0]
            validas = {p['data'] for p in com_valor}
            f += [f'prazo {d} sem item da carteira com valor nessa data limite ("{ln.strip()[:100]}")'
                  for d in datas if re.fullmatch(r'\d{2}/\d{2}/\d{4}', d) and d not in validas]
            # 2.3.9 (112: o resumo do 98 repetiu "11/2021, 12/2021 e 4T21"): competência (MM/AAAA ou nTaa) na seção de
            # prazos é a primeira competência de um item da carteira com valor; sem item, é prazo sem objeto
            comps = {p['competencia'][:7] for p in com_valor if p.get('competencia')}
            if any(re.fullmatch(r'\d{2}/\d{2}/\d{4}', d) and d in validas for d in datas):
                continue                 # linha ancorada numa data limite da carteira: o período no título não é prazo
            for d in datas:
                m = re.fullmatch(r'(\d{2})/(\d{4})', d)
                q = re.fullmatch(r'([1-4])T\s?(\d{2,4})', d)
                if m and f'{m[2]}-{m[1]}' not in comps:
                    f.append(f'competência {d} sem item da carteira com valor ("{ln.strip()[:100]}"): prazo sem objeto')
                elif q:
                    ano = q[2] if len(q[2]) == 4 else '20' + q[2]
                    meses = {f'{ano}-{mm:02d}' for mm in range(3 * int(q[1]) - 2, 3 * int(q[1]) + 1)}
                    if not meses & comps:
                        f.append(f'trimestre {d} sem item da carteira com valor ("{ln.strip()[:100]}"): prazo sem objeto')
            continue
        if not datas:
            continue
        cita = lambda i: re.search(rf'(?<![A-Za-z0-9_]){re.escape(i)}(?![A-Za-z0-9_])', ln)  # noqa: E731
        ids = [i for i in por_id if i and cita(i)]
        com_valor = [i for i in ids if (por_id[i].get('valor') or 0) > 0]
        # item da carteira sem prescrição (prazo administrativo, ex.: contestação do FAP) também dá objeto ao prazo;
        # a data dele não se confere contra uma data limite que a carteira não tem
        if not com_valor and any(cita(i) for i in ids_carteira if i not in por_id):
            continue
        if not com_valor:
            f.append(f'prazo sem objeto na entrega ("{ln.strip()[:120]}"): cada prazo nomeia o item da carteira com valor '
                     'que ele protege e a medida do tipo; sem item, não há prazo (armadilhas: "Prazo sem objeto")')
            continue
        for d in [x for x in datas if re.fullmatch(r'\d{2}/\d{2}/\d{4}', x)]:
            if d not in {por_id[i]['data'] for i in com_valor}:
                f.append(f'prazo {d} na entrega não é a data limite de {", ".join(com_valor)} na carteira '
                         f'({", ".join(por_id[i]["data"] for i in com_valor)})')
    if base:
        sec = '\n'.join(linhas)
        for p in prazos:
            dias = (_dt.date.fromisoformat(p['data_limite']) - base).days
            if 0 <= dias <= PRAZO_PROXIMO_DIAS and (p.get('valor') or 0) > 0 and p['data'] not in sec:
                f.append(f"a seção de prazos da entrega não traz {p['id']} (vence em {p['data']}, {dias} dias da análise; "
                         f"medida: {p['medida'] or 'da via do item'})")
    return f


def aceite(cliente, nn) -> Resultado:
    """2.3.10: o aceite nunca propaga exceção ao supervisor. A saída do próprio ticket passa primeiro pelo contrato
    estrutural (tipos, campos obrigatórios); fora dele, reprova só com as violações (arquivo, campo, produtor), sem rodar
    as checagens que dependem do formato. Exceção de validador vira reprovação com a causa completa (tipo, mensagem,
    arquivo:linha) — não é ignorada nem conta como aprovação."""
    import metricas as MET
    _PROFUNDIDADE.n = getattr(_PROFUNDIDADE, 'n', 0) + 1
    try:
        with MET.medir('aceite', ticket=str(nn).zfill(2), aninhado=_PROFUNDIDADE.n > 1) as m:
            r = _aceite_com_recibo(cliente, nn, m)
            m.update(ok=r.ok, falhas=len(r.falhas))
            return r
    finally:
        _PROFUNDIDADE.n -= 1


import threading as _threading  # noqa: E402
_PROFUNDIDADE = _threading.local()     # por thread: o supervisor valida em fila enquanto a volta principal segue


def _aceite_com_recibo(cliente, nn, medida):
    import os
    if os.environ.get('DIAG_V2_ACEITES_P0') == '1' and 10 <= int(nn) <= 79:
        import controle_execucao as CTRL
        import recibos_aceite as RA
        tr = Tracker(cliente)
        try:
            t = tr.ticket(nn)
            r = RA.aceitar(tr, t, lambda: _aceite_medido(cliente, nn), medida)
        except (OSError, ValueError, CTRL.Parada):
            medida['cache'] = 'falhou'
        else:
            return Resultado(falhas=_checar_escrita_fora(tr, t)) if r is True else r
    return _aceite_medido(cliente, nn)


def _aceite_medido(cliente, nn) -> 'Resultado':
    tr = Tracker(cliente)
    t = tr.ticket(nn)
    try:
        if int(t.id) < FECHAMENTO_MIN and tr.saida(t.id).is_dir():
            contrato = CS.validar_saida(tr.saida(t.id), t.id)
            if contrato:
                r = Resultado()
                r.falhas += [i['mensagem'] for i in contrato]
                return r
        return _aceite_interno(tr, t)
    except Exception as erro:                     # noqa: BLE001 — vira reprovação estruturada, nunca aprovação
        import traceback
        quadros = traceback.extract_tb(erro.__traceback__)
        onde = ' <- '.join(f'{Path(q.filename).name}:{q.lineno} ({q.name})' for q in reversed(quadros[-4:]))
        alheias = CS.invalidas(tr)
        alheias.pop(t.id, None)
        r = Resultado()
        r.falhas.append(f'ERRO_VALIDADOR: o aceite do {t.id} foi interrompido por {type(erro).__name__}: {erro} [{onde}]'
                        + (f'; saídas fora do contrato em outros tickets: {", ".join(sorted(alheias))}' if alheias else ''))
        return r


def _aceite_interno(tr: 'Tracker', t: 'Ticket') -> Resultado:
    r = Resultado()
    frente = FRENTE_MIN <= int(t.id) <= FRENTE_MAX
    if frente or t.id in ('80', '81', '93', '95') or tr.saida(t.id).is_dir():
        r.falhas += _checar_saida(tr, t, exigir=frente or t.id in ('80', '81', '93'))
    if frente or t.id == '80':
        r.falhas += _checar_escopo(tr, t)
    elif int(t.id) < FECHAMENTO_MIN and tr.saida(t.id).is_dir():
        # D16 (440, 2.2.10): o plano (06), a estratégia (81) e os demais produtores também gravam checklist e
        # julgamento; o 06 gravou ISS_BASE "inaplicável" com fundamento jurídico e só o 91 acusou.
        r.falhas += _checar_produtor_comum(tr, t)
        if _produz_contrato(tr, t) and (TESTAR_NO_ACEITE or _validar_contrato is not _validar_contrato_real):
            # O produtor responde pelo contrato do que grava: família decidida no plano (06), painel da estratégia
            # (81). Na 444 o 06 gravou motivo em texto e só o 90 acusou, cinco vezes, nas frentes erradas.
            r.falhas += [f'contrato do motor: {m}' for m in _validar_contrato(tr, t)]
    r.falhas += _aceite_fixo(tr, t)
    # P0 (caso de referência): cada ponto material das instruções vigentes (devolução do coordenador, revisão crítica,
    # ADR que cita o achado) tem resposta objetiva em tratamento.json; estar no contexto não prova cumprimento
    import instrucoes as INS
    if int(t.id) < FECHAMENTO_MIN:
        r.falhas += INS.conferir(tr, t.id)
    elif t.id in ('90', '91', '94', '96', '98'):
        # a cadeia de fechamento não avança com devolução material sem tratamento em qualquer produtor
        r.falhas += [f'fechamento travado: {m}' for m in INS.pendencias_fechamento(tr)]
    return r


def _produz_contrato(tr: Tracker, t: Ticket) -> bool:
    j = _ler_json(tr.saida(t.id) / 'julgamento.json', {}) or {}
    return any(j.get(c) for c in C.CAMPOS)


def mudar_status(cliente, nn, estado, agente=None, aceite_feito=None, adiar_reconferencia=False) -> list:
    """Muda o status. `claimed` de investigação exige o agente despachado (fica gravado com a hora: a retomada confere e
    o aceite usa a hora para achar escrita fora da saída). `done` roda o aceite e, depois, reconfere o aceite de todo
    ticket já done que depende deste: o que não passa mais volta a ready-for-agent. Devolve esses reabertos."""
    if estado not in ESTADOS:
        raise ErroTicket(f'status "{estado}" inválido; use {", ".join(ESTADOS)}')
    tr = Tracker(cliente)
    t = tr.ticket(nn)
    if estado in ('claimed', 'done'):
        tr.validar_grafo()
        falta = tr.bloqueado_por(t)
        if falta:
            raise ErroTicket(f'ticket {t.id} bloqueado por {", ".join(falta)}')
    if estado == 'claimed':
        if t.status not in ('ready-for-agent', 'aguardando-diego'):
            raise ErroTicket(f'ticket {t.id} está "{t.status}": para refazer, volte antes a ready-for-agent')
        if t.tipo.startswith('investigacao') and not agente:
            raise ErroTicket(f'ticket {t.id} é de investigação: informe o agente despachado (--agente <nome>)')
        tr.gravar_status(t.id, estado, agente or 'sessão')
        _evento(tr, t.id, t.status, estado, agente or 'sessão')
        gravar_insumo(tr, t.id)
        return []
    if estado == 'done':
        if t.status != 'claimed':
            raise ErroTicket(f'ticket {t.id} está "{t.status}": pegue com "claimed" antes de fechar')
        # 2.3.16 (P1-04): quem acabou de rodar o aceite no mesmo processo passa o resultado (o supervisor, no fechar)
        r = aceite_feito if aceite_feito is not None else aceite(cliente, t.id)
        if not r.ok:
            _evento(tr, t.id, t.status, 'reprovado', t.agente, falhas=len(r.falhas), motivos=[x[:300] for x in r.falhas[:5]],
                    assinatura=C.assinatura([{'tipo': 'ACEITE', 'mensagem': x} for x in r.falhas]))
            raise ErroTicket(f'ticket {t.id} não passou no aceite:\n  - ' + '\n  - '.join(r.falhas))
    tr.gravar_status(t.id, estado)
    _evento(tr, t.id, t.status, estado, t.agente if estado == 'done' else '')
    return reconferir(cliente, t.id, adiar=adiar_reconferencia) if estado == 'done' else []


def reconferir(cliente, nn, adiar=False) -> list:
    """Reconfere o aceite de todo ticket done que depende de NN; o que não passa mais volta a ready-for-agent. Mudança
    só de formato numa saída não reabre dependente cujo aceite continua verde (nada é refeito à toa).

    2.3.16 (P1-06): com `adiar` e outro produtor abaixo de 90 ainda aberto, os dependentes só são marcados em
    reconferir.json (não servem de insumo enquanto marcados: `bloqueado_por`) e a reconferência roda uma vez, em
    `reconferir_adiados`, quando os produtores estabilizam. Antes, cada produtor reaberto que fechava reconferia (e às
    vezes reabria e refazia) os mesmos dependentes, e o seguinte reabria de novo."""
    tr = Tracker(cliente)
    nn = str(nn).zfill(2)
    deps = [d for d in tr.dependentes(nn) if tr.ticket(d).status == 'done']
    pend = tr.reconferencia_pendente()
    if adiar and (deps or pend):
        abertos = [t.id for t in tr.tickets() if int(t.id) < FECHAMENTO_MIN and t.status != 'done' and t.id != nn]
        for d in deps:
            pend[d] = sorted(set(pend.get(d, [])) | {nn}, key=int)
        _gravar(tr.raiz / 'reconferir.json', json.dumps(pend, ensure_ascii=False, indent=1))
        if abertos:
            if deps:
                _evento(tr, nn, 'done', 'reconferencia_adiada', 'supervisor', tipo='reconferencia_adiada',
                        dependentes=deps, abertos=abertos[:20])
            return []
        return reconferir_adiados(cliente)[1]     # último produtor: uma reconferência só, com tudo o que estava marcado
    if pend and any(d in pend for d in deps):
        for d in deps:
            pend.pop(d, None)                       # reconferido agora: sai da marca
        if pend:
            _gravar(tr.raiz / 'reconferir.json', json.dumps(pend, ensure_ascii=False, indent=1))
        else:
            (tr.raiz / 'reconferir.json').unlink(missing_ok=True)
    reabertos = []
    for d in deps:
        if tr.ticket(d).status == 'done':
            r = aceite(cliente, d)
            if not r.ok:
                tr.gravar_status(d, 'ready-for-agent')
                _evento(tr, d, 'done', 'ready-for-agent', origem=f'reconferência após {nn}', falhas=len(r.falhas),
                        motivos=[x[:300] for x in r.falhas[:5]])
                reabertos.append(d)
    return reabertos


def reconferir_adiados(cliente) -> tuple:
    """Reconferência consolidada: cada ticket marcado é reconferido uma vez, do mais acima para o mais abaixo no grafo.
    Marcado que ainda depende de ticket aberto continua marcado (será reconferido quando esse fechar). Devolve
    (reconferidos, reabertos)."""
    tr = Tracker(cliente)
    arq = tr.raiz / 'reconferir.json'
    pend = tr.reconferencia_pendente()
    feitos, reabertos = [], []
    for d in sorted(pend, key=int):
        origem = pend.pop(d)
        _gravar(arq, json.dumps(pend, ensure_ascii=False, indent=1))
        t = tr.ticket(d)
        if t.status != 'done':
            continue
        if tr.bloqueado_por(t):
            pend[d] = origem                         # depende de algo aberto: fica para quando ele fechar
            _gravar(arq, json.dumps(pend, ensure_ascii=False, indent=1))
            continue
        r = aceite(cliente, d)
        feitos.append(d)
        if not r.ok:
            tr.gravar_status(d, 'ready-for-agent')
            _evento(tr, d, 'done', 'ready-for-agent', origem=f'reconferência consolidada após {", ".join(origem)}',
                    falhas=len(r.falhas), motivos=[x[:300] for x in r.falhas[:5]])
            reabertos.append(d)
    if not pend:
        arq.unlink(missing_ok=True)
    if feitos:
        _evento(tr, feitos[0], 'done', 'reconferencia_consolidada', 'supervisor', tipo='reconferencia_consolidada',
                reconferidos=feitos, reabertos=reabertos, restantes=sorted(pend, key=int))
    return feitos, reabertos


def pendentes_para_fechar(cliente):
    """None sem tracker (diagnóstico antigo); senão, os tickets abaixo de 90 que não estão done."""
    tr = Tracker(cliente)
    if not tr.existe():
        return None
    return [t.id for t in tr.tickets() if int(t.id) < FECHAMENTO_MIN and t.status != 'done']


# ------------------------------------------------------------------------------------------ correções mecânicas da saída

def normalizar(cliente, nn) -> list:
    """Correção mecânica das fontes do checklist da saída NN (não muda conclusão nem critério): localizador de planilha
    vira o nome exato da aba (aba única, ou a aba citada no texto; o texto original fica em `detalhe`) e fonte repetida
    (mesmo arquivo e aba) sai. Devolve o que mudou."""
    tr = Tracker(cliente)
    arq = tr.saida(nn) / 'checklist.json'
    ck = _ler_json(arq, {}) or {}
    mudou = []
    for pid, c in (ck.get('pontos') or {}).items():
        for chave in ('fontes', 'universo'):
            novas, vistos = [], set()
            for f in (c or {}).get(chave) or []:
                p = _arquivo_fonte(tr, f)
                if p is not None and p.suffix.lower() in ('.xlsx', '.xlsm'):
                    abas, loc = _abas(p), str(f.get('localizador', ''))
                    if loc not in abas:
                        citadas = [a for a in abas if _cita(loc, a)]
                        nova = abas[0] if len(abas) == 1 else (citadas[0] if len(citadas) == 1 else None)
                        if nova:
                            f = dict(f, localizador=nova, detalhe=f.get('detalhe') or loc)
                            mudou.append(f'{pid}: {p.name} localizador "{loc[:40]}" → "{nova}"')
                k = (str(f.get('arquivo')), str(f.get('localizador', '')) if p is not None and p.suffix.lower() in ('.xlsx', '.xlsm') else '')
                if k in vistos:
                    mudou.append(f'{pid}: {chave} repetida removida ({k[0]})')
                    continue
                vistos.add(k)
                novas.append(f)
            if (c or {}).get(chave):
                c[chave] = novas
    if mudou:
        _gravar(arq, json.dumps(ck, ensure_ascii=False, indent=1))
    return mudou


def apoio(cliente, nn, csv_path, coluna_periodo='') -> Path:
    """Papel csv do ticket vira consulta de apoio legível pelo motor: saidas/NN/papeis/AP_<nome>.xlsx com uma aba 'Base'
    (cabeçalho na 1ª linha; número com vírgula decimal vira número). Na 414, papel csv não era contável."""
    import csv
    import openpyxl
    tr = Tracker(cliente)
    origem = Path(csv_path)
    if not origem.is_file():
        raise ErroTicket(f'csv inexistente: {origem}')
    txt = origem.read_text(encoding='utf-8-sig')
    sep = ';' if txt.count(';') >= txt.count(',') else ','
    linhas = list(csv.reader(txt.splitlines(), delimiter=sep))
    if not linhas:
        raise ErroTicket(f'csv vazio: {origem}')
    if coluna_periodo and coluna_periodo not in linhas[0]:
        raise ErroTicket(f'coluna de período "{coluna_periodo}" não está no cabeçalho: {", ".join(linhas[0])}')
    per = linhas[0].index(coluna_periodo) if coluna_periodo else -1

    def valor(i, v):
        if i == per:
            return v
        s = v.strip().replace('.', '').replace(',', '.') if ',' in v else v.strip()
        try:
            return float(s) if re.fullmatch(r'-?\d+(\.\d+)?', s) else v
        except ValueError:
            return v
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Base'
    ws.append(linhas[0])
    for ln in linhas[1:]:
        if any(x.strip() for x in ln):
            ws.append([valor(i, v) for i, v in enumerate(ln)])
    stem = re.sub(r'^AP_', '', origem.stem)
    destino = tr.saida(nn) / 'papeis' / f'AP_{stem}.xlsx'
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    return destino


# ------------------------------------------------------------------------------------------------ retomada e situação

def _evento(tr: Tracker, nn: str, de: str, para: str, agente: str = '', **extra):
    """Registro de eventos do tracker (eventos.jsonl): base da retomada, da prova de dependências e das métricas."""
    linha = {'ts': datetime.now().isoformat(timespec='seconds'), 'ticket': str(nn).zfill(2), 'de': de, 'para': para,
             'agente': agente or ''}
    linha.update(extra)
    tr.raiz.mkdir(parents=True, exist_ok=True)
    with open(tr.raiz / 'eventos.jsonl', 'a', encoding='utf-8') as arq:
        arq.write(json.dumps(linha, ensure_ascii=False) + '\n')


def retomar(cliente) -> dict:
    """Retomada pelo tracker, sem memória da conversa: todo ticket `claimed` (o agente pode ter morrido) passa pelo
    aceite — aceito vira done (com reconferência dos dependentes); reprovado volta a ready-for-agent para novo despacho.
    Lista também o que espera o Diego e a fronteira resultante."""
    tr = Tracker(cliente)
    out = {'fechados': [], 'devolvidos': [], 'reabertos': [], 'aguardando_diego': [], 'fronteira': []}
    for t in tr.tickets():
        if t.status == 'claimed':
            if tr.bloqueado_por(t):
                tr.gravar_status(t.id, 'ready-for-agent')
                _evento(tr, t.id, 'claimed', 'ready-for-agent', origem='retomar', motivo='bloqueado')
                out['devolvidos'].append(t.id)
                continue
            r = aceite(cliente, t.id)
            if r.ok:
                out['reabertos'] += mudar_status(cliente, t.id, 'done')
                out['fechados'].append(t.id)
            else:
                tr.gravar_status(t.id, 'ready-for-agent')
                _evento(tr, t.id, 'claimed', 'ready-for-agent', origem='retomar', falhas=len(r.falhas))
                out['devolvidos'].append(t.id)
        elif t.status == 'aguardando-diego':
            out['aguardando_diego'].append(t.id)
    out['fronteira'] = [t.id for t in tr.fronteira()]
    return out


def situacao(cliente) -> dict:
    """Classifica o que falta, para o laço nunca encerrar com trabalho local pendente: trabalho local (ready/claimed),
    decisão do Diego (aguardando-diego). Pendência externa (documento do cliente) não trava: fica no 95 e na entrega."""
    tr = Tracker(cliente)
    ts = tr.tickets()
    por = {e: [t.id for t in ts if t.status == e] for e in ESTADOS}
    opcional = {'98'}               # apresentação: só sob pedido
    local = [i for i in por['ready-for-agent'] + por['claimed'] if i not in opcional]
    return {'concluido': bool(ts) and not local and not por['aguardando-diego'],
            'trabalho_local': local, 'aguardando_diego': por['aguardando-diego'],
            'fronteira': [t.id for t in tr.fronteira()], 'done': por['done'], 'total': len(ts)}


# ---------------------------------------------------------------------------------------------------------------- juntar

def _juntar_julgamento(saidas: list) -> dict:
    out, dono = {}, {}
    for nn, j in saidas:
        for k, v in j.items():
            if k in CHAVES_DICT:
                alvo = out.setdefault(k, {})
                for sub, val in (v or {}).items():
                    if sub in alvo and alvo[sub] != val:
                        raise ErroTicket(f'conflito em {k}.{sub}: tickets {dono[(k, sub)]} e {nn} gravaram valores diferentes')
                    alvo[sub], dono[(k, sub)] = val, dono.get((k, sub), nn)
            elif k in CHAVES_LISTA:
                alvo = out.setdefault(k, [])
                for val in v or []:
                    if k == 'frentes' and isinstance(val, dict):
                        mesmo = [x for x in alvo if x.get('chave') == val.get('chave')]
                        if mesmo and mesmo[0] != val:
                            raise ErroTicket(f'conflito na frente "{val.get("chave")}": tickets {dono[("frentes", val.get("chave"))]} e {nn}')
                        dono.setdefault(('frentes', val.get('chave')), nn)
                    if val not in alvo:
                        alvo.append(val)
            else:
                if k in out and out[k] != v:
                    raise ErroTicket(f'conflito em {k}: tickets {dono[k]} e {nn} gravaram valores diferentes')
                out[k], dono[k] = v, dono.get(k, nn)
    return out


def _ast_falha(fonte: str) -> bool:
    try:
        arvore = ast.parse(fonte)
    except SyntaxError:
        return True
    return any(isinstance(n, ast.ImportFrom) and n.module == '__future__' for n in arvore.body)


def _consultas_fechadas_usadas(julgs: list, recs: list, julg: dict | None = None) -> list:
    """Consulta declarada sem apontamentos (ou inaplicável) por uma saída e usada em achado de outra: o motor recusa.
    A mesma regra na junção e no aceite do produtor (2.2.9, revisão transversal)."""
    julg = julg if julg is not None else _juntar_julgamento(julgs)
    dono_consulta = {c: nn for nn, j in julgs for c in (j.get('consultas_inventario') or {})}
    inv = julg.get('consultas_inventario') or {}
    out = []
    for nn, fonte in recs:
        for _, cons in _chamadas_registrar(fonte):
            estado = (inv.get(cons) or {}).get('estado')
            if estado in ('analisada_sem_apontamentos', 'inaplicavel') and dono_consulta.get(cons) != nn:
                out.append(f'consulta {cons} declarada "{estado}" pelo ticket {dono_consulta.get(cons)} e usada em achado '
                           f'do ticket {nn}: o dono muda o estado para "analisada" com a frente do achado, ou o achado '
                           'usa a consulta de apoio')
    return out


def juntar(cliente, substituir=False) -> dict:
    tr = Tracker(cliente)
    if not tr.existe():
        raise ErroTicket('sem tracker nesta pasta')
    existentes = {t.id for t in tr.tickets()}
    pastas = [p.name for p in tr.saidas.iterdir() if p.is_dir()] if tr.saidas.is_dir() else []
    estranhas = [n for n in pastas if not n.isdigit()]
    if estranhas:
        raise ErroTicket('pasta em saidas/ que não é número de ticket: ' + ', '.join(estranhas))
    ids = sorted(pastas, key=int)
    orfas = [nn for nn in ids if nn not in existentes]
    if orfas:
        raise ErroTicket('saída sem ticket no tracker: ' + ', '.join(orfas))
    julgs, recs, pontos, trilhas, itens = [], [], {}, {}, []
    origem, conflitos, dono = {}, [], None
    # 2.3.10 (CLIENTE_910 119): saída fora do contrato estrutural é recusada antes de juntar, uma linha por violação, citando o
    # ticket dono (o supervisor devolve a ele); nunca vira exceção no meio da junção
    contrato = [i['mensagem'] for nn in ids if int(nn) < FECHAMENTO_MIN for i in CS.validar_saida(tr.saida(nn), nn)]
    if contrato:
        raise ErroTicket('\n'.join(contrato))
    for nn in ids:
        s = tr.saida(nn)
        julgs.append((nn, _ler_json(s / 'julgamento.json', {}) or {}))
        if (s / 'recortes.py').is_file():
            recs.append((nn, (s / 'recortes.py').read_text(encoding='utf-8')))
        ck = _ler_json(s / 'checklist.json', {}) or {}
        for nome, alvo in (('pontos', pontos), ('trilhas', trilhas)):
            for k, v in (ck.get(nome) or {}).items():
                if k in alvo and alvo[k] != v:
                    # D12 (440): os dois produtores e o responsável pela inconsistência (quem não é o dono pelo escopo);
                    # só o responsável é citado como "ticket", que é o que o roteamento do supervisor lê.
                    if dono is None:
                        dono = _dono_checklist(tr)
                    a = origem[(nome, k)]
                    d = dono.get(k) if nome == 'pontos' else _dono_trilha(tr, k)
                    resp = [x for x in (a, nn) if x != d] if d in (a, nn) else [a, nn]
                    conflitos.append(f'conflito no checklist {nome}.{k} entre as saídas {a} e {nn} (responsável pelo '
                                     f'escopo: {d or "nenhum"}): corrige o{"s" if len(resp) > 1 else ""} '
                                     f'ticket{"s" if len(resp) > 1 else ""} {" e ".join(resp)} — remova o registro da '
                                     'saída ou registre transferência formal com o responsável')
                    continue
                alvo[k] = v
                origem[(nome, k)] = nn
        itens += (_ler_json(s / 'aprendizado.json', {}) or {}).get('itens') or []
    if conflitos:
        raise ErroTicket('\n'.join(conflitos))
    julg = _juntar_julgamento(julgs)
    # Consulta declarada sem apontamentos (ou inaplicável) por uma frente e usada em achado de outra: o motor recusa
    # (na 414, 2 casos só apareceram no fechamento). Acusa os dois tickets e a consulta.
    for m in _consultas_fechadas_usadas(julgs, recs, julg):
        raise ErroTicket(m)
    # A lista de achados de cada família investigada é montada aqui, a partir da carteira de todas as frentes
    # (uma família pode ter achado registrado por outra frente; na 414 a lista ficou incompleta).
    # Família pendente_prova ou não investigada que recebeu achado (dela ou de outra frente) passa a investigada: há
    # achado provado e o motor recusa o estado antigo (FAMILIA_ESTADO_INCOERENTE; na 451, CRED_ICMS do 23 com O18_CIAP_*
    # do 18 reprovou o 90). A pendência continua nos indícios pendentes e fica anotada. Família encerrada (sem_achado,
    # inaplicável) com achado é contradição: volta aos dois tickets.
    dono_familia = {fid: nn for nn, j in julgs for fid in (j.get('familias') or {})}
    for fid, f in (julg.get('familias') or {}).items():
        if not isinstance(f, dict):
            continue
        daqui = [i for i, c in (julg.get('carteira') or {}).items() if isinstance(c, dict) and c.get('familia') == fid]
        if daqui and f.get('estado') in ('pendente_prova', 'nao_investigada'):
            f['nota_juncao'] = (f'estado {f["estado"]} do ticket {dono_familia.get(fid)} promovido a investigada pela junção: '
                                f'achados {", ".join(sorted(daqui))}')
            f['estado'] = 'investigada'
        elif daqui and f.get('estado') in ('sem_achado', 'inaplicavel'):
            donos_achado = sorted({nn for nn, j in julgs for i in daqui if i in (j.get('carteira') or {})})
            raise ErroTicket(f'família {fid} está como {f["estado"]} no ticket {dono_familia.get(fid)} e tem achado(s) '
                             f'{", ".join(sorted(daqui))} do(s) ticket(s) {", ".join(donos_achado)}: o dono muda o estado ou '
                             'o achado vai para a família certa')
        if f.get('estado') == 'investigada':
            f['achados'] = sorted(set(f.get('achados') or []) | set(daqui))
    corpo = ['# -*- coding: utf-8 -*-',
             '# GERADO POR tickets.py juntar. Não edite aqui: edite .scratch/diagnostico/saidas/NN/recortes.py e junte de novo.',
             '']
    for nn, fonte in recs:
        corpo += [f'# ---------------------------------------------------------------- ticket {nn}', fonte.rstrip(), '', '']
    corpo += ['def levantar(ctx):'] + ([f'    levantar_t{nn}(ctx)' for nn, _ in recs] or ['    pass'])
    try:
        compile('\n'.join(corpo) + '\n', 'recortes.py', 'exec')
    except SyntaxError as erro:
        dono = next((nn for nn, fonte in recs if _ast_falha(fonte)), '?')
        raise ErroTicket(f'recortes juntados não compilam ({erro.msg}, linha {erro.lineno}); ticket provável: {dono}')
    arquivos = {
        'julgamento.json': json.dumps(julg, ensure_ascii=False, indent=1),
        'recortes.py': '\n'.join(corpo) + '\n',
        'checklist_conclusoes.json': json.dumps({'versao': 1, 'pontos': pontos, 'trilhas': trilhas}, ensure_ascii=False, indent=1),
        'aprendizado.json': json.dumps({'versao': 1, 'itens': itens}, ensure_ascii=False, indent=1)}
    manifesto_p = tr.raiz / 'juntar.json'
    manifesto = _ler_json(manifesto_p, {}) or {}
    feitos_a_mao = [n for n in arquivos if (tr.an / n).is_file() and _sha(tr.an / n) != manifesto.get(n)]
    if feitos_a_mao and not substituir:
        raise ErroTicket('arquivo(s) não gerado(s) pela junção: ' + ', '.join(feitos_a_mao) +
                         '. Confira e rode com --substituir (a versão atual vai para _antes_dos_tickets/)')
    carimbo = datetime.now().strftime('%Y%m%d_%H%M%S')
    for n in feitos_a_mao:
        destino = tr.an / '_antes_dos_tickets' / f'{n}.{carimbo}'
        destino.parent.mkdir(parents=True, exist_ok=True)
        (tr.an / n).replace(destino)
    for n, txt in arquivos.items():
        _gravar(tr.an / n, txt)
        manifesto[n] = _sha(tr.an / n)
    _gravar(manifesto_p, json.dumps(manifesto, ensure_ascii=False, indent=1))
    return {'tickets': ids, 'recortes': [nn for nn, _ in recs], 'arquivos': sorted(arquivos)}


def _ids_sobreposicao(rec: str) -> set:
    """Ids citados em `apresentacao.sobreposicao` (lista de {"id": ...}) no recortes.py."""
    import ast as _ast
    out = set()
    try:
        arvore = _ast.parse(rec)
    except SyntaxError:
        return out
    for no in _ast.walk(arvore):
        if isinstance(no, _ast.Dict):
            for k, v in zip(no.keys, no.values):
                if isinstance(k, _ast.Constant) and k.value == 'sobreposicao' and isinstance(v, (_ast.List, _ast.Tuple)):
                    for e in v.elts:
                        if isinstance(e, _ast.Dict):
                            for k2, v2 in zip(e.keys, e.values):
                                if isinstance(k2, _ast.Constant) and k2.value == 'id' and isinstance(v2, _ast.Constant):
                                    out.add(str(v2.value))
                        elif isinstance(e, _ast.Constant) and isinstance(e.value, str):
                            out.add(e.value)
    return out


def _ids_externos(tr: 'Tracker', nn: str, teste: Path):
    """Ids de outros produtores que a sobreposição deste ticket cita, para a conferência de existência no motor.

    2.3.16 (P1-02, 112: o aceite da 16 ia de 1,3 s para 24,1 s só porque a 27 mudou de status): a lista grava só os ids
    citados que existem nos outros produtores, e não depende do status deles. O veredito é o mesmo de antes:
    - todo id citado existe → a conferência passa com ou sem os outros concluídos (grava a lista);
    - algum id citado não existe e todos os outros estão done → acusa já (grava a lista sem ele);
    - algum id citado não existe e há produtor aberto → fica para a junção (90), como antes (não grava)."""
    arq = teste / 'ids_externos.json'
    nn = str(nn).zfill(2)
    s = tr.saida(nn)
    rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
    citados = _ids_sobreposicao(rec) - _ids_registrados(rec, CS.julgamento_alheio(s))
    outros = [x for x in tr.tickets() if int(x.id) < 90 and x.id != nn]
    externos = set()
    for x in outros:
        so = tr.saida(x.id)
        rec_o = (so / 'recortes.py').read_text(encoding='utf-8') if (so / 'recortes.py').is_file() else ''
        externos |= _ids_registrados(rec_o, CS.julgamento_alheio(so))
    faltam = citados - externos
    if faltam and not (outros and all(x.status == 'done' for x in outros)):
        arq.unlink(missing_ok=True)
        return None
    teste.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps(sorted(citados & externos), ensure_ascii=False)
    if not (arq.is_file() and arq.read_text(encoding='utf-8') == conteudo):
        _gravar(arq, conteudo)
    return arq


def _assinar_arvore(h, raiz: Path, pular=()):
    """Nome, tamanho e data de todo arquivo da árvore (barato; mudança material muda pelo menos um dos três)."""
    if not raiz.exists():
        h.update(f'ausente:{raiz}'.encode('utf-8'))
        return
    for p in sorted(raiz.rglob('*')) if raiz.is_dir() else [raiz]:
        rel = p.relative_to(raiz).as_posix() if raiz.is_dir() else p.name
        if any(x in rel.split('/') for x in pular) or not p.is_file():
            continue
        st = p.stat()
        h.update(f'{rel}|{st.st_size}|{st.st_mtime_ns}\n'.encode('utf-8'))


def _chave_testar(tr: 'Tracker', nn: str, spec: dict, arq_spec: Path, modulo: Path, arq_ext) -> str:
    """Tudo o que o motor lê no teste do recorte: o módulo do recorte e a especificação parcial (conteúdo), o código do
    motor e as referências (conteúdo), os ids externos citados, as consultas declaradas, a _base (SPED, papéis, cache de
    fontes), a saída do ticket (papéis AP_) e 1. Documentos/Dados (fontes de aproveitamento e pagamento)."""
    from contrato import origens_consulta
    h = hashlib.sha256()
    for p in [modulo, arq_spec] + sorted(AQUI.glob('*.py')) + sorted((AQUI / 'rotinas').glob('*.py')) + \
            sorted(REFERENCIAS.glob('*.json')):
        h.update(p.name.encode('utf-8') + b'\0' + (p.read_bytes() if p.is_file() else b'-'))
    h.update((arq_ext.read_bytes() if arq_ext else b'sem-ids-externos'))
    for c, cfg in sorted((spec.get('consultas') or {}).items()):
        if not cfg.get('arquivo'):
            continue
        for f in origens_consulta(tr.cli, cfg['arquivo'], sha256=cfg.get('sha256')):
            st = f.stat()
            h.update(f'{c}|{f.name}|{st.st_size}|{st.st_mtime_ns}\n'.encode('utf-8'))
    # cache_universo.json é cache de contagem por conteúdo (o motor não o lê como insumo)
    _assinar_arvore(h, tr.base, pular=('cache_fontes', 'cache_universo.json'))
    _assinar_arvore(h, tr.saida(nn), pular=('_teste',))
    _assinar_arvore(h, tr.cli / '1. Documentos' / 'Dados')
    return h.hexdigest()


def _exige_demonstracao(saida):
    historico = _ler_json(saida / '_instrucoes_entregues.json', []) or []
    return any(h.get('demonstracao_conjunta') for h in historico)


def testar(cliente, nn) -> tuple:
    """Roda o recorte do ticket no motor (levantamento.py) com TUDO gravado em saidas/NN/_teste: especificação parcial,
    módulo de recortes e cache. É o jeito de o subagente provar o recorte sem gravar fora da própria saída (teste real da
    414: o motor, chamado à mão, gravou cache em _Análise das consultas/Execucoes PF)."""
    import os
    sys.path.insert(0, str(AQUI))
    import montar_especificacao as M
    tr = Tracker(cliente)
    s = tr.saida(nn)
    rec = s / 'recortes.py'
    if not s.is_dir():
        raise ErroTicket(f'ticket {nn} sem saída: nada a testar')
    teste = s / '_teste'
    teste.mkdir(parents=True, exist_ok=True)
    nn = str(nn).zfill(2)
    modulo = teste / 'recortes_teste.py'
    if rec.is_file():
        _gravar(modulo, rec.read_text(encoding='utf-8').rstrip() + f'\n\n\ndef levantar(ctx):\n    levantar_t{nn}(ctx)\n')
    else:                       # sem achado: a especificação parcial ainda serve à validação do contrato
        _gravar(modulo, 'def levantar(ctx):\n    pass\n')
    spec, avisos = M.montar(tr.cli, _ler_json(s / 'julgamento.json', {}) or {})
    # Só novos despachos. A reconferência de um aceite legado mantém o contrato original.
    if _exige_demonstracao(s):
        spec['demonstracao_conjunta'] = True
    spec['raiz_cliente'] = Path(os.path.relpath(tr.cli, teste)).as_posix()
    spec['saida'] = teste.relative_to(tr.cli).as_posix()
    spec['recortes'] = modulo.relative_to(tr.cli).as_posix()
    arq = teste / 'especificacao.json'
    _gravar(arq, json.dumps(spec, ensure_ascii=False, indent=1))
    # 2.3.0: no teste por ticket a sobreposição pode citar achado de outro ticket (conferido na junção). 2.3.6 (auditoria
    # da 112): com todos os outros produtores (abaixo de 90) concluídos, os ids deles vão ao motor e o id inexistente
    # cai já no aceite, pela mesma função (totalizacao.validar); com algum ainda aberto, fica para a junção (90).
    env = dict(os.environ, DIAG_V2_TESTE_PARCIAL='1')
    arq_ext = _ids_externos(tr, nn, teste)
    if arq_ext:
        env['DIAG_V2_IDS_EXTERNOS'] = str(arq_ext)
    import metricas as MET
    # 2.3.16 (P1-03, 112: 416 s de testar no 93 com nada mudado): o motor só roda de novo se algum insumo mudou
    chave = _chave_testar(tr, nn, spec, arq, modulo, arq_ext)
    arq_chave, arq_res = teste / 'testar.chave', teste / 'testar.resultado.json'
    if (arq_chave.is_file() and arq_chave.read_text(encoding='utf-8') == chave and arq_res.is_file()
            and (teste / 'achados.json').is_file()):
        x = _ler_json(arq_res, {}) or {}
        MET.registrar('testar', ticket=nn, cache='hit', segundos=0)
        return x.get('codigo', 1), x.get('saida', ''), avisos
    arq_chave.unlink(missing_ok=True)
    with MET.medir('testar', ticket=nn, cache='miss'):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AQUI / 'levantamento.py'), str(arq)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           stdin=subprocess.DEVNULL, env=env)
    _gravar(arq_res, json.dumps({'codigo': r.returncode, 'saida': (r.stdout + r.stderr).strip()}, ensure_ascii=False))
    _gravar(arq_chave, chave)
    return r.returncode, (r.stdout + r.stderr).strip(), avisos


def montar_spec(cliente) -> list:
    sys.path.insert(0, str(AQUI))
    import montar_especificacao as M
    tr = Tracker(cliente)
    julg = _ler_json(tr.an / 'julgamento.json', {}) or {}
    spec, avisos = M.montar(tr.cli, julg)
    _gravar(tr.an / 'especificacao.json', json.dumps(spec, ensure_ascii=False, indent=1))
    return avisos


# ------------------------------------------------------------------------------------------------------------------ CLI

def main(argv=None):
    for nome in ('stdout', 'stderr'):
        try:
            getattr(sys, nome).reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('comando', choices=('iniciar', 'universo', 'listar', 'fronteira', 'status', 'aceite', 'juntar',
                                        'pendentes', 'apresentacao', 'testar', 'normalizar', 'apoio', 'retomar',
                                        'situacao', 'dependentes', 'distribuir', 'frente-nova', 'assinar-96', 'recompor-96',
                                        'reprovar-entrega', 'instrucoes', 'registrar-tratamento'))
    ap.add_argument('cliente')
    ap.add_argument('args', nargs='*')
    ap.add_argument('--substituir', action='store_true')
    ap.add_argument('--agente', default='', help='status claimed de investigação: nome do subagente despachado')
    ap.add_argument('--titulo', default='', help='frente-nova: título do ticket')
    ap.add_argument('--frente', default='', help='frente-nova: nome curto da frente')
    ap.add_argument('--escopo', default='', help='frente-nova: escopo no formato dos tickets ("hipóteses H20; consultas 038")')
    ap.add_argument('--conferente', default='', help='assinar-96: identificação do conferente')
    a = ap.parse_args(argv)
    try:
        if a.comando == 'iniciar':
            tr = iniciar(a.cliente)
            print(f'Tracker criado: {tr.issues} · {len(tr.tickets())} tickets fixos · fronteira: 01')
        elif a.comando == 'universo':
            print(json.dumps(universo(a.cliente), ensure_ascii=False, indent=1))
        elif a.comando == 'frente-nova':
            if not (a.titulo and a.frente and a.escopo):
                raise ErroTicket('frente-nova exige --titulo, --frente e --escopo')
            print(f'Ticket criado: {frente_nova(a.cliente, a.titulo, a.frente, a.escopo).name}')
        elif a.comando == 'recompor-96':
            print(json.dumps(recompor_96(Tracker(a.cliente)), ensure_ascii=False, indent=1))
        elif a.comando == 'assinar-96':
            r = assinar_96(a.cliente, a.conferente or 'conferente')
            print(json.dumps(r['recomposicao'], ensure_ascii=False, indent=1))
            print(f"assinado: entrega.md {r['sha_entrega'][:12]} · pacote {r['pacote']} {r['sha_pacote'][:12]}")
        elif a.comando == 'listar':
            tr = Tracker(a.cliente)
            for t in tr.tickets():
                falta = tr.bloqueado_por(t)
                print(f'{t.id}  {t.status:<17} {t.titulo}' + (f'  (espera {", ".join(falta)})' if falta and t.status != 'done' else '')
                      + (f'  [agente {t.agente} desde {t.desde}]' if t.status == 'claimed' and t.agente else ''))
        elif a.comando == 'fronteira':
            fr = Tracker(a.cliente).fronteira()
            print('\n'.join(f'{t.id}  {t.tipo:<32} {t.titulo}' for t in fr) or '(fronteira vazia)')
        elif a.comando == 'status':
            if len(a.args) != 2:
                raise ErroTicket('uso: status NN <estado>')
            reabertos = mudar_status(a.cliente, a.args[0], a.args[1], agente=a.agente or None)
            print(f'ticket {a.args[0].zfill(2)}: {a.args[1]}')
            if reabertos:
                print(f'[REABERTOS] não passam mais no aceite e voltaram a ready-for-agent: {", ".join(reabertos)}')
        elif a.comando == 'reprovar-entrega':
            # 2.3.16 (P0-2): registra o pacote reprovado; cada achado dele vira ponto da frente dona
            if len(a.args) < 2:
                raise ErroTicket('uso: reprovar-entrega <pasta do pacote> "<motivo>"')
            import revisao_tributaria as RT
            item = RT.reprovar(Tracker(a.cliente), Path(a.args[0]), ' '.join(a.args[1:]), por=a.agente or 'coordenador')
            print(f'reprovado {item["pacote"]}: {len(item["achados"])} achado(s) exigem justificativa de manutenção ou alteração')
            return 0
        elif a.comando == 'registrar-tratamento':
            import instrucoes as INS
            if len(a.args) != 2:
                raise ErroTicket('registrar-tratamento exige NN e arquivo JSON de respostas')
            respostas = json.loads(Path(a.args[1]).read_text(encoding='utf-8'))
            INS.registrar_tratamento(Tracker(a.cliente), a.args[0], respostas)
        elif a.comando == 'instrucoes':
            # instruções vigentes de um ticket, com rastro de entrega manual (sessão interativa, sem supervisor)
            import instrucoes as INS
            tr_ = Tracker(a.cliente)
            nns_ = [str(x).zfill(2) for x in a.args] or []
            texto, man = INS.compor(tr_, nns_)
            INS.registrar_entrega(tr_, nns_, 'manual', man, texto)
            print(texto or 'nenhuma instrução vigente')
            return 0
        elif a.comando == 'aceite':
            if len(a.args) != 1:
                raise ErroTicket('uso: aceite NN')
            r = aceite(a.cliente, a.args[0])
            print('ACEITO' if r.ok else 'REPROVADO\n  - ' + '\n  - '.join(r.falhas))
            return 0 if r.ok else 1
        elif a.comando == 'juntar':
            res = juntar(a.cliente, substituir=a.substituir)
            print(f"Juntados {len(res['tickets'])} tickets ({', '.join(res['tickets'])}); recortes de {', '.join(res['recortes']) or 'nenhum'}")
            for aviso in montar_spec(a.cliente):
                print('[AVISO] ' + aviso)
            print('especificacao.json montada')
        elif a.comando == 'pendentes':
            p = pendentes_para_fechar(a.cliente)
            print('sem tracker' if p is None else (', '.join(p) or 'nenhum'))
            return 0 if not p else 1
        elif a.comando == 'testar':
            if len(a.args) != 1:
                raise ErroTicket('uso: testar NN')
            codigo, saida, avisos = testar(a.cliente, a.args[0])
            print(saida[-3000:])
            for aviso in avisos:
                print('[AVISO] ' + aviso)
            print(f'saida={codigo}')
            return codigo
        elif a.comando == 'apresentacao':
            criar_apresentacao(a.cliente)
            print('ticket 98 criado')
        elif a.comando == 'normalizar':
            if len(a.args) != 1:
                raise ErroTicket('uso: normalizar NN')
            print('\n'.join(normalizar(a.cliente, a.args[0])) or 'nada a normalizar')
        elif a.comando == 'apoio':
            if len(a.args) not in (2, 3):
                raise ErroTicket('uso: apoio NN <arquivo.csv> [coluna_periodo]')
            print(apoio(a.cliente, a.args[0], a.args[1], a.args[2] if len(a.args) == 3 else ''))
        elif a.comando == 'retomar':
            print(json.dumps(retomar(a.cliente), ensure_ascii=False, indent=1))
        elif a.comando == 'situacao':
            s = situacao(a.cliente)
            print(json.dumps(s, ensure_ascii=False, indent=1))
            return 0 if s['concluido'] else 1
        elif a.comando == 'distribuir':
            print(json.dumps(distribuir_pontos(a.cliente), ensure_ascii=False, indent=1))
        elif a.comando == 'dependentes':
            if len(a.args) != 1:
                raise ErroTicket('uso: dependentes NN')
            print(', '.join(Tracker(a.cliente).dependentes(a.args[0])) or 'nenhum')
        return 0
    except ErroTicket as erro:
        print(f'[ERRO] {erro}')
        return 1


if __name__ == '__main__':
    sys.exit(main())
