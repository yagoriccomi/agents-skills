"""2.3.12: o revisor do Plano da CLIENTE_910 119 numerou RV-R1 (letra do eixo Regras) três vezes seguidas e o 92 entrou em laço
(o aceite exige id único por eixo). A composição do revisao.md normaliza o id de cada eixo para a letra dele."""
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import supervisor as S  # noqa: E402
import tickets as T  # noqa: E402


class TestRevisaoPorEixo(unittest.TestCase):
    def test_ids_normalizados_por_eixo(self):
        cli = Path(tempfile.mkdtemp()) / 'EMP - 6'
        T.iniciar(cli)
        sup = object.__new__(S.Supervisor)
        sup.tr = T.Tracker(cli)
        sup.rodando, avisos = [], []
        sup.avisar = avisos.append
        sup.fechar = lambda nn: T._checar_rv_unicos((sup.tr.raiz / 'revisao.md').read_text(encoding='utf-8'))
        sup.devolver_fila = lambda nn, m: None
        s = sup.tr.saida('92')
        s.mkdir(parents=True)
        (s / 'Regras.md').write_text('# Regras\n- RV-R1 [Alto] dupla contagem\n', encoding='utf-8')
        (s / 'Plano.md').write_text('# Plano\n- RV-R1 [Médio] teses controvertidas — ver RV-R1\n', encoding='utf-8')
        (s / 'Assertividade.md').write_text('# Assertividade\n- RV-1 [Alto] valor\n', encoding='utf-8')
        sup.revisao_92()
        txt = (sup.tr.raiz / 'revisao.md').read_text(encoding='utf-8')
        self.assertIn('RV-P1 [Médio] teses controvertidas — ver RV-P1', txt)
        self.assertIn('RV-A1 [Alto] valor', txt)
        self.assertIn('RV-R1 [Alto] dupla contagem', txt)
        self.assertEqual(avisos, ['92 done'])


class TestEncerramentoSemCircularidade(unittest.TestCase):
    """2.3.13 (CLIENTE_910 119): o aceite do 98 chamava o encerramento, que (2.3.11) exige o 98 em done — o 98 esgotou."""

    def test_aceite_do_98_nao_exige_a_si_mesmo(self):
        src = (AQUI.parent / 'scripts' / 'tickets.py').read_text(encoding='utf-8')
        self.assertIn("encerramento.verificar(tr.cli, 'sumario', exigir_98=False)", src)
        enc = (AQUI.parent / 'scripts' / 'encerramento.py').read_text(encoding='utf-8')
        self.assertIn("if exigir_98 and t98 is not None and t98.status != 'done':", enc)


if __name__ == '__main__':
    unittest.main()
