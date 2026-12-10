"""o worker Claude recebe --max-budget-usd da classe (ORCAMENTO_USD), não US$ 1 (ticket 12 da CLIENTE_906 449)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import executores as EX  # noqa: E402
import supervisor as S  # noqa: E402


class Capturado(Exception):
    pass


class TestOrcamentoWorker(unittest.TestCase):
    def test_claude_recebe_orcamento_da_classe(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        tr = SimpleNamespace(raiz=d, cli=d)
        ex = EX.Executor('claude', Path('claude'), 'opus', 'medium')
        opts = SimpleNamespace(comando_worker='', executor=ex, max_turnos=8, esforco_auditoria='high',
                               segundos_worker=60)
        for classe, teto in S.ORCAMENTO_USD.items():
            if classe not in S.FERRAMENTAS:
                continue
            with self.subTest(classe=classe), mock.patch.object(EX, 'origem', return_value='claude'), \
                    mock.patch.object(S.subprocess, 'Popen', side_effect=Capturado) as popen:
                with self.assertRaises(Capturado):
                    S.Processo(tr, opts, ['12'], 'investigador', classe, 'p')
                cmd = popen.call_args[0][0]
                self.assertEqual(cmd[cmd.index('--max-budget-usd') + 1], f'{teto:.2f}')


if __name__ == '__main__':
    unittest.main()
