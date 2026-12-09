"""Padrão do Diego (04/12/2026, caso de referência): evidência sobre a consulta do BAT e um item por assunto."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import controles_deterministicos as CD  # noqa: E402


def ach(id_, titulo, consulta, tipo='Oportunidade', **extra):
    return dict({'id': id_, 'tipo': tipo, 'status': 'aprovado', 'consulta': consulta,
                 'apresentacao': {'titulo': titulo}, 'pis': 1.0}, **extra)


class TestFonteBat(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        (self.raiz / '2. Diagnóstico' / 'consultas vazias').mkdir(parents=True)
        (self.raiz / '2. Diagnóstico' / '012 - X - Energia Elétrica - 015 - C100, C500.xlsx').write_bytes(b'x')
        (self.raiz / '2. Diagnóstico' / 'consultas vazias' / '015 - X - Fretes - 870.xlsx').write_bytes(b'x')

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def test_assunto_com_consulta_do_bat_exige_a_consulta(self):
        e = CD.controle_fonte_bat([ach('T12_EN_NESC', 'Crédito sobre contas de energia elétrica', 'AP_t12_energia')], self.raiz)
        self.assertEqual(len(e), 1)
        self.assertIn('EVIDENCIA_FORA_DO_BAT', e[0])
        self.assertIn('012', e[0])

    def test_registrado_na_consulta_passa(self):
        self.assertEqual(CD.controle_fonte_bat([ach('T12_EN', 'Crédito sobre energia elétrica', '012')], self.raiz), [])

    def test_divergencia_do_bat_registrada_passa(self):
        a = ach('T12_EN', 'Crédito sobre energia elétrica', 'AP_t12_energia',
                conciliacao_bat={'consulta': '012', 'resultado': 'bat_divergente',
                                 'motivo': 'O BAT não lê o C500 de 2023 (arquivo truncado); conferido no SPED, linha a linha.'})
        self.assertEqual(CD.controle_fonte_bat([a], self.raiz), [])

    def test_consulta_vazia_ou_ausente_nao_exige(self):
        # a 015 está em "consultas vazias": o frete pode partir do SPED
        self.assertEqual(CD.controle_fonte_bat([ach('T12_FR', 'Crédito sobre fretes de venda', 'AP_t12_frete')], self.raiz), [])
        self.assertEqual(CD.controle_fonte_bat([ach('T17_SN', 'Saldo negativo de IRPJ 2022', 'AP_t17_irpj')], self.raiz), [])


class TestPontosFragmentados(unittest.TestCase):
    def test_mesmo_assunto_tipo_tributo_e_natureza_reprova(self):
        e = CD.controle_pontos_fragmentados([
            ach('T12_EN_NESC', 'Crédito sobre contas de energia elétrica', '012'),
            ach('T12_EN_ENERGISA', 'Crédito sobre faturas de energia da Energisa', '012'),
            ach('T12_EN_BASE', 'Crédito de energia com base reduzida', '012')])
        self.assertEqual(len(e), 1)
        self.assertIn('3 achados', e[0])

    def test_tipo_ou_natureza_diferente_nao_agrupa(self):
        self.assertEqual(CD.controle_pontos_fragmentados([
            ach('T12_EN_BASE', 'Crédito de energia com base reduzida', '012'),
            ach('T12_EN_BASE_ANT', 'Crédito de energia até 04/2023 (tese não pacificada)', '012'),
            ach('T12_EN_RISCO', 'Risco: energia creditada em dobro', '012', tipo='Risco')]), [])

    def test_separacao_justificada_passa(self):
        m = 'Períodos com via diferente: 2022 só por ação judicial, 2024 por PER/DCOMP; não podem ir no mesmo pedido.'
        self.assertEqual(CD.controle_pontos_fragmentados([
            ach('A', 'Crédito sobre energia elétrica 2022', '012', apresentacao={'titulo': 'Crédito sobre energia elétrica 2022',
                                                                               'agrupamento_separado': m}),
            ach('B', 'Crédito sobre energia elétrica 2024', '012')]), [])

    def test_assunto_pelo_titulo_antes_do_id(self):
        a = ach('T17_SELIC_SN', 'Selic de indébito tributada (Tema 962) — anos de saldo negativo', 'AP_t17_irpj')
        self.assertEqual(CD.assunto_de(a)['id'], 'selic')
        self.assertEqual(CD.tributo_de(ach('X', 'Tese: crédito presumido de ICMS fora da CSLL', 'AP_t17_irpj', pis=0)), 'IRPJ/CSLL')


if __name__ == '__main__':
    unittest.main()
