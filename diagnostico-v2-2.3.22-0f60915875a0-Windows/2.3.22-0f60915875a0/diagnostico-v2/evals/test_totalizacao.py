"""2.3.0: totalização única com sobreposição tipada (regressão da 112: R24 contido no R1)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import totalizacao as TZ  # noqa: E402


def a(i, v, *sob):
    return {'id': i, 'valor': v, 'apresentacao': {'sobreposicao': list(sob)}}


class TestTotalizacao(unittest.TestCase):
    def test_112_r24_contido_no_r1_conta_uma_vez(self):
        t = TZ.totalizar([a('R1_F100_EXTEMP_4T24', 4711821.33), a('R24_F100', 2734774.40,
                                                                    {'id': 'R1_F100_EXTEMP_4T24', 'tipo': 'integral'})])
        self.assertAlmostEqual(t['bruto'], 7446595.73, places=2)
        self.assertAlmostEqual(t['liquido'], 4711821.33, places=2)
        self.assertEqual(t['ajustes'][0]['mantido'], 'R1_F100_EXTEMP_4T24')

    def test_parcial_tira_a_parte_comum_uma_vez(self):
        t = TZ.totalizar([a('O2', 100.0, {'id': 'O13F', 'tipo': 'parcial', 'valor_ajuste': 30}),
                          a('O13F', 50.0, {'id': 'O2', 'tipo': 'parcial', 'valor_ajuste': 30})])
        self.assertAlmostEqual(t['liquido'], 120.0)

    def test_complementares_e_periodos_distintos_somam(self):
        t = TZ.totalizar([a('A', 10.0, {'id': 'B', 'tipo': 'complementares'}), a('B', 5.0),
                          a('C', 7.0, {'id': 'A', 'tipo': 'periodos_distintos'})])
        self.assertAlmostEqual(t['liquido'], 22.0)
        self.assertEqual(t['ajustes'], [])

    def test_id_sem_tipo_e_a_conciliar_so_o_maior(self):
        t = TZ.totalizar([a('A', 10.0, 'B'), a('B', 4.0)])
        self.assertAlmostEqual(t['liquido'], 10.0)
        self.assertEqual(t['a_conciliar'], ['A', 'B'])

    def test_validacao(self):
        e = TZ.validar([a('A', 10.0, {'id': 'X', 'tipo': 'xyz'}), a('B', 3.0, {'id': 'A', 'tipo': 'parcial'})], {'A', 'B'})
        self.assertTrue(any('fora de' in x for x in e))
        self.assertTrue(any('inexistente X' in x for x in e))
        self.assertTrue(any('valor_ajuste > 0' in x for x in e))
        self.assertEqual(TZ.validar([a('A', 1.0, {'id': 'Z9', 'tipo': 'integral'})], None), [])   # outro ticket: no teste

    def test_painel_usa_o_liquido_nos_riscos(self):
        import carteira_painel as C
        it = lambda i, v, rel: {'id': i, 'tipo': 'Risco', 'ativo': True, 'sobreposicao': [r['id'] for r in rel],
                                'sobreposicao_rel': rel, 'parcelas': [{'classe': 'estimada', 'valor': v, 'efeito': 'caixa'}]}
        t = C.totais({'itens': [it('R1', 4711821.33, []), it('R24', 2734774.40, [{'id': 'R1', 'tipo': 'integral'}])]})
        self.assertAlmostEqual(float(t['riscos_estimados']), 4711821.33, places=2)
        self.assertAlmostEqual(float(t['riscos_estimados_bruto']), 7446595.73, places=2)


if __name__ == '__main__':
    unittest.main()
