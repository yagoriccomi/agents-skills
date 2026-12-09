"""P1-06 (2.3.16): reconferência consolidada. Com outro produtor abaixo de 90 aberto, o done só marca os dependentes em
reconferir.json; marcado não serve de insumo (bloqueado_por); quando os produtores estabilizam, cada dependente é
reconferido uma vez. Antes: um aceite de cada dependente por produtor que fechava."""
import sys
import unittest
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
from test_supervisor import Base, aceite_falso  # noqa: E402


class TestReconferencia(Base):
    def setUp(self):
        super().setUp()
        self.frente('10', status='done')
        self.frente('20', status='done')
        for n in ('10', '20'):
            s = self.tr.saida(n)
            s.mkdir(parents=True, exist_ok=True)
            (s / 'ok_executor').write_text('ok', encoding='utf-8')
        arq = self.tr.ticket('80').arquivo
        txt = arq.read_text(encoding='utf-8')
        import re
        arq.write_text(re.sub(r'^\*\*Blocked by:\*\*.*$', '**Blocked by:** 10, 20', txt, count=1, flags=re.M),
                       encoding='utf-8')
        self.chamadas_aceite = Counter()
        self.reprovar = set()

        def aceite_contado(cliente, nn):
            self.chamadas_aceite[nn] += 1
            r = aceite_falso(cliente, nn)
            if nn in self.reprovar:
                r.falhas = ['mudou']
            return r
        T.aceite = aceite_contado

    def fechar(self, nn, adiar=True):
        self.tr.gravar_status(nn, 'claimed')
        return T.mudar_status(self.cli, nn, 'done', aceite_feito=T.Resultado(), adiar_reconferencia=adiar)

    def test_dois_produtores_um_aceite_por_dependente(self):
        self.tr.gravar_status('10', 'ready-for-agent')
        self.tr.gravar_status('20', 'ready-for-agent')
        self.assertEqual(self.fechar('10'), [])
        self.assertEqual(sum(self.chamadas_aceite.values()), 0)            # 20 aberto: só marca
        pend = self.tr.reconferencia_pendente()
        self.assertEqual(pend['80'], ['10'])
        self.assertIn('80', self.tr.bloqueado_por(self.tr.ticket('81')))   # marcado não é insumo
        self.fechar('20')
        deps = self.tr.dependentes('10')
        self.assertTrue(deps)
        self.assertEqual({d: self.chamadas_aceite[d] for d in deps}, {d: 1 for d in deps})
        self.assertFalse((self.tr.raiz / 'reconferir.json').exists())
        self.assertEqual(self.tr.bloqueado_por(self.tr.ticket('81')), [])

    def test_comportamento_anterior_reconferia_por_produtor(self):
        self.tr.gravar_status('10', 'ready-for-agent')
        self.tr.gravar_status('20', 'ready-for-agent')
        self.fechar('10', adiar=False)
        self.fechar('20', adiar=False)
        self.assertEqual(self.chamadas_aceite['81'], 2)                    # a linha de base que a P1-06 corta

    def test_reaberto_na_consolidada_nao_reconfere_quem_depende_dele(self):
        self.tr.gravar_status('10', 'ready-for-agent')
        self.tr.gravar_status('20', 'ready-for-agent')
        self.fechar('10')
        self.reprovar = {'80'}
        reabertos = self.fechar('20')
        self.assertEqual(reabertos, ['80'])
        self.assertEqual(self.tr.ticket('80').status, 'ready-for-agent')
        self.assertEqual(self.chamadas_aceite['81'], 0)                     # depende do 80 aberto: fica marcado
        self.assertIn('81', self.tr.reconferencia_pendente())

    def test_supervisor_reconfere_uma_vez(self):
        self.reabrir('10')
        self.reabrir('20')
        self.assertEqual(self.rodar(), 0)
        for n in ('10', '20', '80', '81', '90'):
            self.assertEqual(self.tr.ticket(n).status, 'done')
        self.assertEqual(self.chamadas_aceite['81'], 1)
        self.assertEqual(self.chamadas_aceite['90'], 1)
        self.assertFalse((self.tr.raiz / 'reconferir.json').exists())


if __name__ == '__main__':
    unittest.main()
