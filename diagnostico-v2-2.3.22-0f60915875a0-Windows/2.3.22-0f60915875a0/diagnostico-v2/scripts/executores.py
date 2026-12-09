"""Seleção do executor nativo. Um ambiente ambíguo ou sem assinatura para na entrada."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


class SemExecutor(RuntimeError):
    pass


VARIAVEIS_API = {
    'OPENAI_API_KEY', 'OPENAI_BASE_URL', 'OPENAI_API_BASE', 'CODEX_API_KEY',
    'ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_BASE_URL', 'ANTHROPIC_CUSTOM_HEADERS',
    'CLAUDE_CODE_USE_BEDROCK', 'CLAUDE_CODE_USE_VERTEX', 'CLAUDE_CODE_USE_FOUNDRY',
    'CLAUDE_CODE_OAUTH_TOKEN', 'CLAUDE_CODE_AUTH_TOKEN',
}


def origem(env):
    codex = bool(env.get('CODEX_THREAD_ID'))
    claude = env.get('CLAUDECODE') == '1'
    if codex == claude:
        raise SemExecutor('origem de execução ausente ou ambígua')
    return 'codex' if codex else 'claude'


@dataclass(frozen=True)
class Executor:
    fornecedor: str
    executavel: Path
    modelo: str
    esforco: str

    def comando(self, *, sessao=None, ferramentas='', orcamento=1, turnos=8, esforco=None):
        e = esforco or self.esforco
        if self.fornecedor == 'codex':
            cmd = [str(self.executavel), 'exec', '--json', '--ephemeral', '--ignore-user-config',
                   '--skip-git-repo-check', '--sandbox', 'workspace-write',
                   '-c', 'approval_policy="never"', '-c', 'model_provider="openai"',
                   '-c', 'model_auto_compact_token_limit=24000',
                   *config_codex(),
                   '-c', f'model_reasoning_effort="{e}"', '-']
            if self.modelo:
                cmd[2:2] = ['--model', self.modelo]
            return cmd
        if self.fornecedor != 'claude':
            raise SemExecutor('executor desconhecido')
        return [str(self.executavel), '-p', '--model', self.modelo, '--effort', e,
                '--output-format', 'stream-json', '--verbose', '--strict-mcp-config',
                '--mcp-config', '{"mcpServers":{}}', '--no-chrome',
                '--disable-slash-commands', '--setting-sources', '',
                '--exclude-dynamic-system-prompt-sections', '--max-turns', str(turnos),
                '--permission-mode', 'acceptEdits', '--permission-prompts', 'none',
                '--allowedTools', 'Bash(python *),Bash(py *),Bash(rg *),Read,Glob,Grep,Edit,Write,WebSearch,WebFetch',
                '--max-budget-usd', f'{orcamento:.2f}', '--tools', ferramentas, '--no-session-persistence']


def selecionar(modelo='', esforco='low', esperado=None, env=None):
    env = os.environ if env is None else env
    fornecedor = origem(env)
    if esperado and esperado != fornecedor:
        raise SemExecutor(f'executor {esperado} bloqueado no ambiente {fornecedor}')
    if any(env.get(k) for k in VARIAVEIS_API):
        raise SemExecutor('ambiente contém configuração de API ou de provedor externo')
    nativo = env.get('CODEX_APP_RUNTIME_CLI_PATH') if fornecedor == 'codex' else None
    if os.name == 'nt' and nativo and 'windowsapps' in [s.lower() for s in Path(nativo).parts]:
        # O binário empacotado depende do serviço do aplicativo. Usar o CLI
        # autônomo da mesma assinatura, com a mesma verificação de login abaixo.
        standalone = Path(env.get('APPDATA', '')) / (
            'npm/node_modules/@openai/codex/node_modules/@openai/codex-win32-x64/'
            'vendor/x86_64-pc-windows-msvc/bin/codex.exe')
        if standalone.is_absolute() and standalone.is_file():
            nativo = str(standalone)
    exe = Path(nativo or shutil.which(fornecedor, path=env.get('PATH')) or '.')
    if not exe.is_absolute() or not exe.is_file() or exe.name.lower() not in {fornecedor, fornecedor + '.exe'}:
        raise SemExecutor(f'executável nativo {fornecedor} não encontrado')
    if esforco not in {'low', 'medium', 'high'}:
        raise SemExecutor('esforço deve ser low, medium ou high')
    if modelo and not re.fullmatch(r'[A-Za-z0-9._-]+', modelo):
        raise SemExecutor('identificador de modelo inválido')
    if fornecedor == 'codex':
        if modelo.lower().startswith(('claude', 'opus', 'sonnet', 'haiku')):
            raise SemExecutor('modelo Claude bloqueado no Codex')
        try:
            status = subprocess.run([str(exe), 'login', 'status'], env=dict(env), stdin=subprocess.DEVNULL, encoding='utf-8',
                                    errors='replace', capture_output=True, timeout=10, check=False)
        except (OSError, subprocess.TimeoutExpired) as erro:
            raise SemExecutor('falha ao confirmar assinatura ChatGPT no executor Codex') from erro
        if status.returncode or 'logged in using chatgpt' not in (status.stdout + status.stderr).lower():
            raise SemExecutor('Codex exige autenticação por assinatura ChatGPT')
    else:
        if modelo.lower().startswith(('gpt', 'codex', 'o1', 'o3', 'o4')):
            raise SemExecutor('modelo Codex bloqueado no Claude')
        try:
            status = subprocess.run([str(exe), 'auth', 'status'], env=dict(env), stdin=subprocess.DEVNULL, encoding='utf-8',
                                    errors='replace', capture_output=True, timeout=10, check=False)
            auth = json.loads(status.stdout)
        except (OSError, subprocess.TimeoutExpired, ValueError) as erro:
            raise SemExecutor('falha ao confirmar assinatura no executor Claude') from erro
        if status.returncode or not isinstance(auth, dict) or auth.get('authMethod') != 'claude.ai':
            raise SemExecutor('Claude exige login de assinatura claude.ai no executor nativo')
        modelo = modelo or 'sonnet'
    return Executor(fornecedor, exe.resolve(), modelo, esforco)


def ambiente_worker(fornecedor, env):
    outro = ('ANTHROPIC_', 'CLAUDE_') if fornecedor == 'codex' else ('CODEX_', 'OPENAI_')
    # Sessão-mãe OpenClaude exporta perfil de provedor (CLAUDE_CODE_USE_OPENAI, modelos cc/...);
    # herdado, o CLI nativo pede modelo inexistente (404) e morre antes do registro.
    outro += ('OPENCLAUDE_', 'ANTHROPIC_DEFAULT_', 'CLAUDE_CODE_USE_', 'CLAUDE_CODE_PROVIDER_')
    return {k: v for k, v in env.items() if not k.startswith(outro) and k not in VARIAVEIS_API}


def uso_codex(arq, codigo, segundos, estourou):
    uso = {}
    erro = ''
    turnos = 0
    sessao = None
    bloqueio = False
    with arq.open(encoding='utf-8', errors='replace') as arquivo:
        for linha in arquivo:
            if ('exec_command failed:' in linha and 'blocked by policy' in linha.lower()
                    or 'windows sandbox failed:' in linha.lower()):
                bloqueio = True
            try:
                ev = json.loads(linha)
            except ValueError:
                continue
            tipo = ev.get('type')
            if tipo == 'thread.started':
                sessao = ev.get('thread_id')
            elif tipo == 'turn.completed':
                turnos += 1
                for campo, valor in (ev.get('usage') or {}).items():
                    if isinstance(valor, int):
                        uso[campo] = uso.get(campo, 0) + valor
            elif tipo in {'turn.failed', 'error'}:
                msg = str(ev.get('error') or ev.get('message') or tipo)[:450]
                if not erro_de_cota(erro):
                    erro = msg
    if bloqueio:
        erro = 'Acesso bloqueado pelo executor. Conferir permissões antes de retomar.'
    ok = codigo == 0 and turnos > 0 and not estourou and not bloqueio
    return {'ok': ok, 'acesso_negado': bloqueio, 'erro': '' if ok else ('tempo esgotado' if estourou else erro or f'código {codigo}'),
            'uso': uso, 'segundos': round(segundos, 1), 'turnos': turnos, 'custo_usd': None,
            'carga_inicial': None, 'id_sessao_nativa': sessao, 'codigo': codigo, 'arquivo': str(arq)}


def uso_claude(arq: Path, codigo, segundos, estourou=False) -> dict:
    """Uso do processo: carga da primeira requisição, soma por categoria (entrada, criação e leitura de cache, saída),
    custo informado (inclui tudo o que o processo gastou), turnos e chamadas de ferramenta."""
    res, primeira, soma, chamadas, vistos = None, None, {}, 0, set()
    for ln in arq.read_text(encoding='utf-8', errors='replace').splitlines():
        if not ln.startswith('{'):
            continue
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if e.get('type') == 'assistant':
            m = e.get('message') or {}
            u = m.get('usage') or {}
            if m.get('id') and m['id'] not in vistos and u:
                vistos.add(m['id'])
                if primeira is None:
                    primeira = sum(int(u.get(k) or 0) for k in
                                   ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
                for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens'):
                    soma[k] = soma.get(k, 0) + int(u.get(k) or 0)
            chamadas += sum(1 for c in m.get('content') or [] if c.get('type') == 'tool_use')
        elif e.get('type') == 'result':
            res = e
    ok = res is not None and not res.get('is_error') and res.get('subtype') == 'success' and codigo == 0 and not estourou
    erro = '' if ok else ('tempo esgotado' if estourou else (res or {}).get('subtype') or f'código {codigo}')
    if res and res.get('is_error'):
        erro = str(res.get('result') or res.get('subtype'))[:300]
    # 2.3.16: tempo real do worker (o próprio CLI informa), modelo × ferramentas, e a espera até o recolhimento
    # separada (antes o "segundos" contava a espera do supervisor como trabalho do agente: +22% na 112)
    real = ((res or {}).get('duration_ms') or 0) / 1000 or None
    modelo = ((res or {}).get('duration_api_ms') or 0) / 1000 or None
    return {'ok': ok, 'erro': erro, 'codigo': codigo,
            'segundos': round(real if real is not None else segundos, 1),
            'segundos_worker_real': round(real, 1) if real is not None else None,
            'segundos_modelo': round(modelo, 1) if modelo is not None else None,
            'segundos_ferramentas': round(real - modelo, 1) if real is not None and modelo is not None else None,
            'segundos_ate_recolhimento': round(segundos, 1),
            'segundos_espera_recolhimento': round(max(0.0, segundos - real), 1) if real is not None else None,
            'custo_usd': (res or {}).get('total_cost_usd'), 'turnos': (res or {}).get('num_turns'),
            'carga_inicial': primeira, 'uso': soma, 'chamadas': chamadas, 'arquivo': str(arq)}

def erro_de_cota(erro):
    return bool(re.search(r'weekly limit|usage.limit|rate.limit|out of usage|insufficient.quota|'
                          r'quota.exceeded|\b429\b|error_max_budget|too many requests|'
                          r'hit your (?:weekly |daily )?limit|usage_limit_reached', erro, re.I))


def evento_de_cota(linha):
    """Inspeciona erros do CLI. Uma citação de cota feita pelo agente não muda o estado global."""
    try:
        e = json.loads(linha)
    except (ValueError, UnicodeDecodeError):
        return False
    if not isinstance(e, dict):
        return False
    if e.get('type') in {'error', 'turn.failed'}:
        return erro_de_cota(str(e.get('error') or e.get('message') or ''))
    if e.get('type') == 'result' and e.get('is_error'):
        return erro_de_cota(str(e.get('result') or e.get('errors') or e.get('subtype') or ''))
    return False


def config_codex():
    pares = ['mcp_servers={}', 'features.multi_agent=false', 'features.memories=false',
             'features.apps=false', 'features.plugins=false', 'project_doc_max_bytes=0']
    if os.name == 'nt':
        pares.append('windows.sandbox="unelevated"')
    return [arg for par in pares for arg in ('-c', par)]


def _local(executor, args, cwd):
    try:
        r = subprocess.run([str(executor.executavel), *args], cwd=cwd,
                           env=ambiente_worker('codex', os.environ), stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=45, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SemExecutor('sonda local indisponível: ' + str(exc)) from exc
    if r.returncode:
        raise SemExecutor('falhou sonda restrita: ' + r.stderr.decode('utf8','replace')[-300:])
    return r.stdout


def medir_ambiente(executor, cwd):
    if executor.fornecedor != 'codex':
        return 32768
    args = ['debug', 'prompt-input', *config_codex(), '-c', 'sandbox_mode="workspace-write"',
            '-c', 'approval_policy="never"', 'sonda']
    dados = _local(executor, args, cwd)
    try:
        if not json.loads(dados):
            raise ValueError()
    except ValueError as exc:
        raise SemExecutor('contexto do executor não mensurável') from exc
    return len(dados)


_SONDA = """import hashlib, json, pathlib, sys, tempfile
P = pathlib.Path
entradas, pastas = json.loads(sys.argv[1])
def ler(p):
    with P(p).open('rb') as f:
        return hashlib.sha256(f.read(4096)).hexdigest()
lidos = [ler(p) for p in entradas]
for pasta in pastas:
    with tempfile.TemporaryFile(dir=pasta) as f:
        f.write(b'prova')
        f.seek(0)
        assert f.read() == b'prova'
print(json.dumps([lidos, pastas]))
"""


def sondar(executor, cwd, entradas, pastas):
    # Mesmos binário, diretório e restrições do exec. Nenhuma inferência.
    nomes = [str(p) for p in entradas]
    saidas = [str(p) for p in pastas]
    esperado = []
    for p in entradas:
        with p.open('rb') as f:
            bloco = f.read(4096)
            if not bloco:
                raise SemExecutor('insumo vazio: ' + str(p))
            esperado.append(hashlib.sha256(bloco).hexdigest())
    args = ['sandbox', *config_codex(), '-c', 'sandbox_mode="workspace-write"',
            '-c', 'approval_policy="never"', '--', sys.executable, '-B', '-c', _SONDA,
            json.dumps([nomes, saidas])]
    try:
        prova = json.loads(_local(executor, args, cwd))
    except ValueError as exc:
        raise SemExecutor('sem prova de leitura e gravação') from exc
    if prova != [esperado, saidas]:
        raise SemExecutor('prova de acesso incompatível')


def _hash(p):
    if not p.exists():
        return None
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


class Acesso:
    """Recorte efêmero para contexto/portões em rede. O supervisor conserva o tracker real."""
    def __init__(self, tr, nns, papel):
        self.origem = tr.cli
        self.nns = nns
        self.preparo = papel == 'executor' and set(nns) <= {'04', '05'}
        area = Path.home()/'Documents'/'Codex' if os.name == 'nt' else None
        if self.preparo and area:
            area.mkdir(parents=True, exist_ok=True)
        self.temp = None
        self.cwd = self.origem
        if self.preparo:
            # mkdtemp em Python 3.13+ cria ACL privada no Windows, incompatível
            # com o token restrito. Herdar a ACL normal do workspace do usuário.
            import uuid
            import weakref
            self.cwd = (area or Path(tempfile.gettempdir())) / ('diag-' + uuid.uuid4().hex)
            self.cwd.mkdir(mode=0o755 if area else 0o700)
            self.temp = weakref.finalize(self, shutil.rmtree, self.cwd)
        self.an = tr.an.relative_to(tr.cli)
        self.raiz = tr.raiz.relative_to(tr.cli)
        self.entradas = [tr.ticket(n).arquivo for n in nns] + [tr.raiz/'decisoes.md']
        self.pastas = [tr.saida(n) for n in nns]
        self.antes = {}
        self.obrigatorios = []
        if self.preparo:
            self.entradas += [tr.an/'inventario.md', tr.saida('03')/'julgamento.json']
            if '04' in nns:
                self.entradas += [tr.base/'sped/efd_contrib/0140.parquet']
                self.obrigatorios += [tr.an/'GLOSSARY.md', tr.an/'contexto.md']
                self.pastas.append(tr.an)
            if '05' in nns:
                self.pastas.append(tr.an/'docs/adr')
                self.entradas += [tr.base/'sped'/f'{reg}.parquet' for reg in
                                  ('efd_contrib/0110','efd_contrib/M200','efd_contrib/M600','ecf/0010')]
            consultas = ('101','DCTFWeb','Situação Fiscal') if '05' in nns else ()
            indice = tr.raiz/'supervisor/indice-bat-p0.json'
            bat = json.loads(indice.read_text(encoding='utf8'))['consultas']
            for codigo in (['001'] if '04' in nns else []) + (['003','071'] if '05' in nns else []):
                fontes = [tr.cli/item['arquivo'] for item in bat.get(codigo, []) if item.get('arquivo')]
                if not fontes:
                    raise SemExecutor('sem referência de consulta ' + codigo)
                self.entradas.extend(fontes)
            planilhas = [f for f in tr.d.glob('*.xlsx') if f.name.startswith(consultas)]
            if '05' in nns and not all(any(f.name.startswith(prefixo) for f in planilhas)
                                       for prefixo in ('101', 'Situação Fiscal')):
                raise SemExecutor('verificar fontes de débitos e situação fiscal do ticket 05')
            self.entradas.extend(planilhas)
            self.entradas += [f for f in (tr.base/'sped').glob('*/*.parquet')
                              if f.stem in ('0000','P030','N030','A100','A170','F100','C180','M100','M500','0150','0140')]
            self.obrigatorios += [tr.saida(n)/'julgamento.json' for n in nns]
        else:
            self.entradas += [tr.base/'manifesto.json']
        self.entradas += [f for f in (tr.an/'GLOSSARY.md', tr.an/'contexto.md', tr.an/'perfil_financeiro.md',
                                     tr.saida('04')/'julgamento.json', tr.saida('05')/'julgamento.json')
                          if f.is_file()]
        self.entradas += list((tr.an/'docs/adr').glob('*.md'))
        self.entradas = list(dict.fromkeys(self.entradas))
        self.leituras = [tr.ticket(n).arquivo.name for n in nns]
        if self.preparo:
            self.leituras += ['inventario.md', 'decisoes.md']
            if '04' in nns:
                self.leituras.append('0140.parquet')
            if '05' in nns:
                self.leituras.append('0110.parquet')
        for f in self.entradas + self.obrigatorios:
            if '..' in f.parts or not f.resolve().is_relative_to(self.origem.resolve()):
                raise SemExecutor('entrada externa ao projeto')
            if self.temp:
                self.antes[f] = _hash(f)
                if f in self.entradas:
                    dest = self.local(f)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(f, dest)
                    if _hash(dest) != self.antes[f]:
                        raise SemExecutor('fonte mudou na cópia')
        for d in self.pastas:
            if not d.resolve().is_relative_to(self.origem.resolve()):
                raise SemExecutor('saída externa ao projeto')
            self.local(d).mkdir(parents=True, exist_ok=True)

    def local(self, f):
        return self.cwd / f.relative_to(self.origem)

    def conferir(self, executor, skill):
        entradas = [self.local(f) for f in self.entradas] + [skill/'references/tickets.md', skill/'references/contratos.md']
        sondar(executor, self.cwd, entradas, [self.local(d) for d in self.pastas])

    def entregar(self, log):
        if not self.temp:
            return
        # Não importar um texto de sucesso, recibos do supervisor, alterações dos insumos
        # nem caminhos arbitrários. O aceite fiscal continua no tracker.
        comandos = []
        with log.open(encoding='utf8', errors='replace') as arquivo:
            for linha in arquivo:
                try:
                    ev = json.loads(linha)
                except ValueError:
                    continue
                item = ev.get('item', {})
                if (ev.get('type') == 'item.completed' and item.get('type') == 'command_execution'
                        and item.get('exit_code') == 0 and item.get('aggregated_output','').strip()):
                    comandos.append(item.get('command','') + '\n' + item['aggregated_output'])
        faltam = [s for s in self.leituras if not any(s.casefold() in c.casefold() for c in comandos)]
        if faltam:
            raise SemExecutor('sem leitura comprovada pelo worker: ' + ', '.join(faltam))
        destinos = list(self.obrigatorios)
        if '05' in self.nns:
            adrs = list((self.cwd/self.an/'docs/adr').glob('*.md'))
            if not adrs:
                raise SemExecutor('ADRs não produzidas')
            destinos.extend(self.origem/f.relative_to(self.cwd) for f in adrs)
        for n in self.nns:
            pasta = self.origem/self.raiz/'saidas'/n
            destinos.extend(pasta/f.name for f in self.local(pasta).glob('resumo.md'))
        novos = {}
        for f in destinos:
            src = self.local(f)
            if (not src.is_file() or not src.resolve().is_relative_to(self.cwd.resolve())
                    or not f.resolve().is_relative_to(self.origem.resolve()) or not src.stat().st_size
                    or _hash(f) != self.antes.get(f)):
                raise SemExecutor('saída ausente, externa ou em conflito: ' + f.name)
            dados = src.read_text(encoding='utf-8-sig')
            if not dados.strip() or str(self.cwd) in dados or self.cwd.name in dados:
                raise SemExecutor('saída vazia ou com referência temporária')
            if f.name == 'julgamento.json':
                chave = {'04':'perfil','05':'escopo'}[f.parent.name]
                if not json.loads(dados).get(chave) or _hash(src) == self.antes.get(f):
                    raise SemExecutor('resultado ausente ou não renovado: ' + chave)
            if _hash(src) != self.antes.get(f):
                novos[f] = dados
        for f, anterior in self.antes.items():
            if _hash(f) != anterior or (f not in destinos and _hash(self.local(f)) != anterior):
                raise SemExecutor('insumo alterado durante o despacho')
        from tickets import _gravar
        for f, dados in novos.items():
            f.parent.mkdir(parents=True, exist_ok=True)
            _gravar(f, dados)
