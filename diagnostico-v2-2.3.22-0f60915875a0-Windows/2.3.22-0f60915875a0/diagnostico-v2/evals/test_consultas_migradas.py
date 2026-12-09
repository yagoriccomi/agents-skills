"""Consultas assinadas antes da mudança do tracker, sem acesso a clientes ou executores."""
import hashlib
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import arquivos_producao as AP
import contrato as C
import controle_execucao as CTRL
import frentes
import validar_especificacao as V


def lote(raiz, quantidade, frentes):
    import json
    from io import BytesIO
    from openpyxl import Workbook

    d = raiz / '2. Diagnóstico'
    an = AP.interna(d)
    an.mkdir(parents=True)
    spec = an / 'especificacao.json'
    rec = an / 'recortes.py'
    rec.write_text('def levantar(ctx): pass\n', encoding='utf-8')
    wb = Workbook()
    wb.active.title = 'Base'
    wb.active.append(['Periodo', 'Valor'])
    wb.active.append(['01/2026', 42])
    dados = BytesIO()
    wb.save(dados)
    wb.close()
    consultas = {}
    for i in range(quantidade):
        papel = d / AP.TRACKER / 'saidas' / str(10 + i % frentes) / 'papeis' / f'AP_{i}.xlsx'
        papel.parent.mkdir(parents=True, exist_ok=True)
        papel.write_bytes(dados.getvalue())
        consultas[str(i)] = dict(arquivo=papel.relative_to(raiz).as_posix(), aba_base='Base', coluna_periodo='Periodo')
    spec.write_text(json.dumps(dict(versao=1, raiz_cliente='../..', data_analise='2026-02-28',
                                    saida=(an / 'Execucoes PF').relative_to(raiz).as_posix(),
                                    recortes=rec.relative_to(raiz).as_posix(), consultas=consultas)), encoding='utf-8')
    assert not V.estrutura(*C.carregar_spec(spec), spec)[0]
    return d, spec


@pytest.mark.parametrize('n,frentes_afetadas', [(20, 11), (8, 7)])
def test_migracao_sem_regravar(tmp_path, n, frentes_afetadas):
    from levantamento import Contexto
    d, p = lote(tmp_path / 'Firma [ABC]', n, frentes_afetadas)

    def hashes():
        return {a.relative_to(AP.tracker(d)): hashlib.sha256(a.read_bytes()).hexdigest()
                for a in AP.tracker(d).rglob('*') if a.is_file()}

    antes, original = hashes(), p.read_bytes()
    assert len(antes) == n
    AP.organizar(d)
    spec, raiz, saida = C.carregar_spec(p)
    assert not V.estrutura(spec, raiz, saida, p)[0]
    ctx = Contexto(p)
    for codigo, cfg in spec['consultas'].items():
        assert ctx.consulta(codigo)['Valor'].tolist() == [42]
        fonte = Path(ctx.fontes[codigo]['arquivo'])
        assert fonte == frentes._resolver_arquivo(raiz, cfg['arquivo'])
        assert fonte == C.caminho(raiz, cfg['arquivo'])
        assert [fonte] == C.origens_consulta(raiz, str(fonte.relative_to(raiz)), saida)
    assert hashes() == antes and original == p.read_bytes()


def test_chave_acompanha_papel_de_outra_frente(tmp_path):
    import tickets as T
    d, p = lote(tmp_path, 2, 2)
    spec, raiz, _ = C.carregar_spec(p)

    def chave():
        return T._chave_testar(T.Tracker(raiz), '10', spec, p, p.parent / 'recortes.py', None)

    antes = chave()
    AP.organizar(d)
    assert chave() == antes
    papel = C.caminho(raiz, spec['consultas']['1']['arquivo'])
    papel.write_bytes(b'conteudo divergente')
    assert chave() != antes


def test_sem_busca_por_nome_ou_escolha_ambigua(tmp_path):
    d, p = lote(tmp_path, 1, 1)
    AP.organizar(d)
    spec, raiz, saida = C.carregar_spec(p)
    cfg = spec['consultas']['0']
    papel = C.caminho(raiz, cfg['arquivo'])
    cfg['arquivo'] = cfg['arquivo'].replace('AP_0.xlsx', '*.xlsx').replace('/', '\\')
    (papel.parent / '~$AP_0.xlsx').touch()
    assert C.origens_consulta(raiz, cfg['arquivo'], saida) == [papel]
    outro = papel.with_name('AP_1.xlsx')
    outro.touch()
    assert 'casa 2 arquivo' in V.estrutura(spec, raiz, saida, p)[0][0]
    outro.unlink()
    cfg['aba_base'] = 'Ausente'
    assert 'não existe' in V.estrutura(spec, raiz, saida, p)[0][0]
    papel.rename(d / papel.name)
    assert 'casa 0 arquivo' in V.estrutura(spec, raiz, saida, p)[0][0]
    (d / AP.TRACKER).mkdir(parents=True)
    assert 'Dois trackers' in V.estrutura(spec, raiz, saida, p)[0][0]
    with pytest.raises(ValueError, match='fora da pasta'):
        C.origens_consulta(raiz, '../*.xlsx', saida)


@pytest.mark.parametrize('uso,debito', [({}, 40000), ({'input_tokens': 17, 'cached_input_tokens': 12,
                                                      'output_tokens': 6}, 23)])
def test_reconciliacao_sem_restituir_chamada(tmp_path, monkeypatch, uso, debito):
    monkeypatch.setenv('DIAG_V2_COORDENACAO', str(tmp_path / 'coord'))
    limites = dict(tokens=40000, chamadas=1, tentativas=1, segundos=120)
    livro = CTRL.Orcamento(tmp_path, 'codex', limites)
    livro.registrar_limites()
    livro.reservar('despacho', ['10'], 'executor')
    with pytest.raises(CTRL.Parada, match='interrompido'):
        CTRL.Orcamento(tmp_path, 'codex', limites).verificar_recuperacao()
    with CTRL.exclusao('empresa'):
        CTRL.ativos_da_rodada()
        livro.contabilizar('despacho', uso, 21, 'medido' if uso else 'uso_indisponivel')
    reaberto = CTRL.Orcamento(tmp_path, 'codex', limites)
    reaberto.verificar_recuperacao()
    assert reaberto.dados['limites_autorizados'] == limites
    assert reaberto.totais(reaberto.registros.values()) == dict(chamadas=1, tokens=debito, segundos=21)
    assert reaberto.registros['despacho']['tokens_medidos'] == (debito if uso else None)
    with pytest.raises(CTRL.Parada, match='tentativas|despachos'):
        reaberto.reservar('novo', ['10'], 'executor')


def test_retomar_pelo_aceite_sem_despacho(tmp_path, monkeypatch):
    import supervisor as S
    import tickets as T
    from types import SimpleNamespace

    monkeypatch.setenv('DIAG_V2_COORDENACAO', str(tmp_path / 'coord'))
    cli = tmp_path / 'Empresa'
    d, p = lote(cli, 2, 2)
    tr = T.Tracker(cli)
    tr.issues.mkdir()
    for nn in ('10', '11', '91', '92'):
        deps = {'91': '10, 11', '92': '91'}.get(nn, 'nenhum')
        (tr.issues / f'{nn}-teste.md').write_text(
            f'# {nn}: Conferência\n\n**Blocked by:** {deps}\n**Status:** ready-for-agent\n'
            '**Tipo:** investigação\n**Frente:** teste\n', encoding='utf-8')
        if int(nn) < 90:
            (tr.saida(nn) / 'resumo.md').write_text('Conciliação de teste.', encoding='utf-8')
            T.mudar_status(cli, nn, 'claimed', agente='verificador-local')
            T.mudar_status(cli, nn, 'done')
    assert [t.id for t in tr.fronteira()] == ['91']
    AP.organizar(d)
    sup = S.Supervisor(cli, SimpleNamespace(sem_ia=True, apenas={'91'}))
    tr = sup.tr
    antes = (tr.raiz / 'eventos.jsonl').read_bytes()
    S.devolver(tr, {'10': ['consulta movida'], '11': ['consulta movida']}, '91: pendência em texto', 'teste')
    T.mudar_status(cli, '10', 'claimed', agente='interrompido')
    assert V.validar(p, executar_recortes=False)['etapas']['estrutura'] == 'ok'
    assert sup.fechar('10') == []
    assert sup.claim('11', 'conferencia-local')
    resumo = tr.saida('11') / 'resumo.md'
    resumo.rename(resumo.with_suffix('.bak'))
    assert any('resumo.md' in erro for erro in sup.fechar('11'))
    assert tr.ticket('11').status == 'claimed' and tr.bloqueado_por(tr.ticket('91'))
    resumo.with_suffix('.bak').rename(resumo)
    assert sup.fechar('11') == []
    assert [t.id for t in tr.fronteira()] == ['91']
    assert tr.ticket('92').status == 'ready-for-agent'
    assert (tr.raiz / 'eventos.jsonl').read_bytes().startswith(antes)
    assert not (tr.raiz / 'supervisor' / 'orcamento.json').exists()
