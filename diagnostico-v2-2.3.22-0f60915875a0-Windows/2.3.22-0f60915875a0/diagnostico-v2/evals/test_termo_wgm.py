"""Regressão do Termo no livro que sai pela composição WGM."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'scripts'))

import termo_wgm as T


def item(k, classe='confirmada', **campos):
    return dict(id=k, parcelas=[dict(id=k+'-1', classe=classe, valor=100)], **campos)


def ponto(k, n, **campos):
    return dict(id=k, ordem=n, v=100, title=f'Item {k}', rec=f'Escopo {k}', grade='Baixo', **{
        'origens': {k: [k+'-1']}, 'type': 'Oportunidade', 'jur': 'Pacificado',
        'totalizar': True, **campos})


def layout(*ks):
    return {'linhas': [dict(componentes=[k], autorizacao_termo='Sim', decisao_autorizacao={
        'por': 'Revisor', 'data': '2026-01-07', 'referencia': 'Registro sintético'}) for k in ks]}


class Termo(unittest.TestCase):
    def test_termo_respeita_selecao_e_aplicabilidade(self):
        cart = {'itens': [item('A'), item('B'), item('C', 'estimada'), item('D'), item('E'),
                          item('F', economia_futura=True), item('G'), item('H'), item('I')]}
        lista = [ponto('A', 4), ponto('C', 5), ponto('D', 6, jur='Não Pacificado'),
                 ponto('E', 7, abatimento=12.25), ponto('F', 8), ponto('G', 9, pendente_aceite=True),
                 ponto('H', 10, type='Risco', totalizar=False), ponto('I', 11, type='Risco')]
        linhas = T.plano(lista, cart, layout('A', 'B'))
        self.assertEqual([(l['id'], l['numero'], l['autorizacao_termo']) for l in linhas],
                         [('A', 4, 'Sim'), ('I', 11, 'Não')])

    def test_nao_herda_autorizacao_de_item_com_revisao_material(self):
        lista = [ponto('A', 1)]
        velho = T.plano(lista, {'itens': [item('A', revisao_material='rev1')]}, layout('A'))
        self.assertEqual(velho[0]['autorizacao_termo'], 'Não')
        cart = {'itens': [item('A')]}
        cart['itens'][0]['parcelas'].append(dict(id='A-2', classe='confirmada', valor=135))
        self.assertEqual(T.plano(lista, cart, layout('A'))[0]['autorizacao_termo'], 'Não')

    def test_sim_sem_registro_ou_ambiguo_bloqueia(self):
        cart = {'itens': [item('A')]}
        antigo = layout('A')
        del antigo['linhas'][0]['decisao_autorizacao']
        with self.assertRaisesRegex(ValueError, 'TERMO-AUTORIZACAO-SEM-DECISAO'):
            T.plano([ponto('A', 1)], cart, antigo)
        with self.assertRaisesRegex(ValueError, 'duplicadas'):
            T.plano([ponto('A', 1)], cart, layout('A', 'A'))

    def test_pool_preserva_modelo_sem_termo(self):
        modelo = BASE / 'assets/modelos/pool/Planilha de Cálculo das Oportunidades e Riscos.xlsx'
        self.assertEqual(T.configurar(modelo, [], {}, {}, 'Pool'), {'aplicavel': False})
        with self.assertRaisesRegex(ValueError, 'Termo ausente'):
            T.configurar(modelo, [], {}, {}, 'SK')

    @unittest.skipUnless(os.environ.get('DIAG_TEST_EXCEL_P0') == '1', 'Excel privado sob demanda')
    def test_arquivo_excel_preserva_modelo_e_elimina_sim_residual(self):
        import pythoncom
        import win32com.client
        import qualidade_comercial as Q
        from openpyxl import load_workbook

        origem = BASE / 'assets/modelos/sk/Sumário Executivo.xlsm'
        lista = [ponto('A', 2), ponto('B', 5)]
        cfg = T.configurar(origem, lista, {'itens': [item('A'), item('B')]}, layout('B'), 'SK')
        with tempfile.TemporaryDirectory() as pasta:
            saida = Path(pasta) / 'termo.xlsm'
            shutil.copyfile(origem, saida)
            pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
            app = win32com.client.DispatchEx('Excel.Application')
            wb = None
            try:
                app.DisplayAlerts = app.EnableEvents = False
                app.AutomationSecurity = 3
                wb = app.Workbooks.Open(str(saida), UpdateLinks=0)
                anterior = wb.Worksheets('Sumário Executivo')
                anterior.Name = 'Modelo original'
                novo = wb.Worksheets.Add(anterior)
                novo.Name = 'Sumário Executivo'
                novo.Range('F8').Value2 = 100
                novo.Range('F11').Value2 = 100
                novo.Range('A2').Value2 = 'CNPJ 12345678000190'
                meses = [f'2026-{n:02}' for n in range(1, 8)]
                q_cabecalho = dict(meses_faturamento=7, fontes_faturamento='D200, D100 e D190',
                                   competencias_faturamento=meses)
                Q._cabecalho_comercial(novo, q_cabecalho, lista)
                app.CalculateFull()
                with self.assertRaisesRegex(ValueError, 'linhas residuais|Linha do Termo'):
                    T.conferir(wb, cfg)
                T.montar(wb, cfg, Q.MOEDA)
                app.CalculateFull()
                qa = T.conferir(wb, cfg)
                self.assertEqual(qa['totais_autorizados'], {'Oportunidade': 100.0, 'Risco': 0.0})
                wb.Save()
                wb.Close(False)
                wb = None
            finally:
                if wb is not None:
                    wb.Close(False)
                app.Quit()
                pythoncom.CoUninitialize()
            Q.conferir_vba(origem, saida)
            w = load_workbook(saida, data_only=True, read_only=True)
            try:
                sumario = w['Sumário Executivo']
                self.assertEqual(sumario['A2'].value, 'CNPJ 12.345.678/0001-90')
                self.assertIn('7 MESES', sumario['F3'].value)
                self.assertIn('7 meses comprovados. Fontes: D200, D100 e D190.', sumario['H4'].value)
                ws = w['Termo de Autorização']
                self.assertEqual([c.value for c in ws[27][2:8]],
                                 [2, 'Item A', 'Escopo A', 'Baixo', 'Não', None])
                self.assertEqual([c.value for c in ws[28][2:8]],
                                 [5, 'Item B', 'Escopo B', 'Baixo', 'Sim', 100])
            finally:
                w.close()


if __name__ == '__main__':
    unittest.main()
