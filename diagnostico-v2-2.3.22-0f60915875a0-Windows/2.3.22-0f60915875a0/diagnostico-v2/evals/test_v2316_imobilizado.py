"""P0-08 (2.3.16, caso de referência): crédito de PIS/COFINS sobre bem do ativo exige a classe de cada bem na memória.
O13A tinha quadriciclo, Doblò, moto, cimento, notebook, TV e geladeira como máquina (R$ 720 mil apresentados, R$ 110,7
mil provados); O13AE tratava obra em andamento como edificação em uso (R$ 265,7 mil, R$ 8,1 mil provados)."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
from test_v2314 import BASE_REC, LINHAS, MEM_OK, Cliente, _codigos  # noqa: E402

IMOB = BASE_REC.replace('"descricao": "valor × 84,48% × 9,25%"', '"descricao": "depreciação de máquinas do imobilizado"')


def rec(classes, inicio=None, mem_bens=', "bens": {"classe_coluna": "_classe_bem"}'):
    extra = f'    linhas["_classe_bem"] = {classes!r}\n'
    if inicio is not None:
        extra += f'    linhas["_inicio_uso"] = {inicio!r}\n'
    r = IMOB.replace('    linhas["_t_base"] =', extra + '    linhas["_t_base"] =')
    return r.replace('MEMORIA', MEM_OK[:-1] + mem_bens + '}')


class TestImobilizado(unittest.TestCase):
    def setUp(self):
        self.cli = None

    def tearDown(self):
        if self.cli:
            self.cli.limpar()

    def codigos(self, recorte):
        self.cli = Cliente(LINHAS, recorte)
        return [c for c in _codigos(self.cli.rodar().achados[0]) if c.startswith('IMOBILIZADO_')]

    def test_sem_classe_reprova(self):
        self.assertEqual(self.codigos(IMOB.replace('MEMORIA', MEM_OK)), ['IMOBILIZADO_SEM_CLASSIFICACAO'])

    def test_maquinas_de_producao_passam(self):
        self.assertEqual(self.codigos(rec(['maquina_producao'] * 6)), [])

    def test_veiculo_e_eletrodomestico_como_credito_reprovam(self):
        c = self.codigos(rec(['maquina_producao'] * 4 + ['veiculo_administrativo', 'eletrodomestico']))
        self.assertEqual(c, ['IMOBILIZADO_BEM_SEM_DIREITO'])

    def test_classe_inventada_reprova(self):
        self.assertEqual(self.codigos(rec(['maquina'] * 6)), ['IMOBILIZADO_SEM_CLASSIFICACAO'])

    def test_edificacao_sem_inicio_de_uso_reprova(self):
        self.assertEqual(self.codigos(rec(['edificacao_producao'] * 6)), ['IMOBILIZADO_OBRA_SEM_INICIO_USO'])

    def test_edificacao_com_credito_antes_da_conclusao_reprova(self):
        c = self.codigos(rec(['edificacao_producao'] * 6, ['2024-04'] * 6,
                             ', "bens": {"classe_coluna": "_classe_bem", "inicio_uso_coluna": "_inicio_uso"}'))
        self.assertEqual(c, ['IMOBILIZADO_CREDITO_ANTES_DO_USO'])                # jan-mar antes de abril

    def test_edificacao_em_uso_passa(self):
        c = self.codigos(rec(['edificacao_producao'] * 6, ['2023-12'] * 6,
                             ', "bens": {"classe_coluna": "_classe_bem", "inicio_uso_coluna": "_inicio_uso"}'))
        self.assertEqual(c, [])

    def test_credito_que_nao_e_do_ativo_nao_exige(self):
        self.assertEqual(self.codigos(BASE_REC.replace('MEMORIA', MEM_OK)), [])     # energia


if __name__ == '__main__':
    unittest.main()
