"""Padrão WGM: abas "NN. Tema"/"RNN. Tema" numeradas por tipo sem salto; a oportunidade descartada não consome número
e o nome longo é cortado em 31 caracteres (limite do Excel)."""
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import layout_auto  # noqa: E402

def _achado(i, tipo, titulo, status='aprovado', **ap):
    return {'id': i, 'tipo': tipo, 'status': status, 'valor': 10.0,
            'fonte': {'arquivo': 'x.xlsx', 'abas': ['Analise']},
            'evidencia': {'tipo': 'consulta', 'aba_origem': 'Analise', 'celula_valor': 'E3'},
            'apresentacao': dict({'titulo': titulo, 'grau': 'Baixo', 'classe': 'estimada'}, **ap)}

class TestNumeracaoAbas(unittest.TestCase):
    def test_sem_salto_com_descarte_e_corte(self):
        longo = 'Crédito de PIS e COFINS sobre insumos de produção'
        reg = {'achados': [_achado('O1', 'Oportunidade', 'Energia'),
                           _achado('O2', 'Oportunidade', 'Descartada', status='pendente', fora_da_grade='descartada'),
                           _achado('O3', 'Oportunidade', longo),
                           _achado('R1', 'Risco', 'Multa')]}
        raiz = Path(tempfile.mkdtemp())
        with mock.patch.object(layout_auto, 'termo_sk', return_value={}):   # SK sem modelo: termo fora do teste
            lay = layout_auto.montar(reg, raiz, 'SK', None, raiz / 's.xlsx')
        abas = [l['aba'] for l in lay['linhas']]
        self.assertEqual(abas, ['01. Energia', ('02. ' + longo)[:31].rstrip(), 'R01. Multa'])
        self.assertEqual(len(abas[1]), 31)

if __name__ == '__main__':
    unittest.main()
