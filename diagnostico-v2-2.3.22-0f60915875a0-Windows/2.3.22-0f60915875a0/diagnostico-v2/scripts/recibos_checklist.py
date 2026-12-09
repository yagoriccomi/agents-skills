# -*- coding: utf-8 -*-
"""Recibos do checklist ponto a ponto gerados pela skill (AO01, D-04): recibo só de análise executada.

Uso:  python -I -X utf8 recibos_checklist.py "<especificacao.json>" [--gravar-spec] [--json]

Fontes, nesta ordem de precedência por ponto do roteiro (`references/checklist_pontos.txt` + frentes da spec):
  1. conclusão do analista em `_Análise das consultas/checklist_conclusoes.json` (pontos que exigem julgamento);
  2. papéis das rotinas em `_base/papeis/<rotina>.json` (`pontos_checklist`): só `sem_ocorrencia` fecha sozinho;
     `com_indicio` espera a conclusão do analista; `inaplicavel` exige `fundamento` no papel; `sem_fonte` fica aberto;
  3. inventário das consultas: ponto cujas consultas de origem estão todas presentes e vazias fecha como
     "sem achado" com universo 0 contado nas próprias planilhas vazias.
Ponto sem nenhuma dessas provas fica ABERTO e listado; nenhum recibo é fabricado. Cada recibo é conferido com
`checklist_execucao.verificar_recibo` antes de sair (o mesmo teste do motor).

Grava em `_Análise das consultas/_base/`:
  checklist_memoria.json   memória de execução (sem carimbo de hora: rodar de novo sem mudança não muda o hash)
  recibos_checklist.json   {"recibos": {...}, "abertos": {...}, "contagem": {...}}
  inventario_consultas.json  presente/vazia/ausente por código, com sha256 dos arquivos
  cache_universo.json      cache de sha256 por (arquivo, tamanho, mtime) e de contagem por (arquivo, sha256, aba)
Com `--gravar-spec`, `resultados_checklist` da especificação recebe os recibos (cópia anterior em BAK/).

Evidência nunca aponta para texto livre (`.md`, `contexto.*`), para o pacote gerado nem para a monetização da
Central (104, 105, `monetizacao_tributos.json`), que a Central regrava depois do motor.
Código de saída: 0 ok (abertos são resultado, não erro); 1 erro de execução ou de insumo (`[ERRO]`).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
# Planilha sem estilo padrão é comum nas consultas; o aviso do openpyxl não muda a contagem.
warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

import checklist_execucao as ce  # noqa: E402
from arquivos_producao import fonte as fonte_cliente
from contrato import carregar_spec, salvar_json  # noqa: E402
from linhas_consultas import gravar, hash_arquivo  # noqa: E402
from verificacao import canonico  # noqa: E402  (resolve uma vez por caminho; UNC custa ida e volta)

ESTADOS_RECIBO = ('sem_achado', 'com_achado', 'pendente_documento', 'inaplicavel')
CONTAVEIS = ('.csv', '.parquet', '.xlsx', '.xlsm')
RE_CODIGOS = re.compile(r'^(\d{3})((?:\s*(?:,|e)\s*\d{3})*)\b')


# ---------------------------------------------------------------- caminhos e regras de evidência
def pastas(spec_path):
    spec, raiz, saida = carregar_spec(spec_path)
    # Pasta da análise fixa (mesma de base_dados.py e preparar.py), esteja a especificação nela ou na raiz.
    an = raiz / '2. Diagnóstico' / '_Análise das consultas'
    d = raiz / ((spec.get('descoberta_consultas') or {}).get('pasta') or '2. Diagnóstico')
    return spec, raiz, saida, an, d, an / '_base'


def codigos_do_nome(nome):
    m = RE_CODIGOS.match(nome)
    if not m:
        return []
    return [m[1]] + re.findall(r'\d{3}', m[2] or '')


def proibida(arquivo: Path, raiz: Path, saida: Path):
    """Motivo pelo qual o arquivo não pode ser evidência com hash, ou ''."""
    nome = arquivo.name.casefold()
    if arquivo.suffix.lower() == '.md':
        return 'texto livre não é evidência estável'
    if nome.startswith('contexto.'):
        return 'contexto.md não é evidência'
    if 'monetizacao_tributos' in nome or set(codigos_do_nome(arquivo.name)) & {'104', '105'}:
        return 'papel 104/105 e monetização da Central são regravados depois do motor'
    try:
        if canonico(arquivo).is_relative_to(canonico(saida)):
            return 'pacote gerado pelo motor não é fonte'
    except OSError as erro:
        return f'caminho ilegível ({erro})'
    if not canonico(arquivo).is_relative_to(canonico(raiz)):
        return 'fora da pasta do cliente'
    return ''


def rel(p: Path, raiz: Path):
    return canonico(p).relative_to(canonico(raiz)).as_posix()


# ---------------------------------------------------------------- cache de hash e de contagem
class Cache:
    """Contagem por (arquivo, sha256, aba), persistida em cache_universo.json: só reaproveita contagem de conteúdo
    idêntico. O sha256 vem da leitura integral desta execução (verificacao.py), nunca de tamanho e data."""

    def __init__(self, base: Path, raiz: Path):
        self.arq, self.raiz = base / 'cache_universo.json', raiz
        self.hash, self.contagem, self.mudou = {}, {}, False
        self._nesta_execucao = {}
        if self.arq.is_file():
            try:
                d = json.loads(self.arq.read_text(encoding='utf-8'))
                self.hash, self.contagem = d.get('hash', {}), d.get('contagem', {})
            except (OSError, ValueError) as erro:
                print(f'[AVISO] cache_universo.json ilegível ({erro}); contagens refeitas')
        self.manifesto = {}
        m = base / 'manifesto.json'
        if m.is_file():
            try:
                self.manifesto = json.loads(m.read_text(encoding='utf-8')).get('fontes', {})
            except (OSError, ValueError) as erro:
                print(f'[AVISO] manifesto da base ilegível ({erro}); hashes calculados aqui')

    def sha(self, p: Path):
        r = rel(p, self.raiz)
        if r in self._nesta_execucao:      # já conferido neste processo (os recibos não regravam fontes)
            return self._nesta_execucao[r]
        st = p.stat()
        # 25/11/2026: sem atalho por tamanho e data entre fechamentos (antes: cache_universo.json e manifesto da base).
        # O conteúdo é lido por inteiro uma vez por fechamento e compartilhado entre as etapas (verificacao.py).
        valor = hash_arquivo(p)
        self.hash[r] = {'tamanho': st.st_size, 'mtime_ns': st.st_mtime_ns, 'sha256': valor}
        self.mudou = True
        self._nesta_execucao[r] = valor
        return valor

    def semente(self, provas):
        """Dicionário no formato de checklist_execucao (Path→sha, (Path, aba)→linhas) para as provas dadas."""
        c = {}
        for prova in provas:
            try:
                p = fonte_cliente(self.raiz, prova['arquivo'], sha256=prova.get('sha256'))
            except (OSError, ValueError):
                continue
            if not p.is_file():
                continue
            c[p] = self.sha(p)
            aba = prova['localizador'] if p.suffix.lower() in ('.xlsx', '.xlsm') else ''
            n = self.contagem.get(f"{prova['arquivo']}|{c[p]}|{aba}")
            if n is not None and c[p] == prova.get('sha256'):
                c[(p, aba)] = n
        return c

    def colher(self, c):
        for k, v in c.items():
            if isinstance(k, tuple) and isinstance(v, int):
                p, aba = k
                chave = f'{rel(p, self.raiz)}|{c.get(p) or self.sha(p)}|{aba}'
                if self.contagem.get(chave) != v:
                    self.contagem[chave] = v
                    self.mudou = True

    def contar(self, provas):
        c = self.semente(provas)
        n = ce.contar_universo(provas, self.raiz, c)
        self.colher(c)
        return n

    def salvar(self):
        if self.mudou:
            # 2.3.16: só regrava com conteúdo novo (a data do arquivo entra na chave do cache do testar)
            gravar_se_mudou(self.arq, {'versao': 1, 'hash': self.hash, 'contagem': self.contagem})


def prova(p: Path, raiz, cache: Cache, localizador):
    return {'arquivo': rel(p, raiz), 'sha256': cache.sha(p), 'localizador': str(localizador)}


# ---------------------------------------------------------------- inventário
def inventario(d: Path, raiz: Path, cache: Cache, subpastas=()):
    """{código: {estado: presente|vazia, arquivos: [...]}}; código fora da lista é ausente."""
    from linhas_consultas import fontes
    inv = {}
    for p in sorted(fontes(d, (), subpastas)):
        if not p.is_file() or p.suffix.lower() not in ('.xlsx', '.xlsm'):
            continue
        vazia = p.parent.name.casefold() == 'consultas vazias'
        r = rel(p, raiz)
        abas = (cache.manifesto.get(r) or {}).get('abas')
        if abas is not None and not vazia:
            vazia = all(int(a.get('linhas') or 0) == 0 for a in abas.values())
        for cod in codigos_do_nome(p.name):
            e = inv.setdefault(cod, {'estado': 'vazia', 'arquivos': []})
            e['arquivos'].append({'arquivo': r, 'sha256': cache.sha(p), 'vazia': vazia,
                                  'abas': sorted(abas) if abas is not None else None})
            if not vazia:
                e['estado'] = 'presente'
    return inv


def universo_de_consulta(arq_rel, aba, raiz, base, cache: Cache):
    """Prova contável de uma aba de consulta: o parquet da base (só metadado) quando ele deriva desta versão da
    planilha e o cabeçalho é a primeira linha com conteúdo; senão a própria planilha."""
    p = fonte_cliente(raiz, arq_rel)
    m = cache.manifesto.get(arq_rel) or {}
    a = (m.get('abas') or {}).get(aba) or {}
    if a.get('parquet') and a.get('cabecalho') == 0 and m.get('sha256') == cache.sha(p):
        pq = base / a['parquet']
        if pq.is_file():
            return prova(pq, raiz, cache, aba)
    return prova(p, raiz, cache, aba)


# ---------------------------------------------------------------- papéis das rotinas
def ler_papeis(base: Path):
    pasta = base / 'papeis'
    out = {}
    if not pasta.is_dir():
        return out
    for p in sorted(pasta.glob('*.json')):
        if p.stem == 'indice':
            continue
        try:
            papel = json.loads(p.read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as erro:
            print(f'[AVISO] papel ilegível {p.name}: {erro}')
            continue
        if isinstance(papel, dict) and papel.get('rotina'):
            papel['_arquivo'] = p
            out[papel['rotina']] = papel
    return out


def universo_da_rotina(papel, raiz, base, cache: Cache, saida: Path):
    """Provas contáveis cujo total é igual a universo.linhas, ou (None, motivo).
    Aceita `universo.fontes` declarado pela rotina; senão os parquets SPED dos registros das fontes do papel."""
    u = papel.get('universo') or {}
    alvo = u.get('linhas')
    if type(alvo) is not int:
        return None, 'universo.linhas ausente'
    candidatos = []
    for f in u.get('fontes') or []:
        p = fonte_cliente(raiz, f['arquivo'], base, sha256=f.get('sha256'))
        if p.is_file():
            candidatos.append(prova(p, raiz, cache, f.get('localizador') or p.stem))
    if not candidatos:
        regs = sorted({r for f in papel.get('fontes') or [] for r in (f.get('registros') or [])})
        for reg in regs:
            achados = sorted((base / 'sped').glob(f'*/{reg}.parquet'))
            if len(achados) == 1:
                candidatos.append(prova(achados[0], raiz, cache, reg))
    if not candidatos:
        return None, 'rotina sem universo contável (declarar universo.fontes)'
    for c in candidatos:
        motivo = proibida(fonte_cliente(raiz, c['arquivo']), raiz, saida)
        if motivo:
            return None, f"universo em {c['arquivo']}: {motivo}"
    n = cache.contar(candidatos)
    if n != alvo:
        return None, f'universo da rotina ({alvo}) não reconcilia com as fontes contáveis ({n})'
    return candidatos, ''


# ---------------------------------------------------------------- montagem por ponto
def roteiro(spec, ref):
    controles = ce.roteiro(ref / 'checklist_pontos.txt')
    for frente in spec.get('frentes') or []:
        if (frente.get('origem') or {}).get('tipo') != 'achado' and frente.get('chave') and frente.get('consulta'):
            controles['FRENTE_' + frente['chave']] = ([frente['consulta']], frente.get('titulo') or frente['chave'])
    return controles


def ler_conclusoes(an: Path):
    arq = an / 'checklist_conclusoes.json'
    if not arq.is_file():
        return {}, None
    d = json.loads(arq.read_text(encoding='utf-8-sig'))
    pontos = d.get('pontos') if isinstance(d, dict) else None
    if not isinstance(pontos, dict):
        raise ValueError('checklist_conclusoes.json: esperado {"pontos": {PONTO: {...}}}')
    return pontos, arq


def resolver(arquivo, raiz, an, sha256=None):
    p = fonte_cliente(raiz, arquivo, an, sha256=sha256)
    return p if p.is_file() else None


def da_conclusao(chave, c, raiz, an, saida, base, cache, papeis_ponto):
    """(medido, evidencias) ou (None, motivo)."""
    estado = c.get('estado')
    if estado not in ESTADOS_RECIBO:
        return None, f'conclusão com estado inválido ({estado})'
    if not str(c.get('resultado') or '').strip():
        return None, 'conclusão sem resultado'
    evid, contaveis = [], []
    for f in c.get('fontes') or []:
        p = resolver(f.get('arquivo', ''), raiz, an, f.get('sha256'))
        if p is None or not f.get('localizador'):
            return None, f"fonte inexistente ou sem localizador: {f.get('arquivo')}"
        motivo = proibida(p, raiz, saida)
        if motivo:
            return None, f'{p.name}: {motivo}'
        evid.append(prova(p, raiz, cache, f['localizador']))
        if p.suffix.lower() in CONTAVEIS:
            contaveis.append(evid[-1])
    for papel in papeis_ponto:
        evid.append(prova(papel['_arquivo'], raiz, cache, papel['rotina']))
    if not evid:
        return None, 'conclusão sem fontes'
    medido = {'estado': estado, 'criterio': None, 'resultado': c['resultado'].strip(), 'base': 'conclusao'}
    if estado == 'inaplicavel':
        if not (c.get('fato') and c.get('fundamento')):
            return None, 'inaplicável sem fato e fundamento'
        medido.update(universo=None, avaliadas=None, fato=c['fato'], fundamento=c['fundamento'], fontes_universo=[])
        return (medido, evid), ''
    universo = []
    for f in c.get('universo') or []:
        p = resolver(f.get('arquivo', ''), raiz, an, f.get('sha256'))
        if p is None or not f.get('localizador'):
            return None, f"universo inexistente: {f.get('arquivo')}"
        motivo = proibida(p, raiz, saida)
        if motivo:
            return None, f'{p.name}: {motivo}'
        if p.is_relative_to(raiz / '2. Diagnóstico') and p.suffix.lower() in ('.xlsx', '.xlsm'):
            universo.append(universo_de_consulta(rel(p, raiz), f['localizador'], raiz, base, cache))
        else:
            universo.append(prova(p, raiz, cache, f['localizador']))
    if not universo:
        universo = contaveis
    if not universo and len(papeis_ponto) >= 1:
        partes = [universo_da_rotina(pp, raiz, base, cache, saida) for pp in papeis_ponto]
        if all(x[0] for x in partes):
            universo = [y for x in partes for y in x[0]]
    if not universo:
        return None, 'conclusão sem universo contável (csv, parquet ou aba de planilha)'
    n = cache.contar(universo)
    if n is None:
        return None, 'universo da conclusão ilegível ou repetido'
    medido.update(universo=n, avaliadas=n, fontes_universo=universo)
    if estado == 'pendente_documento':
        if not (c.get('documento') and c.get('trabalho_local_esgotado') is True):
            return None, 'pendente de documento exige documento e trabalho_local_esgotado=true'
        medido.update(documento=c['documento'], trabalho_local_esgotado=True)
    return (medido, evid), ''


def das_rotinas(papeis_ponto, raiz, base, cache, saida):
    estados = Counter(p.get('estado') for p in papeis_ponto)
    nomes = ', '.join(p['rotina'] for p in papeis_ponto)
    if estados.get('com_indicio'):
        return None, f'indício da rotina ({nomes}) aguarda conclusão do analista'
    if estados.get('sem_fonte'):
        return None, f'rotina sem fonte ({nomes})'
    evid = [prova(p['_arquivo'], raiz, cache, p['rotina']) for p in papeis_ponto]
    for p in papeis_ponto:
        if p.get('papel_xlsx'):
            x = resolver(p['papel_xlsx'], raiz, base)
            if x:
                evid.append(prova(x, raiz, cache, 'Base'))
    if set(estados) == {'inaplicavel'}:
        fund = [p.get('fundamento') for p in papeis_ponto]
        nao_par = [p['rotina'] for p in papeis_ponto if p.get('inaplicabilidade') == 'nao_parametrizado']
        if nao_par:
            return None, (f'regra não parametrizada para esta empresa ({", ".join(nao_par)}): não é resultado negativo; '
                          'investigação residual do analista')
        if not all(fund):
            return None, f'rotina inaplicável sem fundamento ({nomes}): conclusão do analista'
        fato = ' | '.join(str(p.get('motivo') or '').strip() for p in papeis_ponto)
        if not fato.strip(' |'):
            return None, f'rotina inaplicável sem motivo ({nomes})'
        return ({'estado': 'inaplicavel', 'universo': None, 'avaliadas': None, 'resultado': 'Inaplicável: ' + fato,
                 'fato': fato, 'fundamento': ' | '.join(fund), 'fontes_universo': [], 'base': 'rotina'}, evid), ''
    if set(estados) != {'sem_ocorrencia'}:
        return None, f'estados das rotinas sem conclusão automática: {dict(estados)}'
    universo = []
    for p in papeis_ponto:
        provas, motivo = universo_da_rotina(p, raiz, base, cache, saida)
        if not provas:
            return None, f"{p['rotina']}: {motivo}"
        universo += provas
    n = cache.contar(universo)
    if n is None:
        return None, f'universo das rotinas repetido ou ilegível ({nomes})'
    resultado = ' | '.join(f"Rotina {p['rotina']}: sem ocorrência em {(p.get('universo') or {}).get('linhas')} linha(s)"
                           f" ({(p.get('universo') or {}).get('descricao') or 'universo da rotina'})"
                           + (f". {p['motivo']}" if p.get('motivo') else '') for p in papeis_ponto)
    return ({'estado': 'sem_achado', 'universo': n, 'avaliadas': n, 'resultado': resultado,
             'fontes_universo': universo, 'base': 'rotina'}, evid), ''


def do_inventario(origens, inv, raiz, base, cache):
    faltam = [c for c in origens if c not in inv]
    if faltam:
        return None, 'consulta ausente: ' + ', '.join(faltam)
    if any(inv[c]['estado'] != 'vazia' for c in origens):
        return None, 'sem rotina executada nem conclusão do analista'
    universo, evid, vistos = [], [], set()
    for c in origens:
        for a in inv[c]['arquivos']:
            if a['arquivo'] in vistos:
                continue
            vistos.add(a['arquivo'])
            p = fonte_cliente(raiz, a['arquivo'], sha256=a.get('sha256'))
            abas = a['abas']
            if abas is None:
                import openpyxl
                w = openpyxl.load_workbook(p, read_only=True)
                try:
                    abas = w.sheetnames
                finally:
                    w.close()
            for aba in abas:
                universo.append(prova(p, raiz, cache, aba))
    evid = [dict(x) for x in universo]
    n = cache.contar(universo)
    if n is None:
        return None, 'consulta vazia sem cabeçalho legível'
    if n != 0:
        return None, f'consulta marcada vazia com {n} linha(s)'
    return ({'estado': 'sem_achado', 'universo': 0, 'avaliadas': 0,
             'resultado': 'Consulta(s) ' + ', '.join(origens) + ' sem linhas no período: nada a examinar.',
             'fontes_universo': universo, 'base': 'inventario'}, evid), ''


def antigo_valido(chave, recibo, raiz, saida, presentes, origens, cache):
    """Recibo manual já existente na spec que ainda passa na conferência e não usa evidência proibida."""
    if not isinstance(recibo, dict):
        return False
    for e in (recibo.get('evidencias') or []) + [recibo.get('memoria') or {}]:
        try:
            p = fonte_cliente(raiz, e.get('arquivo', ''), sha256=e.get('sha256'))
        except (OSError, ValueError):
            return False
        if not p.is_file() or proibida(p, raiz, saida):
            return False
    c = cache.semente(list(recibo.get('evidencias') or []))
    ok = bool(ce.verificar_recibo(chave, recibo, raiz, c, presentes, origens))
    cache.colher(c)
    return ok


def gerar(spec_path, gravar_spec=False, ref=None):
    ref = ref or AQUI.parent / 'references'
    spec, raiz, saida, an, d, base = pastas(spec_path)
    base.mkdir(parents=True, exist_ok=True)
    cache = Cache(base, raiz)
    inv = inventario(d, raiz, cache, (spec.get('descoberta_consultas') or {}).get('subpastas', []))
    gravar_se_mudou(base / 'inventario_consultas.json', {'versao': 1, 'consultas': inv})
    presentes = set(inv) | set(spec.get('consultas') or {})
    controles = roteiro(spec, ref)
    conclusoes, arq_conc = ler_conclusoes(an)
    for k in conclusoes:
        if k not in controles:
            print(f'[AVISO] conclusão para ponto fora do roteiro ignorada: {k}')
    papeis = ler_papeis(base)
    por_ponto = {}
    for papel in papeis.values():
        for k in papel.get('pontos_checklist') or []:
            por_ponto.setdefault(k, []).append(papel)
    medidos, abertos = {}, {}
    for chave, (origens, criterio) in controles.items():
        pp = por_ponto.get(chave, [])
        if chave in conclusoes:
            r, motivo = da_conclusao(chave, conclusoes[chave], raiz, an, saida, base, cache, pp)
        elif pp:
            r, motivo = das_rotinas(pp, raiz, base, cache, saida)
        else:
            r, motivo = do_inventario(origens, inv, raiz, base, cache)
        if not r:
            abertos[chave] = motivo
            continue
        medido, evid = r
        medido.update(criterio=criterio, origens=list(origens))
        medidos[chave] = (medido, evid)
    memoria = {'versao': 1, 'pontos': {k: m for k, (m, _) in sorted(medidos.items())}}
    arq_mem = base / 'checklist_memoria.json'
    gravar_se_mudou(arq_mem, memoria)
    prova_mem = prova(arq_mem, raiz, cache, 'pontos')
    recibos = {}
    for chave, (m, evid) in sorted(medidos.items()):
        rec = {k: m[k] for k in ('estado', 'universo', 'avaliadas', 'criterio', 'resultado', 'origens')}
        rec.update(ponto=chave, evidencias=evid, memoria=prova_mem)
        for k in ('fato', 'fundamento', 'documento', 'trabalho_local_esgotado'):
            if k in m:
                rec[k] = m[k]
        origens = controles[chave][0]
        c = cache.semente(evid + m.get('fontes_universo', []) + [prova_mem])
        if ce.verificar_recibo(chave, rec, raiz, c, set(origens) & presentes, origens):
            recibos[chave] = rec
        else:
            abertos[chave] = 'recibo reprovado na conferência do motor (verificar_recibo)'
        cache.colher(c)
    mantidos, removidos = {}, []
    for chave, antigo in (spec.get('resultados_checklist') or {}).items():
        if chave in recibos:
            continue
        origens = controles.get(chave, ([], ''))[0]
        if chave in controles and antigo_valido(chave, antigo, raiz, saida, set(origens) & presentes, origens, cache):
            mantidos[chave] = antigo
            abertos.pop(chave, None)
        else:
            removidos.append(chave)
    cache.salvar()
    final = dict(sorted({**mantidos, **recibos}.items()))
    contagem = dict(Counter(r['estado'] for r in final.values()))
    contagem['aberto'] = len(abertos)
    saida_json = {'versao': 1, 'recibos': final, 'abertos': dict(sorted(abertos.items())), 'contagem': contagem,
                  'mantidos_da_spec': sorted(mantidos), 'removidos_da_spec': sorted(removidos),
                  'conclusoes': rel(arq_conc, raiz) if arq_conc else None}
    gravar_se_mudou(base / 'recibos_checklist.json', saida_json)
    if gravar_spec and spec.get('resultados_checklist') != final:
        atualizar_spec(spec_path, {'resultados_checklist': final})
        saida_json['spec_atualizada'] = True
    return saida_json


def gravar_se_mudou(arq: Path, dados):
    """Grava só se o conteúdo mudou: hash e mtime estáveis entre execuções idênticas."""
    novo = json.dumps(dados, ensure_ascii=False, indent=1, sort_keys=False)
    if arq.is_file() and arq.read_text(encoding='utf-8') == novo:
        return False
    gravar(arq, dados)
    return True


def atualizar_spec(spec_path, campos):
    """Atualiza chaves da especificação preservando as demais (cópia anterior em BAK/ via contrato.salvar_json)."""
    p = Path(spec_path)
    spec = json.loads(p.read_text(encoding='utf-8-sig'))
    if all(spec.get(k) == v for k, v in campos.items()):
        return False
    spec.update(campos)
    salvar_json(p, spec)
    return True


def resumo(r):
    linhas = ['Recibos: ' + ' · '.join(f'{k} {v}' for k, v in r['contagem'].items())]
    if r['removidos_da_spec']:
        linhas.append(f"[AVISO] {len(r['removidos_da_spec'])} recibo(s) antigo(s) da spec reprovado(s) e retirado(s): "
                      + ', '.join(r['removidos_da_spec'][:20]))
    grupos = {}
    for k, m in r['abertos'].items():
        grupos.setdefault(re.sub(r'\(.*?\)|\d+', '#', m)[:90], []).append(k)
    for motivo, ks in sorted(grupos.items(), key=lambda x: -len(x[1])):
        linhas.append(f'ABERTO {len(ks)} · {motivo}: ' + ', '.join(ks[:40]) + (' …' if len(ks) > 40 else ''))
    return '\n'.join(linhas)


def main(argv=None):
    for nome in ('stdout', 'stderr'):
        try:
            getattr(sys, nome).reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError as erro:
            print(f'[AVISO] saída sem UTF-8 ({erro})', file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('especificacao')
    ap.add_argument('--gravar-spec', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        r = gerar(a.especificacao, a.gravar_spec)
    except Exception as erro:
        print(f'[ERRO] recibos do checklist: {type(erro).__name__}: {erro}', file=sys.stderr)
        return 1
    print(json.dumps({'contagem': r['contagem'], 'abertos': len(r['abertos'])}, ensure_ascii=True) if a.json else resumo(r))
    return 0


if __name__ == '__main__':
    sys.exit(main())
