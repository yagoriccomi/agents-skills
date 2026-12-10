"""DIAG_V2_METRICAS sai absoluto: o worker roda em outra pasta e o caminho relativo criava um tracker aninhado
dentro do cliente, reprovando 8 tickets da CLIENTE_906 449 por "arquivo gravado fora da saída"."""
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import supervisor as S  # noqa: E402


class TestMetricasAbsoluto(unittest.TestCase):
    def test_variavel_absoluta_com_tracker_relativo(self):
        visto = {}
        falso = SimpleNamespace(tr=SimpleNamespace(raiz=Path('rel') / '.scratch' / 'diagnostico'),
                                limitado=lambda: False,
                                _rodar=lambda: visto.setdefault('p', os.environ['DIAG_V2_METRICAS']) and 0)
        S.Supervisor.rodar(falso)
        self.assertTrue(Path(visto['p']).is_absolute(), visto['p'])


if __name__ == '__main__':
    unittest.main()
