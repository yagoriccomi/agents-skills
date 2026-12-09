"""Confere as análises previstas independentemente dos achados que o cliente produziu."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import uuid

import openpyxl

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from arquivos_producao import fonte as fonte_cliente
from linhas_consultas import gravar, hash_arquivo
from verificacao import canonico, memo_valor  # resolve uma vez por caminho; contagem memorizada pelo conteúdo
from revisao_ncm import aba
from checklist_evidencias import coletar

ABERTO = 'Pendente de execução'
TRIADO = 'Triagem executada, conclusão fiscal pendente'
SEM_FONTE = 'Fonte ausente, comprovar alternativa ou inaplicabilidade'
PARCIAL = 'Evidência parcial, falta comprovar cobertura do ponto'
ABERTOS = {ABERTO, TRIADO, SEM_FONTE, PARCIAL}
RECORTES_CONHECIDOS = {
    'EnergiaNotas':'ENERGIA_CRED','ICMS020':'TEMA69_CUPOM','PropriaBase':'PROPRIA_BASE',
    'AtivoCIAP':'CIAP_NOTAS','IcmsEntradas':'ICMS_ENTRADAS','RetidoIR':'RET_FONTE',
    'DARF':'DARF_EXCESSO','SaldoPedidos':'PER_SALDO','Selic':'SELIC_IR',
}


def evidencia_parcial(pacote, raiz, achado, hashes):
    if not achado.get('base') or not achado.get('linhas_origem') or not achado.get('calculo',{}).get('descricao'):
        return None
    caminho=canonico(pacote/achado['base'])
    if not caminho.is_relative_to(canonico(pacote)):
        return None
    prova=dict(arquivo=caminho.relative_to(canonico(raiz)).as_posix(),sha256=achado.get('base_sha256'),localizador=achado['id'])
    if fonte_valida(prova,raiz,hashes):
        return prova['arquivo']
    return None


def ler(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def roteiro(p):
    controles = {}
    for n, linha in enumerate(p.read_text(encoding='utf8').splitlines(), 1):
        if not linha.strip() or linha.startswith('#'):
            continue
        chave, codigos, criterio = linha.split('|', 2)
        if chave in controles or not criterio.strip() or not re.fullmatch(r'[A-Z0-9_]+', chave):
            raise ValueError(f'Ponto inválido ou duplicado na linha {n}')
        controles[chave] = (codigos.split(), criterio)
    if not controles:
        raise ValueError('Checklist obrigatório vazio')
    return controles


def fonte_valida(prova, raiz, hashes):
    if not isinstance(prova, dict) or not isinstance(prova.get('arquivo'), str):
        return False
    try:
        arquivo = fonte_cliente(raiz, prova['arquivo'], sha256=prova.get('sha256'))
    except (OSError, ValueError):
        return False
    if not arquivo.is_relative_to(canonico(raiz)) or not arquivo.is_file():
        return False
    if arquivo not in hashes:
        hashes[arquivo] = hash_arquivo(arquivo)
    return hashes[arquivo] == prova.get('sha256') and bool(prova.get('localizador'))


def _contar_aba(p,aba_origem):
    w=openpyxl.load_workbook(p,read_only=True,data_only=False)
    try:
        if aba_origem not in w.sheetnames:
            return None
        ws=w[aba_origem]
        ws.reset_dimensions()
        it=iter(ws.values)
        if not any(next(it,())):
            return None
        return sum(1 for row in it if any(v is not None for v in row))
    finally:
        w.close()


def contar_universo(provas,raiz,cache):
    if not isinstance(provas,list) or not provas:
        return None
    fontes=set()
    for prova in provas:
        if not fonte_valida(prova,raiz,cache):
            return None
        p=fonte_cliente(raiz, prova['arquivo'], sha256=prova.get('sha256'))
        aba_origem=prova['localizador'] if p.suffix.lower() in ('.xlsx','.xlsm') else ''
        chave=(p,aba_origem)
        if chave in fontes:
            return None
        fontes.add(chave)
        if chave in cache:
            continue
        if p.suffix.lower()=='.csv':
            with p.open(encoding='utf-8-sig',newline='') as f:
                linhas=csv.reader(f)
                if not any(next(linhas,())):
                    return None
                cache[chave]=sum(1 for r in linhas if any(v.strip() for v in r))
        elif p.suffix.lower()=='.parquet':
            import pyarrow.parquet as pq
            cache[chave]=pq.ParquetFile(p).metadata.num_rows
        elif p.suffix.lower() in ('.xlsx','.xlsm'):
            # contagem memorizada pelo SHA-256 do conteúdo e pela aba (a mesma aba não é recontada a cada versão)
            n=memo_valor('contagem_aba',[hash_arquivo(p),aba_origem],lambda: _contar_aba(p,aba_origem))
            if n is None:
                return None
            cache[chave]=n
        else:
            return None
    return sum(cache[k] for k in fontes)


def verificar_recibo(chave, recibo, raiz, hashes, presentes, origens):
    if not isinstance(recibo, dict) or recibo.get('ponto') != chave:
        return None
    if not all(recibo.get(f) for f in ('criterio','resultado','origens','evidencias')):
        return None
    if not isinstance(recibo['origens'],list) or not set(origens).intersection(recibo['origens']):
        return None
    if not presentes.issubset(recibo['origens']) or not all(fonte_valida(p,raiz,hashes) for p in recibo['evidencias']):
        return None
    # A memória de execução deve identificar este teste, inclusive quando o resultado é zero.
    memoria = recibo.get('memoria', {})
    if not fonte_valida(memoria,raiz,hashes) or Path(memoria['arquivo']).suffix.lower() != '.json':
        return None
    try:
        medido = ler(fonte_cliente(raiz, memoria['arquivo'], sha256=memoria.get('sha256')))['pontos'][chave]
    except (KeyError, TypeError, ValueError, OSError):
        return None
    obrigatorios = ('estado','universo','avaliadas','criterio','resultado','origens')
    if not isinstance(medido,dict) or any(medido.get(k)!=recibo.get(k) for k in obrigatorios):
        return None
    estado = recibo.get('estado')
    if estado == 'inaplicavel' and all(recibo.get(k) and medido.get(k)==recibo[k] for k in ('fato','fundamento')):
        return 'Inaplicável com comprovação'
    if estado not in ('sem_achado','com_achado','pendente_documento'):
        return None
    u, cobertas = recibo.get('universo'), recibo.get('avaliadas')
    if type(u) is not int or type(cobertas) is not int or u < 0 or cobertas != u:
        return None
    if contar_universo(medido.get('fontes_universo'),raiz,hashes)!=u:
        return None
    if estado == 'pendente_documento' and not (recibo.get('documento') and recibo.get('trabalho_local_esgotado') is True):
        return None
    return {'sem_achado':'Executada sem achado','com_achado':'Executada com achado','pendente_documento':'Executada, depende de documento'}[estado]


PREFIXO_APOIO = 'AP_'


def codigos_presentes(cob, spec, fis):
    """Códigos de consulta que contam como presentes nas origens dos pontos: consultas da cobertura, descoberta na
    pasta, chaves de `spec.consultas` e qualquer arquivo citado em cobertura_de_linhas.json (trilhas, abas sem trilha e
    falhas de leitura). Como linhas_consultas.py inventaria também a subpasta "consultas vazias", consulta vazia conta
    como presente: o ponto que depende dela fica "Pendente de execução" (e se resolve com o recibo de inaplicabilidade
    ou sem achado), nunca "Fonte ausente"."""
    presentes = {x['codigo'] for x in cob.get('consultas', [])} | set(cob.get('descoberta', {}).get('codigos_encontrados', []))
    presentes.update(spec.get('consultas', {}))
    for x in fis.get('trilhas', []) + fis.get('abas_sem_trilha', []) + fis.get('falhas_leitura', []):
        if not isinstance(x, dict):
            x = {'fonte': str(x)}
        m = re.match(r'^([0-9]{3})\b', Path(x.get('fonte', '')).name)
        if m:
            presentes.add(m[1])
    return presentes


def pontos_de_roteiro(codigos, mapeados):
    """Consulta sem pontos no roteiro comum abre ROTEIRO_<código>. Só uma derivação demonstrada pode vinculá-lo.
    Papel de apoio (AO05) declarado
    com o prefixo AP_ em `spec.consultas` (papel produzido por rotina ou analista, não consulta do MA) não gera ponto de
    roteiro: sustenta achados, mas não tem análise obrigatória própria."""
    return {'ROTEIRO_' + c: ([c], 'Identificar e cadastrar as análises desta consulta no roteiro comum.')
            for c in sorted(set(codigos) - set(mapeados)) if not str(c).startswith(PREFIXO_APOIO)}


def _cobertura_derivada(codigo, controles, spec, cob, fis, raiz, hashes, validados):
    """A aba herda somente a cobertura comprovada na mesma fonte, nunca a do arquivo inteiro."""
    partes = re.fullmatch(r'(\d{3})_(\d{3})',codigo)
    if not partes:
        return None
    pai,aba_base = partes.groups()
    if not any(pai in origens for origens,_ in controles.values()):
        return None
    try:
        consulta = spec['consultas'][codigo]
        arquivo = fonte_cliente(raiz,consulta['arquivo'])
        if (consulta['aba_base']!=aba_base or not arquivo.name.startswith(pai+' - ')
                or arquivo.suffix.lower() not in ('.xlsx','.xlsm')
                or not any(v['codigo']==pai for v in cob['consultas'])):
            return None
        leitura, = [v for v in cob['consultas'] if v['codigo']==codigo]
        if leitura['estado']!='lida':
            return None
        trilha, = [t for t in fis['trilhas'] if t['aba']==aba_base and
                   fonte_cliente(raiz,Path('2. Diagnóstico')/t['fonte'])==arquivo]
        prova = dict(arquivo=trilha['trilha'],sha256=trilha['sha256_trilha'],localizador=aba_base)
        if not fonte_valida(prova,raiz,hashes):
            return None
        # A trilha já conciliada pelo motor deve apontar para esta versão da aba.
        declaracao, = [t for rel in spec['arquivos_triagem_por_linha'] for t in ler(fonte_cliente(raiz,rel))
                       if t['aba']==aba_base and fonte_cliente(raiz,t['fonte'])==arquivo]
        if (declaracao['sha256_fonte']!=hashes[arquivo] or declaracao['sha256_trilha']!=prova['sha256']
                or fonte_cliente(raiz,declaracao['arquivo'])!=fonte_cliente(raiz,prova['arquivo'])):
            return None
        frentes = {'FRENTE_'+f['chave'] for f in cob['frentes'] if f.get('consulta')==codigo
                   and (f.get('origem') or {}).get('tipo')!='achado'}
        declaradas = {'FRENTE_'+f['chave'] for f in spec['frentes'] if f.get('consulta')==codigo}
        if not frentes or frentes!=declaradas or not frentes.issubset(validados):
            return None
        def mesma_fonte(provas):
            return any(p['localizador']==aba_base and p['sha256']==hashes[arquivo]
                       and fonte_cliente(raiz,p['arquivo'],sha256=p['sha256'])==arquivo for p in provas)
        vinculados = []
        for chave in sorted(validados):
            recibo = spec['resultados_checklist'][chave]
            if (chave not in controles and chave not in frentes) or not mesma_fonte(recibo['evidencias']):
                continue
            memoria = recibo['memoria']
            fontes = ler(fonte_cliente(raiz,memoria['arquivo'],sha256=memoria['sha256']))['pontos'][chave]['fontes_universo']
            if mesma_fonte(fontes):
                vinculados.append(chave)
        if not frentes.issubset(vinculados) or not set(controles).intersection(vinculados):
            return None
        # A contagem da aba vem da conferência dos recibos, sem o cabeçalho.
        n = hashes[arquivo,aba_base]
        if (not n or trilha['linhas_com_conteudo']!=n+1 or sum(trilha['grupos'].values())!=n
                or any(type(v) is not int or v<0 for v in trilha['grupos'].values())
                or any(spec['resultados_checklist'][k]['universo']!=n for k in frentes)):
            return None
        import pyarrow.parquet as pq
        if pq.ParquetFile(fonte_cliente(raiz,prova['arquivo'],sha256=prova['sha256'])).metadata.num_rows!=n:
            return None
        return dict(criterio='Conferir a cobertura da aba vinculada à consulta '+pai+'.',
                    estado='Cobertura vinculada',resultado='Pontos comprovados: '+', '.join(vinculados),
                    evidencia=str(consulta['arquivo'])+' · '+aba_base,universo=n,avaliadas=n,
                    hashes={'consulta':hashes[arquivo],'trilha':prova['sha256']},pontos_vinculados=vinculados)
    except (KeyError,TypeError,ValueError,OSError):
        return None


def conferir(reg, catalogo, controles, familias, spec, pacote):
    raiz = Path(reg['raiz_cliente'])
    cob = reg['validacao_cobertura']
    fisico = pacote/'cobertura_de_linhas.json'
    fis = ler(fisico) if fisico.exists() else {}
    presentes = codigos_presentes(cob, spec, fis)
    codigos = set(catalogo['consultas']) | presentes
    mapeados = set().union(*(set(v[0]) for v in controles.values()))
    esperados = dict(controles)
    for frente in cob.get('frentes',[]):
        if (frente.get('origem') or {}).get('tipo') != 'achado' and frente.get('chave') and frente.get('consulta'):
            codigo=frente['consulta']
            esperados['FRENTE_'+frente['chave']]=([codigo],frente.get('titulo') or frente['chave'])
            codigos.add(codigo)
            presentes.add(codigo)
    esperados.update(pontos_de_roteiro(codigos, mapeados))
    recibos = spec.get('resultados_checklist',{})
    itens = cob.get('frentes_itens',{})
    ncm = cob.get('revisao_ncm',{})
    fids = {x['id']:x for x in cob.get('investigacao',{}).get('familias',[])}
    outras = {f['id']:f for f in familias['familias']}
    hashes = {}
    validados = set()
    linhas = []
    provas_carta = {v['id']:v for v in reg.get('achados',[])}
    cortes={}
    conferencias=coletar(reg,pacote,PARCIAL,TRIADO)
    for achado in provas_carta.values():
        ponto = achado.get('ponto_checklist') or RECORTES_CONHECIDOS.get(achado['id'])
        if ponto in esperados:
            arquivo=evidencia_parcial(pacote,raiz,achado,hashes)
            if arquivo:
                cortes.setdefault(ponto,[]).append((arquivo,achado))
    for chave,(origens,criterio) in esperados.items():
        base = set(origens) & presentes
        estado = ABERTO if base else SEM_FONTE
        resultado = evidencia = ''
        universo = avaliadas = None
        if chave in cortes:
            estado=PARCIAL
            evidencia=' | '.join(arquivo for arquivo,_ in cortes[chave])
            resultado=' | '.join(f"{len(a['linhas_origem'])} linhas no recorte. {a['calculo']['descricao']}" for _,a in cortes[chave])
        r = itens.get(chave,{})
        codigo = r.get('consulta')
        esperado = (ncm.get('controle') or {}).get({'010':'037','011':'047','017':'865'}.get(codigo))
        if r.get('estado')=='triagem executada' and codigo in origens and type(esperado) is int and esperado>0:
            prova = dict(arquivo=r.get('trilha_cliente',''),sha256=r.get('sha256_trilha'),localizador=chave)
            if (r.get('universo')==esperado and type(r.get('candidatas')) is int and type(r.get('demais')) is int
                    and min(r['candidatas'],r['demais'])>=0 and r['candidatas']+r['demais']==esperado and fonte_valida(prova,raiz,hashes)):
                import pyarrow.parquet as pq
                if pq.ParquetFile(fonte_cliente(raiz, prova['arquivo'], sha256=prova.get('sha256'))).metadata.num_rows==r['candidatas']:
                    universo = avaliadas = esperado
                    estado = TRIADO if r['candidatas'] else 'Executada sem ocorrência no critério'
                    resultado = f"{r['candidatas']} linhas selecionadas. {r['condicao']}"
                    evidencia = r.get('planilha_cliente','')+' · '+chave
        if chave=='NCM_EXCECOES' and ncm.get('planilha_cliente') and ncm.get('sha256_planilha'):
            prova=dict(arquivo=ncm['planilha_cliente'],sha256=ncm['sha256_planilha'],localizador='Todas as exceções')
            if fonte_valida(prova,raiz,hashes):
                universo=avaliadas=sum(ncm['controle'].values())
                estado=TRIADO if any('branco' in k or 'conflit' in k.lower() for k in ncm['situacoes_excecoes']) else 'Executada com conferência'
                resultado=str(ncm['situacoes_excecoes']);evidencia=prova['arquivo']
        if chave=='011_ATIVO':
            r=itens.get('011_CFOP',{}).get('documentos_operacoes',{})
            if (r.get('planilha_cliente') and fonte_cliente(raiz, r['planilha_cliente']).is_file()
                    and any(v['ponto']=='011_CFOP' and v['estado'] not in (ABERTO,SEM_FONTE,PARCIAL) for v in linhas)):
                universo=avaliadas=r['linhas_de_ativo']
                estado=TRIADO if universo else 'Executada sem ocorrência no critério'
                resultado=f"{r['ativos_com_documento']} linhas com documento individualizado. Conferir a baixa patrimonial."
                evidencia=r['planilha_cliente']+' · Venda de imobilizado'
        if chave=='ISS_BASE' and reg.get('iss',{}).get('avaliacao'):
            aval=reg['iss']
            arq=fonte_cliente(raiz, aval['avaliacao'])
            if arq.is_relative_to(canonico(raiz)) and arq.is_file():
                prova=ler(arq)
                periodos=prova.get('periodos',[])
                serie=prova.get('competencias_efd',[])
                if (serie and {str(m).replace('-','') for m in serie}=={v['competencia'].replace('-','') for v in periodos} and len(serie)==len(periodos)
                        and prova.get('entradas_hash')==aval['entradas_hash'] and prova.get('totais')==aval['totais']
                        and all(v.get('resultado') and (v.get('justificativa') or v.get('dado_faltante')
                                or v.get('resultado')=='APURADO') for v in periodos)):
                    universo=avaliadas=len(serie)
                    estados=Counter(v['resultado'] for v in periodos)
                    estado=TRIADO if any('PEND' in e for e in estados) else 'Executada por competência'
                    resultado=' · '.join(f'{n} {e}' for e,n in estados.items())
                    evidencia=aval['avaliacao']
        if chave in conferencias:
            prova=conferencias[chave]
            estado=prova['estado']
            universo,avaliadas=prova['universo'],prova['avaliadas']
            evidencia,resultado=prova['evidencia'],prova['resultado']
        recibo=recibos.get(chave)
        verificado=verificar_recibo(chave,recibo,raiz,hashes,base,origens)
        if verificado:
            if recibo['estado']!='inaplicavel' and not chave.startswith('ROTEIRO_'):
                validados.add(chave)
            estado=verificado;resultado=recibo['resultado']
            evidencia=' | '.join(p['arquivo']+' · '+str(p['localizador']) for p in recibo['evidencias'])
            universo=recibo.get('universo');avaliadas=recibo.get('avaliadas')
        elif recibo:
            estado=ABERTO;resultado='O recibo não comprovou este ponto nas fontes indicadas.'
        if chave.startswith('ROTEIRO_'):
            estado=ABERTO;resultado='Consulta sem pontos definidos no catálogo da rotina.'
        linhas.append(dict(ponto=chave,consultas=origens,criterio=criterio,estado=estado,resultado=resultado,
                           evidencia=evidencia,universo=universo,avaliadas=avaliadas,
                           hashes=conferencias.get(chave,{}).get('hashes',{})))
    for linha in linhas:
        if linha['ponto'].startswith('ROTEIRO_') and linha['consultas'][0] not in catalogo['consultas']:
            vinculo = _cobertura_derivada(linha['consultas'][0],controles,spec,cob,fis,raiz,hashes,validados)
            if vinculo:
                linha.update(vinculo)
    familias_saida=[]
    for fid,definicao in outras.items():
        f=fids.get(fid,{})
        ids=f.get('achados',[])
        estado=f.get('estado',ABERTO)
        if estado=='investigada' and (not ids or any(i not in provas_carta for i in ids)):estado=ABERTO
        if estado=='sem_achado' and not all(f.get('verificacao',{}).get(k) for k in ('criterio','resultado','referencia')):estado=ABERTO
        if estado=='pendente_prova':
            p=f.get('pendente') or {}
            if not all(p.get(k) for k in ('documento','destrava','fontes_lidas','resultado_local')) or p.get('trabalho_local_esgotado') is not True:
                estado=ABERTO
        if estado=='inaplicavel' and not f.get('motivo'):
            estado=ABERTO
        if estado not in ('investigada','sem_achado','inaplicavel','pendente_prova'):
            estado=ABERTO
        familias_saida.append(dict(id=fid,titulo=definicao['titulo'],estado=estado,achados=ids,
             referencia=f.get('verificacao') or f.get('pendente') or f.get('motivo') or {}))
    por_codigo=[]
    for c in sorted(codigos | mapeados):
        pontos=[v for v in linhas if c in v['consultas']]
        extras={'000':'Processamento de NCM','104':'Pagamentos × PER/DCOMP','105':'Monetização por tributo','106':'Cruzamentos de oportunidade e prazo'}
        por_codigo.append(dict(consulta=c,nome=catalogo['consultas'].get(c,{}).get('nome',extras.get(c,c)),
             no_inventario=c in presentes,esperados=len(pontos),estados=dict(Counter(x['estado'] for x in pontos))))
    abertos=[p['ponto'] for p in linhas if p['estado'] in ABERTOS]
    return dict(versao=1,consultas=por_codigo,pontos=linhas,familias=familias_saida,abertos=abertos,
                completo=not abertos and all(f['estado']!=ABERTO for f in familias_saida),
                contagem=dict(Counter(p['estado'] for p in linhas)))


def publicar(reg,spec,pacote,destino,ref):
    controles=roteiro(ref/'checklist_pontos.txt')
    a=conferir(reg,ler(ref/'catalogo_consultas.json'),controles,ler(ref/'familias_oportunidades.json'),spec,pacote)
    destino.mkdir(parents=True,exist_ok=True)
    a['versao_diagnostico']=reg['versao_analise']
    a['sha256_roteiro']=hash_arquivo(ref/'checklist_pontos.txt')
    previstas=ler(ref/'checklist_fontes.json')
    a['fontes_do_roteiro']={nome:hashlib.sha256((ref/nome).read_text(encoding='utf-8-sig').encode('utf-8')).hexdigest() for nome in previstas}
    a['roteiro_a_revisar']=[nome for nome in previstas if a['fontes_do_roteiro'][nome]!=previstas[nome]]
    if a['roteiro_a_revisar']:
        a['completo']=False
        a['abertos'].append('RECONCILIAR_ROTEIRO')
    w=openpyxl.Workbook();w.remove(w.active)
    aba(w,'Todas as consultas',['Consulta','Descrição','Consta do inventário','Pontos previstos','Situação das análises'],[
      [x['consulta'],x['nome'],'Sim' if x['no_inventario'] else 'Não',x['esperados'],', '.join(str(q)+' '+k for k,q in x['estados'].items())] for x in a['consultas']])
    aba(w,'Ponto a ponto',['Consulta(s)','Identificador','Análise obrigatória','Situação','Universo','Avaliadas','Resultado','Evidência'],[
      [', '.join(x['consultas']),x['ponto'],x['criterio'],x['estado'],x['universo'],x['avaliadas'],x['resultado'],x['evidencia']] for x in a['pontos']])
    aba(w,'Famílias do diagnóstico',['Família','Pergunta fiscal','Estado registrado','Achados','Verificação do diagnóstico'],[
      [x['id'],x['titulo'],x['estado'],', '.join(x['achados']),json.dumps(x['referencia'],ensure_ascii=False)] for x in a['familias']])
    if a['roteiro_a_revisar']:
        aba(w,'Alterações do roteiro',['Fonte alterada','Providência'],[[nome,'Conciliar os pontos com esta versão das regras.'] for nome in a['roteiro_a_revisar']])
    p=destino/'Checklist de execução por consulta.xlsx'
    tmp=p.with_name(uuid.uuid4().hex+'.xlsx')
    try:
        w.save(tmp)
        tmp.replace(p)
    finally:
        w.close()
        tmp.unlink(missing_ok=True)
    a['planilha']=p.resolve().relative_to(Path(reg['raiz_cliente']).resolve()).as_posix()
    a['sha256_planilha']=hash_arquivo(p)
    gravar(destino/'checklist_execucao.json',a)
    return a


def incorporar(reg,spec,pacote,ref=None):
    ref=ref or AQUI.parent/'references'
    a=publicar(reg,spec,pacote,pacote,ref)
    c=reg['validacao_cobertura']
    c['checklist_execucao']={k:a[k] for k in ('versao','planilha','sha256_roteiro','contagem','completo','abertos')}
    c['cobertura_do_checklist']['completa']=a['completo'] and c['cobertura_do_checklist']['completa']
    c['cobertura_do_checklist']['pontos_pendentes']=a['abertos']
    if not a['completo']:
        c['cobertura']='cobertura_incompleta'
        c['pendencias'].append(dict(tipo='CHECKLIST_PONTO_A_PONTO',chave='roteiro',mensagem=f"{len(a['abertos'])} pontos com execução, prova ou conclusão pendente. Consulte o checklist por consulta."))
    c['resumo']+='\nChecklist por consulta: '+str(len(a['pontos']))+' pontos. Pendentes: '+str(len(a['abertos']))+'.'
    c['sha256']=hashlib.sha256(json.dumps({k:v for k,v in c.items() if k not in ('sha256','resumo')},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return a


def vincular_carteira(cart, checklist):
    rotulo='Checklist de todas as consultas'
    prova=dict(rotulo=rotulo,arquivo=checklist['planilha'],aba='Ponto a ponto')
    for item in cart['itens']:
        outras=[p for p in item['evidencias'] if p.get('rotulo')!=rotulo]
        item['evidencias']=outras+[prova.copy()]
    cart['checklist_execucao']={k:checklist[k] for k in ('planilha','completo','contagem','abertos')}
    if not checklist['completo']:
        aviso=cart.setdefault('preliminar',{})
        aviso.setdefault('motivo','Cobertura incompleta. Diagnóstico preliminar.')
        prefixo='Checklist ponto a ponto'
        antigas=[p for p in aviso.get('pendencias',[]) if not str(p).startswith(prefixo)]
        aviso['pendencias']=antigas+[f"{prefixo} com {len(checklist['abertos'])} pontos em aberto."]


def anexar_ao_painel(alvo, reg, checklist):
    import carteira_painel as painel
    original=alvo.read_bytes()
    cart=json.loads(original.decode('utf-8-sig'))
    if cart.get('versao_diagnostico')!=reg['versao_analise'] or not cart.get('gerada_automaticamente'):
        raise ValueError('O painel mudou de versão ou foi montado manualmente. O checklist está salvo na conferência.')
    anterior=json.loads(original.decode('utf-8-sig'))
    vincular_carteira(cart,checklist)
    erros,_=painel.validar(cart)
    if erros:
        raise ValueError('Carteira inválida: '+' | '.join(erros[:5]))
    if cart==anterior:
        return
    sig=hashlib.sha256(original).hexdigest()
    backup=alvo.parent/'BAK'/f'carteira.antes-checklist.{sig}.json'
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        with backup.open('xb') as f:
            f.write(original)
    if hash_arquivo(backup)!=sig or hash_arquivo(alvo)!=sig:
        raise ValueError('O painel mudou durante a conferência. Versão nova preservada.')
    gravar(alvo,cart)
    if ler(alvo)!=cart:
        raise IOError('Falha ao reabrir o painel.')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('pacote',type=Path)
    cli.add_argument('--referencias',type=Path,default=AQUI.parent/'references')
    cli.add_argument('--painel',action='store_true')
    args=cli.parse_args()
    pacote=args.pacote.resolve()
    reg=ler(pacote/'achados.json')
    spec=reg['parametros_analise']
    destino=pacote.parent.parent/'conferencias'/pacote.name
    a=publicar(reg,spec,pacote,destino,args.referencias)
    if args.painel:
        from arquivos_producao import carteira
        anexar_ao_painel(carteira(Path(reg['raiz_cliente']) / '2. Diagnóstico'),reg,a)
    print(json.dumps({'consultas':len(a['consultas']),'pontos':len(a['pontos']),'familias':len(a['familias']),'estados':a['contagem'],'planilha':a['planilha']},ensure_ascii=False))
