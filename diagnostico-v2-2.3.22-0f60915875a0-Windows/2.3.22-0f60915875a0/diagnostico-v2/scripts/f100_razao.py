"""Confronta créditos F100 com partidas devedoras do razão. Preserva a referência de cada registro."""
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import json
import sys
import pyarrow.parquet as pq
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))   # CP03: módulos irmãos com python -I
from revisao_ncm import aba

def centavos(c):
    return int(Decimal((c or '0').replace(',','.'))*100)

def executar(raiz,out):
    fonte=out/'F100 EFD - linhas.parquet'
    config=json.loads((out/'leitura-f100.json').read_text(encoding='utf8'))
    entradas=[r for r in (pq.read_table(fonte).to_pylist() if config['f100'] else [])
              if r['operacao']=='0' and (centavos(r['pis']) or centavos(r['cofins']))]
    procuradas=defaultdict(set)
    for r in entradas:
        for campo in ('valor','base_pis','base_cofins'):
            if centavos(r[campo]):
                procuradas[(r['filial'][:8],r['competencia'],r['conta'])].add(centavos(r[campo]))
    codigos={a.encode('latin1') for _,_,a in procuradas}
    encontradas=defaultdict(list)
    totais=Counter();anos=Counter()
    from base_dados import arquivos_sped
    for p in arquivos_sped(raiz,'*SPED-ECD.txt'):
        with p.open('rb') as h:
            cab=h.readline().decode('latin1').strip().split('|')[1:-1]
            if cab[:2]!=['0000','LECD']:continue
            empresa=cab[5][:8];anos[empresa,cab[2][4:]]+=1
            dia=mes=None
            for n,ln in enumerate(h,2):
                if ln.startswith(b'|I200|'):
                    v=ln.split(b'|',6)
                    dia=v[3].decode('ascii')
                    mes=dia[4:]+dia[2:4] if v[5]==b'N' else None
                elif mes and ln.startswith(b'|I250|'):
                    v=ln.split(b'|',9)
                    if v[2] not in codigos or v[5]!=b'D':continue
                    k=(empresa,mes,v[2].decode('latin1'))
                    if k not in procuradas:continue
                    vl=centavos(v[4].decode('ascii'));totais[k]+=vl
                    if vl in procuradas[k]:encontradas[k,vl].append((dia,p.name,n))
    linhas=[];estat=Counter();amts=Counter()
    for r in entradas:
        k=(r['filial'][:8],r['competencia'],r['conta'])
        poss={x for campo in ('valor','base_pis','base_cofins') for x in encontradas.get((k,centavos(r[campo])),[])}
        exatas=[x for x in poss if x[0]==r['data']]
        if r['versao_concorrente'] or anos[k[0],k[1][:4]]>1:estado='Versões concorrentes a conciliar'
        elif not anos[k[0],k[1][:4]]:estado='Ano sem ECD entregue no acervo'
        elif len(exatas)==1:estado='Mesma conta, data e valor em uma partida. Conferir documento'
        elif exatas or poss:estado='Coincidência de valor no mês. Individualizar o documento'
        elif totais[k]:estado='Conta com débitos no mês. Conciliar composição da base'
        else:estado='Sem débito localizado nesta conta e mês. Verificar conta e rateio'
        estat[estado]+=1;amts[estado]+=centavos(r['pis'])+centavos(r['cofins'])
        ref=sorted(exatas or poss)
        linhas.append([r['arquivo'],r['linha'],r['competencia'],r['data'],r['filial'],r['conta'],r['descricao_conta'],r['fornecedor'],
                       r['documento'],centavos(r['valor'])/100,centavos(r['pis'])/100,centavos(r['cofins'])/100,estado,
                       len(ref),ref[0][1] if ref else '',ref[0][2] if ref else None,totais[k]/100])
    w=openpyxl.Workbook();w.remove(w.active)
    aba(w,'F100 x razão',['EFD','Linha F100','Competência','Data','Estabelecimento','Conta','Descrição','Participante','Histórico EFD',
         'Valor da operação','PIS','Cofins','Resultado','Partidas candidatas','ECD da primeira partida','Linha I250','Débitos da conta no mês'],linhas)
    aba(w,'Conferência',['Resultado','Registros','PIS e Cofins escriturados'],[(k,v,amts[k]/100) for k,v in estat.items()])
    dest=out/'F100 - confronto com o razão.xlsx';tmp=dest.with_suffix('.part.xlsx');w.save(tmp);w.close();tmp.replace(dest)
    return {'planilha':dest.name,'efd':config['escrituracoes'],'registros':config['f100'],'com_credito':len(linhas),
            'contribuicoes_centavos':sum(amts.values()),'resultado':dict(estat),'por_situacao_centavos':dict(amts)}

if __name__=='__main__':
    import sys
    print(json.dumps(executar(Path(sys.argv[1]),Path(sys.argv[2])),ensure_ascii=False))
