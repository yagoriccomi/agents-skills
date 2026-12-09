"""Execução integrada (caso de referência): o T19_PG_IRPJCSLL pediu R$ 54.239,67 do IRPJ de 03/2024 que já estavam no PER
02238...1711 (DARF de R$ 1.054.989,47); o teto só abatia o pedido do pago do mês e havia folga. Com pedido ou
restituição na mesma competência, o achado precisa demonstrar que pede outra parcela."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import teto_recuperacao as TR  # noqa: E402


def achado(i, comp, valor, just=None):
    mem = {'recuperacao': {'natureza': 'repeticao_indebito'},
           'consumo': [{'tributo': 'IRPJ', 'competencia': comp, 'estabelecimento': '', 'origem': '', 'valor': valor}]}
    if just:
        mem['justificativas'] = {'ja_pedido': just}
    return {'id': i, 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': valor, 'memoria': mem, 'apresentacao': {}}


class TestTetoJaPedido(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        d = self.raiz / '1. Documentos' / 'Dados'
        d.mkdir(parents=True)
        (d / 'debitos_quitacao.json').write_text(json.dumps({'linhas': [
            {'codigo': '3373', 'pa': '2024-03', 'pago': 1054989.47, 'pedido': 54239.67, 'restituido': 0.0},
            {'codigo': '3373', 'pa': '2023-12', 'pago': 719250.72, 'pedido': 0.0, 'restituido': 0.0}]}), encoding='utf-8')

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def codigos(self, achados):
        return [e.split(':')[0] + ':' + e.split(':')[1].strip() for e in TR.controles(achados, self.raiz)]

    def test_competencia_com_pedido_exige_demonstracao(self):
        self.assertEqual(self.codigos([achado('T19_PG', '2024-03', 54239.67)]), ['TETO_JA_PEDIDO:T19_PG'])

    def test_demonstrada_passa(self):
        j = 'DARF 3373 de 29/04/2024: o PER 1711 pediu 54.239,67; este pedido é a diferença do ajuste de 2023, DARF 2430'
        self.assertEqual(self.codigos([achado('T19_PG', '2024-03', 1000.0, j)]), [])

    def test_competencia_sem_pedido_nao_exige(self):
        self.assertEqual(self.codigos([achado('T19_PG', '2023-12', 71879.32)]), [])


if __name__ == '__main__':
    unittest.main()
