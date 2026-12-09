"""Reaplica regras versionadas somente à carteira aberta. Nenhum despacho ou execução do motor."""
from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path
from functools import lru_cache
from zipfile import BadZipFile

import carteira_painel as C
import resumo_pontos as resumo
from conciliacao_evidencias import PROVAS

SKILL = Path(__file__).resolve().parents[1]
ANALISE = '_Análise das consultas'
REGISTRO = SKILL / 'references' / 'melhorias_pf.json'
CAMPO = 'atualizacao_incremental'


def assinatura(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def regras(ensaio=False):
    lista = C.ler_json(REGISTRO)
    if not lista or len({r['id'] for r in lista}) != len(lista):
        raise ValueError('Registro de melhorias ausente ou duplicado')
    for r in lista:
        if (not all(r.get(x) for x in ('id', 'nome', 'revisao', 'anterior', 'atual', 'familias', 'acao', 'criterio', 'componente'))
                or r['estado'] not in ('homologada', 'em_validacao') or not isinstance(r.get('material'), bool)
                or r['id'] not in set(PROVAS) | {'wgm', 'assistente', 'dinamica', 'tese', 'radar', 'tributo', 'classificacao', 'monetizacao'}):
            raise ValueError('Regra incompleta ou sem tratamento incremental: ' + str(r.get('id')))
    return [r for r in lista if r['estado'] == 'homologada' or ensaio]


def material(i):
    ex = i.get('executivo') or {}
    return assinatura([ex.get('situacao'), i.get('natureza') or i.get('classificacao')] + [i.get(k) for k in ('tipo', 'natureza', 'conclusao', 'o_que_aconteceu',
                       'potencial', 'fundamento', 'classificacao_material')] + [[(p.get('id'), p.get('valor'), p.get('classe'),
                       p.get('efeito'), p.get('quitacao')) for p in i.get('parcelas', [])]])


def _origem(path, cart):
    raiz = C.raiz_cliente(path.parent)
    d = raiz / '2. Diagnóstico'
    if not d.is_dir():
        d = path.parent
    v = C.ler_json(C.pasta_tracker(d) / 'versao.json', {}) or {}
    pac = str(cart.get('versao_diagnostico') or '')
    if not re.fullmatch(r'[\w.-]+', pac) or pac in ('.', '..'):
        pac = '_sem_pacote'
    pasta = d / ANALISE / 'Execucoes PF' / 'diagnosticos' / pac
    return d, pasta, v


@lru_cache(maxsize=1024)
def _hash(caminho, tamanho, data):
    return C.sha_arquivo(caminho)


def _checagem(p):
    if not p.is_file():
        return None
    st = p.stat()
    return _hash(str(p), st.st_size, st.st_mtime_ns)


def _arquivo(pac, a, memoria=False):
    rel = ('bases/' + str(a.get('id')) + '_memoria.xlsx') if memoria else a.get('base')
    if not rel:
        return None
    arquivo = (pac / rel).resolve()
    return arquivo if arquivo.is_relative_to(pac.resolve()) else None


def _vigencia(r, i, j, a, pac, cart, mapa, d):
    ignorar = {'revisao_material', 'demonstracao_wgm', 'tese_consolidacao', 'recortes_consolidados'}
    if r['id'] in ('radar', 'tese'):
        ignorar -= {'tese_consolidacao', 'recortes_consolidados'}
    if r['id'] == 'wgm':
        ignorar.remove('demonstracao_wgm')
    if r['id'] not in ('tributo', 'radar', 'tese'):
        ignorar.add('grupo_comercial')
    item = {k: v for k, v in i.items() if k not in ignorar}
    dados = [r, cart.get('versao_diagnostico'), item, _familia(i, j)]
    if r['id'] in ('radar', 'tese') and i.get('tese_consolidacao'):
        dados.append([(k, material(x), x.get('recortes_consolidados')) for k, x in mapa.items()
                      if x.get('tese_consolidacao') == i['tese_consolidacao']])
    if r['id'] in PROVAS or r['id'] in ('dinamica', 'wgm'):
        dados += [a, _conciliacao(j, r['id']), _referencias(i, mapa)]
        for arq in (_arquivo(pac, a), _arquivo(pac, a, True)):
            dados.append(_checagem(arq) if arq else None)
    if r['id'] in ('wgm', 'tributo', 'classificacao') or r['id'] in PROVAS:
        dados.append(_checagem(C.ctrl(d) / 'evidencias_wgm.json'))
    if r['id'] == 'tributo':
        dados.append(j.get('enquadramento_comercial'))
        if not i.get('executivo') and i.get('tipo') == 'Oportunidade':
            dados.append([a.get('tipo'), a.get('status'), a.get('valor'), (a.get('apresentacao') or {}).get('titulo')])
    if r['id'] == 'prejuizo':
        dados.append(_checagem(d / ANALISE / '_base' / 'papeis' / 'AP_prejuizo_fiscal.xlsx'))
        if _apuracao_especifica(r, i, j, a) == 'adicao':
            dados.append(_conciliacao(j, 'outro'))
    if r['id'] in ('dinamica', 'wgm'):
        dados.extend(_checagem(SKILL / f) for f in ('scripts/pivot_memoria.ps1', 'scripts/montar.ps1',
                                                     'scripts/montagem_spec.py', 'sumario/scripts/montar.ps1'))
    if r['id'] == 'wgm' and j.get('confronto_tributario_wgm'):
        revisao = j['confronto_tributario_wgm']
        dados += [revisao, _checagem(SKILL / 'scripts/qualidade_comercial.py')]
        if {'revista_se_adicao_indevida','apuracao_revista'}.intersection(revisao.get('apuracao') or {}):
            import qualidade_comercial as qualidade
            dados.append(_conciliacao(j,'outro'))
            try:
                dados.extend((str(f),_checagem(f)) for f in qualidade._fontes_par(pac,a,j).values())
            except (ValueError, OSError, KeyError, TypeError):
                dados.append(None)
        if 'apuracao_liquida' in (revisao.get('apuracao') or {}):
            try:
                fonte = a['memoria']['origem']['Valor']['fonte']
                dados.append(_checagem(C.fonte_cliente(d.parent, fonte)))
            except (ValueError, OSError, KeyError, TypeError):
                dados.append(None)
    if r['id'] in ('tributo', 'radar', 'tese'):
        dados.append(_checagem(SKILL / 'scripts' / 'estrategia_tributos.py'))
    if r['id'] == 'assistente':
        dados.append(_checagem(SKILL / 'painel' / 'assistente.py'))
    if r['id'] in ('radar', 'tese'):
        dados += [_checagem(SKILL / 'scripts' / 'resumo_pontos.py'), j.get('tese_consolidacao'), j.get('recortes_consolidados')]
    if r['id'] in PROVAS:
        dados += [_checagem(SKILL / 'scripts' / 'conciliacao_evidencias.py'), _checagem(SKILL / 'scripts' / 'memoria.py')]
    return assinatura(dados)


def _memoria(pac, a):
    from memoria import avaliar_pasta, conferir_avaliacao
    arq = _arquivo(pac, a, True)
    if not arq or not arq.is_file():
        return None, 'Sem memória de cálculo no pacote'
    comprovante = ((a.get('memoria') or {}).get('pasta') or {}).get('sha256')
    if not comprovante or _checagem(arq) != comprovante:
        return None, 'Assinatura da memória não confere'
    avaliacao = avaliar_pasta(arq)
    erros = conferir_avaliacao(avaliacao, a.get('valor'))
    return avaliacao.get('valor'), ' · '.join(erros)


def _repercutir(i, a, valor, j):
    """Admite o delta somente se o pacote vigente e a prova por parcela fecharem."""
    if a.get('id') != i['id'] or a.get('tipo') != i['tipo'] or a.get('status') == 'cancelado':
        return 'Conciliar a identidade e o estado do achado'
    atual = resumo.valor(i)
    if valor is None or atual is None:
        return 'Recálculo sem valor comparável'
    parcelas = [p for p in i['parcelas'] if not p.get('etapa_de')]
    prova = j.get('conciliacao') or {}
    if abs(float(valor) - atual) > .005:
        valores = prova.get('valores_por_parcela') or {}
        if len(parcelas) == 1:
            valores = {parcelas[0]['id']: valor}
        if (set(valores) != {p['id'] for p in parcelas} or
                abs(sum(float(v) for v in valores.values()) - float(valor)) > .005):
            return 'Conciliar o valor com as parcelas do cartão'
        if not all(prova.get(c) for c in ('situacao', 'recomendacao')):
            return 'Atualizar também a situação e a recomendação que explicam o novo valor'
        for p in parcelas:
            p['valor'] = float(valores[p['id']])
        i['potencial'] = float(valor)
    for chave, campo in [('situacao', 'o_que_aconteceu'), ('recomendacao', 'caminho')]:
        if prova.get(chave):
            i[campo] = prova[chave]
            i.setdefault('executivo', {})[chave] = prova[chave]
    if prova.get('conclusao'):
        i['conclusao'] = prova['conclusao']
    return ''


def _familia(i, j):
    return i.get('familia') or j.get('familia') or ''


def _apuracao_especifica(r, i, j, a):
    """Identifica a operação pela memória. Família ampla não comprova uso de prejuízo."""
    calc = a.get('calculo') or {}
    titulo = i.get('titulo') or ''
    descricao = calc.get('descricao') or ''
    origem = ((calc.get('memoria') or {}).get('origem') or {}).get(calc.get('valor_coluna')) or {}
    local = origem.get('localizador') or ''
    texto = ' '.join([titulo, descricao, local, i.get('o_que_aconteceu') or '',
                      i.get('tese') or '', i.get('assunto') or '', (a.get('apresentacao') or {}).get('premissa') or ''])
    if (_conciliacao(j, 'prejuizo') or 'prejuizo' in (j.get('conciliacoes') or {})
            or re.search(r['criterio'], texto, re.I) or re.search(r'preju[ií]zo|base\s+negativa', texto, re.I)):
        return ''
    outro = j.get('conciliacao') or {}
    presumido = re.search('lucro presumido', titulo, re.I)
    if presumido and outro.get('tipo') == 'outro' and (outro.get('justificativa') or '').strip():
        return 'presuncao'
    if (not origem.get('fonte') or not i.get('id') or a.get('id') != i.get('id')
            or i.get('tipo') != 'Oportunidade' or a.get('tipo') != i['tipo']
            or a.get('valor') is None or a.get('status') not in ('pendente', 'aprovado')
            or not (a.get('memoria') or {}).get('declarada') or (a.get('memoria') or {}).get('problemas')):
        return ''
    if (presumido and not re.search(r'\bParte B\b', texto, re.I) and re.search(r'presunção', descricao, re.I)
            and all(re.search(rf'\b{reg}\b', local, re.I) for reg in ('P200', 'P400'))):
        return 'presuncao'
    if (re.search(r'\bCSLL\b', titulo, re.I) and re.search(r'\badição\b', descricao, re.I)
            and re.search(r'\bM350\b', local, re.I)):
        return 'adicao'
    return ''


def _aplica(r, i, j, a=None):
    if r['id'] == 'prejuizo' and _apuracao_especifica(r, i, j, a or {}) == 'presuncao':
        return False
    if '*' in r['familias'] or _familia(i, j) in r['familias']:
        return True
    c = j.get('conciliacao') or {}
    if c.get('tipo') == r['id'] or r['id'] in (j.get('conciliacoes') or {}):
        return True
    return bool(re.search(r['criterio'], ' '.join(str(i.get(k) or '') for k in
                         ('titulo', 'tese', 'familia', 'assunto')), re.I))


def _fontes(d, pac, cart):
    pasta = d / ANALISE
    julg = (C.ler_json(pasta / 'julgamento.json', {}) or {}).get('carteira') or {}
    registro = C.ler_json(pac / 'achados.json', {}) or {}
    itens = {a['id']: a for a in registro.get('achados', [])}
    return julg, itens


def _conciliacao(j, chave):
    c = j.get('conciliacao') or {}
    return c if c.get('tipo') == chave else (j.get('conciliacoes') or {}).get(chave, {})


def _prova(r, i, j):
    c = _conciliacao(j, r['id'])
    if c.get('tipo') != r['id']:
        return 'Conferir ' + r['atual'].lower()
    falta = [k for k in PROVAS[r['id']].split() if not isinstance(c.get(k), str) or not c[k].strip()]
    if falta or c.get('pendencia'):
        return str(c.get('pendencia') or 'Falta conciliar ' + ', '.join(falta))
    return ''


def _fiscal(livro, itens, conjunto=()):
    """Reutiliza o papel da rotina. Não usa DARF para inferir lucro nem soma estoques de tributos."""
    import openpyxl
    from rotinas.prejuizo_fiscal import _irpj
    resultado = {}
    if not livro.is_file():
        return resultado
    wb = openpyxl.load_workbook(livro, read_only=True, data_only=True)
    try:
        tabela = wb['Base'].values
        col = next(tabela)
        base = [dict(zip(col, x)) for x in tabela]
    finally:
        wb.close()
    for trib in ('IRPJ', 'CSLL'):
        alvos = {}
        for i in itens:
            if i.get('tributo') == trib or i['id'] in conjunto:
                for p in i['parcelas']:
                    if p.get('competencia') and not p.get('etapa_de'):
                        alvos.setdefault(p['competencia'], []).append((i, p))
        consumido = 0
        for a in sorted(base, key=lambda x: str(x['competencia'])):
            mes = a['competencia']
            if not str(a['tributo']).startswith(trib) or mes not in alvos:
                continue
            if len(alvos[mes]) != 1 or not re.search(r'T0[1-4]$', str(a['periodo'])):
                continue
            i, p = alvos[mes][0]
            if any(a.get(k) is None for k in ('parte_b_inicio', 'parte_b_fim', 'limite_30',
                    'estoque_verificavel_inicio', 'resultado_final_175', 'compensacao')):
                continue
            saldo = max(0, min(a['parte_b_inicio'], a['estoque_verificavel_inicio']) - consumido)
            uso = max(0, min(saldo, a['limite_30']) - a['compensacao'])
            original = max(0, a['resultado_final_175'])
            uso = min(uso, original)
            consumido += uso
            fim = round(max(0, a['parte_b_fim'] - consumido), 2)
            tributo = (lambda x: _irpj(x, 3)) if trib == 'IRPJ' else (lambda x: x * .09)
            resultado.setdefault(i['id'], []).append(dict(competencia=mes, tributo=trib, estoque=round(saldo, 2),
                declarado=a['compensacao'], adicional=round(uso, 2), limite=a['limite_30'],
                original=round(tributo(original), 2), recalculado=round(tributo(original-uso), 2),
                beneficio=round(tributo(original)-tributo(original-uso), 2), saldo=fim,
                efeito_futuro_maximo=round(fim * (.25 if trib == 'IRPJ' else .09), 2)))
    return resultado


def _pago_por_tributo(pac, a, i, periodos, prova):
    """Compare a redução fiscal ao pagamento líquido de cada tributo, por trimestre."""
    import openpyxl
    from decimal import Decimal
    if not periodos or _conferir_base(pac, a) or prova.get('base_sha256') != a.get('base_sha256'):
        return []
    registros = {(p['competencia'], p['tributo']): p for p in periodos}
    esperados = {(p['competencia'], t) for p in i['parcelas'] for t in ('IRPJ', 'CSLL')}
    if len(registros) != len(periodos) or set(registros) != esperados:
        return []
    livro = openpyxl.load_workbook(_arquivo(pac, a), read_only=True, data_only=True)
    valores = {}
    try:
        linhas = livro['Base'].values
        col = next(linhas)
        for linha in linhas:
            x = dict(zip(col, linha))
            chave = (x['competencia'], x['tributo'])
            if chave not in registros or not x['documento'] or not x['codigo']:
                return []
            p = registros.pop(chave)
            devido, reducao, pago, encargos, compensado, valor = (
                Decimal(str(x[k])) for k in ('devido','reducao','pago','acrescimos','compensado','valor'))
            # A apuração arredonda por tributo, a memória por operação.
            if (abs(devido - Decimal(str(p['original']))) > Decimal('.01')
                    or abs(reducao - Decimal(str(p['beneficio']))) > Decimal('.01')
                    or compensado != 0 or pago + encargos - (devido - reducao) != valor):
                return []
            p.update(reducao_fiscal=float(reducao), pago=float(pago), encargos=float(encargos),
                     documento=x['documento'], indebito=float(valor))
            # Estoque declarado e cenário sucessivo não são saldos cumuláveis.
            reserva = Decimal(str(prova.get('uso_anterior', {}).get(chave[1], 0)))
            if reserva < 0 or reserva > Decimal(str(p['saldo'])):
                return []
            p.update(uso_anterior=float(reserva), saldo_apos_reserva=float(Decimal(str(p['saldo'])) - reserva))
            p.pop('efeito_futuro_maximo', None)
            valores[chave[0]] = valores.get(chave[0], 0) + valor
    except (KeyError, TypeError, ArithmeticError, StopIteration):
        return []
    finally:
        livro.close()
    if registros or any(valores.get(p['competencia']) != Decimal(str(p['valor'])) for p in i['parcelas']):
        return []
    return periodos


def _confronto(a, valor):
    """Reconstrói somente o que a memória permite demonstrar, sem transformar saldo em recebimento."""
    from decimal import Decimal
    m = a.get('memoria') or {}
    usados = m.get('aproveitamento') or []
    if (not m.get('declarada') or m.get('problemas') or a.get('deducoes') or not usados
            or (m.get('recuperacao') or {}).get('natureza') != 'credito_escritural'
            or any(x.get('tipo') != 'escriturado' or not x.get('fonte') or not x.get('descricao')
                   or x.get('valor') is None for x in usados)
            or any(m.get(k) is None for k in ('bruto', 'liquido', 'aproveitado')) or valor is None):
        return None
    original = sum(Decimal(str(x['valor'])) for x in usados)
    revisado = Decimal(str(m['bruto']))
    delta = revisado - original
    if (original < 0 or delta < 0 or original != Decimal(str(m['aproveitado']))
            or delta != Decimal(str(m['liquido'])) or delta != Decimal(str(valor))):
        return None
    return dict(escriturado=float(original), calculado=float(revisado), diferenca=float(delta),
                memoria=m['pasta']['sha256'], referencias=[x['descricao'] for x in usados])


def _vinculo_tecnico(pac, i, a, memorias, revisao=None):
    """Vincula a memória individual aceita. Não confere status WGM à apresentação antiga."""
    k = i['id']
    m = a.get('memoria') or {}
    pasta = m.get('pasta') or {}
    ap = (revisao or {}).get('apuracao') or {}
    teto = ap.get('dcomp_registradas_teto_contingente')
    if a.get('valor') is None:
        # Origem sem nominal só permite registrar a restrição. Nunca cria confronto ou aceite.
        reg = pac/'achados.json'
        digest = (C.ler_json(pac/'diagnostico.json') or {}).get('registro_sha256')
        if (a.get('id')!=k or not re.fullmatch(r'[\w.-]+',k) or a.get('tipo')!=i.get('tipo')
                or a.get('status') not in ('aprovado','pendente') or m.get('problemas')
                or resumo.valor(i) is not None or teto is not None or _conferir_base(pac,a)
                or not digest or _checagem(reg)!=digest
                or [x for x in C.ler_json(reg)['achados'] if x.get('id')==k]!=[a]):
            return None, 'Origem sem valor não conciliada com o registro técnico'
        arq = _arquivo(pac,a,True)
        if pasta or arq and arq.exists():
            if not arq or not pasta.get('sha256') or _checagem(arq)!=pasta['sha256']:
                return None, 'Memória documental ausente ou alterada'
            reg,digest = arq,pasta['sha256']
        return dict(pacote=pac.name,origem=k,tipo=a['tipo'],base=a['base'],base_sha256=a['base_sha256'],
                    arquivo=reg.relative_to(pac.resolve()).as_posix(),sha256=digest,
                    valor=None,sem_nominal=True,wgm_validada=False), ''
    if teto is not None and (i.get('tipo') != 'Risco' or ap.get('principal_exigivel_confirmado') is not None
                             or resumo.valor(i) != teto or not i.get('parcelas')
                             or any(p.get('classe') != 'estimada' or p.get('quitacao') != 'compensacao'
                                    for p in i['parcelas'])):
        return None, 'Incompatibilidade de medida entre volume declarado e teto contingente das compensações'
    if (a.get('id') != k or a.get('tipo') != i.get('tipo') or a.get('status') not in ('aprovado', 'pendente')
            or m.get('problemas') or pasta.get('celula_valor') != 'Memoria!C6'
            or not re.fullmatch(r'[\w.-]+', k) or not a.get('base') or not a.get('base_sha256') or not pasta.get('sha256')
            or a.get('valor') is None or a['valor'] != pasta.get('valor_formula')
            or (teto is None and resumo.valor(i) != a['valor'])):
        return None, 'Conciliar identidade, célula e valor da memória com a carteira'
    if k not in memorias:
        memorias[k] = _memoria(pac, a)
    valor, erro = memorias[k]
    if erro or valor != a['valor']:
        return None, erro or 'A diferença recalculada diverge do achado'
    return dict(pacote=pac.name, origem=k, tipo=a['tipo'], base=a['base'], base_sha256=a['base_sha256'],
                arquivo=f'bases/{k}_memoria.xlsx', sha256=pasta['sha256'], celula=pasta['celula_valor'],
                valor=valor, calculo=(a.get('calculo') or {}).get('descricao'), wgm_validada=False), ''


def _preparar_teses(itens, julg):
    for k, i in itens.items():
        j = julg.get(k) or {}
        familia = _familia(i, j)
        chave = j.get('tese_consolidacao') or i.get('tese_consolidacao')
        if familia in ('TESE_ICMS_BASE', 'TESE_PROPRIA_BASE'):
            chave = chave or familia
        if chave:
            i['tese_consolidacao'] = chave
            i['recortes_consolidados'] = j.get('recortes_consolidados') or i.get('recortes_consolidados') or sorted({
                str(x) for p in i['parcelas'] for x in (p.get('linhas_competencias') or [p.get('competencia')]) if x})


def _apresentar(i, regra):
    if regra == 'tributo':
        from estrategia_tributos import grupo_comercial
        grupo = grupo_comercial(i)
        if not grupo:
            return 'Tributo do cartão diverge do executivo. Confirmar o enquadramento.'
        i['grupo_comercial'] = grupo
    if regra == 'classificacao':
        natureza = i.get('natureza')
        atual = i.get('classificacao')
        if natureza not in ('pacificado', 'nao_pacificado') and str(atual).casefold() not in ('pacificado', 'não pacificado'):
            return 'Confirmar a classificação jurídica. A ausência de informação não indica pacificação.'
        if natureza in ('pacificado', 'nao_pacificado'):
            previsto = 'Pacificado' if natureza == 'pacificado' else 'Não pacificado'
            if atual and atual.casefold() != previsto.casefold():
                return 'Classificação divergente da natureza jurídica.'
            i['classificacao'] = previsto
    return ''


def _conferir_base(pac, a):
    rel = a.get('base')
    if not rel or not a.get('base_sha256'):
        return 'Sem base analítica identificada no pacote'
    arq = (pac / rel).resolve()
    if not arq.is_relative_to(pac.resolve()) or not arq.is_file() or C.sha_arquivo(arq) != a['base_sha256']:
        return 'Base analítica ausente ou diferente da aceita'
    return ''


def _referencias(i, mapa):
    ids = {x.get('id') for x in i.get('sobreposicao_rel') or [] if isinstance(x, dict)}
    ids.update(i.get('dependencias') or [])
    return {k: material(mapa[k]) for k in ids if k in mapa}


def publicacao_ativa(profunda=False):
    """A publicação tem identidade própria, independente da versão fixada nos tickets."""
    import versoes
    raiz = SKILL.parent
    info = C.ler_json(raiz / 'publicacao.json', {}) or {}
    destinos = [(Path.home() / pasta / 'skills' / 'diagnostico-v2').resolve()
                for pasta in ('.agents', '.claude')]
    if (not info.get('hash') or any(x != SKILL for x in destinos)
            or info.get('versao') != C.ler_json(SKILL / 'skill_release.json')['versao']
            or raiz.name != f"{info['versao']}-{info['hash'][:12]}"
            or not re.fullmatch('[0-9a-f]{40}', str(info.get('commit', '')))):
        raise ValueError('Abra o Painel Final pela publicação canônica vigente nos dois ambientes.')
    if profunda and (versoes.conferir(raiz) or versoes.hash_manifesto(
            C.ler_json(raiz / 'manifesto.json')) != info['hash']):
        raise ValueError('Publicação divergente do manifesto. Entrega bloqueada.')
    return {k:info[k] for k in ('versao', 'commit', 'hash')}


def categoria(regra):
    return {'apresentação':'A', 'investigação':'C'}.get(regra['acao'], 'B')


def processar(arquivo, decisoes, aplicar=False, *, ensaio=False):
    arq = C.resolver_arquivo(arquivo).resolve()
    if (SKILL.parent / 'publicacao.json').exists():
        publicacao_ativa()
    entrada = C.sha_arquivo(arq)
    cart = C.carregar(arq)
    d, pac, v = _origem(arq, cart)
    anterior = copy.deepcopy(cart.get(CAMPO) or {})
    antes_material = {x['id']: material(x) for x in cart['itens']}
    origem = anterior.get('origem') or (v.get('migracoes') or [{}])[0].get('de') or v.get('versao')
    data = anterior.get('data')
    atual = C.ler_json(SKILL / 'skill_release.json')['versao']
    estado = dict(versao_atual=atual, versao_diagnostico=origem or 'Não identificada',
                  ultima_atualizacao=data, pacote=cart.get('versao_diagnostico'), pendentes=[],
                  aplicadas=[], alterados=[], reaprovacao=[], bloqueios=[], ensaio=ensaio)
    julg, dados = _fontes(d, pac, cart)
    itens = {x['id']: x for x in cart['itens']}
    if len(itens) != len(cart['itens']):
        raise ValueError('IDs ambíguos na carteira')
    decisoes = C.fonte_cliente(C.raiz_cliente(arq.parent), Path(decisoes).absolute())
    dec = C.ler_decisoes(decisoes).get('decisoes', {})
    recibos = {}
    producao = bool(cart.get('pipeline') or cart.get('gerada_automaticamente') or dados
                    or (SKILL.parent / 'publicacao.json').is_file())
    estado['producao'] = producao
    plano = [regra for regra in regras(ensaio) if regra['id'] != 'monetizacao'
             and (regra['id'] != 'wgm' or producao or ensaio)]
    import encerramento
    estado['bloqueios'].extend(encerramento.bloqueios_aprovacao(d.parent))
    indice = C.ctrl(d) / 'evidencias_wgm.json'
    demonstrados = set()
    escopo = {}
    grupos_legados = {}
    pontos, arquivos = {}, set()
    if producao:
        import qualidade_comercial as Q
        dg = C.ler_json(pac / 'diagnostico.json', {}) or {}
        if (not str(dg.get('estado')).startswith('conclu') or dg.get('cobertura') != 'cobertura_completa'
                or encerramento.pacote_final(d / ANALISE) != pac):
            estado['bloqueios'].append('Confirmar a cobertura e a revisão independente do pacote da carteira.')
        try:
            if aplicar and not indice.is_file() and (pac / indice.name).is_file():
                Q.congelar(pac, arq, indice)
            if not indice.is_file():
                estado['bloqueios'].append('Falta o índice das evidências WGM validadas. Vincule a fonte antes de liberar.')
                if aplicar and dados:
                    grupos_legados = Q.grupos_revisados(pac, dados)
            else:
                doc = json.loads(indice.read_text(encoding='utf-8-sig'))
                Q.conferir_carteira(doc, cart, pasta=indice.parent, atualizar=aplicar)
                fonte = (indice.parent / doc['arquivo']).resolve()
                fonte.relative_to(indice.parent.resolve())
                if doc['diagnostico'] != estado['pacote'] or _checagem(fonte) != doc['sha256']:
                    raise ValueError('Pacote ou assinatura da evidência divergente.')
                # Um demonstrativo individual já validado pode ser uma consulta, tese ou risco.
                # Não lhe impor a fórmula específica de um crédito escritural.
                if fonte.parent == indice.parent / 'evidencias' and fonte.stem == doc['sha256']:
                    congelado = indice.with_name('evidencias_wgm-' + Q.assinatura(doc) + '.json')
                    if not congelado.is_file() or _checagem(congelado) != _checagem(indice):
                        raise ValueError('Índice diferente da revisão congelada.')
                    pontos = {k: p for p in doc['pontos'] for k in p['origens']}
                    demonstrados = set(pontos)
                    for k, fontes in doc.get('arquivados', {}).items():
                        if (not fontes or k in pontos or k not in itens or (dec.get(k) or {}).get('estado') != 'descartada'):
                            raise ValueError(f'{k}: revalidar evidência individual antes de reincluir.')
                        for f in fontes:
                            alvo = (indice.parent / f['arquivo']).resolve()
                            if (alvo.parent != indice.parent / 'arquivados' or alvo.stem != f['sha256']
                                    or _checagem(alvo) != f['sha256']):
                                raise ValueError(f'{k}: prova arquivada divergente.')
                        arquivos.add(k)
                    escopo = doc.get('escopo_wgm') or {}
                    if demonstrados | arquivos | set(escopo.get('segregados',{})) != set(itens):
                        raise ValueError('Há cartões sem origem técnica.')
                    if escopo:
                        if not escopo.get('potencial'):
                            if aplicar and not estado['bloqueios']:
                                nova = Q.atualizar_potencial(doc,cart,pac,indice,dec)
                                Q.congelar(pac,arq,indice,materializado=nova)
                                return processar(arq,decisoes,aplicar=True)
                            estado['pendentes'].append(dict(id='wgm',nome='Conciliar potencial comercial',itens=list(itens),
                                                          acao='Atualizar a projeção comercial das memórias',material=True))
                        if escopo.get('potencial') and not estado['bloqueios']:
                            base_pronta = Q.demonstracoes_wgm(fonte, doc, pac, preparar=aplicar and not ensaio)
                            if not base_pronta:
                                estado['pendentes'].append(dict(id='wgm', nome='Padronizar demonstrações persistidas',
                                    itens=sorted(demonstrados), acao='apresentação', material=True))
                        estado['segregados'] = Q.retidos(doc,cart,{'decisoes':dec})
                        estado['condicionados'] = sorted(escopo['condicionados'])
        except (ValueError, KeyError, TypeError, OSError, BadZipFile) as exc:
            estado['bloqueios'].append('Evidência WGM pendente. ' + str(exc))
    pend = estado['pendentes']
    if not origem:
        estado['bloqueios'].append('Falta identificar a versão tributária de origem.')
    if not dados and (cart.get('gerada_automaticamente') or cart.get('pipeline')):
        estado['bloqueios'].append('Pacote de origem indisponível para validar as evidências.')
    pf = None
    memorias = {}
    impedimentos = {}
    # O contrato e a classificação dos cartões precedem a projeção para importação.
    plano.sort(key=lambda r: 2 if r['id'] in ('radar', 'tese', 'wgm', 'dinamica') else int(r['id'] in PROVAS))
    estados = {}
    def digital(regra, item):
        k = item['id']
        marca = _vigencia(regra, item, julg.get(k) or {}, dados.get(k) or {}, pac, cart, itens, d)
        if regra['id'] == 'wgm' and not indice.is_file():
            descarte = (dec.get(k) or {}).get('estado') == 'descartada'
            provas = []
            if descarte:
                achado = dados.get(k) or {}
                for h in (achado.get('base_sha256'), ((achado.get('memoria') or {}).get('pasta') or {}).get('sha256')):
                    if re.fullmatch('[a-f0-9]{64}', str(h)):
                        provas.append(_checagem(indice.parent/'arquivados'/(h+'.xlsx')))
            versao = 'origem-documental-1' if (dados.get(k) or {}).get('valor') is None else 'confronto-assinado-3'
            return assinatura([marca, descarte, provas, versao])
        return marca

    if aplicar and any(r['id'] == 'tese' for r in plano):
        _preparar_teses(itens, julg)
    for r in plano:
        chave = r['id']
        alvos = [x for x in itens.values() if (x['id'] not in arquivos or chave in ('assistente', 'dinamica', 'radar', 'tese'))
                 and _aplica(r, x, julg.get(x['id'], {}), dados.get(x['id']))]
        faltam = []
        feitos = []
        for i in alvos:
            k = i['id']
            j = julg.get(k) or {}
            a = dados.get(k) or {}
            cod = chave + '/' + k
            if escopo and (chave=='wgm' or chave in PROVAS):
                # Não emitir aceite de implementação. O escopo congelado já
                # verificou base e memória inclusive nos pontos sem valor comercial.
                if k in escopo['segregados']:
                    estado.setdefault('restricoes',{})[cod] = escopo['segregados'][k]
                    continue
                if k in escopo['condicionados'] and chave in PROVAS and chave!='prejuizo':
                    restricao = _prova(r,i,j)
                    if restricao:
                        estado.setdefault('restricoes',{})[cod] = restricao
                        continue
            prev = (anterior.get('recibos') or {}).get(cod) or {}
            anterior_grupo = prev.get('evidencia') if chave == 'tributo' else None
            rever_grupo = (aplicar and chave == 'tributo' and not indice.is_file()
                           and (k in grupos_legados or (anterior_grupo or {}).get('legado')))
            if prev.get('assinatura') == digital(r, i) and (ensaio or not prev.get('ensaio')) and not rever_grupo:
                recibos[cod] = prev
                continue
            falha = (anterior.get('impedimentos') or {}).get(cod, {})
            if falha.get('assinatura') == digital(r, i) and not rever_grupo:
                impedimentos[cod] = falha
                estado['bloqueios'].append(falha['motivo'])
                if falha.get('evidencia'):
                    estado.setdefault('memorias', {})[k] = falha['evidencia']
                faltam.append(k)
                continue
            if not aplicar:
                faltam.append(k)
                continue
            antes = copy.deepcopy(i)
            erro = _apresentar(i, chave)
            evidencia = None
            ponto = pontos.get(k)
            if (chave == 'tributo' and not ponto and i['tipo'] == 'Oportunidade'
                    and not i.get('executivo') and _familia(i, j) and a.get('tipo') == i['tipo']
                    and a.get('status') in ('aprovado', 'pendente') and a.get('valor') == resumo.valor(i)
                    and (a.get('apresentacao') or {}).get('titulo') == i.get('titulo')):
                from estrategia_tributos import grupo_legado
                grupo = grupo_legado(i, _familia(i, j))
                if grupo and antes.get('grupo_comercial') in (None, '', 'PIS/COFINS', grupo):
                    i['grupo_comercial'] = grupo
                    evidencia, erro = dict(grupo=grupo, familia=_familia(i, j), origem=k), ''
                elif (_familia(i, j) == 'PAG_DUPLICIDADE' and i.get('tributo') in ('PIS', 'COFINS')
                      and not re.search(r'\b(PIS|COFINS)\b', i.get('titulo') or '', re.I)):
                    erro = 'Conciliar os códigos das guias antes de atribuir o pagamento ao grupo PIS/COFINS.'
            if rever_grupo and not i.get('tributo') and not (i.get('executivo') or {}).get('tributo_origem'):
                grupo = grupos_legados.get(k)
                if (grupo and i['tipo'] == 'Risco' and i.get('grupo_comercial') in (None, '', grupo['grupo'])
                        and a.get('status') in ('pendente', 'aprovado') and a.get('valor') == resumo.valor(i)):
                    i['grupo_comercial'] = grupo['grupo']
                    evidencia, erro = dict(grupo, legado=True), ''
                else:
                    erro = 'Revalidar o grupo de risco com a apresentação conferida.'
            if ponto and chave == 'classificacao' and not (i.get('natureza') or i.get('classificacao')):
                if ponto['jur'] in ('Pacificado', 'Não Pacificado') and ponto.get('law') and ponto['type'] == i['tipo']:
                    evidencia = dict(aba=ponto['aba'], classificacao=ponto['jur'], fundamento=ponto['law'])
                    erro = ''
            elif ponto and chave == 'classificacao' and not erro and i['classificacao'].casefold() != ponto['jur'].casefold():
                erro = 'A classificação da carteira diverge da evidência.'
            if ponto and chave == 'tributo' and (erro or i.get('grupo_comercial') != ponto['tax']):
                confirmacao = j.get('enquadramento_comercial') or {}
                if (confirmacao.get('grupo') == ponto['tax'] and confirmacao.get('fonte') == doc['sha256']
                        and confirmacao.get('motivo') and ponto['tax'] in Q.GRUPOS):
                    i['grupo_comercial'] = ponto['tax']
                    erro, evidencia = '', confirmacao
                else:
                    erro = 'Conciliar o grupo comercial com a evidência.'
            if chave == 'assistente' and not (SKILL / 'painel' / 'assistente.py').is_file():
                erro = 'Assistente contextual ausente'
            if chave in ('dinamica', 'wgm') and k in demonstrados:
                erro = _conferir_base(pac, a) if a.get('base') else ''
            elif chave in ('dinamica', 'wgm') and (cart.get('gerada_automaticamente') or cart.get('pipeline') or dados):
                erro = _conferir_base(pac, a)
                if not erro and a.get('valor') is not None:
                    pasta = (a.get('memoria') or {}).get('pasta') or {}
                    arquivo = _arquivo(pac, a, True)
                    if not arquivo or not pasta.get('sha256') or _checagem(arquivo) != pasta['sha256']:
                        erro = 'Memória analítica ausente ou diferente da conferida'
                if not erro and chave == 'wgm' and a.get('valor') is None:
                    rev = j.get('confronto_tributario_wgm')
                    evidencia,erro = _vinculo_tecnico(pac,i,a,memorias,rev)
                    if not erro:
                        if rev:
                            evidencia['recorte_sha256'] = Q.assinatura(rev)
                        erro = 'Sem nominal demonstrado. Manter fora da entrega financeira.'
                if not erro and chave == 'wgm' and a.get('valor') is not None:
                    if not indice.is_file() or not _confronto(a, a['valor']):
                        evidencia, erro = _vinculo_tecnico(pac, i, a, memorias, j.get('confronto_tributario_wgm'))
                        if not erro:
                            if (dec.get(k) or {}).get('estado') == 'descartada':
                                evidencia['arquivados'] = [Q.arquivar_prova(pac, indice.parent, dict(arquivo=nome, sha256=h))
                                    for nome,h in ((evidencia['arquivo'], evidencia['sha256']),
                                                   (evidencia['base'], evidencia['base_sha256']))]
                                erro = 'Descarte arquivado. Vincular as duas provas ao índice WGM.'
                            else:
                                revisao = j.get('confronto_tributario_wgm')
                                if revisao:
                                    evidencia['recorte_sha256'] = Q.assinatura(revisao)
                                confronto = Q.confronto_assinado(pac, evidencia)
                                if (revisao or {}).get('apuracao',{}).get('dcomp_registradas_teto_contingente') is not None:
                                    if not confronto or not Q.teto_conciliado(i,confronto):
                                        confronto = None
                                        erro = 'Incompatibilidade de medida. Conciliar o teto contingente por competência com as DCOMP.'
                                registrado = (a.get('memoria') or {}).get('confronto')
                                if registrado and registrado != confronto:
                                    raise ValueError('Confronto diferente da investigação em ' + k)
                                if confronto:
                                    evidencia['confronto'] = confronto
                                    erro = ('Revisão material vinculada. Conferir a nova memória e aprovar apenas o ponto alterado.'
                                            if confronto.get('material') else
                                            'Diferença conciliada com a base. Falta o demonstrativo WGM conferido.')
                                else:
                                    erro = erro or 'Memória conciliada. Validar original, revisto e diferença na evidência WGM'
                    else:
                        if k not in memorias:
                            memorias[k] = _memoria(pac, a)
                        valor, erro = memorias[k]
                        confronto = _confronto(a, valor)
                        if not erro and confronto and resumo.valor(i) == valor:
                            i['demonstracao_wgm'] = confronto
                        else:
                            erro = erro or 'Diferença não conciliada com a memória ou com a carteira'
            elif chave == 'wgm':
                erro = 'Vincular demonstração à memória de origem'
            if chave in PROVAS:
                adicao = chave == 'prejuizo' and _apuracao_especifica(r, i, j, a) == 'adicao'
                prova = _conciliacao(j, 'outro' if adicao else chave)
                if adicao:
                    # A adição temporária exige conciliação da conta, não cálculo de estoque de prejuízo.
                    erro = _prova(dict(r, id='outro'), i, j)
                    if erro or not all(isinstance(prova.get(c), str) and prova[c].strip()
                                       for c in ('lacs', 'pagamentos', 'trimestres')):
                        erro = 'Conciliar a adição da CSLL no M350 com a ECD, o pagamento e, se houver registro na Parte B, sua reversão'
                else:
                    erro = _prova(r, i, j)
                if a and a.get('valor') is not None:
                    if k not in memorias:
                        memorias[k] = _memoria(pac, a)
                    valor, problema = memorias[k]
                    if problema:
                        erro = problema
                    elif not erro:
                        erro = _conferir_base(pac, a) or _repercutir(i, a, valor, dict(j, conciliacao=prova))
                elif not erro:
                    if (ponto and not ponto['radar'] and not ponto['totalizar'] and prova.get('documentos_pendentes')
                            and prova.get('fonte_wgm') == doc['sha256'] and resumo.valor(i) is None
                            and a.get('id') == k and a.get('tipo') == i['tipo'] and a.get('status') != 'cancelado'):
                        erro = _conferir_base(pac, a)
                        evidencia = dict(aba=ponto['aba'], condicao=ponto['condicao'], documentos=prova['documentos_pendentes'])
                    else:
                        erro = 'Vincular a nova conclusão ao achado e à memória do pacote'

                if chave == 'prejuizo' and not adicao:
                    if pf is None:
                        conjuntos = {x['id'] for x in alvos if _conciliacao(julg.get(x['id'], {}), chave).get('tributos') == ['IRPJ', 'CSLL']}
                        pf = _fiscal(d / ANALISE / '_base' / 'papeis' / 'AP_prejuizo_fiscal.xlsx', alvos, conjuntos)
                    evidencia = pf.get(k)
                    if k in conjuntos:
                        evidencia = _pago_por_tributo(pac, a, i, evidencia, prova)
                        if not evidencia:
                            erro = 'Conciliar IRPJ, CSLL, DARFs, encargos e Parte B por período'
                    elif not evidencia or len(evidencia) != len(i['parcelas']):
                        erro = 'Falta conciliar períodos e Parte B por tributo'
                    elif abs(sum(x['beneficio'] for x in evidencia) - (resumo.valor(i) or 0)) > .01:
                        erro = 'Revisar o efeito tributário recalculado antes de substituir a memória'
                if not erro and r['acao'] == 'recálculo' and not evidencia:
                    if prova.get('base_sha256') != a.get('base_sha256') or not a.get('base_sha256'):
                        erro = 'Recálculo ainda não vinculado à base conferida'
            if chave in ('radar', 'tese'):
                if chave not in estados:
                    try:
                        estados[chave] = resumo.projecao_radar(cart)
                    except ValueError as exc:
                        estados[chave] = str(exc)
                if isinstance(estados[chave], str):
                    erro = estados[chave]
                if not (i.get('titulo') and i.get('tipo') and i.get('parcelas')):
                    erro = 'Cartão incompleto para o Sumário'
            if erro:
                i.clear()
                i.update(antes)
                faltam.append(k)
                estado['bloqueios'].append(f'{k} · {erro}')
                impedimentos[cod] = dict(assinatura=digital(r, i), motivo=estado['bloqueios'][-1], evidencia=evidencia)
                if evidencia:
                    estado.setdefault('memorias', {})[k] = evidencia
                continue
            if antes != i:
                estado['alterados'].append(dict(id=k, regra=chave,
                    antes=antes.get('grupo_comercial', antes.get('tributo')) if chave == 'tributo' else antes.get(chave) if chave not in PROVAS else resumo.valor(antes),
                    depois=i.get('grupo_comercial') if chave == 'tributo' else i.get(chave) if chave not in PROVAS else resumo.valor(i)))
            recibos[cod] = dict(assinatura=digital(r, i), ensaio=ensaio, evidencia=evidencia)
            feitos.append(k)
        if faltam:
            pend.append(dict(id=chave, nome=r['nome'], itens=faltam, acao=r['acao'], material=r['material']))
        if feitos:
            estado['aplicadas'].append(dict(id=chave, nome=r['nome'], itens=feitos))
    # A seleção se refere às origens. Um ajuste no valor conjunto precisa de
    # aprovação apenas no cartão responsável, sem reescrever a memória original.
    revisoes = {}
    for p in {p['id']: p for p in pontos.values()}.values():
        origens = p['origens']
        valores = [resumo.valor(itens[k]) for k in origens]
        soma = sum(C.D(x) for x in valores if x is not None) if any(x is not None for x in valores) else None
        esperado = C.D(p['v']) if p['v'] is not None else None
        if soma == esperado:
            continue
        rev = (escopo.get('revisoes') or {}).get(p['id'])
        if rev and len(origens)==1 and rev['anterior']==float(soma) and rev['revisto']==p['v']:
            revisoes[p['id']] = assinatura([material(itens[p['id']]),rev,escopo['fontes'][p['id']]])
            continue
        responsaveis = [k for k in origens if (julg.get(k) or {}).get('ajuste_comercial')]
        if len(origens) == 1:
            responsaveis = list(origens)
        if len(responsaveis) != 1:
            estado['bloqueios'].append(p['id'] + ' · Identificar a origem da diferença na consolidação.')
            continue
        k = responsaveis[0]
        ajuste = (julg.get(k) or {}).get('ajuste_comercial') or {}
        if (ajuste.get('fonte') != doc['sha256'] or not ajuste.get('motivo')
                or not {'anterior', 'revisto'} <= ajuste.keys()
                or ajuste['anterior'] != (float(soma) if soma is not None else None)
                or ajuste['revisto'] != p['v']):
            estado['bloqueios'].append(k + ' · Conciliar a diferença entre a carteira e o valor WGM.')
            continue
        revisoes[k] = assinatura([material(itens[k]), p['origens'], p['condicao'], p['totalizar'], ajuste])
    for k, i in itens.items():
        if k in revisoes:
            if aplicar:
                i['revisao_material'] = revisoes[k]
            elif i.get('revisao_material') != revisoes[k]:
                estado['bloqueios'].append(k + ' · Aplicar a revisão de valor comercial.')
        antigo = (anterior.get('materiais') or {}).get(k) or antes_material[k]
        if k not in revisoes and antigo and antigo != material(i):
            if aplicar:
                i['revisao_material'] = material(i)
            else:
                estado['bloqueios'].append(f'{k} · Valor ou conclusão alterados desde a última revisão.')
        if _requer_reaprovacao(i, dec.get(k), escopo):
            estado['reaprovacao'].append(k)
    if aplicar and anterior.get('ensaio') and not ensaio:
        raise ValueError('Cópia de homologação não pode ser convertida em produção.')
    if aplicar:
        # Uma alteração ao final da passagem invalida assinaturas anteriores do mesmo cartão.
        for r in plano:
            chave = r['id']
            for k, i in itens.items():
                cod = chave + '/' + k
                if cod not in recibos:
                    continue
                if chave in PROVAS:
                    # Uma dependência foi modificada após a conferência. Não lhe conceder aceite retroativo.
                    if recibos[cod]['assinatura'] != digital(r, i):
                        del recibos[cod]
                        estado['bloqueios'].append(f'{k} · Dependência alterada. Recalcular só este ponto.')
                        pend.append(dict(id=chave, nome=r['nome'], itens=[k], acao=r['acao'], material=True))
                else:
                    recibos[cod]['assinatura'] = digital(r, i)
        erros = C.validar(cart)[0]
        if erros:
            raise ValueError('Carteira inconsistente. Original preservado. ' + ' | '.join(erros[:3]))
        mudancas = dict(anterior.get('mudancas') or {})
        for x in estado['alterados']:
            mudancas[x['id'] + '/' + x['regra']] = x
        novo = dict(origem=origem, mudancas=mudancas, recibos=recibos, impedimentos=impedimentos, materiais={k: material(i) for k, i in itens.items()},
                    equivalentes=escopo.get('equivalentes',{}),
                    bloqueios=estado['bloqueios'], memorias=estado.get('memorias', {}), ensaio=ensaio)
        if {k: v for k, v in anterior.items() if k != 'data'} != novo or estado['alterados']:
            if C.sha_arquivo(arq) != entrada:
                raise ValueError('A carteira mudou durante a atualização. Reabra o painel.')
            pasta = C.ctrl(d) / 'revisoes_incrementais'
            pasta.mkdir(parents=True, exist_ok=True)
            copia = pasta / (entrada + '.json')
            if not copia.exists():
                C.gravar_atomico(copia, C.carregar(arq))
            novo['data'] = estado['ultima_atualizacao'] = C.agora()
            cart[CAMPO] = novo
            C.gravar_atomico(arq, cart)
    if cart.get('pipeline') or cart.get('gerada_automaticamente') or (pac / 'achados.json').is_file():
        import estrategia_tributos as E
        regra = next(r for r in C.ler_json(REGISTRO) if r['id']=='monetizacao')
        try:
            financeiro = E.consolidar_financeiro(d,cart) if aplicar else E.ler_conciliacao(d,cart,True)
            if not financeiro:
                pend.append(dict(id=regra['id'],nome=regra['nome'],itens=list(itens),acao=regra['acao'],material=True))
            elif not financeiro.get('resumo105') or any(k in financeiro['ausentes'] for k in
                    ('098','100','101','104','105','achados','debitos_quitacao','dctfweb_pdf_apuracao','perdcomp_saldo_credito')):
                estado['bloqueios'].append('Conciliação financeira incompleta. Verificar ' +
                    (', '.join(financeiro['ausentes']) or 'resumo da consulta 105'))
        except (OSError, KeyError, ValueError) as exc:
            estado['bloqueios'].append('Conciliação financeira pendente. '+str(exc))
    if aplicar and producao and not indice.exists() and not ensaio and estado.get('memorias'):
        try:
            provas = {k:v for k,v in estado['memorias'].items() if v.get('origem') == k}
            tecnico = Q.materializar(pac, arq, indice, provas)
            if tecnico:
                estado['evidencias_tecnicas'] = dict(arquivo=tecnico['arquivo'], sha256=tecnico['sha256'],
                    pontos=[p['id'] for p in tecnico['pontos']], pendentes=tecnico['pendentes'])
                if tecnico.get('consolidacoes_pendentes'):
                    estado['bloqueios'].append('Conciliar as origens das teses consolidadas antes da entrega.')
                if not tecnico.get('consolidacoes_pendentes') and set(provas)==set(itens):
                    Q.congelar(pac, arq, indice, materializado=tecnico, provas=provas)
                    return processar(arq, decisoes, aplicar=True)
        except Exception as exc:
            estado['bloqueios'].append('Materialização técnica WGM interrompida. ' + str(exc))
    if producao and indice.is_file() and aplicar:
        try:
            Q.conferir_carteira(json.loads(indice.read_text(encoding='utf-8-sig')), cart, pasta=indice.parent)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            estado['bloqueios'].append('Revalidar evidência após atualização. ' + str(exc))
    estado['recalculados'] = {k: v for k, (v, erro) in memorias.items() if not erro}
    if ensaio or anterior.get('ensaio'):
        estado['bloqueios'].append('Carteira de homologação não pode gerar entrega definitiva.')
    for falta in pend:
        falta['categoria'] = categoria(falta)
    _situacao_selecao(estado)
    estado['recalculados'] = {k: float(v) if v is not None else None for k, v in estado['recalculados'].items()}
    return estado


def _situacao_selecao(estado):
    pend = estado['pendentes']
    sem_isolamento = set(estado['reaprovacao']) - set(estado.get('segregados',{}))
    estado['bloqueado'] = bool(estado['bloqueios'] or sem_isolamento or pend)
    estado['situacao'] = ('Atualização bloqueada' if estado['bloqueios'] else
                          'Atualização necessária' if pend or sem_isolamento else
                          'Entrega parcial · pendências isoladas' if estado.get('segregados') else 'Atualizado')


def _requer_reaprovacao(i, decisao, escopo):
    revisao = i.get('revisao_material')
    if not revisao or (escopo.get('potencial') and (
            not decisao or escopo['equivalentes'].get(i['id']) == revisao)):
        return False
    return ((decisao or {}).get('revisao_material') != revisao
            or (decisao or {}).get('estado') not in ('mantida','descartada'))


def revisar_selecao(estado, cart, documento, indice):
    # Somente os efeitos editoriais. Validação integral na abertura e antes da emissão.
    if indice and indice.get('escopo_wgm'):
        import qualidade_comercial as Q
        estado['segregados'] = Q.retidos(indice, cart, documento)
    escopo = (indice or {}).get('escopo_wgm') or {}
    dec = documento['decisoes']
    estado['reaprovacao'] = []
    for i in cart['itens']:
        k = i['id']
        if _requer_reaprovacao(i, dec.get(k), escopo):
            estado['reaprovacao'].append(k)
    _situacao_selecao(estado)


def exigir(arquivo, decisoes):
    s = processar(arquivo, decisoes)
    if not s['bloqueado'] and s.get('producao'):
        import encerramento
        prova = encerramento.verificar(C.raiz_cliente(Path(arquivo).parent), alcance='pf', exigir_98=False)
        if not (prova.get('tecnico') or {}).get('ok'):
            raise ValueError('A versão técnica ou a cobertura do pacote não foi confirmada.')
    if s['bloqueado']:
        raise ValueError(s['situacao'] + ' · ' + ' | '.join(s['bloqueios'][:2] or
                         [p['nome'] for p in s['pendentes']] or s['reaprovacao']))
