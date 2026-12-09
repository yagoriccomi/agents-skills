"""Replay somente leitura. Recebe o histórico local da contenção e produz JSON em stdout."""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import auditoria_pareto as AP
import controle_execucao as CTRL
import tickets as T
import triagem_pareto as TP


def ler(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def replay_cota(despachos):
    """Conta repetições de erro em até 5 min depois de um limite conhecido pelo mesmo ticket e papel.

    Exclui workers cujo início precede a resposta do fornecedor e episódios com retorno bem-sucedido.
    Este cenário conservador supõe que nenhum reset explícito ocorreu durante os cinco minutos.
    """
    janela = dt.timedelta(minutes=5)
    terminais = {}
    evitados = []
    for w in sorted(despachos, key=lambda x: x['inicio']):
        chave = w['tickets'], w['papel']
        inicio = dt.datetime.fromisoformat(w['inicio'])
        anterior = terminais.get(chave)
        if w.get('cota'):
            if anterior is not None and anterior <= inicio <= anterior + janela:
                evitados.append(w)
            segundos = w.get('segundos_worker')
            if segundos is not None:
                fim = inicio + dt.timedelta(seconds=segundos)
                terminais[chave] = max(anterior or fim, fim)
        elif w.get('ok'):
            terminais.pop(chave, None)
    return {'despachos': len(evitados), 'tokens_que_constam_nesses_despachos': sum(
            CTRL.tokens(w['tokens']) for w in evitados), 'transcricoes': [w['arquivo'] for w in evitados]}


def _eixos_no_historico(tr, ds):
    cont = collections.Counter(w['papel'] for w in ds if w['tickets'] == '92')
    salvos = [p.name for p in tr.saida('92').glob('auditoria_*.json')]
    return {'despachos': sum(cont.values()), 'repeticoes_por_papel': sum(v-1 for v in cont.values()),
            'artefatos_atuais': sorted(salvos), 'economia_historica_exata': None,
            'motivo': 'Sem recibo de hash dos insumos por despacho no legado.'}


def _rv_no_historico(tr, ds):
    r = AP.apontamentos(tr)
    verificacao = T._ler_json(tr.saida('93') / 'verificacao.json', {}) or {}
    estados = collections.Counter(v.get('estado') for v in (verificacao.get('itens') or {}).values())
    cont = collections.Counter(w['papel'] for w in ds if w['tickets'] == '93' and w.get('ok') is True)
    return {'despachos_93': sum(w['tickets'] == '93' for w in ds), 'rvs_alto_medio': len(r),
            'verificacoes_registradas': dict(estados), 'correcoes_e_verificacoes_com_ok': dict(cont),
            'despachos_alem_de_dois_ciclos_ok': sum(max(0, cont[p]-2) for p in ('executor', 'verificador93')),
            'nota': 'Cenário de teto por ticket e papel. Adiar até revisão humana pode deixar achados em aberto.'}


def cobertura(base, empresas):
    medicao = ler(base / 'cobertura_metricas.json')['checklist']
    linhas = {}
    for e in empresas:
        nome, tr = e['empresa'], T.Tracker(e['projeto'])
        p = tr.an / 'checklist_conclusoes.json'
        manual = ler(p) if p.is_file() else None
        historico = medicao.get(nome, {})
        f = Path(historico['arquivo']) if historico else None
        pacote = ler(f) if f and f.is_file() else None
        linhas[nome] = {'conclusoes_manuais': len(manual.get('pontos') or {}) if manual else None,
                       'checklist_execucao': len(pacote['pontos']) if pacote else None,
                       'estados_do_pacote': dict(collections.Counter(p['estado'] for p in pacote['pontos'])) if pacote else {},
                       'pacote': str(f) if pacote else None}
    return {'por_empresa': linhas, **{k: {'arquivos': sum(r[k] is not None for r in linhas.values()),
             'pontos': sum(r[k] or 0 for r in linhas.values())} for k in ('conclusoes_manuais', 'checklist_execucao')}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('historico', type=Path)
    ap.add_argument('empresas', nargs='+')
    a = ap.parse_args()
    info = ler(a.historico / 'auditoria.json')
    rep = {}
    retrospectivo = {}
    for e in info['empresas']:
        tr = T.Tracker(e['projeto'])
        if e['empresa'] in a.empresas:
            rep[e['empresa']] = {'cota': replay_cota(e['despachos']), '92': _eixos_no_historico(tr, e['despachos']),
                                 '93': _rv_no_historico(tr, e['despachos'])}
        bat = T._ler_json(tr.base / 'bat_leitura.json', {}) or {}
        if bat.get('estado') == 'ausente':
            idx = TP.inventario_bat(tr)
            retrospectivo[e['empresa']] = {
                'manifesto': idx['manifesto'], 'consultas_com_arquivos': len(idx['consultas']),
                'abas_base_em_processadas': sorted(c for c, rs in idx['consultas'].items()
                                                    if any(r['processada_visual'] for r in rs)),
                'limitacao': idx['limitacao']}
    print(json.dumps({'replay': rep, 'cobertura': cobertura(a.historico, info['empresas']),
                      'bat_retrospectivo': retrospectivo}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
