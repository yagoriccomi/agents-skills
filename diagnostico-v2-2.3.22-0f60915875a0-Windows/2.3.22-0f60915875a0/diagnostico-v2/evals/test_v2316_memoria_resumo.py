"""P1-11 (2.3.16): memória acima de LINHAS_MAX_PASTA vai ao Sumário pelo resumo por competência (somas tiradas da
memória completa recalculada, total por fórmula, mesmo valor); a completa, com fórmula por linha, fica no pacote."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import memoria as MEM  # noqa: E402
import montagem_spec as MS  # noqa: E402
from test_v2314 import BASE_REC, LINHAS, MEM_OK, Cliente, _codigos  # noqa: E402


class TestResumo(unittest.TestCase):
    def setUp(self):
        self._max = MEM.LINHAS_MAX_PASTA
        self.cli = None

    def tearDown(self):
        MEM.LINHAS_MAX_PASTA = self._max
        if self.cli:
            self.cli.limpar()

    def rodar(self, mem=MEM_OK):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', mem))
        return self.cli.rodar().achados[0]

    def test_abaixo_do_limite_sem_resumo(self):
        a = self.rodar()
        self.assertNotIn('resumo', a['memoria']['pasta'])
        self.assertEqual(MS.pasta_do_sumario(a), a['memoria']['pasta'])

    def test_acima_do_limite_resumo_com_o_mesmo_valor(self):
        MEM.LINHAS_MAX_PASTA = 3
        a = self.rodar()
        self.assertEqual(_codigos(a), [])
        p = a['memoria']['pasta']
        res = p['resumo']
        comps = len({l['Período'] for l in LINHAS})
        self.assertEqual(res['linhas'], comps)
        self.assertEqual(res['linhas_completa'], len(LINHAS))
        self.assertAlmostEqual(res['valor_formula'], a['valor'], places=2)
        self.assertEqual(MEM.conferir_pasta(res['arquivo'], a['valor']), [])        # total por fórmula, sem digitado
        self.assertEqual(MEM.conferir_pasta(p['arquivo'], a['valor']), [])          # a completa continua íntegra
        self.assertTrue(Path(p['arquivo']).is_file())
        self.assertEqual(MS.pasta_do_sumario(a)['arquivo'], res['arquivo'])
        import openpyxl
        ws = openpyxl.load_workbook(res['arquivo'])['Memoria']
        self.assertIn(Path(p['arquivo']).name, ws['B5'].value)
        self.assertIn(p['sha256'][:12], ws['B5'].value)

    def test_resumo_desconta_o_aproveitamento(self):
        MEM.LINHAS_MAX_PASTA = 3
        aprov = ', "aproveitamento": [{"tipo": "escriturado", "descricao": "F100 12/2024", "fonte": "x.xlsx", "valor": 100.0}]}'
        a = self.rodar(MEM_OK[:-1] + aprov)
        res = a['memoria']['pasta']['resumo']
        self.assertAlmostEqual(res['valor_formula'], a['valor'], places=2)
        self.assertEqual(MEM.conferir_pasta(res['arquivo'], a['valor']), [])


    def test_completa_que_nao_reconstroi_nao_leva_resumo(self):
        MEM.LINHAS_MAX_PASTA = 3
        a = self.rodar(MEM_OK.replace('*{fator}', '*0.9'))          # fórmula que não reproduz o valor
        self.assertNotIn('resumo', a['memoria']['pasta'])
        self.assertEqual(sum(1 for p in a['memoria']['problemas'] if p['mensagem'].startswith('resumo:')), 0)


if __name__ == '__main__':
    unittest.main()
