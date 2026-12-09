"""2.3.14: memória de cálculo reproduzível, recuperável e teto de recuperação (reprovação da caso de referência e cotejo da
CLIENTE_910 119, 28/11/2026). Os casos reais são lidos só para leitura e o teste pula quando a pasta não existe."""
import json
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import pandas as pd  # noqa: E402
import openpyxl  # noqa: E402
import memoria as MEM  # noqa: E402
import teto_recuperacao as TETO  # noqa: E402

B112 = (Path(__file__).resolve().parent / '_acervos' / '112')
PAC112 = B112 / '2. Diagnóstico' / '_Análise das consultas' / 'Execucoes PF' / 'diagnosticos' / '20261128T004839Z-561ffef0dc29'
CLIENTE_910 = (Path(__file__).resolve().parent / '_acervos' / '119')


class Cliente:
    """Pasta de cliente mínima: uma consulta 012 (Base, Período) e a especificação apontando para um recorte."""

    def __init__(self, linhas, recorte, extra_spec=None):
        self.raiz = Path(tempfile.mkdtemp(prefix='cli2314_'))
        d = self.raiz / '2. Diagnóstico'
        d.mkdir(parents=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Base'
        cab = list(linhas[0].keys())
        ws.append(cab)
        for l in linhas:
            ws.append([l[c] for c in cab])
        wb.save(d / '012 - Energia.xlsx')
        (d / 'recortes.py').write_text(recorte, encoding='utf-8')
        spec = {'versao': 1, 'saida': '2. Diagnóstico/_Análise das consultas/Execucoes', 'recortes': '2. Diagnóstico/recortes.py',
                'data_analise': '2026-11-28',
                'consultas': {'012': {'arquivo': '2. Diagnóstico/012 - *.xlsx', 'aba_base': 'Base', 'coluna_periodo': 'Período'}}}
        spec.update(extra_spec or {})
        self.spec = self.raiz / 'especificacao.json'
        self.spec.write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
        (self.raiz / 'x.xlsx').write_bytes(b'')        # fonte de parâmetro
        efd = self.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'
        efd.mkdir(parents=True)
        pd.DataFrame([{'competencia': '2024-01'}]).to_parquet(efd / '0000.parquet')   # EFD-Contribuições extraída

    def rodar(self):
        from levantamento import Contexto, executar_recortes
        ctx = Contexto(self.spec)
        executar_recortes(ctx)
        return ctx

    def limpar(self):
        shutil.rmtree(self.raiz, ignore_errors=True)


LINHAS = [{'Período': f'2024-{m:02d}', 'Documento': str(100 + m), 'Vlr Documento': 1000.0 * m, 'Histórico': 'CONTA DE ENERGIA'}
          for m in range(1, 7)]
BASE_REC = '''
def levantar(ctx):
    df = ctx.consulta("012")
    linhas = df.copy()
    linhas["_t_base"] = linhas["Vlr Documento"] * 0.8448
    ctx.registrar(id="O1", tipo="Oportunidade", consulta="012", linhas=linhas, filtros={"Tipo": "energia"}, exclusoes=[],
                  calculo={"descricao": "valor × 84,48% × 9,25%", "base_coluna": "_t_base", "aliquota_pis": 0.0165,
                           "aliquota_cofins": 0.076, MEMORIA},
                  decisao="pendente", bloco_m={"status": "nao_aplicavel", "fonte": "x"},
                  apresentacao={"classe": "estimada", "grau": "Médio", "titulo": "Energia", "periodo": "2024",
                                "premissa": "p", "pendencia": "q", "documentos": [{"documento": "NF", "conferir": "ICMS"}],
                                "catalogo": "item"})
'''
MEM_OK = ('"memoria": {"colunas": {"_t_base": "[Vlr Documento]*{fator}"}, "parametros": {"fator": {"valor": 0.8448, '
          '"tipo": "dado_da_empresa", "fonte": "x.xlsx", "como": "medido"}}, "recuperacao": {"natureza": "credito_escritural"}}')


def _codigos(achado):
    return [p['codigo'] for p in (achado.get('memoria') or {}).get('problemas') or []]


class TestExpressao(unittest.TestCase):
    def test_python_e_excel_dao_o_mesmo(self):
        """A mesma árvore avaliada em Python e escrita como fórmula: o recálculo da pasta dá o mesmo número."""
        random.seed(7)
        exprs = ['[a]*{f}+[b]', 'SE([c]="X",[a],[b]*2)', 'MAX([a]-[b],0)*{f}', 'ARRED([a]/3,2)+ABS(-[b])', '[a]^2/([b]+1)']
        for e in exprs:
            arv = MEM.analisar(e)
            regs = [{'a': random.uniform(0, 1000), 'b': random.uniform(0, 100), 'c': random.choice('XY')} for _ in range(5)]
            esperado = round(sum(MEM.avaliar(arv, r, {'f': 0.37}) for r in regs), 2)
            d = Path(tempfile.mkdtemp())
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = 'Memoria'
            ws['C1'] = 0.37
            for i, r in enumerate(regs, 8):
                ws.cell(i, 1, r['a'])
                ws.cell(i, 2, r['b'])
                ws.cell(i, 3, r['c'])
                ref = {'a': f'A{i}', 'b': f'B{i}', 'c': f'C{i}'}
                ws.cell(i, 4, '=' + MEM.excel(arv, lambda n, ref=ref: ref[n], lambda n: '$C$1'))
            ws['C6'] = f'=ROUND(SUM(D8:D{7 + len(regs)}),2)'
            wb.save(d / 'm.xlsx')
            self.assertAlmostEqual(MEM.avaliar_pasta(d / 'm.xlsx')['valor'], esperado, places=2, msg=e)
            shutil.rmtree(d, ignore_errors=True)

    def test_funcao_desconhecida_reprova(self):
        with self.assertRaises(MEM.ErroExpressao):
            MEM.analisar('PROCV([a])')


class TestRegistro(unittest.TestCase):
    def tearDown(self):
        getattr(self, 'cli', None) and self.cli.limpar()

    def test_memoria_reproduz_e_pasta_reconstroi(self):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK))
        a = self.cli.rodar().achados[0]
        self.assertEqual(_codigos(a), [])
        pasta = a['memoria']['pasta']
        self.assertAlmostEqual(pasta['valor_formula'], a['valor'], places=2)
        self.assertEqual(MEM.conferir_pasta(pasta['arquivo'], a['valor']), [])

    def test_coluna_calculada_sem_formula_reprova(self):
        """Caso caso de referência (O13E): _t13_base calculada no pandas, evidência só com a extração e o valor digitado."""
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', '"memoria": {"recuperacao": {"natureza": "credito_escritural"}}'))
        a = self.cli.rodar().achados[0]
        self.assertIn('MEMORIA_COLUNA_SEM_FORMULA', _codigos(a))

    def test_formula_que_nao_reproduz_reprova(self):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK.replace('*{fator}', '*0.9')))
        self.assertIn('MEMORIA_DIVERGENTE', _codigos(self.cli.rodar().achados[0]))

    def test_oportunidade_sem_natureza_de_recuperacao_reprova(self):
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK.replace(', "recuperacao": {"natureza": "credito_escritural"}', '')))
        self.assertIn('MEMORIA_RECUPERACAO_AUSENTE', _codigos(self.cli.rodar().achados[0]))

    def test_aproveitamento_sai_do_liquido_e_exige_fonte(self):
        aprov = (', "aproveitamento": [{"tipo": "escriturado", "descricao": "F100 12/2024", "fonte": "x.xlsx", "valor": 100.0}]}')
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK[:-1] + aprov))
        a = self.cli.rodar().achados[0]
        bruto = round(sum(l['Vlr Documento'] for l in LINHAS) * 0.8448 * 0.0925, 2)
        self.assertAlmostEqual(a['valor'], round(bruto - 100.0, 2), places=2)
        self.assertEqual(MEM.conferir_pasta(a['memoria']['pasta']['arquivo'], a['valor']), [])
        self.cli.limpar()
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK[:-1] + aprov.replace('x.xlsx', 'nao_existe.pdf')))
        self.assertIn('APROVEITAMENTO_SEM_FONTE', _codigos(self.cli.rodar().achados[0]))

    def test_f100_ja_tomado_exige_conciliacao(self):
        """Caso caso de referência: crédito extemporâneo já apropriado no F100 de 12/2024 contado de novo como oportunidade."""
        self.cli = Cliente(LINHAS, BASE_REC.replace('MEMORIA', MEM_OK))
        b = self.cli.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'
        b.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([{'competencia': '2024-12', 'IND_OPER': '0', 'DT_OPER': pd.Timestamp('2024-03-10'), 'CST_PIS': '50',
                       'VL_BC_PIS': 3000.0, 'VL_PIS': 49.5, 'VL_COFINS': 228.0, 'NAT_BC_CRED': '04', 'COD_CTA': '411030015'}]
                     ).to_parquet(b / 'F100.parquet')
        a = self.cli.rodar().achados[0]
        self.assertIn('CRUZAMENTO_EFD_PENDENTE', _codigos(a))
        self.assertEqual(a['memoria']['cruzamento_efd']['registros']['F100']['base'], 3000.0)
        (self.cli.raiz / '2. Diagnóstico' / 'recortes.py').write_text(BASE_REC.replace('MEMORIA', MEM_OK[:-1] + (
            ', "aproveitamento": [{"tipo": "escriturado", "descricao": "crédito do F100 de 12/2024", "fonte": "x.xlsx", '
            '"valor": 277.5}], "cruzamento_efd": {"F100": {"tratamento": "deduzido"}}}')), encoding='utf-8')
        self.assertNotIn('CRUZAMENTO_EFD_PENDENTE', _codigos(self.cli.rodar().achados[0]))

    def test_conta_com_outro_sentido_em_outro_ano(self):
        """Caso caso de referência: a 421020034 era pedágio até 2023 e multa de trânsito em 2024-2025 (O21PED)."""
        linhas = [{'Período': f'{a}-03', 'Documento': str(a), 'Vlr Documento': 500.0, 'Conta': '421020034', 'Histórico': 'LANC'}
                  for a in (2023, 2024)]
        self.cli = Cliente(linhas, BASE_REC.replace('MEMORIA', MEM_OK).replace('"2026-11-28"', '"2026-11-28"'))
        e = self.cli.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'ecd'
        e.mkdir(parents=True)
        (e.parent / 'efd_contrib').mkdir(exist_ok=True)
        pd.DataFrame([{'competencia': '2023-01', 'COD_CTA': '421020034', 'CTA': 'PEDAGIOS (ADM)'},
                      {'competencia': '2024-01', 'COD_CTA': '421020034', 'CTA': 'MULTAS DE TRANSITO'}]).to_parquet(e / 'I050.parquet')
        cods = _codigos(self.cli.rodar().achados[0])
        self.assertIn('CONTA_SENTIDO_DIFERENTE', cods)
        self.assertIn('CREDITO_SOBRE_MULTA', cods)

    def test_folha_somada_sem_estorno(self):
        """Caso caso de referência (R25): folha da ECD somada pelos débitos, sem os estornos."""
        linhas = ([{'Período': '2024-01', 'Documento': str(i), 'Valor': 1000.0, 'Conta': '311', 'IND_DC': 'D', 'Histórico': 'FOLHA'}
                   for i in range(3)] + [{'Período': '2024-01', 'Documento': 'e', 'Valor': 800.0, 'Conta': '311', 'IND_DC': 'C',
                                          'Histórico': 'ESTORNO'}])
        rec = '''
def levantar(ctx):
    df = ctx.consulta("012")
    deb = df[df["IND_DC"] == "D"]
    ctx.registrar(id="R1", tipo="Risco", consulta="012", linhas=deb, filtros={"D": "débitos"}, exclusoes=[],
                  calculo={"descricao": "folha", "valor_coluna": "Valor"}, decisao="pendente",
                  bloco_m={"status": "nao_aplicavel", "fonte": "x"},
                  apresentacao={"classe": "estimada", "grau": "Médio", "titulo": "Folha", "periodo": "2024",
                                "premissa": "p", "pendencia": "q", "documentos": [{"documento": "GFIP", "conferir": "base"}],
                                "catalogo": "item"})
'''
        self.cli = Cliente(linhas, rec)
        (self.cli.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib').mkdir(parents=True, exist_ok=True)
        self.assertIn('CONTABIL_SEM_ESTORNO', _codigos(self.cli.rodar().achados[0]))

    def test_excluidos_levam_o_motivo_por_linha(self):
        rec = BASE_REC.replace('linhas = df.copy()', 'fora = df[df["Documento"] == "101"]\n    linhas = df.drop(fora.index).copy()') \
            .replace('exclusoes=[]', 'exclusoes=[("documento cancelado", fora)]').replace('MEMORIA', MEM_OK)
        self.cli = Cliente(LINHAS, rec)
        ctx = self.cli.rodar()
        ws = openpyxl.load_workbook(ctx.saida / 'bases' / 'O1_excluidos.xlsx')['Base']
        self.assertEqual([c.value for c in ws[1]][:2], ['Motivo da exclusão', 'Linha na fonte'])
        self.assertEqual(ws['A2'].value, 'documento cancelado')


def _achado(i, valor, consumo, natureza='repeticao_indebito', sobre=None, linhas=(2,), arq='a.xlsx'):
    return {'id': i, 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': valor, 'fonte': {'arquivo': arq},
            'linhas_origem': list(linhas), 'apresentacao': {'classe': 'estimada', 'sobreposicao': sobre or []},
            'memoria': {'recuperacao': {'natureza': natureza}, 'consumo': consumo, 'problemas': []}}


class TestTeto(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        d = self.raiz / '1. Documentos' / 'Dados'
        d.mkdir(parents=True)
        (d / 'debitos_quitacao.json').write_text(json.dumps({'linhas': [
            {'pa': '2022-01', 'codigo': '6912', 'tributo': 'PIS', 'pago': 1000.0},
            {'pa': '2022-01', 'codigo': '5856', 'tributo': 'COFINS', 'pago': 4600.0}]}), encoding='utf-8')

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def c(self, trib, v):
        return {'tributo': trib, 'competencia': '2022-01', 'estabelecimento': '', 'origem': '', 'valor': v, 'pago_declarado': None}

    def test_mesmo_darf_em_tres_teses_reprova(self):
        """Caso CLIENTE_910 119: T10, T13 e O11_SALDO pediram os mesmos DARF de PIS/COFINS como "complementares"."""
        comp = [{'id': 'T13', 'tipo': 'complementares'}]
        ach = [_achado('T10', 3000, [self.c('COFINS', 3000)], sobre=comp, arq='a'),
               _achado('T13', 2500, [self.c('COFINS', 2500)], arq='b'),
               _achado('O11', 900, [self.c('PIS', 900)], arq='c')]
        erros = TETO.controles(ach, self.raiz)
        self.assertTrue(any(e.startswith('TETO_RECUPERACAO_EXCEDIDO: T10: COFINS 2022-01') for e in erros), erros)
        self.assertFalse(any('PIS 2022-01' in e for e in erros))

    def test_alternativas_contam_pelo_maior(self):
        ach = [_achado('T10', 3000, [self.c('COFINS', 3000)], sobre=[{'id': 'T13', 'tipo': 'alternativas'}], arq='a'),
               _achado('T13', 2500, [self.c('COFINS', 2500)], arq='b')]
        self.assertEqual(TETO.controles(ach, self.raiz), [])

    def test_credito_escritural_nao_passa_pelo_teto_de_pagamento(self):
        ach = [_achado('O1', 9000, [self.c('COFINS', 9000)], natureza='credito_escritural', arq='a')]
        self.assertEqual(TETO.controles(ach, self.raiz), [])

    def test_indebito_sem_pagamento_reprova(self):
        ach = [_achado('T1', 50, [dict(self.c('IRPJ', 50), competencia='2023-03')])]
        self.assertTrue(any(e.startswith('TETO_SEM_PAGAMENTO: T1') for e in TETO.controles(ach, self.raiz)))

    def test_mesmas_linhas_mesmo_tributo_sem_sobreposicao(self):
        ach = [_achado('O1', 10, [self.c('PIS', 10)], natureza='credito_escritural', linhas=(2, 3)),
               _achado('O2', 10, [self.c('PIS', 10)], natureza='credito_escritural', linhas=(3, 4))]
        self.assertTrue(any(e.startswith('SOBREPOSICAO_NAO_DECLARADA: O1') for e in TETO.controles(ach, self.raiz)))
        # partes distintas do mesmo documento (base sem ICMS × parcela do ICMS) declaradas como complementares: ok
        ach[0]['apresentacao']['sobreposicao'] = [{'id': 'O2', 'tipo': 'complementares'}]
        self.assertEqual(TETO.controles(ach, self.raiz), [])

    @unittest.skipUnless((CLIENTE_910 / '1. Documentos' / 'Dados' / 'debitos_quitacao.json').is_file(), 'acervo da CLIENTE_910 indisponível')
    def test_pagamentos_reais_da_mix(self):
        pag = TETO.pagamentos(CLIENTE_910)
        pis = sum(v['pago'] for (t, c), v in pag.items() if t == 'PIS')
        cof = sum(v['pago'] for (t, c), v in pag.items() if t == 'COFINS')
        self.assertGreater(pis + cof, 1_000_000)


class TestPagamentosPorGrupo(unittest.TestCase):
    """Caso CLIENTE_910 119: o indício único de DARF acima do débito foi fechado por um achado de PIS/COFINS e o DARF de IRPJ/CSLL
    sem débito declarado (04/2026, R$ 20.529,66) ficou omitido. Cada grupo de tributo vira indício próprio."""

    def test_grupos(self):
        from rotinas import pagamentos as P
        self.assertEqual([P._grupo(c, t) for c, t in (('6912', 'PIS'), ('3373', 'IRPJ'), ('6012', 'CSLL'), ('1082', 'CP segurados'),
                                                      ('0561', 'IRRF trabalho'), ('2203', '2203'))],
                         ['PISCOFINS', 'IRPJCSLL', 'IRPJCSLL', 'PREV', 'IRRF', 'OUTROS'])

    @unittest.skipUnless((CLIENTE_910 / '1. Documentos' / 'Dados' / 'debitos_quitacao.json').is_file(), 'acervo da CLIENTE_910 indisponível')
    def test_darf_irpj_csll_sem_debito_da_mix_tem_indicio_proprio(self):
        from rotinas import pagamentos as P
        dq = json.loads((CLIENTE_910 / '1. Documentos' / 'Dados' / 'debitos_quitacao.json').read_text(encoding='utf-8'))['linhas']
        x = [l for l in dq if l['pa'] == '2026-04' and P._grupo(l['codigo'], l.get('tributo')) == 'IRPJCSLL'
             and float(l.get('declarado') or 0) == 0]
        self.assertAlmostEqual(sum(float(l['pago']) for l in x), 20529.66, places=2)


class TestDevolucaoCompra(unittest.TestCase):
    """Caso CLIENTE_910 119: devolução de compra de item creditado na entrada sem estorno no M110/M510."""

    def _con(self, estorno):
        import duckdb
        con = duckdb.connect()
        con.execute('CREATE TABLE catalogo(view VARCHAR)')
        con.execute("INSERT INTO catalogo VALUES ('efd_contrib_c170'), ('efd_contrib_m110')")
        con.execute('CREATE TABLE efd_contrib_c170(competencia VARCHAR, COD_ITEM VARCHAR, CFOP VARCHAR, CST_PIS VARCHAR, '
                    'VL_ITEM DOUBLE, VL_DESC DOUBLE, ALIQ_PIS DOUBLE, ALIQ_COFINS DOUBLE, arquivo VARCHAR, linha INTEGER)')
        con.execute("INSERT INTO efd_contrib_c170 VALUES ('2024-01','A','1102','50',1000,0,1.65,7.6,'f',1),"
                    "('2024-02','A','5202','49',1000,0,0,0,'f',2),('2024-02','B','5202','49',500,0,0,0,'f',3),"
                    "('2024-01','B','1102','70',500,0,0,0,'f',4)")
        con.execute('CREATE TABLE efd_contrib_m110(arquivo VARCHAR, linha INTEGER, competencia VARCHAR, campos VARCHAR[])')
        if estorno:
            con.execute("INSERT INTO efd_contrib_m110 VALUES ('f', 9, '2024-02', ['0', '92.5', '06', '', 'estorno', ''])")
        return con

    def _rodar(self, estorno):
        from rotinas import devolucao_compra as D
        from rotinas import _comum as c
        orig = D.c.gravar
        D.c.gravar = lambda ctx, papel, *a, **k: papel
        try:
            import datetime
            return D.executar('.', {'con': self._con(estorno), 'base': Path('.'), 'hoje': datetime.date(2026, 11, 28),
                                    'manifesto': {}, 'cliente': None})
        finally:
            D.c.gravar = orig

    def test_sem_estorno_vira_indicio(self):
        p = self._rodar(False)
        self.assertEqual(p['estado'], 'com_indicio')
        self.assertAlmostEqual(p['indicios'][0]['valor_referencia'], 92.5, places=2)   # só o item A tinha crédito

    def test_com_estorno_no_m110_nao_acusa(self):
        self.assertEqual(self._rodar(True)['estado'], 'sem_ocorrencia')


class TestClasseEBusca(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        (self.raiz / '1. Documentos').mkdir()

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def test_a_apurar_exige_busca_e_a_busca_nao_pode_achar(self):
        a = {'id': 'O9', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': None, 'memoria': {'problemas': []},
             'apresentacao': {'classe': 'a_apurar'}}
        self.assertTrue(any(e.startswith('A_APURAR_SEM_BUSCA: O9') for e in MEM.controles([a], self.raiz, {})))
        a['apresentacao']['busca'] = {'documento': 'DU-E', 'padroes': ['*DU-E*'], 'pastas': ['1. Documentos']}
        self.assertEqual(MEM.controles([a], self.raiz, {}), [])
        (self.raiz / '1. Documentos' / 'lote DU-E 2024.pdf').write_bytes(b'%PDF')
        self.assertTrue(any('encontra 1 arquivo' in e for e in MEM.controles([a], self.raiz, {})))

    def test_confirmada_com_parametro_setorial_reprova(self):
        a = {'id': 'O1', 'tipo': 'Oportunidade', 'status': 'aprovado', 'valor': 10.0, 'apresentacao': {'classe': 'confirmada'},
             'memoria': {'problemas': [], 'bruto': 10.0, 'liquido': 10.0, 'controles': [],
                         'parametros': {'rat': {'valor': 0.01, 'tipo': 'parametro_setorial'}}}}
        erros = MEM.controles([a], self.raiz, {})
        self.assertTrue(any(e.startswith('CONFIRMADA_COM_PREMISSA_ESTIMADA: O1') for e in erros))
        self.assertTrue(any(e.startswith('CONFIRMADA_SEM_CONTROLE: O1') for e in erros))

    def test_controle_divergente(self):
        a = {'id': 'O1', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 10.0, 'apresentacao': {'classe': 'estimada'},
             'memoria': {'problemas': [], 'bruto': 10.0, 'liquido': 10.0,
                         'controles': [{'descricao': 'M105', 'fonte': 'm', 'valor': 5.0, 'compara': 'bruto', 'relacao': '<='}]}}
        self.assertTrue(any(e.startswith('CONTROLE_DIVERGENTE: O1') for e in MEM.controles([a], self.raiz, {})))


@unittest.skipUnless((PAC112 / 'achados.json').is_file(), 'pacote da caso de referência indisponível')
class TestRegressao112(unittest.TestCase):
    """A entrega reprovada pelo Diego (pacote 20261128T004839Z-561ffef0dc29) é rejeitada pelos critérios novos."""

    def test_pacote_reprovado_e_rejeitado(self):
        reg = json.loads((PAC112 / 'achados.json').read_text(encoding='utf-8'))
        com_valor = [a for a in reg['achados'] if a.get('valor') is not None and a['status'] != 'cancelado']
        erros = MEM.controles(reg['achados'], B112, {})
        sem_mem = [e for e in erros if e.startswith('MEMORIA_AUSENTE')]
        self.assertEqual(len(sem_mem), len(com_valor))
        prob, _ = MEM.conferir_pacote(PAC112)
        self.assertEqual(len(prob), len(com_valor))

    def test_montagem_recusa_evidencia_sem_memoria(self):
        import montagem_spec as MS
        with self.assertRaisesRegex(ValueError, 'EVIDENCIA_SEM_MEMORIA'):
            MS._memoria_conferida('O13A', None, None, 720085.12, PAC112)


class TestMontagem(unittest.TestCase):
    def test_grade_sem_confirmadas_explica_o_zero(self):
        import montagem_spec as MS
        pend = [{'id': 'O1', 'tipo': 'Oportunidade', 'grupo': 'estimada_pacificada', 'valor': 24493.43},
                {'id': 'O2', 'tipo': 'Oportunidade', 'grupo': 'a_apurar', 'valor': None},
                {'id': 'R1', 'tipo': 'Risco', 'grupo': 'risco', 'valor': 577640.98}]
        t = MS.textos_sem_itens(pend)
        self.assertIn('Nenhuma oportunidade confirmada', t['Oportunidade'])
        self.assertIn('R$ 24.493,43', t['Oportunidade'])
        self.assertIn('1 a apurar', t['Oportunidade'])
        self.assertIn('Nenhum risco confirmado', t['Risco'])

    def test_memoria_alterada_depois_do_motor_recusa(self):
        import montagem_spec as MS
        d = Path(tempfile.mkdtemp())
        (d / 'bases').mkdir()
        (d / 'bases' / 'O1_memoria.xlsx').write_bytes(b'x')
        with self.assertRaisesRegex(ValueError, 'diferente'):
            MS._memoria_conferida('O1', 'bases/O1_memoria.xlsx', '0' * 64, 1.0, d)
        shutil.rmtree(d, ignore_errors=True)

    @unittest.skipUnless((CLIENTE_910 / '1. Documentos' / 'Dados' / 'situacao_fiscal.json').is_file(), 'acervo da CLIENTE_910 indisponível')
    def test_cabecalho_com_dado_do_acervo(self):
        import cabecalho_sumario as CAB
        c = CAB.calcular(CLIENTE_910)
        self.assertIn('4644-3/01', c['B3'])
        self.assertNotIn('—  —', c['B5'])
        self.assertNotIn('aproximadamente — por mês', c['B7'])


if __name__ == '__main__':
    unittest.main()
