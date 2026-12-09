"""Ticket 08 (padrão WGM): monta no Excel dois achados sem dinâmica, um com competência mensal (quadro mensal) e outro
sem (coluna única "Período"). Passa só com N de N; a soma do quadro, calculada pelo Excel, bate com o valor do achado.

Opt-in: WGM_EXCEL=1 (precisa do Excel). WGM_PYTHON: Python com openpyxl/pandas/pywin32 visíveis sob `-I`.
"""
import os
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import conferir_padrao_wgm as CP  # noqa: E402
import shutil
from test_v2322_padrao_wgm_excel import _montar, _padrao_wgm  # noqa: E402

@unittest.skipUnless(os.environ.get('WGM_EXCEL') == '1', 'opt-in: WGM_EXCEL=1 (Excel instalado)')
class TestPadraoWgmMensalNoExcel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import openpyxl
        cls.xlsx = _montar('-SemDinamica')
        cls.wb = openpyxl.load_workbook(cls.xlsx, data_only=True)   # valores calculados e salvos pelo Excel
        cls.texto = _montar('-SemDinamica', '-CompetenciaTexto')     # competência gravada como texto: '01/2025, '2025-02
        cls.wbt = openpyxl.load_workbook(cls.texto, data_only=True)

    @classmethod
    def tearDownClass(cls):
        cls.wb.close()
        cls.wbt.close()
        for x in (cls.xlsx, cls.texto):
            shutil.rmtree(x.parent, ignore_errors=True)

    def test_n_de_n(self):
        res = CP.conferir(str(self.xlsx))
        self.assertEqual(sorted(n for n, _ in res), ['01. Mensal', '02. Periodo'])
        self.assertEqual([(n, m) for n, m in res if m], [])
        self.assertTrue(_padrao_wgm(self.xlsx).startswith('PADRÃO WGM:'))

    def _quadro(self, aba, wb=None):
        ws = (wb or self.wb)[aba]
        for c in range(1, ws.max_column + 1):
            if ws.cell(3, c).value == 'Valor do achado':
                return ws, c
        self.fail(f'{aba}: sem "Valor do achado"')

    def test_quadro_mensal_soma_o_achado(self):
        ws, c = self._quadro('01. Mensal')
        self.assertEqual(ws.cell(6, c).value, 'Competência')
        meses = [ws.cell(7, k).value for k in range(c + 1, ws.max_column + 1) if ws.cell(7, k).value is not None]
        self.assertEqual(len(meses), 2)
        self.assertAlmostEqual(sum(meses), ws.cell(3, c + 1).value, delta=0.01)
        self.assertAlmostEqual(ws.cell(3, c + 1).value, 20.0, delta=0.01)     # (100+300) x 5%

    def test_competencia_em_texto_soma_o_achado(self):
        ws, c = self._quadro('01. Mensal', self.wbt)
        self.assertEqual(ws.cell(6, c).value, 'Competência')
        meses = [ws.cell(7, k).value for k in range(c + 1, ws.max_column + 1) if ws.cell(7, k).value is not None]
        self.assertEqual(len(meses), 2)
        self.assertAlmostEqual(sum(meses), 20.0, delta=0.01)
        self.assertAlmostEqual(ws.cell(3, c + 1).value, 20.0, delta=0.01)

    def test_coluna_unica_periodo_soma_o_achado(self):
        ws, c = self._quadro('02. Periodo')
        self.assertEqual(ws.cell(6, c).value, 'Período')
        self.assertAlmostEqual(ws.cell(7, c + 1).value, ws.cell(3, c + 1).value, delta=0.01)
        self.assertAlmostEqual(ws.cell(3, c + 1).value, 35.0, delta=0.01)     # 700 x 5%

if __name__ == '__main__':
    unittest.main()
