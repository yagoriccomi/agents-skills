# -*- coding: utf-8 -*-
"""Verificação única de arquivos por fechamento e caminhos canônicos (25/11/2026).

Medição na operação real (24/11/2026): cada fechamento relia as mesmas fontes até três vezes (trilhas, motor,
trilhas pós-Central), calculando de novo o SHA-256 integral, e os recibos faziam 6.271 `Path.resolve()` sobre caminho
de rede (UNC), cada um uma ida e volta ao servidor.

- `sha256(p)`: lê o arquivo por inteiro e calcula o SHA-256 **uma vez por fechamento**. As etapas do fechamento rodam
  em processos próprios e compartilham o resultado pelo registro indicado em `DIAG_VERIFICACAO` (criado pelo
  `fechar.py` a cada execução e nunca reaproveitado entre fechamentos). O valor só é reaproveitado se tamanho,
  `mtime_ns` e identificador do arquivo (`st_ino`, muda quando outro arquivo o substitui) continuam iguais aos da
  leitura; arquivo alterado no meio do fechamento é relido. Não há verificação
  por tamanho ou data no lugar do hash: todo arquivo usado tem o conteúdo inteiro lido e conferido em cada fechamento.
  Sem registro (script avulso), cada processo lê cada arquivo uma vez, com a mesma guarda.
- `canonico(p)`: `Path.resolve()` uma vez por caminho e por processo.
- `estatisticas()`: contagem de leituras, bytes, reaproveitamentos e resoluções (vai para o `fechamento.json`).
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import sys
from pathlib import Path

VARIAVEL = 'DIAG_VERIFICACAO'
_canon: dict = {}
_reg: dict | None = None
_novos: dict = {}
_estat = {'hash_lidos': 0, 'bytes_lidos': 0, 'hash_reaproveitados': 0, 'resolve': 0, 'resolve_memo': 0}


def canonico(p) -> Path:
    chave = os.fspath(p)
    r = _canon.get(chave)
    if r is None:
        r = Path(chave).resolve()
        _canon[chave] = r
        _estat['resolve'] += 1
    else:
        _estat['resolve_memo'] += 1
    return r


def _arquivo_registro():
    v = os.environ.get(VARIAVEL)
    return Path(v) if v else None


def _registro() -> dict:
    global _reg
    if _reg is None:
        _reg = {}
        arq = _arquivo_registro()
        if arq and arq.is_file():
            try:
                _reg = dict(json.loads(arq.read_text(encoding='utf-8')).get('arquivos') or {})
            except (OSError, ValueError) as erro:
                print(f'[AVISO] registro de verificação ilegível ({erro}); arquivos relidos', file=sys.stderr)
                _reg = {}
    return _reg


def sha256(p) -> str:
    """SHA-256 do conteúdo integral; uma leitura por arquivo e por fechamento (ver o docstring do módulo)."""
    caminho = os.fspath(canonico(p))
    st = os.stat(caminho)
    e = _registro().get(caminho)
    if e and len(e) == 4 and e[0] == st.st_size and e[1] == st.st_mtime_ns and e[3] == st.st_ino:
        _estat['hash_reaproveitados'] += 1
        return e[2]
    with open(caminho, 'rb') as f:
        valor = hashlib.file_digest(f, 'sha256').hexdigest()
    _estat['hash_lidos'] += 1
    _estat['bytes_lidos'] += st.st_size
    st2 = os.stat(caminho)
    if (st2.st_size, st2.st_mtime_ns, st2.st_ino) == (st.st_size, st.st_mtime_ns, st.st_ino):   # leitura estável
        _reg[caminho] = _novos[caminho] = [st.st_size, st.st_mtime_ns, valor, st.st_ino]
    return valor


def estatisticas() -> dict:
    return dict(_estat)


def contar(chave: str, n: int = 1) -> None:
    """Contador de trabalho evitado ou feito (ex.: reconciliações calculadas e reaproveitadas), somado no registro."""
    _estat[chave] = _estat.get(chave, 0) + n


# ---------------------------------------------------------------- memória por conteúdo (resultados intermediários)
MEMO = 'DIAG_MEMO'
_memo: dict = {}
_memo_novos: dict = {}
_versao_codigo = None


def versao_codigo() -> str:
    """SHA-256 do código da skill (scripts e rotinas): qualquer mudança de código invalida toda a memória."""
    global _versao_codigo
    if _versao_codigo is None:
        h = hashlib.sha256()
        aqui = Path(__file__).resolve().parent
        for p in sorted(list(aqui.glob('*.py')) + list(aqui.glob('rotinas/*.py'))):
            h.update(p.name.encode('utf-8') + b'\0' + p.read_bytes() + b'\0')
        _versao_codigo = h.hexdigest()
    return _versao_codigo


def _memo_arquivo(nome):
    d = os.environ.get(MEMO)
    return Path(d) / f'{nome}.pkl' if d else None


def _memo_tabela(nome) -> dict:
    if nome not in _memo:
        _memo[nome] = {}
        arq = _memo_arquivo(nome)
        if arq and arq.is_file():
            import pickle
            try:
                with open(arq, 'rb') as f:
                    dados = pickle.load(f)   # gravado só por esta skill, na pasta da análise (como o cache do motor)
                if isinstance(dados, dict) and dados.get('versao') == versao_codigo():
                    _memo[nome] = dados.get('itens') or {}
            except (OSError, ValueError, EOFError, ImportError, AttributeError, pickle.UnpicklingError):
                _memo[nome] = {}
    return _memo[nome]


def chave(*partes) -> str:
    return hashlib.sha256(json.dumps([versao_codigo(), *partes], ensure_ascii=False, sort_keys=True,
                                     default=str).encode('utf-8')).hexdigest()


def memo_valor(nome: str, partes: list, calcular):
    """Resultado de função pura do conteúdo. `partes` precisa conter o SHA-256 de todo arquivo lido (via `sha256`)
    e todo parâmetro que muda o resultado; a versão do código entra sempre."""
    import copy
    k = chave(nome, partes)
    tab = _memo_tabela(nome)
    if k in tab:
        contar(f'memo_{nome}_reaproveitado')
        return copy.deepcopy(tab[k])
    v = calcular()
    tab[k] = _memo_novos.setdefault(nome, {})[k] = copy.deepcopy(v)
    contar(f'memo_{nome}_calculado')
    return v


def insumos_por_codigos(d: Path, codigos, extras=(), subpastas=('ICMS E IPI',)):
    """Arquivos de consulta por código (planilhas e manifestos .dp.json, na pasta e nas subpastas) e os parquets que os
    manifestos citam. Conservador: toda planilha do código entra, inclusive as de dinâmicas."""
    d = Path(d)
    achados = set()
    for pasta in [d] + [d / s for s in subpastas]:
        if not pasta.is_dir():
            continue
        for c in codigos:
            for p in pasta.glob(c + '*'):
                if p.is_file():
                    achados.add(p)
    for p in list(achados):
        if p.name.endswith('.dp.json'):
            try:
                m = json.loads(p.read_text(encoding='utf-8-sig'))
                for x in (m.get('etapas', {}).get('BASE_INTEGRAL_PRONTA', {}) or {}).get('parquets', []) or []:
                    if Path(x).is_file():
                        achados.add(Path(x))
            except (OSError, ValueError, AttributeError):
                pass
    for e in extras:
        if Path(e).is_file():
            achados.add(Path(e))
    return sorted(achados, key=lambda p: os.fspath(p))


def _foto(pasta: Path) -> dict:
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in Path(pasta).iterdir() if p.is_file()}


def memo_funcao(nome: str, insumos, params, saida: Path, calcular, saidas_declaradas=()):
    """Função determinística que lê `insumos` e grava arquivos no nível de `saida`. Reaproveita o resultado quando os
    insumos (SHA-256 desta execução), os parâmetros e o código são os mesmos E todas as saídas registradas continuam lá
    com o mesmo SHA-256; senão recalcula. Invalidação granular: cada função tem os próprios insumos."""
    import copy
    saida = Path(saida)
    partes = [[os.fspath(p), sha256(p)] for p in insumos]
    k = chave(nome, partes, params)
    tab = _memo_tabela(nome)
    e = tab.get(k)
    if e:
        try:
            if all((saida / rel).is_file() and sha256(saida / rel) == h for rel, h in e['saidas'].items()):
                contar(f'memo_{nome}_reaproveitado')
                return copy.deepcopy(e['resultado'])
        except OSError:
            pass
    antes = _foto(saida) if saida.is_dir() else {}
    r = calcular()
    depois = _foto(saida)
    nomes = {n for n, v in depois.items() if antes.get(n) != v} | {n for n in saidas_declaradas if n in depois}
    tab[k] = _memo_novos.setdefault(nome, {})[k] = {'resultado': copy.deepcopy(r),
                                                     'saidas': {n: sha256(saida / n) for n in sorted(nomes)}}
    contar(f'memo_{nome}_calculado')
    return r


def _memo_salvar() -> None:
    import pickle
    for nome, novos in _memo_novos.items():
        arq = _memo_arquivo(nome)
        if not arq or not novos:
            continue
        try:
            arq.parent.mkdir(parents=True, exist_ok=True)
            atual = {}
            if arq.is_file():
                try:
                    with open(arq, 'rb') as f:
                        d = pickle.load(f)
                    if isinstance(d, dict) and d.get('versao') == versao_codigo():
                        atual = d.get('itens') or {}
                except (OSError, ValueError, EOFError, ImportError, AttributeError, pickle.UnpicklingError):
                    atual = {}
            atual.update(novos)
            tmp = arq.with_name(arq.name + f'.{os.getpid()}.tmp')
            with open(tmp, 'wb') as f:
                pickle.dump({'versao': versao_codigo(), 'itens': atual}, f)
            tmp.replace(arq)
        except OSError as erro:
            print(f'[AVISO] memória {nome} não gravada ({erro})', file=sys.stderr)


atexit.register(_memo_salvar)


def iniciar(arquivo: Path) -> None:
    """Registro novo para um fechamento (chamado pelo fechar.py antes da primeira etapa)."""
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    _gravar(arquivo, {'versao': 1, 'arquivos': {}, 'processos': []})
    os.environ[VARIAVEL] = str(arquivo)


def ler(arquivo: Path) -> dict:
    try:
        return json.loads(arquivo.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {'versao': 1, 'arquivos': {}, 'processos': []}


def _gravar(arquivo: Path, dados: dict) -> None:
    tmp = arquivo.with_name(arquivo.name + f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False), encoding='utf-8')
    tmp.replace(arquivo)


def salvar() -> None:
    """Junta as leituras deste processo ao registro do fechamento (as etapas rodam em sequência)."""
    arq = _arquivo_registro()
    if not arq or not arq.parent.is_dir():
        return
    if not _novos and not any(_estat.values()):
        return
    dados = ler(arq)
    dados.setdefault('arquivos', {}).update(_novos)
    dados.setdefault('processos', []).append({'script': Path(sys.argv[0]).name if sys.argv and sys.argv[0] else '?',
                                              **_estat})
    try:
        _gravar(arq, dados)
    except OSError as erro:
        print(f'[AVISO] registro de verificação não gravado ({erro})', file=sys.stderr)
        return
    _novos.clear()                      # gravado: uma nova chamada (ou o atexit) só acrescenta o que vier depois
    for k in list(_estat):
        _estat[k] = 0


atexit.register(salvar)
