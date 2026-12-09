"""caso de referência (D6) e caso de referência: o 98 esgotava por texto de bastidor nas abas de memória do Sumário. Caminho interno da
fonte é saneado na cópia (montar.ps1); texto do agente que vai à memória (descrição do cálculo, parâmetros, exclusões,
deduções, aproveitamento) é cobrado na frente; as linhas de dados da fonte não entram na checagem do 98."""
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
from test_supervisor import Base  # noqa: E402


class TestTextoMemoria(Base):
    def test_frente_cobra_texto_de_bastidor_que_vai_a_memoria(self):
        self.frente('15')
        s = self.tr.saida('15') / '_teste'
        s.mkdir(parents=True, exist_ok=True)
        (s / 'achados.json').write_text(json.dumps({'achados': [{
            'id': 'O15X', 'status': 'pendente', 'apresentacao': {'titulo': 'Crédito de energia'},
            'calculo': {'descricao': 'base × 9,25%; proposta levada ao Diego'},
            'exclusoes': [{'motivo': 'IRPJ 2022 sem saldo (frente 22)', 'linhas': [3]}],
            'memoria': {'parametros': {'f': {'como': 'medido no SPED'}}}}]}), encoding='utf-8')
        f = T._checar_linguagem_cliente(self.tr, self.tr.ticket('15'), {})
        onde = sorted(x.split(':')[0] for x in f if 'bastidor' in x)
        self.assertEqual(onde, ['texto ao cliente em O15X.calculo.descricao', 'texto ao cliente em O15X.exclusoes[0].motivo'])

    def test_tabela_da_memoria_fica_fora_da_checagem(self):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws['A1'] = 'Título'
        ws['A8'], ws['B8'], ws['C8'] = 'Linha', 'Descrição', 'Total da linha (fórmula)'
        ws['A9'], ws['B9'], ws['C9'] = 1, 'MICRO RV-163 HASTE LONGA', '=1'
        ws['A10'], ws['B10'], ws['C10'] = 2, 'PARAFUSO', '=2'
        ws['A12'] = 'Bruto (soma das linhas)'
        self.assertEqual(T._tabela_memoria(ws), (8, 10))


if __name__ == '__main__':
    unittest.main()
