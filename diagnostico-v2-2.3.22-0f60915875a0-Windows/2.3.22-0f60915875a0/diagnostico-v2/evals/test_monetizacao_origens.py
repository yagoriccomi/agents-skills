"""Conciliação por origem e seleção, sem rede, Excel ou executor."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import estrategia_tributos as E
import monetizacao as M


def test_derivada_da_memoria_nao_cria_pagamento(tmp_path):
    import openpyxl
    import qualidade_comercial as Q
    base = tmp_path/'base.xlsx'
    w = openpyxl.Workbook()
    w.active.append(['Período','Débito'])
    w.active.append(['2025-01',100])
    w.save(base)
    arq = tmp_path/'bases/teste_memoria.xlsx'
    arq.parent.mkdir()
    arq.write_bytes(b'memoria')
    a = dict(id='teste',tipo='Oportunidade',base=base.name,base_sha256=Q.sha(base),valor=9.25,
             calculo=dict(pis_coluna='_pis',cofins_coluna='_cofins'),
             memoria=dict(pasta=dict(sha256=Q.sha(arq),valor_formula=9.25),parametros={},
                          recuperacao=dict(natureza='repeticao_indebito'),
                          colunas={'_pis':'[Débito] * 0.0165','_cofins':'[Débito] * 0.076'}))
    i = dict(id='teste',tipo='Oportunidade',grupo_comercial='PIS/COFINS',tributo='PIS/COFINS',
             parcelas=[dict(classe='estimada',quitacao='saldo')])
    def obter():
        return E._vincular_memorias(dict(itens=[i]),[a],tmp_path,[],{})['teste']
    res = obter()
    assert res['via']=='pendente' and res['disponivel']==0 and not res['linhas']
    assert 'reproduzida' in res['limite']
    a['memoria']['colunas']['_pis']='[Ausente] * 0.0165'
    assert 'insumo' in obter()['limite']
    arq.write_bytes(b'alterada')
    assert 'Assinatura' in obter()['limite']


@pytest.mark.parametrize('grupo,tributo,natureza', [
    ('Previdenciário','INSS','retencao_previdenciaria_lei_9711'),
    ('IRPJ/CSLL','IRPJ','retencao_irrf_vinculada_irpj')])
def test_retencao_revisada_sem_disponibilidade(tmp_path, grupo, tributo, natureza):
    import hashlib
    base = tmp_path / 'origem.xlsx'
    base.write_bytes(b'base assinada')
    h = hashlib.sha256(base.read_bytes()).hexdigest()
    a = dict(id='a',tipo='Oportunidade',status='pendente',base=base.name,base_sha256=h,
             memoria={'recuperacao':{'natureza':'saldo_negativo'}})
    cart = {'itens':[dict(id='a',tipo='Oportunidade',grupo_comercial=grupo,tributo=tributo)]}
    classificacao = dict(grupo=grupo,tributo=tributo,natureza=natureza,fundamento='conferido',base_sha256=h)
    def ler():
        return E._vincular_memorias(cart,[a],tmp_path,[],{},
                revisoes={'a':{'classificacao_financeira':classificacao}})['a']
    r = ler()
    assert r['natureza'] == natureza and r['natureza_anterior'] == 'saldo_negativo'
    assert not r['disponivel'] and not r['linhas'] and r['via']=='pendente'
    assert a['memoria']['recuperacao']['natureza']=='saldo_negativo'
    classificacao['tributo']='Outro'
    with pytest.raises(ValueError,match='classificação financeira'):
        ler()
    classificacao['tributo']=tributo
    base.write_bytes(b'alterada')
    with pytest.raises(ValueError,match='classificação financeira'):
        ler()


def test_pa_marcador_nao_compensa_nem_compoe_media(tmp_path):
    guia = dict(pa='1980-01',tributo='IRPJ',darf='origem',livre=12,pago=12,confere101=True)
    E._vincular_memorias({'itens':[]},[],tmp_path,[guia],{})
    assert guia['pa']=='1980-01' and guia['pago']==12 and guia['pa_indeterminado']
    assert guia['livre'] is None and not guia['confere101'] and guia['limite_referencia'] is None
    assert not E._demanda([dict(pa='1980-01',codigo='0561',declarado=12)],
                         {'1980-01':{'ponte_ok':True}},'2026-01',{})['linhas']


def credito(**kw):
    return dict(dict(titular='proprio', federal=True, pa='2025-03', marco_esocial='2021-10',
                     previdenciario=False, disponibilidade_comprovada=True), **kw)


def debito(**kw):
    return dict(dict(titular='proprio', federal=True, pa='2026-10', codigo='1138',
                     previdenciario=True, elegivel=True, provas=['guia']), **kw)


@pytest.mark.parametrize('codigo', ['2362','2484','2319','2469','2362-01'])
def test_estimativa(codigo):
    assert M.impedimento_compensacao(credito(),debito(codigo=codigo))


def test_cross_e_parcelamento():
    assert not M.impedimento_compensacao(credito(),debito())
    for d in [debito(parcelado=1),debito(inscrito=True),debito(nao_homologado=True),
              debito(titular='outro'),debito(modalidade='balancete')]:
        assert M.impedimento_compensacao(credito(),d)
    assert M.impedimento_compensacao(credito(pa='2019-12'),debito())
    assert M.impedimento_compensacao(credito(ressarcivel=True),debito())
    assert not M.impedimento_compensacao(credito(ressarcivel=True,pedido_previo=True),debito())
    assert not M.impedimento_compensacao(credito(),debito(tributo='IRPJ',codigo='0220',
               modalidade='real_trimestral',codigo_conferido=True,previdenciario=False))


def test_escritural_pedido_e_consumo_da_mesma_origem():
    o = dict(chave='a',via='ressarcimento',titular_validado=True,corte_conferido=True,
             gerado=100,consumido_apuracao=20,trimestre='2025-T2',escriturado=True)
    assert M.espaco_pedido(o) is None
    o.update(fundamento='parecer',composicao_validada=True,ressarcivel=True,pedido_previo=True)
    assert M.espaco_pedido(o)==0
    o.update(adicional_segregado=True,usos=[dict(vinculo='per',evento='p',tipo='pedido',valor=50),
             dict(vinculo='per',evento='d',tipo='dcomp',valor=30)])
    assert M.espaco_pedido(o)==30
    o['usos'].append(o['usos'][1])
    assert M.espaco_pedido(o)==30


def test_guia_so_nasce_da_revisao():
    o=dict(chave='a',via='restituicao',titular_validado=True,corte_conferido=True,pago=120)
    assert M.espaco_pedido(o) is None
    assert M.espaco_pedido(dict(o,original=120,revisto=91,saldo_oficial=10))==10
    assert M.espaco_pedido(dict(o,original=120,revisto=91,glosa=20))==9


def test_capacidade_interrompida_e_incompleta():
    v={f'2026-0{i}':10 for i in range(1,6)}
    assert M.media_projetavel(v) is None
    v['2026-06']=10
    assert M.media_projetavel(v)==10
    v['2026-05']=v['2026-06']=0
    assert M.media_projetavel(v) is None


def _base():
    op=dict(titulo='Crédito',id='O',tipo='Oportunidade',tributo='IPI',parcelas=[
        dict(id='o',classe='confirmada',valor=100,ativo=True,efeito='uso_futuro')])
    risco=dict(titulo='Passivo',id='R',tipo='Risco',tributo='IPI',decisao={'regularizacao':True},parcelas=[
        dict(id='r',classe='confirmada',valor=40,ativo=True,efeito='sem_efeito')])
    recurso=debito(id='d',liquido=40,risco='R',debito_id='DEB',compatibilidade_comprovada=True,fundamento='norma')
    rota=dict(id='a',itens=['O'],recursos=[recurso],alocacoes=[dict(recurso='d',parcela='o',valor=40)])
    c=dict(itens=[op,risco],data_analise='2026-12-06',estrategia_tributos=[dict(tributo='IPI',rotas=[rota],conclusao='')])
    o=dict(chave='A',grupo='IPI',via='ressarcimento',disponivel=80,
           prova=credito(ressarcivel=True,pedido_previo=True,glosas_conciliadas=True,validade='2027-01-01'))
    return c,dict(origens={'O':o},cnpj='proprio',pedidos={},demanda={'absorvido':{'projecao':None}})


def test_retirada_preserva_glosa_e_reinclusao():
    c,d=_base()
    original=copy.deepcopy(d)
    antes=E.destinar_conciliacao(d,c,c)
    assert (antes['disponivel'],antes['consumido'],antes['saldo'])==(80,40,40)
    ef=copy.deepcopy(c)
    ef['itens'][1]['ativo']=False
    sem=E.destinar_conciliacao(d,c,ef)
    assert sem['saldo']==80 and sem['consumido']==0 and d==original
    assert E.destinar_conciliacao(d,c,c)==antes


def test_nao_duplica_credito_ou_debito():
    c,d=_base()
    c['itens'].append(dict(c['itens'][0],id='X'))
    d['origens']['X']=d['origens']['O']
    with pytest.raises(ValueError,match='origem'):
        E.destinar_conciliacao(d,c,c)
    c['itens'].pop()
    rota=c['estrategia_tributos'][0]['rotas'][0]
    rota['recursos'].append(dict(rota['recursos'][0],id='d2'))
    rota['alocacoes'].append(dict(recurso='d2',parcela='o',valor=40))
    with pytest.raises(ValueError,match='duplicidade'):
        E.destinar_conciliacao(d,c,c)


def test_fila_de_ipi_nao_e_saldo_livre_e_icms_interrompido():
    p = dict(raiz='origem', tributo='Ressarcimento de IPI', conferido=True,
             situacao='Em análise', residual=250, recebido=20)
    dados = dict(demanda={'absorvido':{'projecao':100}}, pedidos={'a':p,'b':dict(p),
                 'x':dict(p, raiz='outra', situacao='Cancelado')},
                 fiscal={'ICMS':{f'2025-0{i}': 150 if i <= 4 else 0 for i in range(1,7)},
                         'Saldo ICMS':{'2025-06':90}})
    dest = dict(potencial=120, disponivel=0, grupos={'ICMS':{'escritural':220}})
    c = E.cenarios_prazo(dados, dest)
    assert c['federal'] == dict(isolado=2, anterior=230, conjunto=350, meses=4, media=100)
    assert c['icms'] == dict(media=100, saldo=90, total=310, duracao=3.1, meses=4, zeros=2)
    assert not dest['disponivel']
    dados['fiscal']['ICMS'].pop('2025-03')
    dados['demanda']['absorvido']['projecao'] = None
    assert not E.cenarios_prazo(dados, dest)
    assert not E.cenarios_prazo(dados, dict(dest, grupos={}, potencial=0))
