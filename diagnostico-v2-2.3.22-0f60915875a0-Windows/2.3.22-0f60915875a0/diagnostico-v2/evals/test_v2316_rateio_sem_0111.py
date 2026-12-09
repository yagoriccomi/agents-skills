"""Conferência independente da execução integrada (caso de referência): sem 0111 (ou zerado), todo o crédito em CST 50 com
receita não tributada e de exportação relevante; a rotina só olhava as competências com 0111 e omitia a parcela que
seria ressarcível. Indício RT-SEM-0111."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
from rotinas import rateio_0111 as R  # noqa: E402


def base(com_0111):
    import duckdb
    con = duckdb.connect()
    con.execute("CREATE TABLE efd_contrib_0000 (arquivo VARCHAR, linha INT, competencia VARCHAR)")
    con.execute("INSERT INTO efd_contrib_0000 VALUES ('e.txt', 1, '2025-03')")
    con.execute("CREATE TABLE efd_contrib_c100 (arquivo VARCHAR, linha INT, competencia VARCHAR, IND_OPER VARCHAR, COD_SIT VARCHAR)")
    con.execute("CREATE TABLE efd_contrib_c170 (arquivo VARCHAR, linha INT, pai_linha INT, competencia VARCHAR, CST_PIS VARCHAR, "
                "CFOP VARCHAR, VL_ITEM DOUBLE, VL_DESC DOUBLE)")
    con.execute("INSERT INTO efd_contrib_c100 VALUES ('e.txt', 10, '2025-03', '1', '00'), ('e.txt', 20, '2025-03', '1', '00')")
    con.execute("INSERT INTO efd_contrib_c170 VALUES ('e.txt', 11, 10, '2025-03', '01', '5101', 300000, 0), "
                "('e.txt', 21, 20, '2025-03', '08', '7101', 700000, 0)")
    for t, cst in (('m105', 'PIS'), ('m505', 'COFINS')):
        con.execute(f"CREATE TABLE efd_contrib_{t} (arquivo VARCHAR, competencia VARCHAR, CST_{cst} VARCHAR, VL_BC_{cst}_TOT DOUBLE)")
        con.execute(f"INSERT INTO efd_contrib_{t} VALUES ('e.txt', '2025-03', '50', 400000)")
    views = ['efd_contrib_0000', 'efd_contrib_c100', 'efd_contrib_c170', 'efd_contrib_m105', 'efd_contrib_m505']
    if com_0111:
        con.execute("CREATE TABLE efd_contrib_0111 (arquivo VARCHAR, linha INT, competencia VARCHAR, REC_BRU_NCUM_TRIB_MI DOUBLE, "
                    "REC_BRU_NCUM_NT_MI DOUBLE, REC_BRU_NCUM_EXP DOUBLE, REC_BRU_CUM DOUBLE, REC_BRU_TOTAL DOUBLE)")
        con.execute("INSERT INTO efd_contrib_0111 VALUES ('e.txt', 5, '2025-03', 300000, 0, 700000, 0, 1000000)")
        views.append('efd_contrib_0111')
    con.execute("CREATE TABLE catalogo (view VARCHAR)")
    for v in views:
        con.execute(f"INSERT INTO catalogo VALUES ('{v}')")
    return con


class TestRateioSem0111(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def indicios(self, com_0111):
        ctx = {'base': self.tmp, 'con': base(com_0111), 'manifesto': {'fontes': {}}, 'cliente': None}
        return {i['id']: i for i in R.executar(self.tmp, ctx)['indicios']}

    def test_sem_0111_com_receita_fora_da_tributada(self):
        ind = self.indicios(False)
        self.assertIn('RT-SEM-0111', ind)
        # 70% da receita fora da tributada × 400 mil de base × 9,25%
        self.assertAlmostEqual(ind['RT-SEM-0111']['valor_referencia'], round(400000 * 0.0925 * 0.7, 2), places=2)

    def test_com_0111_coerente_nao_acusa(self):
        self.assertNotIn('RT-SEM-0111', self.indicios(True))


if __name__ == '__main__':
    unittest.main()
