"""P0-07 (2.3.16, CLIENTE_910 119): a consulta de processamento de PER/DCOMP do e-CAC dá origem e situação a cada PER/DCOMP,
inclusive os sem PDF. Na CLIENTE_910, 108 DCOMP de "Pagamento Indevido ou a Maior eSocial" viraram "crédito de origem
desconhecida" porque só os 12 PDFs eram lidos."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
from rotinas import perdcomp_processamento as R  # noqa: E402
import inventario  # noqa: E402

CAB = ('Número do PER/DCOMP', 'Data de Transmissão', 'Tipo de Crédito', 'Tipo de Documento', 'Situação')
LINHAS = [
    ('11111.11111.111111.1.3.04-1111', '30/10/2018', 'Pagamento Indevido ou a Maior', 'Decl. Compensação', 'Homologado'),
    ('22222.22222.222222.1.1.18-2222', '14/12/2022', 'PIS/PASEP Não-Cumulativo - Ressarcimento/Compensação',
     'Pedido Ressarcimento', 'PER deferido'),
    ('33333.33333.333333.1.3.57-3333', '22/12/2022', 'Pagamento Indevido ou a Maior eSocial', 'Decl. Compensação',
     'Análise concluída'),
    ('44444.44444.444444.1.3.57-4444', '20/01/2023', 'Pagamento Indevido ou a Maior eSocial', 'Decl. Compensação',
     'Despacho Decisório Emitido'),
    ('55555.55555.555555.1.3.57-5555', '20/02/2023', 'Pagamento Indevido ou a Maior eSocial', 'Decl. Compensação',
     'Em discussão administrativa - DRJ'),
    ('66666.66666.666666.1.3.57-6666', '20/03/2023', 'Pagamento Indevido ou a Maior eSocial', 'Decl. Compensação',
     'Retificado'),
]


class TestPerdcompProcessamento(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'X - 1'
        self.pp = self.cli / '1. Documentos' / 'PERDCOMP'
        self.pp.mkdir(parents=True)
        self.base = self.tmp / 'base'
        self.ctx = {'cliente': self.cli, 'base': self.base, 'con': object(), 'manifesto': {'fontes': {}}}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def planilha(self, nome='consulta_processamento_20261109_1410.xlsx', linhas=LINHAS):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'data'
        ws.append(CAB)
        for l in linhas:
            ws.append(l)
        wb.save(self.pp / nome)

    def test_origem_e_situacao_de_cada_perdcomp(self):
        self.planilha()
        self.planilha('consulta_processamento_20261109_1410_triagem.xlsx', LINHAS[:1])     # derivada: fica fora
        (self.pp / 'EMPRESA - PERDCOMP - 15-12-2022 - 22222.22222.222222.1.1.18-2222.pdf').write_bytes(b'%PDF')
        p = R.executar(self.base, self.ctx)
        self.assertEqual(p['estado'], 'com_indicio')
        self.assertEqual(p['universo']['linhas'], 6)
        self.assertEqual(p['resumo']['vigentes'], 5)                                  # o retificado sai
        self.assertEqual(p['resumo']['sem_pdf'], 4)
        ind = {i['id']: i for i in p['indicios']}
        self.assertEqual(ind['PERDCOMP-ORIGEM-ESOCIAL']['linhas'], 3)
        self.assertIn('não tratar como crédito de origem desconhecida', ind['PERDCOMP-ORIGEM-ESOCIAL']['memoria'])
        risco = ind['PERDCOMP-RISCO-NAO-HOMOLOGACAO']
        self.assertEqual(risco['linhas'], 2)                                          # despacho e DRJ
        self.assertIsNone(risco['valor_referencia'])                                  # a consulta não traz valor
        self.assertIn('Tema 736', risco['memoria'])                                   # sem multa isolada
        self.assertTrue((self.base / 'papeis' / 'AP_perdcomp_processamento.xlsx').is_file())

    def test_sem_consulta_e_sem_fonte(self):
        p = R.executar(self.base, self.ctx)
        self.assertEqual(p['estado'], 'sem_fonte')
        self.assertEqual(p['indicios'], [])

    def test_so_ressarcimento_deferido_sem_indicio(self):
        self.planilha(linhas=LINHAS[:2])
        p = R.executar(self.base, self.ctx)
        self.assertEqual(p['estado'], 'sem_ocorrencia')

    def test_grupos(self):
        self.assertEqual(R.grupo_situacao('Não Homologado'), 'decisao_ou_litigio')
        self.assertEqual(R.grupo_situacao('Homologado'), 'favoravel')
        self.assertEqual(R.grupo_situacao('Homologado Parcialmente'), 'decisao_ou_litigio')
        self.assertEqual(R.grupo_situacao('Retificado'), 'substituido')
        self.assertEqual(R.grupo_situacao('Em análise'), 'em_andamento')

    def test_origens_das_ineditas(self):
        """Achadas na 421 e na 460 (fora do desenvolvimento): previdenciária antiga, ação judicial, cancelamento deferido."""
        self.planilha(linhas=[
            ('77777.77777.777777.1.3.02-7777', '10/01/2020', 'Contribuição Previdenciária Indevida ou a Maior',
             'Decl. Compensação', 'Homologado'),
            ('88888.88888.888888.1.3.03-8888', '10/02/2024', 'Crédito Oriundo de Ação Judicial', 'Decl. Compensação',
             'Em análise'),
            ('99999.99999.999999.1.3.03-9999', '10/03/2024', 'Crédito Oriundo de Ação Judicial', 'Decl. Compensação',
             'Pedido de cancelamento deferido')])
        p = R.executar(self.base, self.ctx)
        ind = {i['id']: i for i in p['indicios']}
        self.assertEqual(ind['PERDCOMP-ORIGEM-PREVIDENCIARIA']['linhas'], 1)
        self.assertEqual(ind['PERDCOMP-ORIGEM-JUDICIAL']['linhas'], 1)          # o cancelado sai
        self.assertIn('170-A', ind['PERDCOMP-ORIGEM-JUDICIAL']['memoria'])
        self.assertNotIn('outra', p['resumo']['por_origem'])

    def test_inventario_mostra_a_consulta(self):
        self.planilha()
        L = []
        inventario.ecac(str(self.cli), L) if hasattr(inventario, 'ecac') else self.skipTest('sem função ecac')
        txt = '\n'.join(L)
        self.assertIn('Consulta de processamento do e-CAC', txt)
        self.assertIn('6 PER/DCOMP', txt)


if __name__ == '__main__':
    unittest.main()
