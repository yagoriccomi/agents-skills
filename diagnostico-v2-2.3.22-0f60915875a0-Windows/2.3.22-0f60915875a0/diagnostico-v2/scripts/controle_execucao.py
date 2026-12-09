"""Coordenação compartilhada e orçamento persistente. A falha de medição bloqueia novos despachos."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path


class Parada(RuntimeError):
    def __init__(self, motivo, codigo=6):
        super().__init__(motivo)
        self.codigo = codigo


def diretorio():
    return Path(os.environ.get('DIAG_V2_COORDENACAO') or
                Path(os.environ.get('LOCALAPPDATA') or Path.home()) / 'diagnostico-v2-execucao')


def ler(path, padrao):
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except FileNotFoundError:
        return padrao
    except (OSError, ValueError) as erro:
        raise Parada(f'Não foi possível ler {path.name}') from erro


def gravar(path, dados):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w', encoding='utf-8') as f:
        temporario = Path(f.name)
        json.dump(dados, f, indent=1, ensure_ascii=False)
    try:
        os.replace(temporario, path)
    finally:
        temporario.unlink(missing_ok=True)


@contextmanager
def exclusao(nome):
    """Lock do SO. O arquivo permanece e o kernel libera a trava quando o dono encerra."""
    raiz = diretorio()
    raiz.mkdir(parents=True, exist_ok=True)
    with (raiz / f'{nome}.lock').open('a+b') as f:
        if os.name == 'nt':
            import msvcrt
            f.seek(0)
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as erro:
                raise Parada(f'{nome}: outra execução está ativa', 4) from erro
        else:
            import fcntl
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as erro:
                raise Parada(f'{nome}: outra execução está ativa', 4) from erro
        yield


def verificar_pausa(fornecedor):
    if (diretorio() / 'pausado.json').is_file():
        raise Parada('fila global pausada', 8)
    if (diretorio() / f'cota-{fornecedor}.json').is_file():
        raise Parada(f'cota do {fornecedor} bloqueada até liberação explícita', 7)


def bloquear_cota(fornecedor, motivo):
    gravar(diretorio() / f'cota-{fornecedor}.json', {'motivo': motivo, 'em': time.time()})


def ativos_da_rodada():
    """A trava do supervisor cai com ele. O registro impede nova rodada com worker sobrevivente."""
    import psutil
    path = diretorio() / 'workers.json'
    dados = ler(path, {})
    for ident, worker in dados.items():
        if not worker.get('pid'):
            raise Parada(f'lançamento {ident} ficou sem confirmação; reconcilie {path}', 4)
        try:
            processo = psutil.Process(worker['pid'])
            mesmo = abs(processo.create_time() - worker['criado']) < 0.01
            if mesmo and processo.is_running() and processo.status() != psutil.STATUS_ZOMBIE:
                raise Parada(f'worker {worker["pid"]} da rodada anterior permanece ativo', 4)
        except psutil.NoSuchProcess:
            continue
    if dados:
        gravar(path, {})


def registrar_worker(ident, processo=None, remover=False):
    import psutil
    path = diretorio() / 'workers.json'
    dados = ler(path, {})
    if remover:
        dados.pop(ident, None)
    elif processo is None:
        dados[ident] = {}
    else:
        try:
            dados[ident] = {'pid': processo.pid, 'criado': psutil.Process(processo.pid).create_time()}
        except psutil.NoSuchProcess:
            # Worker morreu antes do registro: nada a vigiar; o aceite trata a saída.
            dados.pop(ident, None)
    gravar(path, dados)


def etapa(tickets):
    if tickets[0] == 'assistencia':
        return 'assistencia'
    n = int(tickets[0])
    return ('preparo' if n < 10 else 'frentes' if n <= 81 else
            'auditoria' if n in (92, 93) else 'entrega' if n >= 95 else 'fechamento')


def tokens(uso):
    # No Codex cached_input já integra input_tokens. No Claude o cache é uma categoria adicional.
    return sum(uso.get(k, 0) or 0 for k in ('input_tokens', 'output_tokens',
                                           'cache_creation_input_tokens', 'cache_read_input_tokens'))


class Orcamento:
    def __init__(self, raiz, fornecedor, limites):
        self.path = raiz / 'supervisor' / 'orcamento.json'
        self.fornecedor = fornecedor
        self.limites = limites
        self.etapas = ler(self.path.with_name('limites-por-etapa.json'), {})
        if not isinstance(self.etapas, dict) or any(not isinstance(l, dict) or
                any(k not in limites or type(v) is not int or v <= 0 for k, v in l.items())
                for l in self.etapas.values()):
            raise Parada('limites-por-etapa.json inválido')
        self.dados = ler(self.path, {'despachos': {}})
        self.registros = self.dados['despachos']
        self.inicio = time.monotonic()
        self.reserva_tokens = (limites['tokens'] + limites['chamadas'] - 1) // limites['chamadas']

    def totais(self, registros):
        rs = list(registros)
        return {'chamadas': len(rs), 'tokens': sum(r.get('tokens', 0) for r in rs),
                'segundos': sum(int(r.get('segundos', 0)) for r in rs)}

    def prever(self, tickets, papel, prompt, ambiente):
        # Bytes UTF-8 como limite conservador do texto. Ferramentas e chamadas internas
        # são projeções, não um teto de faturamento imposto pelo provedor.
        texto = len(prompt.encode('utf-8'))
        pedidos = 4 if self.fornecedor == 'codex' else 2
        historico = max((r.get('tokens_medidos') or 0 for r in self.registros.values()
                         if r['fornecedor'] == self.fornecedor and r['papel'] == papel
                         and set(tickets).intersection(r['tickets'])), default=0)
        entrada = (texto + ambiente + 8192) * pedidos
        saida = 8192
        base = max(entrada + saida, historico)
        margem = (base + 4) // 5
        return dict(bytes_pedido=texto, bytes_ambiente=ambiente, pedidos_previstos=pedidos,
                    entrada_com_cache=entrada, saida_reservada=saida, anterior=historico,
                    margem=margem, total=max(self.reserva_tokens, base + margem))

    def verificar(self, tickets=None, papel=None, previsao=None):
        reserva = max(self.reserva_tokens, (previsao or {}).get('total', 0))
        verificar_pausa(self.fornecedor)
        if time.monotonic() - self.inicio >= self.limites['segundos']:
            raise Parada('limite de tempo da rodada atingido')
        limites = self.limites
        etapas = [(self.registros.values(), limites, 'empresa')]
        if tickets:
            e = etapa(tickets)
            etapas.append(([r for r in self.registros.values() if r['etapa'] == e], self.etapas.get(e, {}), e))
            for n in tickets:
                tentativas = sum(n in r['tickets'] and r['papel'] == papel for r in self.registros.values())
                teto = min(limites['tentativas'], self.etapas.get(e, {}).get('tentativas', limites['tentativas']))
                if n in ('92', '93'):
                    teto = min(2, teto)
                if tentativas >= teto:
                    raise Parada(f'teto de {tentativas} despachos para ticket {n}, papel {papel}')
        for registros, tetos, nome in etapas:
            for k, v in self.totais(registros).items():
                if k not in tetos:
                    continue
                if k == 'tokens' and tickets:
                    ativos = sum(r.get('reserva_tokens', self.reserva_tokens) for r in registros
                                 if r['estado'] == 'reservado')
                    if v + ativos + reserva > tetos[k]:
                        raise Parada(f'{nome}: orçamento de tokens atingido '
                                     f'({v} medidos/provisionados + {ativos} ativos + '
                                     f'{reserva} para o despacho, teto {tetos[k]})')
                elif (tickets or k == 'segundos') and v >= tetos[k]:
                    raise Parada(f'{nome}: orçamento de {k} atingido ({v}/{tetos[k]})')

    def reservar(self, ident, tickets, papel, previsao=None):
        self.verificar(tickets, papel, previsao)
        self.registros[ident] = {'tickets': tickets, 'papel': papel, 'etapa': etapa(tickets),
                                 'fornecedor': self.fornecedor, 'em': time.time(), 'estado': 'reservado',
                                 'previsao': previsao,
                                 'reserva_tokens': max(self.reserva_tokens, (previsao or {}).get('total', 0))}
        gravar(self.path, self.dados)

    def registrar_limites(self):
        self.dados['limites_autorizados'] = dict(self.limites)
        gravar(self.path, self.dados)

    def segundos_restantes(self, tickets):
        e = etapa(tickets)
        rodados = self.totais(self.registros.values())['segundos']
        restantes = [self.limites['segundos'] - rodados, self.limites['segundos'] - (time.monotonic() - self.inicio)]
        limite_etapa = self.etapas.get(e, {}).get('segundos')
        if limite_etapa is not None:
            da_etapa = (r for r in self.registros.values() if r['etapa'] == e)
            restantes.append(limite_etapa - self.totais(da_etapa)['segundos'])
        return max(0.1, min(restantes))

    def contabilizar(self, ident, uso, segundos, estado):
        r = self.registros[ident]
        medidos = tokens(uso) if uso else None
        provisao = r.get('reserva_tokens', self.reserva_tokens)
        r.update(tokens=medidos if medidos is not None else provisao, tokens_medidos=medidos,
                 segundos=round(segundos, 2), estado=estado)
        gravar(self.path, self.dados)

    def verificar_recuperacao(self):
        if any(r['estado'] == 'reservado' for r in self.registros.values()):
            raise Parada('há despacho interrompido sem telemetria final. Reconcilie o orçamento antes de retomar')


def resumo_hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
