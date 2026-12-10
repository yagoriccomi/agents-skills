"""Supervisor determinístico do diagnóstico em tickets (diagnostico-v2 2.2).

Substitui a sessão de IA como orquestradora na execução autônoma. Mantém o tracker, as dependências, os contratos e o
aceite de `tickets.py`; muda quem executa e como:

- tickets de máquina (01, 02, 03, 90, 91, 94) rodam aqui, sem IA;
- os demais rodam num processo `claude -p` enxuto por ticket (ou por grupo 04+05 e 06+07), com só as ferramentas
  internas de arquivo e terminal, sem MCP, sem lista de skills, sem hooks de plugin: carga fixa de ~9 mil tokens contra
  ~56 mil do subagente `general-purpose` (medido em 25/11/2026, iteration-2/contexto);
- auditoria em processo separado, que não investigou: 92 em três eixos, verificação do 93, conferência do 96.

Garantias: o ticket é `claimed` antes de o processo começar; um ticket só roda uma vez por vez (trava em arquivo e
trava do supervisor); a conclusão é confirmada pelo aceite, não pela saída do processo; falha recuperável (processo
que morre, tempo esgotado, erro de API) é retomada com espera crescente; aceite reprovado volta ao mesmo processo
(sessão retomada) com a lista do que falta; tudo tem teto de tentativas (sem laço infinito); tickets done não são
refeitos; o estado fica em `.scratch/diagnostico/supervisor/` e um supervisor novo retoma de onde o anterior parou.

Uso:
  python -I -X utf8 supervisor.py rodar "<cliente>" [--alcance pf|sumario] [--paralelo 3] [--abrir-pf]
  python -I -X utf8 supervisor.py vigiar "<cliente>" [...]   # relança o `rodar` se ele cair (até --relancamentos)
  python -I -X utf8 supervisor.py estado "<cliente>"
Códigos: 0 concluído; 2 trabalho local esgotado (teto de tentativas) ou à espera do Diego; 4 outro supervisor ativo.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
import contrato_tickets as C  # noqa: E402
import controle_execucao as CTRL  # noqa: E402
import executores as EX  # noqa: E402
import auditoria_pareto as AP  # noqa: E402

# ------------------------------------------------------------------------------------------------- classes de execução

DETERMINISTICOS = {'01', '02', '03', '90', '91', '94'}
ESPECIALIZADOS = {'04', '05', '06', '07', '81', '95', '97', '98'}
AUDITORIA = {'92', '96'}             # 93 é investigação seguida de verificação por auditor
GRUPOS = (('04', '05'),)            # mesmo insumo, contexto curto, sem dependência entre si: um processo, aceite individual
# Ticket que depende do anterior e lê o que ele acabou de produzir retoma a sessão dele (contexto quente, sem reconstruir):
CADEIAS = {'07': '06'}
MAX_DEVOLUCOES = 5                   # devoluções SEM progresso (o que falta não diminuiu), por rodada
MAX_DEVOLUCOES_TOTAL = 12            # teto absoluto por rodada, com ou sem progresso (termina sempre)
MAX_MESMA_ASSINATURA = 2             # a mesma pendência devolvida e corrigida sem sumir: na 2ª volta, recuperação
MAX_RECUPERACOES = 1                 # recuperação especializada por assinatura; depois, esgotado (sem laço)
# D10 (440, 2.2.8): ticket que cria os próprios bloqueadores durante a execução (o 80 cria frentes novas e é Blocked by
# frentes) espera as dependências novas com a saída preservada e depois só revalida o aceite. Teto de esperas por rodada:
# um ticket que cria bloqueador novo a cada retomada não roda para sempre.
MAX_ESPERAS = 3
CRIADORES = ('07', '80')             # tickets cujo contrato é criar tickets (07: o plano; 80: hipótese nova vira frente)


def classe(nn: str) -> str:
    if nn in DETERMINISTICOS:
        return 'deterministico'
    if nn in AUDITORIA:
        return 'auditoria'
    if nn in ESPECIALIZADOS:
        return 'especializado'
    return 'investigacao'            # frentes 10-79, 80, 93


FERRAMENTAS = {'deterministico': '', 'especializado': 'Bash,Read,Write,Edit,Grep,Glob',
               'investigacao': 'Bash,Read,Write,Edit,Grep,Glob,WebSearch,WebFetch',
               'auditoria': 'Bash,Read,Write,Edit,Grep,Glob,WebSearch,WebFetch'}
TEMPO_MAX = {'especializado': 40 * 60, 'investigacao': 75 * 60, 'auditoria': 45 * 60}
ORCAMENTO_USD = {'especializado': 8.0, 'investigacao': 20.0, 'auditoria': 10.0, 'auditoria_alta': 15.0}
MAX_REPROVACOES = 3                  # aceite reprovado, por ticket, por rodada do supervisor
MAX_FALHAS = 3                       # processo que morre ou estoura o tempo
ESPERA_BASE = 30                     # segundos; cresce a cada falha


def agora() -> str:
    return datetime.now().isoformat(timespec='seconds')


# ------------------------------------------------------------------------------------------------------- estado e travas

class Estado:
    def __init__(self, tr: T.Tracker):
        self.dir = tr.raiz / 'supervisor'
        self.dir.mkdir(parents=True, exist_ok=True)
        self.arq = self.dir / 'estado.json'
        self.dados = T._ler_json(self.arq, {}) or {}
        self.dados.setdefault('tickets', {})

    def t(self, nn: str) -> dict:
        return self.dados['tickets'].setdefault(nn, {'reprovacoes': 0, 'falhas': 0, 'sessoes': [], 'esgotado': False})

    def gravar(self):
        T._gravar(self.arq, json.dumps(self.dados, ensure_ascii=False, indent=1))

    def execucao(self, registro: dict):
        with open(self.dir / 'execucoes.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps(registro, ensure_ascii=False) + '\n')


def vivo(pid) -> bool:
    try:
        import psutil
        return bool(pid) and psutil.pid_exists(int(pid)) and psutil.Process(int(pid)).status() != 'zombie'
    except Exception as erro:
        print(f'[AVISO] identidade do processo não confirmada: {type(erro).__name__}', file=sys.stderr)
        return False


def travar_supervisor(tr: T.Tracker):
    """Um supervisor por cliente. Trava de supervisor morto é retomada."""
    p = tr.raiz / 'supervisor' / 'supervisor.lock'
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.is_file():
        d = T._ler_json(p, {}) or {}
        if vivo(d.get('pid')) and d.get('pid') != os.getpid():
            return None
    T._gravar(p, json.dumps({'pid': os.getpid(), 'desde': agora()}))
    return p


def travar_ticket(tr: T.Tracker, nn: str, dono: str) -> bool:
    """Trava exclusiva do ticket (O_EXCL). Trava de processo morto é liberada."""
    d = tr.raiz / 'supervisor' / 'travas'
    d.mkdir(parents=True, exist_ok=True)
    p = d / f'{nn}.lock'
    if p.is_file():
        dados = T._ler_json(p, {}) or {}
        if vivo(dados.get('pid')):
            return False
        p.unlink()
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'pid': os.getpid(), 'dono': dono, 'desde': agora()}))
    return True


def destravar(tr: T.Tracker, nn: str):
    p = tr.raiz / 'supervisor' / 'travas' / f'{nn}.lock'
    if p.is_file():
        p.unlink()


# ------------------------------------------------------------------------------------------------------------ roteamento

def indice_donos(tr: T.Tracker) -> dict:
    """{item: ticket dono}: primeiro quem PRODUZIU o dado (saídas: família decidida no plano é do 06), depois quem o
    investiga (escopo). Usado para devolver ao dono a pendência em texto que a junção ou o fechamento acusam (as
    estruturadas vão por contrato_tickets.rotear_itens)."""
    dono = {k: v['produtor'] for k, v in C.proveniencia(tr).items() if k not in C.CAMPOS}
    for t in tr.tickets():
        if int(t.id) >= 90:
            continue
        for lista in (t.escopo or {}).values():
            for item in lista:
                dono.setdefault(item, t.id)
    if tr.saidas.is_dir():
        for s in tr.saidas.iterdir():
            if not (s.is_dir() and s.name.isdigit()) or int(s.name) >= 90:
                continue
            import contrato_saida as CS
            j = CS.julgamento_alheio(s)
            for chave in ('carteira', 'familias', 'consultas_inventario', 'indicios_descartados', 'indicios_pendentes'):
                for item in (j.get(chave) or {}):
                    dono.setdefault(item, s.name)
            for f in j.get('frentes') or []:
                if isinstance(f, dict) and f.get('chave'):
                    dono.setdefault('FRENTE_' + f['chave'], s.name)
                    dono.setdefault(f['chave'], s.name)
            for ponto in ((T._ler_json(s / 'checklist.json', {}) or {}).get('pontos') or {}):
                dono.setdefault(ponto, s.name)
            if (s / 'recortes.py').is_file():
                for m in re.finditer(r"\bid\s*=\s*['\"]([^'\"]+)['\"]", (s / 'recortes.py').read_text(encoding='utf-8')):
                    dono.setdefault(m[1], s.name)
    return dono


def rotear(tr: T.Tracker, mensagens: list) -> tuple:
    """Devolve ({ticket: [mensagens]}, [sem dono]). Ticket citado por número ("ticket 23", "tickets 12 e 13") vale
    primeiro; depois o dono de cada item citado."""
    dono = indice_donos(tr)
    existentes = {t.id for t in tr.tickets()}
    por, sem = {}, []
    for m in mensagens:
        alvo = set()
        for grupo in re.findall(r'tickets?\s+((?:\d{2}(?:\s*(?:,|e)\s*)?)+)', m):
            alvo |= {n for n in re.findall(r'\d{2}', grupo) if n in existentes and int(n) < 90}
        if not alvo:
            # 2.3.5 (112): caminho de arquivo e nome de campo de contrato não são item (o "consultas" de "_Análise das
            # consultas" casava com o campo e mandava a pendência ao 10)
            limpo = re.sub(r'(?:[A-Za-z]:)?[^\s:|]*[\\/][^\s|]*', ' ', m)
            for tok in re.findall(r'[A-Za-z0-9_]+', limpo):
                if tok in dono and tok not in C.CAMPOS:
                    alvo.add(dono[tok])
        if alvo:
            for n in alvo:
                por.setdefault(n, []).append(m)
        else:
            sem.append(m)
    return por, sem


def devolver(tr: T.Tracker, por: dict, origem: str, assinatura: str = ''):
    """Ticket dono volta a ready-for-agent com a orientação gravada em saidas/NN/_devolucao.md (texto solto)."""
    for nn, msgs in por.items():
        p = tr.saida(nn) / '_devolucao.md'
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, 'a', encoding='utf-8') as f:
            f.write(f'\n## {agora()} — {origem}\n' + '\n'.join(f'- {m}' for m in msgs) + '\n')
        t = tr.ticket(nn)
        if t.status != 'ready-for-agent':
            tr.gravar_status(nn, 'ready-for-agent')
        T._evento(tr, nn, t.status, 'ready-for-agent', 'supervisor', tipo='devolvido', origem=origem, falhas=len(msgs),
                  assinatura=assinatura, motivos=[m[:300] for m in msgs[:5]])


# ------------------------------------------------------------------------------------------------- tickets determinísticos

def _py(script: str, *args, cwd=None, timeout=4 * 3600) -> tuple:
    limite = os.environ.get('DIAG_V2_PRAZO_MONOTONICO')
    if limite is not None:
        timeout = min(timeout, float(limite) - time.monotonic())
        if timeout <= 0:
            return 124, 'orçamento de tempo atingido antes do processo determinístico'
    cmd = [sys.executable, '-I', '-X', 'utf8', str(AQUI / script), *map(str, args)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=cwd,
                           timeout=timeout)
        return r.returncode, (r.stdout or '') + (r.stderr or '')
    except subprocess.TimeoutExpired as e:
        return 124, f'[ERRO] tempo esgotado ({timeout} s): {e}'


def det_01(tr: T.Tracker, opts) -> str:
    d = tr.raiz.parent.parent
    (d / 'docs' / 'agents').mkdir(parents=True, exist_ok=True)
    (d / 'docs' / 'adr').mkdir(parents=True, exist_ok=True)
    nome = tr.cli.name
    T._gravar(d / 'docs' / 'agents' / 'issue-tracker.md',
              '# Issue tracker: local markdown\n\nOs tickets do diagnóstico ficam em '
              '`.scratch/diagnostico/issues/NN-<slug>.md` (feature `diagnostico`).\nStatus: ready-for-agent, claimed, '
              'aguardando-diego, done. Mudanças só pela rotina tickets.py; histórico em eventos.jsonl.\n'
              'Sem rótulos de triagem.\n')
    T._gravar(d / 'docs' / 'agents' / 'domain.md',
              f'# Domain docs: single-context\n\nUm contexto só: o diagnóstico tributário de {nome}.\n'
              'Glossário em `GLOSSARY.md`; decisões em `docs/adr/`.\n')
    cl = d / 'CLAUDE.md'
    if not (cl.is_file() and '## Agent skills' in cl.read_text(encoding='utf-8')):
        T._gravar(cl, f'# {nome} — Diagnóstico\n\n## Agent skills\n\n### Issue tracker\nLocal markdown em '
                      '`.scratch/diagnostico/issues/`. Ver `docs/agents/issue-tracker.md`.\n\n### Triage labels\n'
                      'Não usados.\n\n### Domain docs\nSingle-context. Ver `docs/agents/domain.md`, `GLOSSARY.md` e '
                      '`docs/adr/`.\n')
    dec = tr.raiz / 'decisoes.md'
    # 2.3.6 (CLIENTE_910 119): a fixação da versão grava em decisoes.md antes do 01; só a existência do arquivo não basta
    anterior = dec.read_text(encoding='utf-8') if dec.is_file() else ''
    if '**Alcance:**' not in anterior:
        dec.unlink(missing_ok=True)
    if not dec.is_file():
        alcance = 'até o PF, com Sumário, evidências e e-mail gerados (ticket 98)' if opts.alcance == 'sumario' \
            else 'até o PF'
        T._gravar(dec, '# Decisões da rodada\n\n'
                       f'- **Alcance:** {alcance}.\n'
                       f'- **Modelo:** processos de investigação em {opts.modelo}, esforço {opts.esforco} '
                       '(decisão de 25/11/2026), lançados pelo supervisor.\n'
                       '- **Delegação:** confirmações de processo delegadas; decisão técnica é do agente, gravada como '
                       'ADR; o que depende do cliente ou de ação externa vira pendência (ticket 95).\n'
                       + (('\n' + anterior.strip() + '\n') if anterior.strip() and '**Alcance:**' not in anterior else ''))
    # 2.3.4 (CLIENTE_910 119): ressalvas de integridade do manifesto do BAT chegam a todo worker (decisoes.md vai no prompt)
    import manifesto_bat as MB
    txt = MB.resumo(tr.cli)
    if txt and '## Ressalvas do BAT' not in dec.read_text(encoding='utf-8'):
        T._gravar(dec, dec.read_text(encoding='utf-8').rstrip() + '\n\n## Ressalvas do BAT (manifesto_bat.json)\n\n'
                  + txt + '\n')
    return 'setup gravado'


def det_02(tr: T.Tracker, opts) -> str:
    argumentos_f1 = []
    if getattr(opts, 'executor', None):
        import triagem_pareto as TP
        idx = TP.inventario_persistido(tr)
        if idx['manifesto'] == 'ausente' and any(a['processada_visual'] for cs in idx['consultas'].values() for a in cs):
            argumentos_f1.append('--so-conferir')
    c1, o1 = _py('rodar_f1.py', tr.cli, *argumentos_f1)
    c2, o2 = _py('preparar.py', tr.cli)
    s = tr.saida('02')
    s.mkdir(parents=True, exist_ok=True)
    T._gravar(s / 'preparacao.log', o1 + '\n' + o2)
    f1 = T._ler_json(tr.base / 'f1.json', {}) or {}
    lim = [f'consulta {c} continua bruta depois do F1 (aba única "Planilha"); fica fora da análise' for c in
           f1.get('brutas') or []]
    prep = tr.base / 'PREPARACAO.md'
    if prep.is_file():
        lim += [ln.strip() for ln in prep.read_text(encoding='utf-8').splitlines() if '[ERRO]' in ln]
    # 2.3.16 (caso de referência): o PREPARACAO.md registra a etapa com erro numa tabela, sem "[ERRO]"; a falha do tema69 sumia.
    # A etapa que falhou entra nas limitações pelo preparacao.json, com a causa.
    pj = T._ler_json(tr.base / 'preparacao.json', {}) or {}
    for e in (pj.get('etapas') if isinstance(pj, dict) else pj) or []:
        if isinstance(e, dict) and e.get('estado') == 'erro':
            causa = ((e.get('erros') or [''])[-1] or (e.get('stderr') or '').strip().splitlines()[-1:] or [''])
            causa = causa if isinstance(causa, str) else causa[0]
            lim.append(f'preparação: etapa {e.get("etapa")} falhou ({causa[:200]}); o papel dela não existe nesta rodada')
    # 2.3.5: leitura do manifesto do BAT (resultados reaproveitados, indícios BAT_* no papel, limitações expressas)
    import manifesto_bat as MB
    try:
        lei = MB.gravar(tr.cli)
        lim += [f'BAT: {t}' for t in lei.get('limitacoes') or []]
    except Exception as erro:              # noqa: BLE001
        lim.append(f'BAT: manifesto não lido ({type(erro).__name__}: {erro}); preparação pelo procedimento anterior')
    j = T._ler_json(s / 'julgamento.json', {}) or {}
    j['limitacoes'] = sorted(set((j.get('limitacoes') or []) + lim))
    T._gravar(s / 'julgamento.json', json.dumps(j, ensure_ascii=False, indent=1))
    T._gravar(s / 'resumo.md', f'# Ticket 02\n\n- rodar_f1.py: código {c1}\n- preparar.py: código {c2}\n'
                               f'- limitações: {len(j["limitacoes"])}\n')
    return f'rodar_f1={c1} preparar={c2}'


def det_03(tr: T.Tracker, opts) -> str:
    presentes = {m[1] for p in tr.d.glob('*.xlsx') if (m := re.match(r'^(\d{3})\b', p.name))}
    faltam = [c for c in ('098', '100', '101') if c not in presentes]
    log = ''
    if faltam:
        cod, log = _py('central_analises.py', tr.cli, timeout=3600)
        presentes = {m[1] for p in tr.d.glob('*.xlsx') if (m := re.match(r'^(\d{3})\b', p.name))}
        faltam = [c for c in ('098', '100', '101') if c not in presentes]
    s = tr.saida('03')
    s.mkdir(parents=True, exist_ok=True)
    j = T._ler_json(s / 'julgamento.json', {}) or {}
    j['limitacoes'] = sorted(set((j.get('limitacoes') or []) + [
        f'papel {c} da Central ausente: central_analises.py não o gerou ({(log.strip().splitlines() or ["sem saída"])[-1][:200]})'
        for c in faltam]))
    T._gravar(s / 'julgamento.json', json.dumps(j, ensure_ascii=False, indent=1))
    sem_roteiro = consultas_sem_roteiro(tr)
    if sem_roteiro:
        # D13 (440, 2.2.10): o papel 106 da Central não tinha ponto no roteiro; o motor abre ROTEIRO_106, que nunca
        # fecha, e só o 91 mostrava. Aqui aparece no início, com o que fazer.
        j = T._ler_json(s / 'julgamento.json', {}) or {}
        j['limitacoes'] = sorted(set((j.get('limitacoes') or []) + [
            f'consulta {c} sem ponto no roteiro do checklist (references/checklist_pontos.txt): o fechamento abre '
            f'ROTEIRO_{c} e não conclui até o roteiro ser atualizado' for c in sem_roteiro]))
        T._gravar(s / 'julgamento.json', json.dumps(j, ensure_ascii=False, indent=1))
        T._evento(tr, '03', 'claimed', 'roteiro_sem_ponto', 'supervisor', tipo='roteiro_sem_ponto', consultas=sem_roteiro)
    # 2.3.5: inventário do BAT (consultas.ausentes/inaplicaveis do manifesto válido) sem reler as planilhas
    lei = T._ler_json(tr.base / 'bat_leitura.json', {}) or {}
    if lei.get('usar'):
        # 2.3.9 (CLIENTE_910 119): fora do julgamento.json, cujo contrato só aceita as chaves do analista
        T._gravar(s / 'inventario_bat.json', json.dumps({
            'inaplicaveis': lei.get('inaplicaveis') or [], 'ausentes': lei.get('ausentes') or [],
            'consultas_lidas_por_inteiro': sorted(lei.get('consultas_lidas_por_inteiro') or {}),
            'consultas_comprometidas': lei.get('consultas_comprometidas') or []}, ensure_ascii=False, indent=1))
        j = T._ler_json(s / 'julgamento.json', {}) or {}
        j['limitacoes'] = sorted(set((j.get('limitacoes') or []) + [
            f"consulta {i.get('codigo')} inaplicável pelo F1 ({i.get('motivo')}): fora de investigação, salvo prova em "
            'contrário' for i in lei.get('inaplicaveis') or []]))
        T._gravar(s / 'julgamento.json', json.dumps(j, ensure_ascii=False, indent=1))
    T._gravar(s / 'resumo.md', f'# Ticket 03\n\n- papéis da Central ausentes: {", ".join(faltam) or "nenhum"}\n'
                               f'- consultas sem ponto no roteiro: {", ".join(sem_roteiro) or "nenhuma"}\n'
                               f'- manifesto do BAT: {lei.get("estado") or "não lido"}\n')
    return f'faltam={faltam} sem_roteiro={sem_roteiro}'


def consultas_sem_roteiro(tr: T.Tracker) -> list:
    """Códigos de consulta presentes na pasta para os quais o motor criaria ROTEIRO_<código>, pela mesma função do
    fechamento (checklist_execucao.pontos_de_roteiro)."""
    try:
        import checklist_execucao as ce
        from linhas_consultas import fontes
        from recibos_checklist import codigos_do_nome
    except ImportError:
        return []
    mapeados = {c for origens, _ in ce.roteiro(SKILL / 'references' / 'checklist_pontos.txt').values() for c in origens}
    codigos = {c for p in fontes(tr.d, (), ()) if p.suffix.lower() in ('.xlsx', '.xlsm')
               and p.parent.name.casefold() != 'consultas vazias' for c in codigos_do_nome(p.name)}
    return sorted(k.replace('ROTEIRO_', '') for k in ce.pontos_de_roteiro(codigos, mapeados))


class Retorno:
    """Resultado de um ticket de máquina: mensagem e, quando reprova, os itens estruturados e para quem devolver. Quem
    devolve é o supervisor (assinatura, correção mecânica, recuperação), não a rotina."""
    def __init__(self, msg: str, itens=None, por=None, por_texto=None, sem=None):
        self.msg, self.itens, self.por = msg, list(itens or []), dict(por or {})
        self.por_texto, self.sem = dict(por_texto or {}), list(sem or [])

    def reprovou(self) -> bool:
        return bool(self.itens or self.por or self.por_texto or self.sem)

    def __str__(self):
        return self.msg


def _especificacao(tr: T.Tracker) -> Path:
    return tr.an / 'especificacao.json'


def _mensagens(texto: str) -> list:
    """Linhas que o fechamento acusa: [ERRO], [PENDENCIA] e os pontos abertos do checklist ("ABERTO n · ...")."""
    return [m.group(0).strip() for m in re.finditer(r'(?:\[(?:ERRO|PENDENCIA)\]|ABERTO \d+ ·|PENDÊNCIA ·)[^\n]+', texto)]


def juntar_e_montar(tr: T.Tracker):
    """O mesmo que `tickets.py juntar`: junção E montagem da especificacao.json. Na correção da 451 (25/11/2026) o
    supervisor só juntava: o 94 fechou sobre a especificação das 21:57 e acusou 11 pendências que a saída já não tinha."""
    T.juntar(tr.cli, substituir=True)
    return T.montar_spec(tr.cli)


def _resumo(tr: T.Tracker, nn: str, texto: str):
    s = tr.saida(nn)
    s.mkdir(parents=True, exist_ok=True)
    T._gravar(s / 'resumo.md', f'# Ticket {nn} (máquina, supervisor)\n\n- {agora()}: {texto}\n')


def _reprovacao(tr: T.Tracker, itens: list, textos: list, rotulo: str) -> Retorno:
    """Itens estruturados vão ao produtor (ou ao investigador, se o dado falta); texto solto (junção, rotinas) vai pelo
    índice de donos. Avisos nunca entram."""
    por, sem_i = C.rotear_itens(tr, itens)
    por_t, sem_t = rotear(tr, textos) if textos else ({}, [])
    resp = sorted(set(por) | set(por_t))
    return Retorno(f'{rotulo}: {len(itens) + len(textos)} pendência(s); responsáveis {resp}'
                   + (f'; sem responsável {len(sem_i) + len(sem_t)}' if sem_i or sem_t else ''),
                   itens=itens, por=por, por_texto=por_t, sem=[i['mensagem'] for i in sem_i] + sem_t)


def _linhas_erro(e) -> list:
    """A junção acusa todos os conflitos de uma vez, um por linha (D12): cada um vai ao seu responsável."""
    linhas = [x for x in str(e).splitlines() if x.strip()]
    return linhas if linhas and all(x.startswith(('conflito no checklist', 'contrato da saída')) for x in linhas) else [str(e)]


def det_90(tr: T.Tracker, opts):
    try:
        juntar_e_montar(tr)
    except T.ErroTicket as e:
        return _reprovacao(tr, [], _linhas_erro(e), 'junção recusada')
    r = T.aceite(tr.cli, '90')
    if not r.ok:
        textos = [f for f in r.falhas if not f.startswith('validação prévia')]
        itens = C.itens_validacao(T._ler_json(tr.raiz / '_validacao90' / 'validacao.json', {}) or {})             if len(textos) < len(r.falhas) else []
        return _reprovacao(tr, itens, textos, 'aceite do 90 reprovado')
    _resumo(tr, '90', 'junção e especificação montadas; validação sem erro nem pendência')
    return 'junção e validação ok'


GRAVIDADE = {'Alto': 'alta', 'Médio': 'media', 'Medio': 'media', 'Baixo': 'baixa'}
TRATAMENTO = {'resolvido': 'corrigido', 'nao_procede': 'mantido', 'pendencia_externa': 'pendente', 'divergencia': 'divergencia'}


_RX_RV_ID = re.compile(r'\bRV-([A-Z]?)(\d+)\b')
_RX_RV_GRAU = re.compile(r'\s*\[(?:Alto|Médio|Medio|Baixo)\]')


def materiais_do_pacote(tr: T.Tracker) -> list:
    import auditoria as AUD
    import encerramento
    pac = encerramento.pacote_mais_recente(tr.an)      # o pacote do 91, que o 92 revisa (ainda sem revisão)
    if pac is None or not (pac / 'achados.json').is_file():
        return []
    reg = T._ler_json(pac / 'achados.json', {}) or {}
    return AUD.materiais(reg.get('achados') or [], T.MATERIALIDADE)


def dominios_a_auditar(tr: T.Tracker) -> list:
    """Os três domínios, sempre: sem achado material, o auditor ainda examina as conclusões de ausência (omissões)."""
    import auditoria as AUD
    return list(AUD.DOMINIOS)


def _normalizar_ids(corpo: str, letra: str) -> str:
    """Ids do eixo na letra do eixo e únicos dentro dele (só o formato muda; o conteúdo do apontamento não).

    2.3.12 (CLIENTE_910 119): o revisor do Plano numerou RV-R1; o id passa à letra do eixo (RV-P1).
    P1-27 (caso de referência; também na 449 e na 453): trocar só a letra fazia colidir ids distintos (RV-A1 do revisor do
    Plano virava o RV-P1 que já existia), e o revisor que numera por frente repete RV-P1; sem id único, o verificador do
    93 não tinha como dar veredito por apontamento e o registro marcava o RV como pendente. Cada apontamento
    ("RV-X<n> [grau]") recebe id próprio: os que já estão na letra do eixo mantêm o número na primeira ocorrência; os
    outros mantêm o número se estiver livre, senão recebem o próximo livre. As citações seguem o id original."""
    defs = [m for m in _RX_RV_ID.finditer(corpo) if _RX_RV_GRAU.match(corpo, m.end())]
    usados, mapa, novo = set(), {}, {}
    for m in defs:                                   # 1ª passada: já na letra do eixo (ou sem letra)
        n = int(m[2])
        if m[1] in ('', letra) and m[0] not in mapa and n not in usados:
            mapa[m[0]], novo[m.start()] = n, n
            usados.add(n)
    for m in defs:                                   # 2ª passada: outra letra ou repetição
        if m.start() in novo:
            continue
        n = int(m[2])
        if m[0] in mapa or n in usados:
            n = max(usados, default=0) + 1
        mapa.setdefault(m[0], n)
        novo[m.start()] = n
        usados.add(n)

    def troca(m):
        n = novo.get(m.start())
        if n is None:
            n = mapa.get(m[0], int(m[2]))
        return f'RV-{letra}{n}'
    return _RX_RV_ID.sub(troca, corpo)


def registrar_revisao(tr: T.Tracker):
    """revisao_independente.json na versão final (o conferir_entrega do 98 exige): os RV de revisao.md com a gravidade e
    o veredito do auditor do 93 (verificacao.json). Sem veredito, o tratamento fica "pendente" (Alto pendente reprova a
    entrega, como deve)."""
    versoes = sorted((tr.an / 'Execucoes PF' / 'diagnosticos').glob('*/achados.json'))
    rv_path = tr.raiz / 'revisao.md'
    if not versoes or not rv_path.is_file():
        return None
    v = T._ler_json(tr.saida('93') / 'verificacao.json', {}) or {}
    escopo = AP.apontamentos(tr, incluir_baixos=True)
    itens = AP.verificados(tr, v.get('itens') or {}, escopo)
    aponts, eixo = [], ''
    for linha in rv_path.read_text(encoding='utf-8-sig').splitlines():
        ex = re.match(r'^#{1,3}\s+(Regras|Plano|Assertividade)\b', linha)
        if ex:
            eixo = ex[1]
            continue
        m = re.search(r'(RV-[A-Z]?\d+)\s*\[(Alto|Médio|Medio|Baixo)\]\s*([^\n]*)', linha)
        if not m:
            continue
        rv = escopo[m[1]]
        e = itens.get(m[1], {})
        trat = TRATAMENTO.get(e.get('estado'), 'pendente')
        aponts.append({'id': m[1], 'alvo': rv['alvo'], 'rodada_id': rv['rodada'], 'eixo': eixo,
                       'rv_sha': rv['rv_sha'], 'vinculo': e.get('vinculo'), 'gravidade': GRAVIDADE[m[2]], 'descricao': m[3][:400],
                       'tratamento': trat, 'justificativa': str(e.get('evidencia') or e.get('falta') or '')[:600]})
    rodada = 1 + len(list(tr.raiz.glob('revisao_rodada*.md'))) + len(
        list((tr.saida('93') / 'historico-rv').glob('*/revisao.md')))
    corpo = {'rodada': rodada, 'revisor': (v.get('verificador') if itens else None) or 'revisão independente (92)',
             'data': datetime.now().strftime('%Y-%m-%d'), 'apontamentos': aponts,
             'origem': 'supervisor: revisao.md + saidas/93/verificacao.json',
             'revisao_sha256': AP.sha(rv_path)}
    destino = versoes[-1].parent / 'revisao_independente.json'
    if destino.exists():
        anterior = T._ler_json(destino, {})
        if all(anterior.get(k) == corpo[k] for k in ('apontamentos', 'revisor', 'origem', 'revisao_sha256')):
            return destino
        raise ValueError('Revisão já registrada. Preserve o pacote histórico e use a versão correta.')
    T._gravar(destino, json.dumps(corpo, ensure_ascii=False, indent=1))
    return destino


def itens_sobreposicao(out: str) -> list:
    """Erros de sobreposição do motor ("SOBREPOSICAO_<TIPO>: <achado>: ..."), um item por achado, com o achado como chave."""
    out_ = []
    for m in re.finditer(r'(SOBREPOSICAO_[A-Z_]+):\s*([A-Za-z][A-Za-z0-9_]*):[^|\n]*', out or ''):
        it = {'nivel': 'erro', 'tipo': m[1], 'chave': m[2], 'mensagem': m[0].strip()}
        if it not in out_:
            out_.append(it)
    return out_


def det_fechar(nn: str):
    def f(tr: T.Tracker, opts) -> str:
        if nn == '94':
            try:
                juntar_e_montar(tr)
            except T.ErroTicket as e:
                return _reprovacao(tr, [], _linhas_erro(e), f'junção recusada ({nn})')
        inicio = time.time()   # o que o fechar grava nesta execução (tolerância de 2 s: resolução do relógio de arquivo)
        cod, out = _py('fechar.py', _especificacao(tr))
        s = tr.saida(nn)
        s.mkdir(parents=True, exist_ok=True)
        T._gravar(s / 'fechar.log', out)
        _resumo(tr, nn, f'fechar.py código {cod}')
        if cod != 0:
            # código 1 (validação prévia): os itens estruturados do validador (validacao_previa.json desta execução);
            # código 2 (trabalho local: pontos abertos do checklist): as linhas do fechamento, pelo índice de donos
            vp = tr.base / 'validacao_previa.json'
            itens = C.itens_validacao(T._ler_json(vp, {}) or {}) if vp.is_file() and vp.stat().st_mtime >= inicio - 2 else []
            linhas = [m for m in _mensagens(out) if not m.startswith('[ERRO] especificação reprovada')]
            # com itens estruturados, [ERRO]/[PENDENCIA] já estão neles; ficam só os pontos abertos do checklist
            textos = [m for m in linhas if not m.startswith(('[ERRO]', '[PENDENCIA]'))] if itens else linhas
            # Pontos abertos e abas sem destino vêm estruturados do próprio motor (o texto do fechar troca números por
            # "#" e corta o motivo: na 444 o 105_ROTAS voltou 6 vezes sem a causa "papel 104/105 ... regravados").
            rc = tr.base / 'recibos_checklist.json'
            if rc.is_file() and rc.stat().st_mtime >= inicio - 2:
                ab = (T._ler_json(rc, {}) or {}).get('abertos') or {}
                if ab:
                    itens += [{'nivel': 'pendencia', 'tipo': 'CHECKLIST_ABERTO', 'chave': k, 'mensagem': f'{k}: {v}'}
                              for k, v in sorted(ab.items())]
                    textos = [m for m in textos if not m.startswith('ABERTO ')]
            pacotes = sorted((tr.an / 'Execucoes PF' / 'diagnosticos').glob('*/cobertura_de_linhas.json'))
            if pacotes and pacotes[-1].stat().st_mtime >= inicio - 2:
                sem = (T._ler_json(pacotes[-1], {}) or {}).get('abas_sem_trilha') or []
                if sem:
                    itens += [{'nivel': 'pendencia', 'tipo': 'COBERTURA_DE_LINHAS', 'chave': Path(a['fonte']).name,
                               'mensagem': f"{a['fonte']} › {a['aba']}: {a.get('linhas_com_conteudo')} linha(s) sem destino "
                                           'comprovado'} for a in sem]
                    textos = [m for m in textos if 'COBERTURA_DE_LINHAS' not in m]
            # 2.3.4 (112): o motor que para em sobreposição ("SOBREPOSICAO_*: <achado>: ...") vira item com a chave do
            # achado (a frente que o gravou); antes o texto ia ao índice de donos e chegou a um ticket sem relação (10)
            sob = itens_sobreposicao(out)
            if sob:
                vistos = {(i.get('tipo'), i.get('chave')) for i in itens}
                itens += [i for i in sob if (i['tipo'], i['chave']) not in vistos]
                textos = [t for t in textos if 'SOBREPOSICAO_' not in t]
            ret = _reprovacao(tr, itens, textos, f'fechar código {cod}')
            if not ret.reprovou():
                ret.sem = [f'fechar código {cod} sem pendência identificável: {out[-800:]}']
            return ret
        if nn == '94':
            destino = registrar_revisao(tr)
            if destino:
                return f'fechar código 0; revisão registrada na versão ({destino.parent.name})'
        return f'fechar código {cod}'
    return f


EXECUTORES = {'01': det_01, '02': det_02, '03': det_03, '90': det_90, '91': det_fechar('91'), '94': det_fechar('94')}


# ------------------------------------------------------------------------------------------------------------ o pedido

def _secoes_despacho() -> dict:
    txt = (SKILL / 'references' / 'despacho.md').read_text(encoding='utf-8')
    partes, atual = {}, None
    for ln in txt.splitlines():
        if ln.startswith('## '):
            atual = ln[3:].strip()
            partes[atual] = []
        elif atual:
            partes[atual].append(ln)
    return {k: '\n'.join(v).strip() for k, v in partes.items()}


# O worker Claude só tem Bash(python *): `cd ... && python` é negado e ele terminava sem rodar o aceite (449, 10/12/2026)
CMD_TERMINAL = ('Comandos de terminal começam por `python`, sem `cd`, `&&`, `;` ou `|`: a pasta atual já é a raiz do '
                'cliente.')
CMD_ACEITE = f'O aceite é `python "{AQUI / "tickets.py"}" aceite . NN`; rode-o antes de terminar.'

MODO_PROCESSO = """Modo processo: você é um processo sem interação lançado pelo supervisor do diagnóstico. O supervisor já
marcou o(s) ticket(s) como `claimed` e confere o aceite depois de você: não mude o Status. Não abra subagentes e não use
execução em segundo plano: rode comandos longos em primeiro plano (timeout de até 600000 ms). Leia sob demanda só as
referências que o ticket e este pedido indicam. """ + CMD_TERMINAL + """ Termine quando o aceite de cada ticket seu der
ACEITO, ou quando não houver mais trabalho local possível (diga o que falta e por quê). """ + CMD_ACEITE

MODO_PARETO = """O supervisor executa o gate formal. Rode apenas checagens necessárias à autoria; não repita o aceite
integral nem o fechamento. Use arquivos de saída persistidos, consultas agregadas e recortes pequenos. Limite saídas de
terminal a contagens, erros e amostras. Não inicie outro CLI de IA, API de modelo, agente ou diagnóstico. A falta de
fonte é lacuna documentada. Nenhum tema pode ser excluído por baixo valor."""


def pedido(tr: T.Tracker, nns: list, papel: str = 'executor', orientacao: str = '', ident: str = '',
           compacto: bool = False) -> str:
    frente = all(10 <= int(n) <= 81 for n in nns)
    recortado = compacto and (papel.startswith('revisor:') or nns == ['93'] or frente or set(nns) <= {'04','05'})
    secs = {} if recortado else _secoes_despacho()
    raiz, skill = str(tr.cli), str(SKILL)
    blocos = [MODO_PROCESSO, f'Seu identificador: `{ident}`.']
    if recortado:
        blocos.append(f'Projeto: `{raiz}`. Skill: `{skill}`. Contratos e critérios de prova: seção do ticket em '
                      '`<skill>\\references\\tickets.md` e campos pertinentes em `contratos.md`. '
                      'A orientação abaixo aponta as evidências e os arquivos da rodada.')
        if set(nns) <= {'04', '05'}:
            blocos.append('Leia seus tickets, o inventário, as decisões e somente as fontes pertinentes disponíveis. '
                          'Abra os arquivos com Python, limitando a saída. Cite caminhos relativos à empresa. '
                          'Use _Análise das consultas sob 2. Diagnóstico. '
                          + ('04: grave GLOSSARY.md e contexto.md nessa pasta e perfil em saidas/04/julgamento.json. '
                             if '04' in nns else '')
                          + ('05: grave docs/adr/*.md nessa pasta e escopo em saidas/05/julgamento.json. '
                             if '05' in nns else '')
                          + 'As saídas ficam em .scratch/diagnostico/saidas. Registre lacunas, sem inferir dados ausentes.')
        if frente:
            blocos.append('Registre destino para cada item do escopo. Separe oportunidade, risco, compliance, '
                          'inaplicabilidade comprovada, documento faltante e lacuna. Se houver valor, cite fonte e '
                          'recorte por competência, fórmula, premissa e aproveitamentos anteriores. Use cálculos '
                          'persistidos e rotinas do motor; mantenha valores condicionais quando a prova for parcial. '
                          'Respeite as saídas autorizadas.')
    if papel == 'executor':
        blocos.append(secs.get('Parte comum', ''))
        if any(T.FRENTE_MIN <= int(n) <= T.FRENTE_MAX or n in ('80', '81') for n in nns):
            blocos.append(secs.get('Ticket de frente (10 a 79) e 80, 81', ''))
        if any(n in ('90', '91', '94') for n in nns):
            blocos.append(secs.get('Ticket de máquina com agente (90, 91, 94)', ''))
        if any(n in ('06', '07') for n in nns):
            blocos.append(secs.get('Ticket de plano (06), de tickets (07) e de revisão (92)', ''))
        outros = [n for n in nns if n in ('03', '04', '05', '93', '95', '96', '97', '98')]
        if outros:
            blocos.append(secs.get('Tickets de etapa (03, 04, 05, 93, 95, 96, 97, 98)', ''))
        blocos.append(f"Seus tickets: {', '.join(nns)}. Arquivos: " + '; '.join(
            f'`{tr.ticket(n).arquivo}`' for n in nns) + '. O que cada um faz e o aceite: '
            f'`{skill}\\references\\tickets.md`, seção do número.')
    elif papel.startswith('revisor:Assertividade-'):
        import auditoria as AUD
        dom = papel.split('-', 1)[1]
        ids = [a['id'] for a in materiais_do_pacote(tr) if AUD.dominio(a) == dom]
        blocos.append(secs.get('Auditoria tributária (92)', ''))
        if recortado:
            blocos.append('Confira as dez dimensões por achado material e a amostra negativa. Use o contrato JSON de '
                          '`<skill>\\references\\despacho.md`, seção Auditoria tributária, e cite fontes primárias lidas.')
        blocos.append(f'Seu domínio: **{dom}** — {AUD.DOMINIOS.get(dom, dom)}. Achados materiais a auditar (todos): '
                      f'{", ".join(ids) or "nenhum"}. Numere os RV a partir de RV-A{AUD.FAIXA_RV.get(dom, 1)}. Grave só '
                      f'`{tr.saida("92")}\\auditoria_{dom}.json` (o Assertividade.md é gerado dele pelo supervisor) e os '
                      f'seus scripts e papéis em `{tr.saida("92")}\\auditoria_{dom}\\`.')
    elif papel.startswith('revisor:'):
        eixo = papel.split(':', 1)[1]
        blocos.append(secs.get(f'Revisão independente (92): eixo {eixo}', ''))
        if recortado:
            blocos.append('Use o recorte para validar as premissas e controles deste eixo. Consulte o roteiro do eixo '
                          'em `<skill>\\references\\despacho.md` e abra somente as fontes requeridas pela verificação.')
        blocos.append(f'Grave só `{tr.saida("92")}\\{eixo}.md`, com os apontamentos no formato '
                      '`- RV-<letra><n> [Alto|Médio|Baixo] <ticket ou item> — <o que está errado> — <prova> — '
                      '<correção>` (letra: R Regras, P Plano, A Assertividade).'
                      + (' No eixo Assertividade, antes dos RV, um bloco `### <ID>` por achado material com as dez '
                         'dimensões e o veredito (seção "Exame por achado" acima); o aceite cobra cada dimensão com a '
                         'fonte consultada.' if eixo == 'Assertividade' else ''))
    elif papel == 'recuperador':
        blocos.append(secs.get('Recuperação de contrato', ''))
        blocos.append(f"Seus tickets: {', '.join(nns)}. Arquivos: " + '; '.join(
            f'`{tr.ticket(n).arquivo}`' for n in nns) + '.')
    elif papel == 'verificador93':
        blocos.append(secs.get('Verificação da correção (93)', ''))
    elif papel == 'conferente96':
        blocos.append(secs.get('Conferência da entrega (96)', ''))
    blocos.append(secs.get('As duas listas do fim', ''))
    blocos.append(f'"O Diego decidiu": `{tr.raiz}\\decisoes.md` e `{tr.raiz.parent.parent}\\docs\\adr\\`.')
    if orientacao:
        blocos.append('"Orientação do coordenador, a confirmar" — o que reprovou ou foi devolvido; parta da saída atual:\n'
                      + orientacao)
    txt = '\n\n'.join(b for b in blocos if b)
    # o tracker pode estar em `_Análise das consultas`: o caminho fixo do despacho criava um segundo tracker (449, 91)
    return (txt.replace('<raiz>\\2. Diagnóstico\\.scratch\\diagnostico', str(tr.raiz))
            .replace('<raiz>', raiz).replace('<skill>', skill))


def prompt_de(tr: T.Tracker, nns: list, papel: str, retomar_sessao=None, orientacao: str = '', modalidade: str = '',
              p0: bool = False, recibo=None) -> str:
    """Pedido ao worker em qualquer modalidade (P0 da homologação, caso de referência): a orientação do momento, a devolução
    gravada e TODAS as instruções vigentes (instrucoes.py) entram juntas, nunca uma no lugar da outra. O que entrou fica
    registrado em saidas/NN/_instrucoes_entregues.json (modalidade, ids e sha256)."""
    import instrucoes as INS
    vigentes, manifesto = INS.compor(tr, nns, compacto=p0)
    if retomar_sessao and orientacao:
        # Sessão retomada: o pedido original está no contexto; vão o que falta E as instruções vigentes (na 112, só as
        # falhas do aceite iam, e a revisão crítica e a ADR 0016 nunca chegaram às 13 frentes reabertas pela versão)
        prompt = ('"Orientação do coordenador, a confirmar" — o aceite reprovou ou o auditor devolveu:\n' + orientacao +
                  (('\n\n' + vigentes) if vigentes else '') +
                  '\n\nCorrija isso e responda a cada ponto das instruções vigentes, na sua saída, e rode o aceite de novo '
                  'antes de terminar.\n' + CMD_TERMINAL + ' ' + CMD_ACEITE)
        modalidade = modalidade or 'retomada_parcial'
    else:
        partes = [x for x in (orientacao, _orientacao(tr, nns), vigentes) if x]
        prompt = pedido(tr, nns, papel, '\n\n'.join(partes), ident='<ident>', compacto=p0)
        modalidade = modalidade or ('recuperacao' if papel == 'recuperador' else
                                    'retomada_nova_sessao' if orientacao else 'despacho_completo')
    if p0:
        prompt = prompt.replace(MODO_PROCESSO, MODO_PROCESSO.split(' Termine quando')[0] + '\n' + MODO_PARETO)
    if any(10 <= int(nn) <= 79 for nn in nns):
        prompt += ('\nAntes de concluir, leia references/conciliacao-evidencias.md da skill. '
                   'Registre conciliacao em cada item da carteira das famílias indicadas.')
    if papel == 'executor':
        prompt += ('\nPara registrar respostas a pontos vigentes, prepare respostas.json. '
                   'Após finalizar as saídas, execute ' + INS.REGISTRAR + ' '
                   'antes do aceite. Não edite tratamento.json diretamente.')
    if recibo is None:
        INS.registrar_entrega(tr, nns, f'{modalidade}:{papel}', manifesto, prompt)
    else:
        recibo.extend([f'{modalidade}:{papel}', manifesto])
    return prompt


def _orientacao(tr: T.Tracker, nns: list) -> str:
    partes = []
    for n in nns:
        p = tr.saida(n) / '_devolucao.md'
        if p.is_file():
            partes.append(f'Ticket {n} (devolvido):\n' + p.read_text(encoding='utf-8')[-6000:])
    return '\n\n'.join(partes)


# ------------------------------------------------------------------------------------------------------------ o processo

class Processo:
    def __init__(self, tr, opts, nns, papel, classe_, prompt, sessao=None, retomar=False, reserva=None, nivel=2,
                 segundos_restantes=None, acesso=None):
        self.acesso = acesso
        self.tr, self.nns, self.papel, self.classe = tr, nns, papel, classe_
        self.sessao = sessao or str(uuid.uuid4())
        self.ident = f'sup-{"+".join(nns)}-{papel.split(":")[-1]}-{self.sessao[:8]}'
        d = tr.raiz / 'supervisor' / 'execucoes'
        d.mkdir(parents=True, exist_ok=True)
        self.saida = d / f'{"+".join(nns)}-{papel.replace(":", "_")}-{datetime.now():%Y%m%d_%H%M%S_%f}.jsonl'
        self.inicio = time.time()
        self.reserva = reserva
        self.deslocamento_log = 0
        self.cota = False
        self.cancelado = False
        self.executor = getattr(opts, 'executor', None)
        if opts.comando_worker:      # testes: worker falso
            cmd = opts.comando_worker.split() + [str(tr.cli), ','.join(nns), papel, self.ident, self.sessao,
                                                 'retomar' if retomar else 'nova']
        else:
            # P0-13: auditoria e verificação com esforço alto; investigação e correção com o esforço da execução
            alto = papel.startswith('revisor:Assertividade') or papel == 'verificador93' or nivel == 3
            if self.executor is None or EX.origem(os.environ) != self.executor.fornecedor:
                raise EX.SemExecutor('fornecedor incompatível antes do Popen')
            cmd = self.executor.comando(sessao=self.sessao, ferramentas=FERRAMENTAS[classe_],
                                        orcamento=ORCAMENTO_USD[classe_], turnos=opts.max_turnos,
                                        esforco=opts.esforco_auditoria if alto else None)
        # DIAGNOSTICO_SCRIPTS: a skill de e-mail usa as funções desta versão (não as de outra skill instalada)
        env = dict(os.environ, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS='0', DIAGNOSTICO_SCRIPTS=str(AQUI))
        if self.executor:
            env = EX.ambiente_worker(self.executor.fornecedor, env)
            env.pop('CLAUDECODE', None)
        self.limite = min(TEMPO_MAX[classe_], getattr(opts, 'segundos_worker', TEMPO_MAX[classe_]))
        if segundos_restantes is not None:
            self.limite = min(self.limite, segundos_restantes)
        self.out = open(self.saida, 'x', encoding='utf-8')
        try:
            self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=self.out, stderr=subprocess.STDOUT,
                                      cwd=str(acesso.cwd if acesso else tr.cli), env=env, text=True, encoding='utf-8')
            if reserva:
                CTRL.registrar_worker(reserva, self.p)
            try:
                with self.p.stdin:
                    self.p.stdin.write(prompt.replace('<ident>', self.ident))
            except OSError:
                # Worker morto ao iniciar (Errno 22/EPIPE no Windows): o log e o aceite registram a falha.
                if self.p.poll() is None:
                    raise
        except BaseException:
            if hasattr(self, 'p') and self.p.poll() is None:
                self.matar()
            self.out.close()
            raise

    def vigiar_cota(self):
        if self.cota or self.executor is None:
            return self.cota
        with self.saida.open('rb') as arquivo:
            arquivo.seek(self.deslocamento_log)
            for linha in arquivo:
                if not linha.endswith(b'\n'):
                    break
                self.deslocamento_log += len(linha)
                if EX.evento_de_cota(linha):
                    self.cota = True
                    break
        return self.cota

    def terminou(self) -> bool:
        if self.p.poll() is not None:
            return True
        if time.time() - self.inicio > self.limite:
            self.matar()
            return True
        return False

    def matar(self):
        try:
            import psutil
            pai = psutil.Process(self.p.pid)
            for f in pai.children(recursive=True):
                f.kill()
            pai.kill()
        except Exception:
            self.p.kill()
        self.p.wait(timeout=30)
        self.estourou = True

    def resultado(self) -> dict:
        self.out.close()
        ler_uso = EX.uso_codex if self.executor and self.executor.fornecedor == 'codex' else metricas_execucao
        return ler_uso(self.saida, self.p.returncode, time.time() - self.inicio, getattr(self, 'estourou', False))


metricas_execucao = EX.uso_claude


# ---------------------------------------------------------------------------------------------------------- o supervisor

class Supervisor:
    def __init__(self, cliente, opts):
        self.tr = T.Tracker(cliente)
        self.opts = opts
        self.rodando: list[Processo] = []
        self.log = []
        # 2.3.16 (P1-07, 112: o aceite do 93 segurou a volta 1 h 07 min; makespan 94 min contra ~60): o aceite de quem
        # terminou roda numa fila (uma thread, um aceite por vez, como antes) e o resultado é aplicado na volta principal,
        # que segue recolhendo e despachando workers independentes. O ticket fica claimed até o resultado ser aplicado:
        # nenhum dependente começa antes, e a trava serializa todo aceite do supervisor (fila e volta principal).
        self.validando: list = []
        self._fila_aceite = None
        self._trava_aceite = threading.RLock()
        self.orcamento = None
        self.parada = None
        self.execucao_em_espera = []

    def limitado(self):
        return getattr(self.opts, 'executor', None) is not None

    def parar(self, erro):
        if self.parada is None or erro.codigo == 7:
            self.parada = erro
            self.avisar(f'[PAUSA {erro.codigo}] {erro}')

    def conferir_orcamento(self, nns=None, papel=None):
        if self.parada is not None:
            return False
        if self.orcamento:
            try:
                self.orcamento.verificar(nns, papel)
            except CTRL.Parada as erro:
                self.parar(erro)
                return False
        return True

    def avisar(self, msg):
        linha = f'[{agora()}] {msg}'
        self.log.append(linha)
        print(linha, flush=True)
        with open(self.tr.raiz / 'supervisor' / 'supervisor.log', 'a', encoding='utf-8') as f:
            f.write(linha + '\n')

    # --- início e retomada
    erros_seguidos: dict = {}
    erro_fatal = None
    validando = ()                     # padrão de quem não passou pelo __init__ (testes); o __init__ cria a lista
    _fila_aceite = None
    _trava_aceite = threading.RLock()
    orcamento = None
    parada = None
    execucao_em_espera = ()

    def erro_interno(self, onde: str, erro: Exception, ticket: str = '00') -> str:
        """2.3.10: falha dentro do supervisor ou de um validador — causa completa (tipo, mensagem, pilha) no log e em
        eventos.jsonl; devolve a assinatura (tipo + último quadro) para detectar repetição sem progresso."""
        import traceback
        quadros = traceback.extract_tb(erro.__traceback__)
        ultimo = f'{Path(quadros[-1].filename).name}:{quadros[-1].lineno}' if quadros else '?'
        pilha = ' <- '.join(f'{Path(q.filename).name}:{q.lineno} ({q.name})' for q in reversed(quadros[-6:]))
        self.avisar(f'ERRO INTERNO em {onde}: {type(erro).__name__}: {erro} [{pilha}]')
        T._evento(self.tr, ticket, '', 'erro_interno', 'supervisor', tipo='erro_interno', onde=onde,
                  erro=f'{type(erro).__name__}: {str(erro)[:400]}', pilha=pilha)
        return f'{type(erro).__name__}@{ultimo}'

    def preparar(self):
        if not self.tr.existe():
            T.iniciar(self.tr.cli)
        self.est = Estado(self.tr)
        rel = self.tr.raiz / 'supervisor' / 'relatorio.json'
        if rel.is_file():
            # A rodada anterior terminou (não caiu): tentativas e esgotados valem por rodada. Supervisor que caiu não deixa
            # relatório, e o `vigiar` o relança com os contadores (teto contra laço entre relançamentos).
            for info in self.est.dados['tickets'].values():
                info.update(reprovacoes=0, falhas=0, esgotado=False, devolucoes=0, via_agente=False,
                            devolucoes_sem_progresso=0)
                info.pop('menor_pendencia', None)
            rel.unlink()
            self.est.gravar()
        if self.opts.alcance == 'sumario' and not any(t.id == '98' for t in self.tr.tickets()):
            T.criar_apresentacao(self.tr.cli)
        self.conhecidos = self._arquivos_tickets()
        self.criadores_desde = set()
        # Ticket claimed de uma rodada anterior: processo ainda vivo é esperado; morto é reconciliado (saída preservada).
        for t in self.tr.tickets():
            if t.status != 'claimed':
                continue
            info = self.est.t(t.id)
            if vivo(info.get('pid')):
                self.avisar(f'{t.id}: processo {info["pid"]} da rodada anterior ainda vivo; aguardando')
                continue
            try:
                self.reconciliar(t.id, 'retomada')
            except Exception as erro:              # noqa: BLE001 — 2.3.10: registra e segue com os demais
                self.erro_interno(f'reconciliação do {t.id} na retomada', erro, t.id)
        try:
            self._revalidar_versao()
        except Exception as erro:                  # noqa: BLE001
            self.erro_interno('revalidação por versão', erro)

    def _revalidar_versao(self):
        """Retomada com outra versão da skill (2.2.12): o aceite novo confere os tickets done abaixo de 90 (sem refazer
        nada); o que não passa volta à fila para retomar só o que falta, na sessão do executor. Na 460 o 80 tinha
        fechado com hipóteses "a abrir pelo coordenador"; a regra nova só as cobraria se o 80 reabrisse."""
        release = T._ler_json(SKILL / 'skill_release.json', {}) or {}
        versao = release.get('versao')
        anterior = self.est.dados.get('versao_skill')
        self.est.dados['versao_skill'] = versao
        if self.limitado() and anterior in release.get('preserva_aceites_de', []):
            self.est.gravar()
            self.avisar(f'Migração operacional {anterior} → {versao}: preservados todos os tickets aceitos')
            return
        todos = [t for t in self.tr.tickets() if t.status == 'done' and classe(t.id) != 'deterministico']
        feitos = [t for t in todos if int(t.id) < 90]
        if not todos or anterior == versao:
            self.est.gravar()
            return
        reabertos = []

        def conferir(lista):
            for t in lista:
                r = T.aceite(self.tr.cli, t.id)
                if r.ok:
                    continue
                self.tr.gravar_status(t.id, 'ready-for-agent')
                if classe(t.id) == 'deterministico':     # rotina de máquina: volta à fila e roda de novo, sem sessão
                    T._evento(self.tr, t.id, 'done', 'ready-for-agent', 'supervisor', tipo='revalidado_por_versao',
                              versao=versao, anterior=anterior, falhas=len(r.falhas),
                              motivos=[x[:300] for x in r.falhas[:5]])
                    reabertos.append(t.id)
                    continue
                info = self.est.t(t.id)
                info['aguardando'] = {'bloqueadores': [], 'sessao': info.get('sessao_executor'), 'papel': 'executor',
                                      'desde': agora(), 'origem': 'versao'}
                T._evento(self.tr, t.id, 'done', 'ready-for-agent', 'supervisor', tipo='revalidado_por_versao',
                          versao=versao, anterior=anterior, falhas=len(r.falhas), motivos=[x[:300] for x in r.falhas[:5]])
                reabertos.append(t.id)
        conferir(feitos)
        # 2.2.13: entregável (92 a 98) com contrato novo (Sumário, e-mail, encerramento). Só quando nada abaixo de 90
        # reabriu: senão a reconferência dos dependentes, ao fechar a frente, já os reabre na ordem certa (sem rodar o
        # 98 sobre o pacote velho).
        if not reabertos:
            # 2.2.18 (454): inclui a junção e os fechamentos (máquina): papel de trabalho corrigido depois da junção
            # deixava o pacote final velho, e a revalidação só olhava os tickets de agente
            conferir(sorted((t for t in self.tr.tickets() if t.status == 'done' and int(t.id) >= 90),
                            key=lambda t: int(t.id)))
        feitos = todos
        self.est.gravar()
        self.avisar(f'versão {anterior or "não registrada"} → {versao}: {len(feitos)} ticket(s) conferidos pelo aceite '
                    f'novo; reabertos para retomar só o que falta: {", ".join(reabertos) or "nenhum"}')

    # --- D10: dependências criadas durante a execução e tickets claimed sem processo
    def reconciliar(self, nn: str, origem: str) -> str:
        """Ticket claimed sem processo ativo. Bloqueado (dependência nova ainda aberta): espera, com a saída preservada.
        Desbloqueado: o aceite decide sobre a saída que já existe; verde fecha sem nova execução, reprovado volta à fila
        para retomar só o que falta (a sessão do executor, com as falhas). Antes (440, D10) o done levantava "bloqueado
        por" e o ticket ficava claimed para sempre."""
        t = self.tr.ticket(nn)
        destravar(self.tr, nn)
        info = self.est.t(nn)
        falta = self.tr.bloqueado_por(t)
        if falta:
            self._aguardar(nn, falta, origem)
            return 'aguardando'
        r = T.aceite(self.tr.cli, nn)
        if r.ok:
            reabertos = T.mudar_status(self.tr.cli, nn, 'done')
            T._evento(self.tr, nn, 'claimed', 'reconciliado', 'supervisor', tipo='reconciliado', origem=origem,
                      resultado='done', reabertos=reabertos)
            self.avisar(f'{nn}: claimed sem processo ({origem}); a saída passou no aceite: done')
            return 'done'
        self.tr.gravar_status(nn, 'ready-for-agent')
        if classe(nn) != 'deterministico':
            info['aguardando'] = {'bloqueadores': [], 'sessao': info.get('sessao_executor'), 'papel': 'executor',
                                  'desde': agora(), 'origem': origem}
        T._evento(self.tr, nn, 'claimed', 'ready-for-agent', 'supervisor', tipo='reconciliado', origem=origem,
                  resultado='retomar', falhas=len(r.falhas), motivos=[x[:300] for x in r.falhas[:5]])
        self.avisar(f'{nn}: claimed sem processo ({origem}); aceite reprovado ({len(r.falhas)}): volta à fila para '
                    f'retomar só o que falta')
        return 'retomar'

    def _aguardar(self, nn: str, falta: list, origem: str, sessao=None, papel='executor'):
        """Bloqueador novo apareceu durante a execução: a saída fica como está e o ticket espera as dependências."""
        info = self.est.t(nn)
        info['esperas'] = info.get('esperas', 0) + 1
        self.tr.gravar_status(nn, 'ready-for-agent')
        destravar(self.tr, nn)
        if info['esperas'] > MAX_ESPERAS:
            info['esgotado'] = True
            info.pop('aguardando', None)
            T._evento(self.tr, nn, 'claimed', 'sem_progresso', 'supervisor', tipo='sem_progresso', bloqueadores=falta,
                      esperas=info['esperas'], motivo='cria bloqueador novo a cada retomada')
            self.avisar(f'{nn}: {info["esperas"]}ª espera por bloqueador novo ({", ".join(falta)}); esgotado nesta rodada')
            return
        info['aguardando'] = {'bloqueadores': falta, 'sessao': sessao or info.get('sessao_executor'), 'papel': papel,
                              'desde': agora(), 'origem': origem}
        T._evento(self.tr, nn, 'claimed', 'aguardando_dependencias', 'supervisor', tipo='aguardando_dependencias',
                  bloqueadores=falta, origem=origem, saida_preservada=True, esperas=info['esperas'])
        self.avisar(f'{nn}: bloqueado por {", ".join(falta)} (criados durante a execução); saída preservada, aguardando')

    def revalidar(self, nn: str) -> bool:
        """As dependências da espera fecharam: aceite sobre a saída preservada. Verde fecha sem agente; reprovado retoma
        a sessão do executor só com as falhas (não refaz o ticket)."""
        desde = self.tr.ticket(nn).desde
        if (self.est.t(nn).get('aguardando') or {}).get('origem') == 'versao':
            desde = None     # reaberto pela versão nova: o claim original é de outra rodada; vale o de agora
        # 2.2.13: o claim grava a foto da carteira do consumidor (_insumo.json); sem execução nova, a base continua a
        # da execução anterior — senão o 81 passava com a estratégia desatualizada (440, rc1)
        base = T.insumo_base(self.tr, nn) if nn in T.CONSUMIDORES_DE_CARTEIRA else None
        if not self.claim(nn, f'sup-{nn}'):
            return False
        if nn in T.CONSUMIDORES_DE_CARTEIRA:
            arq_ins = self.tr.saida(nn) / '_insumo.json'
            if base is None:
                arq_ins.unlink(missing_ok=True)
            else:
                T._gravar(arq_ins, json.dumps({'ts': agora(), 'carteira': base, 'origem': 'execucao_anterior'},
                                              ensure_ascii=False, indent=1))
        if desde:
            # O aceite procura escrita fora da saída desde o claim: vale a hora do claim original, não a da revalidação.
            arq = self.tr.ticket(nn).arquivo
            txt = arq.read_text(encoding='utf-8')
            T._gravar(arq, re.sub(r'^(\*\*Agente:\*\*.*? · ).*$', lambda m: m[1] + desde, txt, count=1, flags=re.M))
        info = self.est.t(nn)
        ag = info.pop('aguardando', None) or {}
        info['revalidacoes'] = info.get('revalidacoes', 0) + 1
        recusas = info.pop('recusas', [])
        if not recusas and self._assincrono():
            # P1-09 (migração de versão: um aceite por ticket, em série, segurava a volta)
            self._enfileirar([nn], lambda res: self._aplicar_revalidacao(nn, ag, self.fechar(nn, res[nn])),
                             'revalidacao')
            return True
        return self._aplicar_revalidacao(nn, ag, recusas or self.fechar(nn))

    def _aplicar_revalidacao(self, nn: str, ag: dict, falhas: list) -> bool:
        if not falhas:
            T._evento(self.tr, nn, 'done', 'revalidado', 'supervisor', tipo='revalidado',
                      bloqueadores=ag.get('bloqueadores', []), sem_execucao=True)
            self.avisar(f'{nn}: dependências concluídas; a saída preservada passou no aceite: done sem nova execução')
            return True
        if self.limitado() and nn == '92':
            self.despachar_revisao()
            return True
        if self.limitado() and nn == '93' and self.correcoes_93_vigentes():
            self.lancar(['93'], 'verificador93')
            return True
        deps = ag.get('bloqueadores') or []
        texto = (f'Ticket {nn}: a sua saída foi preservada; não refaça o que já está feito.\n' +
                 (f'Os tickets {", ".join(deps)}, criados durante a sua execução, já concluíram: leia as saídas deles só '
                  f'se o seu resumo depender delas.\n' if deps else '') +
                 'O que falta:\n' + '\n'.join(f'  - {x}' for x in falhas))
        T._evento(self.tr, nn, 'claimed', 'retomada_parcial', 'supervisor', tipo='retomada_parcial', falhas=len(falhas),
                  motivos=[x[:300] for x in falhas[:5]], sessao=ag.get('sessao'))
        self.lancar([nn], ag.get('papel') or 'executor', retomar_sessao=ag.get('sessao'), orientacao=texto,
                    modalidade='migracao_de_versao' if ag.get('origem') == 'versao' else 'retomada_parcial')
        return True

    def _orfaos(self, origem: str) -> bool:
        """Antes de encerrar: nenhum ticket fica claimed sem processo ativo (nem aceite em fila)."""
        ocupados = {n for x in self.rodando for n in x.nns} | self._em_validacao()
        mudou = False
        for t in self.tr.tickets():
            if t.status != 'claimed' or t.id in ocupados:
                continue
            if vivo(self.est.t(t.id).get('pid')) and self.est.t(t.id).get('pid') != os.getpid():
                self.avisar(f'{t.id}: claimed com processo {self.est.t(t.id)["pid"]} vivo fora deste supervisor')
                continue
            self.reconciliar(t.id, origem)
            mudou = True
        return mudou

    def _arquivos_tickets(self) -> set:
        return {x.name for x in self.tr.issues.glob('*.md')} if self.tr.issues.is_dir() else set()

    def _recusar(self, arq: Path, t, tipo: str, motivo: str, criadores: list, devolver=True):
        """Ticket criado durante a execução que quebraria o tracker (inválido, número repetido, bloqueador inexistente,
        ciclo) ou que repete o escopo de outro: sai de issues/ para issues_recusados/, com evento. O criador recebe o
        motivo na próxima volta (corrige o ticket ou descarta a hipótese com motivo): nada se perde em silêncio."""
        dest = self.tr.raiz / 'issues_recusados'
        dest.mkdir(parents=True, exist_ok=True)
        alvo = dest / f'{datetime.now():%Y%m%d_%H%M%S}_{arq.name}'
        arq.replace(alvo)
        nn = t.id if t else (arq.name[:2] if arq.name[:2].isdigit() else '00')
        T._evento(self.tr, nn, '', tipo, 'supervisor', tipo=tipo, motivo=motivo[:300], arquivo=alvo.name,
                  criadores=criadores)
        self.avisar(f'ticket novo {arq.name} recusado ({tipo}): {motivo[:200]}')
        if devolver:
            msg = (f'O ticket que você criou ({arq.name}) foi recusado pelo supervisor ({tipo}): {motivo[:300]}. O arquivo '
                   f'está em issues_recusados/. Grave-o de novo corrigido (frente nova: próximo número livre até 79, '
                   f'Blocked by 07) ou descarte a hipótese no resumo com o motivo.')
            for c in criadores:
                self.est.t(c).setdefault('recusas', []).append(msg)

    @staticmethod
    def _itens_escopo(t) -> set:
        return {(k, str(x).upper()) for k, v in t.escopo.items() for x in v}

    def _vigiar_tickets(self) -> bool:
        """Tickets criados durante a execução: registra cada um e quem ele passou a bloquear; recusa o que quebraria o
        grafo (ciclo, bloqueador inexistente), o número repetido e a duplicata de escopo. Enquanto o 07 (que planeja e
        renumera) roda, só observa: o aceite dele já cobre dono único e grafo sem ciclo."""
        atuais = self._arquivos_tickets()
        rodando = {n for x in self.rodando for n in x.nns} | self._em_validacao()
        self.criadores_desde |= rodando
        novos = sorted(atuais - self.conhecidos)
        if not novos:
            self.conhecidos = atuais
            self.criadores_desde = set(rodando)
            return False
        if '07' in rodando:
            return False
        cand = sorted(self.criadores_desde)
        criadores = [c for c in cand if c in CRIADORES] or cand
        antigos = {}
        for nome in sorted(self.conhecidos & atuais):
            try:
                x = T.ler_ticket(self.tr.issues / nome)
                antigos[x.id] = x
            except T.ErroTicket:
                pass
        aceitos, mudou = [], False
        for nome in novos:
            arq = self.tr.issues / nome
            try:
                t = T.ler_ticket(arq)
            except (T.ErroTicket, OSError, UnicodeDecodeError) as e:
                if rodando:
                    continue                      # pode estar sendo escrito: decide quando o criador terminar
                self._recusar(arq, None, 'ticket_invalido', str(e), criadores)
                mudou = True
                continue
            if t.id in antigos or any(a.id == t.id for a in aceitos):
                self._recusar(arq, t, 'ticket_duplicado', f'o número {t.id} já existe', criadores)
                mudou = True
                continue
            itens = self._itens_escopo(t)
            dup = next((o.id for o in list(antigos.values()) + aceitos
                        if (itens and itens <= self._itens_escopo(o)) or
                        (not itens and T._sem_acento(o.titulo).lower() == T._sem_acento(t.titulo).lower())), None)
            if dup and '07' not in criadores:
                self._recusar(arq, t, 'ticket_duplicado', f'o escopo já é do ticket {dup}', criadores, devolver=False)
                mudou = True
                continue
            aceitos.append(t)
        for _ in range(len(aceitos) + 1):
            try:
                self.tr.validar_grafo()
                break
            except T.ErroTicket as e:
                msg = str(e)
                ids = set(re.findall(r'\b\d{2}\b', msg))
                culpados = [t for t in aceitos if t.id in ids]
                if rodando and culpados:
                    # o criador ainda roda (pode gravar o bloqueador no passo seguinte): decide quando ele terminar
                    self.conhecidos = atuais - {t.arquivo.name for t in culpados}
                    return mudou
                if not culpados:
                    T._evento(self.tr, '00', '', 'grafo_invalido', 'supervisor', tipo='grafo_invalido', motivo=msg[:300])
                    self.avisar(f'grafo inválido sem ticket novo culpado: {msg[:200]}')
                    break
                t = culpados[-1]
                self._recusar(t.arquivo, t, 'ciclo' if 'ciclo' in msg else 'ticket_invalido', msg, criadores)
                aceitos.remove(t)
                mudou = True
        for t in aceitos:
            if t.status not in T.ESTADOS:
                # 2.3.0 (112): ticket criado com "Status: open" ficava fora da fronteira e o supervisor encerrava sem rodá-lo
                self.tr.gravar_status(t.id, 'ready-for-agent')
                T._evento(self.tr, t.id, t.status or '(vazio)', 'ready-for-agent', 'supervisor', tipo='status_normalizado')
        todos = self.tr.tickets()
        for t in aceitos:
            bloqueia = [x.id for x in todos if x.id != t.id and x.status != 'done' and t.id in self.tr.resolver(x)]
            T._evento(self.tr, t.id, '', 'ticket_novo', 'supervisor', tipo='ticket_novo', criadores=criadores,
                      bloqueadores=self.tr.resolver(t), bloqueia=bloqueia,
                      escopo={k: v for k, v in t.escopo.items() if v})
            for b in bloqueia:
                if self.tr.ticket(b).status == 'claimed' or self.est.t(b).get('aguardando') is not None:
                    T._evento(self.tr, b, 'claimed', 'novo_bloqueador', 'supervisor', tipo='novo_bloqueador', novo=t.id)
        if aceitos:
            self.avisar(f'tickets novos: {", ".join(t.id for t in aceitos)} (criados durante {"+".join(criadores)})')
        self.conhecidos = self._arquivos_tickets()
        self.criadores_desde = set(rodando)
        return mudou or bool(aceitos)

    # --- execução
    def _trava_propria_orfa(self, nn: str):
        """2.3.16 (caso de referência 15:47): trava deste supervisor sobre ticket que não roda nem valida e voltou à fila é
        órfã (sobrou de um claim que falhou); `travar_ticket` só libera trava de processo morto, e o ticket nunca mais
        era lançado."""
        p = self.tr.raiz / 'supervisor' / 'travas' / f'{nn}.lock'
        if not p.is_file():
            return
        dados = T._ler_json(p, {}) or {}
        ocupados = {n for x in self.rodando for n in x.nns} | self._em_validacao()
        if dados.get('pid') == os.getpid() and nn not in ocupados and self.tr.ticket(nn).status == 'ready-for-agent':
            destravar(self.tr, nn)
            T._evento(self.tr, nn, 'ready-for-agent', 'trava_orfa', 'supervisor', tipo='trava_orfa',
                      desde=dados.get('desde'), dono=dados.get('dono'))
            self.avisar(f'{nn}: trava órfã deste supervisor ({dados.get("dono")}, desde {dados.get("desde")}) liberada')

    def claim(self, nn: str, agente: str) -> bool:
        self._trava_propria_orfa(nn)
        if not travar_ticket(self.tr, nn, agente):
            return False
        try:
            t = self.tr.ticket(nn)
            if t.status != 'ready-for-agent':
                destravar(self.tr, nn)
                return False
            T.mudar_status(self.tr.cli, nn, 'claimed', agente=agente)
        except BaseException:
            # o claim não aconteceu (ex.: WinError 5 ao gravar o status no compartilhamento): a trava não pode ficar
            destravar(self.tr, nn)
            raise
        return True

    def _aceite(self, nn: str):
        import metricas as MET
        with self._trava_aceite, MET.medir('validacao', ticket=nn):
            return T.aceite(self.tr.cli, nn)

    def _em_validacao(self) -> set:
        return {n for v in self.validando for n in v['nns']}

    def _enfileirar(self, nns: list, aplicar, origem: str):
        """Aceite dos tickets em fila; `aplicar(resultados)` roda depois na volta principal."""
        if self._fila_aceite is None:
            self._fila_aceite = ThreadPoolExecutor(max_workers=1, thread_name_prefix='aceite')
        fut = self._fila_aceite.submit(lambda: {n: self._aceite(n) for n in nns})
        self.validando.append({'nns': list(nns), 'fut': fut, 'aplicar': aplicar, 'origem': origem, 'desde': time.time()})
        self.avisar(f'{"+".join(nns)}: aceite em fila ({origem}); a volta segue')

    def _recolher_validacoes(self) -> bool:
        feitos = [v for v in self.validando if v['fut'].done()]
        for v in feitos:
            self.validando.remove(v)
            try:
                res = v['fut'].result()
            except Exception as e:                 # noqa: BLE001 — vira reprovação com a causa, nunca aprovação
                self.erro_interno('aceite em fila', e, v['nns'][0])
                res = {n: T.Resultado(falhas=[f'ERRO_VALIDADOR: aceite em fila interrompido por {type(e).__name__}: {e}'])
                       for n in v['nns']}
            v['aplicar'](res)
            self.est.gravar()
        return bool(feitos)

    def drenar_validacoes(self):
        """Espera a fila e aplica tudo (fim da rodada, erro, testes)."""
        while self.validando:
            for v in list(self.validando):
                try:
                    v['fut'].result()
                except Exception as erro:                  # noqa: BLE001 — tratado no recolhimento
                    print(f'[AVISO] aceite em segundo plano falhou; resultado será recolhido: {type(erro).__name__}', file=sys.stderr)
                    pass
            self._recolher_validacoes()

    def _assincrono(self) -> bool:
        return bool(getattr(self.opts, 'aceite_em_fila', True))

    def fechar(self, nn: str, r=None) -> list:
        """Aceite e done. Devolve as falhas (vazio = fechado). `r`: o aceite já feito (fila)."""
        import metricas as MET
        if r is None:
            r = self._aceite(nn)
        if not r.ok:
            T._evento(self.tr, nn, 'claimed', 'reprovado', 'supervisor', falhas=len(r.falhas),
                      motivos=[x[:300] for x in r.falhas[:5]],
                      assinatura=C.assinatura([{'tipo': 'ACEITE', 'mensagem': x} for x in r.falhas]))
            return r.falhas
        if nn == '95':
            # uma cópia só do pedido: a da raiz do tracker (que a entrega e o Diego leem) é a da saída do 95
            novo = self.tr.saida('95') / 'pedido-documentos.md'
            if novo.is_file():
                shutil.copy2(novo, self.tr.raiz / 'pedido-documentos.md')
        with self._trava_aceite, MET.medir('done_e_reconferencia', ticket=nn):
            reabertos = T.mudar_status(self.tr.cli, nn, 'done', aceite_feito=r, adiar_reconferencia=True)
        destravar(self.tr, nn)
        if reabertos:
            self.avisar(f'{nn} done; reabertos pela reconferência: {", ".join(reabertos)}')
        return []

    def devolver_fila(self, nn: str, motivo: str):
        t = self.tr.ticket(nn)
        if t.status == 'claimed':
            self.tr.gravar_status(nn, 'ready-for-agent')
            T._evento(self.tr, nn, 'claimed', 'ready-for-agent', origem=f'supervisor: {motivo}')
        destravar(self.tr, nn)

    def deterministico(self, nn: str):
        if not self.claim(nn, 'supervisor'):
            return
        info = self.est.t(nn)
        try:
            ret = EXECUTORES[nn](self.tr, self.opts)
        except Exception as e:      # erro técnico da rotina: registra, conta como falha
            ret = f'erro {type(e).__name__}: {e}'
        ret = ret if isinstance(ret, Retorno) else Retorno(str(ret))
        if ret.reprovou():
            return self.devolucao(nn, info, ret)
        if self._ha_local_aberto() and nn in ('90', '91', '94'):
            # algo abaixo de 90 reabriu enquanto a rotina rodava: espera ele fechar
            self.devolver_fila(nn, 'trabalho local reaberto')
            self.avisar(f'{nn} (máquina): {ret.msg}; espera o trabalho local')
            return
        falhas = self.fechar(nn)
        if not falhas:
            if info.get('assinaturas'):
                T._evento(self.tr, nn, 'done', 'resolvido', 'supervisor', tipo='resolvido',
                          assinaturas=sorted(info['assinaturas']))
            self.avisar(f'{nn} (máquina) done: {ret.msg}')
            return
        # Rotina que não fecha: o ticket passa a agente especializado, com as falhas como orientação.
        self._via_agente(nn, info, ret.msg, falhas)

    def _via_agente(self, nn: str, info: dict, msg: str, falhas: list):
        info['via_agente'] = True
        self.devolver_fila(nn, 'rotina não fechou o aceite; vai a agente especializado')
        self.avisar(f'{nn} (máquina) reprovado: {msg}; {falhas[:3]} — segue com agente especializado')
        p = self.tr.saida(nn) / '_devolucao.md'
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, 'a', encoding='utf-8') as f:
            f.write(f'\n## {agora()} — rotina de máquina\nResultado: {msg}\n' + '\n'.join(f'- {x}' for x in falhas) + '\n')

    def devolucao(self, nn: str, info: dict, ret: Retorno):
        """Reprovação de 90/91/94. Ordem: (1) correção mecânica de formato no produtor, que passa no contrato do motor
        sem mudar conclusão; (2) devolução ao produtor (ou ao investigador, se o dado falta) com causa, contrato, arquivo
        e alteração; (3) mesma assinatura sem mudança na saída responsável, ou repetida: recuperação especializada, uma
        vez; (4) depois disso, esgotado. Tudo em eventos.jsonl (reprovado, correcao_mecanica, devolvido, sem_progresso,
        esgotado, resolvido)."""
        tr = self.tr
        itens = ret.itens or [{'tipo': 'TEXTO', 'chave': None, 'mensagem': m} for ms in ret.por_texto.values() for m in ms]
        ass = C.assinatura(itens + [{'tipo': 'SEM_DONO', 'chave': None, 'mensagem': m} for m in ret.sem])
        resp = sorted(set(ret.por) | set(ret.por_texto))
        # Progresso = o que falta ficou abaixo do menor já visto nesta rodada (estritamente: oscilação não conta). Só
        # devolução sem progresso consome o teto; a rodada da 444 que foi de 18 para 2 pontos não pode se esgotar.
        tam = C.tamanho(itens + [{'mensagem': m} for m in ret.sem])
        progresso = tam < info.get('menor_pendencia', float('inf'))
        if progresso:
            info['menor_pendencia'] = tam
        else:
            info['devolucoes_sem_progresso'] = info.get('devolucoes_sem_progresso', 0) + 1
        info['devolucoes'] = info.get('devolucoes', 0) + 1
        hist = info.setdefault('assinaturas', {})
        h = hist.get(ass)
        T._evento(tr, nn, 'claimed', 'reprovado', 'supervisor', origem=ret.msg[:300], assinatura=ass,
                  tentativa=(h or {}).get('repeticoes', -1) + 2, responsaveis=resp, falhas=len(itens) + len(ret.sem),
                  tamanho=tam, progresso=progresso,
                  itens=[dict({k: i.get(k) for k in ('tipo', 'chave', 'papel')}, responsavel=r)
                         for r, its in ret.por.items() for i in its][:40],
                  motivos=[i['mensagem'][:300] for i in itens[:5]] + [m[:300] for m in ret.sem[:3]])
        self.avisar(f'{nn} (máquina): {ret.msg} [assinatura {ass}]')
        # (1) correção mecânica: só formato, só quando o contrato do motor aceita o resultado
        por = {k: list(v) for k, v in ret.por.items()}
        for alvo in list(por):
            feitos = []
            for it in por[alvo]:
                d = C.reparo_mecanico(tr, alvo, it)
                if d:
                    feitos.append((it, d))
            if not feitos:
                continue
            por[alvo] = [it for it in por[alvo] if all(it is not x for x, _ in feitos)]
            r = T.aceite(tr.cli, alvo)
            st = tr.ticket(alvo).status
            T._evento(tr, alvo, st, 'correcao_mecanica', 'supervisor', tipo='correcao_mecanica', assinatura=ass,
                      alteracoes=[d for _, d in feitos], aceite='verde' if r.ok else 'reprovado')
            self.avisar(f'{alvo}: correção mecânica de formato ({len(feitos)}): {[d for _, d in feitos][:3]}')
            if r.ok and st == 'done':
                reab = T.reconferir(tr.cli, alvo)
                if reab:
                    self.avisar(f'{alvo}: reconferência reabriu {reab}')
            elif not r.ok:
                por[alvo] += [{'tipo': 'ACEITE', 'chave': None, 'mensagem': m, 'papel': 'produtor',
                               'arquivo': f'saidas/{alvo}/julgamento.json', 'campo': ''} for m in r.falhas]
            if not por[alvo]:
                del por[alvo]
        if not por and not ret.por_texto and not ret.sem:
            self.devolver_fila(nn, 'correção mecânica aplicada; junção de novo')
            return
        # (2)/(3) progresso: a saída de cada responsável mudou desde a devolução anterior desta assinatura?
        imp = {a: C.impressao(tr, a) for a in set(por) | set(ret.por_texto)}
        recuperar = False
        if h is None:
            h = hist[ass] = {'repeticoes': 0, 'recuperacoes': 0, 'desde': agora()}
        else:
            if not progresso:
                h['repeticoes'] += 1       # mesma pendência que diminuiu não é repetição improdutiva
            sem_progresso = h.get('impressoes') == imp
            if not progresso and (sem_progresso or h['repeticoes'] >= MAX_MESMA_ASSINATURA):
                if h['recuperacoes'] >= MAX_RECUPERACOES:
                    info['esgotado'] = True
                    T._evento(tr, nn, 'claimed', 'esgotado', 'supervisor', assinatura=ass, responsaveis=resp,
                              motivo='recuperação especializada já tentada; a pendência persiste')
                    self.devolver_fila(nn, 'pendência persiste depois da recuperação')
                    self.avisar(f'{nn}: assinatura {ass} persiste depois da recuperação; esgotado nesta rodada')
                    return
                recuperar = True
                h['recuperacoes'] += 1
                T._evento(tr, nn, 'claimed', 'sem_progresso', 'supervisor', assinatura=ass, responsaveis=resp,
                          saida_mudou=not sem_progresso, repeticoes=h['repeticoes'])
        h['impressoes'] = imp
        for alvo, its in por.items():
            self.devolver_itens(alvo, its, f'{ret.msg[:80]} ({nn})', ass, recuperar)
        if ret.por_texto:
            devolver(tr, ret.por_texto, f'{nn}: pendência em texto', assinatura=ass)
            if recuperar:
                for alvo in ret.por_texto:
                    self.est.t(alvo)['recuperacao'] = True
        if ret.sem and not por and not ret.por_texto:
            # ninguém produziu nem investiga o item: o próprio ticket de máquina vai a agente especializado
            return self._via_agente(nn, info, ret.msg, ret.sem)
        if ret.sem:
            # há itens com dono e itens sem: os donos corrigem os deles; os sem dono ficam com o agente especializado
            # do próprio ticket de máquina, que roda depois dos donos (antes eram ignorados e voltavam a cada volta)
            info['via_agente'] = True
            p = tr.saida(nn) / '_devolucao.md'
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, 'a', encoding='utf-8') as f:
                f.write(f'\n## {agora()} — itens sem responsável [assinatura {ass}]\n' + '\n'.join(f'- {x}' for x in ret.sem) + '\n')
            T._evento(tr, nn, 'claimed', 'sem_responsavel', 'supervisor', assinatura=ass,
                      motivos=[m[:300] for m in ret.sem[:5]])
        # Recuperação recém-lançada não é cortada pelo teto: o resultado dela é conferido na próxima volta (na 444 o teto
        # esgotou o 91 no mesmo passo em que a recuperação da 16 foi lançada, e ninguém conferiu se ela resolveu).
        if not recuperar and (info.get('devolucoes_sem_progresso', 0) >= MAX_DEVOLUCOES
                              or info['devolucoes'] >= MAX_DEVOLUCOES_TOTAL):
            info['esgotado'] = True
            T._evento(tr, nn, 'claimed', 'esgotado', 'supervisor', assinatura=ass,
                      motivo=f"teto de devoluções ({info.get('devolucoes_sem_progresso', 0)} sem progresso; "
                             f"{info['devolucoes']} no total)")
            self.avisar(f'{nn}: {info["devolucoes"]} devoluções ({info.get("devolucoes_sem_progresso", 0)} sem '
                        'progresso); esgotado nesta rodada')
        self.devolver_fila(nn, 'pendências devolvidas aos responsáveis')

    def devolver_itens(self, alvo: str, itens: list, origem: str, ass: str, recuperacao: bool):
        """Devolve ao responsável com causa, contrato, arquivo e alteração; guarda a saída de antes para a guarda."""
        tr = self.tr
        s = tr.saida(alvo)
        s.mkdir(parents=True, exist_ok=True)
        linhas = C.orientacao(alvo, itens, recuperacao)
        with open(s / '_devolucao.md', 'a', encoding='utf-8') as f:
            f.write(f'\n## {agora()} — {origem} [assinatura {ass}]' + (' — RECUPERAÇÃO' if recuperacao else '') + '\n'
                    + '\n'.join(f'- {x}' for x in linhas) + '\n')
        antes = T._ler_json(s / 'julgamento.json', {}) or {}
        T._gravar(s / '_antes_devolucao.json', json.dumps(antes, ensure_ascii=False, indent=1))
        info = self.est.t(alvo)
        info['guarda'] = {'assinatura': ass, 'itens': [{k: i.get(k) for k in ('tipo', 'chave', 'mensagem')} for i in itens]}
        if recuperacao:
            info['recuperacao'] = True
        info['esgotado'] = False
        info['reprovacoes'] = 0
        t = tr.ticket(alvo)
        if t.status != 'ready-for-agent':
            tr.gravar_status(alvo, 'ready-for-agent')
        T._evento(tr, alvo, t.status, 'ready-for-agent', 'supervisor', tipo='devolvido', origem=origem, assinatura=ass,
                  papel=sorted({i.get('papel') or '' for i in itens}), recuperacao=recuperacao,
                  itens=[{k: i.get(k) for k in ('tipo', 'chave', 'campo', 'arquivo')} for i in itens][:30])
        self.avisar(f'{alvo}: devolvido ({", ".join(sorted({i.get("papel") or "?" for i in itens}))}; '
                    f'{len(itens)} item(ns){"; recuperação" if recuperacao else ""})')

    _RX_DONO = (
        # família encerrada (sem_achado/inaplicável) por um ticket e com achado de outro (_checar_familias_cruzadas)
        (re.compile(r'família (\S+) está como \S+ no ticket (\d{2}), mas o achado \S+ do ticket (\d{2})'), 'familias'),
        # consulta declarada sem apontamentos por um ticket e usada em achado de outro (_consultas_fechadas_usadas)
        (re.compile(r'consulta (\S+) declarada "[^"]+" pelo ticket (\d{2}) e usada em achado do ticket (\d{2})'),
         'consultas_inventario'),
    )

    def _encaminhar_ao_dono(self, n: str, falhas: list, p) -> list:
        """Falha do aceite de N que só o dono de outro ticket (abaixo de 90) resolve: devolvida ao dono, com a pendência,
        como as devoluções da junção; N espera o dono fechar e revalida a saída preservada. Devolve as falhas próprias.
        caso de referência (2.3.15, 17:39): o 23 esgotou 3 tentativas porque CRED_ICMS estava sem_achado no 15 (done); o
        worker do 23 não grava fora da saída dele, e a rodada parou com 80 a 97 bloqueados."""
        por_dono, proprias = {}, []
        for f in falhas:
            m = campo = None
            for rx, cp in self._RX_DONO:
                m = rx.search(f)
                if m:
                    campo = cp
                    break
            dono = m[2] if m else None
            if not m or dono == n or dono is None or int(dono) >= 90 or not any(t.id == dono for t in self.tr.tickets()):
                proprias.append(f)
                continue
            por_dono.setdefault(dono, []).append({'tipo': 'PENDENCIA_DO_DONO', 'chave': m[1], 'campo': campo,
                                                  'arquivo': f'saidas/{dono}/julgamento.json', 'papel': 'dono',
                                                  'mensagem': f'(aceite do ticket {n}) {f}'})
        for dono, itens in por_dono.items():
            t = self.tr.ticket(dono)
            ocupado = dono in {x for q in self.rodando for x in q.nns} | self._em_validacao()
            if t.status == 'done' and not ocupado:
                ass = C.assinatura([{'tipo': i['tipo'], 'mensagem': i['mensagem']} for i in itens])
                self.devolver_itens(dono, itens, f'aceite do {n}', ass, False)
        if por_dono:
            sessao = p.sessao if p is not None and p.papel in ('executor', 'recuperador') else None
            papel = p.papel if p is not None and p.papel in ('executor', 'recuperador') else 'executor'
            if proprias:
                self.avisar(f'{n}: {sum(map(len, por_dono.values()))} pendência(s) com o dono {", ".join(sorted(por_dono))}; '
                            f'segue com as próprias')
            else:
                self._aguardar(n, sorted(por_dono), 'dono_de_outra_frente', sessao=sessao, papel=papel)
        return proprias

    def _indicacao(self, n: str, p: Processo) -> bool:
        """Agente de ticket de máquina (90/91/94) que achou o dono de uma pendência grava saidas/NN/devolver.json
        ({ticket: [mensagens]}). O supervisor valida (ticket existe e é abaixo de 90) e devolve pelo mesmo caminho das
        devoluções da rotina (assinatura, progresso, teto); a rotina volta a rodar como máquina depois. Na 444 (2.2.3)
        o agente do 91 achou o dono do DCTFWeb (15) e não tinha como encaminhar: reprovou três vezes."""
        if n not in ('90', '91', '94'):
            return False
        arq = self.tr.saida(n) / 'devolver.json'
        if not arq.is_file() or arq.stat().st_mtime < p.inicio - 2:
            return False
        pedido_ = T._ler_json(arq, {}) or {}
        existentes = {t.id for t in self.tr.tickets()}
        por = {str(k).zfill(2): [str(m) for m in (v if isinstance(v, list) else [v]) if str(m).strip()]
               for k, v in pedido_.items()}
        validos = {k: v for k, v in por.items() if k in existentes and int(k) < 90 and v}
        arq.replace(arq.with_name(f'devolver_{datetime.now():%Y%m%d_%H%M%S}.json'))
        if not validos:
            self.avisar(f'{n}: devolver.json sem ticket válido ({sorted(por)}); segue o aceite')
            return False
        info = self.est.t(n)
        info['via_agente'] = False               # depois dos donos, a rotina roda de novo como máquina
        ret = Retorno(f'agente do {n} indicou o dono da pendência', por_texto=validos)
        self.devolucao(n, info, ret)
        T._evento(self.tr, n, 'claimed', 'indicacao', p.ident, tipo='indicacao', tickets=sorted(validos),
                  motivos=[m[:300] for v in validos.values() for m in v][:5])
        return True

    def _guarda(self, n: str) -> list:
        """Correção de contrato não muda conclusão fora do alvo: desfaz o que a guarda acusa e registra."""
        info = self.est.t(n)
        g = info.get('guarda')
        s = self.tr.saida(n)
        if not g or not (s / '_antes_devolucao.json').is_file():
            return []
        antes = T._ler_json(s / '_antes_devolucao.json', {}) or {}
        depois = T._ler_json(s / 'julgamento.json', {}) or {}
        corrigido, desfeitos = C.aplicar_guarda(antes, depois, g['itens'])
        if desfeitos:
            T._gravar(s / 'julgamento.json', json.dumps(corrigido, ensure_ascii=False, indent=1))
            T._evento(self.tr, n, 'claimed', 'guarda', 'supervisor', tipo='guarda', assinatura=g['assinatura'],
                      desfeitos=desfeitos[:20])
            self.avisar(f'{n}: guarda desfez {len(desfeitos)} mudança(s) fora do alvo: {desfeitos[:2]}')
        T._evento(self.tr, n, 'claimed', 'correcao_contrato', 'supervisor', tipo='correcao_contrato', assinatura=g['assinatura'],
                  natureza=C.natureza_da_mudanca(antes, corrigido))
        return desfeitos

    def _ha_local_aberto(self) -> bool:
        return any(int(t.id) < 90 and t.status != 'done' for t in self.tr.tickets())

    def _conferir_versao(self):
        """2.3.0: antes de cada processo, a cópia fixada continua a mesma (tamanho e data de cada arquivo)."""
        cam = os.environ.get('DIAG_V2_VERSAO_CAMINHO')
        if not cam:
            return
        import versoes
        ass = versoes.assinatura_rapida(cam)
        if getattr(self, '_assinatura_versao', None) is None:
            self._assinatura_versao = ass
        elif ass != self._assinatura_versao:
            self.avisar(f'[ERRO] a versão fixada mudou durante a execução ({cam}); execução parada')
            raise SystemExit(5)

    def lancar(self, nns: list, papel='executor', retomar_sessao=None, orientacao='', modalidade=''):
        if getattr(self.opts, 'sem_ia', False):
            self.parar(CTRL.Parada('orçamento da rodada permite apenas trabalho determinístico'))
            return None
        self._conferir_versao()
        cl = 'especializado' if papel == 'recuperador' else ('auditoria' if papel != 'executor' else classe(nns[0]))
        if cl == 'deterministico':
            cl = 'especializado'     # máquina que esgotou a rotina
        reserva, insumos_eixo, alvo_rv, nivel = None, None, None, 2
        saidas_eixo, correcoes_rv, verificacao_rv = {}, None, None
        if nns == ['93'] and papel == 'verificador93' and not self.limitado():
            alvo_rv = AP.apontamentos(self.tr)
            pasta = self.tr.saida('93')
            AP.arquivar(self.tr, pasta / 'verificacao.json')
            CTRL.gravar(pasta / 'escopo-rv-p0.json', alvo_rv)
            orientacao += (' Leia escopo-rv-p0.json na saída 93. Em cada item de verificacao.json inclua '
                           'rv_sha copiado desse escopo e fontes (lista de arquivos de prova relativos à empresa).')
        if self.limitado():
            if len(self.rodando) >= self.opts.paralelo:
                if not any(nns == item[0] and papel == item[1] for item in self.execucao_em_espera):
                    self.execucao_em_espera.append((nns, papel, None, orientacao, modalidade))
                return None
            if not self.conferir_orcamento(nns, papel):
                return None
            # O prompt parte de evidências e instruções persistidas, com sessão efêmera em ambas as plataformas.
            retomar_sessao = None
            reserva = uuid.uuid4().hex
            if papel.startswith('revisor:'):
                arquivo, recorte, insumos_eixo = AP.preparar_eixo(self.tr, papel, materiais_do_pacote(self.tr))
                CTRL.gravar(arquivo, recorte)
                saidas_eixo = {p: p.stat().st_mtime_ns if p.is_file() else None for p in AP.saida_eixo(self.tr, papel)
                               if not p.name.startswith('acesso_')}
                orientacao += ('\nLeia primeiro o recorte deste eixo: ' + str(arquivo) + '. '
                               'Examine a amostra negativa, omissões, duplicidade, créditos já aproveitados, premissas '
                               'jurídicas, compliances críticos e falsos positivos materiais. Confirme na fonte '
                               'primária somente as premissas relevantes. '
                               'Se o eixo for Plano ou Regras, grave também um array JSON de caminhos relativos '
                               f'em fontes-p0-{papel.split(":", 1)[1]}.json na saída do 92.')
            elif nns == ['93']:
                alvo_rv = AP.pendentes_rv(self.tr)
                path = self.tr.saida('93') / 'escopo-rv-p0.json'
                CTRL.gravar(path, alvo_rv)
                base_rv = ('\nTrabalhe exclusivamente os RVs listados em ' + str(path) + '. '
                           'Em cada resposta, copie escopo_sha do item no escopo. '
                           'Agrupe correções que compartilham fonte ou dependência. Preserve os demais achados e '
                           'as provas aceitas. Não refaça a investigação nem a revisão inteira. ')
                if papel == 'verificador93':
                    correcoes_rv = AP.fonte(self.tr.cli, self.est.t('93')['correcoes_p0']['arquivo'],
                                            sha256=self.est.t('93')['correcoes_p0']['sha256'])
                    verificacao_rv = self.tr.saida('93') / f'verificacao-p0-{reserva}.json'
                    orientacao += (base_rv + f'Leia {correcoes_rv}. Grave {verificacao_rv}, dicionário por RV '
                                   'com estado (resolvido, nao_procede, pendencia_externa ou reaberto), evidencia, fontes e '
                                   'falta. Só use material_corrigivel=true se houver erro material e uma correção concreta. '
                                   'O supervisor compõe o recibo final; não escreva verificacao.json.')
                else:
                    correcoes_rv = self.tr.saida('93') / f'correcoes-p0-{reserva}.json'
                    orientacao += (base_rv + f'Grave {correcoes_rv}, dicionário por RV com causa, valor (ou null), fontes '
                                   '(caminhos de evidências), correcao e dependencias (IDs dos tickets afetados). '
                                   'Preserve os registros de RVs fora do escopo. O supervisor gera o resumo final.')
            elif all(10 <= int(n) <= 81 for n in nns):
                import triagem_pareto as TP
                path, nivel = TP.escopo(self.tr, nns)
                orientacao += ('\nUse o índice de triagem e saídas já processadas: ' + str(path) + '. '
                               'Nível 1: confira recibo e faça triagem simples. Nível 2: recorte direcionado. '
                               'Nível 3: verifique premissas conflitantes, documentação e risco material em profundidade. '
                               'O nível indica esforço. Responda cada ponto do escopo e registre fontes, lacunas e condição.')
        acesso, recibo = None, [] if reserva else None
        prompt = prompt_de(self.tr, nns, papel, retomar_sessao, orientacao, modalidade, p0=bool(reserva), recibo=recibo)
        try:
            if reserva:
                import instrucoes as INS
                executor = self.opts.executor
                if executor.fornecedor == 'codex':
                    acesso = EX.Acesso(self.tr, nns, papel)
                    prompt = prompt.replace(str(self.tr.cli), str(acesso.cwd))
                    if acesso.preparo:
                        prompt += ('\nAo ler cada fonte, imprima no comando o nome do arquivo aberto e uma '
                                   'amostra curta. Comprove especialmente: ' + ', '.join(acesso.leituras))
                ambiente = EX.medir_ambiente(executor, acesso.cwd if acesso else self.tr.cli)
                previsao = self.orcamento.prever(nns, papel, prompt.replace('<ident>', 'X'*128), ambiente)
                self.orcamento.verificar(nns, papel, previsao)
                if acesso:
                    acesso.conferir(executor, SKILL)
                self.orcamento.reservar(reserva, nns, papel, previsao)
                INS.registrar_entrega(self.tr, nns, *recibo, prompt)
                CTRL.registrar_worker(reserva)
            p = Processo(self.tr, self.opts, nns, papel, cl, prompt, sessao=retomar_sessao,
                         retomar=bool(retomar_sessao), reserva=reserva, nivel=nivel, acesso=acesso,
                         segundos_restantes=self.orcamento.segundos_restantes(nns) if reserva else None)
        except (OSError, ValueError, KeyError, EX.SemExecutor, CTRL.Parada) as erro:
            if acesso and acesso.temp:
                acesso.temp()
            if not reserva:
                raise
            self.parar(CTRL.Parada(f'falha de lançamento: {erro}'))
            return None
        p.insumos_eixo, p.alvo_rv = insumos_eixo, alvo_rv
        p.saidas_eixo, p.correcoes_rv, p.verificacao_rv = saidas_eixo, correcoes_rv, verificacao_rv
        for n in nns:
            info = self.est.t(n)
            info.update(pid=p.p.pid, sessao=p.sessao, papel=papel, desde=agora())
            if papel == 'executor':
                info['sessao_executor'] = p.sessao
            if p.sessao not in info['sessoes']:
                info['sessoes'].append(p.sessao)
        self.est.gravar()
        self.rodando.append(p)
        self.avisar(f'{"+".join(nns)} [{papel}] processo {p.p.pid} ({cl}{", sessão retomada" if retomar_sessao else ""})')
        return p

    def iniciar_ticket(self, nns: list) -> bool:
        if not self.conferir_orcamento():
            return False
        esperando = [n for n in nns if self.est.t(n).get('aguardando') is not None]
        mudou = any([self.revalidar(n) for n in esperando])
        nns = [n for n in nns if n not in esperando and self.claim(n, f'sup-{n}')]
        if not nns:
            return mudou
        if nns == ['92']:
            if self.limitado():
                self.despachar_revisao()
                return True
            for eixo in ('Regras', 'Plano'):
                self.lancar(['92'], f'revisor:{eixo}')
            # P0-13: o eixo Assertividade é a auditoria tributária, um auditor por tributo (só os domínios com achado
            # material); com esforço alto (comando_claude)
            for dom in dominios_a_auditar(self.tr):
                self.lancar(['92'], f'revisor:Assertividade-{dom}')
            return
        if nns == ['93'] and self.limitado() and not AP.pendentes_rv(self.tr):
            AP.resumir_93(self.tr)
            falhas = self.fechar('93')
            if falhas:
                self.parar(CTRL.Parada('93 requer aceite tributário: ' + ' | '.join(falhas[:3])))
            return True
        if nns == ['93'] and self.limitado() and self.correcoes_93_vigentes():
            self.lancar(['93'], 'verificador93')
            return True
        rec = [n for n in nns if self.est.t(n).pop('recuperacao', False)]
        if rec:
            # recuperação especializada: sessão nova (a anterior não resolveu), com causa, contrato, arquivo e alteração
            T._evento(self.tr, rec[0], 'claimed', 'recuperacao', 'supervisor', tipo='recuperacao',
                      assinatura=(self.est.t(rec[0]).get('guarda') or {}).get('assinatura', ''))
            self.lancar(nns, 'recuperador')
            return
        anterior = CADEIAS.get(nns[0]) if len(nns) == 1 else None
        sessao = self.est.t(anterior).get('sessao_executor') if anterior else None
        self.lancar(nns, retomar_sessao=sessao)

    def despachar_revisao(self):
        materiais = materiais_do_pacote(self.tr)
        eixos = ['Regras', 'Plano', *(f'Assertividade-{dom}' for dom in dominios_a_auditar(self.tr))]
        for eixo in eixos:
            papel = f'revisor:{eixo}'
            _, _, insumos = AP.preparar_eixo(self.tr, papel, materiais)
            if AP.eixo_valido(self.tr, papel, insumos):
                self.avisar(f'92 {eixo}: recibo vigente reutilizado')
            else:
                self.lancar(['92'], papel)
        self.revisao_92()

    def correcoes_93_vigentes(self):
        correcoes = self.est.t('93').get('correcoes_p0') or {}
        if not correcoes:
            return False
        try:
            a = AP.fonte(self.tr.cli, correcoes['arquivo'], sha256=correcoes['sha256'])
        except (OSError, ValueError, KeyError):
            return False
        return AP.mesma_assinatura(self.tr.cli, {**correcoes, 'arquivo': str(a)}, AP.assinatura_correcoes(self.tr, a))

    def concluir(self, p: Processo):
        r = p.resultado()
        r.update(tickets=p.nns, papel=p.papel, classe=p.classe, sessao=p.sessao, fim=agora())
        if getattr(p, 'reserva', None):
            fornecedor = p.executor.fornecedor
            r.update(fornecedor=fornecedor, modelo=p.executor.modelo or 'padrão nativo')
            if p.cota or EX.erro_de_cota(r['erro']):
                CTRL.bloquear_cota(fornecedor, r['erro'] or 'limite comunicado pelo executor')
                self.parar(CTRL.Parada(f'cota do {fornecedor} atingida', 7))
            estado = 'medido' if r['uso'] else 'uso_indisponivel'
            self.orcamento.contabilizar(p.reserva, r['uso'], r['segundos'], estado)
            CTRL.registrar_worker(p.reserva, remover=True)
            if not r['uso'] and self.parada is None:
                self.parar(CTRL.Parada('executor terminou sem telemetria de tokens'))
        if r.get('acesso_negado'):
            self.parar(CTRL.Parada(r['erro']))
        if getattr(p, 'acesso', None):
            try:
                if r['ok'] and r['uso'] and not getattr(p, 'cancelado', False):
                    p.acesso.entregar(p.saida)
            except (OSError, ValueError, EX.SemExecutor) as erro:
                r.update(ok=False, erro=f'Entrega não comprovada: {erro}')
                self.parar(CTRL.Parada(r['erro']))
            finally:
                if p.acesso.temp:
                    p.acesso.temp()
        import metricas as MET
        MET.registrar('execucao', tickets=p.nns, papel=p.papel, ok=r['ok'],
                      **{k: r.get(k) for k in ('segundos_worker_real', 'segundos_modelo', 'segundos_ferramentas',
                                               'segundos_espera_recolhimento', 'segundos_ate_recolhimento')})
        # Sessão retomada: o CLI informa o custo acumulado da sessão; o desta execução é a diferença.
        acum = self.est.dados.setdefault('custo_sessao', {})
        r['custo_usd_execucao'] = (round(r['custo_usd'] - acum.get(p.sessao, 0), 6)
                                    if r['custo_usd'] is not None else None)
        if r['custo_usd'] is not None:
            acum[p.sessao] = r['custo_usd']
        self.est.execucao(r)
        T._evento(self.tr, p.nns[0], p.papel, 'execucao', p.ident, tipo='execucao', tickets=p.nns, papel=p.papel,
                  classe=p.classe, ok=r['ok'], erro=r['erro'], custo_usd=r['custo_usd_execucao'], segundos=r['segundos'],
                  uso=r['uso'], sessao=p.sessao)
        self.avisar(f'{"+".join(p.nns)} [{p.papel}] terminou: {"ok" if r["ok"] else r["erro"]}; '
                    f'US$ {r["custo_usd_execucao"]}; carga inicial {r["carga_inicial"]}; {r["segundos"]} s')
        if getattr(p, 'cancelado', False) or (not r['ok'] and self.parada is not None):
            return
        if not r['ok']:
            return self.falha_processo(p, r)
        if p.papel.startswith('revisor:Assertividade-'):
            # P0-13: as fontes que o auditor efetivamente abriu, pela transcrição; o gate do 92 confere cada fato citado
            import auditoria as AUD
            dom = p.papel.split('-', 1)[1]
            T._gravar(self.tr.saida('92') / f'acesso_{dom}.json',
                      json.dumps(sorted(AUD.fontes_acessadas(p.saida)), ensure_ascii=False, indent=0))
        if p.papel.startswith('revisor:'):
            if self.limitado():
                materiais = materiais_do_pacote(self.tr)
                _, _, insumos = AP.preparar_eixo(self.tr, p.papel, materiais)
                falhas = (AP.aprovar_eixo(self.tr, p.papel, materiais, p.ident, insumos)
                          if insumos == p.insumos_eixo and all(a.is_file() and a.stat().st_mtime_ns != t
                                                             for a, t in p.saidas_eixo.items())
                          else ['insumos mudaram ou a evidência do eixo não foi renovada'])
                if falhas:
                    return self.lancar(['92'], p.papel, orientacao='Ajuste somente este eixo: ' + ' | '.join(falhas[:6]))
            return self.revisao_92()
        if p.papel == 'verificador93':
            if self.limitado():
                try:
                    AP.gravar_verificacao(self.tr, p.alvo_rv, p.ident, p.correcoes_rv, p.verificacao_rv)
                except ValueError as erro:
                    self.parar(CTRL.Parada(f'93: verificação sem vínculo válido: {erro}'))
                    return None
                if AP.pendentes_rv(self.tr):
                    return self.lancar(['93'], 'executor', orientacao='Segunda correção dirigida aos RVs pendentes.')
                AP.resumir_93(self.tr)
            else:
                self._rodadas_93()
        if p.nns == ['93'] and p.papel == 'executor':
            if self.limitado():
                if not p.correcoes_rv.is_file():
                    self.parar(CTRL.Parada('93 terminou sem o registro de correções desta rodada'))
                    return None
                self.est.t('93')['correcoes_p0'] = AP.assinatura_correcoes(self.tr, p.correcoes_rv)
                self.est.gravar()
            return self.lancar(['93'], 'verificador93')
        if p.nns == ['96'] and p.papel == 'executor':
            return self.lancar(['96'], 'conferente96')
        alvo = p.nns
        reprovados = {}
        prontos = []
        for n in alvo:
            if self.tr.ticket(n).status != 'claimed':
                continue
            if self._indicacao(n, p):
                continue
            falta = self.tr.bloqueado_por(self.tr.ticket(n))
            if falta:
                self._aguardar(n, falta, 'execucao', sessao=p.sessao if p.papel in ('executor', 'recuperador') else None,
                               papel=p.papel if p.papel in ('executor', 'recuperador') else 'executor')
                continue
            recusas = self.est.t(n).pop('recusas', [])
            if recusas:
                reprovados[n] = recusas
                continue
            self._guarda(n)
            prontos.append(n)
        if prontos and self._assincrono():
            self._enfileirar(prontos, lambda res: self._aplicar_aceite(p, prontos, reprovados, res), 'execucao')
            return
        self._aplicar_aceite(p, prontos, reprovados, None)

    def _aplicar_aceite(self, p: Processo, prontos: list, reprovados: dict, res):
        """Resultado do aceite de quem terminou: done, ou devolução ao mesmo processo com a lista do que falta."""
        for n in prontos:
            if res is not None:
                t = self.tr.ticket(n)
                if t.status != 'claimed':
                    continue
                falta = self.tr.bloqueado_por(t)
                if falta:
                    # uma dependência reabriu enquanto o aceite estava na fila: espera, com a saída preservada
                    self._aguardar(n, falta, 'validacao', sessao=p.sessao if p.papel in ('executor', 'recuperador')
                                   else None, papel=p.papel if p.papel in ('executor', 'recuperador') else 'executor')
                    continue
            falhas = self.fechar(n, None if res is None else res[n])
            if falhas:
                reprovados[n] = falhas
            else:
                if self.est.t(n).pop('guarda', None):
                    T._evento(self.tr, n, 'done', 'resolvido', 'supervisor', tipo='resolvido')
                self.avisar(f'{n} done')
        for n in list(reprovados):
            # 2.3.16 (P1-15): pendência que só o dono de outra frente resolve vai a ele; o ticket espera sem gastar tentativa
            proprias = self._encaminhar_ao_dono(n, reprovados[n], p)
            if proprias:
                reprovados[n] = proprias
            else:
                reprovados.pop(n)
        if not reprovados:
            return
        if self.limitado() and p.papel == 'verificador93':
            faltas = ' | '.join(f for fs in reprovados.values() for f in fs[:3])
            self.parar(CTRL.Parada(f'93 finalizado pelo verificador, mas o gate tributário reprovou: {faltas[:500]}'))
            return
        for n, falhas in reprovados.items():
            info = self.est.t(n)
            info['reprovacoes'] += 1
            if info['reprovacoes'] >= MAX_REPROVACOES:
                info['esgotado'] = True
                self.devolver_fila(n, 'esgotou as tentativas do aceite')
                self.avisar(f'{n}: aceite reprovado {info["reprovacoes"]} vezes; esgotado nesta rodada: {falhas[:5]}')
        vivos = [n for n in reprovados if not self.est.t(n)['esgotado']]
        if vivos:
            texto = '\n'.join(f'Ticket {n} — o aceite reprovou:\n' + '\n'.join(f'  - {x}' for x in reprovados[n])
                              for n in vivos)
            papel = 'executor' if p.papel in ('verificador93', 'conferente96') else p.papel   # recuperador segue
            sessao = None if p.papel in ('verificador93', 'conferente96') else p.sessao
            if p.papel == 'verificador93':
                # O auditor devolveu: o corretor (sessão do 93) corrige e um auditor novo verifica de novo.
                sessao = self.est.t('93').get('sessao_executor')
            self.lancar(vivos, papel, retomar_sessao=sessao, orientacao=texto)

    def _rodadas_93(self):
        """Limita as devoluções dentro da mesma revisão, sem importar tentativas de outro alvo."""
        ver = self.tr.saida('93') / 'verificacao.json'
        v = T._ler_json(ver, None)
        if not isinstance(v, dict):
            return
        arq = ver.with_name('rodadas.json')
        cont = T._ler_json(arq, {}) or {}
        hist = self.tr.raiz / 'divergencias.json'
        divs = T._ler_json(hist, []) or []
        escopo = AP.apontamentos(self.tr)
        mudou = False
        for nome, e in (v.get('itens') or {}).items():
            if not isinstance(e, dict):
                continue
            k = nome.split(':')[-1].split()[-1]
            rv = escopo.get(k)
            if not rv or e.get('rv_sha') != rv['rv_sha'] or 'vinculo' in e:
                continue
            fontes = e.get('fontes') or []
            if not isinstance(fontes, list) or not fontes or not all(AP._fontes(self.tr.cli, [f]) for f in fontes):
                continue
            hashes = AP._dependencias_rv(self.tr, [], fontes)
            chave = AP._vinculo(rv, hashes)
            e.update(rv, hashes=hashes, vinculo=chave, dependencias=[])
            mudou = True
            if e.get('estado') != 'reaberto':
                continue
            cont[chave] = int(cont.get(chave, 0)) + 1
            if cont[chave] >= 2:
                linha = rv['divergencia']
                ids = sorted(set(re.findall(r'\b([A-Z][A-Z0-9]*_[A-Z0-9_]+)\b', linha + ' ' + str(e.get('falta') or ''))))
                divs.append({'rv': k, 'vinculo': chave, 'rodada': rv['rodada'], 'achados': ids,
                             'rodadas': cont[chave], 'falta': str(e.get('falta') or '')[:600],
                             'apontamento': linha, 'quando': agora()})
                e['estado'] = 'divergencia'
                e['evidencia'] = (str(e.get('evidencia') or '') + f' | divergência registrada após {cont[chave]} rodadas; '
                                  'achado fora do confirmado até decisão técnica').strip(' |')
                self.avisar(f'93: {k} sem solução após {cont[chave]} rodadas; divergência registrada')
        if mudou:
            AP.arquivar(self.tr, ver, arq, hist)
            CTRL.gravar(arq, cont)
            CTRL.gravar(hist, divs)
            CTRL.gravar(ver, v)

    def revisao_92(self):
        """Os três eixos terminaram: monta revisao.md e fecha o 92."""
        if any(x.nns == ['92'] and x.papel.startswith('revisor:') for x in self.rodando):
            return
        if self.parada or any(nns == ['92'] for nns, *_ in self.execucao_em_espera):
            return
        partes = ['# Revisão independente', '']
        import auditoria as AUD
        res = {}
        for dom in AUD.DOMINIOS:
            arq = self.tr.saida('92') / f'auditoria_{dom}.json'
            if arq.is_file():
                try:
                    res[dom] = json.loads(arq.read_text(encoding='utf-8'))
                except ValueError:
                    res[dom] = {'dominio': dom, 'achados': None}
        if res:            # P0-13: o eixo Assertividade é gerado do resultado estruturado dos auditores
            T._gravar(self.tr.saida('92') / 'Assertividade.md', '# Assertividade\n\n' + AUD.markdown(res))
        for eixo in ('Regras', 'Plano', 'Assertividade'):
            arq = self.tr.saida('92') / f'{eixo}.md'
            corpo = arq.read_text(encoding='utf-8').strip() if arq.is_file() else '(eixo sem saída)'
            corpo = re.sub(r'^#+ .*\n', '', corpo, count=1) if corpo.startswith('#') else corpo
            # 2.3.12 (CLIENTE_910 119: o revisor do Plano numerou RV-R1 três vezes e o 92 entrou em laço): o id de cada eixo é
            # normalizado para a letra do eixo — formato apenas, o conteúdo do apontamento não muda. P1-27: e único
            # dentro do eixo (ver _normalizar_ids)
            corpo = _normalizar_ids(corpo, eixo[0])
            # 2.3.16 (caso de referência): o revisor de Regras organizou o arquivo com "## Plano" e "## Assertividade"; colados no
            # revisao.md, esses títulos mudavam o eixo dos apontamentos seguintes (RV-R1 lido como de Assertividade) e o
            # 92 reprovava por id repetido, relançando os três revisores. Os títulos de dentro do eixo descem a nível 4:
            # só "## <eixo>" delimita o eixo.
            corpo = re.sub(r'^#{1,3}(?=\s)', '####', corpo, flags=re.M)
            partes += [f'## {eixo}', '', corpo, '']
        AP.nova_rodada(self.tr, '\n'.join(partes))
        if not (self.tr.saida('92') / 'resumo.md').is_file():
            T._gravar(self.tr.saida('92') / 'resumo.md', '# Ticket 92\n\nRevisão em três eixos: ver revisao.md.\n')
        falhas = self.fechar('92')
        self.avisar('92 done' if not falhas else f'92 reprovado: {falhas}')
        if falhas:
            if self.limitado():
                self.parar(CTRL.Parada('92 reprovado na composição: ' + ' | '.join(falhas[:3])))
            else:
                self.devolver_fila('92', 'revisão incompleta')

    def falha_processo(self, p: Processo, r: dict):
        if self.limitado() and EX.erro_de_cota(r['erro']):
            CTRL.bloquear_cota(p.executor.fornecedor, r['erro'])
            self.parar(CTRL.Parada(f'cota do {p.executor.fornecedor} atingida', 7))
            return
        for n in p.nns:
            info = self.est.t(n)
            info['falhas'] += 1
            if info['falhas'] >= MAX_FALHAS:
                info['esgotado'] = True
                self.devolver_fila(n, f'processo falhou {info["falhas"]} vezes: {r["erro"]}')
                self.avisar(f'{n}: processo falhou {info["falhas"]} vezes ({r["erro"]}); esgotado nesta rodada')
        vivos = [n for n in p.nns if not self.est.t(n)['esgotado']]
        if not vivos:
            return
        espera = ESPERA_BASE * self.est.t(vivos[0])['falhas'] * (4 if re.search(r'overload|rate|429|529', r['erro'], re.I)
                                                                  else 1)
        self.avisar(f'{"+".join(vivos)}: falha recuperável ({r["erro"]}); nova tentativa em {espera} s, sessão retomada')
        time.sleep(espera if not self.opts.comando_worker else 0)
        self.lancar(vivos, p.papel, retomar_sessao=p.sessao)

    def proximos(self) -> list:
        """Fronteira agrupada, sem esgotados e sem o que já roda."""
        ocupados = {n for x in self.rodando for n in x.nns}
        fr = [t.id for t in self.tr.fronteira() if t.id not in ocupados and not self.est.t(t.id)['esgotado']
              and (not self.opts.apenas or t.id in self.opts.apenas) and not self._esperando_dono(t.id)]
        if self._ha_local_aberto():
            # fechamento (90+) só com todo ticket abaixo de 90 fechado: o que roda antes é refeito na reconferência
            fr = [n for n in fr if int(n) < 90]
        lotes, usados = [], set()
        for g in GRUPOS:
            lote = [n for n in g if n in fr]
            if len(lote) > 1:
                lotes.append(lote)
                usados |= set(lote)
        return lotes + [[n] for n in fr if n not in usados]

    def _esperando_dono(self, nn: str) -> bool:
        """Ticket aguardando um ticket que não está no grafo dele (P1-15, dono de outra frente) e que ainda não fechou."""
        ag = self.est.t(nn).get('aguardando') or {}
        if ag.get('origem') != 'dono_de_outra_frente':
            return False
        st = {t.id: t.status for t in self.tr.tickets()}
        return any(st.get(b) not in ('done', None) for b in ag.get('bloqueadores') or [])

    def _maquina(self, lote: list) -> bool:
        return (len(lote) == 1 and classe(lote[0]) == 'deterministico' and not self.est.t(lote[0]).get('via_agente')
                and self.est.t(lote[0]).get('aguardando') is None)

    def passo(self) -> bool:
        """Uma volta do laço. Devolve False quando não há mais nada a fazer nem nada rodando."""
        progresso = False
        self._medir_ociosidade()
        if self.orcamento:
            self.conferir_orcamento()
            if any(p.vigiar_cota() for p in self.rodando):
                fornecedor = self.orcamento.fornecedor
                CTRL.bloquear_cota(fornecedor, 'limite comunicado durante a execução')
                self.parar(CTRL.Parada(f'cota do {fornecedor} atingida', 7))
            if self.parada and self.parada.codigo == 7:
                for p in self.rodando:
                    if p.p.poll() is None:
                        p.cancelado = True
                        p.matar()
        self.criadores_desde |= {n for x in self.rodando for n in x.nns}   # quem rodou desde a última vigia cria tickets
        for p in list(self.rodando):
            if p.terminou():
                self.rodando.remove(p)
                self.concluir(p)
                self.est.gravar()
                progresso = True
        progresso |= self._recolher_validacoes()
        if self.parada:
            return bool(self.rodando or self.validando)
        while self.execucao_em_espera and len(self.rodando) < self.opts.paralelo and not self.parada:
            progresso |= self.lancar(*self.execucao_em_espera.pop(0)) is not None
        if self.parada:
            return bool(self.rodando or self.validando)
        progresso |= self._vigiar_tickets()
        lotes = self.proximos()
        if self._reconferencia_consolidada(lotes):
            self.est.gravar()
            return True
        # junção e fechamento só depois que todo ticket abaixo de 90 fechou (senão o motor roda à toa: ~8 min no 94)
        maquina = [l for l in lotes if self._maquina(l) and not (l[0] in ('90', '91', '94') and self._ha_local_aberto())]
        if maquina and not self.rodando and not self.validando:
            # máquina escreve no _base: uma por vez, sem processo de IA rodando e sem aceite em fila
            self.deterministico(maquina[0][0])
            self.est.gravar()
            return True
        for lote in lotes:
            # ticket de máquina nunca vai ao ramo de agente por estar esperando (só se a rotina já falhou: via_agente)
            if self._maquina(lote) or len(self.rodando) >= self.opts.paralelo:
                continue
            antes = len(self.rodando)
            progresso |= bool(self.iniciar_ticket(lote)) or len(self.rodando) > antes
        if self.rodando or self.validando or maquina or progresso:
            return True
        return self._orfaos('fim')          # nada roda nem está na fila: nenhum claimed fica sem processo

    def _reconferencia_consolidada(self, lotes: list) -> bool:
        """P1-06: marcados em reconferir.json são reconferidos uma vez quando os produtores abaixo de 90 estabilizam:
        nenhum em execução, em fila de aceite ou pronto para despachar."""
        if not self.tr.reconferencia_pendente() or self.validando:
            return False
        if any(int(t.id) < 90 and t.status == 'claimed' for t in self.tr.tickets()):
            return False
        if any(int(l[0]) < 90 for l in lotes):
            return False
        with self._trava_aceite:
            feitos, reabertos = T.reconferir_adiados(self.tr.cli)
        if feitos:
            self.avisar(f'reconferência consolidada: {", ".join(feitos)}'
                        + (f'; reabertos: {", ".join(reabertos)}' if reabertos else '; nenhum reaberto'))
        return bool(feitos)

    def _medir_ociosidade(self):
        """Vaga livre com ticket pronto desde a volta anterior (o tempo que o paralelismo perdeu)."""
        agora_ = time.time()
        antes = getattr(self, '_ultima_volta', None)
        self._ultima_volta = agora_
        if antes is None:
            return
        try:
            prontos = sum(1 for l in self.proximos() if not self._maquina(l))
        except Exception as erro:                      # noqa: BLE001 — medição nunca derruba a volta
            print(f'[AVISO] medição de ociosidade indisponível: {type(erro).__name__}', file=sys.stderr)
            return
        livres = max(0, self.opts.paralelo - len(self.rodando))
        ociosas = min(livres, prontos)
        if ociosas:
            import metricas as MET
            MET.registrar('ociosidade', segundos=round((agora_ - antes) * ociosas, 3), vagas=ociosas, prontos=prontos)

    def rodar(self) -> int:
        anterior = os.environ.get('DIAG_V2_METRICAS')
        cache_anterior = os.environ.get('DIAG_V2_ACEITES_P0')
        prazo_anterior = os.environ.get('DIAG_V2_PRAZO_MONOTONICO')
        # absoluto: o worker roda em outra pasta e o caminho relativo criava um tracker aninhado (449, 10/12/2026)
        os.environ['DIAG_V2_METRICAS'] = str((self.tr.raiz / 'supervisor' / 'metricas.jsonl').resolve())
        if self.limitado():
            os.environ['DIAG_V2_ACEITES_P0'] = '1'
            os.environ['DIAG_V2_PRAZO_MONOTONICO'] = str(time.monotonic() + self.opts.limites['segundos'])
        try:
            return self._rodar()
        finally:
            if anterior is None:
                os.environ.pop('DIAG_V2_METRICAS', None)
            else:
                os.environ['DIAG_V2_METRICAS'] = anterior
            if cache_anterior is None:
                os.environ.pop('DIAG_V2_ACEITES_P0', None)
            else:
                os.environ['DIAG_V2_ACEITES_P0'] = cache_anterior
            if prazo_anterior is None:
                os.environ.pop('DIAG_V2_PRAZO_MONOTONICO', None)
            else:
                os.environ['DIAG_V2_PRAZO_MONOTONICO'] = prazo_anterior

    def _rodar(self) -> int:
        if self.limitado():
            self.orcamento = CTRL.Orcamento(self.tr.raiz, self.opts.executor.fornecedor, self.opts.limites)
            self.orcamento.verificar_recuperacao()
            self.orcamento.verificar()
            if not getattr(self.opts, 'sem_ia', False) and not getattr(self.opts, 'apenas', None):
                self.orcamento.registrar_limites()
        self.preparar()
        while True:
            try:
                continuar = self.passo()
            except T.ErroTicket as e:
                self.avisar(f'erro do tracker: {e}')
                T._evento(self.tr, '00', '', 'erro_tracker', 'supervisor', tipo='erro_tracker', motivo=str(e)[:300])
                continuar = bool(self.rodando or self.validando)
                if not continuar:
                    try:
                        continuar = self._orfaos('erro do tracker')
                    except T.ErroTicket as e2:
                        self.avisar(f'erro do tracker na reconciliação: {e2}')
            except Exception as e:                 # noqa: BLE001 — 2.3.10
                assinatura = self.erro_interno('volta do supervisor', e)
                repetidas = self.erros_seguidos.get(assinatura, 0) + 1
                self.erros_seguidos = {assinatura: repetidas}
                if repetidas >= 3 and not self.rodando and not self.validando:
                    self.avisar(f'erro interno repetido {repetidas} vezes sem progresso ({assinatura}): encerramento '
                                'controlado da rodada')
                    self.erro_fatal = assinatura
                    break
                continuar = True
            else:
                self.erros_seguidos = {}
            if not continuar:
                break
            time.sleep(self.opts.intervalo)
        try:
            self.drenar_validacoes()
        finally:
            if self._fila_aceite is not None:
                self._fila_aceite.shutdown(wait=True)
                self._fila_aceite = None
        s = T.situacao(self.tr.cli)
        esgotados = sorted(n for n, i in self.est.dados['tickets'].items() if i.get('esgotado'))
        esperando = {}
        for n, i in sorted(self.est.dados['tickets'].items()):
            if i.get('aguardando') is not None:
                try:
                    esperando[n] = self.tr.bloqueado_por(self.tr.ticket(n))
                except T.ErroTicket:
                    continue
                T._evento(self.tr, n, 'ready-for-agent', 'dependencia_pendente', 'supervisor', tipo='dependencia_pendente',
                          bloqueadores=esperando[n])
        claimed = [t.id for t in self.tr.tickets() if t.status == 'claimed']
        # 2.2.13: tickets done não bastam; cada entregável comprovado (existência, integridade, conteúdo, pacote)
        import encerramento
        try:
            entrega = encerramento.verificar(self.tr.cli, self.opts.alcance) if s['concluido'] else {'entregue': False}
        except Exception as erro:                  # noqa: BLE001
            entrega = {'entregue': False, 'erro': f'{type(erro).__name__}: {erro}'}
        rel = {'concluido': s['concluido'], 'entregue': bool(entrega.get('entregue')), 'entrega': entrega,
               'trabalho_local': s['trabalho_local'], 'aguardando_diego': s['aguardando_diego'],
               'esgotados': esgotados, 'aguardando_dependencias': esperando, 'claimed_sem_processo': claimed,
               'fim': agora(), **({'erro_interno': self.erro_fatal} if self.erro_fatal else {})}
        if self.parada:
            rel['pausa'] = {'codigo': self.parada.codigo, 'motivo': str(self.parada)}
        T._gravar(self.tr.raiz / 'supervisor' / 'relatorio.json', json.dumps(rel, ensure_ascii=False, indent=1))
        self.avisar('fim: ' + json.dumps({k: v for k, v in rel.items() if k != 'entrega'}, ensure_ascii=False))
        if rel.get('entrega'):
            self.avisar('entrega: ' + '; '.join(f'{k} {"ok" if v.get("ok") else "FALTA"}' for k, v in rel['entrega'].items()
                                                if isinstance(v, dict)))
        if s['concluido'] and not self.parada and self.opts.abrir_pf and (self.tr.an / 'abrir_pf.cmd').is_file():
            painel = AQUI.parent / 'painel' / 'painel-carteira.py'
            if painel.is_file():
                env = dict(os.environ)
                if getattr(self.opts, 'sem_ia', False) or getattr(self.opts, 'apenas', None):
                    env['DIAG_V2_ASSISTENTE_SEM_IA'] = '1'
                with (self.tr.raiz / 'supervisor' / 'painel.log').open('ab') as log:
                    subprocess.Popen([sys.executable, '-I', '-X', 'utf8', str(painel), '--pasta',
                                      str(self.tr.an.parent), '--skill', str(AQUI.parent)],
                                     stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env,
                                     creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            else:
                os.startfile(str(self.tr.an / 'abrir_pf.cmd'))  # noqa: S606 (Windows)
        return self.parada.codigo if self.parada else (0 if s['concluido'] and not esgotados and rel['entregue'] else 2)


# ------------------------------------------------------------------------------------------------------------------ CLI

def executar_na_versao_fixada(tr: T.Tracker, o, argv):
    """2.3.0 — versão imutável por execução. Fixa (ou lê) a versão publicada desta execução e, se este processo não
    está rodando dela, relança o supervisor a partir da cópia fixada (workers, motor, montador e e-mail vêm junto).
    Devolve o código de saída do relançamento, ou None quando este processo já é o da versão fixada."""
    if os.environ.get('DIAG_V2_FIXADA') == '1':
        return None
    import versoes
    pin = versoes.versao_da_execucao(tr.raiz)
    if pin and not o.migrar_versao:
        integrada = T._ler_json(AQUI.parent / 'skill_release.json', {}).get('versao')
        ativa = T._ler_json(AQUI.parent.parent / 'publicacao.json', {}) or {}
        if pin.get('versao') != integrada or (ativa.get('hash') and pin.get('hash') != ativa['hash']):
            raise CTRL.Parada('versão fixada diferente da canônica; use migração explícita', 5)
    tr.raiz.mkdir(parents=True, exist_ok=True)
    if pin is None:
        anterior = (T._ler_json(tr.raiz / 'supervisor' / 'estado.json', {}) or {}).get('versao_skill')
        origem = 'adocao' if (tr.existe() and any(t.status != 'ready-for-agent' for t in tr.tickets())) else 'nova'
        pin = versoes.fixar(tr.raiz, versoes.publicar(), origem=origem, anterior=anterior)
        T._evento(tr, '01', '', 'versao', 'supervisor', tipo='versao_fixada', versao=pin['versao'], hash=pin['hash'],
                  origem=origem, anterior=anterior)
    elif o.migrar_versao:
        de = pin.get('versao')
        pin = versoes.migrar(tr.raiz, versoes.publicar(), o.migrar_versao)
        T._evento(tr, '01', '', 'versao', 'supervisor', tipo='migracao_versao', versao_de=de, versao_para=pin['versao'],
                  hash=pin['hash'], motivo=o.migrar_versao)
    falhas = versoes.conferir(pin['caminho'])
    if falhas:
        print(f'[ERRO] a versão fixada desta execução foi alterada ({pin["caminho"]}): {falhas[:5]}. '
              'Execução parada: desenvolvimento não altera execução em curso.', file=sys.stderr)
        return 5
    alvo = Path(pin['caminho']) / 'diagnostico-v2' / 'scripts' / 'supervisor.py'
    resto = [a for a in (argv if argv is not None else sys.argv[1:])]
    if '--migrar-versao' in resto:                     # já migrou: o relançamento não migra de novo
        i = resto.index('--migrar-versao')
        del resto[i:i + 2]
    env = dict(os.environ, DIAG_V2_FIXADA='1', DIAG_V2_VERSAO_CAMINHO=pin['caminho'])
    print(f'[versão] {pin["versao"]} ({pin["hash"][:12]}) em {pin["caminho"]}', flush=True)
    return subprocess.call([sys.executable, '-I', '-X', 'utf8', str(alvo), *resto], env=env)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Supervisor determinístico do diagnostico-v2')
    ap.add_argument('comando', choices=('rodar', 'vigiar', 'estado'))
    ap.add_argument('cliente')
    ap.add_argument('--alcance', choices=('pf', 'sumario'), default='pf')
    ap.add_argument('--paralelo', type=int, choices=(1, 2), default=2)
    ap.add_argument('--executor', choices=('codex', 'claude'), help='confirmação opcional do executor detectado')
    ap.add_argument('--modelo', default='')
    ap.add_argument('--esforco', default='low')
    ap.add_argument('--esforco-auditoria', choices=('low', 'medium', 'high'), default='medium')
    ap.add_argument('--intervalo', type=float, default=5.0)
    ap.add_argument('--abrir-pf', action='store_true')
    ap.add_argument('--relancamentos', type=int, choices=(0,), default=0)
    ap.add_argument('--tokens', type=int, default=400000)
    ap.add_argument('--chamadas', type=int, default=10, help='despachos de processo, contabilizados mesmo com falha')
    ap.add_argument('--tentativas', type=int, default=2)
    ap.add_argument('--segundos', type=int, default=1800)
    ap.add_argument('--segundos-worker', type=int, default=300)
    ap.add_argument('--max-turnos', type=int, default=8, help='limite nativo de turnos quando suportado')
    ap.add_argument('--sem-ia', action='store_true', help='reconcilia e executa etapas de máquina sem autorizar workers')
    ap.add_argument('--liberar-cota', action='store_true', help='libera o bloqueio persistido do fornecedor atual')
    ap.add_argument('--apenas', default='', help='só estes tickets (ex.: 04,13): validação dirigida sem cascata')
    ap.add_argument('--migrar-versao', default='', help='migração registrada da execução para a versão instalada '
                                                         '(motivo obrigatório; grava evento e ADR)')
    o = ap.parse_args(argv)
    o.comando_worker = ''       # a CLI real nunca aceita comando arbitrário de worker
    o.limites = {k: getattr(o, k) for k in ('tokens', 'chamadas', 'tentativas', 'segundos')}
    if min(*o.limites.values(), o.segundos_worker, o.max_turnos, o.intervalo) <= 0:
        ap.error('limites e intervalo devem ser positivos')
    o.apenas = {x.strip().zfill(2) for x in o.apenas.split(',') if x.strip()}
    sys.stdout.reconfigure(encoding='utf-8')
    tr = T.Tracker(o.cliente)
    if o.comando == 'estado':
        print(json.dumps({'situacao': T.situacao(o.cliente), 'supervisor': T._ler_json(
            tr.raiz / 'supervisor' / 'estado.json', {}), 'orcamento': T._ler_json(
            tr.raiz / 'supervisor' / 'orcamento.json', {})}, ensure_ascii=False, indent=1))
        return 0
    try:
        o.executor = EX.selecionar(o.modelo, o.esforco, o.executor)
        if os.environ.get('DIAG_V2_FIXADA') != '1':
            with CTRL.exclusao('entrada'):
                if o.liberar_cota:
                    with CTRL.exclusao('empresa'):
                        (CTRL.diretorio() / f'cota-{o.executor.fornecedor}.json').unlink(missing_ok=True)
                CTRL.verificar_pausa(o.executor.fornecedor)
                if o.migrar_versao:
                    import arquivos_producao as AP
                    with CTRL.exclusao('empresa'):
                        CTRL.ativos_da_rodada()
                        AP.organizar(tr.d)
                        tr = T.Tracker(o.cliente)
                return executar_na_versao_fixada(tr, o, argv)
        with CTRL.exclusao('empresa'):
            CTRL.verificar_pausa(o.executor.fornecedor)
            CTRL.ativos_da_rodada()
            trava = travar_supervisor(tr)
            if trava is None:
                raise CTRL.Parada('outro supervisor está rodando para este cliente', 4)
            try:
                return Supervisor(o.cliente, o).rodar()
            finally:
                trava.unlink(missing_ok=True)
    except (CTRL.Parada, EX.SemExecutor) as erro:
        print(f'[ERRO] {erro}', file=sys.stderr)
        return getattr(erro, 'codigo', 5)


if __name__ == '__main__':
    sys.exit(main())
