"""P1-16 (2.3.16, CLIENTE_910 119): a conferência das células digitadas chamava ws.max_row a cada linha; no openpyxl, max_row
percorre todas as células, e a memória de 192 mil linhas (T18_SUBVENCAO) passou de 1 h presa nesse laço. O avaliador
consulta max_row e max_column um número fixo de vezes, qualquer que seja o tamanho da memória."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import memoria as MEM  # noqa: E402


def pasta(arq, n):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Memoria'
    ws['A8'], ws['B8'], ws['C8'] = 'Linha', 'Valor', 'Total da linha (fórmula)'
    for i in range(n):
        r = 9 + i
        ws.cell(r, 1, i + 1)
        ws.cell(r, 2, 10.0)
        ws.cell(r, 3, f'=B{r}*2')
    ws['C6'] = f'=ROUND(SUM(C9:C{8 + n}),2)'
    wb.save(arq)


class TestMemoriaGrande(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def chamadas(self, n):
        from openpyxl.worksheet.worksheet import Worksheet
        arq = self.d / f'm{n}.xlsx'
        pasta(arq, n)
        cont = {'linha': 0, 'col': 0}
        real_l, real_c = Worksheet.max_row.fget, Worksheet.max_column.fget

        def ml(ws):
            cont['linha'] += 1
            return real_l(ws)

        def mc(ws):
            cont['col'] += 1
            return real_c(ws)
        with mock.patch.object(Worksheet, 'max_row', property(ml)), mock.patch.object(Worksheet, 'max_column', property(mc)):
            a = MEM.avaliar_pasta(arq)
        self.assertEqual(a['valor'], round(20.0 * n, 2))
        self.assertEqual(a['celulas_digitadas'], 0)
        return cont

    def test_consultas_ao_tamanho_da_aba_nao_crescem_com_as_linhas(self):
        pequena, grande = self.chamadas(50), self.chamadas(2000)
        self.assertEqual(pequena, grande)
        self.assertLessEqual(grande['linha'] + grande['col'], 6)


if __name__ == '__main__':
    unittest.main()
