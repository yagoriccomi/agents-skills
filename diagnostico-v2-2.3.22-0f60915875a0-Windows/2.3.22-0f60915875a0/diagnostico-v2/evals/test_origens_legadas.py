"""Leituras em arquivos reais de teste, sem alterar os identificadores das fontes."""
import hashlib
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import arquivos_producao as AP
import auditoria_pareto as auditoria
import carteira_painel as carteira
import checklist_execucao as ce
import contrato
import memoria
import recibos_checklist as rc
import tickets as T
from conferir_trilhas import dentro


def gravar(p, texto='id,valor\n1,42\n'):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding='utf8')
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_aba_derivada_exige_prova_propria_e_preserva_consultas_091_092(tmp_path):
    import json
    import openpyxl
    import pyarrow as pa
    import pyarrow.parquet as pq
    import auditoria_pareto
    import fechar
    d = tmp_path/'2. Diagnóstico'
    pac = d/'_Análise das consultas/pacote'
    pac.mkdir(parents=True)
    ref = tmp_path/'referencias'
    def salvar(p,obj):
        return gravar(p,json.dumps(obj,ensure_ascii=False))
    gravar(ref/'checklist_pontos.txt','ORIGEM|091|Verificar a origem\nOUTRA|092|Verificar a consulta independente\n')
    salvar(ref/'catalogo_consultas.json',{'consultas':{'091':{},'092':{}}})
    salvar(ref/'familias_oportunidades.json',{'familias':[]})
    salvar(ref/'checklist_fontes.json',{})
    livro = openpyxl.Workbook()
    livro.active.title = '092'
    livro.active.append(['Valor'])
    livro.active.append([10])
    arq = d/'091 - Exemplo.xlsx'
    livro.save(arq)
    fonte = dict(arquivo=str(arq.relative_to(tmp_path)),localizador='092',sha256=ce.hash_arquivo(arq))
    parquet = d/'linhas.parquet'
    pq.write_table(pa.table({'linha':[2],'triagem':['verificada']}),parquet)
    trilha = dict(aba='092',fonte=arq.name,linhas_com_conteudo=2,grupos={'verificada':1},
                  trilha=str(parquet.relative_to(tmp_path)),sha256_trilha=ce.hash_arquivo(parquet))
    salvar(pac/'cobertura_de_linhas.json',dict(trilhas=[trilha]))
    declaracao = dict(fonte=fonte['arquivo'],aba='092',arquivo=trilha['trilha'],
                      sha256_trilha=trilha['sha256_trilha'],sha256_fonte=fonte['sha256'])
    salvar(tmp_path/'trilhas.json',[declaracao])
    frente = dict(chave='teste',consulta='091_092',origem=dict(tipo='manual'))
    medidos = {k:dict(estado='sem_achado',criterio='conferência',resultado='sem diferença',
                        origens=[origem],fontes_universo=[fonte],universo=1,avaliadas=1)
               for k,origem in [('ORIGEM','091'),('FRENTE_teste','091_092'),('ROTEIRO_091_092','091_092')]}
    memoria = dict(arquivo='memoria.json',localizador='pontos',sha256=salvar(tmp_path/'memoria.json',dict(pontos=medidos)))
    recibos = {k:dict(v,ponto=k,evidencias=[fonte],memoria=memoria) for k,v in medidos.items()}
    spec = dict(consultas={'091_092':dict(arquivo=fonte['arquivo'],aba_base='092')},frentes=[frente],
                resultados_checklist=recibos,arquivos_triagem_por_linha=['trilhas.json'])
    def fechar_amostra():
        cob = dict(frentes=[frente],consultas=[dict(codigo=k,estado='lida') for k in ('091','092','091_092')],
                   cobertura_do_checklist=dict(completa=True),pendencias=[],resumo='')
        reg = dict(raiz_cliente=str(tmp_path),validacao_cobertura=cob,versao_analise='exemplo')
        saida = ce.incorporar(reg,spec,pac,ref)
        salvar(pac/'achados.json',reg)
        salvar(pac/'diagnostico.json',{})
        assert fechar.resumo_pacote(pac)['checklist']==saida['contagem']
        assert auditoria_pareto.conclusoes(None,pac)==saida
        return saida
    saida = fechar_amostra()
    assert saida['abertos']==['OUTRA'] and not saida['completo']
    vinculo, = [p for p in saida['pontos'] if p['ponto']=='ROTEIRO_091_092']
    assert vinculo['pontos_vinculados']==['FRENTE_teste','ORIGEM'] and vinculo['avaliadas']==1
    # Um recibo direto de ROTEIRO nunca supre aba, trilha ou ponto comum ausentes.
    for campo,valor in [('sha256_fonte','0'*64),('sha256_trilha','1'*64),('aba','093')]:
        salvar(tmp_path/'trilhas.json',[dict(declaracao,**{campo:valor})])
        assert 'ROTEIRO_091_092' in fechar_amostra()['abertos']
    salvar(tmp_path/'trilhas.json',[declaracao])
    for k in ('FRENTE_teste','ORIGEM'):
        removido = recibos.pop(k)
        assert 'ROTEIRO_091_092' in fechar_amostra()['abertos']
        recibos[k] = removido
    spec['consultas']['091_092']['aba_base'] = '093'
    assert 'ROTEIRO_091_092' in fechar_amostra()['abertos']


def test_mesma_prova_nas_duas_estruturas(tmp_path):
    cli = tmp_path / 'Empresa [A]'
    d = cli / '2. Diagnóstico'
    rel = Path(d.name) / AP.TRACKER / 'saidas/17/papeis/AP_1.csv'
    arquivo = cli / rel
    digest = gravar(arquivo)
    atual = AP.interna(d) / rel.relative_to(d.name)
    prova = dict(arquivo=rel.as_posix(), sha256=digest, localizador='linhas')
    for alvo in (arquivo, atual):
        tr = T.Tracker(cli)
        for nome in (str(rel), rel.as_posix(), arquivo, atual):
            assert AP.fonte(cli, nome, sha256=digest) == alvo
            assert contrato.caminho(cli, nome) == alvo
            assert contrato.origens_consulta(cli, nome, sha256=digest) == [alvo]
            assert rc.resolver(nome, cli, tr.an) == alvo
            assert dentro(cli, nome) == alvo
            assert auditoria._fontes(cli, [str(nome)]) == {alvo}
        assert ce.fonte_valida(prova, cli, {})
        assert T._arquivo_fonte(tr, prova) == alvo
        assert not memoria.fonte_ausente(cli, rel.as_posix())
        if alvo == arquivo:
            AP.organizar(d)
    assert prova['arquivo'] == rel.as_posix() and not arquivo.exists()
    assert auditoria.mesmos_arquivos(cli, {str(arquivo): digest}, {str(atual): digest})
    assert not auditoria.mesmos_arquivos(cli, {str(arquivo): digest}, {str(atual): '0' * 64})
    assert not auditoria.mesmos_arquivos(cli, {str(arquivo): digest, str(atual): digest}, {str(atual): digest})
    gravar(atual, 'id,valor\n1,43\n')
    assert not ce.fonte_valida(prova, cli, {})
    with pytest.raises(ValueError, match='SHA-256'):
        rc.resolver(rel, cli, tr.an, digest)


def test_outro_cliente_outro_ticket_e_falsos_atalhos(tmp_path):
    cli = tmp_path / 'A'
    outro = tmp_path / 'B'
    rel = Path('2. Diagnóstico') / AP.TRACKER / 'saidas/17/papeis/AP_1.xlsx'
    gravar(outro / rel)
    gravar(cli / str(rel).replace('17', '18'))
    assert not AP.fonte(cli, rel).exists()
    assert not auditoria._fontes(cli, [str(outro / rel)])
    for referencia in (outro / rel, Path('..') / 'B' / rel):
        with pytest.raises(ValueError, match='fora da pasta'):
            AP.fonte(cli, referencia)
    gravar(cli / 'igual.csv')
    gravar(cli / 'base/igual.csv')
    with pytest.raises(ValueError, match='ambígua'):
        AP.fonte(cli, 'igual.csv', cli / 'base')
    gravar(cli / '2. Diagnóstico' / AP.ANALISE / AP.TRACKER / 'saidas/17/papeis/AP_1.xlsx')
    with pytest.raises(ValueError, match='Dois trackers'):
        AP.fonte(cli, rel)


def test_bat_so_realoca_com_assinatura_e_origem_unica(tmp_path):
    d = tmp_path / '2. Diagnóstico'
    nome = '011 - Entrada.xlsx'
    real = d / 'ICMS E IPI' / nome
    h = gravar(real)
    gravar(d / 'BAK' / nome)
    gravar(d / 'consultas vazias' / nome, 'outra base')
    assert AP.consulta_bat(d, nome, h) == real
    assert contrato.origens_consulta(tmp_path, d.name + '/' + nome, sha256=h) == [real]
    assert AP.fonte(tmp_path, d.name + '/' + nome, sha256=h) == real
    assert ce.fonte_valida(dict(arquivo=d.name + '/' + nome, sha256=h, localizador='Base'), tmp_path, {})
    assert AP.consulta_bat(d, nome, None) is None
    assert AP.consulta_bat(d, nome, '0' * 64) is None
    with pytest.raises(ValueError, match='SHA-256'):
        AP.consulta_bat(d, real.relative_to(d), '0' * 64)
    with pytest.raises(ValueError, match='SHA-256'):
        contrato.origens_consulta(d, real.relative_to(d), sha256='0' * 64)
    gravar(d / 'IRPJ E CSLL' / nome)
    with pytest.raises(ValueError, match='ambígua'):
        AP.consulta_bat(d, nome, h)


def test_financeiro_exige_prova_do_pacote(tmp_path):
    import json
    d = tmp_path / '2. Diagnóstico'
    pac = AP.interna(d) / 'Execucoes PF/diagnosticos/versao'
    p = d / '098 - base.xlsx'
    h = gravar(p)
    gravar(d / '098 - outra.xlsx', 'revisada')
    ref = p.relative_to(tmp_path).as_posix()
    dados = dict(raiz_cliente=str(tmp_path), cliente='A', versao_analise=pac.name,
                 parametros_analise=dict(cliente='A', consultas_inventario={'098': dict(verificacao=dict(referencia=ref+'|Base'))},
                     resultados_checklist={'teste': dict(evidencias=[dict(arquivo=ref, sha256=h)])}))
    gravar(pac / 'achados.json', json.dumps(dados))
    assert AP.consulta_financeira(d, '098', pac, 'A') == p
    with pytest.raises(ValueError, match='Identidade'):
        AP.consulta_financeira(d, '098', pac, 'B')
    gravar(p, 'alterada')
    with pytest.raises(ValueError, match='SHA-256'):
        AP.consulta_financeira(d, '098', pac, 'A')


def test_carteira_nao_seleciona_copia_de_historico(tmp_path):
    d = tmp_path / '2. Diagnóstico'
    gravar(d / 'arquivo/antigo/carteira.json', '{}')
    assert carteira.localizar(tmp_path) is None
    h = gravar(d / 'carteira.json', '{"versao":1,"itens":[]}')
    gravar(d / AP.CONTROLE / 'decisoes_carteira.json', '{"historico":[1]}')
    AP.organizar(d)
    assert carteira.localizar(tmp_path) == AP.interna(d) / 'carteira.json'
    assert carteira.carregar(d / 'carteira.json')['versao'] == 1
    assert carteira.ler_decisoes(d / AP.CONTROLE / 'decisoes_carteira.json')['historico'] == [1]
    assert AP.fonte(tmp_path, d / 'carteira.json', sha256=h) == AP.carteira(d)
    gravar(d / 'carteira.json', '{}')
    with pytest.raises(ValueError):
        carteira.localizar(tmp_path)
