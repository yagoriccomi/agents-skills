# -*- coding: utf-8 -*-
"""Trilhas por linha geradas pela skill (AO02, D-05): destino automático só onde ele é objetivo.

Uso:  python -I -X utf8 trilhas_auto.py "<especificacao.json>" [--gravar-spec] [--achados auto|pacote|recortes|nenhum] [--json]

Lê o recibo físico das consultas com o mesmo `linhas_consultas.varrer` do motor (cache em `<saida>/linhas integrais`,
reaproveitado depois pelo motor) e produz, para cada aba com conteúdo ainda sem trilha declarada:
  1. aba só com cabeçalho (consulta vazia)           → trilha com 0 linhas;
  2. tabela dinâmica cuja origem é Base já trilhada   → nenhuma trilha (o motor confere por `origens_dinamicas`);
  3. aba base de consulta com achado                  → linha do achado → "Achado <id>"; exclusão → "Afastada em <id>";
     linha fora do período (corte de 5 anos)          → "Fora do período analisado"; demais → ponto do checklist;
  4. demais abas                                      → ponto do checklist fechado cujas origens incluem a consulta
     (recibo conferido em `_base/recibos_checklist.json` ou na spec), com o ponto explícito no destino.
Aba sem destino objetivo fica sem trilha e é listada (o gate do motor continua valendo).
Achados: do último pacote quando ele foi gerado com os mesmos recortes e as mesmas fontes; senão os recortes rodam
em pasta temporária (nada é gravado no pacote). Cada trilha é conferida com `conferir_trilhas.reconciliar` antes de sair.

Grava em `_Análise das consultas/_base/trilhas/`: um parquet por aba (colunas linha, triagem), `trilhas_auto.json`
(lista no formato de `spec.arquivos_triagem_por_linha`) e `resumo.json`. Parquet só é regravado se o conteúdo mudou.
Com `--gravar-spec`, a lista entra em `arquivos_triagem_por_linha`. Saída: 0 ok; 1 `[ERRO]`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import time
import warnings
from pathlib import Path
from zipfile import ZipFile

AQUI = Path(__file__).resolve().parent
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))
warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')

from contrato import caminho, hash_base, origens_consulta  # noqa: E402
from linhas_consultas import gravar, hash_arquivo, varrer  # noqa: E402
from recibos_checklist import atualizar_spec, codigos_do_nome, gravar_se_mudou, pastas  # noqa: E402
from verificacao import canonico  # noqa: E402  (resolve uma vez por caminho; UNC custa ida e volta)

LIMITE_TEXTO = 160


# ---------------------------------------------------------------- achados
def achados_do_pacote(saida: Path, spec, raiz):
    """Achados do pacote mais recente gerado com os mesmos recortes, ou None (as fontes são conferidas por sha256
    em `gerar`, o que também vale para pasta copiada ou movida)."""
    pasta = saida / 'diagnosticos'
    if not pasta.is_dir():
        return None
    recortes = caminho(raiz, spec['recortes'])
    for pac in sorted((p for p in pasta.iterdir() if (p / 'achados.json').is_file()), reverse=True):
        try:
            reg = json.loads((pac / 'achados.json').read_text(encoding='utf-8-sig'))
            if not (pac / 'recortes.py').is_file() or hash_base(pac / 'recortes.py') != hash_base(recortes):
                return None
            return reg.get('achados', []), pac.name
        except (OSError, ValueError, KeyError) as erro:
            print(f'[AVISO] pacote {pac.name} ilegível para trilhas ({erro}); recortes rodam de novo')
            return None
    return None


CAMPOS_ACHADO = ('id', 'tipo', 'status', 'consulta', 'linhas_origem')


def chave_achados(spec_path, spec, raiz):
    """Insumos dos achados dos recortes nesta execução: conteúdo dos recortes e da especificação sem os campos que
    recibos e trilhas regravam (os recortes não os leem). As fontes são conferidas pelo sha256 de cada achado."""
    s = {k: v for k, v in spec.items() if k not in ('resultados_checklist', 'arquivos_triagem_por_linha')}
    return hashlib.sha256(json.dumps([hash_base(caminho(raiz, spec['recortes'])), s], sort_keys=True, ensure_ascii=False,
                                     default=str).encode('utf-8')).hexdigest()


def arquivo_achados_execucao():
    import os
    v = os.environ.get('DIAG_VERIFICACAO')
    return Path(v).with_suffix('.achados.json') if v else None


def gravar_achados_execucao(spec_path, spec, raiz, achados):
    """Chamado pela validação (que já executou os recortes): as trilhas da MESMA execução usam estes achados em vez
    de executar os recortes de novo (25/11/2026)."""
    arq = arquivo_achados_execucao()
    if not arq:
        return
    mini = [dict({k: a.get(k) for k in CAMPOS_ACHADO}, fonte={'sha256': (a.get('fonte') or {}).get('sha256')},
                 exclusoes=[{'linhas': list(ex.get('linhas') or []), 'motivo': ex.get('motivo')} for ex in a.get('exclusoes') or []])
            for a in achados]
    gravar(arq, {'chave': chave_achados(spec_path, spec, raiz), 'achados': json.loads(json.dumps(mini, default=str))})


def achados_da_execucao(spec_path, spec, raiz):
    arq = arquivo_achados_execucao()
    if not arq or not arq.is_file():
        return None
    try:
        d = json.loads(arq.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    if d.get('chave') != chave_achados(spec_path, spec, raiz):
        return None
    return d.get('achados') or [], 'recortes desta execução (validação)'


def achados_dos_recortes(spec_path):
    """Roda os recortes do cliente num Contexto com saída temporária (bases do achado descartadas no fim)."""
    from levantamento import Contexto, executar_recortes
    ctx = Contexto(spec_path)
    ctx.verificar_conteudo = True
    with tempfile.TemporaryDirectory(prefix='trilhas-') as tmp:
        ctx.saida = Path(tmp)
        executar_recortes(ctx)
        return [dict(a) for a in ctx.achados], 'recortes'


def por_base(achados, spec):
    """{(sha256 da fonte, aba_base): {'codigo', 'achados': [...]}}."""
    out = {}
    for a in achados:
        cfg = spec['consultas'].get(a['consulta']) or {}
        chave = (a['fonte'].get('sha256'), cfg.get('aba_base'))
        out.setdefault(chave, {'codigo': a['consulta'], 'achados': []})['achados'].append(a)
    return out


# ---------------------------------------------------------------- pontos do checklist
def pontos_fechados(base: Path, spec):
    arq = base / 'recibos_checklist.json'
    recibos = dict(spec.get('resultados_checklist') or {})
    if arq.is_file():
        recibos.update(json.loads(arq.read_text(encoding='utf-8')).get('recibos') or {})
    return recibos


def destinos_declarados(an: Path):
    """Mapa explícito do analista em checklist_conclusoes.json: {"trilhas": {"<nome do arquivo>" ou
    "<nome do arquivo>|<aba>": "PONTO"}}, para planilha sem código de consulta no nome (ex.: exceções por item)."""
    arq = an / 'checklist_conclusoes.json'
    if not arq.is_file():
        return {}
    d = json.loads(arq.read_text(encoding='utf-8-sig'))
    if not isinstance(d, dict):
        return {}
    out = {}
    for k, v in (d.get('trilhas') or {}).items():          # 2.3.0 (112): a chave pode vir com a pasta; casa pelo nome
        nome, sep, aba = str(k).partition('|')
        out[(Path(nome.replace('\\', '/')).name + sep + aba).casefold()] = v
    return out


def _padroes_auxiliares():
    """Planilhas auxiliares que o BAT grava em todo cliente, sem código de consulta no nome (2.2.19, 449): ponto do
    roteiro que as examina, na ordem de preferência (references/trilhas_padrao.json)."""
    import re
    arq = AQUI.parent / 'references' / 'trilhas_padrao.json'
    try:
        d = json.loads(arq.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [(re.compile(p['arquivo_regex'], re.I), list(p.get('pontos') or [])) for p in d.get('padroes') or []]


PADROES_AUXILIARES = _padroes_auxiliares()


def destino_por_ponto(rel_fonte, aba, codigos, recibos, declarados=None):
    """Texto de destino pelos pontos fechados que examinaram a consulta; prefere os que citam este arquivo/aba."""
    citam, origem = [], []
    nome = Path(rel_fonte).name.casefold()
    alvo = (declarados or {}).get(f'{nome}|{aba.casefold()}') or (declarados or {}).get(nome)
    if not alvo:                               # padrão da skill: só quando o analista não declarou e o ponto fechou
        for rx, pontos in PADROES_AUXILIARES:
            if rx.search(Path(rel_fonte).name):
                alvo = next((p for p in pontos if p in recibos), None)
                break
    for k, r in sorted(recibos.items()):
        if k != alvo and not set(codigos) & set(r.get('origens') or []):
            continue
        provas = list(r.get('evidencias') or [])
        if any(p.get('arquivo') == rel_fonte and str(p.get('localizador')) in (aba, '') for p in provas):
            citam.append((k, r))
        else:
            origem.append((k, r))
    escolhidos = citam or origem
    if not escolhidos:
        return None
    nomes = ', '.join(f"{k} ({r.get('estado')})" for k, r in escolhidos[:6])
    if len(escolhidos) > 6:
        nomes += f' e mais {len(escolhidos) - 6}'
    return ('Examinada no checklist: ' + nomes)[:LIMITE_TEXTO]


# ---------------------------------------------------------------- parquet
def gravar_trilha(destino: Path, linhas, triagem, anterior):
    """Grava o parquet só se o conteúdo mudou. Devolve (sha256_trilha, digest)."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    h = hashlib.sha256()
    for n, t in zip(linhas, triagem):
        h.update(f'{n}\t{t}\n'.encode('utf-8'))
    digest = h.hexdigest()
    if (anterior and anterior.get('digest') == digest and destino.is_file()
            and hash_arquivo(destino) == anterior.get('sha256_trilha')):
        return anterior['sha256_trilha'], digest
    tabela = pa.table({'linha': pa.array(linhas, pa.int64()), 'triagem': pa.array(triagem, pa.string())})
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + '.tmp')
    pq.write_table(tabela, tmp, compression='zstd')
    tmp.replace(destino)
    return hash_arquivo(destino), digest


def linhas_da_folha(folha):
    rows = [n for a, b in folha['faixas'] for n in range(a, b + 1)]
    return rows[0], rows[1:]


def abas_dinamicas(fonte: Path, abas):
    """{aba: abas de origem} das tabelas dinâmicas com origem identificável na mesma pasta de trabalho (mesma regra do
    motor: nome que não começa por Base/Planilha e cache com worksheetSource)."""
    from conferir_trilhas import origens_dinamicas
    out = {}
    candidatas = [(a, f) for a, f in abas.items() if f.get('parte') and not a.lower().startswith(('base', 'planilha'))]
    if not candidatas or fonte.suffix.lower() not in ('.xlsx', '.xlsm'):
        return out
    with ZipFile(fonte) as z:
        nomes = set(z.namelist())
        for a, f in candidatas:
            origens = set(origens_dinamicas(z, f['parte'], nomes) or ()) - {a}
            if origens:                        # 2.3.0 (112): origem só na própria aba = aba comum (trilha pelo ponto)
                out[a] = origens
    return out


# ---------------------------------------------------------------- principal
def gerar(spec_path, gravar_spec=False, achados_de='auto'):
    t0 = time.time()
    spec, raiz, saida, an, d, base = pastas(spec_path)
    pasta_t = base / 'trilhas'
    pasta_t.mkdir(parents=True, exist_ok=True)
    arq_lista = pasta_t / 'trilhas_auto.json'
    rel_lista = arq_lista.relative_to(raiz).as_posix()
    cfg = spec.get('descoberta_consultas') or {}
    extras = []
    for c in (spec.get('consultas') or {}).values():
        achados_glob = origens_consulta(raiz, c['arquivo'], saida, sha256=c.get('sha256'))
        if len(achados_glob) == 1:
            extras.append(canonico(achados_glob[0]))
    recibo = varrer(d, saida / 'linhas integrais', extras=extras, subpastas=cfg.get('subpastas', []))
    t_varrer = time.time() - t0
    manuais = list(spec.get('triagens_por_linha') or [])
    for r in spec.get('arquivos_triagem_por_linha') or []:
        if r != rel_lista:
            manuais.extend(json.loads((raiz / r).read_text(encoding='utf-8-sig')))
    cobertas = {(caminho(raiz, t['fonte']), t['aba']) for t in manuais}
    origem_achados, achados = 'nenhum', []
    atuais = {v.get('sha256') for v in recibo['fontes'].values()}
    if achados_de == 'auto':
        # 1º os achados que a validação desta execução acabou de calcular com a especificação atual
        r = achados_da_execucao(spec_path, spec, raiz)
        if r and all((a.get('fonte') or {}).get('sha256') in atuais for a in r[0]):
            achados, origem_achados = r
    if origem_achados == 'nenhum' and achados_de in ('auto', 'pacote'):
        r = achados_do_pacote(saida, spec, raiz)
        if r and not all((a.get('fonte') or {}).get('sha256') in atuais for a in r[0]):
            r = None
        if r:
            achados, origem_achados = r[0], 'pacote ' + r[1]
    if origem_achados == 'nenhum' and achados_de in ('auto', 'recortes'):
        achados, origem_achados = achados_dos_recortes(spec_path)
    bases = por_base(achados, spec)
    recibos = pontos_fechados(base, spec)
    declarados = destinos_declarados(an)
    # Papel de rotina (AP_<rotina>.xlsx): as abas vão ao primeiro ponto fechado que a própria rotina responde
    # (`pontos_checklist` do papel). Antes o analista mapeava cada aba à mão em checklist_conclusoes.json (homologação 24/11).
    for papel in sorted((base / 'papeis').glob('*.json')):
        try:
            pj = json.loads(papel.read_text(encoding='utf-8'))
        except (OSError, ValueError) as erro:
            print(f'[AVISO] papel ilegível para trilha de AP: {papel.name} ({erro})')
            continue
        if not isinstance(pj, dict) or not pj.get('papel_xlsx'):
            continue
        ponto = next((p for p in pj.get('pontos_checklist') or [] if p in recibos), None)
        nome = Path(pj['papel_xlsx']).name.casefold()
        if ponto and nome not in declarados:
            declarados[nome] = ponto
    anteriores = {}
    resumo_ant = pasta_t / 'resumo.json'
    if resumo_ant.is_file():
        try:
            anteriores = json.loads(resumo_ant.read_text(encoding='utf-8')).get('parquets') or {}
        except (OSError, ValueError) as erro:
            print(f'[AVISO] resumo de trilhas ilegível ({erro}); parquets regravados')
    ctx = None
    lista, pendentes, parquets = [], [], {}
    contagem = {'vazia': 0, 'achado': 0, 'ponto': 0, 'dinamica': 0, 'manual': 0, 'sem_destino': 0}
    linhas_total = 0
    from conferir_trilhas import reconciliar
    cache_hash = {}
    for rel_d, reg in sorted(recibo['fontes'].items()):
        if 'sha256' not in reg:
            continue
        fonte = canonico(d / rel_d)
        rel_fonte = fonte.relative_to(canonico(raiz)).as_posix()
        codigos = codigos_do_nome(fonte.name) or [fonte.stem.split('_', 1)[0]]
        feitas, dinamicas = set(), []
        pivos = abas_dinamicas(fonte, reg['abas'])
        for aba, folha in reg['abas'].items():
            if not folha.get('linhas_com_conteudo'):
                continue
            if (fonte, aba) in cobertas:
                contagem['manual'] += 1
                feitas.add(aba)
                continue
            if aba in pivos and folha['linhas_com_conteudo'] > 1:
                dinamicas.append((aba, folha, pivos[aba]))
                continue
            cab, dados = linhas_da_folha(folha)
            tipo, triagem, motivo = None, None, ''
            if not dados:
                tipo, triagem = 'vazia', []
            elif (reg['sha256'], aba) in bases:
                if cab != 1:
                    motivo = f'base com achado e cabeçalho na linha {cab} (motor numera a partir da 1)'
                else:
                    info = bases[(reg['sha256'], aba)]
                    if ctx is None:
                        from levantamento import Contexto
                        ctx = Contexto(spec_path)
                        ctx.verificar_conteudo = True     # mesma chave de cache do motor (conteúdo, não data)
                    no_periodo = set(int(x) for x in ctx.consulta(info['codigo'])['_linha_origem'])
                    mapa = {}
                    for a in info['achados']:
                        for n in a['linhas_origem']:
                            mapa.setdefault(int(n), []).append(f"{a['id']} ({a['tipo']}, {a['status']})")
                    excl = {}
                    for a in info['achados']:
                        for ex in a.get('exclusoes') or []:
                            for n in ex['linhas']:
                                excl.setdefault(int(n), f"Afastada em {a['id']}: {ex['motivo']}"[:LIMITE_TEXTO])
                    ponto = destino_por_ponto(rel_fonte, aba, [info['codigo']] + codigos, recibos, declarados)
                    triagem, sobra = [], 0
                    for n in dados:
                        if n in mapa:
                            triagem.append(('Achado ' if len(mapa[n]) == 1 else 'Achados ') + ', '.join(mapa[n]))
                        elif n in excl:
                            triagem.append(excl[n])
                        elif n not in no_periodo:
                            triagem.append(f'Fora do período analisado ({ctx.corte:%Y-%m} a {ctx.fim})')
                        elif ponto:
                            triagem.append(ponto)
                        else:
                            sobra += 1
                            triagem.append(None)
                    if sobra:
                        triagem, motivo = None, f'{sobra} linha(s) no período sem achado e sem ponto do checklist fechado'
                    else:
                        tipo = 'achado'
            else:
                ponto = destino_por_ponto(rel_fonte, aba, codigos, recibos, declarados)
                if ponto:
                    tipo, triagem = 'ponto', [ponto] * len(dados)
                else:
                    motivo = 'sem ponto do checklist fechado para ' + ', '.join(codigos)
            if triagem is None:
                pendentes.append({'fonte': rel_fonte, 'aba': aba, 'linhas': len(dados), 'motivo': motivo})
                contagem['sem_destino'] += 1
                continue
            nome = hashlib.sha256(f'{rel_fonte}|{aba}'.encode('utf-8')).hexdigest()[:20] + '.parquet'
            arq = pasta_t / nome
            sha_t, digest = gravar_trilha(arq, dados, triagem, anteriores.get(nome))
            t = {'fonte': rel_fonte, 'aba': aba, 'cabecalho': cab, 'arquivo': arq.relative_to(raiz).as_posix(),
                 'coluna_linha': 'linha', 'coluna_destino': 'triagem', 'sha256_fonte': reg['sha256'], 'sha256_trilha': sha_t}
            try:
                reconciliar(t, folha, raiz, cache_hash)
            except Exception as erro:
                pendentes.append({'fonte': rel_fonte, 'aba': aba, 'linhas': len(dados), 'motivo': f'trilha reprovada: {erro}'})
                contagem['sem_destino'] += 1
                continue
            parquets[nome] = {'digest': digest, 'sha256_trilha': sha_t}
            lista.append(t)
            feitas.add(aba)
            contagem[tipo] += 1
            linhas_total += len(dados)
        for aba, folha, origens in dinamicas:
            if origens <= feitas:
                contagem['dinamica'] += 1
            else:
                pendentes.append({'fonte': rel_fonte, 'aba': aba, 'linhas': folha['linhas_com_conteudo'] - 1,
                                  'motivo': 'dinâmica sem Base de origem trilhada'})
                contagem['sem_destino'] += 1
    lista.sort(key=lambda t: (t['fonte'], t['aba']))
    gravar_se_mudou(arq_lista, lista)
    resumo = {'versao': 1, 'achados_de': origem_achados, 'contagem': contagem, 'linhas_destinadas': linhas_total,
              'falhas_leitura': recibo['falhas'], 'pendentes': pendentes, 'parquets': dict(sorted(parquets.items())),
              'segundos': {'varrer': round(t_varrer, 1), 'total': round(time.time() - t0, 1)}}
    gravar(resumo_ant, resumo)
    if gravar_spec:
        atual = list(spec.get('arquivos_triagem_por_linha') or [])
        if rel_lista not in atual:
            atualizar_spec(spec_path, {'arquivos_triagem_por_linha': atual + [rel_lista]})
    return resumo


def texto(r):
    c = r['contagem']
    linhas = [f"Trilhas: {sum(v for k, v in c.items() if k not in ('sem_destino', 'dinamica', 'manual'))} geradas "
              f"({', '.join(f'{k} {v}' for k, v in c.items())}); {r['linhas_destinadas']} linhas; achados: {r['achados_de']}; "
              f"{r['segundos']['total']} s (varredura {r['segundos']['varrer']} s)"]
    if r['falhas_leitura']:
        linhas.append(f"[AVISO] {len(r['falhas_leitura'])} falha(s) de leitura: "
                      + '; '.join(str(f.get('fonte'))[-60:] + ': ' + str(f.get('erro'))[:80] for f in r['falhas_leitura'][:5]))
    for p in r['pendentes'][:25]:
        linhas.append(f"SEM TRILHA · {Path(p['fonte']).name[:60]} › {p['aba']} ({p['linhas']}): {p['motivo'][:110]}")
    if len(r['pendentes']) > 25:
        linhas.append(f"... mais {len(r['pendentes']) - 25} em _base/trilhas/resumo.json")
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
    ap.add_argument('--achados', choices=('auto', 'pacote', 'recortes', 'nenhum'), default='auto')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        r = gerar(a.especificacao, a.gravar_spec, a.achados)
    except Exception as erro:
        print(f'[ERRO] trilhas por linha: {type(erro).__name__}: {erro}', file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps({'contagem': r['contagem'], 'linhas': r['linhas_destinadas'], 'pendentes': len(r['pendentes'])}))
    else:
        print(texto(r))
    return 0


if __name__ == '__main__':
    sys.exit(main())
