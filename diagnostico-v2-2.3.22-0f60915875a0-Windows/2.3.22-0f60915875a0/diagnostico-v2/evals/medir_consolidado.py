"""Ponto de controle (29/11/2026): todas as rotinas determinísticas nas empresas conhecidas e nas não usadas, sem gravar
nas bases (papéis numa pasta temporária), com a prova de integração e a medição consolidada.

Uso: python -I -X utf8 medir_consolidado.py [saida.json]

Por empresa:
- estado, resolução (integral / parcial / nao_parametrizado / sem_fonte) e tempo de cada rotina;
- indícios com natureza, valor e trabalho residual;
- integração: os ids que os tickets recebem (tickets.indicios_por_rotina) e os que a auditoria cobra
  (validar_especificacao.controles_indicios, sem achados: cada indício sem destino é um erro) têm de ser os mesmos.
Não mede acerto tributário: acerto só existe contra conferência independente (ver handoff/.../PONTO_DE_CONTROLE.md).
"""
import json
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import base_dados  # noqa: E402
import rotinas  # noqa: E402
import tickets  # noqa: E402
import validar_especificacao as VE  # noqa: E402
from rotinas import _comum as c  # noqa: E402

sys.path.insert(0, str(AQUI))
from medir_regras import CONHECIDAS, NAO_USADAS  # noqa: E402


def medir_empresa(cli):
    cli = Path(cli)
    if c.copia_de_teste(cli):
        return {'recusada': 'cópia de teste'}
    tmp = Path(tempfile.mkdtemp())
    ctx = c.contexto(cliente=cli, base=base_dados.pasta_base(cli))
    ctx['base'] = tmp
    out = {'rotinas': {}, 'segundos': 0.0}
    t0 = time.time()
    for nome in rotinas.ORDEM:
        t = time.time()
        try:
            p = rotinas.modulo(nome).executar(tmp, ctx)
            out['rotinas'][nome] = {'estado': p['estado'], 'resolucao': p.get('resolucao'), 'segundos': round(time.time() - t, 2),
                                    'indicios': [{'id': i['id'], 'natureza': i.get('natureza'), 'categoria': i.get('categoria'),
                                                  'valor': i.get('valor_referencia'), 'trabalho': i.get('trabalho_residual')}
                                                 for i in p['indicios']]}
        except Exception as e:          # noqa: BLE001
            out['rotinas'][nome] = {'estado': 'erro', 'erro': f'{type(e).__name__}: {e}'[:240], 'segundos': round(time.time() - t, 2)}
    out['segundos'] = round(time.time() - t0, 2)
    recebidos = {i for ids in tickets.indicios_por_rotina(SimpleNamespace(base=tmp)).values() for i in ids}
    erros, _ = VE.controles_indicios([], {}, tmp)
    cobrados = {i for i in recebidos if any(i in e for e in erros)}
    out['integracao'] = {'indicios_nos_papeis': sum(len(r.get('indicios') or []) for r in out['rotinas'].values()),
                         'recebidos_pelos_tickets': len(recebidos), 'cobrados_pela_auditoria': len(cobrados),
                         'sem_cobranca': sorted(recebidos - cobrados)}
    return out


def resumo(res):
    from collections import Counter
    rot, nat, trab = Counter(), Counter(), Counter()
    tempo, n_emp, erros = 0.0, 0, []
    for grupo in res.values():
        for emp, r in grupo.items():
            if 'rotinas' not in r:
                continue
            n_emp += 1
            tempo += r['segundos']
            for nome, x in r['rotinas'].items():
                rot[x.get('resolucao') or x['estado']] += 1
                if x['estado'] == 'erro':
                    erros.append(f'{emp}:{nome}: {x["erro"][:100]}')
                for i in x.get('indicios') or []:
                    nat[i['natureza']] += 1
                    trab[i['trabalho']] += 1
    return {'empresas': n_emp, 'execucoes': sum(rot.values()), 'resolucao': dict(rot), 'indicios_por_natureza': dict(nat),
            'segundos_total': round(tempo, 1), 'erros': erros}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    res = {'conhecidas': {k: medir_empresa(v) for k, v in sorted(CONHECIDAS.items())},
           'nao_usadas': {k: medir_empresa(v) for k, v in sorted(NAO_USADAS.items())}}
    res['resumo'] = resumo({k: res[k] for k in ('conhecidas', 'nao_usadas')})
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(txt, encoding='utf-8')
    print(json.dumps(res['resumo'], ensure_ascii=False, indent=1))
