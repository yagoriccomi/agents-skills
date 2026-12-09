"""Estado de cobertura do diagnóstico para e-mail e Termo (somente leitura do achados.json da versão).

Mesma regra de `diagnostico-tributario-consultas/scripts/frentes.py`: sem `cobertura_completa`, toda comunicação sai identificada
como PRELIMINAR / NÃO VALIDADA e nenhum valor preliminar é apresentado como crédito confirmado ou disponível.
"""
import json
from pathlib import Path

COMPLETA, INCOMPLETA, NAO_VERIFICADA = 'cobertura_completa', 'cobertura_incompleta', 'cobertura_nao_verificada'
MARCA = 'PRELIMINAR — NÃO VALIDADO'


def estado(registro):
    cob = (registro or {}).get('validacao_cobertura')
    if not cob:
        return NAO_VERIFICADA
    return COMPLETA if cob.get('cobertura') == COMPLETA else INCOMPLETA


def faixa(registro):
    e = estado(registro)
    if e == COMPLETA:
        return None
    n = len(((registro or {}).get('validacao_cobertura') or {}).get('pendencias') or [])
    motivo = ('cobertura de consultas e frentes incompleta' + (f' ({n} pendência(s))' if n else '')
              if e == INCOMPLETA else 'cobertura de consultas e frentes não verificada (versão anterior ao controle)')
    return f'{MARCA} · {motivo}. Valores são estimativas do diagnóstico e não constituem crédito confirmado ou disponível.'


def ler(pacote):
    return json.loads((Path(pacote) / 'achados.json').read_text(encoding='utf-8-sig'))
