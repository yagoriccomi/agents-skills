"""Atualiza somente a simulação da aba nativa da 011. Preserva tabelas dinâmicas, caches, vínculos e outras abas."""
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import json
import os
import shutil
import tempfile
import uuid
from zipfile import ZipFile
from lxml import etree as ET
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import openpyxl
from linhas_consultas import abas, hash_arquivo
from st_periodos import ABA, gerar, carregar_tabela, formula_excel

def aplicar(arquivo,meses,tabela=None):
    if not meses or any(not m['aliquota'] for m in meses.values()):raise ValueError('Há competências sem taxa comprovada')
    if arquivo.with_name('~$'+arquivo.name).exists():raise ValueError('011 aberta no Excel')
    tabela=tabela if tabela is not None else carregar_tabela()
    ufs={u for m in meses.values() for u in m.get('ufs') or ['RJ']}
    marco=next((m for k,m in meses.items() if m['criterio'].startswith('Base até dia')),None)
    if formula_excel(tabela,ufs,14,marco) is None:raise ValueError('UFs da 011 sem sequência única de alíquotas: preencher a simulação manualmente')
    sha=hash_arquivo(arquivo)
    wb=openpyxl.load_workbook(arquivo,read_only=True,data_only=False)
    try:
        ws=wb[ABA]
        nossa=ws['M13'].value=='Alíquota modal por período (sem FECP)'
        if nossa:
            anteriores={i: r[12] for i,r in enumerate(ws.values,1) if len(r)>12}
            if not all(isinstance(anteriores.get(m['linha']),str) and anteriores[m['linha']].startswith('=IF(A') for m in meses.values()):
                raise ValueError('Taxas editadas na 011. Memória atualizada disponível ao lado do diagnóstico.')
            if not marco or all(str(marco['aliquota']) in anteriores[m['linha']] and marco['base'] in anteriores[m['linha']] for m in meses.values()):return 'já preenchida'
        e12=ws['E12'].value
        if isinstance(e12,(int,float)) and not nossa and ws['M13'].value is None:
            # Layout do BAT com a alíquota da UF numa célula única (E12). Basta conferir: se todas as competências têm a
            # mesma taxa modal, a simulação já está certa e a 011 não é regravada.
            if all(abs(float(m['aliquota'])-float(e12))<1e-10 for m in meses.values()):return 'já conforme: alíquota única da UF na simulação'
            raise ValueError(f'Alíquota da simulação (E12 = {e12}) diverge da alíquota modal por competência: ajustar a 011 ou usar a memória ao lado do diagnóstico')
        if e12 is not None or (ws['M13'].value is not None and not nossa):raise ValueError('Valor manual na simulação a preservar')
        if ws['E13'].value!='ICMS se devido fosse':raise ValueError('Layout da dinâmica não reconhecido')
    finally:wb.close()
    parte=next(x[1] for x in abas(arquivo) if x[0]==ABA)
    with tempfile.TemporaryDirectory() as td:
        pronto=Path(td)/arquivo.name
        with ZipFile(arquivo) as z,ZipFile(pronto,'w',allowZip64=True) as dest:
            for member in z.infolist():
                if member.filename not in (parte,'xl/workbook.xml'):
                    with z.open(member) as a,dest.open(member,'w') as b:shutil.copyfileobj(a,b,1024*1024)
                    continue
                raiz=ET.fromstring(z.read(member))
                ns=raiz.nsmap[None];q=lambda n:'{'+ns+'}'+n
                if member.filename=='xl/workbook.xml':
                    calc=raiz.find(q('calcPr'))
                    if calc is None:calc=ET.SubElement(raiz,q('calcPr'))
                    calc.set('fullCalcOnLoad','1')
                else:
                    linhas={int(r.get('r')):r for r in raiz.find(q('sheetData'))}
                    def cel(i,col,style=None):
                        row=linhas[i];c=row.find(q('c')+"[@r='"+col+str(i)+"']")
                        if c is None:
                            c=ET.SubElement(row,q('c'),r=col+str(i))
                            if style:c.set('s',style)
                        for ch in list(c):c.remove(ch)
                        c.attrib.pop('t',None)
                        return c
                    def texto(i,col,v):
                        c=cel(i,col);c.set('t','inlineStr');ET.SubElement(ET.SubElement(c,q('is')),q('t')).text=v
                    def formula(i,col,fx,num,style=None):
                        c=cel(i,col,style);ET.SubElement(c,q('f')).text=fx;ET.SubElement(c,q('v')).text=str(num)
                    texto(4,'A','Simulação com a alíquota modal por competência. Conferir a alíquota do produto e o ICMS-ST suportado nas entradas.')
                    texto(11,'E','Alíquota por competência na coluna M')
                    texto(13,'M','Alíquota modal por período (sem FECP)')
                    dim=raiz.find(q('dimension'))
                    if dim is not None:dim.set('ref','A1:M'+str(max(linhas)))
                    style=linhas[14].find(q('c')+"[@r='G14']").get('s')
                    for mes,m in meses.items():
                        i=m['linha'];ali=Decimal(m['aliquota']);base=Decimal(m['base'])
                        fx=formula_excel(tabela,ufs,i,marco)
                        formula(i,'M',fx,ali,style);formula(i,'E',f'B{i}*M{i}',ali*base)
                    # Uma fórmula com valor em cache anterior poderia exibir zero em leitores sem recálculo.
                    # Conserva as fórmulas e remove os caches dependentes. O Excel recalcula ao abrir.
                    for i,row in linhas.items():
                        if i<14:continue
                        for c in row:
                            ref=c.get('r','')
                            if ref.startswith(('I','J','K')) or (ref.startswith('E') and i>max(x['linha'] for x in meses.values())):
                                v=c.find(q('v'))
                                if v is not None and c.find(q('f')) is not None:c.remove(v)
                dest.writestr(member,ET.tostring(raiz,encoding='utf-8'))
        with ZipFile(arquivo) as z,ZipFile(pronto) as v:
            if v.testzip() or z.namelist()!=v.namelist():raise ValueError('Integridade do arquivo de saída')
            for x in z.infolist():
                if x.filename not in (parte,'xl/workbook.xml') and (x.CRC,x.file_size)!=(v.getinfo(x.filename).CRC,v.getinfo(x.filename).file_size):
                    raise ValueError('Outra parte da pasta foi alterada')
        wb=openpyxl.load_workbook(pronto,read_only=True,data_only=True)
        try:
            valores={i:r[12] for i,r in enumerate(wb[ABA].values,1) if len(r)>12}
            if any(abs(float(v['aliquota'])-valores[v['linha']])>1e-10 for v in meses.values()):raise ValueError('Taxa persistida diverge')
        finally:wb.close()
        if hash_arquivo(arquivo)!=sha:raise ValueError('A consulta mudou durante a conferência')
        bak=arquivo.parent/'BAK'/(arquivo.name+'.'+sha[:16]+'.antes-aliquotas.bak')
        bak.parent.mkdir(exist_ok=True)
        if not bak.exists():shutil.copyfile(arquivo,bak)
        if hash_arquivo(bak)!=sha:raise ValueError('Cópia de segurança divergente')
        tmp=arquivo.with_name('.'+uuid.uuid4().hex+'.tmp')
        try:
            shutil.copyfile(pronto,tmp)
            if hash_arquivo(tmp)!=hash_arquivo(pronto) or hash_arquivo(arquivo)!=sha:raise ValueError('Arquivo mudou durante a publicação')
            os.replace(tmp,arquivo)
        finally:tmp.unlink(missing_ok=True)
    return str(bak)

if __name__=='__main__':
    import sys
    d=Path(sys.argv[1]);out=d/'_Análise das consultas/montagem/linhas integrais'
    st=gerar(d,out,json.loads((out/'leitura-f100.json').read_text(encoding='utf8')))
    print(st['preenchidas'],st['competencias'])
    for nome,meses in st['por_arquivo'].items():
        print(meses.get('202403'))
        print(aplicar(d/nome,meses))
