"""Revisão por produto da Master do cliente e das exceções sobre as três fontes de itens do BAT."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unicodedata

import duckdb
import fastexcel
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linhas_consultas import gravar, hash_arquivo

MAPA={
    '037':('010',['NCM','Descrição Item','Período','CFOP','CST PIS','CST Cofins','Vlr Item','Vlr PIS','Vlr Cofins','Natureza Crédito','CNPJ','CNPJ Participante']),
    '047':('011',['NCM','Descrição Item','Período','CFOP','CST PIS','CST Cofins','Vlr Item','Vlr PIS','Vlr Cofins','Natureza','CNPJ','CNPJ Participante']),
    '865':('017',['cod_ncm_0200','descr_item_0200','dt_ini','c170_cfop','c170_cst_pis','c170_cst_cofins','c170_vl_item','c170_vl_pis','c170_vl_cofins','cfop_natureza_credito','cnpj','cnpj_part'])
}
LEI='https://www.planalto.gov.br/ccivil_03/leis/2002/l10485.htm'


def tratar_excecao(ncm,item,regra,cfops):
    """Qualifica a pendência sem atribuir regime fiscal a um produto só pelo nome."""
    if regra:return 'Decisão registrada','Conferir contra o CST e a operação na trilha por linha.'
    c=set(re.findall(r'\b[1-7]\d{3}\b',cfops or ''))
    if ncm=='84312011' and 'PALETEIRA MANUAL' in (item or '').upper():
        return 'Divergência entre NCM e descrição','A TIPI descreve parte de empilhadeira autopropulsada. A descrição identifica paleteira manual. Conferir ficha e nota. '+('A entrada 1.908 não prova aquisição.' if c=={'1908'} else 'Conferir a natureza da operação.')
    if ncm=='84314923':
        return 'Aplicação da peça a comprovar','Identificar máquina e modelo na nota ou ordem de serviço. Anexo II, item 2, Lei 10.485/2002 alcança partes destinadas exclusiva ou principalmente a máquinas da posição 84.29. Conferir se é reservatório ou kit de instalação.'
    if ncm in ('','00000000'):
        if c and c<= {'1407','2407','1556','2556'}:
            return 'Uso ou consumo sem NCM','Separar destinação efetiva do tratamento de revenda. Conciliar a compra, conta e cadastro do fornecedor.'
        return 'Identidade do produto pendente','Localizar o item no registro 0200 ou XML da mesma nota. Descrição genérica exige código do produto.'
    if ncm=='21069010':
        return 'Composição e Ex do concentrado','Conferir ficha, diluição, forma de venda e Ex da TIPI. Verificar regime de bebidas e condição de varejista no ano anterior.'
    if ncm=='22029900':
        return 'Natureza da bebida','Identificar bebida láctea, composto, refresco ou outra bebida pelo rótulo e confrontar com a regra vigente na competência.'
    if ncm.startswith('190120') or ncm=='19059090':
        return 'Produto de panificação','Distinguir pão comum e pré-mistura própria para pão comum de outros produtos. Conferir receita ou ficha técnica, Ex e competência.'
    if ncm.startswith(('190110','190190')):
        return 'Definição legal de alimento lácteo','Verificar se a composição atende à definição específica para a hipótese de alíquota zero. Nome comercial abreviado é insuficiente.'
    return 'Enquadramento específico pendente','Conferir descrição completa e característica exigida pela exceção da TIPI e pela legislação da competência.'


def lit(s):return "'"+str(s).replace("'","''")+"'"
def col(s):return '"'+s.replace('"','""')+'"'


def origem(con,d,orig,codigo,campos):
    manifestos=list(d.glob(codigo+'*.xlsx.dp.json'))
    if len(manifestos)>1:raise ValueError(f'{codigo}: mais de um manifesto integral')
    if manifestos:
        m=json.loads(manifestos[0].read_text(encoding='utf-8-sig'))
        ps=m.get('etapas',{}).get('BASE_INTEGRAL_PRONTA',{}).get('parquets',[])
        if ps and all(Path(x).is_file() for x in ps):
            con.read_parquet(ps,union_by_name=True).create_view('bruta',replace=True)
            yield from inserir(con,orig,campos,'_arquivo,_aba,_linha')
            return
    partes=[f for f in sorted(d.glob(codigo+' - *.xlsx')) if ' - Dinâmicas' not in f.name]
    if not partes:raise ValueError(f'{codigo}: fonte integral ausente')
    for p in partes:
        wb=fastexcel.read_excel(p)
        bases=[]
        for s in wb.sheet_names:
            if not re.fullmatch(r'(?:Base|Planilha)(?:\s*[- ]\s*Parte\s*\d+)?',s,re.I):continue
            header=wb.load_sheet(s,n_rows=0)
            cs=[c.name for c in header.selected_columns]
            if all(k in cs for k in campos):bases.append(s)
        if not bases:raise ValueError(f'{p.name}: nenhuma aba de dados com o esquema da origem {orig}')
        for aba in bases:
            tb=wb.load_sheet(aba,use_columns=campos,dtypes='string').to_arrow()
            con.register('bruta',tb)
            yield from inserir(con,orig,campos,lit(p.name)+','+lit(aba)+',row_number() over ()+1')
            con.unregister('bruta')


def inserir(con,orig,campos,ident):
    expr=[col(k) for k in campos]
    # Mantém NULL para montante ausente ou inválido. A trilha conserva a linha exata da consulta.
    for i in (6,7,8):expr[i]='try_cast('+expr[i]+' as decimal(24,2))'
    con.execute('insert into itens select '+lit(orig)+','+ident+','+','.join(expr)+' from bruta')
    yield orig


def consultar(con,sql):
    c=con.execute(sql)
    return [r[0] for r in c.description],c.fetchall()


def aba(w,nome,cab,linhas):
    ws=w.create_sheet(nome)
    ws.append(cab)
    for cel in ws[1]:
        cel.font=Font(bold=True,color='FFFFFF')
        cel.fill=PatternFill('solid',fgColor='215A61')
        cel.alignment=Alignment(wrap_text=True,vertical='center')
    for row in linhas:ws.append(row)
    ws.freeze_panes='C2';ws.auto_filter.ref=ws.dimensions
    for i,n in enumerate(cab,1):
        largura=63 if n in ('Item','Tratamento','Destino','Descrição','Critério') else max(13,min(34,len(n)+5))
        ws.column_dimensions[get_column_letter(i)].width=largura
        if n.startswith(('Valor','PIS','Cofins')) and n not in ('CST PIS','CST Cofins'):
            for c in ws.iter_cols(min_col=i,max_col=i,min_row=2):
                for cell in c:cell.number_format='#,##0.00;[Red](#,##0.00)'
    ws.row_dimensions[1].height=32
    return ws


def _norm(v):
    return unicodedata.normalize('NFKD',str(v or '')).encode('ascii','ignore').decode('ascii').strip().lower()


def aba_base_000(master):
    """Mesma regra do BAT (painel-revisao/rf_ler): uma única aba Base ou BaseN com Origem, NCM e Regras Fiscais.
    'Base1' aparece quando a dinâmica '000' ficou antes da base na versão antiga do BAT."""
    wb=fastexcel.read_excel(master)
    validas=[]
    for s in wb.sheet_names:
        n=_norm(s)
        if n!='base' and not (n.startswith('base') and n[4:].isdigit()):continue
        nomes=[_norm(c.name) for c in wb.load_sheet(s,n_rows=0).selected_columns]
        if all(nomes.count(c)==1 for c in ('origem','ncm','regras fiscais')):validas.append(s)
    if len(validas)!=1:
        detalhe=('nenhuma Base/BaseN com Origem, NCM e Regras Fiscais' if not validas
                 else 'mais de uma base válida: '+', '.join(validas))
        raise ValueError(f'Base de dados do 000 não identificada em {Path(master).name}: {detalhe}')
    if validas[0]!='Base':
        print(f"[AVISO] 000 com a base na aba '{validas[0]}' (layout antigo do BAT); lida no lugar de 'Base'. "
              'Reprocessar a etapa 12 do BAT normaliza o nome.',file=sys.stderr)
    return wb,validas[0]


def executar(d,out):
    d=Path(d);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    exc=d/'Exceções por Item.xlsx'
    master=d/'000 - Processamento de NCM.xlsx'
    if not master.is_file():raise ValueError('000 de processamento de NCM ausente')
    with tempfile.TemporaryDirectory() as tmp:
        con=duckdb.connect(str(Path(tmp)/'revisao.duckdb'))
        try:
            con.execute("set threads=2")
            con.execute("set memory_limit='400MB'")
            con.execute("""create macro nc(x) as case when regexp_full_match(trim(coalesce(x,'')),'[0-9]{7,8}([.]0)?')
                         then lpad(split_part(trim(x),'.',1),8,'0') else trim(coalesce(x,'')) end""")
            con.execute("""create macro it(x) as regexp_replace(lower(strip_accents(trim(coalesce(x,'')))),'[^a-z0-9]','','g')""")
            con.execute("create table itens(origem varchar,arquivo varchar,aba varchar,linha bigint,ncm varchar,item varchar,periodo varchar,cfop varchar,cst_pis varchar,cst_cofins varchar,valor decimal(24,2),pis decimal(24,2),cofins decimal(24,2),natureza varchar,cnpj varchar,participante varchar)")
            livro_000,aba_000=aba_base_000(master)
            con.register('master_x',livro_000.load_sheet(aba_000,dtypes='string').to_arrow())
            if exc.exists():con.register('exc_x',fastexcel.read_excel(exc).load_sheet('Exceções',dtypes='string').to_arrow())
            else:con.execute('create table exc_x(Origem varchar,NCM varchar,Item varchar,"Regras Fiscais" varchar)')
            con.execute('''create table master as select trim(Origem) origem,nc(NCM) ncm,
                string_agg(distinct nullif(trim("Regras Fiscais"),''),' | ' order by nullif(trim("Regras Fiscais"),'')) regra
                from master_x group by 1,2''')
            con.execute('''create table excecoes as select trim(Origem) origem,nc(NCM) ncm,it(Item) chave,min(Item) item,
                count(*) registros,count(distinct nullif(trim("Regras Fiscais"),'')) regras,
                string_agg(distinct nullif(trim("Regras Fiscais"),''),' | ' order by nullif(trim("Regras Fiscais"),'')) regra
                from exc_x where nullif(trim(Origem),'') is not null and nullif(trim(Item),'') is not null group by 1,2,3''')
            ausentes=[]
            for orig,(codigo,campos) in MAPA.items():
                if not any(d.glob(codigo+' - *.xlsx')) and not any(d.glob(codigo+'*.xlsx.dp.json')):
                    ausentes.append(codigo)
                    continue
                list(origem(con,d,orig,codigo,campos))
            con.execute('''create table revisao as select i.*,nc(i.ncm) ncm8,it(i.item) chave,m.regra regra_ncm,
              e.regra regra_excecao, e.registros registros_excecao, coalesce(e.regra,m.regra) regra_efetiva,
              case when e.regras>1 then 'Exceções conflitantes para o mesmo produto'
                   when e.regra is not null then 'Exceção individual aplicada'
                   when e.registros is not null then 'Exceção cadastrada sem decisão'
                   when contains(m.regra,'/') then 'Regra condicional sem exceção cadastrada'
                   when contains(m.regra,'|') then 'Conflito de regras na Master'
                   when m.regra is null then 'Sem regra da Master e sem exceção'
                   else 'Regra da Master' end origem_regra
              from itens i left join master m on i.origem=m.origem and nc(i.ncm)=m.ncm
              left join excecoes e on i.origem=e.origem and nc(i.ncm)=e.ncm and it(i.item)=e.chave''')
            con.execute('''create view analise as select *,case
              when origem_regra like '%conflit%' or origem_regra like '%Conflito%' then 'Resolver conflito cadastral'
              when cfop in ('1908','2908') then 'Comodato ou locação: a entrada do bem não comprova preço de aquisição'
              when cfop in ('1407','2407','1556','2556') then 'Uso ou consumo: verificar aplicação e documento'
              when nullif(trim(item),'') is null then 'Sem produto identificado: conciliar no documento'
              when regra_efetiva is null or contains(regra_efetiva,'/') or contains(regra_efetiva,'|') then 'Qualificar produto antes de decidir o crédito'
              when origem='047' and lower(natureza)='venda' and regra_efetiva in ('70','73') and (pis>0 or cofins>0)
                then 'Venda com débito em regra 70 ou 73: validar enquadramento, vigência e pagamento'
              when origem='047' and lower(natureza)='venda' and regra_efetiva='50' and (try_cast(cst_cofins as int) in (4,6,7) or try_cast(cst_pis as int) in (4,6,7))
                then 'Venda desonerada em regra 50: investigar risco'
              when origem in ('037','865') and regra_efetiva in ('70','73') and (pis>0 or cofins>0)
                then 'Entrada com contribuição em regra desonerada: conciliar crédito efetivamente apropriado'
              when origem in ('037','865') and regra_efetiva='50' and (pis=0 and cofins=0)
                then 'Entrada em regra 50 sem contribuição informada: verificar CFOP, destinação e uso anterior'
              else 'Sem divergência nos critérios testados ou operação de outra natureza' end destino from revisao''')
            controle=consultar(con,'select origem,count(*) from itens group by 1 order by 1')[1]
            comparacao=consultar(con,'select origem,count(*),count(distinct (arquivo,aba,linha)) from analise group by 1 order by 1')[1]
            if [(o,n) for o,n,ids in comparacao if n==ids]!=controle:raise ValueError('linhas duplicadas ou perdidas na conciliação')
            if not controle:raise ValueError('nenhuma fonte de itens disponível')
            p=out/'Revisão NCM - linhas.parquet'
            temp=p.with_suffix('.part')
            con.execute('copy (select * from analise) to '+lit(temp)+' (format parquet,compression zstd)')
            temp.replace(p)
            w=openpyxl.Workbook();w.remove(w.active)
            aba(w,'Como conferir',['Consulta','Critério'],[
                ('Cobertura','Todas as linhas das origens 037 (010), 047 (011) e 865 (017). Identidade por arquivo, aba e linha.'),
                ('Regra aplicada','Exceção da mesma origem, NCM e descrição normalizada prevalece sobre a Master. Conflitos e decisões em branco ficam visíveis.'),
                ('Regra 50/70','Código interno do BAT. O enquadramento do produto, a natureza da operação e o crédito efetivamente utilizado exigem provas distintas.'),
                ('Valores','Compras das origens 037 e 865 podem representar o mesmo documento. Conferir separadamente por origem.'),
                ('Fonte legal','Lei 10.485/2002, Anexo II, item 2. '+LEI),('Detalhes por linha',p.name)])
            cab,gr=consultar(con,'select origem,origem_regra,destino,count(*),sum(valor),sum(pis),sum(cofins) from analise group by all order by 1,2,3')
            aba(w,'Resumo por origem',['Origem','Origem da regra','Destino','Linhas','Valor dos itens','PIS informado','Cofins informada'],gr)
            cols=['Origem','NCM','Item','Regra NCM','Exceção','CFOP','CST PIS','CST Cofins','Destino','Linhas','Valor dos itens','PIS informado','Cofins informada']
            itens50=consultar(con,"select origem,ncm8,item,regra_ncm,regra_excecao,cfop,cst_pis,cst_cofins,destino,count(*),sum(valor),sum(pis),sum(cofins) from analise where replace(regra_ncm,' ','') in ('50/70','70/50') group by all order by 1,2,3")[1]
            aba(w,'Itens 50-70',cols,itens50)
            m36=list((d/'ICMS E IPI').glob('036*.xlsx.dp.json'))+list(d.glob('036*.xlsx.dp.json'))
            if itens50 and len(m36)==1:
                cfg36=json.loads(m36[0].read_text(encoding='utf-8-sig'))
                pp=cfg36.get('etapas',{}).get('BASE_INTEGRAL_PRONTA',{}).get('parquets',[])
                if pp and all(Path(k).is_file() for k in pp):
                    con.read_parquet(pp,union_by_name=True).create_view('notas',replace=True)
                    campos=['Período','Nome Participante','Número Documento','Chave NF-e','NCM','Descrição Item','CFOP','Vlr Item','_arquivo','_aba','_linha']
                    presentes={r[0] for r in con.execute('describe notas').fetchall()}
                    if set(campos)<=presentes:
                        notas=consultar(con,'select '+','.join(col(k) for k in campos)+' from notas where nc(NCM) in '
                                 "(select distinct ncm from master where replace(regra,' ','') in ('50/70','70/50')) order by 1,2,3,11")[1]
                        aba(w,'Documentos 50-70',['Período','Fornecedor','Nota','Chave NF-e','NCM','Item','CFOP','Valor do item','Fonte','Aba','Linha'],notas)
            cond=consultar(con,"select origem,ncm8,regra_ncm,origem_regra,regra_efetiva,destino,count(*),sum(valor),sum(pis),sum(cofins) from analise where contains(regra_ncm,'/') group by all order by 1,2,4,5")[1]
            aba(w,'Regras condicionais',['Origem','NCM','Regra NCM','Origem da regra','Regra aplicada','Destino','Linhas','Valor dos itens','PIS informado','Cofins informada'],cond)
            cruz=consultar(con,'''select origem,regra_ncm,regra_excecao,regra_efetiva,cst_pis,cst_cofins,
                 count(*),sum(valor),sum(pis),sum(cofins) from analise group by all order by 1,2,3,5,6''')[1]
            aba(w,'Regra x CST escriturado',['Origem','Regra NCM','Exceção','Regra aplicada','CST PIS','CST Cofins','Linhas','Valor dos itens','PIS informado','Cofins informada'],cruz)
            con.execute('''create view enquadramentos as select origem,ncm8,chave,item,periodo,cfop,cnpj,participante,
                  'PIS' tributo,try_cast(cst_pis as int) cst,valor,pis contrib from analise where origem in ('037','865')
                  union all select origem,ncm8,chave,item,periodo,cfop,cnpj,participante,
                  'Cofins',try_cast(cst_cofins as int),valor,cofins from analise where origem in ('037','865')''')
            grupo='''count(*) filter(where cst=50),count(*) filter(where cst=70),sum(valor) filter(where cst=50),
                     sum(valor) filter(where cst=70),sum(contrib) filter(where cst=50),sum(contrib) filter(where cst=70)'''
            for restrito in (False,True):
                campos='origem,tributo,ncm8,chave'+(',periodo,cfop,cnpj,participante' if restrito else '')
                demais=',periodo,cfop,cnpj,participante' if restrito else ''
                sql='select origem,tributo,ncm8,min(item)'+demais+','+grupo+" from enquadramentos where cst in (50,70) and chave<>'' "+(
                    "and nullif(trim(participante),'') is not null and nullif(trim(cnpj),'') is not null and nullif(trim(cfop),'') is not null and nullif(trim(periodo),'') is not null " if restrito else '')+'group by '+campos+' having min(cst)=50 and max(cst)=70 order by 1,2,sum(valor) desc'
                mistos=consultar(con,sql)[1]
                aba(w,'50 e 70 mesma operação' if restrito else 'Mesmo item CST 50 e 70',['Origem','Tributo','NCM','Item']+(
                    ['Período','CFOP','Estabelecimento','Participante'] if restrito else [])+['Linhas CST 50','Linhas CST 70','Valor itens CST 50','Valor itens CST 70','Contribuição CST 50','Contribuição CST 70'],mistos)
            diverg=consultar(con,'''select origem,ncm8,item,regra_ncm,regra_excecao,cfop,cst_pis,cst_cofins,destino,count(*),sum(valor),sum(pis),sum(cofins)
                from analise where (starts_with(destino,'Venda com débito') or starts_with(destino,'Venda desonerada')
                or starts_with(destino,'Entrada com contribuição em regra desonerada')) and registros_excecao is not null
                group by all order by origem,sum(abs(coalesce(pis,0))+abs(coalesce(cofins,0))) desc''')[1]
            aba(w,'Divergências com exceção',cols,diverg)
            excs=consultar(con,'''with mov as (select origem,ncm8,chave,count(*) n,sum(valor) v,sum(pis) p,sum(cofins) c,
                  string_agg(distinct cfop,', ' order by cfop) cfops from analise where registros_excecao is not null group by 1,2,3)
                select e.origem,e.ncm,e.item,m.regra,e.regra,e.registros,coalesce(x.n,0),x.cfops,x.v,x.p,x.c,
                  case when e.regras>1 then 'Decisões conflitantes' when x.n is null then 'Sem movimento nas três fontes'
                  when e.regra is null then 'Decisão em branco: revisar por descrição' else 'Exceção aplicada à movimentação' end
                from excecoes e left join mov x on e.origem=x.origem and e.ncm=x.ncm8 and e.chave=x.chave
                left join master m on m.origem=e.origem and m.ncm=e.ncm order by x.v desc nulls last''')[1]
            tratadas=[tuple(x)+tratar_excecao(x[1],x[2],x[4],x[7]) for x in excs]
            aba(w,'Todas as exceções',['Origem','NCM','Item','Regra NCM','Exceção','Linhas do cadastro','Linhas na origem','CFOP','Valor dos itens','PIS informado','Cofins informada','Tratamento','Investigação','Critério'],tratadas)
            aba(w,'Pendências por motivo',['Investigação','Cadastros'],sorted(Counter(x[-2] for x in tratadas if not x[4]).items(),key=lambda x:-x[1]))
            arq=out/'Revisão da tributação por NCM e exceções.xlsx'
            tmp_x=arq.with_suffix('.part.xlsx');w.save(tmp_x);w.close()
            with tmp_x.open('rb') as stream:
                teste=openpyxl.load_workbook(stream,read_only=True)
                try:
                    if teste['Todas as exceções'].max_row!=len(excs)+1:raise ValueError('perda de exceções ao salvar')
                finally:teste.close()
            tmp_x.replace(arq)
            incidencias=consultar(con,"select origem,count(*) from analise where origem_regra='Exceção individual aplicada' and coalesce(regra_ncm,'')<>regra_excecao group by 1")[1]
            r=dict(controle=dict(controle),fontes_ausentes=ausentes,linhas_com_regra_alterada=dict(incidencias),excecoes_cadastro=sum(x[5] for x in excs),chaves_excecao=len(excs),
                   conflitos=sum(x[11]=='Decisões conflitantes' for x in excs),situacoes_excecoes=dict(Counter(x[11] for x in excs)),
                   resumo_50_70=itens50,planilha=arq.name,linhas=p.name)
            gravar(out/'revisao-ncm.json',json.loads(json.dumps(r,default=str,ensure_ascii=False)))
            return r
        finally:con.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('diagnostico',type=Path)
    cli.add_argument('saida',type=Path)
    a=cli.parse_args();r=executar(a.diagnostico,a.saida)
    print(r['controle'],r['situacoes_excecoes'])
