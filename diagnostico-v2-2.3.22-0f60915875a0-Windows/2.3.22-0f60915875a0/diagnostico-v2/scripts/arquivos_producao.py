"""Caminhos da skill. O controle do BAT e os originais do cliente continuam na origem."""
from pathlib import Path
import os
import re
from contextlib import contextmanager

ANALISE = '_Análise das consultas'
CONTROLE = '_controle_fluxo'
TRACKER = Path('.scratch') / 'diagnostico'
HISTORICO = Path('Execucoes PF') / 'apresentacoes'


def diagnostico(pasta):
    p = Path(pasta)
    return p.parent if p.name == ANALISE else p


def interna(pasta):
    return diagnostico(pasta) / ANALISE


def carteira(pasta):
    d = diagnostico(pasta)
    anterior = d / 'carteira.json'
    alvo = interna(d) / anterior.name
    if anterior.exists() and alvo.exists():
        raise ValueError('Duas carteiras de produção. Conferir as origens antes de continuar.')
    return anterior if anterior.exists() else alvo


def controle(pasta):
    d = diagnostico(pasta)
    antigo = d / CONTROLE
    novo = interna(d) / CONTROLE
    if (antigo / 'decisoes_carteira.json').exists() or (d / 'carteira.json').exists():
        return antigo
    return novo


def tracker(pasta):
    d = diagnostico(pasta)
    antigo, novo = d / TRACKER, interna(d) / TRACKER
    if antigo.exists() and novo.exists():
        raise ValueError('Dois trackers da mesma empresa. Atualização bloqueada.')
    return antigo if antigo.exists() else novo


def historico(pasta):
    return interna(pasta) / HISTORICO


def _alternativas(p):
    """Somente pares de prefixos da organização oficial. Nunca procura o nome no acervo."""
    for d in p.parents:
        if d.name != '2. Diagnóstico':
            continue
        rel = p.relative_to(d)
        for prefixo in (TRACKER, Path(ANALISE) / TRACKER):
            if rel.is_relative_to(prefixo):
                return [tracker(d) / rel.relative_to(prefixo)]
        for anterior, atual in ((d / 'Entregas revisadas', historico(d)), (d, interna(d))):
            for a, b in ((anterior, atual), (atual, anterior)):
                if not p.is_relative_to(a):
                    continue
                resto = p.relative_to(a)
                if not resto.parts:
                    continue
                if anterior == d and resto.parts[0] not in (
                        'docs', 'GLOSSARY.md', 'CLAUDE.md', 'carteira.json', 'carteira_automatica.json', CONTROLE):
                    continue
                return [p, b / resto]
        break
    return [p]


def resolver(arquivo):
    """Compatibilidade de endereços explícitos, inclusive a partir do Painel Final."""
    p = Path(str(arquivo).replace('\\', '/'))
    opcoes = _alternativas(p)
    if len(opcoes) == 1:
        return opcoes[0]
    existentes = [a for a in opcoes if a.exists()]
    if len(existentes) > 1:
        raise ValueError(f'Duas origens para a mesma referência: {arquivo}')
    return existentes[0] if existentes else p


def fonte(raiz, arquivo, *bases, sha256=None):
    """Leitura restrita à empresa, com as bases relativas admitidas pelo contrato de origem."""
    raiz = Path(raiz)
    ref = Path(str(arquivo).replace('\\', '/'))
    from verificacao import canonico
    limite = canonico(raiz)
    if (ref.drive and not ref.is_absolute()) or (ref.root and not ref.drive and os.name == 'nt'):
        raise ValueError(f'Caminho sem unidade ou origem segura: {arquivo}')
    opcoes = []
    for base in (raiz, *bases):
        p = Path(os.path.abspath(Path(base) / ref))
        if p.is_relative_to(raiz.absolute()):
            p = limite / p.relative_to(raiz.absolute())
        elif not p.is_relative_to(limite):
            # Uma unidade mapeada e o endereço UNC podem representar a mesma raiz.
            p = p.resolve()
        if not p.is_relative_to(limite):
            raise ValueError(f'Caminho fora da pasta do cliente: {arquivo}')
        esperado = resolver(p)
        alvo = esperado.resolve()
        if not alvo.is_relative_to(limite):
            raise ValueError(f'Caminho fora da pasta do cliente: {arquivo}')
        if alvo != esperado:
            raise ValueError(f'Origem redirecionada dentro do cliente: {arquivo}')
        if alvo not in opcoes:
            opcoes.append(alvo)
        if ref.is_absolute() or ref.parts[:1] == ('2. Diagnóstico',):
            break
    if len(opcoes) == 1:
        alvo = opcoes[0]
    else:
        existentes = [p for p in opcoes if p.is_file()]
        if len(existentes) > 1:
            raise ValueError(f'Origem ambígua na empresa: {arquivo}')
        alvo = existentes[0] if existentes else opcoes[0]
    if sha256 is not None:
        from verificacao import sha256 as hash_arquivo
        if not alvo.exists() and alvo.is_relative_to(limite / '2. Diagnóstico'):
            d = limite / '2. Diagnóstico'
            alvo = consulta_bat(d, alvo.relative_to(d), sha256) or alvo
        if not alvo.is_file() or hash_arquivo(alvo) != str(sha256).lower():
            raise ValueError(f'SHA-256 divergente ou fonte ausente: {arquivo}')
    return alvo


def padrao_consulta(raiz, padrao):
    """Resolve o prefixo antes do glob. A seleção continua exigindo origem única."""
    rel = Path(str(padrao).replace('\\', '/'))
    if rel.is_absolute() and '..' not in rel.parts and not any(c in str(rel) for c in '*?'):
        return fonte(raiz, rel).relative_to(raiz.resolve())
    if rel.anchor or '..' in rel.parts:
        raise ValueError(f'Caminho fora da pasta do cliente: {padrao}')
    return resolver(raiz / rel).relative_to(raiz)


PASTAS_BAT = {'icms e ipi', 'irpj e csll', 'consultas vazias', 'pis e cofins', 'pis e cofins - contribuições'}


def consulta_bat(d, relativo, esperado, pastas=None):
    """Um arquivo reorganizado pelo BAT só é equivalente com a mesma assinatura."""
    d = Path(d)
    ref = Path(relativo)
    original = fonte(d, ref)
    if original.is_file():
        return fonte(d, ref, sha256=esperado) if esperado else original
    if not esperado or ref.is_absolute() or '..' in ref.parts:
        return None
    if pastas is None:
        if not d.is_dir() or not (original.parent == d.resolve() or
                (original.parent.parent == d.resolve() and original.parent.name.casefold() in PASTAS_BAT)):
            return None
        pastas = [d] + [p for p in d.iterdir() if p.name.casefold() in PASTAS_BAT and p.is_dir()]
    elif original.parent not in {Path(p).resolve() for p in pastas}:
        return None
    from verificacao import sha256
    candidatas = {fonte(d, pasta.absolute() / ref.name) for pasta in pastas}
    validas = [p for p in candidatas if p.is_file() and sha256(p) == str(esperado).lower()]
    if len(validas) > 1:
        raise ValueError(f'Consulta BAT ambígua: {relativo}')
    return validas[0] if validas else None


def consulta_financeira(d, codigo, pacote, cliente):
    """Consulta da carteira. Versões concorrentes exigem a referência e a prova de conteúdo do próprio pacote."""
    import json
    d = Path(d).resolve()
    arquivos = {fonte(d, p) for p in d.glob(codigo + ' - *.xlsx') if p.is_file()}
    if len(arquivos) <= 1:
        return next(iter(arquivos), d / (codigo + '.xlsx'))
    registro = fonte(interna(d) / 'Execucoes PF' / 'diagnosticos', pacote / 'achados.json')
    dados = json.loads(registro.read_text(encoding='utf-8-sig'))
    params = dados.get('parametros_analise') or {}
    if (dados.get('versao_analise') != pacote.name or not cliente or dados.get('cliente') != cliente
            or params.get('cliente') != cliente or Path(dados['raiz_cliente']).name != d.parent.name):
        raise ValueError('Identidade divergente na consulta ' + codigo)
    item = (params.get('consultas_inventario') or {}).get(codigo) or {}
    ref = (item.get('verificacao') or {}).get('referencia') or ''
    caminho = fonte(d.parent, ref.partition('|')[0].strip())
    provas = {(fonte(d.parent, e['arquivo']), e['sha256']) for r in params.get('resultados_checklist', {}).values()
              for e in r.get('evidencias', []) if e.get('sha256') and Path(e.get('arquivo', '')).name.startswith(codigo + ' - ')}
    if len(provas) != 1 or caminho not in arquivos or next(iter(provas))[0] != caminho:
        raise ValueError('Consulta ambígua ' + codigo + ' sem referência única comprovada no pacote')
    return fonte(d.parent, caminho, sha256=next(iter(provas))[1])


def nomes(pasta, extensao):
    d = diagnostico(pasta)
    if d.name != '2. Diagnóstico' or extensao not in ('.xlsx', '.xlsm'):
        raise ValueError('Pasta ou formato da entrega incompatível.')
    empresa = re.sub(r'\s+[-–—]\s+\d{2,4}$', '', d.parent.name).strip(' .')
    if not empresa or re.search(r'[<>:"/\\|?*\x00-\x1f]', empresa):
        raise ValueError('Identificação da empresa inválida.')
    return {'sumario': f'Sumário Executivo - {empresa}{extensao}',
            'email_html': f'E-mail Diagnóstico - {empresa}.html'}


def organizar(pasta):
    """Somente na retomada explícita, sem copiar nem modificar conteúdo assinado."""
    d = Path(pasta).resolve(strict=True)
    if d.name != '2. Diagnóstico':
        raise ValueError('Selecione a pasta 2. Diagnóstico da empresa.')
    recuperar_entrega(d)
    an = interna(d)
    anterior = d / CONTROLE
    plano = []
    for nome in ('carteira.json', 'carteira_automatica.json', TRACKER):
        plano.append((d / nome, an / nome))
    # A mesma pasta legada contém controles, consultas e logs exclusivos do BAT.
    for nome in ('decisoes_carteira.json', 'BAK_decisoes', 'carteira_ultima_geracao.json',
                 'revisoes_incrementais', 'monetizacao.json', 'assistente', 'radar_importado.json',
                 'evidencias_wgm.json', 'listas'):
        plano.append((anterior / nome, an / CONTROLE / nome))
    for registro in (anterior / 'logs').glob('fluxo_v2_*.jsonl'):
        plano.append((registro, an / CONTROLE / 'logs' / registro.name))
    for indice in anterior.glob('evidencias_wgm-*.json'):
        plano.append((indice, an / CONTROLE / indice.name))
    if (anterior / 'evidencias_wgm.json').is_file():
        for nome in ('evidencias', 'arquivados'):
            plano.append((anterior / nome, an / CONTROLE / nome))
    for rev in (d / 'Entregas revisadas').glob('*'):
        if (rev / '_revisao').is_dir() and rev.name.startswith(('Entrega revisada ', 'Revisão ')):
            plano.append((rev, historico(d) / rev.name))
    guia = d / 'docs/agents/issue-tracker.md'
    if (d / TRACKER).is_dir() and guia.is_file() and '.scratch/diagnostico' in guia.read_text(encoding='utf-8-sig'):
        for nome in ('docs/agents/issue-tracker.md', 'docs/agents/domain.md', 'docs/adr', 'GLOSSARY.md'):
            plano.append((d / nome, an / nome))
        cl = d / 'CLAUDE.md'
        if cl.is_file():
            texto = cl.read_text(encoding='utf-8-sig')
            if texto.startswith(f'# {d.parent.name} — Diagnóstico\n') and texto.strip().endswith('e `docs/adr/`.'):
                plano.append((cl, an / cl.name))
    mover = [(a, b) for a, b in plano if a.exists()]
    if mover and any((p / 'painel_carteira.lock').exists() for p in (anterior, an / CONTROLE)):
        raise ValueError('Feche o Painel Final anterior antes de reorganizar os arquivos.')
    for a, b in mover:
        if (a.resolve() != a or b.resolve() != b or not a.is_relative_to(d)
                or not b.is_relative_to(an) or b.exists() or b.is_symlink()):
            raise ValueError(f'Conflito na organização da pasta. Origem preservada: {a}')
    feitos = []
    try:
        for a, b in mover:
            b.parent.mkdir(parents=True, exist_ok=True)
            a.rename(b)
            feitos.append((a, b))
    except OSError:
        for a, b in reversed(feitos):
            b.rename(a)
        raise
    for pasta_antiga in (d / 'Entregas revisadas', d / '.scratch', d / 'docs/agents', d / 'docs'):
        if any(pasta_antiga in origem.parents for origem, _ in feitos):
            try:
                pasta_antiga.rmdir()  # Apenas se vazia.
            except OSError:
                pass
    return len(feitos)


def _ler_estado(caminho):
    import carteira_painel as C
    if caminho.resolve() != caminho:
        raise ValueError('Destino comercial redirecionado.')
    return C.sha_arquivo(caminho) if caminho.exists() else None


@contextmanager
def _trava_entrega(pasta):
    with (pasta / 'entrega.lock').open('a+b') as trava:
        if os.name == 'nt':
            import msvcrt
            trava.seek(0)
            msvcrt.locking(trava.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def _estado_entrega(diario, plano, etapa):
    import carteira_painel as C
    plano['etapa'] = etapa
    C.gravar_atomico(diario, plano)
    with diario.open('r+b') as f:
        os.fsync(f.fileno())


def _reconciliar(d, diario, *, limpar=True):
    """Sob a trava. A troca atômica do controle é o ponto de confirmação."""
    import shutil
    import carteira_painel as C
    if not diario.exists():
        return
    plano = C.ler_json(diario)
    if plano['etapa'] in ('confirmada', 'restaurada'):
        return
    if plano['etapa'] not in ('preparada', 'publicando'):
        raise ValueError('Etapa da publicação desconhecida.')
    marca = diario.with_name('entrega_comercial.json')
    atual = C.ler_json(marca) if marca.exists() else None
    novo, anterior = plano['novo'], plano['anterior']
    if ((atual is None and marca.exists()) or atual not in (novo, anterior)
            or novo['geracao'] != plano['geracao']):
        raise ValueError('Controle comercial alterado fora da publicação.')
    arquivos = novo['nomes']
    if (arquivos != nomes(d, Path(arquivos['sumario']).suffix)
            or (anterior and anterior['nomes'] != arquivos)):
        raise ValueError('Nomes da publicação divergentes.')
    destino = atual or {}
    esperados = destino.get('hashes', {})
    observados = {}
    # Verificar ambos antes de qualquer escrita. Ausência inesperada também é edição.
    for nome in arquivos.values():
        valor = observados[nome] = _ler_estado(d / nome)
        if valor not in (plano['originais'].get(nome), novo['hashes'][nome], esperados.get(nome)):
            raise ValueError('Arquivo comercial alterado fora do painel. Preservado: ' + nome)
    if atual:
        origem = fonte(d, atual['revisao'])
        if (not origem.is_relative_to(historico(d)) or origem.resolve() != origem
                or any(_ler_estado(origem / n) != esperados[n] for n in arquivos.values())):
            raise ValueError('Histórico comercial divergente. Preservados os arquivos.')
    for nome, valor in observados.items():
        if valor == esperados.get(nome):
            continue
        alvo = d / nome
        if atual:
            import tempfile
            with tempfile.TemporaryDirectory(dir=historico(d), prefix='.restaurando-') as pasta:
                copia = Path(pasta) / nome
                shutil.copy2(origem / nome, copia)
                if _ler_estado(copia) != esperados[nome] or _ler_estado(alvo) != valor:
                    raise ValueError('Alteração durante a recuperação.')
                os.replace(copia, alvo)
        else:
            # Primeira emissão sem controle confirmado. A revisão íntegra fica no histórico.
            revisao = fonte(d, novo['revisao'])
            if (not revisao.is_relative_to(historico(d)) or revisao.resolve() != revisao
                    or _ler_estado(revisao / nome) != valor or _ler_estado(alvo) != valor):
                raise ValueError('Primeira entrega sem cópia verificável.')
            alvo.unlink()
    if any(_ler_estado(d / n) != esperados.get(n) for n in arquivos.values()):
        raise ValueError('Recuperação comercial incompleta.')
    # Limpar somente os temporários reconhecidos desta geração interrompida.
    pasta = historico(d) / plano['temporario']
    if (limpar and pasta.parent == historico(d) and pasta.name.startswith('.publicando-')
            and pasta.is_dir() and pasta.resolve() == pasta):
        for nome in arquivos.values():
            if _ler_estado(pasta / nome) == novo['hashes'][nome]:
                (pasta / nome).unlink()
        if not any(pasta.iterdir()):
            pasta.rmdir()
    _estado_entrega(diario, plano, 'confirmada' if atual == novo else 'restaurada')


def recuperar_entrega(pasta):
    d = diagnostico(pasta).resolve()
    diario = interna(d) / CONTROLE / 'publicacao_par.json'
    if diario.is_file():
        with _trava_entrega(diario.parent):
            _reconciliar(d, diario)


def disponibilizar(d, revisao, resultado, certificado, confirmar):
    """Troca o par depois do QA. Preserva a revisão anterior mesmo se o segundo arquivo estiver aberto."""
    import json
    import os
    import shutil
    import tempfile
    import carteira_painel as C

    d, revisao = Path(d).resolve(), Path(revisao).resolve()
    arquivos = nomes(d, Path(resultado['sumario']).suffix.lower())
    if not revisao.is_relative_to(historico(d)) or not revisao.is_dir():
        raise ValueError('Revisão fora do histórico desta empresa.')
    controle_pf = interna(d) / CONTROLE
    controle_pf.mkdir(parents=True, exist_ok=True)
    recibo = revisao / '_revisao' / 'certificado.json'
    dados = {k: str(d / nome) for k, nome in arquivos.items()}
    for k, nome in arquivos.items():
        origem = revisao / nome
        if (Path(resultado[k]) != origem or not origem.is_file() or origem.resolve() != origem
                or not origem.stat().st_size or C.sha_arquivo(origem) != certificado['arquivos'][nome]
                or (d / nome).resolve() != d / nome):
            raise ValueError('Nome, local ou conteúdo divergente antes da publicação: ' + nome)
    resumo = dict(resultado, **dados, pasta=str(d), historico=str(revisao))
    resumo.pop('conferencia', None)
    resumo['publicacao_confirmada'] = True
    marca = controle_pf / 'entrega_comercial.json'
    # Trava por empresa. O próprio sistema operacional libera a trava ao fechar o processo.
    diario = controle_pf / 'publicacao_par.json'
    with _trava_entrega(controle_pf):
        _reconciliar(d, diario)
        anterior = C.ler_json(marca) if marca.exists() else None
        if marca.exists() and not anterior:
            raise ValueError('Registro comercial inválido. Arquivos preservados.')
        if anterior and anterior['nomes'] != arquivos:
            raise ValueError('Nome ou extensão mudou desde a última entrega. Preservados os arquivos anteriores.')
        originais = {}
        for nome in arquivos.values():
            destino = d / nome
            if destino.exists():
                if not destino.is_file() or not anterior:
                    raise ValueError('Arquivo sem vínculo com a skill. Preservado: ' + nome)
                originais[nome] = C.sha_arquivo(destino)
                if originais[nome] != anterior['hashes'][nome]:
                    raise ValueError('Arquivo comercial alterado fora do painel. Preservado: ' + nome)
        hashes = {n: certificado['arquivos'][n] for n in arquivos.values()}
        if anterior:
            antiga = fonte(d, anterior['revisao'])
            if not antiga.is_relative_to(historico(d)) or any(
                    C.sha_arquivo(antiga / n) != h for n, h in anterior['hashes'].items()):
                raise ValueError('Histórico anterior divergente. Nenhum arquivo substituído.')
        with tempfile.TemporaryDirectory(dir=revisao.parent, prefix='.publicando-') as tmp:
            tmp = Path(tmp)
            trocar = []
            for nome, h in hashes.items():
                if originais.get(nome) != h:
                    shutil.copy2(revisao / nome, tmp / nome)
                    if C.sha_arquivo(tmp / nome) != h:
                        raise ValueError('Cópia de publicação divergente.')
                    trocar.append(nome)
            if certificado.get('destinos_conferidos') != dados:
                raise ValueError('O certificado não corresponde aos caminhos comerciais.')
            if recibo.exists() and C.ler_json(recibo) != json.loads(json.dumps(certificado)):
                raise ValueError('Certificado da entrega divergente.')
            confirmar()
            import uuid
            geracao = uuid.uuid4().hex
            novo = dict(nomes=arquivos, hashes=hashes, geracao=geracao,
                        revisao=revisao.relative_to(d).as_posix(), chave=resultado['chave'], ultima=resumo)
            plano = json.loads(json.dumps(dict(geracao=geracao, anterior=anterior, temporario=tmp.name,
                                               originais=originais, novo=novo)))
            _estado_entrega(diario, plano, 'preparada')
            criou_recibo = False
            try:
                _estado_entrega(diario, plano, 'publicando')
                for nome in trocar:
                    destino = d / nome
                    if (C.sha_arquivo(destino) if destino.exists() else None) != originais.get(nome):
                        raise ValueError('A entrega mudou durante a publicação.')
                    os.replace(tmp / nome, destino)
                for nome, h in hashes.items():
                    arquivo = d / nome
                    if arquivo.resolve() != arquivo or C.sha_arquivo(arquivo) != h:
                        raise ValueError('Nome, local ou hash divergente no arquivo final.')
                if not recibo.exists():
                    C.gravar_atomico(recibo, certificado)
                    criou_recibo = True
                if C.ler_json(recibo) != json.loads(json.dumps(certificado)):
                    raise ValueError('Certificado da entrega divergente.')
                if (C.ler_json(marca) if marca.exists() else None) != anterior:
                    raise ValueError('Controle alterado durante a publicação.')
                C.gravar_atomico(marca, novo)
            except BaseException:
                _reconciliar(d, diario, limpar=False)
                if (criou_recibo and C.ler_json(diario)['etapa'] == 'restaurada'
                        and C.ler_json(recibo) == json.loads(json.dumps(certificado))):
                    recibo.unlink(missing_ok=True)
                raise
            _estado_entrega(diario, plano, 'confirmada')
    return resumo
