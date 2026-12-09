"""Contratos da seleção WGM sem Excel, executor ou acesso a ambientes externos."""
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import qualidade_comercial as q


def ponto(chave, valor, tipo='Oportunidade', soma=True):
    return dict(id=chave, origens={chave: [chave+'-1']}, title=chave, aba='99 '+chave,
                type=tipo, tax='ICMS', v=valor, jur='Pacificado', totalizar=soma, radar=soma,
                desc='Situação', rec='Conferir', law='Norma', condicao='Condição', grade='Baixo', name=chave)


def test_grade_resumida_preserva_frase_inteira_e_texto_da_origem():
    texto = 'A empresa registrou R$ 1.234,56. ' + 'Detalhe da apuração ' * 14
    p = dict(ponto('A', 10), desc=texto, rec='Revisar os documentos')
    doc = dict(termo_wgm={}, escopo_wgm={'potencial': True})
    assert q._grade_textos(doc, p) == (texto, p['rec'])
    revisado = 'A empresa registrou o mesmo crédito duas vezes.'
    cfg = {'situacoes_sumario': {'A': {'texto': revisado, 'fonte': q.assinatura_situacao_sumario(p)}}}
    doc['situacoes_sumario'] = q._situacoes_sumario(cfg, [p])
    assert q._grade_textos(doc, p) == (revisado, p['rec'])
    assert p['desc'] == texto
    assert q._grade_textos({}, p) == (texto, p['rec'])
    with pytest.raises(ValueError, match='alteração do apontamento'):
        q._situacoes_sumario(cfg, [dict(p, v=11)])
    cfg['situacoes_sumario']['A']['texto'] = 'Veja a situação na evidência.'
    with pytest.raises(ValueError, match='explicar o fato'):
        q._situacoes_sumario(cfg, [p])


def selecao(pontos, ids):
    ativos = [dict(id=k, ativo=True, parcelas=[dict(id=k+'-1', ativo=True)]) for k in ids]
    with patch.object(q.C, 'para_canal', return_value=dict(itens=ativos)):
        return q.projetar(dict(diagnostico='v', pontos=pontos), dict(versao_diagnostico='v'), {})


def test_escopo_completo_condicionado_e_revisao_isolada(tmp_path):
    pac = tmp_path/'Execucoes PF'/'diagnosticos'/'v'
    pac.mkdir(parents=True)
    q.C.gravar_atomico(tmp_path/'julgamento.json',dict(carteira={}))
    p = dict(ponto('A',10),documentos='Notas',base_sha256='b',memoria_sha256='m')
    cart = dict(itens=[dict(id='A',tipo='Oportunidade',parcelas=[dict(classe='estimada')])])
    fonte = dict(origem='A',pacote='v',tipo='Oportunidade',base='base',base_sha256='b',
                 arquivo='memoria',sha256='m',valor=10,calculo='Base vezes taxa',
                 confronto=dict(linhas=2,medida='Crédito'))
    doc = q._escopo_tecnico(dict(pontos=[p],pendentes=[],arquivados={}),cart,pac,{'A':fonte})
    item = doc['pontos'][0]
    assert item['condicionado'] and not item['radar'] and not item['totalizar'] and p['totalizar']
    cart['itens'].extend([dict(id='B',revisao_material='nova'),dict(id='C',dependencias=['B'])])
    assert set(q.retidos(doc,cart,{}))=={'B','C'}
    assert not q.retidos(doc,cart,dict(decisoes={'B':dict(estado='mantida',revisao_material='nova')}))


def test_sem_nominal_exige_registro_e_base_integros(tmp_path):
    import atualizacao_pf as a
    arq = tmp_path/'base.xlsx'
    arq.write_bytes(b'fonte')
    reg = tmp_path/'achados.json'
    achado = dict(id='X',tipo='Risco',status='pendente',base=arq.name,base_sha256=q.sha(arq),valor=None)
    q.C.gravar_atomico(reg,dict(achados=[achado]))
    q.C.gravar_atomico(tmp_path/'diagnostico.json',dict(registro_sha256=q.sha(reg)))
    i = dict(id='X',tipo='Risco',parcelas=[dict(valor=None)])
    prova,erro = a._vinculo_tecnico(tmp_path,i,achado,{})
    assert not erro and prova['sem_nominal'] and not prova.get('confronto')
    arq.write_bytes(b'fonte alterada')
    assert a._vinculo_tecnico(tmp_path,i,achado,{})[0] is None


def test_potencial_independe_de_disponibilidade_e_considera_selecao():
    cart = dict(itens=[dict(id=k,tipo='Oportunidade',parcelas=[dict(classe='estimada',efeito='uso_futuro')],
                            sobreposicao_rel=[dict(id='B',tipo='a_conciliar')] if k=='A' else [])
                       for k in ('A','B','C')])
    lista = [dict(ponto(k,v),condicionado=True,documentos='Nota fiscal',totalizar=False)
             for k,v in [('A',50),('B',30),('C',20)]]
    q._somar_potencial(lista,cart)
    assert [p['id'] for p in lista if p['totalizar']]==['A','C']
    q._somar_potencial(lista[1:],cart)
    assert lista[1]['totalizar'] and lista[2]['totalizar']
    assert sum(q.liquido(p) for p in lista[1:])==50


def test_grupos_legados_exigem_livro_conferido_e_ids(tmp_path):
    import openpyxl
    pac = tmp_path / 'diagnosticos' / 'pac'
    pasta = tmp_path / 'apresentacoes' / 'pac' / 'revisao'
    pac.mkdir(parents=True)
    pasta.mkdir(parents=True)
    arq = pasta / 'candidato.xlsx'
    wb = openpyxl.Workbook()
    wb.active.title = 'Riscos'
    wb.active['A1'] = 'Riscos estimados — IPI'
    wb.active['G11'] = 'A · F12'
    wb.save(arq)
    dados = {'A': {'tipo': 'Risco'}}
    q.C.gravar_atomico(pac / 'achados.json', dados)
    q.C.gravar_atomico(pasta / 'estado.json', dict(versao_analise='pac', estado='concluída', arquivo=arq.name))
    grupo = dict(nome='IPI', titulo=wb.active['A1'].value, aba='Riscos', ids=['A'])
    conf = dict(pacote='pac', sha256=q.sha(arq), grupos=[grupo], falhas=[])
    doc = dict(pacote='pac', sha_sumario=q.sha(arq), grupos=[grupo], sha_achados=q.sha(pac / 'achados.json'))
    q.C.gravar_atomico(pasta / 'grupos.json', doc)
    assert not q.grupos_revisados(pac, dados)
    q.C.gravar_atomico(pasta / 'conferencia.json', conf)
    assert q.grupos_revisados(pac, dados)['A']['grupo'] == 'IPI'
    with pytest.raises(ValueError, match='origens'):
        q.grupos_revisados(pac, {'A': {'tipo': 'Oportunidade'}})
    arq.write_bytes(b'modificado')
    assert not q.grupos_revisados(pac, dados)


def test_grupo_legado_nao_confunde_insumo_e_tributo():
    from estrategia_tributos import grupo_legado
    item = dict(tipo='Oportunidade', titulo='Crédito de IPI', fundamento='Regra do imposto', tributo='COFINS')
    assert grupo_legado(item, 'CRED_IPI') == 'IPI'
    assert not grupo_legado(item, 'CRED_ICMS')
    assert not grupo_legado(dict(item, titulo='IPI na base de PIS/COFINS'), 'CRED_IPI')
    assert q.grupo_comercial(dict(item, grupo_comercial='IPI')) == 'IPI'
    assert q.grupo_comercial(dict(item, tributo='ICMS', grupo_comercial='IPI')) == 'ICMS'


def test_confronto_exige_duas_medidas_e_hash(tmp_path):
    import openpyxl
    f = tmp_path/'base.xlsx'
    w = openpyxl.Workbook()
    s = w.active
    s.append(['Apuração original','Apuração revista','Diferença tributária'])
    s.append([12,9,3])
    w.save(f)
    prova = dict(base=f.name,base_sha256=q.sha(f),tipo='Oportunidade',valor=3)
    assert q.confronto_assinado(tmp_path,prova)['revisto']==9
    s['B2']=None
    w.save(f)
    with pytest.raises(ValueError,match='base de confronto'):
        q.confronto_assinado(tmp_path,prova)
    assert q.confronto_assinado(tmp_path,dict(prova,base_sha256=q.sha(f))) is None
    s['B2']=11
    w.save(f)
    assert q.confronto_assinado(tmp_path,dict(prova,base_sha256=q.sha(f))) is None


def test_legado_compara_escrituracao_sem_inferir_zero():
    cols = ('vl_pis','vl_cofins','vl_item')
    a = dict(tipo='Oportunidade', valor=9.25,
             calculo=dict(base_coluna='base', aliquota_pis=.0165, aliquota_cofins=.076),
             memoria=dict(aproveitado=0, bruto=9.25, liquido=9.25,
                          recuperacao=dict(natureza='credito_escritural'), colunas={'base':'[vl_item] * {fracao}'},
                          parametros={'fracao':{'valor':.5}}))
    assert q._comparar_memoria(cols, [(0,0,200)], a)[2] == [0,9.25,9.25]
    for linha in ((0,None,200),(0,1,200),(0,0,199),(0,0,None)):
        assert q._comparar_memoria(cols,[linha],a) is None
    assert q._comparar_memoria(cols,[(0,0,200)],dict(a,deducoes=[1])) is None


def test_risco_com_medidas_independentes():
    a = dict(tipo='Risco',valor=1,memoria=dict(aproveitado=0,bruto=1,liquido=1),
             calculo=dict(base_coluna='excesso',aliquota_pis=.02,aliquota_cofins=.08))
    cols = ('bc','esperada','excesso','aliquota')
    assert q._comparar_memoria(cols,[(20,10,10,.1)],a)[2] == [2,1,1]
    assert q._comparar_memoria(cols,[(9,-1,10,.1)],a) is None
    a['calculo'] = dict(valor_coluna='Valor')
    cols = ('Memoria','Fonte','Base','Valor','Tributo')
    linha = ('ECF 11,00 - DCTF/DARF 10,00','ECF',11,1,'CSLL')
    assert q._comparar_memoria(cols,[linha],a)[2] == [10,11,1]
    assert q._comparar_memoria(cols,[('ECF 11,00',*linha[1:])],a) is None


def test_recorte_de_codigo_separa_volume_de_delta_e_rejeita_adulteracao(tmp_path):
    import openpyxl
    pac = tmp_path/'Execucoes PF/diagnosticos/exemplo'
    pac.mkdir(parents=True)
    f = pac/'base.xlsx'
    w = openpyxl.Workbook()
    w.active.append(['Codigo_SPED','Codigo_DCTFWeb','Declarado_DCTFWeb_nao_cumulativo',
                     'Debito_SPED_cumulativo','Pago_DARF','Compensado_DCOMP','Vlr Divergencia'])
    w.active.append(['a','b',100,100,60,40,100])
    w.save(f)
    a = dict(id='p',tipo='Risco',valor=100,base=f.name,base_sha256=q.sha(f),
             memoria=dict(pasta=dict(sha256='a'*64)))
    q.C.gravar_atomico(pac/'achados.json',dict(achados=[a]))
    r = dict(pacote=pac.name,base=f.name,base_sha256=q.sha(f),memoria_sha256='a'*64,valor_legado=100,
             linhas=1,apuracao=dict(original=100,revista=100,diferenca_monetaria=0,darf=60,dcomp=40))
    arquivo = tmp_path/'julgamento.json'
    def gravar():
        q.C.gravar_atomico(arquivo,dict(carteira={'p':dict(confronto_tributario_wgm=r)}))
    gravar()
    p = dict(a,origem='p',pacote=pac.name,sha256='a'*64,recorte_sha256=q.assinatura(r))
    c = q.confronto_assinado(pac,p)
    assert c['volume']==100 and c['diferenca']==0
    r['apuracao'].update(darf=70,dcomp=30)
    gravar()
    assert q.confronto_assinado(pac,p) is None
    assert q.confronto_assinado(pac,dict(p,recorte_sha256=q.assinatura(r))) is None


def test_rateio_usa_precisao_das_duas_contribuicoes(tmp_path):
    import openpyxl
    pac = tmp_path/'Execucoes PF/diagnosticos/exemplo'
    pac.mkdir(parents=True)
    f = pac/'base.xlsx'
    w = openpyxl.Workbook()
    w.active.append(['Vlr Base Cálculo Cofins','Vlr PIS','Vlr Cofins'])
    w.active.append([433655.79,7155.32,32957.84])
    w.save(f)
    a = dict(id='p',tipo='Risco',valor=12178.20,base=f.name,base_sha256=q.sha(f),
             calculo=dict(base_coluna='rateio',aliquota_pis=.0165,aliquota_cofins=.076),
             memoria=dict(pasta=dict(sha256='a'*64),colunas={'rateio':'[Vlr Base Cálculo Cofins] * {fracao_cumulativa}'},
                          parametros=dict(fracao_cumulativa=dict(valor=.303596))))
    q.C.gravar_atomico(pac/'achados.json',dict(achados=[a]))
    r = dict(pacote=pac.name,base=f.name,base_sha256=q.sha(f),memoria_sha256='a'*64,valor_legado=a['valor'],
             linhas=1,dependencia='Comprovar vínculo',apuracao=dict(original=40113.16,revista_cenario=27934.97,diferenca=12178.20))
    def ler():
        q.C.gravar_atomico(tmp_path/'julgamento.json',dict(carteira={'p':dict(confronto_tributario_wgm=r)}))
        return q.confronto_assinado(pac,dict(a,origem='p',pacote=pac.name,sha256='a'*64,recorte_sha256=q.assinatura(r)))
    c = ler()
    assert c['linhas']==2 and c['diferenca']==12178.20 and c['dependencia']==r['dependencia']
    r['apuracao']['diferenca'] = 12178.19
    assert ler() is None


def test_recibo_multifonte_rejeita_troca_de_uma_das_fontes(tmp_path):
    import pytest
    controle = tmp_path/'diagnostico/analise/controle'
    (controle/'evidencias').mkdir(parents=True)
    fontes = []
    for nome in ('apuracao','quitacao'):
        arq = tmp_path/nome
        arq.write_bytes(nome.encode())
        fontes.append(dict(fonte=nome,sha256=q.sha(arq)))
    rev = dict(pacote='v')
    rec = dict(origem='a',revisao=rev,confronto=dict(fontes=fontes))
    digest = q.assinatura(rec)
    q.C.gravar_atomico(controle/'evidencias'/(digest+'.json'),rec)
    q.C.gravar_atomico(controle.parent/'julgamento.json',dict(carteira={'a':dict(confronto_tributario_wgm=rev)}))
    args = (dict(recortes={'a':digest}),controle,dict(itens=[],versao_diagnostico='v'))
    q._conferir_recortes_revistos(*args)
    (tmp_path/'quitacao').write_bytes(b'outro documento')
    with pytest.raises(ValueError, match='fonte do confronto alterada'):
        q._conferir_recortes_revistos(*args)


def test_contribuicoes_separam_sobreposicao_e_estorno_do_debito(tmp_path):
    import pytest
    from decimal import Decimal, ROUND_HALF_UP
    def num(v):
        return Decimal(str(v))
    def cent(v):
        return v.quantize(Decimal('.01'),ROUND_HALF_UP)
    (tmp_path/'bases').mkdir()
    f = tmp_path/'bases/p_memoria.xlsx'
    f.write_bytes(b'memoria de teste')
    def validar(r,ap,valor,params,formulas):
        m = dict(recuperacao=dict(natureza='realizacao_condicionada'),
                 pasta=dict(sha256=q.sha(f),valor_formula=valor),colunas=formulas,
                 parametros={k:dict(valor=v) for k,v in params.items()})
        a = dict(id='p',valor=valor,memoria=m,calculo=dict(pis_coluna='p',cofins_coluna='c'))
        return q._contribuicoes_wgm(tmp_path,a,ap,[r],num,cent)[2]
    r = {'Vlr Base Cálculo PIS/Cofins':100,'Vlr Base Cálculo - STF':90,
         'Vlr Diferença Base':10,'Vlr ISS - Rateio':10}
    ap = dict(original=2.99,revista=2.7,diferenca_dos_totais=.29,ocorrencias=.3,
              sobreposicao=.06,liquido=.24,reconciliacao_por_tributo={})
    for t,taxa,orig,desvio in [('PIS',1,.99,.01),('Cofins',2,2,0)]:
        r.update({'Alíquota '+t:taxa,'Vlr '+t:orig,'Vlr '+t+' - STF':taxa*.9,'Vlr Diferença '+t:taxa/10})
        ap['reconciliacao_por_tributo'][t] = dict(original_escriturado=orig,revisto_escriturado=taxa*.9,
            diferenca_antes_de_arredondar_pontas=taxa/10,variacao_arredondamento=desvio,
            distribuicao_desvio={format(desvio,'.2f'):1})
    def iss():
        return validar(r,ap,.24,dict(fator=.8),dict(p='[Vlr Diferença PIS] * {fator}',c='[Vlr Diferença Cofins] * {fator}'))
    assert iss()['liquido']==.24
    with pytest.raises(ValueError):
        ap['sobreposicao'] = .05
        iss()
    ap['sobreposicao'] = .06
    with pytest.raises(ValueError):
        r['Vlr Base Cálculo - STF'] = 89
        iss()
    r = {'Vlr Base Cálculo PIS':100,'Vlr Base Cálculo Cofins':100,'Vlr PIS':2,'Vlr Cofins':6,
         'Excesso_bruto':4,'Debito_cumulativo':4,'Estorno_vinculado':2,'Liquido':2,'p':.5,'c':1.5}
    ap = dict(excesso_bruto=4,estorno_estimado=2,efeito_liquido=2)
    def obra():
        return validar(r,ap,2,dict(dif_pis=.01,dif_cofins=.03,aliq_pis_nc=.02,aliq_cofins_nc=.06,
            razao_credito_receita=.25),{h:'[Vlr Base Cálculo PIS] * {dif_'+t+'} - [Vlr Base Cálculo PIS] * '
            '{razao_credito_receita} * {aliq_'+t+'_nc}' for t,h in [('pis','p'),('cofins','c')]})
    assert obra()['desconto']==2
    with pytest.raises(ValueError):
        r.update(p=.51,c=1.49)
        obra()


def test_teto_exige_competencia_classe_e_quitacao():
    c = dict(teto_por_mes={'2025-08': 60}, volume=100, diferenca=0)
    p = dict(competencia='2025-08', valor=60, classe='estimada', quitacao='compensacao')
    def ok(*ps):
        return q.teto_conciliado(dict(tipo='Risco',parcelas=ps),c)
    assert ok(p)
    assert not ok(p,p)
    for alteracao in (dict(valor=100),dict(competencia='2025-09'),dict(classe='confirmada'),
                      dict(quitacao='pagamento'),dict(demonstrado=True)):
        assert not ok(dict(p,**alteracao))


def test_recorte_assinado_reproduz_medidas_sem_trocar_a_memoria(tmp_path):
    import openpyxl
    pac = tmp_path/'Execucoes PF/diagnosticos/pacote'
    pac.mkdir(parents=True)
    f = pac/'dados.xlsx'
    w = openpyxl.Workbook()
    w.active.append(['Escriturado','Calculado'])
    w.active.append([20,15])
    w.active.append([11,9])
    w.save(f)
    a = dict(id='p',tipo='Risco',valor=10,base=f.name,base_sha256=q.sha(f),
             memoria=dict(pasta=dict(sha256='f'*64)))
    q.C.gravar_atomico(pac/'achados.json',dict(achados=[a]))
    rec = dict(coluna_original='Escriturado',coluna_revista='Calculado',linhas=[2,3])
    ap = dict(original=31,revista=24,diferenca=7,recorte_analitico=rec)
    rev = dict(pacote=pac.name,base=f.name,base_sha256=q.sha(f),memoria_sha256='f'*64,valor_legado=10,
               linhas=2,apuracao=ap)
    def conferir():
        q.C.gravar_atomico(tmp_path/'julgamento.json',dict(carteira={'p':dict(confronto_tributario_wgm=rev)}))
        return q.confronto_assinado(pac,dict(a,origem='p',pacote=pac.name,sha256='f'*64,recorte_sha256=q.assinatura(rev)))
    def assinar():
        ap['recorte_sha256'] = q.assinatura(['p',pac.name,q.sha(f),'f'*64,rec])
    assinar()
    c = conferir()
    assert c['material'] and c['diferenca']==7 and c['legado']==10
    rec['linhas'] = [2,2]
    assert conferir() is None
    assinar()
    assert conferir() is None


def test_saldo_reconstituido_por_tributo(tmp_path):
    import openpyxl
    f = tmp_path/'movimento.xlsx'
    w = openpyxl.Workbook()
    s = w.active
    nomes = ['saldo declarado 2025-12','créditos acumulados','descontado no mês acumulado',
             'descontado de anteriores acumulado']
    s.append([t+' '+campo for t in ('PIS','COFINS') for campo in nomes]+['Vlr Saldo Excedente'])
    s.append([10,20,9,3,18,50,24,12,6])
    w.save(f)
    prova = dict(base=f.name,base_sha256=q.sha(f),tipo='Risco',valor=6)
    r = q.confronto_assinado(tmp_path,prova)
    assert (r['original'],r['revisto'],r['diferenca'])==(28,22,6)
    assert [v['diferenca'] for v in r['composicao']]==[2,4]
    s['I2']=5
    w.save(f)
    assert q.confronto_assinado(tmp_path,dict(prova,base_sha256=q.sha(f))) is None


def test_ipi_sem_pedido_exige_confronto_por_trimestre(tmp_path):
    import openpyxl
    f = tmp_path / 'saldo.xlsx'
    w = openpyxl.Workbook()
    s = w.active
    s.append(['CNPJ','Trimestre','Créditos IPI E520','Débitos IPI E520',
              'Estorno mudança finalidade E530 101','Ressarcível do trimestre',
              'PER transmitido E530 103','Referência PER','Saldo não pedido',
              'Fator_obra','Saldo líquido de obra'])
    linha = ['matriz','2024Q3',125,20,5,100,0,None,100,0.25,75]
    s.append(linha)
    def conferir(valor=75):
        w.save(f)
        return q.confronto_assinado(tmp_path,dict(base=f.name,base_sha256=q.sha(f),
                                                  tipo='Oportunidade',valor=valor))
    r = conferir()
    assert (r['original'],r['revisto'],r['diferenca']) == (0,75,75)
    for cel, v in [('G2',1),('G2',None),('H2','pedido'),('J2',0.3),('D2',19)]:
        s[cel] = v
        assert conferir() is None
        s[cel] = linha[s[cel].column-1]
    s.append(linha)
    assert conferir(150) is None


def test_rateio_exige_que_a_taxa_reproduza_a_diferenca(tmp_path):
    import openpyxl
    f = tmp_path/'rateio.xlsx'
    w = openpyxl.Workbook()
    s = w.active
    s.append(['Vlr DIFAL Pago','Participacao Obra','Vlr DIFAL Material Obra'])
    s.append([120,0.25,30])
    w.save(f)
    prova = dict(tipo='Oportunidade',base=f.name,valor=30,base_sha256=q.sha(f))
    detalhe = []
    assert q.confronto_assinado(tmp_path,prova,analitico=detalhe)['revisto']==90
    assert detalhe==[(2,120,90,30)]
    s['B2']=0.20
    w.save(f)
    assert q.confronto_assinado(tmp_path,dict(prova,base_sha256=q.sha(f))) is None


def test_indice_tecnico_parcial_nao_libera_carteira(tmp_path):
    arquivo = tmp_path/'carteira.json'
    q.C.gravar_atomico(arquivo, dict(versao=1,itens=[]))
    indice = tmp_path/'evidencias_wgm.json'
    for campo in ('pendentes','consolidacoes_pendentes'):
        with pytest.raises(ValueError,match='incompletas'):
            q.congelar(tmp_path,arquivo,indice,materializado={campo:['teste']})
        assert not indice.exists()


def test_numero_nao_e_chave():
    dados = [ponto('r', 100, 'Risco'), ponto('a', 12), ponto('b', 50, soma=False), ponto('c', 90)]
    dados[1]['rec'] = 'Ver {c}'
    a = selecao(dados, 'rabc')
    b = selecao(dados, 'rab')
    assert [(p['ordem'], p['id']) for p in a] == [(1,'c'), (2,'b'), (3,'a'), (4,'r')]
    assert a[2]['rec'] == 'Ver 01' and b[1]['rec'] == 'Ver (fora da seleção)'
    assert [sum(p['v'] for p in grupo) for _,grupo in q.totalizar(b)] == [12,0,12,100]
    assert dados[1]['rec'] == 'Ver {c}'


def test_radar_sem_duplicacao_na_reordenacao():
    dados = [ponto('a', 12), ponto('b', 50)]
    assert q.diferencas_radar(selecao(dados, 'ab'), selecao(dados, 'a')) == {
        'incluir': [], 'retirar': ['b'], 'alterar': []}


def test_nao_expoe_parcela_retirada():
    p = ponto('a', 50)
    p['origens']['a'].append('a-2')
    with pytest.raises(ValueError, match='recorte parcial'):
        selecao([p], 'a')
    with pytest.raises(ValueError, match='faltam evidências'):
        selecao([], 'b')


def test_moeda_invariante():
    assert q.br(1000001.5) == 'R$ 1.000.001,50'
    assert q.br(0) == 'R$ 0,00'


def test_grupo_derivado_nao_substitui_evidencia():
    import resumo_pontos as resumo
    assert q.grupo_comercial({'tributo': 'CSLL'}) == 'IRPJ/CSLL'
    assert q.grupo_comercial({'tributo': 'ICMS', 'grupo_comercial': 'IPI'}) == 'ICMS'
    assert q.grupo_comercial({'tributo': 'ICMS', 'executivo': {'tributo_origem': 'IPI'}}) is None
    assert resumo.classificacao({'tipo': 'Risco', 'grau': 'Baixo'}) == 'Classificação pendente'
    assert resumo.classificacao({'classificacao': 'Não Pacificado'}) == 'Não pacificado'


def test_assinatura_preserva_selecao_mas_bloqueia_divergencia():
    cart = dict(itens=[dict(id='a', tributo='ICMS', valor=12)])
    doc = dict(carteira=q.assinatura_tecnica(cart), pontos=[ponto('a', 12)])
    cart['atualizacao_incremental'] = {'recibos': {}}
    cart['itens'][0]['grupo_comercial'] = 'ICMS'
    q.conferir_carteira(doc, cart)
    cart['itens'][0]['grupo_comercial'] = 'IPI'
    with pytest.raises(ValueError, match='grupo comercial'):
        q.conferir_carteira(doc, cart)
    cart['itens'][0]['valor'] = 13
    with pytest.raises(ValueError, match='carteira mudou'):
        q.conferir_carteira(doc, cart)


def test_reconstituir_carteira_nao_admite_edicao_de_recorte(tmp_path):
    from copy import deepcopy
    pasta = tmp_path / '2. Diagnóstico/_Análise das consultas/_controle_fluxo'
    orig = dict(versao_diagnostico='v', itens=[dict(id='a', tributo='ICMS', tese_consolidacao='T',
                parcelas=[dict(id='a-1', valor=12, competencia='2025-01')])])
    doc = dict(carteira=q.assinatura(orig), pontos=[ponto('a', 12)])
    copia = pasta / 'revisoes_incrementais/origem.json'
    q.C.gravar_atomico(copia, orig)
    copia.rename(copia.with_name(q.sha(copia)+'.json'))
    cart = deepcopy(orig)
    cart['itens'][0]['recortes_consolidados'] = ['2025-01']
    q.conferir_carteira(doc, cart, pasta=pasta)
    cart['itens'][0]['recortes_consolidados'] = ['2025-02']
    with pytest.raises(ValueError, match='carteira mudou'):
        q.conferir_carteira(doc, cart, pasta=pasta)


def test_contrato_avulso_sem_falso_vinculo(tmp_path, monkeypatch):
    from openpyxl import Workbook
    cat = Workbook()
    cat.active.title = 'Achados'
    cat.active.append(['Código', 'Nome', 'Grupo', 'Esfera', 'Natureza'])
    cat.active.append(['EX', 'Retenção', 'CSLL', 'Federal', 'Oportunidade'])
    cat.save(tmp_path / 'catalogo.xlsx')
    monkeypatch.setattr(q, 'catalogo_radar', lambda: tmp_path / 'catalogo.xlsx')
    wb = Workbook()
    ws = wb.active
    ws.title = 'Sumário Executivo'
    ws['A2'] = 'CNPJ 11.222.333/0001-81'
    ps = [ponto('Retenção', 12), ponto('Outra retenção', 15, 'Risco')]
    for n, p in enumerate(ps, 3):
        p.update(adaptador=n, tax='IRPJ/CSLL')
        texto = ' | '.join(p[k] for k in ('title', 'tax', 'jur', 'desc', 'rec'))
        ws.append([p['id'], p['name'], p['tax'], texto, p['v'], None, p['grade'], p['law']])
    arq = tmp_path / 'livro.xlsx'
    wb.save(arq)
    r = q.conferir_radar(arq, ps)
    assert r['catalogo'] == {'Retenção': 'EX'} and r['avulsos'] == ['Outra retenção']
    assert not r['gravacao_autorizada']
    assert r['contrato']['linhas'][1]['campos']['tributo'] == 'IRPJ/CSLL'
    ps[0]['type'] = 'Risco'
    with pytest.raises(ValueError, match='incompatível'):
        q.conferir_radar(arq, ps)


def test_datas_wgm_preservam_a_ordem_brasileira_e_o_mes_da_fonte():
    from datetime import date
    from wgm_apresentacao import COMPETENCIA, DATA, data_fonte, formato_temporal

    assert data_fonte('01/12/2021', DATA) == date(2021, 12, 1)
    assert data_fonte('11/02/2025', DATA) == date(2025, 2, 11)
    assert data_fonte('2026-03-24T00:00:00', DATA) == date(2026, 3, 24)
    assert data_fonte(20052026, DATA) == date(2026, 5, 20)
    assert data_fonte('2025-06', COMPETENCIA) == date(2025, 6, 1)
    assert data_fonte('2025-06', DATA) is None
    assert data_fonte('2025Q2', COMPETENCIA) is None
    assert formato_temporal('dt_ini') == COMPETENCIA
    assert formato_temporal('dt_doc') == DATA
    assert formato_temporal('Número Documento') is None
    with pytest.raises(ValueError):
        data_fonte('02/29/2025', DATA)


def test_periodos_wgm_usam_competencias_assinadas_e_preservam_tributo():
    from datetime import date
    from wgm_apresentacao import COMPETENCIA, _grupos

    assert _grupos(['Linha 10'], ['dt_ini'], {0: [date(2025, 6, 1)]}) == (
        'Competência', [date(2025, 6, 1)], COMPETENCIA)
    assert _grupos(['2025-06-01 00:00:00 · Cofins'], ['Período'], {}) == (
        'Competência e tributo', ['06/2025 · Cofins'], '@')
    assert _grupos(['PIS', 'Cofins'], ['Período'], {0: [date(2025, 6, 1)]*2}) == ('Tributo', ['PIS', 'Cofins'], '@')


def test_unidades_intervalos_e_componentes_da_consulta():
    from datetime import date
    import pytest
    import wgm_apresentacao as w
    assert w.data_fonte(202407, w.COMPETENCIA) == date(2024, 7, 1)
    assert w.varias_competencias("202308 a 202501") == "08/2023 a 01/2025"
    assert w.varias_competencias("2023-08;2024-07") == "08/2023 · 07/2024"
    with pytest.raises(ValueError):
        w.varias_competencias("202402 a 202312")
    assert w.formato_fonte("Situação", []) == "@"
    assert w.formato_fonte("Vlr Documento", []) == w.MOEDA
    assert w.formato_fonte("Qtde", []) != w.MOEDA
    assert w.formato_fonte("razao_item", []) == "0,00##%"
    assert w.formato_fonte("aliq_pis", []) == '0,00##"%"'
    assert w.componente("PIS · Revisto", ("A", "PIS/Cofins sem ISS", "B")) == "PIS · sem ISS"


def test_contagem_e_rotulos_limitados_a_selecao():
    import wgm_apresentacao as w
    from types import SimpleNamespace
    assert all(len(nome) <= 28 for nome in w.ABAS.values())
    folha = SimpleNamespace(Name=str(1), Cells=lambda *a: None, Range=lambda *a: SimpleNamespace(Value2=(("Base", "Crédito"),)))
    livro = SimpleNamespace(Date1904=False, Worksheets=lambda n: folha)
    controles = {"a": (2, 9, ("Base", "Crédito"), {}), "b": (2, 3, ("Outro",), {})}
    assert w.conferir(livro, [{"id": "a", "destino": "01"}], controles, q.exigir)["cabecalhos"] == 2
