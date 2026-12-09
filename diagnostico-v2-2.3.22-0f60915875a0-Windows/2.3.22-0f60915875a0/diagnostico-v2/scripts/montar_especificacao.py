"""Monta a `especificacao.json` a partir do julgamento do analista e das partes automáticas.

Uso:  python -I montar_especificacao.py "<pasta do cliente>" [--julgamento <julgamento.json>] [--saida <especificacao.json>]

O analista escreve só o que exige julgamento em `_Análise das consultas/julgamento.json` (formato: as mesmas chaves da
especificação em `references/contratos.md`, só as que ele decide): `escopo`, `perfil`, `limitacoes`, `consultas`
(as que os recortes leem, inclusive apoio `AP_*`), `consultas_nao_analisadas`, `consultas_inventario` (só as
declarações dele), `frentes`, `familias`, `carteira`, `painel`, `arquivos_analise` e o que mais quiser fixar.

Este script completa o resto, sem decidir nada fiscal:
  versao, modo, data_analise (hoje), raiz_cliente, saida, recortes   padrões do pool (o julgamento pode trocar)
  cliente                                                           nome e CNPJ do 0000 das SPED (preparar.py)
  consultas_inventario                                              proposta do inventario_auto + declarações do analista
                                                                    (proposta não decidida não vira declaração: fica
                                                                    listada como "falta declarar")
  resultados_checklist                                              `_base/resultados_checklist.json` (recibos_checklist.py),
                                                                    quando existir; o do julgamento prevalece por ponto
  arquivos_analise                                                  contexto.md e bloco_m.md, se existirem e não declarados

Mescla: chave do julgamento substitui a automática; `consultas_inventario` e `resultados_checklist` são mesclados por
código/ponto. Imprime o que falta declarar. Erro de leitura: [ERRO] e código 1. Nunca grava fora da pasta do cliente.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ANALISE = Path('2. Diagnóstico') / '_Análise das consultas'
SAIDA_PADRAO = '2. Diagnóstico/_Análise das consultas/Execucoes PF'
RECORTES_PADRAO = '2. Diagnóstico/_Análise das consultas/recortes.py'
ESTADOS_DECIDIDOS = {'analisada', 'analisada_sem_apontamentos', 'parcial', 'nao_executada', 'inaplicavel', 'apoio'}


def _ler(p: Path, padrao=None):
    if not p.exists():
        return padrao
    return json.loads(p.read_text(encoding='utf-8'))


def montar(cliente: Path, julgamento: dict, hoje: str | None = None) -> tuple[dict, list[str]]:
    analise = cliente / ANALISE
    base = analise / '_base'
    avisos = []
    prep = _ler(base / 'preparacao.json', {}) or {}
    cnpj = prep.get('cnpj') or ''
    spec = {'versao': 1, 'modo': 'autonomo', 'data_analise': hoje or date.today().isoformat(),
            'raiz_cliente': '../..', 'saida': SAIDA_PADRAO, 'recortes': RECORTES_PADRAO}
    if cnpj:
        spec['cliente'] = f"{cliente.name} - CNPJ {cnpj}"
    docs = [f'2. Diagnóstico/_Análise das consultas/{n}' for n in ('contexto.md', 'bloco_m.md') if (analise / n).exists()]
    if docs:
        spec['arquivos_analise'] = docs

    proposta = (_ler(base / 'consultas_inventario.proposta.json', {}) or {}).get('consultas', {})
    declaradas = dict(julgamento.get('consultas_inventario') or {})
    inventario, falta = {}, []
    for codigo, item in sorted(proposta.items()):
        if codigo in declaradas:
            continue
        sug = (item or {}).get('estado_sugerido') or {}
        if sug.get('estado') in ESTADOS_DECIDIDOS and not sug.get('acao', '').startswith('analista declara'):
            inventario[codigo] = {k: v for k, v in sug.items() if k not in ('acao', 'sugestao_nao_aplicada')}
        else:
            falta.append(codigo)
    inventario.update(declaradas)
    if inventario:
        spec['consultas_inventario'] = dict(sorted(inventario.items()))

    recibos = _ler(base / 'resultados_checklist.json', None)
    if isinstance(recibos, dict) and isinstance(recibos.get('resultados_checklist'), dict):
        recibos = recibos['resultados_checklist']
    if recibos or julgamento.get('resultados_checklist'):
        spec['resultados_checklist'] = {**(recibos or {}), **(julgamento.get('resultados_checklist') or {})}

    for chave, valor in julgamento.items():
        if chave in ('consultas_inventario', 'resultados_checklist'):
            continue
        spec[chave] = valor
    if 'consultas' not in spec:
        spec['consultas'] = {}
        avisos.append('julgamento sem "consultas": os recortes não leem nenhuma consulta')
    if falta:
        avisos.append('falta declarar em consultas_inventario: ' + ', '.join(falta))
    return spec, avisos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('pasta')
    ap.add_argument('--julgamento', default='')
    ap.add_argument('--saida', default='')
    a = ap.parse_args(argv)
    cliente = Path(a.pasta)
    analise = cliente / ANALISE
    arq_julg = Path(a.julgamento) if a.julgamento else analise / 'julgamento.json'
    try:
        julgamento = _ler(arq_julg, None)
        if julgamento is None:
            print(f'[ERRO] julgamento do analista não encontrado: {arq_julg}')
            return 1
        spec, avisos = montar(cliente, julgamento)
    except (OSError, ValueError) as erro:
        print(f'[ERRO] {type(erro).__name__}: {erro}')
        return 1
    destino = Path(a.saida) if a.saida else analise / 'especificacao.json'
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix('.parte.json')
    tmp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
    tmp.replace(destino)
    auto = sorted(set(spec) - set(julgamento))
    print(f'Especificação: {destino.name} · {destino.stat().st_size // 1024} KB · do analista: {len(julgamento)} chaves · '
          f'automáticas: {", ".join(auto)}')
    for aviso in avisos:
        print('[AVISO] ' + aviso)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
