"""caso de referência (D7): R1 declarou "parcial" (valor_ajuste 577.640,96) com R24 e R24, "integral" com R1; a totalização
tirava os dois. Entre achados do mesmo grupo exclusivo, só a regra do grupo vale."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import totalizacao as TZ  # noqa: E402


def a(i, v, sob):
    return {'id': i, 'valor': v, 'apresentacao': {'sobreposicao': sob}}


class TestParContraditorio(unittest.TestCase):
    def test_parcial_e_integral_no_mesmo_par_sai_uma_vez(self):
        t = TZ.totalizar([a('R1', 4711821.33, [{'id': 'R24', 'tipo': 'parcial', 'valor_ajuste': 577640.96}]),
                          a('R24', 577640.96, [{'id': 'R1', 'tipo': 'integral'}]),
                          a('R3', 1000000.0, [])])          # terceiro risco: o piso do líquido não esconde o ajuste duplo
        self.assertAlmostEqual(t['liquido'], 5711821.33, places=2)

    def test_parcial_sozinho_continua(self):
        t = TZ.totalizar([a('X', 100.0, [{'id': 'Y', 'tipo': 'parcial', 'valor_ajuste': 30.0}]), a('Y', 50.0, [])])
        self.assertAlmostEqual(t['liquido'], 120.0, places=2)


if __name__ == '__main__':
    unittest.main()
