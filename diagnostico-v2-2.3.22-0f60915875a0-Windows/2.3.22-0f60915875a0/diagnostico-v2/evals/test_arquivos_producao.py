"""Protocolo de armazenamento, sem Excel, IA ou cliente real."""
import os
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import arquivos_producao as AP
import carteira_painel as C


@pytest.fixture
def d(tmp_path):
    pasta = tmp_path / 'Empresa Exemplo - 123' / '2. Diagnóstico'
    pasta.mkdir(parents=True)
    return pasta.resolve()


def gravar(p, conteudo='original'):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding='utf-8')


def test_retomada(d):
    antigos = ['carteira.json', '_controle_fluxo/decisoes_carteira.json',
               '.scratch/diagnostico/issues/01.md', '_controle_fluxo/evidencias_wgm.json',
               '_controle_fluxo/evidencias/fonte.xlsx', 'Entregas revisadas/Entrega revisada 1/_revisao/a.json']
    fixos = ['consulta.xlsx', '_controle_fluxo/manifesto_bat.json', 'docs/cliente.pdf', 'modelo.xlsm']
    for rel in antigos + fixos:
        gravar(d / rel)
    assert AP.carteira(d) == d / 'carteira.json'
    assert AP.organizar(d) == len(antigos)
    assert AP.organizar(d) == 0
    assert AP.carteira(d).parent == AP.interna(d)
    assert AP.tracker(d).parent.parent == AP.interna(d)
    for rel in antigos:
        assert not (d / rel).exists()
        assert AP.resolver(d / rel).read_text() == 'original'
    for rel in fixos:
        assert (d / rel).read_text() == 'original'


def test_colisao(d):
    gravar(d / 'carteira.json')
    gravar(AP.interna(d) / 'carteira.json', 'outra')
    with pytest.raises(ValueError):
        AP.organizar(d)
    assert (d / 'carteira.json').read_text() == 'original'
    assert (AP.interna(d) / 'carteira.json').read_text() == 'outra'


def par(d, v, ext='.xlsx', confirmar=lambda: None):
    rev = AP.historico(d) / v
    nomes = AP.nomes(d, ext)
    for nome in nomes.values():
        gravar(rev / nome, v)
    r = dict(chave=v, **{k: str(rev / n) for k,n in nomes.items()})
    cert = dict(arquivos={n: C.sha_arquivo(rev / n) for n in nomes.values()},
                destinos_conferidos={k: str(d / n) for k,n in nomes.items()})
    return AP.disponibilizar(d, rev, r, cert, confirmar)


@pytest.mark.parametrize('ext', ['.xlsx', '.xlsm'])
def test_pasta_historico_e_certificado(d, ext):
    r = par(d, 'a', ext)
    assert Path(r['sumario']) == d / ('Sumário Executivo - Empresa Exemplo' + ext)
    assert Path(r['email_html']) == d / 'E-mail Diagnóstico - Empresa Exemplo.html'
    assert par(d, 'a', ext) == r
    final = par(d, 'b', ext)
    cert = C.ler_json(AP.historico(d) / 'b/_revisao/certificado.json')
    for k, caminho in cert['destinos_conferidos'].items():
        p = Path(caminho)
        assert r[k] == final[k] == caminho and p.parent == d
        assert p.read_text() == 'b' and (Path(r['historico']) / p.name).read_text() == 'a'
        assert C.sha_arquivo(p) == cert['arquivos'][p.name]


def test_falha_segundo_arquivo(d, monkeypatch):
    r = par(d, 'a')
    original = os.replace
    def trocar(src, dst):
        if Path(dst) == Path(r['email_html']):
            raise PermissionError('ocupado')
        return original(src, dst)
    monkeypatch.setattr(os, 'replace', trocar)
    with pytest.raises(PermissionError):
        par(d, 'b')
    assert not (AP.historico(d) / 'b/_revisao/certificado.json').exists()
    assert C.ler_json(AP.controle(d) / 'entrega_comercial.json')['chave'] == 'a'
    for k in ('sumario', 'email_html'):
        assert Path(r[k]).read_text() == 'a'


def test_selecao_alterada_e_modelo_protegido(d):
    def falha():
        raise ValueError('seleção alterada')
    with pytest.raises(ValueError, match='seleção'):
        par(d, 'a', confirmar=falha)
    assert not list(d.glob('*.xlsx'))
    modelo = d / AP.nomes(d, '.xlsm')['sumario']
    gravar(modelo)
    with pytest.raises(ValueError, match='sem vínculo'):
        par(d, 'b', '.xlsm')
    assert modelo.read_text() == 'original'

@pytest.mark.parametrize('ponto', ['preparada', 'entre', 'controle', 'confirmada'])
@pytest.mark.parametrize('primeira', [False, True])
def test_queda_real_e_recuperacao(d, ponto, primeira):
    import subprocess
    if not primeira:
        par(d, 'v1', '.xlsm')
    programa = """
import os, sys
from pathlib import Path
from test_arquivos_producao import AP, par
d = Path(sys.argv[1])
ponto = sys.argv[2]
troca = os.replace
def interromper(src, dst):
    alvo = Path(dst)
    if ponto == 'controle' and alvo.name == 'entrega_comercial.json':
        os._exit(73)
    troca(src, dst)
    if ((ponto == 'entre' and alvo == d / AP.nomes(d, '.xlsm')['sumario'])
        or (ponto == 'confirmada' and alvo.name == 'entrega_comercial.json')
        or (ponto == 'preparada' and alvo.name == 'publicacao_par.json')):
        os._exit(73)
os.replace = interromper
par(d, 'v2', '.xlsm')
"""
    assert subprocess.run([sys.executable, '-B', '-c', programa, str(d), ponto],
                          cwd=Path(__file__).parent).returncode == 73
    AP.recuperar_entrega(d)
    AP.recuperar_entrega(d)
    assert not list(AP.historico(d).glob('.publicando-*'))
    marca = AP.controle(d) / 'entrega_comercial.json'
    versao = 'v2' if ponto == 'confirmada' else (None if primeira else 'v1')
    if versao:
        reg = C.ler_json(marca)
        assert reg['chave'] == versao
        for nome, h in reg['hashes'].items():
            assert (d / nome).read_text() == versao and C.sha_arquivo(d / nome) == h
    else:
        assert not marca.exists() and not list(d.glob('*.*'))
    par(d, 'v2', '.xlsm')
    for nome in AP.nomes(d, '.xlsm').values():
        assert (d / nome).read_text() == 'v2'
        if not primeira:
            assert (AP.historico(d) / 'v1' / nome).read_text() == 'v1'
    assert C.ler_json(marca)['chave'] == 'v2'


def test_recuperacao_nao_sobrescreve_edicao_externa(d, monkeypatch):
    r = par(d, 'a')
    original = os.replace
    def trocar(src, dst):
        original(src, dst)
        if Path(dst) == Path(r['sumario']):
            gravar(Path(r['email_html']), 'externo')
            raise OSError('queda')
    monkeypatch.setattr(os, 'replace', trocar)
    with pytest.raises(ValueError, match='fora do painel'):
        par(d, 'b')
    with pytest.raises(ValueError, match='fora do painel'):
        AP.recuperar_entrega(d)
    assert Path(r['email_html']).read_text() == 'externo'
    assert C.ler_json(AP.controle(d) / 'entrega_comercial.json')['chave'] == 'a'
