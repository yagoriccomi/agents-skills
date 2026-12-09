"""Decisões editoriais do painel. Sem cliente, Excel ou chamada de IA."""
import copy
import importlib.util
from pathlib import Path
import sys

import pytest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'scripts'))
import carteira_painel as C


def dados():
    itens = [dict(id=str(n), tipo='Risco' if n % 2 else 'Oportunidade',
                  parcelas=[dict(id=f'P{n}', valor=100)]) for n in range(40)]
    doc = dict(decisoes={'3': {'estado': 'descartada'}, '1': {'estado': 'mantida'},
                         '2': {'canais': {'detalhar_email': True, 'radar': False}}}, historico=[])
    return dict(itens=itens), doc


def test_lote_reversivel_sem_aceite():
    cart, doc = dados()
    original = copy.deepcopy(doc)
    ids = [str(n) for n in range(1,40,2)]
    assert len(C.selecao(cart, doc, 'excluir', ids)) == 19
    assert len(doc['historico']) == 1
    for canal in ('sumario','email'):
        assert [i['id'] for i in C.para_canal(cart, doc, canal)['itens'] if i['ativo']] == [
            str(n) for n in range(0,40,2)]
    C.selecao(cart, doc, 'restaurar', [])
    assert doc['decisoes'] == original['decisoes']
    assert C.aplicar(cart, doc) == C.aplicar(cart, original)
    C.selecao(cart, doc, 'inverter', ['2'])
    C.selecao(cart, doc, 'incluir', ['2'], lote=False)
    assert not C.aplicar(cart, doc)['itens'][2]['canais']['radar']
    with pytest.raises(ValueError):
        C.selecao(cart, doc, 'restaurar', [])
    cart['aprovacao_obrigatoria'] = True
    assert not C.para_canal(cart, doc, 'sumario')['itens'][2]['ativo']


def test_falha_repeticao_e_concorrencia(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location('painel_lote', SKILL / 'painel/painel-carteira.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    p = m.PainelCarteira.__new__(m.PainelCarteira)
    p.raiz = tmp_path
    p.C = C
    p.arq_decisoes = tmp_path/'decisoes_carteira.json'
    p._indice = None
    p._cart, doc = dados()
    C.gravar_atomico(p.arq_decisoes, doc)
    p._versao = p._sha_decisoes
    p._base_versao = p._versao()
    p._tela = {'itens': []}
    p._novos_originais = {}
    p._estado_consistente = lambda *_: {'itens': []}
    p.estado = lambda: p._tela
    p._resumo_selecao = lambda _: {}
    req = dict(acao='lote', ids=['1','2'], operacao='excluir', chave='transacao-1', versao=p._versao())
    req['confirmacao'] = p._registrar(dict(req, prever=True))[1]['previa']
    assert p._versao() == req['versao']
    with monkeypatch.context() as patch:
        patch.setattr(C.os, 'replace', lambda *_: (_ for _ in ()).throw(OSError('disco')))
        with pytest.raises(OSError):
            p._registrar(req)
    assert p._versao() == req['versao']
    assert p._registrar(req)[0] == 200
    assert p._registrar(req)[1]['repetida']
    assert p._registrar(dict(req, chave='transacao-2'))[0] == 409
    assert len(C.ler_decisoes(p.arq_decisoes)['historico']) == 1
