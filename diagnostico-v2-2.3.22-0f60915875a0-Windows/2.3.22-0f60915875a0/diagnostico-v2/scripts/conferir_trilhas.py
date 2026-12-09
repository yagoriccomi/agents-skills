"""Concilia o endereço físico de cada linha com sua destinação antes de fechar a cobertura."""
import json
import shutil
import posixpath
import sys
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linhas_consultas import gravar, hash_arquivo, varrer
from verificacao import canonico, contar  # noqa: E402  (resolve uma vez por caminho; UNC custa ida e volta)


def origens_dinamicas(z,parte,nomes):
    def vinculos(xml):
        pasta,nome=posixpath.split(xml)
        rel=posixpath.join(pasta,'_rels',nome+'.rels')
        if rel not in nomes:return {}
        return {r.get('Id'):(r.get('Type','').rsplit('/',1)[-1],posixpath.normpath(posixpath.join(pasta,r.get('Target',''))).lstrip('/'))
                for r in ElementTree.fromstring(z.read(rel)) if r.get('TargetMode')!='External'}
    refs=vinculos('xl/workbook.xml')
    wb=ElementTree.fromstring(z.read('xl/workbook.xml'))
    caches={c.get('cacheId'):refs.get(next((v for k,v in c.attrib.items() if k.endswith('}id')),None)) for c in wb.findall('.//{*}pivotCache')}
    origens=set()
    for tipo,p in vinculos(parte).values():
        if tipo!='pivotTable':continue
        chave=ElementTree.fromstring(z.read(p)).get('cacheId')
        ref=caches.get(chave)
        if not ref or ref[0]!='pivotCacheDefinition':return set()
        src=ElementTree.fromstring(z.read(ref[1])).find('.//{*}worksheetSource')
        if src is None or not src.get('sheet') or any(k.endswith('}id') for k in src.attrib):return set()
        origens.add(src.get('sheet'))
    return origens


def dentro(raiz, relativo):
    from arquivos_producao import fonte
    caminho = fonte(raiz, relativo)
    if not caminho.is_relative_to(canonico(raiz)):
        raise ValueError(f'origem fora do cliente: {relativo}')
    return caminho


def qtd_faixas(faixas):
    return sum(fim-ini+1 for ini,fim in faixas)


def situacao_st(frente,st):
    """Decide a frente 011_ST pelos dados: 'sem_ocorrencia' fecha com motivo; qualquer outra coisa é pendência com causa.
    Sinal objetivo de inexistência = base da 011 lida sem venda CST 01 com CFOP 5405/6404 e aba da dinâmica sem
    competências (ausente ou com o aviso do BAT de que não há lançamentos). Se a base tem venda com ST e a aba não tem
    competências, a dinâmica falhou: continua pendência."""
    linhas=frente.get('candidatas')
    estados=st.get('estado_aba') or {}
    if not isinstance(linhas,int):
        return 'pendente','base da 011 sem contagem das vendas com ICMS-ST'
    if linhas==0:
        if st['competencias']:
            return 'pendente',(f"a aba '{ST_ABA}' tem {st['competencias']} competência(s), mas a base não tem venda CST 01 com "
                               "CFOP 5405/6404: conciliar o filtro da dinâmica com a base")
        if any(e in ('layout_nao_reconhecido',) for e in estados.values()):
            return 'pendente',f"aba '{ST_ABA}' com layout não reconhecido: conferir a dinâmica"
        return 'sem_ocorrencia',(frente.get('sem_ocorrencia') or 'Nenhuma venda com CST Cofins 01 e CFOP 5405/6404 na 011.')+            ' Aba da dinâmica: '+(', '.join(sorted(set(estados.values()))) or 'sem 011 com a aba')+'.'
    if not st['competencias']:
        causa=', '.join(sorted(set(estados.values()))) or 'consulta 011 não encontrada'
        return 'pendente',(f"{linhas} linha(s) de venda com ICMS-ST na base, mas a aba '{ST_ABA}' não tem competências ({causa}): "
                           "reprocessar a dinâmica no BAT")
    if st['preenchidas']!=st['competencias']:
        faltam=st['competencias']-st['preenchidas']
        return 'pendente',f"{faltam} competência(s) sem alíquota: "+'; '.join(st.get('criterios_sem_taxa') or ['Taxas sem comprovação'])
    return 'comprovada',''


ST_ABA='Exclusão do ICMS ST'


def incorporar_documentos(raiz,d,suporte,pacote,frentes,cobertura,fontes_declaradas,parametros_uf=None):
    """parametros_uf: dicionário da especificação (spec['parametros_uf']); a chave '011_ST' traz
    [{uf, inicio AAAAMM, fim AAAAMM|None, aliquota, fonte}] para UF sem linha na tabela de referência."""
    from f100_documental import extrair
    from f100_razao import executar as conciliar
    from documentos_operacoes import executar as comprovar
    from st_periodos import gerar, carregar_tabela
    from atualizar_011 import aplicar as preencher

    if not any(frentes[k].get('universo') for k in ('010_F100','011_ST')):return
    def pendente(chave,erro):
        cobertura['cobertura']='cobertura_incompleta'
        cobertura['pendencias'].append(dict(tipo='CONFRONTO_DOCUMENTAL',chave=chave,mensagem=f'{chave}: {erro}'))
    def anexar(resultado,chaves,campo):
        p=suporte/resultado['planilha']
        shutil.copyfile(p,pacote/p.name)
        resultado['planilha_cliente']=(pacote/p.name).relative_to(raiz).as_posix()
        for k in chaves:frentes[k][campo]=resultado
    try:efd=extrair(raiz,suporte,carregar_tabela((parametros_uf or {}).get('011_ST')))
    except Exception as exc:
        pendente('EFD-Contribuições',exc)
        return
    if frentes['010_F100'].get('universo'):
        try:anexar(conciliar(raiz,suporte),['010_F100'],'confronto_razao')
        except Exception as exc:pendente('010_F100',exc)
    if frentes['011_ST'].get('universo'):
        try:
            params=(parametros_uf or {}).get('011_ST')
            st=gerar(d,suporte,efd,params)
            anexar(st,['011_ST'],'aliquotas')
            estado,motivo=situacao_st(frentes['011_ST'],st)
            frentes['011_ST']['confronto_st']=dict(estado=estado,motivo=motivo)
            if estado=='sem_ocorrencia':
                frentes['011_ST']['sem_ocorrencia']=motivo
            else:
                if estado=='pendente':pendente('011_ST',motivo)
                tabela=carregar_tabela(params)
                for nome,meses in st['por_arquivo'].items():
                    p=d/nome
                    if p in fontes_declaradas or any(p.parent.glob(p.name+'.dp.json')):continue
                    if all(v['aliquota'] for v in meses.values()):preencher(p,meses,tabela)
        except Exception as exc:pendente('011_ST',exc)
    if all(frentes[k].get('universo') for k in ('010_POS','011_CFOP')):
        try:anexar(comprovar(d,suporte,efd),['010_POS','011_CFOP'],'documentos_operacoes')
        except Exception as exc:pendente('010_POS/011_CFOP',exc)


def _chave_reconciliacao(trilha, folha):
    """Insumos completos do resultado: conteúdo da trilha (SHA-256 conferido nesta execução), versão da fonte, faixas
    físicas da aba, cabeçalho, colunas, seleção e o próprio algoritmo. Qualquer mudança gera chave nova."""
    import hashlib
    import inspect
    global _VERSAO_RECONCILIAR
    if _VERSAO_RECONCILIAR is None:
        _VERSAO_RECONCILIAR=hashlib.sha256(inspect.getsource(_reconciliar_calculo).encode('utf-8')).hexdigest()
    insumos={'algoritmo':_VERSAO_RECONCILIAR,'sha256_trilha':trilha.get('sha256_trilha'),'sha256_fonte':folha['sha256_fonte'],
             'faixas':folha['faixas'],'cabecalho':trilha.get('cabecalho'),'coluna_linha':trilha.get('coluna_linha','linha'),
             'coluna_destino':trilha.get('coluna_destino','triagem'),'selecao':trilha.get('selecao',{})}
    return hashlib.sha256(json.dumps(insumos,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()


_VERSAO_RECONCILIAR=None


def pasta_reconciliacoes(raiz):
    return Path(raiz)/'2. Diagnóstico'/'_Análise das consultas'/'_base'/'reconciliacoes'


def reconciliar(trilha, folha, raiz, cache):
    """Confere a trilha contra a aba física. O resultado de insumos idênticos (chave em `_chave_reconciliacao`) fica em
    `_base/reconciliacoes/` e é reaproveitado (25/11/2026: a mesma reconciliação de 6,16 mi de linhas rodava 3 vezes
    por fechamento). A trilha continua com o SHA-256 conferido em toda execução; só o recálculo idêntico é evitado."""
    if trilha.get('sha256_fonte')!=folha['sha256_fonte']:
        raise ValueError('trilha produzida para outra versão da fonte')
    p=dentro(raiz,trilha['arquivo'])
    if p not in cache:
        cache[p]=hash_arquivo(p)
    if cache[p]!=trilha['sha256_trilha']:
        raise ValueError('trilha de análise alterada')
    memo=pasta_reconciliacoes(raiz)/(_chave_reconciliacao(trilha,folha)+'.json')
    if memo.is_file():
        try:
            dados=json.loads(memo.read_text(encoding='utf-8'))
            if isinstance(dados.get('grupos'),dict):
                contar('reconciliacoes_reaproveitadas')
                return dados['grupos']
        except (OSError,ValueError):
            pass
    grupos=_reconciliar_calculo(trilha,folha,p)
    contar('reconciliacoes_calculadas')
    try:
        memo.parent.mkdir(parents=True,exist_ok=True)
        tmp=memo.with_name(memo.name+'.tmp')
        tmp.write_text(json.dumps({'grupos':grupos},ensure_ascii=False),encoding='utf-8')
        tmp.replace(memo)
    except OSError:
        pass
    return grupos



def _reconciliar_calculo(trilha, folha, p):
    import duckdb
    def col(nome):
        return '"'+nome.replace('"','""')+'"'
    con=duckdb.connect()
    try:
        con.execute("set threads=1")
        con.execute("set memory_limit='256MB'")
        con.read_parquet(str(p)).create_view('trilha')
        origem=col(trilha.get('coluna_linha','linha'))
        destino=col(trilha.get('coluna_destino','triagem'))
        where=''
        valores=[]
        for coluna,valor in trilha.get('selecao',{}).items():
            where+=(' and ' if where else ' where ')+col(coluna)+' = ?'
            valores.append(valor)
        con.execute('create temp table prova as select try_cast('+origem+' as bigint) linha, nullif(trim(cast('+destino+
                    ' as varchar)),\'\') destino from trilha'+where,valores)
        total,ids,dests=con.execute('select count(*),count(distinct linha),count(destino) from prova').fetchall()[0]
        if total!=ids or total!=dests:
            raise ValueError('linha repetida, inválida ou sem destinação')
        cab=trilha.get('cabecalho')
        if not isinstance(cab,int) or not any(a<=cab<=b for a,b in folha['faixas']):
            raise ValueError('cabeçalho sem correspondência na aba')
        esperadas=qtd_faixas(folha['faixas'])-1
        if esperadas!=total:
            raise ValueError(f'{total} linhas destinadas para {esperadas} linhas de conteúdo')
        con.execute('create temp table faixas (a bigint,b bigint)')
        con.executemany('insert into faixas values (?,?)',folha['faixas'])
        fora=con.execute('select count(*) from prova p where linha=? or not exists '
                         '(select 1 from faixas where p.linha between a and b)',[cab]).fetchall()[0][0]
        if fora:raise ValueError(f'{fora} linha(s) sem correspondente na origem')
        return {str(a):b for a,b in con.execute('select destino,count(*) from prova group by 1').fetchall()}
    finally:
        con.close()


def verificar(raiz,d,recibo,config):
    trilhas={}
    for t in config:
        chave=(dentro(raiz,t['fonte']),t['aba'])
        if chave in trilhas:raise ValueError(f'trilha duplicada para {chave}')
        trilhas[chave]=t
    cache={}
    resultado={'fontes':len(recibo['fontes']),'abas':0,'linhas_com_conteudo':0,'linhas_com_destino_comprovado':0,
               'falhas_leitura':recibo['falhas'],'trilhas':[],'abas_sem_trilha':[]}
    for rel,reg in recibo['fontes'].items():
        origem_conferida=any((canonico(d/rel),nome) in trilhas for nome in reg['abas'])
        candidatas_derivadas=[]
        for nome,folha in reg['abas'].items():
            resultado['abas']+=1
            resultado['linhas_com_conteudo']+=folha['linhas_com_conteudo']
            if not folha['linhas_com_conteudo']:continue
            t=trilhas.pop((canonico(d/rel),nome),None)
            item={'fonte':rel,'aba':nome,'linhas_com_conteudo':folha['linhas_com_conteudo']}
            if t:
                try:
                    grupos=reconciliar(t,folha,raiz,cache)
                    item.update(grupos=grupos,trilha=t['arquivo'],sha256_trilha=t['sha256_trilha'])
                    resultado['linhas_com_destino_comprovado']+=sum(grupos.values())
                    resultado['trilhas'].append(item)
                    continue
                except Exception as exc:
                    item['erro']=str(exc)
            if origem_conferida and not t and folha.get('parte') and not nome.lower().startswith(('base','planilha')):
                candidatas_derivadas.append((item,folha['parte']))
            else:resultado['abas_sem_trilha'].append(item)
        if candidatas_derivadas:
            # A dinâmica é uma vista da mesma base. Conferir a origem por linha e registrar também a leitura física da vista.
            bases_ok=[x['aba'] for x in resultado['trilhas'] if x['fonte']==rel]
            with ZipFile(d/rel) as z:
                nomes=set(z.namelist())
                for item,parte in candidatas_derivadas:
                    origens=origens_dinamicas(z,parte,nomes) if bases_ok else set()
                    if origens and origens.issubset(bases_ok):
                        resultado.setdefault('dinamicas_com_base_conferida',[]).append(dict(item,bases_conferidas=sorted(origens)))
                    else:resultado['abas_sem_trilha'].append(item)
    for (p,nome) in trilhas:
        resultado['abas_sem_trilha'].append({'fonte':str(p),'aba':nome,'erro':'origem da trilha ausente'})
    resultado['completa']=bool(resultado['abas']) and not (resultado['falhas_leitura'] or resultado['abas_sem_trilha'])
    return resultado


def aplicar(spec,raiz,saida,pacote,ctx,cobertura):
    cfg=spec.get('descoberta_consultas') or {}
    d=dentro(raiz,cfg.get('pasta','2. Diagnóstico'))
    suporte=saida/'linhas integrais'
    extras=[Path(v['arquivo']) for v in ctx.fontes.values()]
    ncm=None
    erro_ncm=None
    fontes_ncm=any(any(d.glob(c+' - *.xlsx')) for c in ('010','011','017'))
    if fontes_ncm:
        try:
            from revisao_ncm import executar
            from verificacao import insumos_por_codigos, memo_funcao
            # memorizada pelo SHA-256 dos insumos (000, exceções, 010/011/017, 036) e das saídas
            ncm=memo_funcao('revisao_ncm',insumos_por_codigos(d,('000','010','011','017','036'),[d/'Exceções por Item.xlsx']),
                            [],suporte,lambda: executar(d,suporte),
                            ('Revisão NCM - linhas.parquet','Revisão da tributação por NCM e exceções.xlsx','revisao-ncm.json'))
            memoria=pacote/ncm['planilha']
            shutil.copyfile(suporte/ncm['planilha'],memoria)
            ncm['planilha_cliente']=memoria.relative_to(raiz).as_posix()
            ncm['sha256_planilha']=hash_arquivo(memoria)
            ncm['sha256_linhas']=hash_arquivo(suporte/ncm['linhas'])
        except Exception as exc:
            erro_ncm=str(exc)
    if fontes_ncm:
        from frentes_itens import executar as rodar_frentes, FRENTES
        try:
            if not ncm:raise ValueError(erro_ncm)
            from verificacao import insumos_por_codigos, memo_funcao
            insumos_frentes = insumos_por_codigos(
                d, ('010', '011', '017'), [suporte / 'Revisão NCM - linhas.parquet'],
                subpastas=('ICMS E IPI', 'consultas vazias'),
            )
            frentes=memo_funcao('frentes_itens',insumos_frentes,
                                [],suporte,lambda: rodar_frentes(d,suporte),
                                ['Frentes obrigatórias 010 011 017.xlsx','frentes-itens.json']+[k+'.parquet' for k in FRENTES])
        except Exception as exc:
            frentes={k:dict(consulta=v[0],titulo=v[1],estado='pendente de execução',erro=str(exc)) for k,v in FRENTES.items()}
        livro=suporte/'Frentes obrigatórias 010 011 017.xlsx'
        if ncm and livro.exists() and any(r.get('universo') for r in frentes.values()):
            shutil.copyfile(livro,pacote/livro.name)
            for k,r in frentes.items():
                r['planilha_cliente']=(pacote/livro.name).relative_to(raiz).as_posix()
                if r.get('detalhe'):
                    r['trilha_cliente']=(suporte/r['detalhe']).relative_to(raiz).as_posix()
                    r['sha256_trilha']=hash_arquivo(suporte/r['detalhe'])
        incorporar_documentos(raiz,d,suporte,pacote,frentes,cobertura,extras,spec.get('parametros_uf'))
        for k,r in frentes.items():
            if r.get('estado')!='triagem executada':
                cobertura['cobertura']='cobertura_incompleta'
                cobertura['pendencias'].append(dict(tipo='FRENTE_DE_ITENS',chave=k,mensagem=f"{k}: {r.get('erro','sem resultado')}"))
        cobertura['frentes_itens']=frentes
    try:
        recibo=varrer(d,suporte,extras=extras,subpastas=cfg.get('subpastas',[]))
        trilhas=list(spec.get('triagens_por_linha',[]))
        for rel in spec.get('arquivos_triagem_por_linha',[]):
            trilhas.extend(json.loads(dentro(raiz,rel).read_text(encoding='utf-8-sig')))
        if ncm:
            import duckdb
            arq=suporte/ncm['linhas']
            c=duckdb.connect()
            try:
                c.read_parquet(str(arq)).create_view('dados')
                partes=c.execute('select distinct origem,arquivo,aba from dados').fetchall()
            finally:
                c.close()
            for orig,arquivo,aba in partes:
                candidatos=[(rel,v) for rel,v in recibo['fontes'].items() if Path(rel).name==arquivo and aba in v['abas']]
                if len(candidatos)!=1:continue
                rel,reg=candidatos[0]
                fonte=(d/rel).relative_to(raiz).as_posix()
                trilhas=[t for t in trilhas if not (t['fonte']==fonte and t['aba']==aba)]
                trilhas.append(dict(fonte=fonte,aba=aba,cabecalho=1,arquivo=arq.relative_to(raiz).as_posix(),
                    coluna_destino='destino',selecao={'origem':orig,'arquivo':arquivo,'aba':aba},
                    sha256_fonte=reg['sha256'],sha256_trilha=ncm['sha256_linhas']))
        resultado=verificar(raiz,d,recibo,trilhas)
    except Exception as exc:
        resultado={'completa':False,'erro':str(exc)}
    if ncm:
        cobertura['revisao_ncm']={k:v for k,v in ncm.items() if k!='resumo_50_70'}
    if erro_ncm:
        resultado['completa']=False
        resultado['erro']='Revisão por NCM: '+erro_ncm
    arq=pacote/'cobertura_de_linhas.json'
    gravar(arq,resultado)
    cobertura['cobertura_de_linhas']={k:v for k,v in resultado.items() if k not in ('abas_sem_trilha','falhas_leitura','trilhas')}
    cobertura['cobertura_de_linhas'].update(arquivo=arq.name,sha256=hash_arquivo(arq),
        abas_sem_trilha=len(resultado.get('abas_sem_trilha',[])),falhas_leitura=len(resultado.get('falhas_leitura',[])))
    if not resultado['completa']:
        cobertura['cobertura']='cobertura_incompleta'
        msg=resultado.get('erro') or (f"{len(resultado['falhas_leitura'])} falha(s) de leitura e "
               f"{len(resultado['abas_sem_trilha'])} aba(s) com linhas sem destinação comprovada; ver {arq.name}.")
        cobertura['pendencias'].append(dict(tipo='COBERTURA_DE_LINHAS',chave='linhas',mensagem=msg))
    return cobertura
