"""Conferidor do padrão WGM sem Excel (planilha do openpyxl): "Período" só conta como coluna única na linha 6 (o
cabeçalho da base copiada em A3 não vale) e, sem dinâmica, o valor do achado também precisa de fórmula."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import conferir_padrao_wgm as CP  # noqa: E402

def _conferir(celulas):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = 'Oportunidades e Riscos'
    wb.active['E4'] = "='01. Tema'!E3"
    ws = wb.create_sheet('01. Tema')
    for k, v in celulas.items():
        ws[k] = v
    arq = Path(tempfile.mkdtemp()) / 'p.xlsx'
    wb.save(arq)
    return dict(CP.conferir(str(arq)))['01. Tema']

class TestConferidor(unittest.TestCase):
    def test_periodo_na_linha_6_passa(self):
        self.assertEqual(_conferir({'A3': 'Base', 'E3': '=1+1', 'D6': 'Período', 'E6': '2025'}), [])

    def test_periodo_so_no_cabecalho_da_base_reprova(self):
        self.assertIn('sem tabela dinâmica e sem tabela mensal em colunas',
                      _conferir({'A3': 'Período', 'E3': '=1+1'}))

    def test_sem_dinamica_valor_digitado_reprova(self):
        self.assertIn('valor do achado digitado em E3 (sem fórmula)', _conferir({'E3': 5, 'D6': 'Período'}))

if __name__ == '__main__':
    unittest.main()
