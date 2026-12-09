"""2.3.7: o caminho 90-98 da 112 (escritório SK pelo compartilhamento real e pelo Sumário na raiz; prazos da entrega e do
e-mail pela carteira, sem prazo sem objeto)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import modelos  # noqa: E402
import tickets as T  # noqa: E402


class TestEscritorioSK(unittest.TestCase):
    def test_compartilhamento_sk_real(self):
        r = modelos.ESCRITORIOS['sk']['raiz']
        for c in (r'\\TRUENAS\escritorio_01\2. Aguardando Aprovação SK\caso de referência',
                  r'S:\2. Aguardando Aprovação SK\caso de referência',
                  r'S:\1. Diagnostico Tributário SK\empresa de referência'):
            self.assertTrue(r.search(c), c)
        for c in (r'P:\1. Diagnostico Tributário - pool\caso de referência', r'C:\x\caso de referência',
                  r'C:\x\1. Clientes\SKU MOTOS - 5'):
            self.assertFalse(r.search(c), c)

    def test_origem_da_copia_no_compartilhamento_sk(self):
        cli = Path(tempfile.mkdtemp()) / 'EMPRESA - 112'
        (cli / '2. Diagnóstico').mkdir(parents=True)
        (cli / 'origem.json').write_text(json.dumps(
            {'origem': r'\\TRUENAS\escritorio_01\2. Aguardando Aprovação SK\EMPRESA - 112'}), encoding='utf-8')
        self.assertEqual(modelos.escritorio(cli)['escritorio'], 'sk')

    def test_sumario_na_raiz_nao_vira_modelo(self):
        cli = Path(tempfile.mkdtemp()) / 'EMPRESA - 113'
        (cli / '2. Diagnóstico').mkdir(parents=True)
        (cli / 'Sumário Executivo - EMPRESA_Final.xlsm').write_bytes(b'x')
        self.assertEqual(modelos._candidatos_cliente(cli), ([], []))                 # modelo: só 2. Diagnóstico
        self.assertEqual(len(modelos._candidatos_cliente(cli, com_raiz=True)[1]), 1)  # evidência: também a raiz


class TestPrazosEntrega(unittest.TestCase):
    REC = {'data_analise': '2026-11-27', 'prazos': [
        {'id': 'O10_PIS', 'data_limite': '2026-12-31', 'data': '31/12/2026', 'valor': 1000.0, 'medida': 'retificar a EFD'},
        {'id': 'O11_ZERO', 'data_limite': '2026-12-15', 'data': '15/12/2026', 'valor': 0.0, 'medida': ''}]}

    def test_112_prazo_copiado_sem_objeto_reprova(self):
        txt = ('# Entrega\n\n## Prazos em até 90 dias\n\n- 11/2021 e 12/2021 vencem: PER/DCOMP\n- 4T21 vence: PER/DCOMP\n'
               '- O10_PIS vence em 31/12/2026: retificar a EFD\n\n## Pendências\n- 01/2020 sem relação\n')
        f = T.checar_prazos_entrega(txt, self.REC)
        self.assertEqual(len([x for x in f if 'prazo sem objeto' in x]), 2)
        self.assertFalse([x for x in f if '01/2020' in x])                 # fora da seção de prazos não conta

    def test_data_diferente_da_carteira_e_prazo_omitido(self):
        f = T.checar_prazos_entrega('## Prazos\n- O10_PIS vence em 30/12/2026\n', self.REC)
        self.assertTrue(any('não é a data limite' in x for x in f))
        f = T.checar_prazos_entrega('## Prazos\nNenhum.\n', self.REC)
        self.assertTrue(any('O10_PIS' in x for x in f))
        self.assertFalse(any('O11_ZERO' in x for x in f))                  # item sem valor não exige prazo

    def test_entrega_correta_passa(self):
        self.assertEqual(T.checar_prazos_entrega('## Prazos em até 90 dias\n- O10_PIS: 31/12/2026, retificar a EFD\n',
                                                 self.REC), [])

    def test_email_sem_id_confere_pela_data(self):
        self.assertEqual(T.checar_prazos_entrega('## Prazos\n- Crédito de PIS: até 31/12/2026\n', self.REC, com_ids=False), [])
        self.assertTrue(T.checar_prazos_entrega('## Prazos\n- 30/11/2026: PER/DCOMP\n', self.REC, com_ids=False))


if __name__ == '__main__':
    unittest.main()
