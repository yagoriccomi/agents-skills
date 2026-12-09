"""Proposta da caso de referência (2.3.16): a dinâmica da aba de origem é lida pelas relações do pacote (.xlsx), sem carregar
a consulta no openpyxl; aba que o zip não mostra ou arquivo ilegível cai no openpyxl, com o mesmo resultado e a mesma
exceção de antes. Equivalência nas consultas reais da 112: 60 de 60 arquivos iguais por aba (0,08 s contra 76,2 s)."""
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import layout_auto as L  # noqa: E402

REL = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
       'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
       'pivotTable" Target="../pivotTables/pivotTable1.xml"/></Relationships>')


class TestDinamicaPeloZip(unittest.TestCase):
    def setUp(self):
        import openpyxl
        self.d = Path(tempfile.mkdtemp())
        self.arq = self.d / 'c.xlsx'
        wb = openpyxl.Workbook()
        wb.active.title = 'Base'
        wb.create_sheet('Dinâmica')
        wb.save(self.arq)
        L._CACHE_ABAS.clear()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_sem_dinamica_igual_ao_openpyxl(self):
        self.assertFalse(L._aba_tem_dinamica(self.arq, 'Base'))
        self.assertFalse(L._aba_tem_dinamica(self.arq, 'Dinâmica'))

    def test_relacao_de_dinamica_na_aba_certa(self):
        com = self.d / 'p.xlsx'
        with zipfile.ZipFile(self.arq) as z, zipfile.ZipFile(com, 'w') as w:
            for n in z.namelist():
                w.writestr(n, z.read(n))
            w.writestr('xl/worksheets/_rels/sheet2.xml.rels', REL)
        st = com.stat()
        self.assertEqual(L._abas_com_dinamica_zip(str(com), st.st_mtime_ns, st.st_size), {'Base': False, 'Dinâmica': True})

    def test_aba_inexistente_mantem_a_excecao_do_openpyxl(self):
        with self.assertRaises(KeyError):
            L._aba_tem_dinamica(self.arq, 'Outra')

    def test_arquivo_que_nao_e_xlsx_cai_no_openpyxl(self):
        ruim = self.d / 'r.xlsx'
        ruim.write_text('texto', encoding='utf-8')
        st = ruim.stat()
        self.assertIsNone(L._abas_com_dinamica_zip(str(ruim), st.st_mtime_ns, st.st_size))
        with self.assertRaises(Exception):
            L._aba_tem_dinamica(ruim, 'Base')

    def test_parte_orfa_nao_conta_como_dinamica_da_fonte(self):
        orfa = self.d / 'o.xlsx'
        with zipfile.ZipFile(self.arq) as z, zipfile.ZipFile(orfa, 'w') as w:
            for n in z.namelist():
                w.writestr(n, z.read(n))
            w.writestr('xl/pivotTables/pivotTable1.xml', '<pivotTableDefinition/>')     # nenhuma aba referencia
        self.assertFalse(L._fonte_tem_dinamica({'fonte': {'arquivo': str(orfa)}}))
        com = self.d / 'p2.xlsx'
        with zipfile.ZipFile(self.arq) as z, zipfile.ZipFile(com, 'w') as w:
            for n in z.namelist():
                w.writestr(n, z.read(n))
            w.writestr('xl/worksheets/_rels/sheet1.xml.rels', REL)
        self.assertTrue(L._fonte_tem_dinamica({'fonte': {'arquivo': str(com)}}))
        ruim = self.d / 'r2.xlsx'
        ruim.write_text('x', encoding='utf-8')
        self.assertTrue(L._fonte_tem_dinamica({'fonte': {'arquivo': str(ruim)}}))      # ilegível: não inventa evidência


if __name__ == '__main__':
    unittest.main()
