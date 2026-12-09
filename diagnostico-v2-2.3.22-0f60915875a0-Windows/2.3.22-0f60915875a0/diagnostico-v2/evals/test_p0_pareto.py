"""Contratos P0. Nenhum teste desta bateria usa CLI de IA ou pasta real de cliente."""
import json
import importlib.util
import os
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

AQUI = Path(__file__).resolve().parent.parent / 'scripts'
sys.path.insert(0, str(AQUI))
import auditoria_pareto as AP
import controle_execucao as C
import encerramento
import executores as E
import fechar
import recibos_aceite as RA
import supervisor as S
import tickets as T
import triagem_pareto as TP


@pytest.fixture
def tracker(tmp_path, monkeypatch):
    monkeypatch.setenv('DIAG_V2_COORDENACAO', str(tmp_path / 'global'))
    cli = tmp_path / 'CLIENTE SINTÉTICO'
    (cli / '2. Diagnóstico').mkdir(parents=True)
    T.iniciar(cli)
    return T.Tracker(cli)


@pytest.fixture
def limites():
    return {'chamadas': 3, 'tentativas': 2, 'tokens': 100, 'segundos': 300}


def test_verifica_lancador_direto_do_pf(tmp_path):
    cliente = tmp_path / 'Empresa & %'
    cliente.mkdir()
    cmd, _ = fechar.gravar_cmd(cliente, cliente, cliente)
    assert encerramento.alvo_pf(cmd)[0]
    texto = cmd.read_text(encoding='utf-8')
    cmd.write_text(texto.replace('set "PY=', 'set "PY_INEXISTENTE='), encoding='utf-8')
    assert not encerramento.alvo_pf(cmd)[0]


def test_verifica_lancador_legado_e_recusa_explorer(tmp_path):
    cmd = tmp_path / 'abrir_pf.cmd'
    bat = tmp_path / 'Processar NCM - Cliente.bat'
    cmd.write_text(f'set "LANCADOR={bat}"\ncall "%LANCADOR%"\n', encoding='utf-8')
    assert not encerramento.alvo_pf(cmd)[0]
    bat.touch()
    assert encerramento.alvo_pf(cmd)[0]
    cmd.write_text(f'set "PASTA={tmp_path}"\nexplorer.exe "%PASTA%"\n', encoding='utf-8')
    assert not encerramento.alvo_pf(cmd)[0]


def test_snapshot_p0_exige_migracao_antes_do_relancamento(tracker, monkeypatch):
    import versoes

    monkeypatch.delenv('DIAG_V2_FIXADA', raising=False)
    monkeypatch.setattr(versoes, 'versao_da_execucao', lambda _: {'versao': '2.3.20-p0'})
    with pytest.raises(C.Parada, match='migração explícita'):
        S.executar_na_versao_fixada(tracker, SimpleNamespace(migrar_versao=''), [])


def test_bloqueia_cruzado_sem_busca_ou_cli(monkeypatch):
    monkeypatch.setattr(E.subprocess, 'run', lambda *a, **k: pytest.fail('nenhum subprocesso'))
    with pytest.raises(E.SemExecutor, match='claude bloqueado'):
        E.selecionar(esperado='claude', env={'CODEX_THREAD_ID': 'teste'})
    with pytest.raises(E.SemExecutor, match='codex bloqueado'):
        E.selecionar(esperado='codex', env={'CLAUDECODE': '1'})
    with pytest.raises(E.SemExecutor, match='ambígua'):
        E.selecionar(env={'CODEX_THREAD_ID': 'teste', 'CLAUDECODE': '1'})
    with pytest.raises(E.SemExecutor, match='API'):
        E.selecionar(env={'CODEX_THREAD_ID': 'teste', 'OPENAI_API_KEY': 'sintetica'})


def test_codex_assinatura_comando_isolado(tmp_path, monkeypatch):
    binario = tmp_path / 'codex.exe'
    binario.touch()
    env = {'CODEX_THREAD_ID': 'teste', 'CODEX_APP_RUNTIME_CLI_PATH': str(binario)}
    chamadas = []

    def login(cmd, **kw):
        chamadas.append(cmd)
        return SimpleNamespace(stdout='', stderr='Logged in using ChatGPT', returncode=0)

    monkeypatch.setattr(E.subprocess, 'run', login)
    e = E.selecionar(modelo='gpt-teste', env=env)
    cmd = e.comando(sessao='uma-sessao-antiga')
    assert chamadas == [[str(binario), 'login', 'status']]
    assert cmd[:2] == [str(binario), 'exec']
    assert {'--ephemeral', '--ignore-user-config', '--json'}.issubset(cmd)
    assert 'uma-sessao-antiga' not in cmd


def test_codex_auth_api_reprovada(tmp_path, monkeypatch):
    binario = tmp_path / 'codex.exe'
    binario.touch()
    env = {'CODEX_THREAD_ID': 'teste', 'CODEX_APP_RUNTIME_CLI_PATH': str(binario)}
    monkeypatch.setattr(E.subprocess, 'run', lambda *a, **kw: SimpleNamespace(
        stdout='Logged in using an API key', stderr='', returncode=0))
    with pytest.raises(E.SemExecutor, match='assinatura ChatGPT'):
        E.selecionar(env=env)


def test_claude_pode_usar_apenas_login_de_assinatura_simulado(tmp_path, monkeypatch):
    binario = tmp_path / 'claude.exe'
    binario.touch()
    monkeypatch.setattr(E.shutil, 'which', lambda *a, **k: str(binario))

    def status(method):
        return lambda *a, **k: SimpleNamespace(stdout=json.dumps({'authMethod': method}), stderr='', returncode=0)

    monkeypatch.setattr(E.subprocess, 'run', status('api_key_helper'))
    with pytest.raises(E.SemExecutor, match='assinatura claude.ai'):
        E.selecionar(env={'CLAUDECODE': '1'})
    monkeypatch.setattr(E.subprocess, 'run', status('claude.ai'))
    comando = E.selecionar(env={'CLAUDECODE': '1'}).comando(sessao='id-antigo')
    assert comando[:2] == [str(binario), '-p']
    assert '--no-session-persistence' in comando and 'id-antigo' not in comando


def test_orcamento_persistente_na_troca_de_plataforma(tracker, limites):
    o = C.Orcamento(tracker.raiz, 'claude', limites)
    o.reservar('a', ['12'], 'executor')
    o.contabilizar('a', {'input_tokens': 10, 'cache_read_input_tokens': 86, 'output_tokens': 4}, 12, 'medido')
    retomado = C.Orcamento(tracker.raiz, 'codex', limites)
    with pytest.raises(C.Parada, match='tokens atingido'):
        retomado.reservar('b', ['13'], 'executor')
    assert set(retomado.registros) == {'a'}


def test_reservas_ativas_contam_antes_de_cada_despacho(tracker, limites):
    C.gravar(tracker.raiz / 'supervisor' / 'limites-por-etapa.json', {'auditoria': {'tokens': 55}})
    o = C.Orcamento(tracker.raiz, 'codex', limites)
    o.reservar('ativo', ['92'], 'revisor:Plano')
    assert o.registros['ativo']['reserva_tokens'] == 34
    with pytest.raises(C.Parada, match='34 ativos'):
        o.reservar('segundo', ['92'], 'revisor:Regras')
    assert set(o.registros) == {'ativo'}
    o.contabilizar('ativo', {'input_tokens': 20}, 1, 'medido')
    o.reservar('segundo', ['92'], 'revisor:Regras')
    o.contabilizar('segundo', {}, 1, 'indisponível')
    assert o.totais(o.registros.values())['tokens'] == 54
    o.verificar()


def test_limite_por_etapa_tipo_e_tentativa(tracker, limites):
    C.gravar(tracker.raiz / 'supervisor' / 'limites-por-etapa.json', {'auditoria': {'chamadas': 1}})
    o = C.Orcamento(tracker.raiz, 'codex', limites)
    o.reservar('a', ['92'], 'revisor:Plano')
    o.contabilizar('a', {'input_tokens': 9, 'cached_input_tokens': 5}, 1, 'medido')
    assert o.registros['a']['tokens'] == 9
    with pytest.raises(C.Parada, match='auditoria: orçamento de chamadas'):
        o.reservar('b', ['93'], 'executor')
    o.reservar('c', ['12'], 'executor')
    o.contabilizar('c', {'input_tokens': 10}, 3, 'medido')
    o.reservar('d', ['12'], 'executor')
    with pytest.raises(C.Parada, match='teto de 2'):
        o.verificar(['12'], 'executor')


def test_lock_global_recusa_outro_processo(tracker):
    codigo = ('import sys; sys.path.insert(0, sys.argv[1]); import controle_execucao as c; '
              'c.exclusao("empresa").__enter__()')
    env = {**os.environ, 'DIAG_V2_COORDENACAO': str(C.diretorio())}
    with C.exclusao('empresa'):
        segundo = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', codigo, str(AQUI)], env=env,
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                 encoding='utf-8', errors='replace', check=False, timeout=10)
    assert segundo.returncode != 0 and 'outra execu' in segundo.stderr
    with C.exclusao('empresa'):
        pass


def test_worker_sobrevivente_impede_retomada(tracker):
    C.registrar_worker('01', SimpleNamespace(pid=os.getpid()))
    with pytest.raises(C.Parada, match='permanece ativo'):
        C.ativos_da_rodada()
    C.registrar_worker('01', remover=True)
    C.ativos_da_rodada()


def test_cota_terminal_sem_retentar_offline(tracker, limites, monkeypatch):
    opts = SimpleNamespace(executor=SimpleNamespace(fornecedor='codex'))
    s = S.Supervisor(tracker.cli, opts)
    s.orcamento = C.Orcamento(tracker.raiz, 'codex', limites)
    monkeypatch.setattr(s, 'lancar', lambda *a, **k: pytest.fail('tentativa proibida'))
    monkeypatch.setattr(s, 'avisar', lambda _: None)
    s.falha_processo(SimpleNamespace(executor=opts.executor), {'erro': 'usage_limit_reached'})
    assert s.parada.codigo == 7
    with pytest.raises(C.Parada, match='cota do codex'):
        C.Orcamento(tracker.raiz, 'codex', limites).verificar()
    C.Orcamento(tracker.raiz, 'claude', limites).verificar()


def test_lote_92_respeita_dois_workers_mesmo_com_cinco_eixos(tracker, monkeypatch, limites):
    limites.update(chamadas=10, tokens=1000000)
    monkeypatch.setattr(E, 'medir_ambiente', lambda *_: 30000)
    monkeypatch.setattr(E.Acesso, 'conferir', lambda *_: None)
    opts = SimpleNamespace(executor=SimpleNamespace(fornecedor='codex'), paralelo=2)
    s = S.Supervisor(tracker.cli, opts)
    s.orcamento = C.Orcamento(tracker.raiz, 'codex', limites)
    s.est = S.Estado(tracker)
    monkeypatch.setattr(s, 'avisar', lambda _: None)
    monkeypatch.setattr(C, 'registrar_worker', lambda *a, **k: None)
    monkeypatch.setattr(AP, 'eixo_valido', lambda tr, papel, ins: papel == 'revisor:Plano')
    monkeypatch.setattr(S, 'Processo', lambda tr, opts, nns, papel, cl, prompt, **kw:
                        SimpleNamespace(nns=nns, papel=papel, sessao=papel, p=SimpleNamespace(pid=4242)))
    s.despachar_revisao()
    assert len(s.rodando) == 2
    assert len(s.execucao_em_espera) == 2
    assert len(s.orcamento.registros) == 2
    assert 'revisor:Plano' not in {p.papel for p in s.rodando}


@pytest.mark.parametrize('anterior', ['2.3.18', '2.3.19', '2.3.20-p0', '2.3.20', '2.3.21'])
def test_migracao_operacional_preserva_aceitos_sem_rerodar_gate(tracker, monkeypatch, anterior):
    for t in tracker.tickets():
        tracker.gravar_status(t.id, 'done')
    s = S.Supervisor(tracker.cli, SimpleNamespace(executor=SimpleNamespace(fornecedor='codex')))
    s.est = S.Estado(tracker)
    s.est.dados['versao_skill'] = anterior
    monkeypatch.setattr(s, 'avisar', lambda _: None)
    monkeypatch.setattr(T, 'aceite', lambda *a: pytest.fail('aceite previamente validado'))
    s._revalidar_versao()
    assert all(t.status == 'done' for t in tracker.tickets())
    assert s.est.dados['versao_skill'] == json.loads((AQUI.parent / 'skill_release.json').read_bytes())['versao']


def test_transcricao_codex_preserva_erro_de_cota(tmp_path):
    p = tmp_path / 'log.jsonl'
    p.write_text('\n'.join(map(json.dumps, [
        {'type': 'thread.started', 'thread_id': 'sintetica'},
        {'type': 'error', 'message': 'usage_limit_reached'},
        {'type': 'turn.failed', 'error': 'conexão encerrada'}])), encoding='utf-8')
    r = E.uso_codex(p, 1, 2, False)
    assert r['id_sessao_nativa'] == 'sintetica' and E.erro_de_cota(r['erro'])
    assert not E.evento_de_cota(b'{"type":"item.completed","message":"weekly limit"}')


def test_eixo_reaproveitado_so_com_entrada_e_prova_identicas(tracker):
    papel = 'revisor:Plano'
    saida, fontes = AP.saida_eixo(tracker, papel)
    fonte = tracker.d / 'fonte.md'
    fonte.write_text('evidência primária sintética', encoding='utf-8')
    T._gravar(saida, 'Parecer do eixo com escopo e evidência.')
    C.gravar(fontes, [str(fonte.relative_to(tracker.cli))])
    insumos = {'pacote_disponivel': True, 'hash': 'entrada'}
    assert not AP.aprovar_eixo(tracker, papel, [], 'independente', insumos)
    assert AP.eixo_valido(tracker, papel, insumos)
    assert not AP.eixo_valido(tracker, papel, {**insumos, 'hash': 'alterada'})
    fonte.write_text('alterou a prova com o mesmo papel', encoding='utf-8')
    assert not AP.eixo_valido(tracker, papel, insumos)


def test_duas_correcoes_e_bloqueio_de_aprovacao(tracker):
    T._gravar(tracker.raiz / 'revisao.md', '## Regras\n- RV-R1 [Alto] diferença material\n')
    alvo = AP.pendentes_rv(tracker)
    p = tracker.saida('93')
    C.gravar(p / 'verificacao-parcial-p0.json', {'RV-R1': {'escopo_sha': alvo['RV-R1']['escopo_sha'], 'estado': 'reaberto', 'material_corrigivel': True,
                                                         'evidencia': 'a diferença foi identificada', 'falta': 'conciliar'}})
    assert not AP.gravar_verificacao(tracker, alvo, 'verificador independente A')
    assert AP.pendentes_rv(tracker)['RV-R1']['anterior']['tentativas'] == 1
    novo = AP.pendentes_rv(tracker)
    arquivo = p / 'verificacao-parcial-p0.json'
    dados = json.loads(arquivo.read_text(encoding='utf-8'))
    dados['RV-R1']['escopo_sha'] = novo['RV-R1']['escopo_sha']
    C.gravar(arquivo, dados)
    bloqueios = AP.gravar_verificacao(tracker, novo, 'verificador independente B')
    assert bloqueios[0]['estado'] == 'divergencia' and bloqueios[0]['tentativas'] == 2
    assert not AP.pendentes_rv(tracker)
    assert not encerramento.verificar(tracker.cli)['entregue']
    assert 'RV-R1' in encerramento.bloqueios_aprovacao(tracker.cli)[0]


def test_verificacao_reaproveitada_ate_mudar_dependencia(tracker):
    T._gravar(tracker.raiz / 'revisao.md', '## Regras\n- RV-R1 [Médio] diferença material\n')
    p = tracker.saida('93')
    fonte = tracker.d / 'prova.md'
    fonte.write_text('prova sintética', encoding='utf-8')
    chave = AP.pendentes_rv(tracker)['RV-R1']['escopo_sha']
    C.gravar(p / 'correcoes-p0.json', {'RV-R1': {'escopo_sha': chave, 'valor': 400, 'causa': 'duplicação', 'correcao': 'conciliação',
                                              'dependencias': ['10'], 'fontes': [str(fonte.relative_to(tracker.cli))]}})
    C.gravar(p / 'verificacao-parcial-p0.json', {'RV-R1': {'escopo_sha': chave, 'estado': 'resolvido', 'evidencia': 'conciliado'}})
    assert not AP.gravar_verificacao(tracker, AP.pendentes_rv(tracker), 'independente')
    assert not AP.pendentes_rv(tracker)
    T._gravar(tracker.saida('10') / 'julgamento.json', '{}')
    assert list(AP.pendentes_rv(tracker)) == ['RV-R1']


def test_painel_bloqueia_manter_e_gerar_com_rv_material(tracker):
    C.gravar(tracker.saida('93') / 'bloqueio-aprovacao.json',
             {'bloqueios': [{'id': 'RV-R1', 'gravidade': 'Alto', 'falta': 'prova'}]})
    path = AQUI.parent / 'painel' / 'painel-carteira.py'
    spec = importlib.util.spec_from_file_location('painel_teste_p0', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    painel = mod.PainelCarteira.__new__(mod.PainelCarteira)
    painel.trava, painel.job, painel.raiz, painel.scripts_skill = threading.RLock(), {}, tracker.cli, AQUI
    painel.C = SimpleNamespace(validar=lambda _: ([], []))
    painel.carteira = lambda: {}
    status, r = painel.decidir({'acao': 'manter', 'alvo': 'id-sintetico'})
    assert status == 422 and 'RV-R1' in r['erros'][0]
    status, r = painel.gerar({'chave': 'id-sintetico'})
    assert status == 422 and 'RV-R1' in r['erros'][0]


def test_aceite_com_hash_invalida_so_ao_mudar_assinatura(tracker, monkeypatch):
    assinatura = {'regras': 'r', 'entradas': 'e', 'dependencias': 'd', 'saidas': 's'}
    monkeypatch.setattr(RA, 'assinatura', lambda *a: assinatura.copy())
    t = SimpleNamespace(id='12')
    calls = []

    def validar():
        calls.append(1)
        return T.Resultado()

    assert RA.aceitar(tracker, t, validar, {}).ok
    assert RA.aceitar(tracker, t, validar, {}) is True
    assinatura['dependencias'] = 'novo'
    assert RA.aceitar(tracker, t, validar, {}).ok
    assert len(calls) == 2


def test_acervo_grande_pula_cache_antes_de_ler_conteudo(tracker, monkeypatch):
    monkeypatch.setattr(RA, 'MAX_BYTES', 1000)
    fonte = tracker.cli / '1. Documentos' / 'grande.txt'
    fonte.parent.mkdir()
    fonte.write_bytes(b'x' * 1001)
    monkeypatch.setattr(RA, '_hashes', lambda *a: pytest.fail('origem grande não deve ser aberta para o cache'))
    assert RA.assinatura(tracker, SimpleNamespace(id='10')) is None


def test_triagem_baixo_valor_nao_exclui_lacuna_compliance():
    baixo = TP.avaliar_ponto('crédito simples', {'valor': 50})
    compliance = TP.avaliar_ponto('prazo obrigação acessória', {})
    inaplicavel = TP.avaliar_ponto('tema', {'estado': 'Inaplicável com comprovação', 'evidencia': ['fonte']})
    assert baixo['ia_para_julgamento'] and baixo['nivel'] == 2
    assert compliance['ia_para_julgamento'] and compliance['nivel'] == 3
    assert not inaplicavel['ia_para_julgamento'] and inaplicavel['nivel'] == 1


@pytest.mark.parametrize('mudanca', ['rodada', 'alvo', 'conteudo', 'fonte', 'eixo', 'conjunto'])
def test_rv_mesmo_codigo_nao_transfere_prova(tracker, mudanca):
    p = tracker.saida('93')
    prova = tracker.d / 'origem.txt'
    prova.write_text('documento A', encoding='utf-8')
    arquivo = tracker.raiz / 'revisao.md'
    linha = '## Regras\n- RV-R1 [Médio] T10_X — conferir base\n'
    AP.nova_rodada(tracker, linha)
    def responder(alvo, texto):
        chave = alvo['RV-R1']['escopo_sha']
        C.gravar(p / 'correcoes-p0.json', {'RV-R1': {'escopo_sha': chave, 'valor': 100, 'causa': 'base',
                  'correcao': texto, 'fontes': [str(prova.relative_to(tracker.cli))]}})
        C.gravar(p / 'verificacao-parcial-p0.json', {'RV-R1': {'escopo_sha': chave, 'estado': 'resolvido',
                  'evidencia': texto}})
        AP.gravar_verificacao(tracker, alvo, 'independente')
    antes = AP.pendentes_rv(tracker)
    responder(antes, 'prova anterior')
    assert T._checar_verificacao_93(tracker) == []
    primeiro = (p / 'verificacao.json').read_bytes()
    if mudanca in ('rodada', 'conjunto'):
        AP.nova_rodada(tracker, linha)
    txt = arquivo.read_text(encoding='utf-8')
    if mudanca in ('alvo', 'conjunto'):
        txt = txt.replace('T10_X', 'T11_Y')
    if mudanca in ('conteudo', 'conjunto'):
        txt = txt.replace('conferir base', 'alterar cálculo')
    if mudanca == 'eixo':
        txt = txt.replace('Regras', 'Plano')
    if mudanca in ('fonte', 'conjunto'):
        prova.write_text('documento B', encoding='utf-8')
    T._gravar(arquivo, txt)
    atual = AP.pendentes_rv(tracker)
    assert atual['RV-R1']['anterior'] == {}
    assert T._checar_verificacao_93(tracker)
    assert encerramento.bloqueios_aprovacao(tracker.cli)
    destino = tracker.an / 'Execucoes PF' / 'diagnosticos' / 'v1'
    destino.mkdir(parents=True)
    T._gravar(destino / 'achados.json', '{}')
    gravado = S.registrar_revisao(tracker)
    item = json.loads(gravado.read_text(encoding='utf-8'))['apontamentos'][0]
    assert item['tratamento'] == 'pendente' and not item['justificativa']
    from conferir_entrega import conferir_revisao
    assert any('SEM-VINCULO' in f for f in conferir_revisao(gravado)[0])
    with pytest.raises(ValueError):
        AP.gravar_verificacao(tracker, atual, 'independente')
    responder(atual, 'prova nova')
    assert not AP.pendentes_rv(tracker)
    assert any(f.read_bytes() == primeiro for f in (p / 'historico-rv').rglob('verificacao.json'))
    with pytest.raises(ValueError):
        S.registrar_revisao(tracker)
    assert 'prova nova' not in gravado.read_text(encoding='utf-8')


def test_rv_legado_sem_identidade_bloqueia(tracker):
    T._gravar(tracker.raiz / 'revisao.md', '## Plano\n- RV-P1 [Médio] T15_X — recalcular\n')
    C.gravar(tracker.saida('93') / 'verificacao.json', {'verificador': 'outro', 'itens':
             {'RV-P1': {'estado': 'resolvido', 'evidencia': 'tratava de outro item'}}})
    assert T._checar_verificacao_93(tracker)
    assert encerramento.bloqueios_aprovacao(tracker.cli)


def test_ambiente_worker_sem_perfil_de_provedor_herdado():
    env = {'PATH': 'x', 'CLAUDE_CODE_USE_OPENAI': '1', 'ANTHROPIC_DEFAULT_SONNET_MODEL': 'cc/x',
           'CLAUDE_CODE_PROVIDER_PROFILE_ENV_APPLIED': '1', 'OPENCLAUDE_HEAP_RELAUNCHED': '1', 'CLAUDECODE': '1'}
    assert E.ambiente_worker('claude', env) == {'PATH': 'x', 'CLAUDECODE': '1'}


def test_worker_morto_antes_do_registro_nao_quebra(tracker):
    p = subprocess.Popen([sys.executable, '-c', 'pass'])
    p.wait()
    C.registrar_worker('01', p)
    C.ativos_da_rodada()
