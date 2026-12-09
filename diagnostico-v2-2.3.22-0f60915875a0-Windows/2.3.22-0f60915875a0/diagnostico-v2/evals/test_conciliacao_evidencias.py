import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from conciliacao_evidencias import FAMILIAS, PROVAS, consolidar_radar, saldo_disponivel, validar


class TestEvidencia(unittest.TestCase):
    def test_pedido(self):
        self.assertEqual(saldo_disponivel(100, 10, {'origem': (40, 15, 5)}), 50)
        self.assertEqual(saldo_disponivel(100, 10, {'origem': (0, 15, 5)}), 70)
        with self.assertRaises(ValueError):
            saldo_disponivel(5, 6, {})

    def test_provas(self):
        for familia, tipos in FAMILIAS.items():
            for tipo in tipos:
                c = dict.fromkeys(PROVAS[tipo].split(), 'registro, período e resultado')
                c['tipo'] = tipo
                item = {'familia': familia}
                self.assertFalse(validar({'a': item}))
                self.assertTrue(validar({'a': item}, True))
                item['conciliacao'] = c
                self.assertFalse(validar({'a': item}, True))
                for campo in PROVAS[tipo].split():
                    self.assertTrue(validar({'a': dict(item, conciliacao=dict(c, **{campo: ''}))}, True))

    def test_irrf_imovel(self):
        from conciliacao_evidencias import validar_irrf_aluguel
        def validar_risco(prova, classe='confirmada', tipo='Risco'):
            txt = (f"ctx.registrar(id='r', tipo='{tipo}', apresentacao="
                   f"{{'titulo': 'Retenção sobre aluguéis', 'classe': '{classe}'}})")
            return validar_irrf_aluguel([(txt, 'razao')], {'irrf_alugueis': {'r': prova}})
        campos = 'contrato beneficiarios quinhoes pagamentos dirf reinf darfs tabela deducoes multa pis_cofins'
        dados = dict.fromkeys(campos.split(), 'fonte e resultado')
        prova = dict(dados, locador='PF', conciliado=True)
        self.assertFalse(validar_risco(prova))
        self.assertTrue(validar_risco(None))
        self.assertTrue(validar_risco(dict(prova, locador='PJ')))
        self.assertTrue(validar_risco(dict(prova, locador='indefinido')))
        self.assertTrue(validar_risco(dict(prova, conciliado=False)))
        self.assertTrue(validar_risco(dict(prova, pendencia='quinhão pendente')))
        self.assertFalse(validar_risco(dict(prova, locador='indefinido', conciliado=False), 'a_apurar'))
        self.assertFalse(validar_risco(None, tipo='Oportunidade'))
        locacao = "ctx.registrar(id='v', tipo='Risco', apresentacao={'titulo': 'IRRF no aluguel de veículos'})"
        self.assertFalse(validar_irrf_aluguel([(locacao, '')], {}))
        for campo in dados:
            self.assertTrue(validar_risco(dict(prova, **{campo: ''})))

    def test_tese(self):
        a = dict(escopo='matriz', natureza='oportunidade', tributo='x', tese='abc',
                 tratamento='pacificado', id=1, parcelas=['a'], valor=3)
        b = dict(a, id=2, parcelas=['b'], regime='outro')
        grupos, pend = consolidar_radar([a, b, dict(a, id=3, valor=None)])
        self.assertEqual((grupos[0]['valor'], pend), (6, [3]))
        self.assertEqual(len(consolidar_radar([a, dict(b, tratamento='judicial')])[0]), 2)
        for linhas in ([a, a], [dict(a, valor=0)]):
            with self.assertRaises(ValueError):
                consolidar_radar(linhas)


if __name__ == '__main__':
    unittest.main()
