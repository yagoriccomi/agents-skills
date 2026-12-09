"""Conferidor do padrão WGM sem Excel (planilha do openpyxl): "Período" só conta como coluna única na linha 6 (o
cabeçalho da base copiada em A3 não vale) e, sem dinâmica, o valor do achado também precisa de fórmula."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import conferir_padrao_wgm as CP  # noqa: E402

def _conferir(celulas, notas=False, alvo='E3'):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = 'Oportunidades e Riscos'
    grade = wb.create_sheet('Notas das evidências') if notas else wb.active
    grade['E4'] = f"='01. Tema'!{alvo}"
    ws = wb.create_sheet('01. Tema')
    for k, v in celulas.items():
        ws[k] = v
    arq = Path(tempfile.mkdtemp()) / 'p.xlsx'
    wb.save(arq)
    return dict(CP.conferir(str(arq)))['01. Tema']

class TestConferidor(unittest.TestCase):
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
