"""P1-28 no e-mail: "Cada item em 30 segundos" na conclusão e a "Fundamentação técnica" à parte, no fim."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EMAIL = AQUI.parent / 'email' / 'scripts'
sys.path.insert(0, str(EMAIL))
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import conclusao_email as CONC  # noqa: E402
import conferir_comunicacao as CC  # noqa: E402

CLI = {'o_que': 'A empresa pagou contribuição sobre o imposto estadual incluído no preço das vendas.',
       'por_que': 'A Justiça já decidiu que esse imposto não faz parte do faturamento tributado.',
       'como': 'Corrigindo as declarações dos meses afetados e usando o valor contra tributos futuros.',
       'acao': 'Autorizar a correção das declarações e enviar as notas fiscais de venda do período.'}
REG = {'achados': [{'id': 'T10_X', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 60262.03,
                    'apresentacao': {'classe': 'estimada', 'titulo': 'Imposto estadual na base das contribuições',
                                     'premissa': 'Tema 69 (RE 574.706); C170 e M210 por competência.', 'cliente': CLI}}]}
CART = {'itens': [{'id': 'T10_X', 'titulo': 'Imposto estadual na base das contribuições', 'natureza': 'pacificado',
                   'fundamento': 'Leis 10.637/2002 e 10.833/2003', 'prescricao': {'data_limite': '2027-03-31'}}]}


class TestEmail30s(unittest.TestCase):
    def test_conclusao_traz_os_seis_pontos_e_a_tecnica_fica_no_fim(self):
        md = CONC.gerar_md(REG, CART)
        self.assertIn(f'**{CONC.TITULO_30S}**', md)
        self.assertIn('Situação identificada:', md)
        self.assertIn('Recomendação:', md)
        self.assertIn('Impacto: R$ 60.262,03 estimados', md)
        self.assertIn('Prazo para agir: até 31/03/2027', md)
        self.assertNotIn('RE 574.706', md)
        ft = CONC.fundamentacao_md(REG, CART)
        self.assertIn('RE 574.706', ft)
        self.assertIn('Leis 10.637/2002', ft)

    def test_conferencia_cobra_os_dois_blocos(self):
        md = CONC.gerar_md(REG, CART).split('\n')
        sem_fund = ['**Assunto:** x', ''] + md + ['**1. Descrição da empresa**', 'texto']
        f = CC.conferir_30s(REG, CART, sem_fund)
        self.assertTrue(any('EMAIL-FUNDAMENTACAO-AUSENTE' in x for x in f), f)
        completo = sem_fund + [''] + CONC.fundamentacao_md(REG, CART).split('\n')
        self.assertEqual(CC.conferir_30s(REG, CART, completo), [])
        sem_30 = ['**1. Descrição da empresa**'] + CONC.fundamentacao_md(REG, CART).split('\n')
        self.assertTrue(any('EMAIL-30S-AUSENTE' in x for x in CC.conferir_30s(REG, CART, sem_30)))


if __name__ == '__main__':
    unittest.main()
