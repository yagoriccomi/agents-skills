"""Revisão tributária independente (P0-2 da homologação; caso de referência, 28/11/2026).

O aceite da frente prova a conta (memória) e a resposta a cada instrução (instrucoes.py), mas não o mérito: na 112 a
memória do R14_CAFE estava certa e a premissa errada (café com alíquota zero). Este módulo dá ao eixo Assertividade do
92 um contrato que vale para qualquer empresa, inédita ou não, e não se satisfaz com texto genérico:

- para cada achado MATERIAL do pacote (valor ≥ materialidade, ou confirmado), o revisor escreve um bloco `### <ID>` com
  as dez dimensões abaixo, cada uma com a conclusão e a fonte consultada (arquivo, registro, dispositivo, valor) ou
  "não se aplica: <motivo>", e um `Veredito: sustentado | ajustar (RV-A<n>) | refutado (RV-A<n>)`;
- o aceite do 92 recusa dimensão ausente, sem fonte concreta, repetida em vários achados (cópia), e veredito de ajuste
  sem o RV correspondente;
- o RV de ajuste vai ao 93 como instrução vigente; quem corrige pode divergir com fundamento e prova (tratamento.json):
  o revisor exige sustentação, não concordância.

Diagnóstico anterior reprovado (`reprovar`): cada achado do pacote reprovado vira ponto da frente dona, que justifica
com fundamento e evidência a manutenção ou a alteração de valor e classe (instrucoes.py).
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

DIMENSOES = (
    ('elegibilidade', 'Elegibilidade tributária'),
    ('legislacao', 'Legislação vigente na competência'),
    ('universo', 'Universo de documentos considerado'),
    ('exclusoes', 'Exclusões e justificativas'),
    ('creditos_apropriados', 'Créditos já apropriados (F100/F120/F130, M105, E110)'),
    ('pagamentos', 'Pagamentos, pedidos, ressarcimentos e compensações'),
    ('sobreposicao', 'Sobreposições'),
    ('saldo', 'Saldo efetivamente disponível'),
    ('classificacao', 'Classificação'),
    ('monetizacao', 'Monetização e prazos'),
)
RX_CONCRETO = re.compile(r'\d{3,}|\bart\.|\bLei\b|\bIN\b|\bCST\b|\bNCM\b|\b[A-Z]\d{3}\b|\.(xlsx|xlsm|csv|json|parquet|pdf|txt)\b'
                         r'|R\$\s?\d|não se aplica:', re.I)
RX_VEREDITO = re.compile(r'^\s*Veredito:\s*(sustentado|ajustar|refutado)\b(.*)$', re.I | re.M)
MIN_LINHA = 30


def materiais(achados: list, materialidade: float = 3000.0) -> list:
    return [a for a in achados if a.get('status') != 'cancelado' and a.get('valor') is not None
            and (a.get('status') == 'aprovado' or float(a['valor']) >= materialidade)]


def _blocos(txt: str) -> dict:
    out = {}
    for m in re.finditer(r'(?ms)^#{3,4}\s+([A-Za-z][A-Za-z0-9_]{1,23})\b.*?(?=^#{3,4}\s|\Z)', txt):
        out[m[1]] = m[0]
    return out


def conferir_assertividade(txt: str, achados: list, materialidade: float = 3000.0) -> list:
    """Falhas do eixo Assertividade do 92 (texto do Assertividade.md)."""
    falhas = []
    blocos = _blocos(txt)
    vistos = {}
    for a in materiais(achados, materialidade):
        i = a['id']
        b = blocos.get(i)
        if not b:
            falhas.append(f'REVISAO_ACHADO_SEM_EXAME: {i} (R$ {float(a["valor"]):,.2f}) não tem bloco "### {i}" com as dez '
                          'dimensões no eixo Assertividade')
            continue
        for chave, rotulo in DIMENSOES:
            m = re.search(r'(?im)^\s*-\s*' + re.escape(rotulo.split(' (')[0]) + r'[^:\n]*:\s*(.+)$', b) or \
                re.search(r'(?im)^\s*-\s*' + chave + r'\s*:\s*(.+)$', b)
            if not m:
                falhas.append(f'REVISAO_DIMENSAO_AUSENTE: {i}: falta "{rotulo}"')
                continue
            linha = m[1].strip()
            if len(linha) < MIN_LINHA or not RX_CONCRETO.search(linha):
                falhas.append(f'REVISAO_DIMENSAO_GENERICA: {i}: "{rotulo}" sem a fonte consultada (arquivo, registro, '
                              f'dispositivo ou valor) ou "não se aplica: <motivo>": "{linha[:80]}"')
            k = re.sub(r'\W+', ' ', linha.lower()).strip()
            vistos.setdefault((chave, k), []).append(i)
        v = RX_VEREDITO.search(b)
        if not v:
            falhas.append(f'REVISAO_SEM_VEREDITO: {i}: "Veredito: sustentado | ajustar (RV-A<n>) | refutado (RV-A<n>)"')
        elif v[1].lower() in ('ajustar', 'refutado') and not re.search(r'RV-A\d+', v[2]):
            falhas.append(f'REVISAO_VEREDITO_SEM_RV: {i}: veredito "{v[1]}" sem o RV-A que leva o ajuste ao 93')
    for (chave, k), ids in vistos.items():
        if len(ids) >= 3 and not k.startswith('não se aplica'):
            falhas.append(f'REVISAO_DIMENSAO_GENERICA: a mesma conclusão de "{dict(DIMENSOES)[chave]}" foi copiada em '
                          f'{len(ids)} achados ({", ".join(ids[:4])}); examine cada um')
    return falhas


# ------------------------------------------------------------------------------------------ diagnóstico reprovado

def arquivo_reprovacoes(tr) -> Path:
    return tr.raiz / 'reprovacoes.json'


def reprovar(tr, pacote: Path, motivo: str, por: str = '') -> dict:
    """Registra um pacote reprovado (foto dos achados: valor, classe, tipo). Vale para qualquer empresa."""
    pacote = Path(pacote)
    reg = json.loads((pacote / 'achados.json').read_text(encoding='utf-8'))
    foto = {a['id']: {'valor': a.get('valor'), 'classe': (a.get('apresentacao') or {}).get('classe') or a.get('status'),
                      'tipo': a.get('tipo'), 'status': a.get('status')}
            for a in reg.get('achados') or [] if a.get('status') != 'cancelado'}
    arq = arquivo_reprovacoes(tr)
    lst = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    item = {'pacote': pacote.name, 'ts': datetime.now().isoformat(timespec='seconds'), 'motivo': motivo, 'por': por,
            'achados': foto}
    lst = [x for x in lst if x.get('pacote') != pacote.name] + [item]
    arq.write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding='utf-8')
    return item


def reprovacoes(tr) -> list:
    arq = arquivo_reprovacoes(tr)
    try:
        return json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else []
    except ValueError:
        return []


def dono_do_achado(tr, aid: str, ids_atuais_por_ticket: dict) -> str | None:
    for nn, ids in ids_atuais_por_ticket.items():
        if aid in ids:
            return nn
    rx = re.compile(r'(?<![A-Za-z0-9_])' + re.escape(aid) + r'(?![A-Za-z0-9_])')
    for s in sorted(tr.saidas.iterdir()) if tr.saidas.is_dir() else []:
        if not s.is_dir() or not s.name.isdigit() or int(s.name) >= 90:
            continue
        for n in ('recortes.py', 'julgamento.json', 'resumo.md', '_antes_devolucao.json'):
            p = s / n
            if p.is_file() and rx.search(p.read_text(encoding='utf-8', errors='replace')):
                return s.name
    return None


def valor_atual(tr, nn: str, aid: str):
    """Valor e classe do achado no último teste da frente (saidas/NN/_teste/achados.json), quando houver."""
    arq = tr.saida(nn) / '_teste' / 'achados.json'
    try:
        reg = json.loads(arq.read_text(encoding='utf-8')) if arq.is_file() else {}
    except ValueError:
        return None
    a = next((x for x in reg.get('achados') or [] if x.get('id') == aid), None)
    if not a:
        return None
    return {'valor': a.get('valor'), 'classe': (a.get('apresentacao') or {}).get('classe') or a.get('status')}
