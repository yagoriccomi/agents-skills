"""Maturidade do diagnóstico: quanto já sai de Python e quanto ainda depende da IA (direcionamento do Diego, 29/11/2026).

Uso: python -I maturidade.py "<pasta do cliente>" [--pacote <dir>] [--auditoria <dir com auditoria_*.json>] [--json]

Por achado material do pacote final, a origem da identificação:
  rotina    papel de rotina determinística da skill (`_base/papeis/AP_*`, preparado antes dos agentes)
  consulta  consulta do Sistema MA (BAT): Python identificou as linhas; o agente selecionou e concluiu
  agente    papel montado pelo agente da frente (`saidas/NN/papeis`) ou fonte sem rotina: a identificação é da IA
Valor determinístico: o valor sai da base sem parâmetro escolhido pelo agente (memória sem `parametros`).
Exigiu auditoria: achado com veredito diferente de "confirmado" na auditoria, ou que reprovou controle determinístico.
Custo e tempo: `supervisor/execucoes.jsonl` (worker) e os eventos (primeiro e último).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


def origem(a, cli: Path) -> str:
    c = str(a.get('consulta') or '')
    fonte = str((a.get('fonte') or {}).get('arquivo') or '')
    if re.fullmatch(r'\d{3}', c):
        return 'consulta'
    if c.startswith('AP_'):
        if re.search(r'[\\/]_base[\\/]papeis[\\/]', fonte):
            return 'rotina'
        return 'agente'
    return 'agente'


def medir(cli, pacote=None, auditoria_dir=None, materialidade=3000.0) -> dict:
    import encerramento
    import auditoria as AUD
    cli = Path(cli)
    an = cli / '2. Diagnóstico' / '_Análise das consultas'
    pac = Path(pacote) if pacote else encerramento.pacote_final(an)
    reg = json.loads((pac / 'achados.json').read_text(encoding='utf-8'))
    mats = AUD.materiais(reg.get('achados') or [], materialidade)
    res = {}
    for t in ('Oportunidade', 'Risco'):
        xs = [a for a in mats if a.get('tipo') == t]
        por = {}
        for a in xs:
            o = origem(a, cli)
            d = por.setdefault(o, {'n': 0, 'valor': 0.0})
            d['n'] += 1
            d['valor'] += float(a.get('valor') or 0)
        tot_n, tot_v = len(xs), sum(float(a.get('valor') or 0) for a in xs)
        py_n = sum(v['n'] for k, v in por.items() if k in ('rotina', 'consulta'))
        py_v = sum(v['valor'] for k, v in por.items() if k in ('rotina', 'consulta'))
        det_v = sum(float(a.get('valor') or 0) for a in xs
                    if not (((a.get('calculo') or {}).get('memoria') or {}).get('parametros')))
        res[t] = {'achados': tot_n, 'valor': round(tot_v, 2), 'por_origem': por,
                  'identificado_por_python_pct_n': round(100 * py_n / tot_n, 1) if tot_n else None,
                  'identificado_por_python_pct_valor': round(100 * py_v / tot_v, 1) if tot_v else None,
                  'valor_deterministico_pct': round(100 * det_v / tot_v, 1) if tot_v else None}
    aud = {}
    from arquivos_producao import tracker
    d = Path(auditoria_dir) if auditoria_dir else tracker(cli / '2. Diagnóstico') / 'saidas' / '92'
    for dom in AUD.DOMINIOS:
        p = d / f'auditoria_{dom}.json'
        if p.is_file():
            r = json.loads(p.read_text(encoding='utf-8'))
            for x in r.get('achados') or []:
                aud[x.get('id')] = x
            for o in r.get('omissoes') or []:
                aud.setdefault('_omissoes', []).append(o)
    if aud:
        exame = [x for k, x in aud.items() if k != '_omissoes']
        nao_conf = [x for x in exame if str(x.get('veredito')).lower() != 'confirmado']
        cats = {}
        for x in nao_conf + aud.get('_omissoes', []):
            cats[x.get('categoria') or '?'] = cats.get(x.get('categoria') or '?', 0) + 1
        res['auditoria'] = {'examinados': len(exame), 'nao_confirmados': len(nao_conf),
                            'exigiu_auditoria_pct': round(100 * len(nao_conf) / len(exame), 1) if exame else None,
                            'omissoes': len(aud.get('_omissoes', [])), 'descobertas_por_categoria': cats}
    from arquivos_producao import tracker
    sup = tracker(cli / '2. Diagnóstico') / 'supervisor' / 'execucoes.jsonl'
    if sup.is_file():
        ex = [json.loads(ln) for ln in sup.read_text(encoding='utf-8').splitlines() if ln.strip()]
        res['custo_usd'] = round(sum(e.get('custo_usd') or 0 for e in ex), 2)
        res['worker_min'] = round(sum(e.get('segundos_worker_real') or e.get('segundos') or 0 for e in ex) / 60, 1)
        por_papel = {}
        for e in ex:
            arq = Path(str(e.get('arquivo') or '')).name
            papel = 'auditoria' if '92-revisor_Assertividade' in arq else 'revisão' if arq.startswith(('92-', '93-')) else 'investigação'
            por_papel[papel] = round(por_papel.get(papel, 0) + (e.get('custo_usd') or 0), 2)
        res['custo_por_papel'] = por_papel
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cliente')
    ap.add_argument('--pacote', default='')
    ap.add_argument('--auditoria', default='')
    ap.add_argument('--json', action='store_true')
    o = ap.parse_args(argv)
    r = medir(o.cliente, o.pacote or None, o.auditoria or None)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
