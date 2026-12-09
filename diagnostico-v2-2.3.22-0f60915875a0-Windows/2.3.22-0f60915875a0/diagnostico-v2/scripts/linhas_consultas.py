"""Inventaria as linhas físicas das consultas, inclusive partes, abas ocultas e pastas de consultas vazias.

O recibo da leitura e a prova da aplicação de regras fiscais são verificações independentes.
Uma base ilegível, incompleta ou sem vínculo com a triagem permanece pendente.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import posixpath
import re
import uuid
import time
from xml.parsers import expat
from pathlib import Path
from zipfile import ZipFile

from lxml import etree


def gravar(arq, dados):
    arq.parent.mkdir(parents=True, exist_ok=True)
    tmp = arq.with_name(arq.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding='utf-8')
        for tentativa in range(8):
            try:
                os.replace(tmp, arq)
                break
            except PermissionError as exc:
                if getattr(exc,'winerror',None) not in (5,32,33) or tentativa==7:raise
                time.sleep(min(0.08*2**tentativa,1.0))
    finally:
        tmp.unlink(missing_ok=True)


def hash_arquivo(arq):
    # conteúdo integral, uma leitura por fechamento (verificacao.py)
    import sys as _sys
    _aqui = str(Path(__file__).resolve().parent)
    if _aqui not in _sys.path:
        _sys.path.insert(0, _aqui)
    from verificacao import sha256
    return sha256(arq)


def fontes(d, extras=(), subpastas=()):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from arquivos_producao import PASTAS_BAT, consulta_bat, fonte
    nomes_pastas = set(PASTAS_BAT)
    nomes_pastas.update(s.casefold() for s in subpastas)
    pastas = [d] + [p for p in sorted(d.iterdir()) if p.is_dir() and p.name.casefold() in
                    nomes_pastas]
    encontrados = {Path(p):None for p in extras}
    for pasta in pastas:
        for p in sorted(pasta.iterdir()):
            if p.is_file() and p.suffix.lower() in ('.xlsx','.xlsm','.xls','.xlsb') and (
                re.match(r'^\d{3}\b', p.name) or p.name.casefold().startswith(('exceções por item','dctfweb'))):
                encontrados[p] = None
        for manifesto in pasta.glob('*.xlsx.dp.json'):
            cfg = json.loads(manifesto.read_text(encoding='utf-8-sig'))
            for origem in cfg.get('origens', []):
                nome = Path(origem.get('nome') or origem.get('arquivo') or '').name
                if not nome:
                    raise ValueError(f'{manifesto.name}: origem sem nome')
                original = fonte(d, pasta.resolve() / nome)
                esperado = origem['sha256']
                if not original.is_file() or (pasta/'BAK'/(nome+'.'+esperado[:16]+'.bak')).is_file():
                    backup = pasta / 'BAK' / (nome + '.' + esperado[:16] + '.bak')
                    if backup.is_file():
                        original = backup
                if not original.is_file():
                    # 2.3.11 (CLIENTE_910 119): o BAT (etapa 25, organizar-consultas) move a consulta para a subpasta do tributo
                    # e o manifesto pode ficar na raiz. A mudança exige origem única e o hash declarado.
                    # Origem inexistente em todas continua acusada (falha de leitura), nunca ignorada em silêncio.
                    alt = consulta_bat(d, original.relative_to(d.resolve()), esperado, pastas)
                    if alt is not None:
                        original = alt
                encontrados[original] = esperado
    return encontrados


def abas(arq):
    with ZipFile(arq) as z:
        rels = etree.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        alvos = {r.get('Id'):r for r in rels}
        wb = etree.fromstring(z.read('xl/workbook.xml'))
        resultado = []
        for s in wb.findall('.//{*}sheets/{*}sheet'):
            rid = next(v for k,v in s.attrib.items() if k.endswith('}id'))
            r = alvos[rid]
            alvo = r.get('Target')
            parte = alvo.lstrip('/') if alvo.startswith('/') else posixpath.normpath(posixpath.join('xl',alvo))
            tipo = r.get('Type').rsplit('/',1)[-1]
            if r.get('TargetMode') == 'External':
                raise ValueError(f'aba externa: {s.get("name")}')
            z.getinfo(parte)
            resultado.append((s.get('name'),parte,tipo,s.get('state','visible')))
        if not resultado:
            raise ValueError('pasta de trabalho sem abas')
        return resultado


def intervalos_adicionar(faixas, linha):
    if faixas and faixas[-1][1] + 1 == linha:
        faixas[-1][1] = linha
    else:
        faixas.append([linha,linha])


class FormatoGenerico(Exception):
    """A aba exige o leitor XML completo."""


_NUMERO=re.compile(rb'\br\s*=\s*["\']([0-9]+)["\']')
_VALOR=re.compile(rb'<(?:v|is|f)(?=[\s/>])')
_DADOS=re.compile(rb'<sheetData\s*>')
_LINHA=re.compile(rb'\s*<row(?=[\s>])([^>]*)>')


def ler_exportacao(f):
    """Caminho rápido para exportações OOXML padronizadas; valida o XML inteiro até EOF.

    Prefixos, extensões ou linhas fora da gramática conservadora seguem pelo leitor geral.
    A dimensão declarada pelo Excel não participa da contagem.
    """
    parser=expat.ParserCreate()
    def rejeitar(*args):
        raise ValueError('DTD não permitido em folha OOXML')
    parser.StartDoctypeDeclHandler=rejeitar
    buf=b''
    estado='antes'
    anterior=n=preenchidas=0
    faixas=[]
    for bloco in iter(lambda:f.read(4*1024*1024),b''):
        parser.Parse(bloco,False)
        if estado=='fim':
            continue
        buf+=bloco
        if estado=='antes':
            ini=_DADOS.search(buf)
            if not ini:
                if len(buf)>8*1024*1024:raise FormatoGenerico()
                continue
            if (b'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"' not in buf[:ini.start()]
                    or b'<!' in buf[:ini.start()] or b'<!--[CDATA' in buf[:ini.start()]):
                raise FormatoGenerico()
            buf=buf[ini.end():]
            estado='dados'
        fim=buf.find(b'</sheetData>')
        if fim>=0:
            buf=buf[:fim]
            estado='fim'
        partes=buf.split(b'</row>')
        buf=partes.pop()
        if len(buf)>16*1024*1024:raise FormatoGenerico()
        for bruto in partes:
            m=_LINHA.match(bruto)
            if not m or b'<' in m[1] or m[1].rstrip().endswith(b'/'):
                raise FormatoGenerico()
            # Evita que texto literal, namespaces alternativos ou elementos aninhados
            # sejam confundidos com células ou linhas da planilha.
            if b'<!' in bruto or b'<?' in bruto or b'xmlns' in bruto or bruto.find(b'<row',m.end())>=0:
                raise FormatoGenerico()
            r=_NUMERO.search(m[1])
            linha=int(r[1]) if r else anterior+1
            if linha<=anterior:raise ValueError(f'linha duplicada ou fora de ordem: {linha}')
            anterior=linha
            n+=1
            if _VALOR.search(bruto,m.end()):
                preenchidas+=1
                intervalos_adicionar(faixas,linha)
        if estado=='fim' and buf.strip():raise FormatoGenerico()
    parser.Parse(b'',True)
    if estado!='fim':raise FormatoGenerico()
    return dict(linhas_fisicas=n,linhas_com_conteudo=preenchidas,faixas=faixas,tipo='worksheet')


def ler_aba(arq, parte, tipo):
    if tipo == 'chartsheet':
        return {'linhas_fisicas':0,'linhas_com_conteudo':0,'faixas':[],'tipo':tipo}
    if tipo != 'worksheet':
        raise ValueError(f'tipo de aba sem leitor: {tipo}')
    with ZipFile(arq) as z:
        if z.getinfo(parte).file_size>8*1024*1024:
            try:
                with z.open(parte) as f:
                    return ler_exportacao(f)
            except FormatoGenerico:
                pass
    n = anterior = preenchidas = 0
    faixas = []
    with ZipFile(arq) as z, z.open(parte) as f:
        for _, r in etree.iterparse(f, events=('end',), tag='{*}row', huge_tree=True, resolve_entities=False, no_network=True):
            pai = r.getparent()
            if pai is not None and etree.QName(pai).localname == 'sheetData':
                linha = int(r.get('r', anterior+1))
                if linha <= anterior:
                    raise ValueError(f'linha duplicada ou fora de ordem: {linha}')
                anterior = linha
                n += 1
                if any(c.find('{*}v') is not None or c.find('{*}is') is not None or c.find('{*}f') is not None
                       for c in r.iterchildren('{*}c')):
                    preenchidas += 1
                    intervalos_adicionar(faixas,linha)
            r.clear()
            while r.getprevious() is not None:
                del pai[0]
    return {'linhas_fisicas':n,'linhas_com_conteudo':preenchidas,'faixas':faixas,'tipo':tipo}


def ler_e_guardar(arq, dst, nome, parte, tipo, vis, sha):
    res = ler_aba(arq, parte, tipo)
    res.update(aba=nome, parte=parte, visibilidade=vis, sha256_fonte=sha)
    gravar(dst, res)
    return res


def varrer(d, saida, cache=None, workers=3, extras=(), subpastas=()):
    saida.mkdir(parents=True, exist_ok=True)
    arquivo_saida = saida / 'cobertura-de-linhas.json'
    lista = fontes(d,extras,subpastas)
    if not lista:
        raise ValueError('nenhuma consulta encontrada')
    recibo = dict(versao=1, estado='em andamento', fontes={}, falhas=[])
    gravar(arquivo_saida, recibo)
    # As partes salvas reaproveitam somente o conteúdo da mesma fonte (SHA-256 integral).
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        trabalhos = {}
        for arq, esperado in sorted(lista.items(), key=lambda x: x[0].stat().st_size if x[0].exists() else 0):
            chave = Path(os.path.relpath(arq,d)).as_posix()
            reg = recibo['fontes'][chave] = {'abas':{}}
            try:
                stat = arq.stat()
                sha = hash_arquivo(arq)
                if esperado and sha != esperado:
                    raise ValueError('assinatura diferente do original identificado pelo BAT')
                reg.update(sha256=sha,bytes=stat.st_size,mtime_ns=stat.st_mtime_ns)
                local = arq
                if cache:
                    candidato = cache / arq.name
                    if candidato.is_file() and candidato.stat().st_size == stat.st_size and hash_arquivo(candidato)==sha:
                        local = candidato
                for nome,parte,tipo,vis in abas(local):
                    identificador = hashlib.sha256(parte.encode()).hexdigest()[:16]
                    dst = saida/'folhas-v1'/sha/(identificador+'.json')
                    if dst.exists():
                        res = json.loads(dst.read_text(encoding='utf8'))
                        if res.get('sha256_fonte')==sha and res.get('parte')==parte:
                            reg['abas'][nome]=res
                            continue
                    fut = pool.submit(ler_e_guardar,local,dst,nome,parte,tipo,vis,sha)
                    trabalhos[fut]=(chave,nome)
            except Exception as exc:
                recibo['falhas'].append({'fonte':chave,'erro':str(exc)})
            if len(recibo['fontes']) % 8 == 0:
                gravar(arquivo_saida,recibo)
        for fut in concurrent.futures.as_completed(trabalhos):
            chave,nome=trabalhos[fut]
            try:
                recibo['fontes'][chave]['abas'][nome]=fut.result()
            except Exception as exc:
                recibo['falhas'].append({'fonte':chave,'aba':nome,'erro':str(exc)})
            if len(trabalhos) < 50 or sum(len(v['abas']) for v in recibo['fontes'].values()) % 10 == 0:
                gravar(arquivo_saida,recibo)
        for chave,reg in recibo['fontes'].items():
            arq = d / chave
            if 'mtime_ns' in reg and (not arq.is_file() or arq.stat().st_mtime_ns != reg['mtime_ns'] or arq.stat().st_size!=reg['bytes']):
                recibo['falhas'].append({'fonte':chave,'erro':'fonte mudou durante a leitura'})
    recibo['estado'] = 'parcial' if recibo['falhas'] else 'lido'
    gravar(arquivo_saida,recibo)
    return recibo


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('diagnostico',type=Path)
    cli.add_argument('saida',type=Path)
    cli.add_argument('--cache',type=Path)
    cli.add_argument('--workers',type=int,default=3)
    a=cli.parse_args()
    r=varrer(a.diagnostico,a.saida,a.cache,a.workers)
    print(r['estado'],len(r['fontes']),len(r['falhas']),flush=True)
