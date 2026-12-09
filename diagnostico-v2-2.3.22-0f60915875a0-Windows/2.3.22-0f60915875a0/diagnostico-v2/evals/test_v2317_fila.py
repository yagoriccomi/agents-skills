"""Fila de empresas (2.3.17): roda cada empresa pelo supervisor, pula concluída, registra falha sem parar, retoma."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import fila  # noqa: E402


class TestFila(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.pool = self.d / 'pool'
        for n in ('ALFA - 101', 'BETA - 102', 'GAMA - 103', 'SEM DIAG - 104'):
            (self.pool / n).mkdir(parents=True)
        for n in ('ALFA - 101', 'BETA - 102', 'GAMA - 103'):
            (self.pool / n / '2. Diagnóstico').mkdir()
        self.est = self.d / 'fila.json'
        self.concluidas = {'GAMA - 103'}
        self._sit = fila.situacao
        fila.situacao = lambda c: {'concluido': Path(c).name in self.concluidas, 'total': 1,
                                   'trabalho_local': [], 'aguardando_diego': []}

    def tearDown(self):
        fila.situacao = self._sit
        shutil.rmtree(self.d, ignore_errors=True)

    def opts(self, **kw):
        base = dict(pool=str(self.pool), projetos='', lista='', empresas_paralelas=1, paralelo=3, alcance='pf',
                    modelo='opus', esforco='low', refazer=False, estado=str(self.est))
        base.update(kw)
        return SimpleNamespace(**base)

    def comando(self, codigos):
        def f(cliente):
            cod = codigos[Path(cliente).name]
            if cod == 0:
                self.concluidas.add(Path(cliente).name)
            return [sys.executable, '-c', f'import sys; sys.exit({cod})']
        return f

    def test_roda_pula_concluida_e_nao_para_na_falha(self):
        cod = fila.cmd_rodar(self.opts(), self.comando({'ALFA - 101': 0, 'BETA - 102': 1, 'GAMA - 103': 0}))
        self.assertEqual(cod, 2)
        est = json.loads(self.est.read_text(encoding='utf-8'))['empresas']
        nomes = {Path(k).name: v for k, v in est.items()}
        self.assertEqual(set(nomes), {'ALFA - 101', 'BETA - 102', 'GAMA - 103'})     # sem "2. Diagnóstico" fica fora
        self.assertEqual(nomes['ALFA - 101']['estado'], 'pronta_para_aprovacao')
        self.assertEqual(nomes['BETA - 102']['estado'], 'falhou')
        self.assertEqual(nomes['GAMA - 103']['estado'], 'pronta_para_aprovacao')
        self.assertIn('pulada_em', nomes['GAMA - 103'])                                # concluída não roda de novo

    def test_filtro_por_projeto_e_retomada(self):
        fila.cmd_rodar(self.opts(projetos='102'), self.comando({'BETA - 102': 2}))
        est = json.loads(self.est.read_text(encoding='utf-8'))['empresas']
        self.assertEqual([Path(k).name for k in est], ['BETA - 102'])
        self.assertEqual(next(iter(est.values()))['estado'], 'parou')
        # nova rodada: a que parou roda de novo e conclui
        self.assertEqual(fila.cmd_rodar(self.opts(projetos='102'), self.comando({'BETA - 102': 0})), 0)

    def test_estado_fora_do_pool(self):
        p = fila.arquivo_estado(self.pool)
        self.assertEqual(p, fila.arquivo_estado(self.pool / 'outro-pool'))
        self.assertEqual(p.name, 'fila.json')
        self.assertNotIn(str(self.pool), str(p))


if __name__ == '__main__':
    unittest.main()
