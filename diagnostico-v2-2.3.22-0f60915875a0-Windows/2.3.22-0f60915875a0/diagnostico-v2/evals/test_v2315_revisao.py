"""2.3.15: um teste por defeito que a revisão independente da 2.3.14 provou (cada um falhava antes da correção)."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402
import memoria as MEM  # noqa: E402
import teto_recuperacao as TETO  # noqa: E402
from test_v2314 import Cliente, LINHAS, BASE_REC, MEM_OK, _codigos, _achado  # noqa: E402


class TestDeducaoDupla(unittest.TestCase):
    """Alto 1: o F100 descontado em deducoes e de novo em aproveitamento saía duas vezes."""

    def tearDown(self):
        self.cli.limpar()

    def _f100(self):
        b = self.cli.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'
        pd.DataFrame([{'competencia': '2024-12', 'IND_OPER': '0', 'DT_OPER': pd.Timestamp('2024-12-10'), 'CST_PIS': '50',
                       'VL_BC_PIS': 3000.0, 'VL_PIS': 49.5, 'VL_COFINS': 228.0, 'NAT_BC_CRED': '04', 'COD_CTA': '4'}]
                     ).to_parquet(b / 'F100.parquet')

    def test_deducoes_do_registrar_valem_como_conciliacao(self):
        rec = BASE_REC.replace('MEMORIA', MEM_OK[:-1] + ', "cruzamento_efd": {"F100": {"tratamento": "deduzido"}}}') \
            .replace('exclusoes=[]', 'exclusoes=[], deducoes=[{"motivo": "crédito já tomado no F100 de 12/2024", '
                     '"fonte": "x.xlsx", "competencias": ["2024-01"], "condicao": "F100", "pis": 49.5, "cofins": 228.0}]')
        self.cli = Cliente(LINHAS, rec)
        self._f100()
        self.assertNotIn('CRUZAMENTO_EFD_PENDENTE', _codigos(self.cli.rodar().achados[0]))

    def test_dupla_deducao_reprova(self):
        rec = BASE_REC.replace('MEMORIA', MEM_OK[:-1] + (
            ', "aproveitamento": [{"tipo": "escriturado", "descricao": "F100 12/2024", "fonte": "x.xlsx", "valor": 277.5}], '
            '"cruzamento_efd": {"F100": {"tratamento": "deduzido"}}}')) \
            .replace('exclusoes=[]', 'exclusoes=[], deducoes=[{"motivo": "crédito já tomado no F100 de 12/2024", '
                     '"fonte": "x.xlsx", "competencias": ["2024-01"], "condicao": "F100", "pis": 49.5, "cofins": 228.0}]')
        self.cli = Cliente(LINHAS, rec)
        self._f100()
        self.assertIn('APROVEITAMENTO_DUPLICADO', _codigos(self.cli.rodar().achados[0]))

    def test_deducao_acima_do_credito_do_f100_reprova(self):
        rec = BASE_REC.replace('MEMORIA', MEM_OK[:-1] + (
            ', "aproveitamento": [{"tipo": "escriturado", "descricao": "F100 12/2024", "fonte": "x.xlsx", "valor": 400.0}], '
            '"cruzamento_efd": {"F100": {"tratamento": "deduzido"}}}'))
        self.cli = Cliente(LINHAS, rec)
        self._f100()
        self.assertIn('APROVEITAMENTO_INVALIDO', _codigos(self.cli.rodar().achados[0]))


class TestMemoriaDigitada(unittest.TestCase):
    """Alto 6: constante como fórmula, fonte inexistente e tolerância sem limite passavam."""

    def tearDown(self):
        self.cli.limpar()

    def test_coluna_derivada_constante_reprova(self):
        m = MEM_OK.replace('"[Vlr Documento]*{fator}"', '"5000"')
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', m).replace('* 0.8448', '* 0 + 5000'))
        self.assertIn('MEMORIA_CONSTANTE', _codigos(self.cli.rodar().achados[0]))

    def test_parametro_com_fonte_inexistente_reprova(self):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK.replace('"x.xlsx"', '"inventado.pdf"')))
        self.assertIn('MEMORIA_PARAMETRO_SEM_FONTE', _codigos(self.cli.rodar().achados[0]))

    def test_controle_com_fonte_inexistente_ou_tolerancia_enorme_reprova(self):
        ctl = (', "controles": [{"descricao": "M105", "fonte": "nao_existe.pdf", "valor": 1.0, "compara": "bruto", '
               '"relacao": "=", "tolerancia": 1000000}]}')
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK[:-1] + ctl))
        msgs = [p['mensagem'] for p in self.cli.rodar().achados[0]['memoria']['problemas']]
        self.assertTrue(any('não está no acervo' in m for m in msgs), msgs)
        self.assertTrue(any('tolerância' in m for m in msgs), msgs)

    def test_celula_de_formula_digitada_reprova(self):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK))
        a = self.cli.rodar().achados[0]
        arq = Path(a['memoria']['pasta']['arquivo'])
        wb = openpyxl.load_workbook(arq)
        ws = wb['Memoria']
        cab = next(r for r in range(1, 60) if str(ws.cell(r, 1).value) == 'Linha na fonte')
        col = next(k for k in range(1, 30) if str(ws.cell(cab, k).value or '').startswith('_t_base'))
        ws.cell(cab + 1, col, 999.0)
        wb.save(arq)
        self.assertTrue(any('digitadas' in m for m in MEM.conferir_pasta(arq, a['valor'])))


class TestTeto(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        d = self.raiz / '1. Documentos' / 'Dados'
        d.mkdir(parents=True)
        (d / 'debitos_quitacao.json').write_text(json.dumps({'linhas': [
            {'pa': '2024-03', 'codigo': '6912', 'tributo': 'PIS', 'pago': 1000.0}]}), encoding='utf-8')
        (d / 'darfs.json').write_text(json.dumps({'darfs': [
            {'pa': '15/03/2024', 'composicao': [{'codigo': '5856', 'principal': 4000.0}]}]}), encoding='utf-8')

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def c(self, trib, v):
        return {'tributo': trib, 'competencia': '2024-03', 'estabelecimento': '', 'origem': '', 'valor': v, 'pago_declarado': None}

    def test_parcial_soma_e_abate_o_ajuste(self):
        """Alto 2: A e B pedem 600 cada, parcial de 100, contra 1.000 pagos: o pedido real é 1.100."""
        a = _achado('A', 600, [self.c('PIS', 600)], sobre=[{'id': 'B', 'tipo': 'parcial', 'valor_ajuste': 100.0}], arq='a')
        b = _achado('B', 600, [self.c('PIS', 600)], arq='b')
        self.assertTrue(any(e.startswith('TETO_RECUPERACAO_EXCEDIDO') for e in TETO.controles([a, b], self.raiz)))
        a['apresentacao']['sobreposicao'] = [{'id': 'B', 'tipo': 'parcial', 'valor_ajuste': 200.0}]
        self.assertEqual(TETO.controles([a, b], self.raiz), [])

    def test_darfs_completa_o_tributo_que_a_quitacao_nao_tem(self):
        """Médio 9: a quitação só traz PIS; a COFINS vem do darfs.json."""
        a = _achado('A', 3000, [self.c('COFINS', 3000)], arq='a')
        self.assertEqual(TETO.controles([a], self.raiz), [])

    def test_pis_cofins_junto_em_valor_coluna_reprova(self):
        """Alto 3: o consumo "PIS/COFINS" nunca encontra o DARF."""
        lin = pd.DataFrame([{'_competencia': '2024-03', 'v': 10.0}])
        _, p = MEM.consumo('A', {'valor_coluna': 'v'}, lin, {'natureza': 'repeticao_indebito', 'tributo': 'PIS/COFINS'})
        self.assertTrue(any(c == 'MEMORIA_RECUPERACAO_AUSENTE' and 'junta tributos' in m for c, m in p))


class TestAvaliadorComoExcel(unittest.TestCase):
    """Médio 7: MIN/MAX com vazio, texto × número e SE avaliando os dois ramos."""

    def _pasta(self, formula, valores):
        d = Path(tempfile.mkdtemp())
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Memoria'
        for cel, v in valores.items():
            ws[cel] = v
        ws['C6'] = formula
        wb.save(d / 'm.xlsx')
        return d / 'm.xlsx'

    def test_min_ignora_vazio(self):
        self.assertEqual(MEM.avaliar_pasta(self._pasta('=MIN(A10,5)', {}))['valor'], 5.0)

    def test_texto_nao_e_igual_a_numero(self):
        self.assertIs(MEM._cmp('=', '50', 50), False)
        self.assertIs(MEM._cmp('>', '50', 50), True)

    def test_se_so_avalia_o_ramo_escolhido(self):
        f = self._pasta('=IF(A10="N/D",0,A10*2)', {'A10': 'N/D'})
        self.assertEqual(MEM.avaliar_pasta(f)['valor'], 0.0)


class TestRegrasContabeis(unittest.TestCase):
    def tearDown(self):
        self.cli.limpar()

    def test_multa_so_pela_descricao_nos_anos_do_achado(self):
        """Médio 11: conta que é multa só em 2024 não acusa achado de 2022-2023."""
        linhas = [{'Período': f'{a}-03', 'Documento': str(a), 'Vlr Documento': 500.0, 'Conta': '421020034', 'Histórico': 'PEDAGIO'}
                  for a in (2022, 2023)]
        self.cli = Cliente(linhas, BASE_REC.replace('MEMORIA', MEM_OK))
        e = self.cli.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'ecd'
        e.mkdir(parents=True)
        pd.DataFrame([{'competencia': f'{a}-01', 'COD_CTA': '421020034', 'CTA': 'PEDAGIOS (ADM)' if a < 2024 else 'MULTAS'}
                      for a in (2022, 2023, 2024)]).to_parquet(e / 'I050.parquet')
        self.assertNotIn('CREDITO_SOBRE_MULTA', _codigos(self.cli.rodar().achados[0]))


class TestEmailImpedida(unittest.TestCase):
    """Alto 5: hipótese juridicamente impedida não leva "Ajuizar até"."""

    def test_impedida_em_bloco_proprio_sem_ajuizar(self):
        sys.path.insert(0, str(AQUI.parent.parent / 'email-diagnostico-tributario-fiscal' / 'scripts'))
        import conclusao_email as CONC
        it = {'id': 'O14A', 'titulo': 'Adubo', 'classe': 'estimada', 'natureza': 'nao_pacificado', 'vias': ['acao_judicial'],
              'valor': 10.0, 'impedida': True, 'prescricao': {'data_limite': '2027-01-31'}}
        g, _ = CONC.classificar(it, None)
        self.assertEqual(g, CONC.IMPEDIDA)
        self.assertNotIn('Ajuizar', CONC.o_que_falta(g, it, None, {}))


if __name__ == '__main__':
    unittest.main()
