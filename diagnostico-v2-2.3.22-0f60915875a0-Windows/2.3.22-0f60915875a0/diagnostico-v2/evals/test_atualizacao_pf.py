"""Regressão do fluxo retroativo. Sem empresa real, rede ou IA."""
from pathlib import Path
import sys
import pytest

S = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(S / 'scripts'))
import atualizacao_pf as A
import carteira_painel as C
import resumo_pontos as R


@pytest.fixture
def caso(tmp_path):
    pasta = tmp_path / '2. Diagnóstico'
    v = pasta / '.scratch/diagnostico/versao.json'
    v.parent.mkdir(parents=True)
    C.gravar_atomico(v, {'versao': 'anterior'})
    arq, dec = pasta / 'carteira.json', C.ctrl(pasta) / C.ARQ_DECISOES
    itens = [dict(id=k, titulo='Teste ' + k, tipo='Oportunidade', tributo='PIS', natureza='pacificado',
                  executivo={'tributo_origem': 'PIS/COFINS'}, fundamento='Teste', evidencias=[dict(arquivo='base.xlsx')], grau='Baixo',
                  o_que_aconteceu='Fato', caminho='Conferir', parcelas=[dict(id=k+'-1',
                  valor=10, classe='estimada', quitacao='saldo', efeito='uso_futuro', providencia='Rever',
                  via='Escrituração', demonstrado=False, origem='Base', competencia='2024-01')]) for k in ('A', 'B')]
    cart = dict(versao=1, cliente={'nome': 'Teste'}, data_analise='2025-01-01',
                versao_diagnostico='PACOTE', itens=itens)
    C.gravar_atomico(arq, cart)
    for k in ('A', 'B'):
        C.decidir(dec, cart, k, 'manter')
    return arq, dec


def test_difal_ciap_provas_separadas():
    def prova(k):
        return dict(tipo=k, **{campo: 'Documento e resultado' for campo in A.PROVAS[k].split()})
    regras = {r['id']: r for r in A.regras()}
    j = dict(conciliacao=prova('difal'), conciliacoes=dict(ciap=prova('ciap')))
    assert not A._prova(regras['difal'], {}, j)
    assert not A._prova(regras['ciap'], {}, j)
    del j['conciliacoes']['ciap']['parcelas']
    assert 'parcelas' in A._prova(regras['ciap'], {}, j)
    assert not A._prova(regras['difal'], {}, j)


def test_parte_b_depende_da_apuracao():
    r = next(r for r in A.regras() if r['id'] == 'prejuizo')
    j = dict(familia='IRPJ_ADICOES_EXCLUSOES', conciliacao=dict(tipo='outro', justificativa='Receita presumida'))
    assert not A._aplica(r, dict(titulo='CSLL no lucro presumido'), j)
    assert A._aplica(r, dict(titulo='Prejuízo fiscal na transição do lucro presumido'), j)


def test_presuncao_exige_origem_e_preserva_prejuizo():
    r = next(r for r in A.regras() if r['id'] == 'prejuizo')
    j = dict(familia='IRPJ_ADICOES_EXCLUSOES')
    i = dict(id='A', tipo='Oportunidade', titulo='Base do lucro presumido')
    fonte = dict(fonte='ECF', localizador='P200 e P400')
    a = dict(id='A', tipo=i['tipo'], status='pendente', valor=1, memoria=dict(declarada=True),
             calculo=dict(descricao='Ajuste da presunção', valor_coluna='V', memoria=dict(origem={'V': fonte})))
    assert not A._aplica(r, i, j, a)
    assert A._aplica(r, i, j, dict(a, id='B'))
    assert A._aplica(r, i, dict(j, conciliacoes={'prejuizo': {'tipo': 'prejuizo'}}), a)
    assert A._aplica(r, dict(i, o_que_aconteceu='Utilização de base negativa'), j, a)
    fonte['localizador'] = 'P200'
    assert A._aplica(r, i, j, a)
    fonte['localizador'] = 'M350'
    i.update(titulo='CSLL sobre provisão', o_que_aconteceu='Conta da Parte B sem reversão')
    a['calculo']['descricao'] = 'CSLL sobre adição temporária'
    assert A._apuracao_especifica(r, i, j, a) == 'adicao'
    assert A._aplica(r, i, j, a)
    assert A._apuracao_especifica(r, dict(i,o_que_aconteceu='Adição específica no trimestre'), j, a) == 'adicao'
    i['titulo'] += ' com prejuízo fiscal'
    assert not A._apuracao_especifica(r, i, j, a)


def test_excesso_de_saldo_e_reinicio_da_cadeia_exigem_mapa():
    r = next(x for x in A.regras() if x['id']=='saldo')
    for titulo in ['Saldo credor declarado acima do crédito apurado', 'Reinício da cadeia 1100/1500']:
        assert A._aplica(r,dict(titulo=titulo),{})
    assert not A._aplica(r,dict(titulo='Saldo de conta bancária'),{})


@pytest.mark.parametrize('tipo', ['Risco', 'Oportunidade'])
def test_vinculo_tecnico_nao_equivale_a_wgm(tmp_path, tipo):
    i = dict(id='A', tipo=tipo, parcelas=[dict(valor=12)])
    a = dict(id='A', tipo=tipo, valor=12, status='pendente', base='bases/A.xlsx', base_sha256='a'*64,
             memoria=dict(pasta=dict(sha256='b'*64, celula_valor='Memoria!C6', valor_formula=12)))
    cache = {'A': (12, '')}
    ref, erro = A._vinculo_tecnico(tmp_path, i, a, cache)
    assert not erro and not ref['wgm_validada'] and ref['origem'] == 'A'
    assert ref['arquivo'] == 'bases/A_memoria.xlsx' and ref['valor'] == 12
    assert not A._confronto(a, 12)
    for invalido in (dict(a, id='B'), dict(a, status='cancelado'), dict(a, valor=11), dict(a, tipo='Outro')):
        assert A._vinculo_tecnico(tmp_path, i, invalido, cache)[1]
    assert A._vinculo_tecnico(tmp_path, i, a, {'A': (11, '')})[1]
    assert A._vinculo_tecnico(tmp_path, i, a, {})[1]


def test_abre_sem_escrever_e_atualiza_uma_vez(caso):
    a, d = caso
    original, decisoes = a.read_bytes(), d.read_bytes()
    assert A.processar(a, d)['situacao'] == 'Atualização necessária'
    assert a.read_bytes() == original
    with pytest.raises(ValueError):
        A.exigir(a, d)
    x = A.processar(a, d, True)
    assert x['situacao'] == 'Atualizado'
    assert not x['reaprovacao'] and d.read_bytes() == decisoes
    depois = a.read_bytes()
    assert not A.processar(a, d, True)['aplicadas']
    assert depois == a.read_bytes()
    A.exigir(a, d)


def test_so_alterado_perde_aprovacao(caso):
    a, d = caso
    A.processar(a, d, True)
    cart = C.carregar(a)
    cart['itens'][0]['parcelas'][0]['valor'] = 11
    C.gravar_atomico(a, cart)
    assert A.processar(a, d)['bloqueado']
    assert A.processar(a, d, True)['reaprovacao'] == ['A']
    cart = C.carregar(a)
    ef = C.aplicar(cart, C.ler_decisoes(d))
    assert [i['estado'] for i in ef['itens']] == ['a_revisar', 'mantida']
    with pytest.raises(ValueError):
        A.exigir(a, d)
    C.decidir(d, cart, 'A', 'manter')
    A.exigir(a, d)


def test_revisao_independe_do_numero_da_skill(caso, tmp_path, monkeypatch):
    a, d = caso
    A.processar(a, d, True)
    reg = A.regras()
    reg.sort(key=lambda r: r['id'] != 'assistente')
    reg[0]['revisao'] += 1
    reg[0]['material'] = True
    p = tmp_path / 'regras.json'
    C.gravar_atomico(p, reg)
    monkeypatch.setattr(A, 'REGISTRO', p)
    x = A.processar(a, d)
    assert [m['id'] for m in x['pendentes']] == [reg[0]['id']]
    assert x['bloqueado']


def test_pendente_nao_vira_zero(caso, tmp_path):
    import openpyxl
    a, d = caso
    A.processar(a, d, True)
    cart = C.carregar(a)
    cart['itens'][0]['parcelas'][0].update(valor=None, classe='a_apurar')
    p = R.gravar(cart, 'Teste', tmp_path / 'r.xlsx')
    ws = openpyxl.load_workbook(p, read_only=True).active
    assert ws.title == 'Sumário Executivo'
    assert ws['A5'].value == 'Nº'
    assert sum(1 for r in ws.values if r[1] == 'Teste A') == 0
    assert sum(1 for r in ws.values if r[1] == 'Teste B') == 1


def test_sem_classificacao_nao_inventa(caso):
    a, d = caso
    cart = C.carregar(a)
    cart['itens'][0]['natureza'] = ''
    C.gravar_atomico(a, cart)
    assert A.processar(a, d, True)['situacao'] == 'Atualização bloqueada'
    assert A.processar(a, d)['bloqueado']


def test_cenario_nao_libera_producao(caso):
    a, d = caso
    A.processar(a, d, True, ensaio=True)
    with pytest.raises(ValueError):
        A.exigir(a, d)


def test_mesma_tese_nao_soma_intersecao(caso):
    cart = C.carregar(caso[0])
    for i in cart['itens']:
        i.update(tese_consolidacao='tese', recortes_consolidados=['mesmo documento'])
    with pytest.raises(ValueError):
        R.projecao_radar(cart)
    cart['itens'][1]['recortes_consolidados'] = ['outro documento']
    assert R.projecao_radar(cart)[0]['valor'] == 20


def test_confronto_exige_abatimento_comprovado():
    m = dict(declarada=True, recuperacao={'natureza': 'credito_escritural'},
             bruto=125, aproveitado=25, liquido=100, pasta={'sha256': 'abc'},
             aproveitamento=[dict(tipo='escriturado', fonte='razão', descricao='já tomado', valor=25)])
    a = {'memoria': m}
    assert A._confronto(a, 100)['escriturado'] == 25
    assert A._confronto(a, 125) is None
    assert A._confronto(dict(a, deducoes=[{'pis': 1}]), 100) is None
    m['aproveitamento'][0]['fonte'] = ''
    assert A._confronto(a, 100) is None


def test_sem_pacote_nao_libera_carteira_antiga(caso):
    a, d = caso
    c = C.carregar(a)
    c['pipeline'] = {'especificacao': 'antiga.json'}
    C.gravar_atomico(a, c)
    assert A.processar(a, d, True)['bloqueado']
    with pytest.raises(ValueError):
        A.exigir(a, d)


def test_repercussao_exige_recomendacao_e_rateio(caso):
    i = C.carregar(caso[0])['itens'][0]
    achado = dict(id='A', tipo=i['tipo'])
    assert A._repercutir(i, achado, 12, {})
    assert R.valor(i) == 10
    j = dict(conciliacao=dict(situacao='Valor conciliado', recomendacao='Corrigir escrituração'))
    assert not A._repercutir(i, achado, 12, j)
    assert R.valor(i) == 12 and i['executivo']['recomendacao'] == 'Corrigir escrituração'


def test_atalho_restrito_ao_cliente_e_publicacao(tmp_path, monkeypatch):
    import fechar
    d = tmp_path / 'Cliente' / '2. Diagnóstico'
    an = d / A.ANALISE
    an.mkdir(parents=True)
    arq, _ = fechar.gravar_cmd(an, d.parent, d)
    assert (d / fechar.NOME_PF).read_bytes() == fechar.conteudo_pf()
    assert b'%~dp0.' in fechar.conteudo_pf() and b'--autonomo' in fechar.conteudo_pf()
    anterior = ('@echo off\nset "PAINEL=C:/legado/painel-carteira.py"\n'
                f'set "PASTA={d.resolve()}"\n' + 'rem legado\n' * 6 +
                '"%PY%" -I -X utf8 "%PAINEL%" --pasta "%PASTA%" --skill "%SKILL%"\n').encode()
    arq.write_bytes(anterior)
    monkeypatch.setattr(Path, 'home', lambda: tmp_path)
    assert 'isolado' in fechar.atualizar_atalho_pf(d)
    assert arq.read_bytes() == anterior
    monkeypatch.setattr(fechar, 'AQUI', tmp_path / '.agents/skills/diagnostico-v2/scripts')
    assert 'vinculado' in fechar.atualizar_atalho_pf(d)
    assert next(an.glob('*.bak')).read_bytes() == anterior
    arq.write_text('atalho externo', encoding='utf-8')
    assert 'personalizado' in fechar.atualizar_atalho_pf(d)
    assert arq.read_text(encoding='utf8') == 'atalho externo'


def test_mudanca_em_conclusao_requer_nova_decisao(caso):
    a, d = caso
    A.processar(a, d, True)
    c = C.carregar(a)
    c['itens'][1]['executivo']['situacao'] = 'Nova conclusão do recorte'
    C.gravar_atomico(a, c)
    assert A.processar(a, d, True)['reaprovacao'] == ['B']


def test_publicacao_divergente_rejeitada(tmp_path, monkeypatch):
    raiz = tmp_path / '1.0-aaaaaaaaaaaa'
    raiz.mkdir()
    monkeypatch.setattr(A, 'SKILL', raiz / 'diagnostico-v2')
    C.gravar_atomico(raiz / 'publicacao.json', dict(hash='a'*64, versao='1.0', commit='b'*40))
    with pytest.raises(ValueError, match='canônica'):
        A.publicacao_ativa()


def test_certificado_vincula_selecao_e_detecta_html_adulterado(caso, tmp_path):
    import qualidade_comercial as Q
    a, d = caso
    A.processar(a, d, True)
    reg = Q.conformidade(C.carregar(a), C.ler_decisoes(d), dict(diagnostico='PACOTE', sha256='abc'),
                         {'sumario':['A','B']}, {'versao':'teste'})
    assert reg['aprovacoes_preservadas'] == {'A':'mantida','B':'mantida'}
    assert reg['ia_adicional']['despachos'] == 0 and not reg['gravacao_radar']
    assert 'assistente' in reg['melhorias']
    md, html = tmp_path / 'mail.md', tmp_path / 'mail.html'
    md.write_text('Valor da operação de referência para conferência da memória comercial de R$ 12,20',encoding='utf8')
    html.write_text('<html>' + md.read_text('utf8') + '</html>', encoding='utf8')
    Q.conferir_html(md, html)
    html.write_text(html.read_text('utf8').replace('12,20','12,30'), encoding='utf8')
    with pytest.raises(ValueError, match='HTML'):
        Q.conferir_html(md, html)
