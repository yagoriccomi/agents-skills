"""caso de referência (T17_SN_CSLL25): o valor do achado é o líquido da memória (base menos o já aproveitado); a evidência
documental automática somava só a base e a montagem recusava (3.109.615,12 contra 46.067,56)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import montagem_spec as MS  # noqa: E402


class TestEvidenciaComAproveitamento(unittest.TestCase):
    def setUp(self):
        import openpyxl
        self.d = Path(tempfile.mkdtemp())
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Base'
        ws.append(['ano', 'vl_sn'])
        ws.append([2025, 3109615.12])
        wb.save(self.d / 'b.xlsx')

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_aproveitamento_sai_do_valor_da_evidencia(self):
        a = {'id': 'T17', 'calculo': {'valor_coluna': 'vl_sn'}, 'memoria': {'aproveitamento': [{'valor': 3063547.56}]}}
        ev = MS.evidencia_da_base(a, self.d / 'b.xlsx')
        self.assertEqual(ev['formulas']['E3'], '=ROUND((SUM(B4:B4))-E4,2)')
        self.assertEqual(ev['formulas']['E4'], '=3063547.56')
        self.assertIn('memória de cálculo', ev['formulas']['D4'])

    def test_sem_aproveitamento_igual(self):
        ev = MS.evidencia_da_base({'id': 'X', 'calculo': {'valor_coluna': 'vl_sn'}}, self.d / 'b.xlsx')
        self.assertEqual((ev['formulas']['D3'], ev['formulas']['E3']), ('Valor do achado', '=ROUND(SUM(B4:B4),2)'))

    def test_quadro_mensal_padrao_wgm(self):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Base'
        for r in (['periodo', 'vl'], ['01/2025', 10], ['02/2025', 5], ['01/2025', 1]):
            ws.append(r)
        wb.save(self.d / 'm.xlsx')
        f = MS.evidencia_da_base({'id': 'M', 'calculo': {'valor_coluna': 'vl'}}, self.d / 'm.xlsx')['formulas']
        self.assertEqual((f['D6'], f['E6'], f['F6']), ('Competência', '=DATE(2025,1,1)', '=DATE(2025,2,1)'))
        self.assertIn('SUMPRODUCT', f['E7'])
        self.assertIn('A4:A6', f['E7'])
        self.assertNotIn('G6', f)


    def test_sem_competencia_coluna_unica_periodo(self):
        a = {'id': 'S', 'calculo': {'valor_coluna': 'vl_sn'}, 'apresentacao': {'periodo': '2021 a 2025'}}
        f = MS.evidencia_da_base(a, self.d / 'b.xlsx')['formulas']
        self.assertEqual((f['D6'], f['E6'], f['D7'], f['E7']),
                         ('Período', '2021 a 2025', 'Valor no período', '=ROUND(SUM(B4:B4),2)'))
        self.assertNotIn('F6', f)

    def test_conferidor_aceita_coluna_unica(self):
        import openpyxl
        import conferir_padrao_wgm as C
        wb = openpyxl.Workbook()
        g = wb.active
        g.title = 'Oportunidades e Riscos'
        g['A1'] = "='01. Tema'!E3"
        ws = wb.create_sheet('01. Tema')
        ws['D6'], ws['E6'], ws['E3'] = 'Período', '2021 a 2025', '=1'
        ws['D7'], ws['E7'] = 'Valor no período', '=1'
        wb.save(self.d / 'c.xlsx')
        self.assertEqual(C.conferir(self.d / 'c.xlsx'), [('01. Tema', [])])

if __name__ == '__main__':
    unittest.main()
