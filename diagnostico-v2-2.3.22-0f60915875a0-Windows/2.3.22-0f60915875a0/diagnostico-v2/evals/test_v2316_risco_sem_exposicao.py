"""P1-25 (caso de referência, execução integrada da 2.3.16): R20_PER2024, PER de ressarcimento sem DCOMP cujo indeferimento
não gera desembolso (STF, Tema 736), entrou na soma dos riscos por R$ 217.592,61. O 92 pediu "fora da soma de riscos de
caixa" (RV-A3), o 93 acatou e o 81 separou no texto, mas o contrato não tinha como tirar o risco da soma: achados,
carteira, entrega e e-mail mantiveram o total. O revisor independente deu valor de exposição zero.

`apresentacao.sem_exposicao = {"motivo": ...}` (só em risco, com o motivo) tira o risco do bruto e do líquido da
totalização única e o lista à parte, com o valor e o motivo."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import totalizacao as TZ  # noqa: E402

MOTIVO = ('PER de ressarcimento sem DCOMP vinculada: o indeferimento não gera débito nem multa isolada (STF, Tema 736); '
          'pendência é desistir do pedido')


def r(i, v, **ap):
    return {'id': i, 'tipo': 'Risco', 'valor': v, 'apresentacao': ap}


class TestRiscoSemExposicao(unittest.TestCase):
    def test_risco_sem_exposicao_sai_da_soma_e_fica_listado(self):
        t = TZ.totalizar([r('R11', 1000.0), r('R20_PER', 217592.61, sem_exposicao={'motivo': MOTIVO})])
        self.assertEqual((t['bruto'], t['liquido'], t['quantidade']), (1000.0, 1000.0, 1))
        self.assertEqual([(x['id'], x['valor']) for x in t['fora_da_soma']], [('R20_PER', 217592.61)])
        self.assertIn('fora da soma', TZ.texto(t))
        self.assertIn('R20_PER', TZ.texto(t))

    def test_sobreposicao_com_risco_fora_da_soma_nao_ajusta_de_novo(self):
        t = TZ.totalizar([r('R20_PRES', 256886.29, sobreposicao=[{'id': 'R20_PER', 'tipo': 'parcial',
                                                                    'valor_ajuste': 153876.93}]),
                          r('R20_PER', 217592.61, sem_exposicao={'motivo': MOTIVO})])
        self.assertEqual((t['bruto'], t['liquido'], t['ajustes']), (256886.29, 256886.29, []))

    def test_sem_motivo_ou_em_oportunidade_e_erro_de_forma(self):
        e = TZ.validar([r('R1', 10.0, sem_exposicao={'motivo': 'sem caixa'}),
                        {'id': 'O1', 'tipo': 'Oportunidade', 'valor': 5.0, 'apresentacao': {'sem_exposicao': {'motivo': MOTIVO}}}])
        self.assertTrue(any('SEM_EXPOSICAO' in x and 'R1' in x for x in e), e)
        self.assertTrue(any('SEM_EXPOSICAO' in x and 'O1' in x for x in e), e)
        # mal formado não sai da soma
        t = TZ.totalizar([r('R1', 10.0, sem_exposicao={'motivo': 'sem caixa'})])
        self.assertEqual((t['bruto'], t['fora_da_soma']), (10.0, []))

    def test_lista_a_parte_convive_com_grupo_exclusivo(self):
        t = TZ.totalizar([r('R1', 100.0), r('R24', 60.0, sobreposicao=[{'id': 'R1', 'tipo': 'integral'}]),
                          r('R20_PER', 50.0, sem_exposicao={'motivo': MOTIVO})])
        self.assertEqual((t['bruto'], t['liquido']), (160.0, 100.0))
        self.assertEqual(t['fora_da_soma'], [{'id': 'R20_PER', 'valor': 50.0, 'motivo': MOTIVO}])

    def test_sem_o_campo_nada_muda(self):
        t = TZ.totalizar([r('R1', 10.0), r('R2', 5.0)])
        self.assertEqual((t['bruto'], t['liquido'], t['fora_da_soma']), (15.0, 15.0, []))


if __name__ == '__main__':
    unittest.main()
