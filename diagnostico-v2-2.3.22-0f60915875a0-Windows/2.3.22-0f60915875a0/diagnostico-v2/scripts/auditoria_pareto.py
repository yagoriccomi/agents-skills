"""Recibos de auditoria por papel e correção dirigida por apontamento."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from arquivos_producao import fonte
import auditoria as AUD
import controle_execucao as CTRL
import tickets as T

AQUI = Path(__file__).resolve().parent
REFERENCIAS = AQUI.parent / 'references'
RE_RV = re.compile(r'(RV-[A-Z]?\d+)\s*\[(Alto|Médio|Medio|Baixo)\]\s*(.*)', re.I)
ESTADOS_FINAIS = {'resolvido', 'nao_procede', 'pendencia_externa'}


def sha(path):
    if not path.is_file():
        return None
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def arquivos(paths):
    return {str(p): sha(p) for p in sorted(set(paths))}


def regras():
    return arquivos([AQUI / nome for nome in ('auditoria.py', 'auditoria_pareto.py', 'tickets.py')]
                    + [REFERENCIAS / nome for nome in ('despacho.md', 'tickets.md', 'regras-completas.md',
                                                       'principios.md', 'revisao-independente.md')])


def planilha_do_pacote(tr):
    import encerramento
    return encerramento.pacote_mais_recente(tr.an)


def conclusoes(tr, pacote):
    return (T._ler_json(pacote / 'checklist_execucao.json', {}) or {}) if pacote else {}


def _dominio_ponto(ponto):
    tema = ' '.join(str(ponto.get(k, '')) for k in ('ponto', 'criterio', 'consultas')).upper()
    if re.search(r'PIS|COFINS|CST_?0?6', tema):
        return 'PISCOFINS'
    if re.search(r'ICMS|\bIPI\b|CIAP|DIFAL', tema):
        return 'ICMSIPI'
    if re.search(r'IRPJ|CSLL|DCTF|PER/DCOMP|SIMPLES|PREVID|ISS|ECF|ECD', tema):
        return 'FEDERAIS'
    return None                        # ponto misto ou desconhecido: disponível para todos os eixos


def _pontos_dominio(check, dom):
    return [p for p in check.get('pontos', []) if _dominio_ponto(p) in {dom, None}]


def preparar_eixo(tr, papel, materiais):
    pasta = tr.saida('92')
    pacote = planilha_do_pacote(tr)
    check = conclusoes(tr, pacote)
    dom = papel.partition('-')[2]
    chave = dom or papel.split(':', 1)[1]
    deps = [tr.raiz / 'decisoes.md', tr.an / '_base' / 'preparacao.json']
    deps += sorted((tr.raiz.parent.parent / 'docs' / 'adr').glob('*.md'))
    # Regras e Plano cobrem a carteira completa. Assertividade reusa só o domínio que foi auditado.
    pontos = _pontos_dominio(check, dom) if dom else check.get('pontos', [])
    alvo = [a for a in materiais if not dom or AUD.dominio(a) == dom]
    if not dom:
        deps += [tr.raiz / 'plano.md']
    insumos = {'dependencias': arquivos(deps), 'regras': regras(), 'achados': CTRL.resumo_hash(alvo),
               'cobertura': CTRL.resumo_hash(pontos), 'pacote_disponivel': pacote is not None}
    negativos = [p for p in pontos if p.get('estado') in {'Executada sem achado', 'Inaplicável com comprovação'}]
    # Amostra estável para cada eixo. As premissas críticas permanecem disponíveis nos pontos de atenção.
    amostra = sorted(negativos, key=lambda p: CTRL.resumo_hash([tr.cli.name, chave, p.get('ponto')]))[:6]
    recorte = {'eixo': chave, 'pacote': str(pacote or ''),
               'triagem_deterministica': {'pontos_no_eixo': len(pontos), 'checklist_completo': check.get('completo'),
                                          'sem_evidencia': [p['ponto'] for p in pontos if not p.get('evidencia')],
                                          'abertos': [p['ponto'] for p in pontos if p.get('estado') in
                                                      {'Sem cobertura', 'Pendente de análise'}]},
               'materiais': [{k: a[k] for k in ('id', 'titulo', 'tipo', 'valor', 'status', 'fontes', 'referencia')
                              if k in a} for a in alvo], 'amostra_negativos': amostra,
               'pontos_de_atencao': [p for p in pontos if p.get('estado') not in
                                     {'Executada sem achado', 'Inaplicável com comprovação'}]}
    return pasta / f'escopo-p0-{chave}.json', recorte, insumos


def saida_eixo(tr, papel):
    chave = papel.split(':', 1)[1]
    p = tr.saida('92')
    if chave.startswith('Assertividade-'):
        d = chave.partition('-')[2]
        return [p / f'auditoria_{d}.json', p / f'acesso_{d}.json']
    return [p / f'{chave}.md', p / f'fontes-p0-{chave}.json']


def recibo_eixo(tr, papel):
    return tr.saida('92') / f'recibo-p0-{papel.split(":", 1)[1]}.json'


def mesmos_arquivos(cli, anteriores, atuais):
    """Compara apenas nomes canônicos e hashes, sem atualizar os recibos originais."""
    if not isinstance(anteriores, dict) or not isinstance(atuais, dict):
        return False
    try:
        def canonicos(mapa):
            return {fonte(cli, p): h for p, h in mapa.items()}
        a, b = canonicos(anteriores), canonicos(atuais)
        return len(a) == len(anteriores) == len(atuais) and a == b
    except (OSError, ValueError):
        return False


def mesma_assinatura(cli, anterior, atual):
    if not isinstance(anterior, dict) or not isinstance(atual, dict):
        return False
    a, b = dict(anterior), dict(atual)
    if not mesmos_arquivos(cli, a.pop('dependencias', {}), b.pop('dependencias', {})):
        return False
    return a == b


def eixo_valido(tr, papel, insumos):
    r = T._ler_json(recibo_eixo(tr, papel), {}) or {}
    if (not isinstance(r, dict) or not r.get('aprovado') or not mesma_assinatura(tr.cli, r.get('insumos'), insumos)
            or not insumos['pacote_disponivel'] or not isinstance(r.get('fontes'), dict)):
        return False
    try:
        if not mesmos_arquivos(tr.cli, r.get('evidencias'), arquivos(saida_eixo(tr, papel))):
            return False
        return all(h and sha(fonte(tr.cli, p)) == h for p, h in r['fontes'].items())
    except (OSError, ValueError):
        return False


def _fontes(cli, nomes):
    resultado = set()
    for nome in nomes:
        if not isinstance(nome, str) or not nome.strip():
            continue
        try:
            p = fonte(cli, nome)
        except (OSError, ValueError):
            continue
        if p.is_relative_to(cli.resolve()) and p.is_file():
            resultado.add(p)
    return resultado


def aprovar_eixo(tr, papel, materiais, agente, insumos):
    paths = saida_eixo(tr, papel)
    if not all(p.is_file() and p.stat().st_size for p in paths):
        return ['saída do eixo ausente']
    dom = papel.partition('-')[2]
    if dom:
        r = T._ler_json(paths[0], {}) or {}
        acessadas = T._ler_json(paths[1], []) or []
        f = AUD.conferir(tr.cli, [a for a in materiais if AUD.dominio(a) == dom], r, set(acessadas))
        if f:
            return f
        nomes = [x.get('fonte') for a in r.get('achados', []) for x in a.get('fatos', [])]
        nomes += [x.get('fonte') for k in ('ausencias', 'omissoes') for x in r.get(k, []) if isinstance(x, dict)]
    else:
        corpo = paths[0].read_text(encoding='utf-8').strip()
        if len(corpo) < 20:
            return ['parecer do eixo incompleto']
        # O eixo narrativo referencia as fontes adicionais num recibo separado, além do pacote.
        nomes = T._ler_json(paths[1], None)
        if not isinstance(nomes, list) or not nomes or any(not isinstance(n, str) for n in nomes):
            return ['eixo narrativo exige fontes-p0 com caminhos das fontes usadas']
    primarias = _fontes(tr.cli, nomes)
    if not dom and len(primarias) != len(set(nomes)):
        return ['eixo narrativo cita fonte inexistente ou fora da pasta do cliente']
    CTRL.gravar(recibo_eixo(tr, papel), {'versao': '1', 'aprovado': True, 'agente': agente,
                                       'insumos': insumos, 'evidencias': arquivos(paths),
                                       'fontes': arquivos(primarias)})
    return []


def arquivar(tr, *paths):
    """Cópias endereçadas pelo conteúdo. Nunca substitui um artefato anterior."""
    for path in paths:
        if path.is_file():
            bruto = path.read_bytes()
            dst = tr.saida('93') / 'historico-rv' / hashlib.sha256(bruto).hexdigest() / path.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                with dst.open('xb') as f:
                    f.write(bruto)
            if dst.read_bytes() != bruto:
                raise ValueError(f'Histórico de revisão divergente: {dst.name}')


def nova_rodada(tr, texto):
    import uuid
    arquivar(tr, tr.raiz / 'revisao.md', *(tr.saida('93') / n for n in
             ('verificacao.json', 'tratamento.json', 'recibos-rv-p0.json', 'bloqueio-aprovacao.json',
              '_instrucoes_vigentes.md', 'resumo.md')))
    T._gravar(tr.raiz / 'revisao.md', f'<!-- rodada-rv: {uuid.uuid4().hex} -->\n' + texto)


def apontamentos(tr, incluir_baixos=False):
    p = tr.raiz / 'revisao.md'
    if not p.is_file():
        return {}
    texto = p.read_text(encoding='utf-8-sig')
    token = re.search(r'^<!-- rodada-rv: ([0-9a-f]{32}) -->$', texto, re.M)
    rodada = token[1] if token else 'legado-' + sha(p)
    pasta = tr.saida('92')
    # A prova do eixo inclui os relatórios, os acessos e as assinaturas das fontes utilizadas.
    fontes = {f.name: sha(f) for pat in ('auditoria_*.json', 'acesso_*.json', 'recibo-p0-*.json',
              'fontes-p0-*.json', 'Plano.md', 'Regras.md', 'Assertividade.md') for f in pasta.glob(pat)}
    declaradas, cache = {}, {}
    for arq in pasta.glob('auditoria_*.json'):
        doc = T._ler_json(arq, {}) or {}
        for item in doc.get('achados') or []:
            if item.get('rv') and item.get('id'):
                fontes_item = [r.get('fonte') for r in item.get('fatos') or [] if isinstance(r, dict)]
                declaradas[item['rv'], item['id']] = (arq.stem.removeprefix('auditoria_'),
                                                       [f for f in fontes_item if isinstance(f, str) and f])
    rvs, eixo = {}, ''
    for linha in texto.splitlines():
        ex = re.match(r'^#{1,3}\s+(Regras|Plano|Assertividade)\b', linha)
        if ex:
            eixo = ex[1]
        m = RE_RV.search(linha)
        if not m or (m[2].lower() == 'baixo' and not incluir_baixos):
            continue
        k = m[1].upper()
        if k in rvs:
            raise ValueError(f'{k} repetido na mesma rodada. Resolver a ambiguidade antes do aceite.')
        descricao = m[3].strip()
        alvo = re.split(r'\s+[—–]\s+', descricao, maxsplit=1)[0]
        dominio, citadas = declaradas.get((k, alvo), (eixo, []))
        provas = {n: h for n, h in fontes.items() if dominio in n or n == eixo + '.md'}
        if citadas:
            for nome in set(citadas) - cache.keys():
                paths = _fontes(tr.cli, [nome])
                cache[nome] = sha(next(iter(paths))) if paths else None
            provas['fontes_do_apontamento'] = {n: cache[n] for n in sorted(set(citadas))}
        rv = dict(id=k, rodada=rodada, eixo=eixo, alvo=alvo, gravidade=m[2], divergencia=descricao,
                  fontes_92=CTRL.resumo_hash(provas))
        rvs[k] = dict(rv, rv_sha=CTRL.resumo_hash(rv))
    return rvs


def _vinculo(rv, hashes):
    return CTRL.resumo_hash([rv['rv_sha'], hashes])


def vigente(tr, rv, r):
    if not isinstance(r, dict) or not rv or r.get('rv_sha') != rv['rv_sha']:
        return False
    hashes = r.get('hashes')
    if not isinstance(hashes, dict) or r.get('vinculo') != _vinculo(rv, hashes):
        return False
    fontes = r.get('fontes') or []
    deps = r.get('dependencias') or []
    if not isinstance(fontes, list) or not isinstance(deps, list) or not all(
            isinstance(n, str) and re.fullmatch(r'\d{2}', n) for n in deps):
        return False
    if not all(isinstance(n, str) and _fontes(tr.cli, [n]) for n in fontes):
        return False
    if r.get('estado') in ESTADOS_FINAIS and not fontes:
        return False
    return mesmos_arquivos(tr.cli, hashes, _dependencias_rv(tr, deps, fontes))


def verificados(tr, itens, escopo=None):
    """O rótulo é só um índice de busca. A identidade completa e as provas decidem o vínculo."""
    out = {}
    for k, rv in (apontamentos(tr) if escopo is None else escopo).items():
        eixo = rv['eixo']
        nomes = [k, f'{eixo} {k}', f'{eixo}:{k}', f'{eixo} · {k}']
        candidatos = [itens[n] for n in nomes if n in itens]
        if len(candidatos) == 1 and vigente(tr, rv, candidatos[0]):
            out[k] = candidatos[0]
    return out


def recibos_rv(tr):
    return T._ler_json(tr.saida('93') / 'recibos-rv-p0.json', {}) or {}


def _dependencias_rv(tr, dependencias, fontes):
    paths = _fontes(tr.cli, fontes)
    for nn in dependencias:
        pasta = tr.saida(nn)
        paths.update(pasta / n for n in ('resumo.md', 'julgamento.json', 'checklist.json', 'recortes.py', 'tratamento.json'))
    return arquivos(paths | {tr.raiz / 'decisoes.md'})


def assinatura_correcoes(tr, p):
    correcoes = T._ler_json(p, {}) or {}
    itens = [c for c in correcoes.values() if isinstance(c, dict)] if isinstance(correcoes, dict) else []
    deps = {n for r in itens for n in (r.get('dependencias') or []) if isinstance(n, str) and re.fullmatch(r'\d{2}', n)}
    fontes = [n for r in itens for n in (r.get('fontes') or []) if isinstance(n, str)]
    return {'arquivo': str(p), 'sha256': sha(p), 'alvo': CTRL.resumo_hash(pendentes_rv(tr)),
            'dependencias': _dependencias_rv(tr, deps, fontes)}


def pendentes_rv(tr):
    recs = recibos_rv(tr)
    pend = {}
    for k, rv in apontamentos(tr).items():
        r = recs.get(k) or {}
        anterior = r
        if not vigente(tr, rv, r):
            r = {}
        if r.get('estado') not in ESTADOS_FINAIS | {'divergencia'}:
            # O desafio muda quando uma prova é invalidada, mesmo com texto e rodada iguais.
            desafio = CTRL.resumo_hash([rv['rv_sha'], anterior.get('vinculo'), anterior.get('tentativas')])
            pend[k] = {**rv, 'anterior': r, 'escopo_sha': desafio}
    return pend


def gravar_verificacao(tr, alvo, agente, correcoes=None, verificacao=None):
    p = tr.saida('93')
    d = T._ler_json(verificacao or p / 'verificacao-parcial-p0.json', {}) or {}
    cs = T._ler_json(correcoes or p / 'correcoes-p0.json', {}) or {}
    d = d if isinstance(d, dict) else {}
    cs = cs if isinstance(cs, dict) else {}
    recs = recibos_rv(tr)
    escopo = apontamentos(tr)
    if not alvo or alvo != pendentes_rv(tr):
        raise ValueError('A rodada ou a origem da revisão mudou durante a verificação.')
    for k, rv in alvo.items():
        c = cs.get(k) if isinstance(cs.get(k), dict) else {}
        v = d.get(k) if isinstance(d.get(k), dict) else {}
        anterior = recs.get(k) or {}
        rv_sha = rv['rv_sha']
        if any(item.get('escopo_sha') != rv['escopo_sha'] for item in ([c, v] if c else [v])):
            raise ValueError(f'{k}: resposta sem identidade da revisão vigente')
        tentativas = (anterior.get('tentativas', 0) if vigente(tr, rv, anterior) else 0) + 1
        deps = c.get('dependencias') or []
        fontes = [n for item in (c.get('fontes'), v.get('fontes')) if isinstance(item, list) for n in item]
        estado = v.get('estado')
        fonte_resolvida = bool(fontes) and all(_fontes(tr.cli, [n]) for n in fontes)
        if fontes and not fonte_resolvida:
            raise ValueError(f'{k}: fonte de revisão ausente ou fora do acervo')
        valido = (estado in ESTADOS_FINAIS and v.get('evidencia') and c.get('causa') and 'valor' in c
                  and c.get('correcao') and fonte_resolvida and isinstance(deps, list)
                  and all(isinstance(n, str) and re.fullmatch(r'(0[4-7]|[1-7][0-9]|8[01])', n) for n in deps)
                  and (estado != 'pendencia_externa' or v.get('falta')))
        if not valido:
            estado = ('corrigir' if tentativas == 1 and estado == 'reaberto' and v.get('material_corrigivel') is True
                      and v.get('falta') and v.get('evidencia') else 'divergencia')
        deps = deps if isinstance(deps, list) and all(isinstance(n, str) and n.isdecimal() for n in deps) else []
        fontes = fontes if isinstance(fontes, list) else []
        hashes = _dependencias_rv(tr, deps, fontes)
        recs[k] = {**escopo[k], 'vinculo': _vinculo(rv, hashes),
                   'tentativas': tentativas, 'valor': c.get('valor'), 'causa': c.get('causa'),
                   'correcao': c.get('correcao'), 'dependencias': deps, 'fontes': fontes,
                   'hashes': hashes, 'estado': estado, 'verificador': agente,
                   'evidencia': v.get('evidencia') or 'Evidência de resolução insuficiente no recibo do ciclo.',
                   'falta': v.get('falta') or ('Validação material pendente.' if estado == 'divergencia' else '')}
    arquivar(tr, p / 'recibos-rv-p0.json', p / 'verificacao.json', p / 'bloqueio-aprovacao.json')
    ativos = verificados(tr, recs, escopo)
    if not set(alvo) <= ativos.keys():
        raise ValueError('Não foi possível comprovar o vínculo dos recibos desta rodada.')
    CTRL.gravar(p / 'recibos-rv-p0.json', recs)
    CTRL.gravar(p / 'verificacao.json', {'verificador': agente, 'itens': ativos})
    bloqueios = [v for v in ativos.values() if v['estado'] == 'divergencia']
    CTRL.gravar(p / 'bloqueio-aprovacao.json', {'bloqueios': bloqueios})
    return bloqueios


def resumir_93(tr):
    recs = verificados(tr, recibos_rv(tr))
    linhas = ['# Correções da revisão independente', '']
    for k, rv in apontamentos(tr).items():
        r = recs[k]
        linhas.append(f'- {k} [{rv["gravidade"]}]: {r["estado"].replace("nao_procede", "não procede:")} — '
                      f'{r.get("evidencia") or r.get("falta")}')
    if len(linhas) == 2:
        linhas.append('Sem divergências de grau alto ou médio.')
    T._gravar(tr.saida('93') / 'resumo.md', '\n'.join(linhas) + '\n')
