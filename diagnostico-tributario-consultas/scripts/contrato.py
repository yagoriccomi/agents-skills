"""Persistência e contrato compartilhados pelos dois comandos."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import hashlib
import json
import uuid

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
    alvo = (Path(raiz) / relativo).resolve()
    if not alvo.is_relative_to(Path(raiz).resolve()):
        raise ValueError(f'Caminho fora da pasta do cliente: {relativo}')
    return alvo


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


def origens_consulta(raiz, padrao, saida):
    gerados = (saida / 'diagnosticos', saida / 'apresentacoes')
    return sorted(p for p in raiz.glob(padrao)
                  if not p.name.startswith('~$') and not any(p.is_relative_to(d) for d in gerados))


def parametros_analise(spec):
    apresentacao = {'modelo', 'destino', 'linhas', 'sumario', 'termo', 'abas_remover',
                    'abas_muito_ocultas', 'cancelados', 'evidencias'}
    return {k: v for k, v in spec.items() if k not in apresentacao}


def hash_base(arquivo):
    with arquivo.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def versao_arquivo(arquivo):
    st = arquivo.stat()
    return [st.st_size, st.st_mtime_ns]
