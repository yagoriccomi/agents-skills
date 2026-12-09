"""Extrai todos os F100, com a linha da EFD, estabelecimento, conta, participante e natureza."""
import collections
import hashlib
import json
from pathlib import Path
import sys
from decimal import Decimal
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,str(Path(__file__).resolve().parent))


def extrair(raiz,out,tabela=None):
    """tabela: a mesma tabela de alíquotas do confronto (st_periodos.carregar_tabela com os parametros_uf da
    especificação). D22 (460, 2.2.12): sem ela, a transição informada só nos parâmetros (PR em 13/03/2023 e 18/03/2024)
    não tinha base diária lida e o mês ficava "base diária diverge" para sempre."""
    from st_periodos import meses_transicao
    # A base diária de venda com ST só é lida nos meses em que a alíquota modal muda no meio do mês.
    transicao=set(meses_transicao(tabela))
    pasta=raiz/'1. Documentos/ReceitaBX'
    vistos=collections.defaultdict(list)
    rows=[]
    ufs=set()
    marcos=collections.Counter()
    ajustes=[]
    from base_dados import arquivos_sped
    for f in arquivos_sped(raiz):
        nome_rel=f.relative_to(pasta).as_posix()
        with f.open('rb') as h:
            head=h.readline().decode('latin1').strip().split('|')[1:-1]
            if len(head)<10 or head[0]!='0000' or not head[5].isdigit() or len(head[5])!=8 or not head[8].isdigit() or len(head[8])!=14:continue
            pa_ref=head[5][4:]+head[5][2:4];empresa=head[8]
            vistos[empresa,pa_ref].append(nome_rel)
            cad=filial=empresa;partes={};contas={}
            data_venda=None
            # UF só de estabelecimento com movimento (25/11/2026): filial cadastrada no 0140 e sem operação (ex.: aberta e
            # baixada sem vender) gerava "UFs com alíquotas distintas" falso. Conta como movimento a abertura de qualquer
            # bloco por estabelecimento (A010, C010, D010, F010, I010, P010); arquivo sem nenhuma delas vale o 0140 inteiro.
            uf_arq=[];mov=set()
            for n,line in enumerate(h,2):
                marco=pa_ref in transicao and line.startswith((b'|C100|',b'|C170|',b'|C175|'))
                if not marco and not line.startswith((b'|0140|',b'|0150|',b'|0500|',b'|F010|',b'|F100|',b'|M110|',b'|M510|',b'|A010|',b'|C010|',b'|D010|',b'|I010|',b'|P010|')):continue
                r=line.decode('latin1').rstrip('\r\n').split('|')[1:-1]
                if r[0]=='0140':
                    cad=r[3]
                    uf_arq.append((pa_ref,cad,r[4]))
                elif r[0] in ('A010','C010','D010','F010','I010','P010'):
                    if len(r)>1:mov.add(r[1])
                    if r[0]=='F010':filial=r[1]
                elif r[0]=='C100':
                    data_venda=r[9] if r[1]=='1' and r[5] in ('00','01','06','07','08') else None
                elif marco:
                    if not data_venda:continue
                    cfop,cst,base=(r[1],r[10],r[11]) if r[0]=='C175' else (r[10],r[30],r[31])
                    if cfop in ('5405','6404') and cst=='01':
                        marcos[data_venda]+=Decimal((base or '0').replace(',','.'))
                elif r[0] in ('M110','M510'):
                    ajustes.append([nome_rel,n,pa_ref,r[0],*r[1:]])
                elif r[0]=='0150':partes[cad,r[1]]=(r[2],r[4],r[5])
                elif r[0]=='0500' and len(r)>6:contas[r[5]]=r[6]
                else:
                    if r[0]!='F100':continue
                    if len(r)<17:raise ValueError(f'{f.name}, linha {n}: F100 incompleto')
                    nome,cnpj,cpf=partes.get((filial,r[2]),('','',''))
                    rows.append(dict(arquivo=nome_rel,linha=n,competencia=pa_ref,filial=filial,operacao=r[1],participante=r[2],
                      fornecedor=nome,cnpj_fornecedor=cnpj,cpf=cpf,data=r[4],valor=r[5],cst_pis=r[6],base_pis=r[7],pis=r[9],
                      cst_cofins=r[10],base_cofins=r[11],cofins=r[13],natureza=r[14],conta=r[16],descricao_conta=contas.get(r[16],''),
                      documento=r[18] if len(r)>18 else ''))
            ufs.update(x for x in uf_arq if not mov or x[1] in mov)
    if not vistos:raise ValueError('nenhuma EFD-Contribuições identificada pelo registro 0000')
    duplicadas={k for k,v in vistos.items() if len(v)>1}
    for r in rows:
        r['versao_concorrente']=any(r['arquivo'] in vistos[k] for k in duplicadas)
    out.mkdir(parents=True,exist_ok=True)
    p=out/'F100 EFD - linhas.parquet';tmp=p.with_suffix('.part')
    if rows:
        pq.write_table(pa.Table.from_pylist(rows),tmp,compression='zstd')
        tmp.replace(p)
    dados=dict(escrituracoes=sum(map(len,vistos.values())),periodos=len(vistos),competencias_concorrentes=len(duplicadas),
               f100=len(rows),contas=sorted({r['conta'] for r in rows if r['operacao']=='0'}),
               estabelecimentos=sorted(ufs),base_st_por_dia={k:str(v) for k,v in sorted(marcos.items())},ajustes=ajustes,
               arquivos_por_periodo={m:sorted(f for (emp,mes),fs in vistos.items() if mes==m for f in fs) for _,m in vistos})
    (out/'leitura-f100.json').write_text(json.dumps(dados,ensure_ascii=False),encoding='utf8')
    print('EFDs:',dados['escrituracoes'],'F100:',len(rows),'contas de entrada:',len(dados['contas']),flush=True)
    return dados


if __name__=='__main__':extrair(Path(sys.argv[1]),Path(sys.argv[2]))
