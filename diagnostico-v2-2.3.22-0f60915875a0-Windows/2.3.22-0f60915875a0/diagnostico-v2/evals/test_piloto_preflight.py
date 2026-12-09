"""Regressão isolada. Sem inferência, despacho, BAT ou rede."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import controle_execucao as C
import executores as E
import supervisor as S
import tickets as T
from rotinas import rateio_0111 as R
from test_v2316_rateio_sem_0111 import base


@pytest.fixture
def tr(tmp_path, monkeypatch):
    monkeypatch.setenv('DIAG_V2_COORDENACAO', str(tmp_path/'global'))
    cli = tmp_path/'TESTE'
    (cli/'2. Diagnóstico').mkdir(parents=True)
    T.iniciar(cli)
    return T.Tracker(cli)


def test_recorte_e_parada_antes_do_processo(tr, monkeypatch):
    nns = ['04', '05']
    texto = S.prompt_de(tr, nns, 'executor', p0=True, recibo=[])
    assert '04-contexto.md' in texto and '05-portoes.md' in texto
    assert 'GLOSSARY' in texto and 'docs/adr' in texto
    assert 'Ticket de frente' not in texto and 'verificacao.json' not in texto
    opts = SimpleNamespace(executor=SimpleNamespace(fornecedor='codex'), paralelo=1)
    sup = S.Supervisor(tr.cli, opts)
    (tr.raiz/'supervisor').mkdir(exist_ok=True)
    sup.orcamento = C.Orcamento(tr.raiz, 'codex', dict(tokens=120000, chamadas=10, segundos=1800, tentativas=2))
    monkeypatch.setattr(E,'medir_ambiente',lambda *_:29505)
    monkeypatch.setattr(E,'Acesso',lambda *_:SimpleNamespace(cwd=tr.cli,temp=None,preparo=True,leituras=[]))
    monkeypatch.setattr(S,'Processo',lambda *a,**k:pytest.fail('despacho indevido'))
    assert sup.lancar(nns) is None
    assert 'tokens atingido' in str(sup.parada) and not sup.orcamento.registros
    assert not (tr.saida('04')/'_instrucoes_entregues.json').exists()


def test_cache_e_reservas(tr):
    o = C.Orcamento(tr.raiz,'codex',dict(tokens=500000,chamadas=10,segundos=1800,tentativas=2))
    prev = o.prever(['04'],'executor','abc',29505)
    o.reservar('x',['04'],'executor',prev)
    o.contabilizar('x',dict(input_tokens=142169,cached_input_tokens=105856,output_tokens=426),45,'medido')
    assert o.registros['x']['tokens'] == 142595
    o.reservar('y',['05'],'executor',prev)
    with pytest.raises(C.Parada, match='ativos'):
        o.reservar('z',['04'],'executor',prev)


def test_politica_com_codigo_zero(tmp_path, monkeypatch):
    log = tmp_path/'out.jsonl'
    log.write_text('exec_command failed: CreateProcess rejected: blocked by policy\n'
                   '{"type":"turn.completed","usage":{"input_tokens":142169,"output_tokens":426}}\n')
    r = E.uso_codex(log,0,45,False)
    assert r['acesso_negado'] and not r['ok'] and C.tokens(r['uso']) == 142595
    monkeypatch.setattr(E,'_local',lambda *_: b'[]')
    with pytest.raises(E.SemExecutor):
        E.sondar(None,tmp_path,[log],[tmp_path])


@pytest.mark.parametrize('tipo', ['c170','c181','sem_pai','cofins_divergente','misto','sem_0111'])
def test_rateio(tmp_path,tipo):
    con = base(True)
    con.execute('update efd_contrib_0111 set REC_BRU_NCUM_TRIB_MI=200000, REC_BRU_NCUM_EXP=800000')
    con.execute("update efd_contrib_m105 set cst_pis='53'")
    con.execute("update efd_contrib_m505 set cst_cofins='53'")
    if tipo != 'c170':
        con.execute("create table efd_contrib_c181 as select *, '1' cnpj_estab from efd_contrib_c170")
        con.execute("create table efd_contrib_c185 as select * exclude(CST_PIS), CST_PIS CST_COFINS from efd_contrib_c181")
        con.execute("create table efd_contrib_c180 as select arquivo, pai_linha linha, competencia, cnpj_estab, "
                    "'x' cod_item, VL_ITEM VL_TOT_ITEM from efd_contrib_c181")
        for num in ('180','181','185'):
            con.execute(f"insert into catalogo values ('efd_contrib_c{num}')")
        if tipo != 'misto':
            con.execute("delete from catalogo where view='efd_contrib_c170'")
            con.execute('drop table efd_contrib_c170')
        if tipo == 'sem_pai':
            con.execute('delete from efd_contrib_c180')
        if tipo == 'cofins_divergente':
            con.execute('update efd_contrib_c185 set vl_item=vl_item-1')
        if tipo == 'sem_0111':
            con.execute('delete from efd_contrib_0111')
    papel = R.executar(tmp_path,{'con':con,'manifesto':{'fontes':{}}})
    if tipo in ('c170','c181'):
        assert papel['indicios'][0]['valor_referencia'] == 3700
        assert papel['universo']['linhas'] == 2
    else:
        assert papel['estado']=='sem_fonte' and not papel['indicios']
        assert '2025-03' in papel['consolidacao']['limitacoes']
    con.close()


def test_copia_controlada_e_saida_real(tr,tmp_path):
    an = tr.an
    for f in [tr.raiz/'decisoes.md',an/'inventario.md',tr.saida('03')/'julgamento.json',
              tr.base/'sped/efd_contrib/0140.parquet',tr.d/'001 - cadastro.xlsx']:
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text('fonte sintética',encoding='utf8')
    C.gravar(tr.raiz/'supervisor/indice-bat-p0.json',
             {'consultas':{'001':[{'arquivo':'2. Diagnóstico/001 - cadastro.xlsx'}]}})
    (tr.d/'fora.xlsx').write_bytes(b'fora')
    acesso = E.Acesso(tr,['04'],'executor')
    try:
        assert not acesso.local(tr.d/'fora.xlsx').exists()
        assert not acesso.local(tr.ticket('05').arquivo).exists()
        log = tmp_path/'log'
        log.write_text('{"type":"turn.completed"}')
        with pytest.raises(E.SemExecutor,match='leitura'):
            acesso.entregar(log)
        log.write_text(json.dumps(dict(type='item.completed',item=dict(
            type='command_execution',exit_code=0,command='python',aggregated_output=' '.join(acesso.leituras)))))
        with pytest.raises(E.SemExecutor,match='ausente'):
            acesso.entregar(log)
        assert not (an/'contexto.md').exists()
        for f in acesso.obrigatorios:
            acesso.local(f).write_text('{"perfil":{"atividade":"teste"}}' if f.suffix=='.json' else 'resultado')
        acesso.entregar(log)
        assert json.loads((tr.saida('04')/'julgamento.json').read_text())['perfil']['atividade']=='teste'
        assert (an/'GLOSSARY.md').read_text()=='resultado'
        assert (tr.d/'fora.xlsx').read_bytes()==b'fora'
    finally:
        acesso.temp()
