"""Regressões de seleção, apresentação e linguagem comercial do e-mail oficial."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import gerar_entrega as G
import qualidade_comercial as Q


def carteira_teste():
    perfil = dict(nome='Empresa Teste & Filhos', projeto='987', ano='2025', cnpj='00000000000000',
                  assinatura='Evox', periodo='Mar/2025 a Set/2025 (7 meses de EFD-Contribuições)')
    pontos, itens = [], []
    for codigo, tipo, tributo, valor, abate, soma, jur in (
        ('a', 'Oportunidade', 'IPI', 1300, 50, True, 'Pacificado'),
        ('b', 'Oportunidade', 'IPI', 400, 0, True, 'Não Pacificado'),
        ('c', 'Risco', 'ICMS', 501, 1, True, 'Pacificado'),
        ('d', 'Risco', 'ICMS', 80000, 0, False, 'Pacificado')):
        pontos.append(dict(id=codigo, type=tipo, tax=tributo, v=valor, abatimento=abate, totalizar=soma, jur=jur,
                           origens={codigo: []}, title='Descrição '+codigo, condicao='Estimativa',
                           desc='Trecho apenas para o destaque '+codigo, condicionado=True))
        itens.append(dict(id=codigo, ativo=True, canais={'detalhar_email': False}))
    return perfil, pontos, {'itens': itens}, {}, {}, ()


def test_email_evox_matriz_selecao_e_integridade(tmp_path):
    dados = carteira_teste()
    html = G.email_executivo(*dados, html=True)
    md = G.email_executivo(*dados)
    assert 'Empresa Teste &amp; Filhos' in html and 'Projeto 987-2025' in html and 'Prezados,' in html
    assert 'março de 2025 a setembro de 2025 (7 meses analisados)' in html
    assert html.count('<h2 ') == 4 and 'max-width:760px' in html and '<!--[if mso]>' in html
    assert 'Calibri,Arial,Helvetica,sans-serif' in html and 'EVOX | Consultoria Tributária' in html
    assert all(s in html for s in ('honorários próprios', 'deseja implementar?', 'reunião com a direção e a contabilidade'))
    assert 'Descrição a' not in html and 'Documentos pendentes' not in html
    assert '80.000,00' not in html and '<script' not in html and 'src=' not in html
    for nome, grupo in Q.totalizar(dados[1]):
        assert Q.br(sum(Q.liquido(p) for p in grupo)) in html, nome
    assert 'R$ 1.650,00' in html and 'R$ 500,00' in html
    arq, pagina = tmp_path/'email.md', tmp_path/'email.html'
    arq.write_text(md, encoding='utf-8')
    pagina.write_text(html, encoding='utf-8')
    Q.conferir_html(arq, pagina)


def test_detalhe_do_email_somente_por_selecao_e_previa():
    dados = carteira_teste()
    dados[0]['destinatario'] = 'Contato <teste>'
    dados[1][1]['pendente_aceite'] = True
    dados[2]['itens'][1]['canais']['detalhar_email'] = True
    html = G.email_executivo(*dados, html=True)
    assert 'Contato &lt;teste&gt;' in html and 'Prévia para revisão comercial' in html
    assert 'Trecho apenas para o destaque b' in html and 'Trecho apenas para o destaque a' not in html
