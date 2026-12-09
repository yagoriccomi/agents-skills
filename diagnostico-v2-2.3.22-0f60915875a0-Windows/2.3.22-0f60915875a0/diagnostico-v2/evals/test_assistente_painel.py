"""Regressões locais do assistente. Os executores de teste não chamam modelos."""
import json
import os
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'painel'))
import assistente as A


@pytest.fixture
def painel(tmp_path, monkeypatch):
    import importlib.util
    monkeypatch.delenv('CODEX_THREAD_ID', raising=False)
    monkeypatch.delenv('CLAUDECODE', raising=False)
    monkeypatch.setenv('DIAG_V2_COORDENACAO', str(tmp_path / 'coordenacao'))
    spec = importlib.util.spec_from_file_location('painel_assistente_teste', SKILL / 'painel' / 'painel-carteira.py')
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, mod)
    spec.loader.exec_module(mod)
    pasta = tmp_path / 'Empresa Sintética' / '2. Diagnóstico'
    pasta.mkdir(parents=True)
    (pasta / 'prova.txt').write_text('prova A', encoding='utf-8')
    (pasta / 'global.txt').write_text('prova global', encoding='utf-8')
    item = {'id': 'O1', 'titulo': 'Crédito sintético', 'tipo': 'Oportunidade', 'tributo': 'ICMS',
            'natureza': 'pacificado', 'classificacao': 'Pacificado', 'fundamento': 'Fundamento arquivado no cartão',
            'achados': ['O1'], 'potencial': 120, 'memoria_calculo': 'Memória específica do cartão',
            'executivo': {'situacao': 'Situação do ponto selecionado', 'recomendacao': 'Providência deste ponto'},
            'parcelas': [{'id': 'O1-01', 'valor': 120, 'classe': 'estimada', 'efeito': 'uso_futuro'}],
            'evidencias': [{'rotulo': 'Memória selecionada', 'arquivo': '2. Diagnóstico/prova.txt'},
                           {'rotulo': 'Checklist de todas as consultas', 'arquivo': '2. Diagnóstico/global.txt'}]}
    outro = dict(item, id='R1', tipo='Risco', titulo='Segredo de outro cartão', achados=['R1'],
                 parcelas=[dict(item['parcelas'][0], id='R1-01')])
    cart = {'versao': 1, 'cliente': {'nome': 'Empresa Sintética'}, 'data_analise': '2026-12-05',
            'versao_diagnostico': 'PACOTE-SINTETICO', 'itens': [item, outro]}
    (pasta / 'carteira.json').write_text(json.dumps(cart, ensure_ascii=False), encoding='utf-8')
    pacote = pasta / '_Análise das consultas' / 'Execucoes PF' / 'diagnosticos' / 'PACOTE-SINTETICO'
    pacote.mkdir(parents=True)
    (pacote / 'achados.json').write_text(json.dumps({'achados': [{'id': 'O1', 'calculo': {'memoria': {'parametros': 'Parâmetro da origem'}}},
                                                                 {'id': 'R1', 'fundamento': 'Segredo de outro cartão'}]}), encoding='utf-8')
    return mod.PainelCarteira(pasta, SKILL / 'scripts')


def test_reabertura_independe_do_titulo_e_exige_token(painel):
    import threading
    mod = sys.modules[type(painel).__module__]
    srv, url, _ = mod.iniciar(painel)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        info = dict(url=url, url_sem_token=url.split('?')[0])
        assert mod._status(info)['cliente_id'] == painel.cliente_id
        with pytest.raises(SystemExit):
            mod._status(dict(info, url=url + 'x'))
        with pytest.raises(SystemExit):
            mod._status(dict(info, url=url.replace('127.0.0.1', 'example.org')))
    finally:
        srv.shutdown()
        srv.server_close()
        t.join(2)


def test_nao_recupera_durante_gravacao(painel):
    mod = sys.modules[type(painel).__module__]
    import controle_execucao as ctrl
    info = dict(inicio=1, guarda=str(ctrl.diretorio().resolve()))
    with mod._atividade(painel.pasta), pytest.raises(SystemExit, match='protegida'):
        mod._recuperar(None, info, painel.pasta, None, None)


def sessao(painel, fornecedor='codex'):
    anterior = painel.assistente
    env = {'CODEX_THREAD_ID': 'sessao-sintetica'} if fornecedor == 'codex' else {'CLAUDECODE': '1'}
    return A.Assistente(painel, anterior.ctrl, anterior.exe, env)


def orcamento(ass, tokens=160000, chamadas=4):
    limites = {'tokens': tokens, 'chamadas': chamadas, 'segundos': 180, 'tentativas': 4}
    livro = ass.ctrl.Orcamento(ass.tracker, ass.fornecedor, limites)
    livro.registrar_limites()
    return livro


def test_contexto_factual_so_do_cartao_e_sem_executor(painel, monkeypatch):
    ass = painel.assistente
    monkeypatch.setattr(ass.exe, 'selecionar', lambda **k: pytest.fail('houve seleção de executor'))
    _, pagina = painel.consultar_assistente('/api/assistente/contexto', {'item': 'O1'})
    assert pagina['fornecedor'] is None and [e['rotulo'] for e in pagina['evidencias']] == ['Memória selecionada']
    status, r = ass.perguntar({'item': 'O1', 'pergunta': A.PERGUNTAS['valor']})
    assert status == 200 and r['origem'] == 'carteira' and 'R$ 120,00' in r['texto']
    c, _, _ = ass._contexto('O1')
    inclui = json.dumps(c, ensure_ascii=False)
    assert 'Parâmetro da origem' in inclui and 'Segredo de outro cartão' not in inclui
    assert ass.perguntar({'item': 'O1', 'pergunta': 'O diagnóstico está consistente?', 'fornecedor': 'codex'})[0] == 409


def test_correcao_separada_e_repeticao_idempotente(painel):
    p = painel.arq_carteira()
    c = json.loads(p.read_text(encoding='utf-8'))
    c['itens'][0]['potencial'] = 130
    p.write_text(json.dumps(c), encoding='utf-8')
    antes = p.read_bytes()
    ass = painel.assistente
    assert ass.perguntar({'item': 'O1', 'pergunta': A.PERGUNTAS['calculo']})[1]['possivel_erro']
    assert not ass.destino.exists()
    corpo = {'item': 'O1', 'motivo': 'Revisar destino da diferença no cartão'}
    assert ass.pedir_correcao(corpo) == ass.pedir_correcao(corpo)
    arquivo, = (ass.destino / 'solicitacoes').glob('*.json')
    pedido = json.loads(arquivo.read_text(encoding='utf-8'))
    assert pedido['cartao'] == 'O1' and pedido['achados_vinculados'] == ['O1']
    assert p.read_bytes() == antes and not ass.tracker.exists() and not painel.arq_decisoes.exists()


def test_cache_respeita_evidencia_e_usa_mesmo_orcamento(painel, monkeypatch):
    ass = sessao(painel)
    livro = orcamento(ass)
    monkeypatch.setattr(ass.exe, 'selecionar', lambda **k: k['esperado'])
    chamadas = []

    def executar(executor, prompt, livro, papel):
        assert executor == 'codex' and 'Segredo de outro cartão' not in prompt
        assert 'Checklist de todas as consultas' not in prompt
        ident = f'fake-{len(chamadas)}'
        chamadas.append(ident)
        livro.reservar(ident, A.TICKET, papel)
        livro.contabilizar(ident, {'input_tokens': 10, 'output_tokens': 5}, 1, 'medido')
        return {'texto': 'Interpretação sintética', 'possivel_erro': False, 'origem': 'codex', 'cache': False}

    monkeypatch.setattr(ass, '_executar', executar)
    corpo = {'item': 'O1', 'pergunta': 'Interprete a divergência indicada neste ponto.'}
    assert not ass.perguntar(corpo)[1]['cache']
    assert ass.perguntar(corpo)[1]['cache']
    p = painel.pasta / 'prova.txt'
    s = p.stat()
    p.write_text('prova B', encoding='utf-8')
    os.utime(p, ns=(s.st_atime_ns, s.st_mtime_ns))
    assert not ass.perguntar(corpo)[1]['cache']
    registros = ass.ctrl.ler(livro.path, {})['despachos']
    assert len(chamadas) == len(registros) == 2
    assert {v['etapa'] for v in registros.values()} == {'assistencia'}


def test_sem_autorizacao_e_sem_saldo_falham_antes_da_selecao(painel, monkeypatch):
    ass = sessao(painel, 'claude')
    monkeypatch.setattr(ass.exe, 'selecionar', lambda **k: pytest.fail('houve seleção sem orçamento'))
    pergunta = {'item': 'O1', 'pergunta': 'Qual conclusão exigir do gestor?'}
    assert ass.perguntar(pergunta)[0] == 409
    livro = orcamento(ass, tokens=40000, chamadas=1)
    livro.reservar('antes', ['92'], 'revisor:Plano')
    livro.contabilizar('antes', {'input_tokens': 33000}, 3, 'medido')
    with pytest.raises(ass.ctrl.Parada, match='orçamento'):
        ass.perguntar(pergunta)


def test_provedor_ambiguo_e_instancia_de_outro_provedor(painel):
    a = painel.assistente
    ambigua = A.Assistente(painel, a.ctrl, a.exe, {'CODEX_THREAD_ID': 'sintetico', 'CLAUDECODE': '1'})
    assert ambigua.fornecedor is None
    mod = sys.modules[type(painel).__module__]
    arquivo = painel.C.ctrl(painel.pasta) / mod.ARQ_TRAVA
    a.ctrl.gravar(arquivo, {'pid': 123, 'url': 'http://127.0.0.1:1/', 'fornecedor': 'claude'})
    with pytest.raises(SystemExit, match='outra sessão de fornecedor'):
        mod.reaproveitar(painel.pasta, fornecedor='codex', responde=lambda _: True,
                         abrir=lambda _: pytest.fail('painel de outro fornecedor reaproveitado'))


def test_carteira_antiga_registra_limite_explicito_sem_resetar_consumo(painel, monkeypatch):
    ass = sessao(painel)
    monkeypatch.setattr(ass.exe, 'selecionar', lambda **k: k['esperado'])
    limites = {'tokens': 160000, 'chamadas': 4, 'segundos': 180, 'tentativas': 1}
    livro = ass.ctrl.Orcamento(ass.tracker, ass.fornecedor, limites)
    livro.reservar('legado', ['92'], 'revisor:Plano')
    livro.contabilizar('legado', {'input_tokens': 31000}, 10, 'medido')
    ass.autorizar_limites(limites)
    novo = ass.ctrl.ler(livro.path, {})
    assert novo['limites_autorizados'] == limites and novo['despachos']['legado']['tokens'] == 31000
    with pytest.raises(ass.ctrl.Parada, match='Já existe um orçamento'):
        ass.autorizar_limites(dict(limites, tokens=200000))


@pytest.mark.parametrize('fornecedor', ['codex', 'claude'])
def test_comando_nativo_isolado_e_telemetria(painel, fornecedor, monkeypatch):
    ass = sessao(painel, fornecedor)
    E = ass.exe
    livro = orcamento(ass)
    executor = E.Executor(fornecedor, Path(f'{fornecedor}.exe'), 'sonnet' if fornecedor == 'claude' else '', 'low')
    resposta = {'texto': 'Confira a memória antes de concluir.', 'possivel_erro': True}

    class Processo:
        pid, returncode = os.getpid(), 0

        def __init__(self, cmd, **kw):
            self.log = kw['stdout']
            assert str(cmd[0]) == f'{fornecedor}.exe'
            if fornecedor == 'codex':
                assert 'read-only' in cmd and 'shell_tool' in cmd and '--output-schema' in cmd
            else:
                assert '--allowedTools' not in cmd and cmd[cmd.index('--tools') + 1] == ''
                assert '--json-schema' in cmd

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def communicate(self, prompt, timeout):
            assert 0 < timeout <= 60 and prompt
            if fornecedor == 'codex':
                eventos = [{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': json.dumps(resposta)}},
                           {'type': 'turn.completed', 'usage': {'input_tokens': 12, 'output_tokens': 4}}]
            else:
                eventos = [{'type': 'assistant', 'message': {'id': 'sintetico', 'usage': {'input_tokens': 12, 'output_tokens': 4}}},
                           {'type': 'result', 'subtype': 'success', 'structured_output': resposta}]
            self.log.write(('\n'.join(map(json.dumps, eventos)) + '\n').encode())

    monkeypatch.setattr(A.subprocess, 'Popen', Processo)
    assert ass._executar(executor, 'contexto sintético', livro, 'assistente:teste')['possivel_erro']
    registro, = livro.registros.values()
    assert registro['fornecedor'] == fornecedor and registro['tokens_medidos'] == 16
    assert ass.ctrl.ler(ass.ctrl.diretorio() / 'workers.json', {}) == {}
