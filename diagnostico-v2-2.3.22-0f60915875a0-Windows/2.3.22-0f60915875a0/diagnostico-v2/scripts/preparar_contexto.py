"""Preparação documental de 04/05 em cópia. Sem inferência, transição de ticket ou cálculo de direito."""
import argparse
import datetime as dt
from pathlib import Path
from collections import defaultdict, Counter
from decimal import Decimal
import json
import hashlib
import re
import textwrap
import duckdb
import openpyxl as xl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter as col


def br(v):
    return 'R$ ' + f'{v:,.2f}'.translate(str.maketrans(',.', '.,'))


def cents(v):
    return Decimal(str(v)).quantize(Decimal('0.01'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def data(m):
    return dt.date.fromisoformat(m+'-01')


def salvar(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=2, default=str),
                 encoding='utf8')


def tabela(w, nome, titulo, nota, headers, rows, moeda=(), datas=(), meses=(), widths=None):
    s = w.create_sheet(nome)
    s.sheet_view.showGridLines = False
    s.sheet_view.zoomScale = 85
    s.freeze_panes = 'B5'
    for i, width in enumerate(widths or [22]*len(headers),1):
        s.column_dimensions[col(i)].width = width
    for n, txt, size, bg, cor in [(1,titulo,16,'1E3A5F','FFFFFF'),(2,nota,11,'E3F3F2','125953')]:
        end = min(len(headers),6)
        s.merge_cells(start_row=n,start_column=1,end_row=n,end_column=end)
        a = s.cell(n,1,txt)
        a.font = Font(name='Calibri',size=size,bold=n==1,color=cor)
        a.fill = PatternFill('solid',fgColor=bg)
        a.alignment = Alignment(vertical='center',wrap_text=True,indent=1)
        s.row_dimensions[n].height = 36 if n==1 else 66
    s.row_dimensions[3].height = 6
    for n, line in enumerate([headers]+list(rows),4):
        if len(line)!=len(headers):
            raise ValueError((nome,n,len(line),len(headers)))
        h=1
        for j,v in enumerate(line,1):
            a=s.cell(n,j,v)
            if isinstance(v,str):
                a.data_type='s'
            a.fill=PatternFill('solid',fgColor='1E3A5F' if n==4 else ('EEF4F9' if n%2==0 else 'FFFFFF'))
            a.font=Font(name='Calibri',size=11 if n==4 else 10,bold=n==4,color='FFFFFF' if n==4 else '1E3A5F')
            a.alignment=Alignment(vertical='center',wrap_text=True, horizontal='right' if n>4 and j in moeda else 'left')
            if n>4:
                if j in moeda:
                    a.number_format='"R$" #,##0.00;[Red]("R$" #,##0.00);"R$" 0.00'
                if j in datas: a.number_format='dd/mm/yyyy'
                if j in meses: a.number_format='mm/yyyy'
            if isinstance(v,str):
                h=max(h,len(textwrap.wrap(v,max(6,int(s.column_dimensions[col(j)].width*.88)-3))))
        s.row_dimensions[n].height = max(46 if n==4 else 26,h*16+9)
    s.auto_filter.ref=f'A4:{col(len(headers))}{s.max_row}'
    s.sheet_properties.pageSetUpPr.fitToPage=True
    s.page_setup.orientation='landscape'
    s.page_setup.fitToWidth=1
    s.page_setup.fitToHeight=0
    s.print_title_rows='1:4'
    return s


def gerar(root, corte, ativo=False, originais=None):
    d=root/'2. Diagnóstico'
    an=d/'_Análise das consultas'
    b=an/'_base'
    tr=an/'.scratch/diagnostico'
    if not (root/'.copia_preparacao').is_file() or (tr/'supervisor/orcamento.json').exists():
        raise ValueError('Use somente cópia isolada identificada, sem orçamento ativo.')
    out=an/'Preparação documental'
    if out.exists() or any((tr/'saidas'/n/'julgamento.json').exists() for n in ('04','05')):
        raise FileExistsError('Preservar resultados. Escolha uma cópia limpa.')
    db=duckdb.connect()
    def q(sql,args=None):
        return db.execute(sql,args or []).fetchall()
    fontes={}
    for p in sorted((b/'sped').glob('*/*.parquet')):
        nome=p.parent.name.split('_')[-1]+'_'+p.stem
        if not re.fullmatch('[a-zA-Z0-9_]+',nome): raise ValueError(nome)
        db.read_parquet(str(p)).create_view(nome)
        fontes[nome.lower()]=p
    def ler(k,aba):
        matches=[p for p in d.rglob('*.xlsx') if p.name.startswith(k) and out not in p.parents]
        if len(matches)!=1: raise ValueError((k,matches))
        fontes[k]=matches[0]
        w=xl.load_workbook(matches[0],read_only=True,data_only=True)
        s=w[aba]
        s.reset_dimensions()
        vals=list(s.values)
        w.close()
        return vals
    cad={r[0]:(r[1],i) for i,r in enumerate(ler('Situação Fiscal','Cadastro'),1) if len(r)>1 and r[0]}
    sf=ler('Situação Fiscal','Diagnóstico')
    sit={r[0]:r[1] for r in sf if len(r)>1 and r[0]}
    foto=re.search(r'\d{2}/\d{2}/\d{4}',sf[1][0]).group()
    cnpj=re.sub(r'\D','',cad['CNPJ'][0])
    cnae=cad['CNAE'][0]
    nomes=q('select distinct nome from icms_0000 where cnpj=?',[cnpj])
    if len(nomes)!=1: raise ValueError('Conciliar denominação empresarial')
    nome=nomes[0][0]
    regs=q("""select a.competencia,a.cnpj,a.ie,a.uf,a.nome,a.arquivo,a.linha,b.arquivo,b.linha,c.arquivo,c.linha
              from icms_0000 a full join contrib_0140 b on a.competencia=b.competencia and a.cnpj=b.cnpj and a.ie=b.ie
              full join contrib_0000 c on a.competencia=c.competencia and a.cnpj=c.cnpj order by 1""")
    if not regs or any(None in r or r[1]!=cnpj for r in regs) or len(set(r[0] for r in regs))!=len(regs):
        raise ValueError('Estabelecimentos ou competências não conciliados entre as EFD')
    if {x[0] for x in q("select distinct campos[2] from ecf_0030")}!={re.sub(r'\D','',cnae.split(' ')[0])}:
        raise ValueError('CNAE divergente entre ECF 0030 e cadastro')
    w=xl.Workbook()
    w.remove(w.active)
    tabela(w,'Estabelecimento',nome,'Cada linha cruza CNPJ, inscrição e mês das duas escriturações. Nomes abreviados não geram filiais adicionais.',
           ['Mês','CNPJ','Inscrição estadual','UF','Razão social no ICMS','Arquivo fiscal','Linha 0000','Arquivo contribuições','Linha 0140','Arquivo matriz','Linha 0000'],
           [(data(r[0]),*r[1:]) for r in regs],meses=[1],widths=[15,22,19,10,42,40,15,42,15,42,15])
    prod=q("""select a.cod_ncm,b.campos[2],count(*),min(a.competencia),max(a.competencia)
              from contrib_c180 a join contrib_0200 b on a.arquivo=b.arquivo and a.cod_item=b.campos[1]
              group by all order by 3 desc,1,2""")
    dest=q("""select p.cnpj,max(p.nome),count(distinct n.chv_nfe),round(sum(i.vl_opr),2)
              from icms_c190 i join icms_c100 n on n.arquivo=i.arquivo and n.linha=i.pai_linha
              join icms_0150 p on p.arquivo=n.arquivo and p.cod_part=n.cod_part
              where n.ind_oper='1' and n.cod_sit='00' and i.cfop in ('5101','5102','6101','6102')
              and length(p.cnpj)=14 group by 1 order by 4 desc""")
    tabela(w,'Produtos','Produtos identificados na escrituração','C180 × 0200 no mesmo arquivo e código de item. Ocorrências são consolidações, não unidades físicas.',
           ['NCM','Produto no cadastro','Ocorrências C180','Primeiro mês','Último mês'],
           [(n,p,c,data(i),data(f)) for n,p,c,i,f in prod],meses=[4,5],widths=[18,70,18,17,17])
    tabela(w,'Destinatários','Destinatários das vendas','C190 × C100 × 0150. Saídas regulares de vendas nos CFOP 5101, 5102, 6101 e 6102. Não inclui remessas. O valor da operação não representa recebimento.',
           ['CNPJ do destinatário','Nome informado','Notas distintas','Valor das operações'],dest,moeda=[4],widths=[25,72,22,26])
    contas=q("""select distinct arquivo,cod_cta,cta from ecd_i050 where ind_cta='A'
              and regexp_matches(lower(cta),'^(receita de venda de produtos|vendas de produtos normais|custos? (dos? produtos|de mercadoria) vendid[ao]s?)$')""")
    if not contas or len({x[:2] for x in contas})!=len(contas): raise ValueError('Conciliar contas da ECD')
    db.execute('create table contas(arq varchar,cod varchar,nome varchar)')
    db.executemany('insert into contas values (?,?,?)',contas)
    mov=q("""select l.competencia,c.cod,c.nome,l.arquivo,count(*),sum(cast(case when l.ind_dc='C' then l.vl_dc else -l.vl_dc end as decimal(18,2)))
        from ecd_i250 l join ecd_i200 h on l.arquivo=h.arquivo and l.pai_linha=h.linha
        join contas c on l.arquivo=c.arq and l.cod_cta=c.cod where h.ind_lcto='N' group by all order by 1,2""")
    tabela(w,'Contas ECD','Composição da receita e do custo','I050 identifica a conta analítica. I250 encontra o I200 pela linha pai no mesmo arquivo. Somente lançamentos normais. Créditos menos débitos, antes da inversão do sinal dos custos.',
        ['Competência','Conta','Descrição da conta','Arquivo ECD','Partidas','Créditos menos débitos'],
        [(data(m),*r) for m,*r in mov],moeda=[6],meses=[1],widths=[17,23,37,47,14,24])
    mens=defaultdict(dict)
    for m,c,n,f,k,v in mov:
        tipo='custo' if n.lower().startswith('custo') else 'vendas'
        mens[m][tipo]=mens[m].get(tipo,0)+(-v if tipo=='custo' else v)
    for m,v in q("""select i.competencia,sum(cast(i.vl_opr as decimal(18,2))) from icms_c190 i join icms_c100 n
        on n.arquivo=i.arquivo and n.linha=i.pai_linha where n.ind_oper='1' and n.cod_sit='00'
        and i.cfop in ('5101','5102','6101','6102') group by 1"""):
        mens[m]['fiscal']=v
    for m, in q('select distinct competencia from ecd_i200 union select distinct competencia from icms_0000'):
        mens[m]
    tabela(w,'Receita e custo','Vendas e custos por competência','ECD: vendas líquidas dos estornos da própria conta e custo contabilizado (débito menos crédito). EFD: operações de venda, sem somar à ECD. Campos vazios indicam ausência de dados ou de partidas no recorte.',
        ['Competência','Receita de vendas • ECD','Custo dos produtos ou mercadorias • ECD','Operações de venda • C190','Cobertura contábil'],
        [(data(m),v.get('vendas'),v.get('custo'),v.get('fiscal'),'Com movimentos' if 'vendas' in v and 'custo' in v else 'Sem ECD no acervo' if m>max(r[0] for r in mov) else 'Sem movimento identificado nas contas selecionadas') for m,v in sorted(mens.items())],
        moeda=[2,3,4],meses=[1],widths=[18,26,29,26,40])

    # O 0010 de layouts diferentes não tem colunas fixas intercambiáveis.
    origem=b/'ecf_0010_origem.json'
    fontes['Manifesto']=b/'manifesto.json'
    if not origem.exists() and originais:
        extrato=[]
        manifest=json.loads(fontes['Manifesto'].read_text(encoding='utf8'))['fontes']
        for f,ln in q('select arquivo,linha from ecf_0010 order by arquivo'):
            src=(originais/f).resolve()
            if not src.is_relative_to(originais.resolve()) or sha(src)!=manifest[f]['sha256']:
                raise ValueError('Original ECF não confere com o manifesto')
            with src.open('rb') as fh:
                texto=next(line for i,line in enumerate(fh,1) if i==ln).decode('latin1').strip()
            if not texto.startswith('|0010|'): raise ValueError('Registro ECF 0010 não localizado')
            extrato.append([f,ln,texto,manifest[f]['sha256']])
        salvar(origem,extrato)
    fontes['ECF bruta']=origem
    orig={f[:]: (l,txt.strip('|').split('|'),h) for f,l,txt,h in json.loads(origem.read_text(encoding='utf8'))}
    man=json.loads((b/'manifesto.json').read_text(encoding='utf8'))['fontes']
    ecf={}
    for i,r in enumerate(ler('071 -','Base')[1:],2):
        if not r or not r[0]: continue
        ano=r[1].year
        f,ln=q('select arquivo,linha from ecf_0010 where left(competencia,4)=?', [str(ano)])[0]
        l,partes,h=orig[f]
        if (str(r[0])!=cnpj or h!=man[f]['sha256'] or ln!=l or partes[0]!='0010'
            or [str(r[6])[0],str(r[7])[0],r[9]]!=[partes[3],partes[4],partes[6]]):
            raise ValueError(f'Conferir 0010 e 071 em {ano}')
        ecf[ano]=[r[6],r[7],r[9],f'071 Base {i} • {f} linha {l}']
    divergente=any((str(ft),str(fa))!=(str(ecf[int(m[:4])][0])[0],str(ecf[int(m[:4])][1])[0])
                    for m,ft,fa in q('select competencia,forma_trib,forma_apur from ecf_0010'))
    nota_ecf=('Há divergência de colunas na leitura do parquet. Não usar FORMA_TRIB isoladamente.'
              if divergente else 'Os campos lidos também coincidem com o parquet.')
    bat3={r[1].strftime('%Y-%m'):(i,r) for i,r in enumerate(ler('003 -','Base')[1:],2) if r and r[0]}
    dc=defaultdict(list)
    detal=[]
    for aba in ['PIS e COFINS','IRPJ e CSLL']:
        for i,r in enumerate(ler('101 -',aba)[4:],5):
            if len(r)<6 or not re.fullmatch(r'\d\d/\d{4}',str(r[0])): continue
            m=r[0][3:]+'-'+r[0][:2]
            if r[3] in ('DCTF','DCTFWeb'):
                dc[m].append(str(r[1]))
            detal.append((data(m),r[1],r[2],r[3] or 'Sem declaração vinculada',r[4] if r[3] else None,r[5],aba,i))
    tabela(w,'Declarações','O que aparece na consulta 101','Somente registros com origem DCTF ou DCTFWeb sustentam o código declarado. Uma linha apenas da ECF ou um pagamento não confirma a declaração.',
        ['Período','Código','Tributo','Origem','Débito declarado','Valor no SPED','Aba da 101','Linha'],detal,moeda=[5,6],meses=[1],widths=[16,18,27,30,23,23,23,13])
    mensal=[]
    tri=defaultdict(list)
    for m,c,ap,ln,lp,lc,pn,pc,cn,cc in q("""select a.competencia,a.cod_inc_trib,a.ind_apro_cred,a.linha,p.linha,c.linha,
                p.vl_tot_cont_nc_per,p.vl_tot_cont_cum_per,c.vl_tot_cont_nc_per,c.vl_tot_cont_cum_per
                from contrib_0110 a left join contrib_m200 p using(arquivo,competencia)
                left join contrib_m600 c using(arquivo,competencia) order by 1"""):
        j,r=bat3[m]
        if str(r[0])!=cnpj or r[2][0]!=c or (ap and (not r[3] or ap!=r[3][0])): raise ValueError(m)
        obs='Sem movimento nos quatro campos'
        if None in (pn,pc,cn,cc): obs='Apuração incompleta'
        elif (c=='1' and (pc or cc)) or (c=='2' and (pn or cn)): obs='Conferir incidência divergente'
        elif any([pn,pc,cn,cc]): obs='Movimento compatível com 0110'
        mensal.append([data(m),r[2],r[3],pn,pc,cn,cc,', '.join(dc[m]) or 'Não localizado',obs,j,ln,lp,lc])
        tri[(int(m[:4]),(int(m[-2:])-1)//3+1)].append(mensal[-1])
    if len(mensal)!=len(bat3) or len({r[0] for r in mensal})!=len(bat3):raise ValueError('Cobertura 0110')
    tabela(w,'Incidência mensal','Incidência declarada e apuração mensal','003 × 0110 e M200/M600 do mesmo arquivo. Valores apurados no período antes dos créditos. A coluna de códigos usa somente declarações identificadas na consulta 101.',
        ['Mês','Regime 0110 e 003','Método declarado','PIS não cumulativo','PIS cumulativo','COFINS não cumulativa','COFINS cumulativa','Códigos declarados','Confronto','Linha 003','Linha 0110','Linha M200','Linha M600'],mensal,
        moeda=[4,5,6,7],meses=[1],widths=[15,23,34,21,21,21,21,26,32,14,14,14,14])
    trimestres=[]
    for y in sorted(set(ecf)|{x[0] for x in tri}):
        for t in range(1,5):
            mlist=[f'{y}-{n:02}' for n in range(t*3-2,t*3+1)]
            rs=tri[y,t]
            if not rs and y not in ecf: continue
            trimestres.append([f'{t}T{y}',*ecf.get(y,['Sem ECF','A confirmar','—','Sem ECF'])[:3],
                ', '.join(str(x[0].month).zfill(2) for x in rs) or 'Sem EFD',
                ' / '.join(sorted({x[1] for x in rs})) or 'Sem 0110',
                ', '.join(sorted({cod for m in mlist for cod in dc[m]})) or 'Sem vínculo',
                ecf[y][3] if y in ecf else 'Não inferir regime de renda pela incidência das contribuições'])
    tabela(w,'Regimes','Regime e cobertura por trimestre','A ECF identifica a forma de tributação anual e o campo de períodos. Os meses indicam exatamente a cobertura do 0110. Códigos na 101 são indícios complementares. Veja o confronto mensal.',
        ['Trimestre','Tributação ECF','Apuração ECF','Marcador anual','Meses EFD','Incidência PIS/COFINS','Códigos da 101','Fonte ECF e 071'],trimestres,
        widths=[16,25,20,16,21,27,23,52])
    deb=[(i,r) for i,r in enumerate(ler('Situação Fiscal','Débitos'),1) if len(r)>=11 and r[0]=='Débito em cobrança (SIEF)']
    parc=[(i,r) for i,r in enumerate(ler('Situação Fiscal','Parcelamentos Suspensos')[1:],2) if r and r[0]]
    soma=sum(cents(r[9]) for i,r in deb)
    susp=sum(cents(r[1]) for i,r in parc)
    if len(deb)!=sit['Débito em cobrança (SIEF)'] or len(parc)!=sit['Parcelamento com exigibilidade suspensa'] or soma!=cents(next(r[2] for r in sf if r and r[0]=='Débito em cobrança (SIEF)')):
        raise ValueError('Reconciliar situação fiscal')
    tabela(w,'Fiscal','Situação fiscal em '+foto,'Valores do relatório da Receita. O saldo parcelado tem exigibilidade suspensa e fica separado das cobranças. Conferir movimentações posteriores antes de qualquer ação.',
        ['Linha da fonte','Origem','Código','Receita','PA','Vencimento','Valor original','Principal','Multa','Juros','Consolidado','Situação'],
        [(i,*r[:11]) for i,r in deb],moeda=[7,8,9,10,11],datas=[6],widths=[15,27,15,26,16,18,21,20,18,18,23,17])
    tabela(w,'Parcelamentos','Exigibilidade suspensa • '+foto,'Fonte: Situação Fiscal, aba Parcelamentos Suspensos. Não compõe o total em cobrança.',
        ['Linha','Número do parcelamento','Valor suspenso','Modalidade'],[(i,*r[:3]) for i,r in parc],moeda=[3],widths=[14,40,25,45])
    perfil=dict(nome=nome,cnpj=cnpj,atividade=cnae.split(' - ',1)[-1],cnae=cnae.split(' - ')[0],
                estabelecimentos=[dict(cnpj=cnpj,ie=regs[0][2],uf=regs[0][3],municipio=cad['Município'][0])],
                inicio=regs[0][0],fim=regs[-1][0],principais_destinatarios=[x[1] for x in dest[:5]],
                produtos=[x[1] for x in prod[:6]],movimento_mensal=mens)
    escopo=dict(data_referencia=corte.isoformat(),regimes=trimestres,
                situacao_fiscal=dict(data=foto,certidao=sit['Tipo'],validade=sit['Validade'],cobranca=soma,
                                    suspenso=susp,cadin=sit['Cadin (RFB)'],pgfn=sit['PGFN']))
    refs04={'nome, cnpj, estabelecimentos, inicio, fim':'Estabelecimento • ICMS 0000 × Contribuições 0000 e 0140 • Município no Cadastro da Situação Fiscal',
            'atividade, cnae':f"Situação Fiscal • Cadastro B{cad['CNAE'][1]} × ECF 0030 campo CNAE",
            'principais_destinatarios':'Destinatários • C190, C100, 0150 por arquivo e participante. Cinco maiores valores de operação.',
            'produtos':'Produtos • C180 × 0200. Seis descrições mais recorrentes, sem extrapolar períodos sem C180.',
            'movimento_mensal':'Receita e custo • Contas ECD, I050/I200/I250 e C190 de vendas separados.'}
    refs05={'data_referencia':'Data de corte do ensaio informada ao script. Confirmar o evento legal por obrigação.',
            'regimes':'Regimes, Incidência mensal, Declarações • 071 × 0010 original, 003 × 0110, M200/M600 e 101.',
            'situacao_fiscal':'Situação Fiscal • Diagnóstico, Débitos e Parcelamentos Suspensos. Contagem e soma validadas.'}

    web=ler('DCTFWeb','Débitos por Código')
    codweb=sorted({str(r[1]) for r in web[3:] if len(r)>2 and r[1]})
    pasta=out/('Preparação 04-05 e imobilizado.xlsx' if ativo else 'Preparação 04-05.xlsx')
    if ativo:
        # Preservar a chave da partida ECD. As linhas fiscais são uma relação um-para-muitos.
        ap=ler('AP_imobilizado','Base')
        bat14=ler('014 -','Base')
        bat40=ler('040 -','Base')
        def mapa(rows,k,j):
            m=defaultdict(list)
            for i,r in enumerate(rows[1:],2):
                if not r or not r[0]: continue
                if r[0]!=cnpj or not re.fullmatch(r'\d{44}',str(r[k])): raise ValueError(('CNPJ ou chave',i))
                m[r[k],int(r[j])].append((i,r))
            return m
        m14,m40=mapa(bat14,2,6),mapa(bat40,13,17)
        notas=defaultdict(list)
        for row in q("""select n.num_doc,n.dt_doc,n.dt_e_s,n.vl_doc,n.chv_nfe,n.arquivo,n.linha,p.nome,n.vl_frt,n.vl_merc,n.competencia,p.cnpj
                         from icms_c100 n left join icms_0150 p using(arquivo,cod_part)
                         where n.ind_oper='0' and n.cod_sit in ('00','01') and n.cnpj_estab=?""",[cnpj]):
            notas[int(row[0])].append(row)
        lote=[]; itens=[]; rastros=[]; usadas=set(); cont=defaultdict(list); chaves=set()
        for i,r in enumerate(ap[1:],2):
            arq,linha,mes,dia,num,conta,v,hist,nome_cta=r[:9]
            if (arq,linha) in usadas: raise ValueError('Partida repetida')
            usadas.add((arq,linha))
            src=q("""select h.dt_lcto,l.vl_dc,l.hist,l.pai_linha,l.cod_cta,h.num_lcto from ecd_i250 l join ecd_i200 h
                     on l.arquivo=h.arquivo and l.pai_linha=h.linha where l.arquivo=? and l.linha=? and l.ind_dc='D'""",[arq,linha])
            if len(src)!=1 or src[0][0]!=dia or cents(src[0][1])!=cents(v) or src[0][2]!=hist or src[0][4:]!=(str(conta),str(num)):
                raise ValueError(('Origem ECD',i,src))
            contras=q("""select cod_cta,vl_dc,linha from ecd_i250 where arquivo=? and pai_linha=? and ind_dc='C'""",[arq,src[0][3]])
            match=re.search(r'\b(?:NF|NE)\s*(?:N\s*[º°.]?\s*)?0*(\d+)',hist.upper())
            nf=int(match[1]) if match else None
            cand=notas.get(nf,[])
            original=r[11]
            if original:
                f,ln=original.split(' ',3)[3].rsplit(':',1)
                cand=[x for x in cand if (x[5],x[6])==(f,int(ln)) and cents(x[3])==cents(v)]
                if len(cand)!=1: raise ValueError(('Vínculo original não comprovado',i,nf))
            elif cand:
                cand=[x for x in cand if (cents(x[3])==cents(v) and x[7] and x[7].split()[0].upper() in hist.upper())
                      or (x[1]==dia and x[7] and x[7].split()[0].upper() in hist.upper())]
            a=cand[0] if len(cand)==1 else None
            delta=de=entrada=valor_nf=forn=chave=None
            ids14=[];ids40=[];alertas=[]
            if a:
                _,de,entrada,valor_nf,chave,f,ln,forn,frete,merc,mes_nf,emissor=a
                if chave in chaves or len(chave)!=44 or chave[6:20]!=emissor or int(chave[25:34])!=nf:
                    raise ValueError(('Chave NF',i,chave,emissor))
                chaves.add(chave)
                delta=cents(valor_nf)-cents(v)
                estado='Vínculo do papel original' if original else 'Candidato adicional'
                if de!=dia: alertas.append(f'Emissão e ECD diferem em {(dia-de).days} dias. Conferir entrada e ativação.')
                if delta: alertas.append(f'Diferença de {br(delta)} entre nota e ECD. Frete informado de {br(frete)}. Conferir composição sem somar frete duas vezes.')
                if cents(merc)!=cents(valor_nf):alertas.append(f'Mercadorias {br(merc)}. Conferir componentes do documento.')
                if not original: alertas.append('Validar vínculo antes de utilizar.')
                det=q("""select linha,num_item,cod_item,descr_compl,cfop,cst_icms,vl_item,vl_desc,vl_icms,vl_pis,vl_cofins from icms_c170
                         where arquivo=? and pai_linha=? order by linha""",[f,ln])
                if not det: alertas.append('Sem C170 vinculado.')
                for li,it,cod,desc,cfop,cst,vl,des,ic,pis,cof in det:
                    k=(chave,int(it))
                    b14=m14.get(k,[]);b40=m40.get(k,[])
                    if len(b14)>1 or len(b40)>1: raise ValueError(('Item ambíguo',k))
                    u,x=b14[0] if b14 else (None,[None]*23)
                    z,y=b40[0] if b40 else (None,[None]*54)
                    if u: ids14.append(str(u))
                    if z: ids40.append(str(z))
                    if u and (str(x[7])!=cod or cents(x[12])!=cents(vl) or str(x[11])!=cfop):alertas.append(f'Conferir 014 item {it}.')
                    if z and (str(y[19])!=cod or cents(y[26])!=cents(vl) or str(y[28])!=cfop):alertas.append(f'Conferir 040 item {it}.')
                    itens.append([i,str(nf),str(it),x[8] or desc or y[20],vl,des,cfop,cst,ic,pis,cof,u,x[16],x[17],x[18],x[19],x[22],z,y[22],y[47],y[34],chave,li,f])
                if not ids40:alertas.append('Sem correspondência por chave e item na 040.')
                if not ids14:alertas.append('Sem correspondência por chave e item na 014.')
                if not alertas: alertas.append('Confirmar ficha, uso e crédito anterior por bem.')
            elif len(contras)==1 and cents(contras[0][1])==cents(v) and 'acerto de conta' in hist.lower():
                estado='Acerto entre contas'
                alertas.append(f'Contrapartida {contras[0][0]} pelo mesmo valor. Conferir transferência interna. Não contar como nova compra.')
            else:
                estado='Anterior à EFD disponível' if mes<regs[0][0] else 'Sem vínculo seguro'
                alertas.append('Conferir documento original e ficha patrimonial. Ausência de cobertura não prova falta de crédito.')
            cont[estado].append(cents(v))
            lacuna=re.search(r'\bNF\s+(\d+ \d{3})\b',hist.upper()) if not a else None
            numero=lacuna[1] if lacuna else str(nf) if nf else None
            lote.append([i,dia,nome_cta,v,numero,forn,de,entrada,valor_nf,delta,estado,', '.join(ids14),', '.join(ids40),' '.join(alertas),chave])
            rastros.append([i,str(num),conta,hist,linha,src[0][3],arq,a[5] if a else None,a[6] if a else None,', '.join(str(c[2]) for c in contras)])
        total=sum(cents(r[3]) for r in lote)
        indice=json.loads((b/'papeis/imobilizado.json').read_text(encoding='utf8'))
        fontes['papel ativo']=b/'papeis/imobilizado.json'
        alvo=next(x for x in indice['indicios'] if x['id']=='IM-AQUISICAO-SEM-CREDITO')
        if total!=cents(alvo['valor_referencia']) or len(lote)!=alvo['linhas']:raise ValueError('Universo do imobilizado diverge')
        tabela(w,'Ativo','Imobilizado • partidas contábeis e documentos','Origem: AP_imobilizado, aba Base. Cada partida entra uma vez. A diferença corresponde ao documento menos a ECD. Os valores de aquisição não são créditos. Consulte Itens e Depreciação antes de concluir.',
            ['Linha AP','Data contábil','Conta patrimonial','Débito ECD','NF citada','Emitente','Emissão','Entrada','Total da NF','NF menos ECD','Situação do vínculo','Linhas 014','Linhas 040','Conferência necessária','Chave NF-e'],
            lote,moeda=[4,9,10],datas=[2,7,8],widths=[14,17,32,22,16,35,17,17,23,22,28,20,20,55,52])
        tabela(w,'Itens','Escrituração e consultas BAT por item','Chave NF-e + número de item. A linha AP leva à partida da ECD. As observações da 040 são triagem do BAT. Campo vazio significa sem dado vinculado. Valores escriturados não provam utilização efetiva.',
            ['Linha AP','Número NF','Item','Descrição','Valor do item','Desconto','CFOP','CST ICMS','ICMS C170','PIS C170','COFINS C170','Linha 014','CST contribuições 014','PIS 014','COFINS 014','CIAP na 014','Regime na 014','Linha 040','Tipo no cadastro 040','Leitura preliminar BAT 040','ICMS XML na 040','Chave NF-e','Linha C170','Arquivo EFD'],
            itens,moeda=[5,6,9,10,11,14,15,21],widths=[14,15,12,40,21,18,12,14,18,18,18,14,20,18,18,16,22,14,28,42,20,54,15,42])
        tabela(w,'Rastreio ativo','Da partida ao documento','Linha AP identifica a linha na aba Base de AP_imobilizado.xlsx. I250 vinculado à linha pai I200. A contrapartida é apresentada para conferência, sem alocação automática.',
            ['Linha AP','Lançamento','Conta','Histórico contábil','Linha I250','Linha I200','Arquivo ECD','Arquivo EFD','Linha C100','Linhas de crédito na ECD'],
            rastros,widths=[14,19,23,62,16,16,48,48,15,24])
        dep=q("""select competencia,desc_bem_imob,nat_bc_cred,vl_oper_dep,vl_bc_pis,vl_pis,vl_bc_cofins,vl_cofins,linha,arquivo
            from contrib_f120 order by competencia,linha""")
        tabela(w,'Depreciação','Créditos escriturados por classe no F120','O registro agrupa bens. Não distribua o valor por nota nem o some novamente às bases M105/M505. A individualização requer ficha de ativo e mapa de depreciação.',
            ['Mês','Classe informada','Natureza','Depreciação','Base PIS','PIS informado','Base COFINS','COFINS informada','Linha F120','Arquivo EFD'],
            [(data(m),*r) for m,*r in dep],moeda=[4,5,6,7,8],meses=[1],widths=[15,44,18,20,20,20,20,20,15,46])
        ponte=[]
        for m,nat in sorted(set((r[0],r[2]) for r in dep)):
            for trib,filho,pai,coluna in [('PIS','m105','m100',4),('COFINS','m505','m500',6)]:
                soma_f=sum(cents(r[coluna]) for r in dep if r[0]==m and r[2]==nat)
                ref=q(f"""select c.linha,c.vl_bc_{trib},p.linha,p.vl_cred,p.vl_ajus_reduc,p.vl_cred_desc,p.sld_cred
                     from contrib_{filho} c join contrib_{pai} p on c.arquivo=p.arquivo and c.pai_linha=p.linha
                     where c.competencia=? and c.nat_bc_cred=?""",[m,nat])
                base_m=sum(cents(r[1]) for r in ref) if ref else None
                ponte.append([data(m),trib,nat,soma_f,base_m,base_m-soma_f if ref else None,
                              ', '.join(str(r[0]) for r in ref),*(ref[0][2:] if len(ref)==1 else [None]*5)])
        tabela(w,'Apropriações','Do F120 à apuração consolidada','A diferença confronta apenas bases de mesma natureza. O crédito, o ajuste, o desconto e o saldo da linha pai abrangem outras bases. Não demonstram o destino de cada equipamento.',
            ['Mês','Contribuição','Natureza','Base F120','Base M105 ou M505','Base da apuração menos F120','Linhas M105 ou M505','Linha M100 ou M500','Crédito total da linha pai','Ajuste redutor total','Desconto total no mês','Saldo da linha pai'],ponte,
            moeda=[4,5,6,9,10,11,12],meses=[1],widths=[16,20,15,20,21,24,20,19,24,23,24,23])

        saldos=[]
        for reg,trib in [('1100','PIS'),('1500','COFINS')]:
            if 'contrib_'+reg not in fontes: continue
            for pa in sorted({data(r[0]).strftime('%m%Y') for r in dep}):
                for m,*row in q(f"""select competencia,cod_cred,vl_tot_cred_apu,sd_cred_disp_efd,vl_cred_desc_efd,
                    vl_cred_per_efd,vl_cred_dcomp_efd,sld_cred_fim,linha,arquivo from contrib_{reg}
                    where per_apu_cred=? order by competencia,cod_cred""",[pa]):
                    saldos.append([trib,reg,dt.datetime.strptime(pa,'%m%Y').date(),data(m),*row])
        if saldos:
            tabela(w,'Saldos por origem','Utilização declarada por mês de origem do F120',
                '1100 e 1500 abrangem o crédito inteiro de cada código. Não somar saldos de meses sucessivos nem atribuir saldos a bens individuais.',
                ['Tributo','Registro','Mês de origem','Mês observado','Código','Crédito apurado na origem','Saldo antes de usos no mês','Desconto no mês','Pedido no mês','Compensação no mês','Saldo final','Linha','Arquivo'],
                saldos,moeda=[6,7,8,9,10,11],meses=[3,4],widths=[16,15,16,16,13,22,23,18,18,20,19,14,48])
        g125,g130,ind=[ler(k,'Planilha') for k in ('055 -','056 -','058 -')]
        fatores=[]
        for i,r in enumerate(ind[1:],2):
            if not r or not r[0]:continue
            if str(r[0])!=cnpj: raise ValueError('CNPJ na 058')
            mes=dt.datetime.strptime(r[2],'%d/%m/%Y') if isinstance(r[2],str) else r[2]
            fatores.append([mes,r[3],r[14],*r[15:20],i])
        if fatores:
            tabela(w,'CIAP','Índices de saídas da consulta 058',
                f'055 com {len(g125)-1} linhas e 056 com {len(g130)-1} linhas de dados. O índice recalculado pela 058 não demonstra apropriação individual. Vazio significa sem dado.',
                ['Mês','Registro','CFOP considerados','Saídas tributadas','Isentas e não tributadas','Exportações','Índice G110 informado','Índice recalculado na 058','Linha 058'],
                fatores,moeda=[4,5,6],meses=[1],widths=[14,16,36,23,23,20,20,22,14])
            for row in w['CIAP'].iter_rows(min_row=5,min_col=7,max_col=8):
                for c in row:c.number_format='0.0000%'
        if 'icms_e111' in fontes:
            ajustes=q("select competencia,cod_aj_apur,descr_compl_aj,vl_aj_apur,linha,arquivo from icms_e111 order by competencia,linha")
            if ajustes:
                tabela(w,'Ajustes ICMS','Ajustes na apuração do ICMS','Registro E111. Verificar o fundamento antes de associar um ajuste ao ativo. O registro geral não comprova uso de crédito por nota.',
                    ['Mês','Código do ajuste','Histórico declarado','Valor do ajuste','Linha E111','Arquivo'],[(data(m),*r) for m,*r in ajustes],moeda=[4],meses=[1],widths=[15,20,66,22,14,46])
        if 'icms_c197' in fontes:
            from bisect import bisect_left
            docs=defaultdict(list)
            for f,l,k in q('select arquivo,linha,chv_nfe from icms_c100 order by arquivo,linha'):
                docs[f].append((l,k))
            itens_nf={(f,l,c) for f,l,c in q('select arquivo,pai_linha,cod_item from icms_c170')}
            aj=[]
            for f,l,m,campos in q('select arquivo,linha,competencia,campos from icms_c197 order by arquivo,linha'):
                j=bisect_left(docs[f],(l,))-1
                if j<0: continue
                ln,k=docs[f][j]
                if k in chaves and (f,ln,campos[2]) in itens_nf:
                    aj.append([data(m),k,ln,l,campos[0],campos[2],Decimal(campos[5].replace(',','.')) if campos[5] else None,f])
            if aj:
                tabela(w,'Ajustes por item','Ajustes C197 possivelmente ligados às entradas','Vínculo indicativo pelo C100 imediatamente anterior no arquivo e código do item C170. Ausência de linha pai no C197. Não comprova crédito do ativo.',
                    ['Mês','Chave da NF-e','Linha C100','Linha C197','Código do ajuste','Código do item','ICMS do ajuste','Arquivo'],aj,meses=[1],moeda=[7],widths=[16,53,15,15,22,22,20,50])
        primeiras=[(k,len(v),sum(v),{
            'Vínculo do papel original':'Conferir o uso do bem e as apropriações. A correspondência da nota não decide o direito.',
            'Anterior à EFD disponível':'O lançamento antecede o início da cobertura fiscal. Conferir documento, uso e histórico patrimonial.',
            'Candidato adicional':'O número e o fornecedor indicam possível vínculo. Resolver data ou valor divergente.',
            'Acerto entre contas':'Há débito e crédito em contas do ativo, sem prova de compra adicional.'}.get(k,'Conferir suporte da entrada.')) for k,v in cont.items()]
        resumo=tabela(w,'Visão geral','Preparação para análise do ativo imobilizado',
            f'{len(lote)} partidas de {br(total)} na ECD. São débitos contábeis em revisão, sem crédito reconhecido. Use a linha AP para conferir as abas Ativo, Itens e Rastreio ativo.',
            ['Conciliação','Partidas','Valor na ECD','Como interpretar'],primeiras+[('Total da base analisada',len(lote),total,'Valores sem duplicação por item de nota ou tributo.')],
            moeda=[3],widths=[33,16,25,66])
        w.move_sheet(resumo,offset=1-len(w.worksheets))
        resumo.auto_filter.ref='A4:D'+str(4+len(primeiras))
        for j,(titulo,exp) in enumerate([
            ('Leia primeiro','Ativo mostra uma linha por lançamento. Itens separa a composição de cada nota e liga os registros às consultas 014 e 040. As dinâmicas originais permanecem nos arquivos BAT.'),
            ('Apropriação anterior','Depreciação mostra os valores do F120. Apropriações compara essas bases com M105 e M505. Não atribua a uma máquina o valor da classe inteira.'),
            ('Pendência antes de quantificar','Identificar o bem, entrada em operação, uso produtivo, histórico de depreciação e créditos. Verificar XML, enquadramento e controles do CIAP. Não converter aquisição em crédito.'),
            ('Empresa e tributos','Estabelecimento, Produtos e Destinatários explicam a atividade. Receita e custo apresenta os meses cobertos. Regimes separa os tributos. Fiscal e Parcelamentos distinguem cobrança e exigibilidade suspensa.')],12):
            resumo.cell(j,1,titulo).font=Font(name='Calibri',size=11,bold=True,color='096780')
            resumo.cell(j,1).alignment=Alignment(wrap_text=True,vertical='center')
            resumo.merge_cells(start_row=j,start_column=2,end_row=j,end_column=4)
            c=resumo.cell(j,2,exp)
            c.font=Font(name='Calibri',size=11,color='1E3A5F')
            c.alignment=Alignment(wrap_text=True,vertical='center')
            resumo.row_dimensions[j].height=56
    tabela(w,'Mapa dos campos','Origem, regra e conferência dos campos','Os JSON de cada ticket apontam para estas abas. As chaves de origem estão nas tabelas analíticas e os hashes em Fontes.',
           ['Ticket','Campo persistido','Origem e critério','Validação'],
           [(nn,k,v,'Conferir linhas da aba e SHA-256 em Fontes') for nn,refs in [('04',refs04),('05',refs05)] for k,v in refs.items()],
           widths=[13,34,68,36])
    assinaturas={p.relative_to(root).as_posix():sha(p) for p in fontes.values()}
    tabela(w,'Fontes','Fontes reutilizadas','Caminhos relativos à cópia da empresa. Os arquivos SPED de origem são referenciados nos parquets e no manifesto da base.',
           ['Referência','Arquivo na cópia','SHA-256'],[(k,p.relative_to(root).as_posix(),assinaturas[p.relative_to(root).as_posix()]) for k,p in sorted(fontes.items())],
           widths=[24,68,72])
    out.mkdir(parents=True)
    w.active=0
    w.save(pasta)
    periodos=defaultdict(list)
    for r in mensal: periodos[r[1]].append(r[0])
    faixas=' • '.join(f'{k}: {min(v):%m/%Y} a {max(v):%m/%Y} ({len(v)} meses)' for k,v in periodos.items())
    anos=' • '.join(f'{a}: {r[0]}, {r[1]}' for a,r in sorted(ecf.items()))
    faltam=sorted({int(r[0][-4:]) for r in trimestres if r[1]=='Sem ECF'})
    mesref=corte.replace(year=corte.year-5,day=1)
    p04=['Confirmar os usos e os cenários setoriais pertinentes a cada produto. O cadastro e o NCM não bastam para concluir elegibilidade.']
    p05=['Confirmar a regra e o evento inicial de cada prazo, os movimentos posteriores à fotografia fiscal e o método de rateio pendente no ticket 02.']
    if faltam:p05.append('Falta comprovar IRPJ e CSLL em '+', '.join(map(str,faltam))+'.')
    custos=sorted({n for _,_,n,_,_,_ in mov if n.lower().startswith('custo')})
    materiais={
        tr/'saidas/04/resumo.md':f'''# Perfil documental — {nome}

{cnae}. Foram confrontadas {len(regs)} competências das EFD. Produtos e destinatários comerciais, sem presumir prestação de serviços, em GLOSSARY.md e contexto.md. Contas de custo rastreadas na ECD: {', '.join(custos) or 'sem conta identificada'}.

Memória: {pasta.name}, abas Estabelecimento, Produtos, Destinatários, Receita e custo e Contas ECD. Perfil persistido em julgamento.json. Pendente de julgamento: {' '.join(p04)}
''',
        tr/'saidas/05/resumo.md':f'''# Regimes e situação fiscal — {nome}

Contribuições: {faixas}. Forma de tributação documentada na ECF: {anos}. {nota_ecf}
Posição de {foto}: {len(deb)} cobranças de {br(soma)} no conjunto. Parcelamento suspenso de {br(susp)} em separado.

Escopo em julgamento.json. Ver ADRs 0002 a 0005 e {pasta.name}, abas Regimes, Incidência mensal, Declarações, Fiscal e Parcelamentos. Pendente de julgamento: {' '.join(p05)}
''',
        an/'GLOSSARY.md':f"""# Glossário do negócio — {nome}

**Atividade** — {cnae}. Cadastro fiscal e ECF 0030.

**Produtos identificados nas vendas** — {', '.join(perfil['produtos'])}. A aba Produtos cruza o item da venda com o cadastro 0200. Não extrapolar para meses sem C180.

**Destinatários** — empresas indicadas nas notas regulares de venda, entre elas {', '.join(perfil['principais_destinatarios'][:3])}. São destinatários comerciais. O cadastro não permite presumir que sejam tomadores de serviços.

**Venda de produção própria** — operação identificada pelo CFOP 5101. O envio a depósito e outras remessas ficam fora do recorte de vendas. Veja Receita e custo.

**Custo vendido** — movimento nas contas de custo dos produtos ou mercadorias vendidos. É distinto do valor de compras de insumos e da aquisição de máquinas.

**Bem do ativo** — item lançado em conta patrimonial. A ficha do bem deve confirmar a função e a data de início de uso. A depreciação é o reconhecimento do custo ao longo do tempo.

**CIAP** — controle de apropriação do ICMS sobre os bens do ativo. A ausência de um registro isolado não confirma crédito adicional.
""",
        an/'contexto.md':f"""# {nome}

CNPJ {cad['CNPJ'][0]} · CNAE {cnae} · {cad['Município'][0]}/{regs[0][3]} · inscrição estadual {regs[0][2]}.

## Atividade e cobertura

O estabelecimento aparece em {len(regs)} competências de {data(regs[0][0]):%m/%Y} a {data(regs[-1][0]):%m/%Y}. Conferência por CNPJ, mês e inscrição em 0000 do ICMS e 0140 das contribuições, com a matriz no 0000 das contribuições. O cadastro fiscal e o 0030 da ECF confirmam o CNAE.

Há vendas de produtos próprios. Exemplo do cadastro de itens: {prod[0][1]}. Os destinatários de mercadorias constam na aba Destinatários. Não inferir tomadores de serviços das notas de venda.

## Receita e custos

Contas de custo identificadas na ECD: {', '.join(custos) or 'sem conta identificada'}. Principais destinatários das vendas no recorte: {', '.join(perfil['principais_destinatarios'])}.
A ECD contém {len([m for m,v in mens.items() if 'vendas' in v and 'custo' in v])} meses com movimentos nas duas classes de contas. Veja Receita e custo e Contas ECD. Não somar a venda fiscal à mesma venda contabilizada. Os meses sem lançamentos identificados ficam vazios. O último mês com movimento contábil no recorte é {data(max(r[0] for r in mov)):%m/%Y}.

## Cenários setoriais

Recortes aplicados na preparação: venda, custo, entrada patrimonial e depreciação. Cenários não aplicados automaticamente: benefícios por produto, elegibilidade industrial e recuperação de crédito. {p04[0]}

Fonte de conferência: Preparação documental/{pasta.name}, abas Estabelecimento a Contas ECD e Mapa dos campos.
""",
        an/'docs/adr/0002-regime.md':f"""# Regime declarado por período — conferência documental

{faixas}. A aba Incidência mensal concilia 003, 0110, M200 e M600. Nos meses sem movimento a declaração de regime vem do 0110. A mudança das contribuições não comprova alteração de IRPJ e CSLL.

O quadro Regimes traz os códigos efetivamente vinculados na 101 por trimestre. As linhas sem DCTF ou DCTFWeb ficam sem confirmação. No quadro Débitos por Código da DCTFWeb, os códigos observados são {', '.join(codweb)}. Não inferir ausência de obrigação a partir da ausência de código.
""",
        an/'docs/adr/0003-forma.md':f"""# Forma de tributação do resultado

{anos}.

Usar a consulta 071, cotejada com a linha 0010 da ECF original, para os períodos documentados. {nota_ecf} As competências sem ECF permanecem pendentes. Ver Regimes e Declarações.
""",
        an/'docs/adr/0004-corte.md':f"""# Corte de cinco anos para triagem

Referência da preparação em {corte:%d/%m/%Y}. O mês de fronteira é {mesref:%m/%Y}. Manter o mês integral, saldos de origem e competências anteriores para rastreio. A análise de prazo é individual por fato, pagamento ou parcela. Não se conclui prescrição por essa comparação de meses.
""",
        an/'docs/adr/0005-situacao.md':f"""# Situação fiscal — posição de {foto}

O relatório registra {len(deb)} cobranças SIEF, no total consolidado de {br(soma)}. O saldo de {br(susp)} em parcelamento suspenso permanece separado. Não somar os dois como exigíveis. Fonte: Situação Fiscal, abas Diagnóstico, Débitos e Parcelamentos Suspensos.

{sit['Tipo']}, emitida em {sit['Emissão']}, com validade indicada até {sit['Validade']}. Cadin: {sit['Cadin (RFB)']}. PGFN: {sit['PGFN']} A fotografia não decide o resultado de processos, a quitação posterior ou a regularidade atual. Não há autorização de regularização.
"""}
    if any(p.exists() for p in materiais): raise FileExistsError('Preservar os produtos anteriores da preparação')
    for p,txt in materiais.items():
        if p.exists(): raise FileExistsError(p)
        salvar(p,txt)
    for n,k,obj,refs,pend in [('04','perfil',perfil,refs04,p04),('05','escopo',escopo,refs05,p05)]:
        obj['preparacao_documental']={'estado':'pendente_de_julgamento','fontes':refs,'pendencias':pend,
                                      'memoria':pasta.relative_to(an).as_posix(),'sha256':sha(pasta)}
        arq=tr/'saidas'/n/'julgamento.json'
        salvar(arq,{k:obj,'limitacoes':pend})
        materiais[arq]=arq.read_text(encoding='utf8')
    salvar(out/'integridade.json',dict(fontes=assinaturas,produtos={p.relative_to(root).as_posix():sha(p) for p in [*materiais,pasta]}))
    db.close()
    conferir(root)


def conferir(root):
    out=root/'2. Diagnóstico/_Análise das consultas/Preparação documental'
    reg=json.loads((out/'integridade.json').read_text(encoding='utf8'))
    base=out.parent.relative_to(root)
    obrigatorios=['.scratch/diagnostico/saidas/04/resumo.md','.scratch/diagnostico/saidas/05/resumo.md',
                  'GLOSSARY.md','contexto.md','docs/adr/0002-regime.md','docs/adr/0003-forma.md',
                  'docs/adr/0004-corte.md','docs/adr/0005-situacao.md','.scratch/diagnostico/saidas/04/julgamento.json',
                  '.scratch/diagnostico/saidas/05/julgamento.json']
    for nome in obrigatorios:
        arq=base/nome
        if arq.as_posix() not in reg['produtos'] or not (root/arq).read_text(encoding='utf8').strip():
            raise ValueError('Produto obrigatório ausente ou vazio: '+nome)
    if not reg['fontes']: raise ValueError('Sem fontes')
    for f,h in {**reg['fontes'],**reg['produtos']}.items():
        p=root/f
        if not p.resolve().is_relative_to(root.resolve()) or not p.is_file() or sha(p)!=h:
            raise ValueError('Integridade: '+f)
    for n,k,keys in [('04','perfil',['nome','cnpj','cnae','atividade','estabelecimentos','movimento_mensal']),
                     ('05','escopo',['regimes','data_referencia','situacao_fiscal'])]:
        p=root/'2. Diagnóstico/_Análise das consultas/.scratch/diagnostico/saidas'/n/'julgamento.json'
        j=json.loads(p.read_text(encoding='utf8'))[k]
        meta=j['preparacao_documental']
        if not all(j.get(x) for x in keys) or not meta['pendencias'] or not meta['fontes']:
            raise ValueError('Faltam elementos de prova no ticket '+n)
        if set(j)-{'preparacao_documental'}!={x.strip() for nomes in meta['fontes'] for x in nomes.split(',')}:
            raise ValueError('Campo sem mapeamento de fonte')
        livro=root/'2. Diagnóstico/_Análise das consultas'/meta['memoria']
        if reg['produtos'].get(livro.relative_to(root).as_posix())!=meta['sha256']: raise ValueError('Memória divergente')
    w=xl.load_workbook(livro,read_only=True,data_only=True)
    if not {'Mapa dos campos','Fontes','Estabelecimento','Receita e custo','Regimes','Fiscal'}<=set(w.sheetnames):
        raise ValueError('Falta memória documental')
    for s in w:
        if s.max_row<5 or not all(x.value for x in s[4]): raise ValueError(s.title)
    w.close()


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('copia',type=Path)
    arg.add_argument('--data',type=dt.date.fromisoformat)
    arg.add_argument('--conferir',action='store_true')
    arg.add_argument('--imobilizado',action='store_true')
    arg.add_argument('--originais',type=Path)
    a=arg.parse_args()
    if a.conferir: conferir(a.copia)
    elif a.data: gerar(a.copia,a.data,a.imobilizado,a.originais)
    else: arg.error('Indique --data AAAA-MM-DD ou --conferir')
