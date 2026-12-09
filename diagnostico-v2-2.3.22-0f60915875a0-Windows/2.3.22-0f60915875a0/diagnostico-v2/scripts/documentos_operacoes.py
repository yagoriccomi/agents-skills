"""Recupera o documento de alienação diretamente da EFD e confronta o débito com o da 011."""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import duckdb
import openpyxl
from revisao_ncm import aba

def num(x):return Decimal((x or '0').replace(',','.'))
def executar(d,out,efd):
    c=duckdb.connect()
    c.read_parquet(str(out/'011_CFOP.parquet')).create_view('cfops')
    candidatos=c.execute("select strftime(dia,'%Y%m'),cnpj,cfop,valor,coalesce(pis,0),coalesce(cofins,0),item,linha from cfops where cfop in ('5551','6551','7551')").fetchall()
    fiscal=defaultdict(list)
    pasta=d.parent/'1. Documentos/ReceitaBX'
    meses={r[0] for r in candidatos}
    indice=efd.get('arquivos_por_periodo')
    # caminho relativo a ReceitaBX (subpasta incluída); índice antigo, só com o nome, continua valendo no primeiro nível
    from base_dados import arquivos_sped
    arquivos=sorted({pasta/f for m in meses for f in indice.get(m,[])}) if indice is not None else arquivos_sped(d.parent)
    for p in arquivos:
        with p.open('rb') as f:
            h=f.readline().decode('latin1').strip().split('|')[1:-1]
            if len(h)<10 or h[0]!='0000' or len(h[5])!=8:continue
            mes=h[5][4:]+h[5][2:4]
            if mes not in meses:continue
            filial='';doc=None
            for n,ln in enumerate(f,2):
                if not ln.startswith((b'|C010|',b'|C100|',b'|C170|')):continue
                v=ln.decode('latin1').rstrip().split('|')[1:-1]
                if v[0]=='C010':filial=v[1]
                elif v[0]=='C100':doc=v if v[1]=='1' and v[5] in ('00','01','06','07','08') else None
                elif doc and v[10] in ('5551','6551','7551'):
                    fiscal[(mes,filial,v[10],num(v[6]),num(v[29]),num(v[35]))].append([p.name,n,doc[9],doc[7],doc[8],v[2],v[36] if len(v)>36 else ''])
    w=openpyxl.Workbook();w.remove(w.active)
    itens=[]
    for *k,item,linha in candidatos:
        links=fiscal.get(tuple(k),[])
        for extra in links or [[None]*7]:
            itens.append([*k,item,linha,len(links),*extra])
    aba(w,'Venda de imobilizado',['Competência','CNPJ','CFOP','Valor da operação','PIS','Cofins','Item','Linha na 011','Correspondências','EFD','Linha C170','Data','Número NF','Chave NF-e','Código item','Conta escriturada'],itens)
    c.read_parquet(str(out/'010_POS.parquet')).create_view('pos')
    riscos=c.execute("""select dia,count(*),sum(icms),sum(pis),sum(cofins),sum(icms*(coalesce(pis,0)+coalesce(cofins,0))/nullif(bc,0)),
      count(*) filter(where ind) from pos group by 1 order by 1""").fetchall()
    reducoes=defaultdict(Decimal)
    for x in efd['ajustes']:
        if x[4]=='0':reducoes[x[2],x[3]]+=num(x[5])
    aba(w,'ICMS pós maio de 2023',['Competência','Linhas','ICMS nas entradas','PIS já escriturado','Cofins já escriturada','Exposição proporcional bruta','Linhas coincidentes com risco NCM','Reduções em M110','Reduções em M510'],[list(g)+[reducoes[g[0].strftime('%Y%m'),'M110'],reducoes[g[0].strftime('%Y%m'),'M510']] for g in riscos])
    aba(w,'Validação',['Frente','Falta para o diagnóstico'],[('Ativo','Vincular o bem ao registro patrimonial e à baixa. Conciliar o débito efetivamente recolhido ou compensado antes de quantificar a recuperação.'),
         ('ICMS na base','A exposição usa o ICMS informado no item e as alíquotas efetivas observadas de PIS e Cofins. Retirar linhas já examinadas em outras hipóteses e confrontar escrituração original e retificações antes de apontar risco líquido.')])
    p=out/'Documentos de imobilizado e risco ICMS na base.xlsx'
    tmp=p.with_suffix('.part.xlsx');w.save(tmp);w.close();tmp.replace(p);c.close()
    return dict(planilha=p.name,linhas_de_ativo=len(candidatos),
                debito_ativo_referencia=round(float(sum(x[4]+x[5] for x in candidatos)),2),
                ativos_com_documento=sum(r[8]==1 for r in itens),
                exposicao_bruta=round(sum(r[5] or 0 for r in riscos),2),linhas_sobrepostas=sum(r[6] for r in riscos))
