"""Regras Python das saídas (29/11/2026): isenção de ICMS fora das condições, suspensão de PIS/COFINS fora das condições,
crédito por ajuste sem estorno e crédito presumido sobre produto excluído. Testes positivos e negativos numa base SPED
sintética (DuckDB em memória, mesmas views da base real)."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import duckdb

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
from rotinas import beneficio_icms_saida as B  # noqa: E402
from rotinas import credito_ajuste_saidas_isentas as R  # noqa: E402
from rotinas import suspensao_pis_cofins as P  # noqa: E402
import controles_deterministicos as CD  # noqa: E402

ARQ = 'efd.txt'


def base(itens, uf='RO', regime='1', e111=(), c190=()):
    """itens: (num_doc, cod_part, cod_item, ncm, descr, cfop, cst_icms, cst_pis, valor, comp)."""
    con = duckdb.connect()
    con.execute('CREATE TABLE efd_icms_0000 (UF VARCHAR, COD_MUN VARCHAR)')
    con.execute('INSERT INTO efd_icms_0000 VALUES (?, ?)', [uf, '1100205'])
    con.execute('CREATE TABLE efd_contrib_0110 (arquivo VARCHAR DEFAULT \'efd.txt\', competencia VARCHAR, COD_INC_TRIB VARCHAR)')
    con.execute('CREATE TABLE efd_contrib_c100 (arquivo VARCHAR, linha INTEGER, IND_OPER VARCHAR, COD_PART VARCHAR, '
                'NUM_DOC VARCHAR, CHV_NFE VARCHAR, DT_DOC VARCHAR, COD_SIT VARCHAR)')
    con.execute('CREATE TABLE efd_contrib_c170 (arquivo VARCHAR, linha INTEGER, pai_linha INTEGER, competencia VARCHAR, '
                'COD_ITEM VARCHAR, DESCR_COMPL VARCHAR, CFOP VARCHAR, CST_ICMS VARCHAR, CST_PIS VARCHAR, VL_ITEM VARCHAR, '
                'VL_DESC VARCHAR, VL_BC_PIS VARCHAR, ALIQ_PIS VARCHAR, VL_PIS VARCHAR, ALIQ_COFINS VARCHAR, VL_COFINS VARCHAR, '
                'VL_ICMS VARCHAR, ALIQ_ICMS VARCHAR, QTD VARCHAR, UNID VARCHAR, VL_BC_ICMS VARCHAR)')
    con.execute('CREATE TABLE efd_contrib_0150 (arquivo VARCHAR, COD_PART VARCHAR, NOME VARCHAR, CNPJ VARCHAR, CPF VARCHAR, '
                'IE VARCHAR, COD_MUN VARCHAR)')
    con.execute('CREATE TABLE efd_contrib_0200 (arquivo VARCHAR, campos VARCHAR[])')
    con.execute('CREATE TABLE efd_icms_c190 (arquivo VARCHAR DEFAULT \'efd.txt\', competencia VARCHAR, CST_ICMS VARCHAR, CFOP VARCHAR, ALIQ_ICMS VARCHAR, '
                'VL_BC_ICMS VARCHAR, VL_OPR VARCHAR)')
    con.execute('CREATE TABLE efd_icms_e111 (arquivo VARCHAR, linha INTEGER, competencia VARCHAR, COD_AJ_APUR VARCHAR, '
                'VL_AJ_APUR VARCHAR, DESCR_COMPL_AJ VARCHAR)')
    con.execute('CREATE TABLE efd_icms_e110 (arquivo VARCHAR DEFAULT \'efd.txt\', competencia VARCHAR, VL_ESTORNOS_CRED VARCHAR)')
    part = {'PF_IE': ('JOAO PRODUTOR', '', '12345678901', '123', '1100205'),
            'PF': ('MARIA', '', '98765432100', '', '1100205'),
            'PJ_LOJA': ('CLIENTE_916 VAREJO', '11222333000144', '', '99', '1100205'),
            'PJ_RACAO': ('CLIENTE_915 RACOES', '55666777000188', '', '98', '1100205')}
    for k, (n, cnpj, cpf, ie, mun) in part.items():
        con.execute('INSERT INTO efd_contrib_0150 VALUES (?,?,?,?,?,?,?)', [ARQ, k, n, cnpj, cpf, ie, mun])
    vistos, comps = set(), set()
    for n, (doc, cp, item, ncm, descr, cfop, cst_i, cst_p, valor, comp) in enumerate(itens, 1):
        con.execute('INSERT INTO efd_contrib_c100 VALUES (?,?,?,?,?,?,?,?)', [ARQ, 1000 + n, '1', cp, doc, f'CH{doc}', '', '00'])
        con.execute('INSERT INTO efd_contrib_c170 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    [ARQ, 2000 + n, 1000 + n, comp, item, '', cfop, '0' + cst_i, cst_p, str(valor), '0', '0', '0', '0', '0',
                     '0', '0', '0', '1', 'KG', '0'])
        if item not in vistos:
            con.execute('INSERT INTO efd_contrib_0200 VALUES (?, ?)', [ARQ, [item, descr, '', '', 'KG', '00', ncm]])
            vistos.add(item)
        comps.add(comp)
    for comp in comps:
        con.execute('INSERT INTO efd_contrib_0110 (competencia, COD_INC_TRIB) VALUES (?, ?)', [comp, regime])
    for r in c190:
        con.execute('INSERT INTO efd_icms_c190 (competencia, CST_ICMS, CFOP, ALIQ_ICMS, VL_BC_ICMS, VL_OPR) VALUES (?,?,?,?,?,?)', list(map(str, r)))
    for n, (comp, cod, v) in enumerate(e111, 1):
        con.execute('INSERT INTO efd_icms_e111 VALUES (?,?,?,?,?,?)', [ARQ, 3000 + n, comp, cod, str(v), ''])
    nomes = [r[0] for r in con.execute('SHOW TABLES').fetchall()]
    con.execute('CREATE TABLE catalogo (view VARCHAR)')
    for v in nomes:
        con.execute('INSERT INTO catalogo VALUES (?)', [v])
    return con


class Base(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def rodar(self, mod, con):
        ctx = {'base': self.d, 'con': con, 'manifesto': {}, 'cliente': None}
        return mod.executar(self.d, ctx)


C190_RO = [('2024-05', '000', '5102', '19.5', '1000', '1000')]


class TestBeneficioIcms(Base):
    def test_sal_comum_e_milho_a_loja_reprovam_e_admitidos_passam(self):
        con = base([('1', 'PJ_LOJA', 'SAL', '25010090', 'SAL BRANCO MOIDO', '5102', '40', '01', 1000, '2024-05'),
                    ('2', 'PJ_LOJA', 'SAL2', '25010090', 'SAL BRANCO MOIDO', '5102', '00', '01', 500, '2024-05'),
                    ('3', 'PJ_LOJA', 'MIN', '25010090', 'SAL MINERALIZADO BOI', '5102', '40', '01', 800, '2024-05'),
                    ('4', 'PJ_LOJA', 'MI', '10059010', 'MILHO EM GRAOS', '5102', '40', '09', 2000, '2024-05'),
                    ('5', 'PJ_RACAO', 'MI', '10059010', 'MILHO EM GRAOS', '5102', '40', '09', 9000, '2024-05'),
                    ('6', 'PF_IE', 'MI', '10059010', 'MILHO EM GRAOS', '5102', '40', '09', 7000, '2024-05'),
                    ('7', 'PF', 'MI', '10059010', 'MILHO EM GRAOS', '5102', '40', '09', 3000, '2024-05')], c190=C190_RO)
        p = self.rodar(B, con)
        ids = {i['id']: i for i in p['indicios']}
        self.assertAlmostEqual(ids['ICMS-ISENCAO-FORA-DO-ROL-SAL']['valor_referencia'], 195.0)   # só o sal comum isento
        self.assertEqual(ids['ICMS-ISENCAO-FORA-DO-ROL-SAL']['categoria'], 'A')                  # também vendido tributado
        self.assertAlmostEqual(ids['ICMS-ISENCAO-DESTINATARIO-PJ-MILHO']['valor_referencia'], 390.0)
        self.assertAlmostEqual(ids['ICMS-ISENCAO-DESTINATARIO-PF-SEM-IE-MILHO']['valor_referencia'], 585.0)
        self.assertEqual(ids['ICMS-ISENCAO-DESTINATARIO-PF-SEM-IE-MILHO']['categoria'], 'D')
        self.assertNotIn('ICMS-ISENCAO-DESTINATARIO-PJ-A-QUALIFICAR-MILHO', ids)   # indústria de ração e produtor admitidos

    def test_uf_sem_norma_conferida_e_inaplicavel(self):
        p = self.rodar(B, base([('1', 'PJ_LOJA', 'SAL', '25010090', 'SAL', '5102', '40', '01', 1000, '2024-05')], uf='SP'))
        self.assertEqual(p['estado'], 'inaplicavel')
        self.assertEqual(p['indicios'], [])


class TestSuspensao(Base):
    def test_classes_por_condicao_legal(self):
        con = base([('1', 'PF', 'MI', '10059010', 'MILHO', '5102', '40', '09', 1000, '2024-05'),       # art. 54: PF a comprovar
                    ('2', 'PJ_LOJA', 'MI', '10059010', 'MILHO', '5102', '40', '09', 1000, '2024-05'),  # PJ a comprovar
                    ('3', 'PF', 'LT', '04012010', 'LEITE IN NATURA', '5102', '40', '09', 1000, '2024-05'),  # leite a PF: sem amparo
                    ('4', 'PJ_LOJA', 'FS', '23040010', 'FARELO DE SOJA', '5102', '40', '09', 5000, '2024-05'),  # objetiva
                    ('5', 'PJ_LOJA', 'PC', '39174000', 'PECA', '6124', '00', '09', 2000, '2024-05'),   # encomenda sem base
                    ('6', 'PJ_LOJA', 'MI', '10059010', 'MILHO', '5117', '40', '09', 9000, '2024-05')])  # remessa: fora
        p = self.rodar(P, con)
        ids = {i['id']: i for i in p['indicios']}
        self.assertEqual(ids['SUSPENSAO-PESSOA-FISICA-A-COMPROVAR']['categoria'], 'D')
        self.assertAlmostEqual(ids['SUSPENSAO-PESSOA-FISICA-A-COMPROVAR']['valor_referencia'], 92.5)
        self.assertAlmostEqual(ids['SUSPENSAO-ADQUIRENTE-PJ-A-COMPROVAR']['valor_referencia'], 92.5)
        self.assertEqual(ids['SUSPENSAO-A-PESSOA-FISICA-SEM-AMPARO']['categoria'], 'A')
        self.assertAlmostEqual(ids['SUSPENSAO-SEM-BASE-INDUSTRIALIZACAO-POR-ENCOMENDA']['valor_referencia'], 185.0)
        self.assertFalse(any('FARELO' in i or 'SOJA' in i for i in ids))     # suspensão objetiva não gera indício

    def test_regime_cumulativo_usa_365(self):
        p = self.rodar(P, base([('1', 'PF', 'LT', '04012010', 'LEITE', '5102', '40', '09', 1000, '2024-05')], regime='2'))
        self.assertAlmostEqual(p['indicios'][0]['valor_referencia'], 36.5)


class TestCreditoAjuste(Base):
    def test_ro020003_sem_estorno_na_proporcao_das_isentas(self):
        con = base([], c190=[('2024-05', '040', '5102', '0', '0', '900'), ('2024-05', '000', '5102', '19.5', '100', '100')],
                   e111=[('2024-05', 'RO020003', 1000.0)])
        p = self.rodar(R, con)
        self.assertEqual(p['estado'], 'com_indicio')
        self.assertAlmostEqual(p['indicios'][0]['valor_referencia'], 900.0)

    def test_estornado_pelo_codigo_nao_gera_indicio(self):
        con = base([], c190=[('2024-05', '040', '5102', '0', '0', '900'), ('2024-05', '000', '5102', '19.5', '100', '100')],
                   e111=[('2024-05', 'RO020003', 1000.0), ('2024-05', 'RO010019', 900.0)])
        self.assertEqual(self.rodar(R, con)['estado'], 'sem_ocorrencia')


class TestPresumidoExcluido(unittest.TestCase):
    def test_racao_2309_reprova_e_insumo_de_farinha_passa(self):
        racao = {'id': 'O12_PRESUMIDO', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 83201.21,
                 'apresentacao': {'titulo': 'Crédito presumido agroindustrial sobre o milho usado na ração',
                                  'premissa': 'Lei 10.925/2004, art. 8º, 35% sobre o milho de PF consumido na ração 2309'}}
        self.assertTrue(any('PRESUMIDO_PRODUTO_EXCLUIDO' in e for e in CD.controle_presumido_excluido([racao])))
        fuba = {'id': 'O_FUBA', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 1000.0,
                'apresentacao': {'titulo': 'Crédito presumido agroindustrial', 'premissa':
                                 'Lei 10.925, art. 8º, sobre milho de PF usado na farinha de milho (fubá) 1102.20'}}
        self.assertEqual(CD.controle_presumido_excluido([fuba]), [])
        racao['apresentacao']['excecao_presumido'] = ('Regime da Lei 12.350/2010, art. 55: crédito presumido de 30% do '
                                                      'produtor de carnes de aves destinadas à exportação')
        self.assertEqual(CD.controle_presumido_excluido([racao]), [])

    def test_racao_registrada_como_impedida_passa(self):
        """O controle manda registrar como impedida; registrada assim, não reprova mais (CLIENTE_906 449, O26A)."""
        racao = {'id': 'O26A', 'tipo': 'Oportunidade', 'status': 'pendente',
                 'apresentacao': {'titulo': 'Crédito presumido agroindustrial sobre o milho usado na ração',
                                  'premissa': 'Lei 10.925/2004, art. 8º, 35% sobre o milho de PF consumido na ração 2309',
                                  'impedimento': {'precedente_ou_norma': 'Lei 12.350/2010, art. 57'}}}
        self.assertEqual(CD.controle_presumido_excluido([racao]), [])


if __name__ == '__main__':
    unittest.main()
