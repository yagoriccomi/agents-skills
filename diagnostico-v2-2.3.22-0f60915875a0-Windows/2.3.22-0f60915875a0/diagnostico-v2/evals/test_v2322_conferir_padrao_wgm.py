"""Conferidor do padrão WGM sem Excel (planilha do openpyxl): "Período" só conta como coluna única na linha 6 (o
cabeçalho da base copiada em A3 não vale) e, sem dinâmica, o valor do achado também precisa de fórmula."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import conferir_padrao_wgm as CP  # noqa: E402

def _conferir(celulas, notas=False, alvo='E3', formula=None, aba='01. Tema', nomes=()):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = 'Oportunidades e Riscos'
    grade = wb.create_sheet('Notas das evidências') if notas else wb.active
    grade['E4'] = formula or f"='01. Tema'!{alvo}"
    ws = wb.create_sheet(aba)
    for escopo, alvo_nome in nomes:
        dono = wb if escopo is None else wb.worksheets[escopo]
        dono.defined_names.add(openpyxl.workbook.defined_name.DefinedName(
            'TotalAchado', attr_text=f"'{aba}'!${alvo_nome}$12"))
    for k, v in celulas.items():
        ws[k] = v
    arq = Path(tempfile.mkdtemp()) / 'p.xlsx'
    wb.save(arq)
    return dict(CP.conferir(str(arq)))[aba]

class TestConferidor(unittest.TestCase):
    def test_grade_le_valor_nao_endereco(self):
        quadro = {'D12': '=1+1', 'B6': 'Período', 'C6': '2025', 'B7': 'Valor', 'C7': '=1+1'}
        aba = "01. D'água"
        ref = "'01. D''água'!$D$12"
        for formula in (f'=+{ref}', f'=ROUND({ref},2)'):
            with self.subTest(formula=formula):
                self.assertEqual(_conferir(quadro, formula=formula, aba=aba), [])
        for formula in ('="\'01. Tema\'!D12"', '="valor ""\'01. Tema\'!D12"""',
                        '=CELL("address",\'01. Tema\'!D12)'):
            with self.subTest(formula=formula):
                self.assertIn('a grade não aponta para a célula de cálculo desta aba',
                              _conferir(quadro, formula=formula))

    def test_nome_local_qualificado(self):
        quadro = {'D12': '=1+1', 'B6': 'Período', 'C6': '2025', 'C7': '=1+1'}
        sem_vinculo = ['a grade não aponta para a célula de cálculo desta aba']
        for nomes, esperado in [([(1, 'D')], []), ([], sem_vinculo), ([(0, 'D')], sem_vinculo)]:
            with self.subTest(nomes=nomes):
                self.assertEqual(_conferir(quadro, formula="='01. Tema'!TotalAchado", nomes=nomes), esperado)

    def test_nome_no_escopo_da_grade(self):
        quadro = {'D12': '=1+1', 'B6': 'Período', 'C6': '2025', 'C7': '=1+1'}
        sem_vinculo = ['a grade não aponta para a célula de cálculo desta aba']
        for nomes, esperado in [([(1, 'D')], sem_vinculo), ([(None, 'D')], []),
                                ([(None, 'A'), (0, 'D')], []),
                                ([(None, 'D'), (0, 'A')], ['valor do achado digitado em A12 (sem fórmula)']),
                                ([(None, 'D'), (1, 'A')], [])]:
            with self.subTest(nomes=nomes):
                self.assertEqual(_conferir(quadro, formula='=TotalAchado', nomes=nomes), esperado)

    def test_resultado_no_alvo_sem_cache(self):
        quadro = {'A1': 'texto', 'A2': '=D12', 'A3': 17, 'B6': 'Período', 'C6': '2025', 'C7': '=1+1'}
        for formula, valido in [('=CELL("address",C7)', False), ('="C7"', False),
                                ('=A1', False), ('=1/0', False), ('=A2', False), ('=1E309', False),
                                ('=' + '(' * 300 + '1' + ')' * 300, False),
                                ('=(1E-200*1E-110)/(1E-200*1E-110)', False),
                                ('=(1/2)*2', False), ('=999999999999999+1-1', False),
                                ('=6/2', True), ('=42', True), ('=A3', True),
                                ('=1+1', True), ('=$C$7', True), ('=(1+1)*2', True)]:
            with self.subTest(formula=formula):
                motivos = _conferir(dict(quadro, D12=formula), alvo='D12')
                self.assertEqual(motivos, [] if valido else ['resultado não numérico ou não verificável em D12'])

    def test_periodo_na_linha_6_passa(self):
        quadro = {'D12': '=1+1', 'B6': 'Período', 'C6': '2025'}
        self.assertIn('sem tabela dinâmica e sem tabela mensal em colunas', _conferir(quadro, alvo='D12'))
        quadro.update(B7='Valor no período', C7='=1+1')
        self.assertEqual(_conferir(quadro, alvo='D12'), [])
        self.assertIn('a grade não aponta para a célula de cálculo desta aba', _conferir(quadro, notas=True, alvo='D12'))

    def test_periodo_so_no_cabecalho_da_base_reprova(self):
        self.assertIn('sem tabela dinâmica e sem tabela mensal em colunas',
                      _conferir({'A3': 'Período', 'E3': '=1+1'}))

    def test_sem_dinamica_valor_digitado_reprova(self):
        self.assertIn('valor do achado digitado em E3 (sem fórmula)', _conferir({'E3': 5, 'D6': 'Período'}))

if __name__ == '__main__':
    unittest.main()
