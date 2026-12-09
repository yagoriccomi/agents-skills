"""Regras Python do grupo 2 (29/11/2026): CIAP interrompido sem baixa, DIFAL de uso, consumo e ativo, crédito vedado ao
cerealista e receitas financeiras sem PIS/COFINS. Casos positivos, negativos e limítrofes numa base sintética (DuckDB)."""
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import duckdb

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
from rotinas import cerealista_credito_vedado as CER  # noqa: E402
from rotinas import ciap_interrompido as CIAP  # noqa: E402
from rotinas import difal_uso_ativo as DIF  # noqa: E402
from rotinas import receitas_financeiras as RF  # noqa: E402

A = 'efd.txt'


def nova(uf='RO', meses=()):
    con = duckdb.connect()
    con.execute('CREATE TABLE efd_icms_0000 (arquivo VARCHAR, competencia VARCHAR, UF VARCHAR, COD_MUN VARCHAR)')
    for m in meses:
        con.execute('INSERT INTO efd_icms_0000 VALUES (?, ?, ?, ?)', [A, m, uf, '1100205'])
    return con


def catalogar(con):
    con.execute('CREATE TABLE catalogo (view VARCHAR)')
    for (v,) in con.execute('SHOW TABLES').fetchall():
        if v != 'catalogo':
            con.execute('INSERT INTO catalogo VALUES (?)', [v])
    return con


class Base(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def rodar(self, mod, con, hoje=date(2026, 11, 29)):
        return mod.executar(self.d, {'base': self.d, 'con': catalogar(con), 'manifesto': {}, 'cliente': None, 'hoje': hoje})


def meses(ini, n):
    a, m = int(ini[:4]), int(ini[5:])
    out = []
    for _ in range(n):
        out.append(f'{a:04d}-{m:02d}')
        m += 1
        if m > 12:
            a, m = a + 1, 1
    return out


class TestCiap(Base):
    def _g(self, con, linhas):
        con.execute('CREATE TABLE efd_icms_g125 (arquivo VARCHAR, linha INTEGER, competencia VARCHAR, COD_IND_BEM VARCHAR, '
                    'TIPO_MOV VARCHAR, VL_IMOB_ICMS_OP VARCHAR, VL_IMOB_ICMS_ST VARCHAR, VL_IMOB_ICMS_FRT VARCHAR, '
                    'VL_IMOB_ICMS_DIF VARCHAR, NUM_PARC VARCHAR, VL_PARC_PASS VARCHAR)')
        con.execute('CREATE TABLE efd_icms_g110 (arquivo VARCHAR, competencia VARCHAR, VL_TRIB_EXP VARCHAR, VL_TOTAL VARCHAR)')
        for n, (m, bem, tipo, icms, parc) in enumerate(linhas, 1):
            con.execute('INSERT INTO efd_icms_g125 VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                        [A, n, m, bem, tipo, str(icms), '0', '0', '0', str(parc), '0'])
        for m in set(x[0] for x in linhas) | {x for (x,) in con.execute('SELECT competencia FROM efd_icms_0000').fetchall()}:
            con.execute('INSERT INTO efd_icms_g110 VALUES (?,?,?,?)', [A, m, '50', '100'])

    def test_parcelas_paradas_sem_baixa_e_bem_baixado(self):
        efd = meses('2024-01', 12)
        con = nova(meses=efd)
        reg = [('2024-01', 'B1', 'IM', 4800, 1), ('2024-02', 'B1', 'IM', 4800, 2),         # B1 para em 02/2024
               ('2024-01', 'B2', 'IM', 4800, 1), ('2024-02', 'B2', 'BA', 0, 0)]            # B2 baixado em 02/2024
        self._g(con, reg)
        p = self.rodar(CIAP, con)
        i = p['indicios'][0]
        self.assertEqual(i['id'], 'CIAP-INTERROMPIDO-SEM-BAIXA')
        # B1: 10 meses (03 a 12/2024) × 100 × 50% = 500; B2 não conta depois da baixa
        self.assertAlmostEqual(i['valor_referencia'], 500.0)
        self.assertEqual(i['categoria'], 'A')

    def test_prazo_pela_emissao_vai_para_classe_c(self):
        efd = meses('2021-06', 6)
        con = nova(meses=efd)
        self._g(con, [('2021-06', 'B1', 'IM', 4800, 1)])
        p = self.rodar(CIAP, con)
        ids = {i['id']: i for i in p['indicios']}
        self.assertNotIn('CIAP-INTERROMPIDO-SEM-BAIXA', ids)          # documento de 2021: mais de 5 anos em 11/2026
        self.assertEqual(ids['CIAP-INTERROMPIDO-PRAZO-CONTROVERTIDO']['categoria'], 'C')

    def test_sem_g125_e_inaplicavel(self):
        self.assertEqual(self.rodar(CIAP, nova(meses=['2024-01']))['estado'], 'inaplicavel')


class TestDifal(Base):
    def _entradas(self, con, itens, c197=()):
        con.execute('CREATE TABLE efd_icms_c100 (arquivo VARCHAR, linha INTEGER, COD_PART VARCHAR, NUM_DOC VARCHAR)')
        con.execute('CREATE TABLE efd_icms_c170 (arquivo VARCHAR, linha INTEGER, pai_linha INTEGER, competencia VARCHAR, '
                    'COD_ITEM VARCHAR, CFOP VARCHAR, CST_ICMS VARCHAR, VL_ITEM VARCHAR, VL_DESC VARCHAR)')
        con.execute('CREATE TABLE efd_icms_0150 (arquivo VARCHAR, COD_PART VARCHAR, NOME VARCHAR, COD_MUN VARCHAR)')
        con.execute('CREATE TABLE efd_icms_0200 (arquivo VARCHAR, campos VARCHAR[])')
        con.execute('CREATE TABLE efd_icms_c197 (arquivo VARCHAR, competencia VARCHAR, campos VARCHAR[])')
        con.execute("INSERT INTO efd_icms_0150 VALUES (?, 'SP1', 'FORNECEDOR SP', '3550308')", [A])
        for n, (m, item, ncm, cfop, valor) in enumerate(itens, 1):
            con.execute('INSERT INTO efd_icms_c100 VALUES (?, ?, ?, ?)', [A, 100 + n, 'SP1', str(n)])
            con.execute('INSERT INTO efd_icms_c170 VALUES (?,?,?,?,?,?,?,?,?)', [A, 200 + n, 100 + n, m, item, cfop, '090', str(valor), '0'])
            con.execute('INSERT INTO efd_icms_0200 VALUES (?, ?)', [A, [item, 'ITEM ' + item, '', '', 'UN', '07', ncm]])
        for m, cod, v in c197:
            con.execute('INSERT INTO efd_icms_c197 VALUES (?, ?, ?)', [A, m, [cod, 'Débito de Diferencial', '', '0', '0', str(v), '0']])

    def test_uso_consumo_sem_debito_e_maquina_em_c(self):
        con = nova(meses=['2024-05'])
        self._entradas(con, [('2024-05', 'U1', '39251000', '2556', 10000), ('2024-05', 'M1', '84339090', '2551', 100000)])
        p = self.rodar(DIF, con)
        ids = {i['id']: i for i in p['indicios']}
        # RO 19,5% desde 12/01/2024; SP -> RO: 7%; RO usa base dupla desde 04/2022 (Dec. 27.901/2023):
        # 10.000 × 0,93 / 0,805 × 0,195 − 700 = 1.552,80 (a base simples daria 1.250)
        self.assertAlmostEqual(ids['DIFAL-USO-ATIVO-NAO-DEBITADO']['valor_referencia'], 1552.8, places=1)
        self.assertEqual(ids['DIFAL-MAQUINAS-VEICULOS-A-VERIFICAR']['categoria'], 'C')

    def test_debito_lancado_no_mes_zera_o_indicio(self):
        con = nova(meses=['2024-05'])
        self._entradas(con, [('2024-05', 'U1', '39251000', '2556', 10000)], c197=[('2024-05', 'RO40000002', 1552.8)])
        self.assertEqual(self.rodar(DIF, con)['estado'], 'sem_ocorrencia')

    def test_debito_pela_base_simples_fica_curto_na_base_dupla(self):
        con = nova(meses=['2024-05'])
        self._entradas(con, [('2024-05', 'U1', '39251000', '2556', 10000)], c197=[('2024-05', 'RO40000002', 1250)])
        ids = {i['id']: i for i in self.rodar(DIF, con)['indicios']}
        self.assertAlmostEqual(ids['DIFAL-USO-ATIVO-NAO-DEBITADO']['valor_referencia'], 302.8, places=1)

    def test_uf_sem_aliquota_conferida_e_inaplicavel(self):
        self.assertEqual(self.rodar(DIF, nova(uf='AC', meses=['2024-05']))['estado'], 'inaplicavel')


class TestCerealista(Base):
    def _base(self, con, saidas, entradas):
        con.execute('CREATE TABLE efd_contrib_c100 (arquivo VARCHAR, linha INTEGER, IND_OPER VARCHAR, COD_PART VARCHAR, '
                    'NUM_DOC VARCHAR, CHV_NFE VARCHAR, DT_DOC VARCHAR, COD_SIT VARCHAR)')
        con.execute('CREATE TABLE efd_contrib_c170 (arquivo VARCHAR, linha INTEGER, pai_linha INTEGER, competencia VARCHAR, '
                    'COD_ITEM VARCHAR, DESCR_COMPL VARCHAR, CFOP VARCHAR, CST_ICMS VARCHAR, CST_PIS VARCHAR, VL_ITEM VARCHAR, '
                    'VL_DESC VARCHAR, VL_BC_PIS VARCHAR, ALIQ_PIS VARCHAR, VL_PIS VARCHAR, ALIQ_COFINS VARCHAR, VL_COFINS VARCHAR, '
                    'VL_ICMS VARCHAR, ALIQ_ICMS VARCHAR, QTD VARCHAR, UNID VARCHAR)')
        con.execute('CREATE TABLE efd_contrib_0200 (arquivo VARCHAR, campos VARCHAR[])')
        itens = set()
        for n, (ind, item, ncm, descr, cst, pis, cof) in enumerate(saidas + entradas, 1):
            con.execute('INSERT INTO efd_contrib_c100 VALUES (?,?,?,?,?,?,?,?)', [A, 100 + n, ind, 'P', str(n), '', '', '00'])
            con.execute('INSERT INTO efd_contrib_c170 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        [A, 200 + n, 100 + n, '2024-05', item, '', '5102' if ind == '1' else '1102', '40', cst, '1000', '0',
                         '0', '0', str(pis), '0', str(cof), '0', '0', '1', 'KG'])
            if item not in itens:
                con.execute('INSERT INTO efd_contrib_0200 VALUES (?, ?)', [A, [item, descr, '', '', 'KG', '00', ncm]])
                itens.add(item)

    def test_credito_na_revenda_e_na_sacaria_do_milho_suspenso(self):
        con = nova()
        self._base(con, [('1', 'MI', '10059010', 'MILHO EM GRAOS', '09', 0, 0)],
                   [('0', 'MI2', '10059010', 'MILHO EM GRAOS', '50', 16.5, 76), ('0', 'SC', '63053390', 'SACARIA MILHO 60KG', '50', 1, 4),
                    ('0', 'OL', '27101259', 'OLEO DIESEL', '50', 10, 40)])
        ids = {i['id']: i for i in self.rodar(CER, con)['indicios']}
        self.assertAlmostEqual(ids['CEREALISTA-CREDITO-MERCADORIA-SUSPENSA']['valor_referencia'], 92.5)
        self.assertAlmostEqual(ids['CEREALISTA-CREDITO-EMBALAGEM-DO-PRODUTO-SUSPENSO']['valor_referencia'], 5.0)
        self.assertEqual(len(ids), 2)                                  # diesel comum fica com o rateio

    def test_sem_venda_suspensa_e_inaplicavel(self):
        con = nova()
        self._base(con, [('1', 'MI', '10059010', 'MILHO', '01', 0, 0)], [('0', 'SC', '63053390', 'SACARIA MILHO', '50', 1, 4)])
        self.assertEqual(self.rodar(CER, con)['estado'], 'inaplicavel')


class TestReceitasFinanceiras(Base):
    def _base(self, con, regime, receitas, ofertada=0.0):
        con.execute('CREATE TABLE efd_contrib_0110 (arquivo VARCHAR, competencia VARCHAR, COD_INC_TRIB VARCHAR)')
        con.execute('CREATE TABLE ecd_i050 (arquivo VARCHAR, COD_NAT VARCHAR, IND_CTA VARCHAR, COD_CTA VARCHAR, CTA VARCHAR)')
        con.execute('CREATE TABLE ecd_i150 (arquivo VARCHAR, linha INTEGER, DT_INI VARCHAR, DT_FIN VARCHAR)')
        con.execute('CREATE TABLE ecd_i155 (arquivo VARCHAR, linha INTEGER, pai_linha INTEGER, COD_CTA VARCHAR, VL_DEB VARCHAR, VL_CRED VARCHAR)')
        con.execute('CREATE TABLE efd_contrib_m210 (arquivo VARCHAR, competencia VARCHAR, ALIQ_PIS VARCHAR, VL_BC_CONT VARCHAR)')
        con.execute("INSERT INTO ecd_i050 VALUES (?, '04', 'A', '3.1', 'JUROS RECEBIDOS')", [A])
        con.execute("INSERT INTO ecd_i050 VALUES (?, '04', 'A', '3.2', 'VARIACAO CAMBIAL ATIVA')", [A])
        for n, (m, v) in enumerate(receitas, 1):
            con.execute('INSERT INTO efd_contrib_0110 VALUES (?, ?, ?)', [A, m, regime])
            con.execute('INSERT INTO ecd_i150 VALUES (?, ?, ?, ?)', [A, n, m + '-01', m + '-28'])
            con.execute("INSERT INTO ecd_i155 VALUES (?, ?, ?, '3.1', '0', ?)", [A, 100 + n, n, str(v)])
            con.execute("INSERT INTO ecd_i155 VALUES (?, ?, ?, '3.2', '0', '999')", [A, 200 + n, n])
        if ofertada:
            con.execute("INSERT INTO efd_contrib_m210 VALUES (?, ?, '0,65', ?)", [A, receitas[0][0], str(ofertada)])

    def test_juros_nao_oferecidos_e_cambial_fora(self):
        con = nova()
        self._base(con, '1', [('2024-05', 1000), ('2024-06', 1000)])
        i = self.rodar(RF, con)['indicios'][0]
        self.assertAlmostEqual(i['valor_referencia'], 93.0)            # 2.000 × 4,65%; variação cambial fora

    def test_oferecido_e_cumulativo(self):
        con = nova()
        self._base(con, '1', [('2024-05', 1000)], ofertada=1000)
        self.assertEqual(self.rodar(RF, con)['estado'], 'sem_ocorrencia')
        con2 = nova()
        self._base(con2, '2', [('2024-05', 1000)])
        self.assertEqual(self.rodar(RF, con2)['estado'], 'inaplicavel')


if __name__ == '__main__':
    unittest.main()
