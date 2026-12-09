"""Reaplica verificações aos papéis do BAT, preservando a distinção entre cobertura e direito ao crédito."""
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import sys
from zipfile import BadZipFile

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))   # CP03: módulos irmãos com python -I
from linhas_consultas import hash_arquivo


def resultado(universo, estado, mensagem, prova):
    return dict(universo=universo, avaliadas=universo, estado=estado, resultado=mensagem, evidencia=prova)


def linhas(ws):
    it=iter(ws.values)
    nomes=next(it,())
    for r in it:
        if any(v is not None for v in r):
            yield dict(zip(nomes,r))


def conciliacao(fonte, tabela, campos):
    """Preserva multiplicidade: duas parcelas iguais precisam existir dos dois lados."""
    def chave(valores):
        return tuple(Decimal(str(v)).quantize(Decimal('0.01')) if isinstance(v,(int,float)) else v for v in valores)
    origem=Counter(chave(r[k] for k in campos.values()) for r in fonte)
    destino=Counter(chave(r[k] for k in campos) for r in tabela)
    return sum((origem-destino).values())+sum((destino-origem).values())


def pagamento(m, wb, caminho, parcial, triado):
    registros=m['consulta_pagamentos']['linhas']
    conferidas=list(linhas(wb['Pagamentos']))
    if not registros or not conferidas:
        return {}
    campos={'Competência':'competencia_mes','DARF':'numero','Código':'codigo','Principal':'principal',
            'Usado em PER/DCOMP':'valor_perdcomp','Saldo após PER/DCOMP':'saldo_apos_perdcomp'}
    delta=conciliacao(registros,conferidas,campos)
    sigilo=sum(r.get('saldo_livre') is None for r in registros)
    prova=caminho+' · Pagamentos e consulta_pagamentos.linhas'
    divergencias=conciliacao(registros,conferidas,{**campos,'Estado':'estado','Saldo oficial (SISTAD)':'saldo_oficial',
                                                  'Saldo livre (SISTAD)':'saldo_livre'})
    return {
        '104_PAGAMENTOS':resultado(len(registros),parcial if delta else 'Executada com conciliação',
            f'{len(conferidas)} linhas na 104. {delta} registros sem par na comparação dos dois sentidos.',prova),
        '104_LIVRE':resultado(len(registros),parcial if divergencias else triado if sigilo else 'Executada com conciliação',
            f'{divergencias} registros sem par. {sigilo} pagamentos sem saldo livre informado na fonte.',prova)}


def monetizacao(m, wb, caminho, parcial, triado):
    tributos=m['tributos']
    janela=m['janela']
    if not tributos or len(set(janela))!=6:
        return {}
    faltas=0
    limites=Counter()
    for t in tributos:
        capacidade=t['capacidade']
        faltas+=Counter(x['competencia'] for x in capacidade)!=Counter(janela)
        for x in capacidade:
            if x.get('capacidade_futura_liquida') is None or x.get('declarado') is None:
                limites['sem valor demonstrado']+=1
            limites[x.get('cobertura') or 'sem cobertura declarada']+=1
    rotas=[{**r,'tributo':t['tributo']} for t in tributos for r in t['rotas']]
    if not rotas:
        return {}
    delta=conciliacao(rotas,linhas(wb['Rotas']),{'Tributo':'tributo','Via':'via','Valor alocado':'valor_alocado',
                                               'Conclusão':'conclusao','Prazo':'prazo'})
    incompletos=any(k not in ('declaração disponível','cobertura completa') and
                    not cobertura_integral(k) for k in limites)
    return {'105_CAPACIDADE':resultado(sum(len(t['capacidade']) for t in tributos),
                parcial if faltas else triado if incompletos else 'Executada com conciliação',
                f'{faltas} grupos com janela divergente. '+', '.join(f'{n} {k}' for k,n in limites.items()),
                caminho+' · Resumo e tributos.capacidade'),
            '105_ROTAS':resultado(len(rotas),parcial if delta else 'Executada com conciliação',
                f'{len(tributos)} grupos. {delta} registros sem par entre a planilha e a memória das vias.',
                caminho+' · Rotas e tributos.rotas')}


def cobertura_integral(texto):
    partes=texto.split(' ',1)[0].split('/')
    return len(partes)==2 and partes[0].isdigit() and int(partes[0])>0 and partes[0]==partes[1]


def energia(arquivo, raiz, triado):
    wb=openpyxl.load_workbook(arquivo,read_only=True,data_only=True)
    try:
        if 'Base' not in wb:
            return {}
        n=sem_c500=sem_con=sem_decisao=0
        classes=Counter()
        for r in linhas(wb['Base']):
            if r.get('Regime da Competência') is None and not r.get('Número Documento'):
                return {}
            if r.get('Existe EFD') not in ('Sim','Não') or r.get('Existe CON') not in ('Sim','Não'):
                return {}
            n+=1
            sem_c500+=r['Existe EFD']=='Não'
            sem_con+=r['Existe CON']=='Não'
            if not r.get('Análise') or not r.get('Regime da Competência'):
                sem_decisao+=1
            classes[r.get('Análise') or 'Sem análise']+=1
    finally:
        wb.close()
    if not n:
        return {}
    prova=arquivo.relative_to(raiz.resolve()).as_posix()+' · Base'
    return {'ENERGIA_C500':resultado(n,triado if sem_c500 or sem_con else 'Executada com conciliação',
                f'{sem_c500} documentos sem registro na EFD ICMS/IPI e {sem_con} sem registro na EFD-Contribuições.',prova),
            'ENERGIA_CRED':resultado(n,triado if sem_decisao or set(classes)!={'Crédito conforme'} else 'Executada com conciliação',
                ' · '.join(f'{n} {nome}' for nome,n in classes.items()),prova)}


def coletar(reg,pacote,parcial,triado):
    raiz=Path(reg['raiz_cliente'])
    d=raiz/'2. Diagnóstico'
    memoria=d/'_Análise das consultas'/'Central'/'monetizacao_tributos.json'
    provas={}
    arquivos_012=[v for rel,v in reg.get('documentos_arquivados',{}).items()
                  if Path(rel).name.startswith('012 - ') and Path(rel).suffix.lower()=='.xlsx']
    if len(arquivos_012)==1:
        versao=arquivos_012[0]
        caminho=(pacote/versao['copia']).resolve()
        if caminho.is_relative_to(pacote.resolve()) and caminho.is_file() and hash_arquivo(caminho)==versao['sha256']:
            try:
                provas.update(energia(caminho,raiz,triado))
            except (BadZipFile,KeyError,OSError,ValueError):
                pass
    if memoria.is_file():
        m=json.loads(memoria.read_text(encoding='utf-8-sig'))
        hash_memoria=hash_arquivo(memoria)
        for codigo,avaliar in [('104',pagamento),('105',monetizacao)]:
            candidatos=list(d.glob(codigo+' - *.xlsx'))
            if len(candidatos)!=1:
                continue
            caminho=candidatos[0]
            try:
                wb=openpyxl.load_workbook(caminho,read_only=True,data_only=True)
            except (BadZipFile,OSError,ValueError):
                continue
            try:
                if str(m.get('cnpj') or 'CNPJ ausente') in str(wb['Resumo']['A1'].value):
                    rel=caminho.relative_to(raiz).as_posix()+' + '+memoria.relative_to(raiz).as_posix()
                    achados=avaliar(m,wb,rel,parcial,triado)
                    hashes={caminho.relative_to(raiz).as_posix():hash_arquivo(caminho),
                            memoria.relative_to(raiz).as_posix():hash_memoria}
                    for a in achados.values():
                        a['hashes']=hashes
                    provas.update(achados)
            except (KeyError,TypeError,ValueError):
                # Outra estrutura do BAT não herda o resultado desta versão.
                continue
            finally:
                wb.close()
    for nome,pontos in [('estoque_abertura.txt',['REG_TRANSICAO','ESTOQUE_F150']),
                        ('conferencia_ecf_dctf_darf.txt',['IRPJ_APURACAO','CSLL_APURACAO']),
                        ('retencoes_efd.json',['RET_FONTE']),('ajustes_bloco_m.txt',['PIS_AJUSTES','COF_AJUSTES'])]:
        for rel,versao in reg.get('documentos_arquivados',{}).items():
            if Path(rel).name!=nome:
                continue
            arquivo=(pacote/versao['copia']).resolve()
            if not arquivo.is_relative_to(pacote.resolve()) or not arquivo.is_file() or hash_arquivo(arquivo)!=versao['sha256']:
                continue
            if arquivo.suffix=='.txt':
                leitura=arquivo.read_text(encoding='utf-8-sig',errors='replace').splitlines()
                trecho=next((l.strip() for l in reversed(leitura) if l.strip()),'')[:300]
            else:
                leitura=json.loads(arquivo.read_text(encoding='utf-8-sig'))
                trecho=f"{len(leitura.get('meses',[]))} competências registradas na memória da EFD."
            if trecho:
                for ponto in pontos:
                    provas[ponto]=resultado(None,parcial,trecho,arquivo.relative_to(raiz.resolve()).as_posix())
    return provas
