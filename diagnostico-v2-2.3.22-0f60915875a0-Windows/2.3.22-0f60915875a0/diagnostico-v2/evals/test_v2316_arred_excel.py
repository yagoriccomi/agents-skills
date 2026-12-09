"""P1-26 (2.3.16, caso de referência 2.3.15, 29/11 01:23): o 98 esgotou com `Evidência pendente T23_ICMS_DIESEL_FRETE :
14271.51 != 14271.44`. A memória arredonda por linha (ARRED(MIN(...)*p;2)) e há empates de meio centavo escondidos no
ruído do float: 7,3 × 0,35 vale 2,5549999999999997 em binário. O avaliador da memória arredondava pela `repr` (2,55); o
Excel arredonda o número com 15 dígitos significativos (2,555 → 2,56). O aceite e o montador discordavam e a divergência
só aparecia no 98, onde nada mais pode ser corrigido. O avaliador passa a arredondar como o Excel."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import memoria as MEM  # noqa: E402


class TestArredComoExcel(unittest.TestCase):
    def test_empate_escondido_no_ruido_do_float(self):
        self.assertEqual(repr(7.3 * 0.35), '2.5549999999999997')
        self.assertEqual(MEM._arred(7.3 * 0.35, 2), 2.56)
        self.assertEqual(MEM._arred(-(7.3 * 0.35), 2), -2.56)
        self.assertEqual(MEM._arred(16.75 * 0.18, 2), 3.02)

    def test_valores_comuns_nao_mudam(self):
        for x, n, esperado in ((1.005, 2, 1.01), (2.675, 2, 2.68), (0.1 + 0.2, 2, 0.3), (1234567.891, 2, 1234567.89),
                               (-1.5, 0, -2.0), (2.5, 0, 3.0), (7488481.694999, 2, 7488481.69), (0.0, 2, 0.0),
                               (14271.44, 2, 14271.44), (3, 0, 3.0)):
            self.assertEqual(MEM._arred(x, n), esperado, (x, n))

    def test_memoria_com_arredondamento_por_linha_da_o_valor_do_excel(self):
        import openpyxl
        d = Path(tempfile.mkdtemp())
        try:
            arq = d / 'm.xlsx'
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = 'Memoria'
            ws['A8'], ws['B8'], ws['C8'] = 'Linha', 'Base', 'Crédito da linha (fórmula)'
            for i in range(7):
                r = 9 + i
                ws.cell(r, 1, i + 1)
                ws.cell(r, 2, 7.3)
                ws.cell(r, 3, f'=ROUND(B{r}*0.35,2)')
            ws['C6'] = '=ROUND(SUM(C9:C15),2)'
            wb.save(arq)
            # o Excel dá 7 × 2,56 = 17,92 (a repr daria 7 × 2,55 = 17,85)
            self.assertEqual(MEM.avaliar_pasta(arq)['valor'], 17.92)
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
