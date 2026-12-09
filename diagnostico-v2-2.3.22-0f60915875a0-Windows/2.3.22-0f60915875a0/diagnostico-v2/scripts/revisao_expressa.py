"""Revisão expressa de empresa já diagnosticada (regra do Diego, 29/11/2026): reaproveita o pacote final existente com
o Sumário executivo interativo, sem rodar de novo o BAT, as investigações ou os tickets.

  python -I revisao_expressa.py preparar "<pasta do cliente>"
      Grava ou completa `2. Diagnóstico/executivo.json` com um esqueleto para cada item apresentável sem texto
      executivo (sem apagar o que já foi escrito), regenera a carteira do PF com os textos e lista o que falta.
  python -I revisao_expressa.py estado "<pasta do cliente>"
      Só lista os itens ainda sem situação identificada e recomendação.

O esqueleto traz, para quem escreve, o título, o valor, a classe e a referência técnica do item (`_referencia`). Só
`situacao`, `recomendacao` e, se houver documento, `documentos[].finalidade` vão ao cliente. O procedimento completo
está em references/revisao_expressa.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import comunicacao as CO  # noqa: E402
import encerramento  # noqa: E402


def _pacote(raiz: Path) -> Path:
    an = raiz / '2. Diagnóstico' / '_Análise das consultas'
    p = encerramento.pacote_final(an) or encerramento.pacote_mais_recente(an)
    if p is None:
        raise SystemExit('[ERRO] Nenhum pacote de diagnóstico em ' + str(an / 'Execucoes PF' / 'diagnosticos'))
    return p


def pendentes(raiz: Path):
    reg = json.loads((_pacote(raiz) / 'achados.json').read_text(encoding='utf-8-sig'))
    CO.carregar_executivo(raiz)
    return reg, CO.pendentes_executivo(reg)


def estimadas_sem_documento(reg) -> list:
    """R25: oportunidade estimada apresentada sem documento específico (o executivo.json pode trazê-lo)."""
    return [a['id'] for a in reg['achados'] if CO.apresentavel(a) and a.get('tipo') == 'Oportunidade'
            and a.get('status') != 'aprovado' and not [d for d in CO._ap(a).get('documentos') or []
                                                       if isinstance(d, dict) and str(d.get('documento') or '').strip()]]


def preparar(raiz: Path) -> dict:
    reg, faltam = pendentes(raiz)
    arq = raiz / '2. Diagnóstico' / CO.ARQ_EXECUTIVO
    ex = json.loads(arq.read_text(encoding='utf-8-sig')) if arq.is_file() else {'itens': {}}
    por_id = {a['id']: a for a in reg['achados']}
    for i in faltam:
        if i in ex['itens']:
            continue
        a, ap = por_id[i], por_id[i].get('apresentacao') or {}
        ex['itens'][i] = {'titulo': CO.titulo_executivo(ap.get('titulo') or i), 'situacao': '', 'recomendacao': '',
                          'documentos': [{'documento': d.get('documento'), 'finalidade': ''}
                                         for d in ap.get('documentos') or [] if isinstance(d, dict) and d.get('documento')],
                          '_referencia': {'tipo': a.get('tipo'), 'valor': a.get('valor'), 'status': a.get('status'),
                                          'classe': ap.get('classe'), 'premissa': ap.get('premissa') or ''}}
    for i in estimadas_sem_documento(reg):
        ex['itens'].setdefault(i, {}).setdefault('documentos', [{'documento': '', 'finalidade': ''}])
    arq.write_text(json.dumps(ex, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    import carteira_automatica
    carteira, _ = carteira_automatica.gravar(_pacote(raiz))
    reg, faltam = pendentes(raiz)
    return {'executivo_json': str(arq), 'carteira': str(carteira), 'sem_texto_executivo': faltam,
            'estimadas_sem_documento': estimadas_sem_documento(reg)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 3 or sys.argv[1] not in ('preparar', 'estado'):
        raise SystemExit(__doc__)
    raiz = Path(sys.argv[2]).resolve()
    if sys.argv[1] == 'preparar':
        r = preparar(raiz)
    else:
        reg, faltam = pendentes(raiz)
        r = {'sem_texto_executivo': faltam, 'estimadas_sem_documento': estimadas_sem_documento(reg)}
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(1 if r['sem_texto_executivo'] or r['estimadas_sem_documento'] else 0)
