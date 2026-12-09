"""Persistência e contrato compartilhados pelos dois comandos."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import hashlib
import json
import re
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verificacao import sha256 as _sha256_verificado  # noqa: E402

CENTAVO = Decimal('0.01')


def dinheiro(valor):
    return float(Decimal(str(valor)).quantize(CENTAVO, rounding=ROUND_HALF_UP))


def salvar_json(arquivo, dados):
    arquivo = Path(arquivo)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    if arquivo.exists():
        import shutil
        backup = arquivo.parent / 'BAK' / (arquivo.stem + '_' + uuid.uuid4().hex + arquivo.suffix)
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(arquivo, backup)
    tmp = arquivo.with_name(arquivo.name + '.' + uuid.uuid4().hex + '.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    tmp.replace(arquivo)


def caminho(raiz, relativo):
    from arquivos_producao import fonte
    return fonte(raiz, relativo)


def carregar_spec(arquivo):
    arquivo = Path(arquivo).resolve()
    spec = json.loads(arquivo.read_text(encoding='utf-8-sig'))
    if spec.get('versao') != 1:
        raise ValueError('Especificação: versao deve ser 1')
    raiz = (arquivo.parent / spec.get('raiz_cliente', '.')).resolve()
    saida = caminho(raiz, spec['saida'])
    # O especificador e o módulo de recortes ficam com o cliente, nunca na skill.
    if not arquivo.is_relative_to(raiz):
        raise ValueError('A especificação deve estar na pasta do cliente')
    return spec, raiz, saida


def origens_consulta(raiz, padrao, saida=None, *, sha256=None):
    """Resolve o prefixo do tracker antes do glob, sem reescrever especificações assinadas."""
    from arquivos_producao import fonte, padrao_consulta
    raiz = Path(raiz)
    relativo = padrao_consulta(raiz, padrao)
    gerados = (saida / 'diagnosticos', saida / 'apresentacoes') if saida else ()
    arquivos = []
    for p in raiz.glob(str(relativo)):
        if p.name.startswith('~$') or any(p.is_relative_to(d) for d in gerados) or not p.is_file():
            continue
        arquivos.append(fonte(raiz, p.absolute(), sha256=sha256))
    if not arquivos and sha256 and not any(c in str(relativo) for c in '*?['):
        candidato = fonte(raiz, relativo, sha256=sha256)
        if not candidato.name.startswith('~$') and not any(candidato.is_relative_to(d.resolve()) for d in gerados):
            arquivos.append(candidato)
    return sorted(arquivos)


def parametros_analise(spec):
    apresentacao = {'modelo', 'destino', 'linhas', 'sumario', 'termo', 'abas_remover',
                    'abas_muito_ocultas', 'cancelados', 'evidencias'}
    return {k: v for k, v in spec.items() if k not in apresentacao}


def hash_base(arquivo):
    # conteúdo integral, uma leitura por fechamento (verificacao.py)
    return _sha256_verificado(arquivo)


def versao_arquivo(arquivo):
    st = arquivo.stat()
    return [st.st_size, st.st_mtime_ns]


# --- Identificação da skill que produziu uma execução (reprodutibilidade) -------------------------------------------
# Um diagnóstico só é reproduzível se se sabe qual implementação o gerou. Cada grupo tem o seu hash, para dizer o que
# mudou entre duas execuções (regras, motor de análise, motor de evidências...), além do hash do conjunto.
MOTOR_EVIDENCIAS = ('montar.ps1', 'montagem_spec.py', 'apresentar.py', 'conferir_evidencia.ps1', 'conferir_termo.py', 'excel_propriedade.ps1',
                    'evidencia_base_interna.ps1', 'embutir_imagens.ps1', 'gravar_pool_local.ps1', 'pivot_memoria.ps1')


def _hash_arquivos(base, relativos):
    h = hashlib.sha256()
    for rel in sorted(relativos):
        h.update(rel.encode('utf-8') + b'\0' + (base / rel).read_bytes() + b'\0')
    return h.hexdigest()


def _catalogo_consultas(scripts):
    """Catálogo de consultas da skill, sem importar nada: códigos que o inventário espera (CONSULTAS) e os dispensados
    (DISPENSADAS), mais o catálogo do renomeador usado pelo gate de cobertura (references/catalogo_consultas.json:
    versão, fonte, quantidade e sha256 do arquivo)."""
    import ast
    achado = {}
    catalogo = scripts.parent / 'references' / 'catalogo_consultas.json'
    if catalogo.is_file():
        dados = json.loads(catalogo.read_text(encoding='utf-8-sig'))
        achado['gate'] = {'versao': dados.get('versao'), 'fonte': dados.get('fonte'), 'consultas': len(dados.get('consultas', {})),
                          'sha256': hashlib.sha256(catalogo.read_bytes()).hexdigest()}
    inventario = scripts / 'inventario.py'
    if inventario.is_file():
        for no in ast.parse(inventario.read_text(encoding='utf-8-sig')).body:
            if isinstance(no, ast.Assign) and len(no.targets) == 1 and getattr(no.targets[0], 'id', '') in ('CONSULTAS', 'DISPENSADAS'):
                achado[no.targets[0].id.lower()] = sorted(ast.literal_eval(no.value))
    return achado


def interpretar_commit_git(codigo, saida):
    """Função PURA: o commit (40 hexadecimais) se `git rev-parse HEAD` terminou com código 0, senão None. Não chama nada externo."""
    saida = (saida or '').strip()
    return saida if codigo == 0 and re.fullmatch(r'[0-9a-f]{40}', saida) else None


def _executar_git(raiz, timeout=10):
    """ÚNICO ponto que chama o processo externo: (código, saída) ou (None, '') se não há git, ele não inicia ou estoura o tempo.
    Usa Popen (não subprocess.run) para que quem simula a montagem trocando subprocess.run não intercepte esta leitura. Com a variável
    SKILL_VERSAO_SEM_GIT=1 não chama nada (testes unitários e execuções sem Git)."""
    import os
    import shutil
    import subprocess
    if os.environ.get('SKILL_VERSAO_SEM_GIT') == '1' or not shutil.which('git'):
        return None, ''
    try:
        p = subprocess.Popen(['git', '-C', str(raiz), 'rev-parse', 'HEAD'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    except OSError:
        return None, ''
    try:
        saida, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill()
        p.communicate()
        return None, ''
    return p.returncode, saida


EXECUTOR_GIT = _executar_git      # troque por um executor falso (raiz -> (código, saída)) para testar sem processo externo


def ler_commit_git(raiz, executor=None):
    """Commit do repositório que contém a skill, ou None. A skill instalada em ~/.claude/skills não está num repositório: é situação
    normal, não erro; o hash do manifesto é a identificação nesse caso."""
    return interpretar_commit_git(*(executor or EXECUTOR_GIT)(raiz))


def _commit_git(raiz):
    return ler_commit_git(raiz)


def versao_skill(raiz_skill, executor_git=None):
    """Identifica a skill (pasta com SKILL.md, scripts/, references/): hash do conjunto, hash por grupo, commit quando
    houver Git e a release gravada em skill_release.json (se a pasta tiver esse arquivo). Só leitura."""
    raiz = Path(raiz_skill).resolve()
    arquivos = sorted(p.relative_to(raiz).as_posix() for p in raiz.rglob('*')
                      if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc' and not any(x.startswith('BAK') for x in p.parts))
    scripts = raiz / 'scripts'
    grupos = {
        'skill_md': _hash_arquivos(raiz, [a for a in arquivos if a == 'SKILL.md']),
        'regras_tributarias': _hash_arquivos(raiz, [a for a in arquivos if a.startswith('references/')]),
        'scripts_analise': _hash_arquivos(raiz, [a for a in arquivos if a.startswith('scripts/')
                                                 and a.split('/', 1)[1] not in MOTOR_EVIDENCIAS]),
        'motor_evidencias': _hash_arquivos(raiz, ['scripts/' + n for n in MOTOR_EVIDENCIAS if (scripts / n).is_file()]),
        'evals': _hash_arquivos(raiz, [a for a in arquivos if a.startswith('evals/')]),
    }
    catalogo = _catalogo_consultas(scripts)
    grupos['catalogo_consultas'] = hashlib.sha256(json.dumps(catalogo, sort_keys=True).encode()).hexdigest()
    release = {}
    if (raiz / 'skill_release.json').is_file():
        release = json.loads((raiz / 'skill_release.json').read_text(encoding='utf-8-sig'))
    return {'nome': raiz.name, 'manifesto_sha256': _hash_arquivos(raiz, arquivos), 'grupos': grupos,
            'catalogo_consultas': catalogo, 'commit': ler_commit_git(raiz, executor_git), 'release': release or None,
            'arquivos': len(arquivos), 'python': '.'.join(map(str, __import__('sys').version_info[:3]))}


def arquivos_da_skill(raiz_skill):
    """{caminho relativo: sha256} de cada arquivo da skill, para o pacote da execução."""
    raiz = Path(raiz_skill).resolve()
    return {p.relative_to(raiz).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(raiz.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc' and not any(x.startswith('BAK') for x in p.parts)}
