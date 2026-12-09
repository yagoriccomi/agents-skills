"""Padrão WGM, quadro mensal (montagem_spec._quadro_mensal): só sai quando a fórmula do Excel cobre todos os valores
da coluna de competência (data uniforme, ou texto "MM/AAAA", "AAAA-MM", "AAAAMM"); senão coluna única "Período"."""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import montagem_spec as M  # noqa: E402

CALC = {'valor_coluna': 'V'}

def _q(*periodos):
    cab = ['Periodo', 'V']
    return M._quadro_mensal(cab, [(p, 1.0) for p in periodos], CALC, lambda c: f'{c}4:{c}9', 4)

class TestQuadroMensal(unittest.TestCase):
    def test_texto_coberto_gera_quadro(self):
        self.assertEqual(_q('01/2025', '202502', '2025-03')['D6'], 'Competência')

    def test_formato_nao_coberto_cai_na_coluna_unica(self):
        for p in ('1/2025', '15/01/2025', '2025-01-15', 202501):
            self.assertEqual(_q(p, '02/2025'), {}, p)

    def test_tipo_misto_cai_na_coluna_unica(self):
        self.assertEqual(_q(dt.datetime(2025, 1, 1), '02/2025'), {})

    def test_data_uniforme_gera_quadro(self):
        self.assertIn('YEAR(', _q(dt.datetime(2025, 1, 1), dt.date(2025, 2, 1))['E7'])

if __name__ == '__main__':
    unittest.main()
