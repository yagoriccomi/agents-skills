# -*- coding: utf-8 -*-
"""Contrato comum das rotinas (D-03): papel JSON, planilha de apoio, fontes com sha256, utilidades de competência.

Uma rotina sinaliza e quantifica; não decide classe, grau, pacificação nem monetização.
Sem fonte = estado `sem_fonte` (nunca zero). Ausência documental não é inexistência.
"""
from __future__ import annotations

import calendar
import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPTS = AQUI.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import base_dados  # noqa: E402

VERSAO = '1'
ESTADOS = ('sem_ocorrencia', 'com_indicio', 'inaplicavel', 'sem_fonte')
TOL = 1.00          # tolerância absoluta em reais para diferenças de cadeia e conciliação
REFERENCES = SCRIPTS.parent / 'references'


# ---------------------------------------------------------------- contexto
SENTINELA_TESTE = '_COPIA_DE_TESTE.txt'


def copia_de_teste(caminho):
    """True quando a pasta (ou uma acima dela) tem o arquivo-sentinela de cópia de teste: dados com [fixture], marcas
    forçadas para testar a apresentação (ex.: tese não pacificada simulada). Nada dessas cópias é conclusão tributária
    real; a medição de regras as recusa e o papel leva a marca (29/11/2026, caso caso de referência 135.465,14)."""
    if not caminho:
        return False
    p = Path(caminho).resolve()
    return any((q / SENTINELA_TESTE).is_file() for q in (p, *p.parents))


def contexto(cliente=None, base=None, hoje=None, con=None):
    base = Path(base) if base else base_dados.pasta_base(cliente)
    return {'cliente': Path(cliente) if cliente else None, 'base': base, 'base_origem': base,
            'con': con or base_dados.abrir(base=base), 'hoje': hoje or date.today(),
            'manifesto': base_dados.ler_manifesto(base)}


def pasta_sped(ctx, tipo='efd_contrib'):
    """Pasta dos parquets do SPED (ex.: _base/sped/efd_contrib), mesmo quando os papéis vão a uma pasta temporária."""
    return Path(ctx.get('base_origem') or ctx['base']) / 'sped' / tipo


def garantir(base, ctx):
    ctx = dict(ctx or {})
    ctx.setdefault('base', Path(base))
    ctx.setdefault('hoje', date.today())
    if not ctx.get('con'):
        ctx['con'] = base_dados.abrir(base=ctx['base'])
    if not ctx.get('manifesto'):
        ctx['manifesto'] = base_dados.ler_manifesto(ctx['base'])
    return ctx


def tem(con, *views):
    ok = {r[0] for r in con.execute('SELECT view FROM catalogo').fetchall()}
    return all(v in ok for v in views)


def df(con, sql, params=None):
    return con.execute(sql, params or []).df()


# ---------------------------------------------------------------- competências
def mes_seguinte(c, n=1):
    a, m = int(c[:4]), int(c[5:7])
    t = a * 12 + (m - 1) + n
    return f'{t // 12:04d}-{t % 12 + 1:02d}'


def meses_entre(c1, c2):
    out, c = [], c1
    while c <= c2:
        out.append(c)
        c = mes_seguinte(c)
    return out


def ultimo_dia(c):
    a, m = int(c[:4]), int(c[5:7])
    return date(a, m, calendar.monthrange(a, m)[1])


def comp_de_data(d):
    return f'{d.year:04d}-{d.month:02d}' if d else None


def mmaaaa(c):
    return f'{c[5:7]}{c[:4]}'


def sem_acento(t):
    return unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().upper()


def r2(v):
    return None if v is None else round(float(v), 2)


def brl(v):
    s = f'{float(v):,.2f}'
    return 'R$ ' + s.replace(',', '#').replace('.', ',').replace('#', '.')


# ---------------------------------------------------------------- fontes
def fontes_de(ctx, consultas):
    """consultas: lista de (view, [registros]). Devolve [{arquivo, sha256, registros}] dos arquivos que de fato
    aparecem nas views (coluna `arquivo`)."""
    con, man = ctx['con'], ctx['manifesto'].get('fontes', {})
    por = {}
    for view, regs in consultas:
        if not tem(con, view):
            continue
        for (arq,) in con.execute(f'SELECT DISTINCT arquivo FROM "{view}"').fetchall():
            por.setdefault(arq, set()).update(regs)
    return [{'arquivo': a, 'sha256': (man.get(a) or {}).get('sha256'), 'registros': sorted(r)} for a, r in sorted(por.items())]


def fonte_arquivo(ctx, caminho, registros):
    """Fonte fora da base (JSON da Central, Dados): sha256 calculado na hora."""
    cli = ctx.get('cliente')
    p = Path(caminho)
    rel = p.relative_to(cli).as_posix() if cli and p.is_relative_to(cli) else p.name
    return {'arquivo': rel, 'sha256': base_dados.sha256_arquivo(p), 'registros': list(registros)}


# ---------------------------------------------------------------- papel
def novo_papel(rotina, pontos, familias):
    return {'rotina': rotina, 'versao': VERSAO,
            'executada_em': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'fontes': [], 'universo': {'descricao': '', 'linhas': 0, 'competencias': []},
            'estado': 'sem_fonte', 'motivo': '', 'pontos_checklist': list(pontos), 'familias': list(familias),
            'indicios': [], 'papel_xlsx': None}


# Natureza da conclusão de cada indício (29/11/2026). Separa o que a lei e o cálculo provam do que é só sinal:
# - regra_comprovada: hipótese legal e fato provados nos registros (ex.: saldo negativo declarado e sem pedido no e-CAC);
# - calculo_deterministico: valor refeito pela regra sobre os registros, sem julgamento (ex.: crédito vedado ao cerealista);
# - indicio: sinal forte que pede conferência do fato (ex.: conta classificada pelo nome);
# - heuristica: palpite por padrão (nome de parceiro, descrição do bem). NÃO exclui oportunidade nem confirma risco;
#   só prioriza a conferência;
# - interpretacao_controvertida: depende de tese ou de leitura jurídica divergente (classe C);
# - pendencia_documental: depende de documento externo (classe D).
NATUREZAS = ('regra_comprovada', 'calculo_deterministico', 'indicio', 'heuristica', 'interpretacao_controvertida',
             'pendencia_documental')
NATUREZA_DA_CATEGORIA = {'A': 'calculo_deterministico', 'B': 'indicio', 'C': 'interpretacao_controvertida',
                         'D': 'pendencia_documental'}


# Inaplicável por lei ou por fato provado fecha o ponto do checklist sem IA (recibos_checklist exige `fundamento`).
# Inaplicável por falta de tabela (UF não parametrizada) NÃO é resultado negativo: fica aberto como investigação residual.
FUNDAMENTO_INAPLICAVEL = {
    'cerealista_credito_vedado': 'Lei 10.925/2004, art. 8º, § 4º, II: a vedação alcança só a PJ que vende com suspensão '
                                 '(CST 09); sem essa venda no acervo, não se aplica.',
    'ciap_interrompido': 'LC 87/1996, art. 20, § 5º: parcela de CIAP só existe para bem lançado no G125; a falta de CIAP '
                         'para aquisições de ativo é tratada pela rotina imobilizado (IM-CIAP-PRAZO).',
    'combustivel': 'Fato: sem compra de diesel nas entradas da EFD ICMS, não há crédito de combustível a conferir.',
    'prejuizo_fiscal': 'Lei 9.430/1996 e Lei 8.981/1995: prejuízo fiscal e base negativa só se apuram no lucro real.',
    'receitas_financeiras': 'Lei 9.718/1998, art. 3º (com a Lei 12.973/2014): no regime cumulativo puro a receita '
                            'financeira fica fora da base; o Decreto 8.426/2015 alcança só a PJ não cumulativa.',
    'saldo_negativo_nao_pedido': 'Lei 9.430/1996, art. 6º: saldo negativo de IRPJ/CSLL só se apura no lucro real (N630/N670).',
}


# O que sobra para a IA depois da rotina (29/11/2026). "integral": a rotina resolveu (sem ocorrência, inaplicável por
# lei ou só cálculo determinístico, que a frente confere e aprova sem refazer); "parcial": a frente recebe só os indícios
# listados em `residual`, com o trabalho de cada um; "nao_parametrizado": a regra não cobre a empresa (investigação
# inteira fica com a IA, sem ser resultado negativo); "sem_fonte": falta o dado.
TRABALHO_RESIDUAL = {
    'regra_comprovada': 'aprovar (fato e regra provados pela rotina)',
    'calculo_deterministico': 'conferir e aprovar o valor da rotina, sem refazer o cálculo',
    'indicio': 'confirmar o fato na fonte indicada na contraprova',
    'heuristica': 'conferir por amostra; o sinal sozinho não exclui oportunidade nem confirma risco',
    'interpretacao_controvertida': 'decisão jurídica (tese, prazo ou leitura divergente)',
    'pendencia_documental': 'pedir o documento indicado na contraprova',
}


def resolucao_do_papel(papel):
    e = papel.get('estado')
    if e == 'sem_ocorrencia':
        return 'integral'
    if e == 'inaplicavel':
        return 'integral' if papel.get('inaplicabilidade') == 'legal' else 'nao_parametrizado'
    if e == 'sem_fonte':
        return 'sem_fonte'
    nats = {i.get('natureza') for i in papel.get('indicios') or []}
    return 'integral' if nats and nats <= {'regra_comprovada', 'calculo_deterministico'} else 'parcial'


def natureza_de(ind):
    """Natureza declarada pela rotina ou, sem ela, derivada da categoria (A/B/C/D); sem nenhuma, 'indicio'."""
    n = ind.get('natureza')
    if n:
        if n not in NATUREZAS:
            raise ValueError(f'natureza inválida: {n}')
        return n
    cat = str(ind.get('categoria') or '').strip()[:1].upper()
    return NATUREZA_DA_CATEGORIA.get(cat, 'indicio')


def indicio(id_, tributo, competencias, valor, memoria, contraprova, linhas):
    return {'id': id_, 'tributo': tributo, 'competencias': sorted(set(c for c in competencias if c)),
            'valor_referencia': r2(valor), 'memoria': memoria, 'contraprova': contraprova, 'linhas': int(linhas)}


def _limpar_excel(d):
    import pandas as pd
    d = d.copy()
    for c in d.columns:
        if str(d[c].dtype).startswith('datetime64') and getattr(d[c].dt, 'tz', None) is not None:
            d[c] = d[c].dt.tz_localize(None)
        if d[c].dtype == object:
            d[c] = d[c].map(lambda v: v if not isinstance(v, (list, dict, set)) else json.dumps(v, ensure_ascii=False, default=str))
    return d


def universo_add(papel, linhas, origem):
    """Registra as linhas que a rotina de fato avaliou (para o recibo do checklist contar o universo) e devolve quantas.

    Guarda só o rastreio (`arquivo`, `linha`, `competencia`, quando existirem) e a origem. `gravar` grava tudo em
    `papeis/<rotina>__universo.parquet` e declara em `universo.fontes`: o recibo conta esse parquet e confere com
    `universo.linhas` (evidência de execução, não de conclusão)."""
    import pandas as pd
    n = 0 if linhas is None else len(linhas)
    if n:
        cols = [k for k in ('arquivo', 'linha', 'competencia') if k in getattr(linhas, 'columns', [])]
        d = linhas[cols].copy() if cols else pd.DataFrame(index=range(n))
        d['origem'] = origem
        papel.setdefault('_universo', []).append(d.reset_index(drop=True))
    return int(n)


def _gravar_universo(pasta, papel, cliente, base):
    import pandas as pd
    partes = papel.pop('_universo', None)
    if not partes:
        return
    u = pd.concat(partes, ignore_index=True)
    for col in ('arquivo', 'competencia', 'origem'):
        if col in u.columns:
            u[col] = u[col].astype('string')
    if 'linha' in u.columns:
        u['linha'] = pd.to_numeric(u['linha'], errors='coerce').astype('Int64')
    alvo = papel['universo'].get('linhas')
    if alvo != len(u):
        print(f"[AVISO] {papel['rotina']}: universo registrado ({len(u)}) difere de universo.linhas ({alvo}); "
              'recibo automático indisponível para esta rotina')
        return
    arq = pasta / f"{papel['rotina']}__universo.parquet"
    u.to_parquet(arq, index=False)
    rel = arq.relative_to(cliente).as_posix() if cliente and arq.is_relative_to(cliente) else arq.relative_to(base).as_posix()
    papel['universo']['fontes'] = [{'arquivo': rel, 'localizador': arq.stem, 'linhas': len(u)}]


def gravar(ctx, papel, base_linhas=None, extras=None):
    """Grava papeis/<rotina>.json e, se houver indício e linhas de origem, papeis/AP_<rotina>.xlsx (aba Base)."""
    import pandas as pd
    if papel['estado'] not in ESTADOS:
        raise ValueError(f"estado inválido: {papel['estado']}")
    for ind in papel.get('indicios') or []:
        ind['natureza'] = natureza_de(ind)
    if papel['estado'] == 'inaplicavel':
        if not papel.get('fundamento') and FUNDAMENTO_INAPLICAVEL.get(papel['rotina']):
            papel['fundamento'] = FUNDAMENTO_INAPLICAVEL[papel['rotina']]
        papel['inaplicabilidade'] = 'legal' if papel.get('fundamento') else 'nao_parametrizado'
    for ind in papel.get('indicios') or []:
        ind['trabalho_residual'] = TRABALHO_RESIDUAL[ind['natureza']]
    papel['resolucao'] = resolucao_do_papel(papel)
    papel['residual'] = [{'id': i['id'], 'natureza': i['natureza'], 'trabalho': i['trabalho_residual']}
                         for i in papel.get('indicios') or []
                         if i['natureza'] not in ('regra_comprovada', 'calculo_deterministico')]
    if copia_de_teste(ctx.get('cliente')):
        papel['copia_de_teste'] = True
    pasta = Path(ctx['base']) / 'papeis'
    pasta.mkdir(parents=True, exist_ok=True)
    papel['universo']['competencias'] = sorted(set(c for c in papel['universo']['competencias'] if c))
    _gravar_universo(pasta, papel, ctx.get('cliente'), Path(ctx['base']))
    xlsx = pasta / f"AP_{papel['rotina']}.xlsx"
    if papel['indicios'] and base_linhas is not None and len(base_linhas):
        if not {'arquivo', 'linha'} <= set(base_linhas.columns):
            raise ValueError('aba Base exige colunas arquivo e linha')
        with pd.ExcelWriter(xlsx, engine='openpyxl') as w:
            _limpar_excel(base_linhas).to_excel(w, sheet_name='Base', index=False)
            pd.DataFrame([{k: (', '.join(v) if isinstance(v, list) else v) for k, v in i.items()} for i in papel['indicios']]) \
                .to_excel(w, sheet_name='Indicios', index=False)
            for nome, d in (extras or {}).items():
                if d is not None and len(d):
                    _limpar_excel(d).to_excel(w, sheet_name=nome[:31], index=False)
        cli = ctx.get('cliente')
        papel['papel_xlsx'] = (xlsx.relative_to(cli).as_posix() if cli and xlsx.is_relative_to(cli)
                               else xlsx.relative_to(ctx['base']).as_posix())
    else:
        if xlsx.exists():
            xlsx.unlink()
        papel['papel_xlsx'] = None
    tmp = pasta / f"{papel['rotina']}.json.tmp"
    tmp.write_text(json.dumps(papel, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    os.replace(tmp, pasta / f"{papel['rotina']}.json")
    return papel


def ler_papeis(base, exceto=()):
    out = {}
    for p in sorted((Path(base) / 'papeis').glob('*.json')):
        if p.stem in exceto or p.stem == 'indice':
            continue
        try:
            out[p.stem] = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError) as e:
            print(f'[AVISO] papel ilegível {p.name}: {e}')
    return out


def chaves_checklist():
    p = REFERENCES / 'checklist_pontos.txt'
    if not p.exists():
        return set()
    return {l.split('|')[0] for l in p.read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')}


def ids_familias():
    p = REFERENCES / 'familias_oportunidades.json'
    if not p.exists():
        return set()
    return {f['id'] for f in json.loads(p.read_text(encoding='utf-8')).get('familias', [])}


DOC_FORTE = re.compile(r'\b(?:CT-?E|CTRC|CFE|NFS-?E|NF-?E|NFE|NFS|NF|NOTA(?:\s+FISCAL)?)\b\s*[:.\-/Nº°O]*\s*(\d{1,9})(?!\d)')
DOC_FRACO = re.compile(r'\b(?:DOC(?:UMENTO)?|DUPL(?:ICATA)?|N[º°O])\b\.?\s*[:.\-/]*\s*(\d{1,9})(?!\d)')
NUM_SOLTO = re.compile(r'(?<![\d/.,-])(\d{3,9})(?![\d/.,-])')


def numero_documento(hist):
    """Número do documento citado no histórico: depois de NF/CT-e/CFE...; senão DOC/DUPL/Nº; senão o 1º número solto
    de 3 a 9 dígitos. O casamento com a EFD é quem confirma."""
    t = sem_acento(hist)
    for rx in (DOC_FORTE, DOC_FRACO, NUM_SOLTO):
        m = rx.search(t)
        if m:
            return int(m.group(1))
    return None
