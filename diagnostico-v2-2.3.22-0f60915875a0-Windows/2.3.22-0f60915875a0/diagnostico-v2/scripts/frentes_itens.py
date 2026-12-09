"""Rotinas obrigatórias de PIS/Cofins das consultas de itens. Cada frente tem trilha e resultado próprios."""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

import duckdb
import fastexcel
import openpyxl

from linhas_consultas import gravar
from revisao_ncm import aba,lit


# Identificadores estáveis permitem conferir regressões e levar a frente ao painel.
FRENTES={
 '017_REV':('017','Créditos de revenda','rev','Validar tributação do produto, documento e uso no bloco M.'),
 '017_INS':('017','Créditos de insumos','ins','Identificar atividade e emprego do insumo. Em comércio, segregar industrialização e prestação de serviços.'),
 '017_DEV':('017','Créditos de devolução','dev','Vincular à venda original tributada, à devolução efetiva e ao estorno.'),
 '017_SN':('017','Aquisições do Simples e CST ou regra 73','sn','Conferir opção vigente do fornecedor, produto, exceção legal e ausência de crédito.'),
 '017_BEB':('017','Bebidas frias','beb','Identificar produto, Ex, fabricante e papel da empresa. Segregar lácteas e conferir a regra vigente.'),
 '010_IND':('010','Créditos potencialmente indevidos','ind','Conferir regime do fornecedor, mercadoria, natureza do crédito, devolução, exceções e ajustes.'),
 '010_PRE':('010','ICMS retirado da base até abril de 2023','pre','Confrontar ICMS destacado, base individual e utilização anterior.'),
 '010_POS':('010','ICMS mantido na base desde maio de 2023','pos','Conferir redução já escriturada nos registros M110/M510 antes de apontar risco líquido.'),
 '010_F100':('010','Adequação dos créditos no F100','f100','Conferir participante, natureza e lastro em documento e conta do razão.'),
 '011_ST':('011','Exclusão do ICMS-ST e alíquota por período','st','Confrontar ICMS-ST efetivamente suportado e valores já excluídos. A taxa modal serve à simulação.'),
 '011_TRIB':('011','Tributação indevida','tributada','Confrontar CST de venda, regra efetiva do produto, legislação, ajustes e pagamento.'),
 '011_CFOP':('011','CFOP sem receita e venda de imobilizado','semreceita','Validar documento, baixa no ativo e estorno nas devoluções de compra.'),
 '011_VNT':('011','Vendas não tributadas','vnt','Conferir regra do produto, regime e ajustes por competência antes de qualificar o risco.')}


def base(con,d,code,necessarias):
    manifests=list(d.glob(code+'*.dp.json'))
    if len(manifests)==1:
        m=json.loads(manifests[0].read_text(encoding='utf8'))
        ps=m.get('etapas',{}).get('BASE_INTEGRAL_PRONTA',{}).get('parquets',[])
        if ps and all(Path(p).exists() for p in ps):
            rel=con.read_parquet(ps,union_by_name=True)   # S1 (24/11/2026): projeta como no caminho xlsx
            cols=[c for c in rel.columns if c in set(necessarias)|{'_arquivo','_aba','_linha'}]
            rel.project(', '.join('"%s"'%c.replace('"','""') for c in cols)).create_view('raw'+code,replace=True)
            return
    if len(manifests)>1:raise ValueError('Mais de um manifesto de '+code)
    partes=[f for f in sorted(d.glob(code+' - *.xlsx')) if ' - Dinâmicas' not in f.name]
    if not partes:
        partes = [f for f in sorted((d / 'consultas vazias').glob(code + ' - *.xlsx'))
                  if ' - Dinâmicas' not in f.name]
    selects=[]
    for fi,f in enumerate(partes):
        w=fastexcel.read_excel(f)
        for i,s in enumerate(w.sheet_names):
            if not re.fullmatch(r'(Base|Planilha)(?:\s*[- ]\s*Parte\s*\d+)?',s,re.I):continue
            tabela=w.load_sheet(s,use_columns=necessarias,dtypes='string').to_arrow()
            v=f'read{code}_{fi}_{i}';con.register(v,tabela)
            selects.append(f'select *,{lit(f.name)} _arquivo,{lit(s)} _aba,row_number() over ()+1 _linha from {v}')
    if not selects:raise ValueError(f'Base da consulta {code} indisponível')
    con.execute('create view raw'+code+' as '+' union all by name '.join(selects))


def consulta(con,sql):return con.execute(sql).fetchall()


def executar(d,out):
    d=Path(d);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    con=duckdb.connect()
    con.execute("set memory_limit='500MB'")
    con.execute("set threads=2")
    con.read_parquet(str(out/'Revisão NCM - linhas.parquet')).create_view('ncm')
    con.execute("""create macro numero(x) as try_cast(x as decimal(26,4))""")
    con.execute("""create macro dat(x) as cast(coalesce(try_strptime(x,'%d/%m/%Y'),try_strptime(x,'%Y-%m-%d'),try_strptime(x,'%Y-%m-%d %H:%M:%S')) as date)""")
    con.execute("""create macro bebida(n) as n in ('22021000','22029100','22029900','22030000')""")
    falhas={}
    for code,campos in [('010',['Registros','Conta Contábil','Vlr Base Cálculo Cofins','Vlr Desconto Item','Vlr ICMS']),
                         ('017',['situacao','forma_tributacao','cfop_permite_credito','c170_vl_desc','c170_vl_icms']),
                         ('011',['Registros','Vlr Base Cálculo Cofins','Vlr Desconto Item','Vlr ICMS'])]:
        try:base(con,d,code,campos)
        except Exception as e:falhas[code]=str(e)
    # A competência individualizada exige C170 na mesma filial e mês. Uma mistura de registros
    # consolidados e individualizados não dá prova de omissão de determinada nota.
    if '010' not in falhas:
        con.execute('''create view x010 as select n.*,dat(periodo) dia,r.Registros registro,r."Conta Contábil" conta,
          numero(r."Vlr Base Cálculo Cofins") bc,numero(r."Vlr Desconto Item") desconto,numero(r."Vlr ICMS") icms,
          (try_cast(cst_cofins as int) between 50 and 56 or try_cast(cst_pis as int) between 50 and 56) cred,starts_with(Registros,'C100/C170') individual,
          (coalesce(pis,0)<>0 or coalesce(cofins,0)<>0) tem_valor from ncm n join raw010 r on
          n.arquivo=r._arquivo and n.aba=r._aba and n.linha=r._linha where n.origem='037' ''')
        con.execute('''create view meses as select cnpj, dia, bool_or(individual) individualizado,
          bool_or(registro like 'C190%' or registro like 'C180%') consolidado from x010 group by 1,2''')
        con.execute('''create view f010 as select *,case
               when regra_efetiva='70' and bebida(ncm8) then 'Bebida fria: enquadramento próprio'
               when regra_efetiva='73' then 'Verificar Simples vigente e benefício'
               when regra_efetiva='70' and left(natureza,2)='02' then 'Insumo: verificar atividade e destinação'
               when regra_efetiva='75' then 'Produto com ST: verificar incidência e natureza'
               else 'Conferir crédito escriturado e regra' end detalhe,
           cred and tem_valor and regra_efetiva in ('70','73','75') ind,
           individual and cred and icms>0 and bc>0 and dia<date '2023-05-01'
              and abs((valor-coalesce(desconto,0)-bc)-icms)<=0.02 pre,
           individual and cred and icms>0 and bc>0 and dia>=date '2023-05-01'
              and abs(valor-coalesce(desconto,0)-bc)<=0.02 pos,
           starts_with(registro,'F100') and tem_valor and (try_cast(cst_pis as int) between 50 and 66 or
             try_cast(cst_cofins as int) between 50 and 66) f100 from x010''')
    if '010' in falhas:
        con.execute('create view meses as select null::varchar cnpj,null::date dia,false individualizado,true consolidado where false')
    if '017' not in falhas:
        con.execute('''create view x017 as select n.*,dat(periodo) dia,r.forma_tributacao regime_fornecedor,r.situacao situacao,
             r.cfop_permite_credito permite,numero(r.c170_vl_icms) icms,numero(r.c170_vl_desc) desconto,
             m.individualizado and not m.consolidado periodo_apto,
             (r.situacao in ('Somente EFD-ICMS/IPI','Informado EFD-Contribuições S/ Crédito') and
             coalesce(pis,0)=0 and coalesce(cofins,0)=0 and r.cfop_permite_credito='Sim') sem_credito
             from ncm n join raw017 r on n.arquivo=r._arquivo and n.aba=r._aba and n.linha=r._linha
             left join meses m on n.cnpj=m.cnpj and dat(n.periodo)=m.dia where n.origem='865' ''')
        con.execute('''create view f017 as select *,case when not coalesce(periodo_apto,false) then 'Competência a conciliar'
               when length(regexp_replace(coalesce(participante,''),'[^0-9]','','g'))<>14 then 'Pessoa física ou identificação incompleta'
               when coalesce(regra_efetiva,'') not in ('50','70','72','73','75') then 'Enquadramento do produto pendente'
               else 'Confrontar documento fiscal e uso anterior' end detalhe,
             sem_credito and left(natureza,2)='01' rev,sem_credito and left(natureza,2) in ('02','03') ins,
             sem_credito and left(natureza,2)='12' dev,
             sem_credito and starts_with(regime_fornecedor,'Simples Nacional') and (regra_efetiva='73'
                or try_cast(cst_cofins as int)=73 or try_cast(cst_pis as int)=73) sn,
             bebida(ncm8) or ncm8='21069010' or starts_with(ncm8,'2201') beb,
             valor-coalesce(desconto,0)-case when dia>=date '2023-05-01' then coalesce(icms,0) else 0 end bc
             from x017''')
    if '011' not in falhas:
        con.execute('''create view f011 as select n.*,dat(periodo) dia,r.Registros registro,numero(r."Vlr Base Cálculo Cofins") bc,
           case when not nullif(trim(item),'') is null and not nullif(trim(ncm8),'') is null then 'Item identificado'
                else 'Sem identificação individual do produto' end detalhe,
           lower(natureza)='venda' and try_cast(cst_cofins as int)=1 and cfop in ('5405','6404') st,
           cfop in ('5401','5402','5403','5405','5408','5409','5410','5411','5412','5413','5414','5415','6401','6402','6403','6404',
                    '6408','6409','6410','6411','6412','6413','6414','6415','5655','5656','5657','5667','6655','6656','6657','6667') cfop_st,
           lower(natureza)='venda' and (try_cast(cst_cofins as int)=1 or try_cast(cst_pis as int)=1)
                and (regra_efetiva in ('70','73','75') or bebida(ncm8)) and (pis>0 or cofins>0) tributada,
           (cfop in ('5551','6551','7551','5908','6908','5909','6909','5910','6910','5201','6201','5202','6202','5410','6410','5411','6411')
              or regexp_matches(lower(strip_accents(coalesce(natureza,''))),'transfer|remess|devol|comodato|bonifica|ativo')) and (pis>0 or cofins>0) semreceita,
           lower(natureza)='venda' and (try_cast(cst_pis as int) in (4,6,7) or try_cast(cst_cofins as int) in (4,6,7))
                and regra_efetiva='50' vnt
           from ncm n join raw011 r on n.arquivo=r._arquivo and n.aba=r._aba and n.linha=r._linha where origem='047' ''')
    w=openpyxl.Workbook();w.remove(w.active)
    res={};mensais=[]
    for chave,(codigo,titulo,tag,condicao) in FRENTES.items():
        r={'consulta':codigo,'titulo':titulo,'condicao':condicao};res[chave]=r
        try:
            if codigo in falhas:raise ValueError(falhas[codigo])
            tab='f'+codigo
            n=consulta(con,'select count(*) from '+tab)[0][0]
            esperado=consulta(con,'select count(*) from ncm where origem='+lit({'010':'037','011':'047','017':'865'}[codigo]))[0][0]
            if n != esperado:
                raise ValueError(f'{n} linhas cruzadas de {esperado} linhas de origem')
            if n == 0:
                linhas_fonte = consulta(con, 'select count(*) from raw' + codigo)[0][0]
                if linhas_fonte:
                    raise ValueError(f'Consulta {codigo} tem {linhas_fonte} linha(s) de dados sem origem na revisão NCM')
            alvo=out/(chave+'.parquet');tmp=alvo.with_suffix('.part')
            con.execute('copy (select * from '+tab+' where '+tag+') to '+lit(tmp)+' (format parquet,compression zstd)')
            tmp.replace(alvo)
            grupos=consulta(con,'select dia,count(*),sum(valor),sum(bc),sum(pis),sum(cofins) from '+tab+' where '+tag+' group by 1 order by 1')
            candidatas=sum(x[1] for x in grupos)
            r.update(estado='triagem executada',universo=n,candidatas=candidatas,demais=n-candidatas,detalhe=alvo.name,
                     base_escriturada_ou_recalculada=str(sum((g[3] or Decimal(0)) for g in grupos)),
                     contribuicoes_informadas=str(sum((g[4] or Decimal(0))+(g[5] or Decimal(0)) for g in grupos)))
            if tag in ('pre','pos'):
                r['icms_nos_itens']=str(consulta(con,'select sum(icms) from '+tab+' where '+tag)[0][0] or 0)
            filtros="coalesce(regra_efetiva,'Sem regra'),coalesce(natureza,'Sem natureza'),coalesce(cfop,'Sem CFOP')"
            if codigo=='017':
                criterios="""case when coalesce(periodo_apto,false)=false then 'Conciliação do período'
                    when length(regexp_replace(coalesce(participante,''),'[^0-9]','','g'))<>14 then 'Fornecedor a identificar'
                    when sem_credito is not true then 'Contribuição já informada ou operação fora do recorte'
                    when lower(strip_accents(coalesce(item,''))) like '%lact%' and beb then 'Composição láctea a conferir'
                    when regra_efetiva='50' then 'Regra 50 com documento individualizado e fornecedor PJ'
                    else 'Enquadramento específico ou benefício a verificar' end"""
                filtros+=","+criterios
            colunas=4 if codigo=='017' else 3
            ordem=','.join(str(i+1) for i in range(colunas))
            detalhe=consulta(con,'select '+filtros+',count(*),sum(valor),sum(bc),sum(pis),sum(cofins) from '+tab+
                       ' where '+tag+' group by '+ordem+' order by sum(valor) desc nulls last')
            aba(w,chave,['Regra efetiva','Natureza','CFOP']+(['Qualificação'] if codigo=='017' else [])+
                ['Linhas','Valor dos itens','Base de referência','PIS informado','Cofins informada'],detalhe)
            if codigo=='017':
                rec=[x for x in detalhe if x[3].startswith('Regra 50')]
                r['pj_individualizado_regra50']={'linhas':sum(x[4] for x in rec),'base':str(sum((x[6] or Decimal(0)) for x in rec))}
            if chave=='011_ST':
                # O universo da frente é a venda com ICMS-ST na condição de substituído (CST 01, CFOP 5405/6404).
                # 'universo' continua a contar todas as linhas da 011 porque o checklist confere universo = candidatas + demais.
                outros=consulta(con,"select cfop,count(*) from f011 where cfop_st and not st group by 1 order by 1")
                r.update(universo_criterio=candidatas,criterio_universo='venda, CST Cofins 01, CFOP 5405/6404',
                         outros_cfop_st={c:k for c,k in outros})
                if not candidatas:
                    r['sem_ocorrencia']=('Nenhuma venda com CST Cofins 01 e CFOP 5405/6404 nas '+str(n)+' linhas da 011'+
                        ('; CFOP de ST fora do critério: '+', '.join(f'{c} ({k})' for c,k in outros) if outros else '')+'.')
            mensais.extend((chave,)+g for g in grupos)
        except Exception as e:r.update(estado='pendente de execução',erro=str(e))
    aba(w,'Frentes obrigatórias',['Frente','Consulta','Análise','Estado','Linhas de origem','Linhas selecionadas','Demais linhas','Critério','Trilha'],
        [(k,v['consulta'],v['titulo'],v['estado'],v.get('universo'),v.get('candidatas'),v.get('demais'),v.get('erro') or v['condicao'],v.get('detalhe')) for k,v in res.items()])
    aba(w,'Por competência',['Frente','Competência','Linhas','Valor dos itens','Base de referência','PIS informado','Cofins informada'],mensais)
    w.move_sheet('Frentes obrigatórias',offset=-(len(w.sheetnames)-2))
    aba(w,'Leitura',['Assunto','Critério'],[
          ('Abrangência','Cada frente informa o número de linhas da consulta, o recorte e o complemento. A mesma linha pode merecer mais de um teste.'),
          ('Valores','Os valores dos itens, bases e contribuições escrituradas têm naturezas distintas. Somar as frentes geraria duplicidade.'),
          ('017','A coluna de base considera o valor do item e os descontos. A partir de maio de 2023 desconta também o ICMS informado. Período, fornecedor e regime exigem conferência.'),
          ('010','Os dois recortes de ICMS identificam coincidências aritméticas no C170. Ajustes, outros redutores e períodos consolidados requerem conciliação separada.'),
          ('011','O C175 sem identificação do produto permanece no universo. A análise de tributação por NCM exige a discriminação dos itens.'),
          ('Simulação ICMS-ST','A taxa modal não comprova quanto foi retido nas compras. O cálculo por data e o documento de origem são evidências diferentes.')])
    p=out/'Frentes obrigatórias 010 011 017.xlsx'
    tmp=p.with_suffix('.part.xlsx');w.save(tmp);w.close();tmp.replace(p)
    gravar(out/'frentes-itens.json',res)
    con.close()
    return res


if __name__=='__main__':
    import sys
    r=executar(*sys.argv[1:3])
    for k,x in r.items():print(k,x['estado'],x.get('candidatas'),x.get('erro',''))
