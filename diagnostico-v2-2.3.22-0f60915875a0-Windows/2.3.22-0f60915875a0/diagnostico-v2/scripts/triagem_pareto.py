"""Índice de provas existentes. Prioridade orienta esforço, sem substituir os aceites."""
from __future__ import annotations

import re
from pathlib import Path

import controle_execucao as CTRL
import inventario
import manifesto_bat
import rodar_f1
import tickets as T

CRITICO = re.compile(r'prescri|decad|obriga[cç][aã]o acess|prazo|auto de infra|omiss|compliance', re.I)
COMPLEXO = re.compile(r'tese|controvert|modula|duplic|aproveit|diverg|conflit', re.I)


def inventario_bat(tr):
    """Lê metadados de artefatos existentes. Não grava manifesto nem implica validação fiscal."""
    existente = manifesto_bat.ler(tr.cli)
    fontes = inventario.reconhecer_consultas(tr.d)
    saidas = {}
    for situacao, por_codigo in fontes.items():
        for codigo, nomes in por_codigo.items():
            for nome in nomes:
                p = Path(nome)
                abas = rodar_f1.abas(p) if p.suffix.lower() in {'.xlsx', '.xlsm'} else []
                saidas.setdefault(codigo, []).append({'arquivo': str(p.relative_to(tr.cli)), 'abas': abas,
                                                      'estado_observado': situacao, 'bytes': p.stat().st_size,
                                                      'mtime_ns': p.stat().st_mtime_ns,
                                                      'processada_visual': 'Base' in abas and codigo in rodar_f1.PROCESSADAS_PELO_BAT})
    processos = {}
    for e in existente.get('etapas_comprovadas') or []:
        for c in e.get('consultas') or []:
            processos.setdefault(str(c['codigo']), []).append({**c, 'script': e['script'], 'resultado': e['resultado'],
                                                               'reaproveitavel': e['reaproveitavel']})
    return {'versao': 1, 'manifesto': existente.get('estado', 'ausente'), 'manifesto_utilizado': bool(existente.get('usar')),
            'etapas_com_prova': processos, 'consultas_comprometidas': existente.get('consultas_comprometidas') or [],
            'f1_observado': rodar_f1.ultimo_fluxo(tr.cli), 'consultas': saidas,
            'limitacao': 'Inventário de metadados. Nome, abas e presença não certificam conciliação ou qualidade tributária.'}


def inventario_persistido(tr):
    pasta = tr.raiz / 'supervisor'
    idx = pasta / 'indice-bat-p0.json'
    antigo = T._ler_json(idx, {}) or {}
    arquivos = []
    for por_codigo in inventario.reconhecer_consultas(tr.d).values():
        for nomes in por_codigo.values():
            arquivos.extend(Path(n) for n in nomes)
    m = manifesto_bat.caminho(tr.cli)
    if m.is_file():
        arquivos.append(m)
    controle = tr.base / 'bat_leitura.json'
    if controle.is_file():
        arquivos.append(controle)
    chave = CTRL.resumo_hash([(str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(set(arquivos))])
    if antigo.get('chave') == chave:
        return antigo
    novo = {**inventario_bat(tr), 'chave': chave}
    CTRL.gravar(idx, novo)
    return novo


def avaliar_ponto(ponto, anterior):
    estado = anterior.get('estado')
    valor = anterior.get('valor') if type(anterior.get('valor')) in (int, float) else None
    evid = anterior.get('evidencia') or anterior.get('origens')
    texto = ' '.join(str(x or '') for x in (ponto, anterior.get('criterio'), anterior.get('resultado')))
    critico, complexo = bool(CRITICO.search(texto)), bool(COMPLEXO.search(texto))
    comprovado = bool(evid) and estado in {'Inaplicável com comprovação', 'Triagem determinística executada'}
    material = critico or (valor is not None and abs(valor) >= T.MATERIALIDADE)
    nivel = 1 if comprovado else 3 if material or complexo else 2
    return {'ponto': ponto, 'nivel': nivel, 'estado_existente': estado,
            'aplicabilidade': 'inaplicável com prova' if comprovado and estado.startswith('Inaplicável') else
            'a investigar' if estado is None else 'conforme recibo existente',
            'potencial_financeiro': valor, 'materialidade': 'prioritária' if material else 'a qualificar',
            'urgencia': 'verificar prazo ou dever crítico' if critico else 'a qualificar',
            'complexidade': 'aprofundar premissas' if complexo else 'a qualificar',
            'evidencia_existente': evid, 'ia_para_julgamento': not comprovado}


def escopo(tr, nns):
    """Fatia por ticket; o universo e os responsáveis continuam sob os gates do tracker."""
    idx = inventario_persistido(tr)
    consulta_base = idx.get('consultas', {})
    consol = T._ler_json(tr.an / 'checklist_conclusoes.json', {}) or {}
    pontos_existentes = consol.get('pontos', {})
    plano = {}
    for nn in nns:
        t = tr.ticket(nn)
        cs = set(t.escopo.get('consultas') or [])
        pts = set(t.escopo.get('pontos') or []) | set(t.escopo.get('teses') or [])
        if nn in ('80', '81'):
            pts |= T._pontos_do_roteiro()
        pts |= {k for k in T._pontos_do_roteiro() if k.split('_', 1)[0] in cs}
        dados_proprios = (T._ler_json(tr.saida(nn) / 'checklist.json', {}) or {}).get('pontos', {})
        niveis = [avaliar_ponto(p, dados_proprios.get(p) or pontos_existentes.get(p) or {}) for p in sorted(pts)]
        plano[nn] = {'escopo': t.escopo, 'pontos': niveis, 'consultas_bat': {c: consulta_base.get(c, []) for c in sorted(cs)},
                     'etapas_com_prova': {c: idx.get('etapas_com_prova', {}).get(c, []) for c in sorted(cs)},
                     'consultas_comprometidas': sorted(cs & set(idx.get('consultas_comprometidas', []))),
                     'saida_anterior': str(tr.saida(nn)), 'manifesto': idx.get('manifesto'), 'limitacao_bat': idx['limitacao']}
    path = tr.raiz / 'supervisor' / f'escopo-p0-{"-".join(nns)}.json'
    CTRL.gravar(path, plano)
    nivel = max((p['nivel'] for t in plano.values() for p in t['pontos']), default=2)
    return path, nivel
