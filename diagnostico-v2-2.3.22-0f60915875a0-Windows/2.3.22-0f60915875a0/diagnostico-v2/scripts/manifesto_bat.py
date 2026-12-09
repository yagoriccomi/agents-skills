"""Leitura determinística do manifesto do BAT (`2. Diagnóstico/_controle_fluxo/manifesto_bat.json`, BAT v5, spec v1).

2.3.5 (pedido do Diego, 27/11/2026, e P3 da sessão do BAT): o BAT grava o manifesto no fim de todo [F1]; a skill o lê
só para LER (nunca grava nele, nunca altera o BAT) e o usa nas etapas que já existem:

- ticket 02 (`rodar_f1.py`): decide se precisa de novo F1 — não precisa com condição `apta`/`apta_com_ressalvas` e
  manifesto válido (identidade, versão 1, posterior ao último `fluxo_*.jsonl`); `nao_apta` roda o F1 ([C]ontinuar) e
  mostra os motivos impeditivos; ausente, vencido ou incompatível cai no procedimento de antes (consulta bruta + maior
  etapa do fluxo) e a limitação é registrada;
- ticket 02 (`gravar`): `_base/bat_leitura.json` (a leitura inteira) e o papel `_base/papeis/bat_manifesto.json` no
  formato das rotinas determinísticas: cada pendência tributária vira indício (hipótese de investigação), cada pendência
  documental vira indício com o documento a pedir, cada valor afetado vira indício de contraprova. O plano (06) cobre o
  universo, que já inclui os indícios; o fechamento cobra destino de cada um (validar_especificacao.controles_indicios:
  achado que cite o id, descarte com contraprova ou pendência externa) — nada novo, o mesmo canal das rotinas;
- ticket 01 (`resumo`): as ressalvas entram em decisoes.md, que vai no prompt de todo worker;
- aceite e validação prévia (`controles`): achado aprovado sobre consulta com valor afetado ou comprometida por falha do
  BAT não passa sem a base refeita demonstrada (`apresentacao.ressalva_bat`).

Integridade de linhas não é comprovação tributária: a prova de leitura é `linhas_lidas` = `linhas_esperadas` no
`universo` de cada etapa (o `linhas` do inventário geral soma também abas de análise e não serve para isso); valor de
consulta lida por inteiro continua precisando de prova tributária, e valor afetado não conta como comprovado.

Uso: python manifesto_bat.py "<cliente>" [--gravar]
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

VERSAO_SUPORTADA = 1
MIN_DEMONSTRACAO = 40          # caracteres: a demonstração diz como a base foi refeita sem o efeito, não só "conferido"
VALIDOS = ('SUCESSO', 'SUCESSO_COM_RESSALVAS')
COMPROMETIDA = ('falhou', 'comprometida_pela_dependencia')
FALHAS = ('FALHA_RECUPERAVEL', 'FALHA_IMPEDITIVA')
TOLERANCIA_S = 2


def _diag(cliente) -> Path:
    return Path(cliente) / '2. Diagnóstico'


def caminho(cliente) -> Path:
    return _diag(cliente) / '_controle_fluxo' / 'manifesto_bat.json'


def manifesto(cliente) -> dict:
    try:
        return json.loads(caminho(cliente).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return {}


def _norm(s) -> str:
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', s).strip().casefold()


def _dt(s):
    try:
        return datetime.fromisoformat(str(s)[:19])
    except (TypeError, ValueError):
        return None


def fim_ultimo_fluxo(cliente):
    """(arquivo, maior `fim` registrado) do fluxo_*.jsonl mais recente (o mesmo critério de rodar_f1.ultimo_fluxo)."""
    logs = _diag(cliente) / '_controle_fluxo' / 'logs'
    regs = sorted(logs.glob('fluxo_*.jsonl'), key=lambda p: p.stat().st_mtime) if logs.is_dir() else []
    if not regs:
        return None, None
    fim = None
    for linha in regs[-1].read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        f = _dt(ev.get('fim')) if isinstance(ev, dict) else None
        if f and (fim is None or f > fim):
            fim = f
    return regs[-1].name, fim


def _consultas_trocadas(cliente, m, gerado) -> list:
    """Confere o conteúdo declarado pelo BAT mesmo quando a cópia preservou a data."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from arquivos_producao import consulta_bat
    d = _diag(cliente)
    out = []
    for c in (m.get('consultas') or {}).get('disponiveis') or []:
        nome = str(c.get('arquivo') or '')
        try:
            alvo = consulta_bat(d, nome, c.get('sha256'))
        except (OSError, ValueError) as erro:
            out.append({'codigo': c.get('codigo'), 'arquivo': nome, 'motivo': str(erro)})
            continue
        if alvo is None or not alvo.is_file():
            out.append({'codigo': c.get('codigo'), 'arquivo': nome, 'motivo': 'arquivo ausente'})
            continue
    return out


def _consultas_da_etapa(e) -> list:
    return [str(c.get('codigo')) for c in ((e.get('universo') or {}).get('consultas') or []) if c.get('codigo')]


def ler(cliente) -> dict:
    """Leitura do manifesto: estado, se precisa de F1, o que se reaproveita e o que vira investigação."""
    cli = Path(cliente)
    r = {'arquivo': str(caminho(cli)), 'estado': 'ausente', 'usar': False, 'precisa_f1': None, 'limitacoes': [],
         'motivos_f1': []}
    if not caminho(cli).is_file():
        r['limitacoes'].append('manifesto_bat.json ausente (cliente de antes do BAT v3/v4): preparação pelo procedimento '
                               'anterior (consulta bruta e maior etapa do fluxo), sem reaproveitar os resultados do BAT')
        return r
    m = manifesto(cli)
    if not m:
        r.update(estado='incompativel')
        r['limitacoes'].append('manifesto_bat.json ilegível: preparação pelo procedimento anterior')
        return r
    r['gerado_em'] = m.get('gerado_em')
    bat = m.get('bat') or {}
    r['bat'] = {k: bat.get(k) for k in ('versao', 'hash_conjunto', 'versao_ativa', 'versao_em_uso')}
    # --- compatibilidade: versão do formato e identidade
    probs = []
    if m.get('versao') != VERSAO_SUPORTADA:
        probs.append(f"versão do manifesto {m.get('versao')!r} (a skill lê a {VERSAO_SUPORTADA})")
    emp = m.get('empresa') or {}
    nome_man, nome_cli = _norm(emp.get('nome')), _norm(cli.name)
    proj = lambda s: (re.search(r'-\s*(\d+)\s*$', s) or [None, None])[1]
    ident = {'nome_manifesto': emp.get('nome'), 'pasta_manifesto': emp.get('pasta'), 'cnpj_raiz': emp.get('cnpj_raiz')}
    if nome_man != nome_cli or proj(nome_man) != proj(nome_cli):
        probs.append(f"empresa do manifesto {emp.get('nome')!r} diferente da pasta {cli.name!r}")
    if emp.get('cnpj_raiz'):
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import modelos
            cnpj = re.sub(r'\D', '', str((modelos.identidade(cli) or {}).get('cnpj') or ''))
            if cnpj and cnpj[:8] != re.sub(r'\D', '', str(emp['cnpj_raiz']))[:8]:
                probs.append(f"CNPJ raiz do manifesto {emp['cnpj_raiz']} diferente do CNPJ das fontes {cnpj[:8]}")
            ident['cnpj_fontes'] = cnpj[:8] or None
        except Exception as erro:          # noqa: BLE001
            ident['cnpj_fontes'] = f'não lido ({type(erro).__name__})'
    else:
        ident['observacao'] = ('CNPJ raiz não declarado pelo manifesto (' + str(emp.get('cnpj_raiz_motivo') or 'sem motivo')
                               + '): identidade pelo nome e pelo número do projeto')
    r['identidade'] = ident
    if probs:
        r.update(estado='incompativel')
        r['limitacoes'].append('manifesto do BAT incompatível (' + '; '.join(probs) + '): preparação pelo procedimento '
                               'anterior, sem reaproveitar os resultados do BAT')
        return r
    # --- atualidade: posterior ao último fluxo e consultas iguais às da rodada
    gerado = _dt(m.get('gerado_em'))
    arq, fim = fim_ultimo_fluxo(cli)
    r['fluxo'] = {'registro': arq, 'fim': fim.isoformat() if fim else None}
    if gerado is None or (fim and gerado.timestamp() + TOLERANCIA_S < fim.timestamp()):
        r.update(estado='vencido')
        r['limitacoes'].append(f"manifesto do BAT vencido (gerado em {m.get('gerado_em')}, antes do fim do último fluxo "
                               f"{arq} em {fim}): é de rodada anterior; preparação pelo procedimento anterior")
        return r
    trocadas = _consultas_trocadas(cli, m, gerado)
    r['consultas_trocadas'] = trocadas
    # --- condição do BAT (a regra é do BAT: a skill não recalcula)
    uso = m.get('uso_pela_skill') or {}
    cond = uso.get('condicao')
    r['condicao'] = cond
    r['motivos_bat'] = list(uso.get('motivos') or [])
    r['integridade_geral'] = m.get('integridade_geral')
    etapas = m.get('etapas') or []
    if cond == 'nao_apta':
        r.update(estado='nao_apto', usar=False, precisa_f1=True, motivos_f1=r['motivos_bat'][:10])
        r['limitacoes'].append('manifesto do BAT nao_apta: o F1 roda de novo ([C]ontinuar). Motivos: '
                               + '; '.join(r['motivos_bat'][:5]))
        return r
    if cond not in ('apta', 'apta_com_ressalvas'):
        r.update(estado='incompativel')
        r['limitacoes'].append(f'condição do manifesto {cond!r} desconhecida: preparação pelo procedimento anterior')
        return r
    r.update(estado=cond, usar=True, precisa_f1=False)
    # --- resultados válidos (reaproveitados) e prova de leitura por etapa
    r['etapas_comprovadas'] = [{'numero': e.get('numero'), 'script': e.get('script'), 'resultado': e.get('resultado'),
                                'consultas': [{k: c.get(k) for k in ('codigo', 'linhas_esperadas', 'linhas_lidas', 'metodo')}
                                              for c in ((e.get('universo') or {}).get('consultas') or [])],
                                'reaproveitavel': e.get('resultado') in VALIDOS}
                               for e in etapas if e.get('integridade') == 'comprovada']
    r['etapas_sem_universo'] = [{'numero': e.get('numero'), 'script': e.get('script'), 'resultado': e.get('resultado'),
                                 'observacao': 'integridade não declarada pela etapa'}
                                for e in etapas if e.get('resultado') in VALIDOS and e.get('integridade') == 'nao_comprovada']
    lidas = {}
    for e in r['etapas_comprovadas']:
        for c in e['consultas']:
            if c.get('linhas_lidas') is not None and c.get('linhas_lidas') == c.get('linhas_esperadas'):
                lidas.setdefault(str(c['codigo']), []).append({'etapa': e['numero'], 'linhas_lidas': c['linhas_lidas']})
    r['consultas_lidas_por_inteiro'] = lidas
    # --- falhas técnicas: só as investigações que dependem da etapa comprometida ficam limitadas
    comp = [e for e in etapas if e.get('integridade') in COMPROMETIDA or e.get('resultado') in FALHAS]
    r['falhas'] = list(m.get('falhas') or [])
    r['etapas_comprometidas'] = [{'numero': e.get('numero'), 'script': e.get('script'), 'resultado': e.get('resultado'),
                                  'integridade': e.get('integridade'), 'consultas': _consultas_da_etapa(e),
                                  'depende_de_falha': e.get('depende_de_falha')} for e in comp]
    r['consultas_comprometidas'] = sorted({c for e in r['etapas_comprometidas'] for c in e['consultas']}
                                          | {str(t['codigo']) for t in trocadas if t.get('codigo')})
    for e in r['etapas_comprometidas']:
        r['limitacoes'].append(f"etapa {e['numero']} do BAT ({e['script']}): {e['resultado']}/{e['integridade']}; "
                               f"limitadas só as investigações que usam {', '.join(e['consultas']) or 'o produto dessa etapa'}")
    for t in trocadas:
        r['limitacoes'].append(f"consulta {t['codigo']} ({t['arquivo']}) mudou depois da rodada do BAT ({t['motivo']}): o "
                               'resultado do BAT para ela não é reaproveitado')
    if cond == 'apta_com_ressalvas':
        sem = [str(e['numero']) for e in r['etapas_sem_universo']]
        r['limitacoes'].append('BAT apta_com_ressalvas: resultados reaproveitados sem novo F1; etapas sem universo declarado '
                               f"(integridade não declarada pela etapa, usar com essa marca): {', '.join(sem) or 'nenhuma'}; "
                               'pendências e valores afetados viram os indícios BAT_* do papel bat_manifesto')
    pend = m.get('pendencias') or {}
    r['tributarias'] = list(pend.get('tributarias') or [])
    r['documentais'] = list(pend.get('documentais') or [])
    r['valores_afetados'] = list(m.get('valores_afetados') or [])
    r['inaplicaveis'] = list((m.get('consultas') or {}).get('inaplicaveis') or [])
    r['ausentes'] = list((m.get('consultas') or {}).get('ausentes') or [])
    r['etapas'] = {str(e.get('numero')): e for e in etapas}
    return r


# ------------------------------------------------------------------------------------------- papel (indícios)

def _evidencias(e) -> str:
    nomes = [Path(str(x.get('arquivo') or '')).name for x in (e or {}).get('evidencias') or []][:4]
    return ('; fontes da etapa: ' + ', '.join(nomes)) if nomes else ''


def indicios(leitura) -> list:
    """Pendências tributárias, documentais e valores afetados no formato das rotinas (rotinas/_comum.indicio)."""
    if not leitura.get('usar'):
        return []
    et = leitura.get('etapas') or {}
    out = []
    for p in leitura.get('tributarias') or []:
        e = et.get(str(p.get('etapa'))) or {}
        avisos = [str(i.get('mensagem')) for i in e.get('itens') or [] if i.get('mensagem')][:4]
        out.append({'id': f"BAT_T{int(p.get('etapa') or 0):02d}", 'tipo_bat': 'pendencia_tributaria',
                    'tributo': '', 'competencias': [], 'valor_referencia': None, 'linhas': 0,
                    'memoria': f"BAT etapa {p.get('etapa')} ({e.get('script') or ''}): {p.get('mensagem')}"
                               + (' — ' + ' | '.join(avisos) if avisos else '') + _evidencias(e),
                    'contraprova': 'hipótese de investigação: confira na fonte primária a decisão tributária em aberto e '
                                   'dê destino (achado que cite este id, descarte com contraprova ou pendência externa)'})
    n = {}
    for p in leitura.get('documentais') or []:
        et_n = int(p.get('etapa') or 0)
        n[et_n] = n.get(et_n, 0) + 1
        e = et.get(str(et_n)) or {}
        out.append({'id': f"BAT_D{et_n:02d}{'abcdefghij'[n[et_n] - 1]}", 'tipo_bat': 'pendencia_documental',
                    'tributo': '', 'competencias': [], 'valor_referencia': None, 'linhas': 0,
                    'memoria': f"BAT etapa {et_n} ({e.get('script') or ''}): {p.get('mensagem')}",
                    'contraprova': 'documento a pedir ao cliente (ticket 95) depois de esgotar o que o acervo já tem; '
                                   'registre em indicios_pendentes com documento, o que destrava e as fontes lidas'})
    for v in leitura.get('valores_afetados') or []:
        out.append({'id': f"BAT_A{str(v.get('chave') or '').zfill(3)}", 'tipo_bat': 'valor_afetado',
                    'tributo': '', 'competencias': [], 'valor_referencia': None, 'linhas': 0,
                    'consulta': str(v.get('chave') or ''),
                    'memoria': f"BAT etapa {v.get('etapa')} ({v.get('tipo')}): {v.get('mensagem')}",
                    'contraprova': 'contraprova: valor da consulta não é base comprovada; o achado que use esta consulta '
                                   'cita este id e refaz a base sem o efeito (apresentacao.ressalva_bat) ou fica estimado '
                                   'com o critério declarado'})
    return out


def gravar(cliente) -> dict:
    """Grava `_base/bat_leitura.json` e o papel `_base/papeis/bat_manifesto.json` (só leitura do manifesto)."""
    cli = Path(cliente)
    base = _diag(cli) / '_Análise das consultas' / '_base'
    (base / 'papeis').mkdir(parents=True, exist_ok=True)
    lei = ler(cli)
    ind = indicios(lei)
    sem_etapas = {k: v for k, v in lei.items() if k != 'etapas'}
    (base / 'bat_leitura.json').write_text(json.dumps(sem_etapas, ensure_ascii=False, indent=1, default=str),
                                           encoding='utf-8')
    papel = {'rotina': 'bat_manifesto', 'versao': 1, 'executada_em': datetime.now().isoformat(timespec='seconds'),
             'fontes': [], 'universo': {'descricao': 'manifesto_bat.json do [F1]', 'linhas': 0, 'competencias': []},
             'estado': 'com_indicio' if ind else 'sem_indicio',
             'motivo': f"manifesto do BAT {lei['estado']}" + ('' if lei.get('usar') else ': nada reaproveitado'),
             'pontos_checklist': [], 'familias': [], 'indicios': ind, 'papel_xlsx': None}
    (base / 'papeis' / 'bat_manifesto.json').write_text(json.dumps(papel, ensure_ascii=False, indent=1), encoding='utf-8')
    return lei


# --------------------------------------------------------------------------------- decisões e controles do aceite

def consultas_afetadas(cliente) -> dict:
    """{código da consulta: [mensagens]} dos valores afetados declarados pelo BAT."""
    out = {}
    for v in manifesto(cliente).get('valores_afetados') or []:
        ch = str(v.get('chave') or '').strip()
        if re.fullmatch(r'\d{3}', ch):
            out.setdefault(ch, []).append(str(v.get('mensagem') or v.get('tipo') or ''))
    return out


def resumo(cliente) -> str:
    """Texto para decisoes.md (vai no prompt de todo worker)."""
    lei = ler(cliente)
    if lei['estado'] == 'ausente':
        return ''
    b = lei.get('bat') or {}
    linhas = [f"- **Manifesto do BAT:** {lei['estado']} (BAT {b.get('versao') or '?'}, hash {b.get('hash_conjunto') or '?'}; "
              f"integridade geral {lei.get('integridade_geral') or '?'}). Leitura em `_base/bat_leitura.json`; "
              'indícios BAT_* no papel `_base/papeis/bat_manifesto.json` (cada um precisa de destino, como os das rotinas).']
    linhas += [f'- **Limitação:** {t}' for t in lei['limitacoes']]
    if lei.get('usar'):
        lidas = lei.get('consultas_lidas_por_inteiro') or {}
        if lidas:
            linhas.append('- **Leitura comprovada pelo BAT** (linhas lidas = esperadas, por etapa): '
                          + ', '.join(f'{c} ({max(x["linhas_lidas"] for x in v):,})'.replace(',', '.') for c, v in
                                      sorted(lidas.items()))
                          + '. Isso prova a leitura das linhas, não o valor tributário.')
        for i in lei.get('inaplicaveis') or []:
            linhas.append(f"- **Inaplicável pelo F1:** consulta {i.get('codigo')} — {i.get('motivo')}. Não abra investigação "
                          'por ela; se outra fonte mostrar que a resposta do F1 estava errada, registre isso como achado.')
    for cod, msgs in sorted((consultas_afetadas(cliente) if lei['estado'] != 'incompativel' else {}).items()):
        for t in msgs:
            linhas.append(f'- **Valores afetados na consulta {cod}** (critério do BAT mantido por decisão do Diego): {t} '
                          'Valor que dependa dessa base não é base comprovada: registre como estimada (com o critério e o '
                          'efeito declarados) ou refaça a base sem o efeito e grave a demonstração em '
                          '`apresentacao.ressalva_bat` antes de aprovar.')
    return '\n'.join(linhas)


def controles(achados, cliente) -> list:
    """Erros: achado aprovado sobre consulta com valor afetado ou comprometida por falha do BAT, sem a base refeita."""
    if ler(cliente)['estado'] == 'incompativel':      # manifesto de outra empresa ou formato: nada dele vale aqui
        return []
    afet = consultas_afetadas(cliente)
    comp = {}
    try:
        lei = json.loads((_diag(cliente) / '_Análise das consultas' / '_base' / 'bat_leitura.json').read_text(encoding='utf-8'))
        comp = {c: 'comprometida por falha do BAT' for c in lei.get('consultas_comprometidas') or []}
    except (OSError, ValueError):
        pass
    erros = []
    for a in achados:
        cod = str(a.get('consulta') or '')
        if (a.get('status') or a.get('decisao')) != 'aprovado' or (cod not in afet and cod not in comp):
            continue
        dem = str(((a.get('apresentacao') or {}).get('ressalva_bat')) or '').strip()
        if len(dem) >= MIN_DEMONSTRACAO:
            continue
        if cod in afet:
            erros.append(f"BASE_COM_RESSALVA_BAT: {a.get('id')}: a consulta {cod} tem valores afetados declarados no "
                         f"manifesto do BAT ({afet[cod][0][:160]}). Não aprove como base comprovada: registre como estimada "
                         "ou refaça a base sem o efeito e demonstre em apresentacao.ressalva_bat")
        else:
            erros.append(f"BASE_COM_RESSALVA_BAT: {a.get('id')}: a consulta {cod} foi {comp[cod]} (bat_leitura.json). "
                         "Refaça a base pela fonte primária e demonstre em apresentacao.ressalva_bat, ou deixe estimada")
    return erros


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cli = sys.argv[1]
    lei = gravar(cli) if '--gravar' in sys.argv else ler(cli)
    print(json.dumps({k: v for k, v in lei.items() if k != 'etapas'}, ensure_ascii=False, indent=1, default=str)[:6000])
