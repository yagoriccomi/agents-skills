"""P0-13: auditoria tributária independente no 92 (gate determinístico) e correção dirigida com limite de duas rodadas.

Os casos espelham as falhas que a investigação do 92/93 achou na 449 e na 453: "sustentado" com condição admitida,
valor aceito sem reconstrução, fonte citada sem ter sido aberta e papel da frente usado como prova."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import auditoria as AUD  # noqa: E402
import controles_deterministicos as CD  # noqa: E402

CH = {k: 'ok' for k in AUD.CHECAGENS}


def achado(i='T15_IPI', valor=13259.11, classe='estimada'):
    return {'id': i, 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': valor, 'apresentacao': {'classe': classe}}


def item(i='T15_IPI', r=13259.11, veredito='confirmado', fonte='1. Documentos/Xml/nfe.xml', **kw):
    x = {'id': i, 'valor_apresentado': 13259.11, 'valor_reconstruido': r, 'classe_apresentada': 'estimada',
         'classe_correta': 'estimada', 'checagens': dict(CH), 'condicao_nao_provada': None,
         'fatos': [{'fonte': fonte, 'registro_ou_aba': 'IPI destacado', 'filtro': '02/2023', 'valor': r}],
         'veredito': veredito, 'rv': None, 'motivo': 'reconstruído pelo XML das notas de sacaria de 02/2023'}
    x.update(kw)
    return x


class TestGateAuditoria(unittest.TestCase):
    def setUp(self):
        self.cli = Path(tempfile.mkdtemp())
        (self.cli / '1. Documentos' / 'Xml').mkdir(parents=True)
        (self.cli / '1. Documentos' / 'Xml' / 'nfe.xml').write_text('<x/>', encoding='utf-8')
        p = self.cli / '2. Diagnóstico' / '.scratch' / 'diagnostico' / 'saidas' / '15' / 'papeis'
        p.mkdir(parents=True)
        (p / 'AP_ipi.xlsx').write_text('x', encoding='utf-8')

    def tearDown(self):
        shutil.rmtree(self.cli, ignore_errors=True)

    def res(self, *itens, aus=None):
        return {'dominio': 'ICMSIPI', 'achados': list(itens),
                'ausencias': aus if aus is not None else [{'frente': '14', 'tema': 'ICMS isento', 'fonte': 'C190',
                                                           'conclusao': 'sem crédito mantido', 'valor_estimado': 0}]}

    def test_confirmado_coerente_com_fonte_aberta_passa(self):
        self.assertEqual(AUD.conferir(self.cli, [achado()], self.res(item()), {'nfe.xml'}), [])

    def test_condicao_admitida_nao_pode_ser_confirmada(self):
        # 449 T15: "a parcela pode ser bem menor"; 92 deu "sustentado"
        x = item(condicao_nao_provada='estabelecimento não industrial em 02/2023; sacaria aplicada em milho')
        f = AUD.conferir(self.cli, [achado()], self.res(x), {'nfe.xml'})
        self.assertTrue(any('AUDITORIA_INCOERENTE' in m for m in f), f)
        ok = item(condicao_nao_provada='estabelecimento não industrial em 02/2023', veredito='condicionar', rv='RV-A201')
        self.assertEqual(AUD.conferir(self.cli, [achado()], self.res(ok), {'nfe.xml'}), [])

    def test_valor_divergente_ou_checagem_em_falha_nao_confirma(self):
        f = AUD.conferir(self.cli, [achado()], self.res(item(r=9000.0)), {'nfe.xml'})
        self.assertTrue(any('reconstruído' in m for m in f), f)
        ch = dict(CH, saldo_disponivel='falha: saldo do 1500 formado por C191 atípico de 05/2023')
        f = AUD.conferir(self.cli, [achado()], self.res(item(checagens=ch)), {'nfe.xml'})
        self.assertTrue(any('checagem em falha' in m for m in f), f)

    def test_fonte_nao_aberta_e_papel_da_frente_nao_provam(self):
        f = AUD.conferir(self.cli, [achado()], self.res(item()), set())
        self.assertTrue(any('AUDITORIA_FONTE_NAO_ABERTA' in m for m in f), f)
        papel = '2. Diagnóstico/.scratch/diagnostico/saidas/15/papeis/AP_ipi.xlsx'
        f = AUD.conferir(self.cli, [achado()], self.res(item(fonte=papel)), {'ap_ipi.xlsx'})
        self.assertTrue(any('AUDITORIA_SEM_FONTE_PRIMARIA' in m for m in f), f)

    def test_cobertura_e_ausencias(self):
        f = AUD.conferir(self.cli, [achado(), achado('R14_ESTORNO', 120012.26)], self.res(item(), aus=[]), {'nfe.xml'})
        self.assertTrue(any('AUDITORIA_SEM_EXAME' in m and 'R14_ESTORNO' in m for m in f), f)
        self.assertTrue(any('AUDITORIA_AUSENCIAS' in m for m in f), f)

    def test_dominio_por_tributo(self):
        mk = lambda t: {'id': 'X', 'calculo': {'memoria': {'recuperacao': {'tributo': t}}}}
        self.assertEqual([AUD.dominio(mk(t)) for t in ('PIS/COFINS', 'COFINS', 'ICMS', 'IPI', 'IRPJ/CSLL', '')],
                         ['PISCOFINS', 'PISCOFINS', 'ICMSIPI', 'ICMSIPI', 'FEDERAIS', 'FEDERAIS'])

    def test_dominio_pelo_dado_nao_pela_palavra(self):
        # 449: tese de PIS/COFINS que cita ICMS no texto; frete de PIS/COFINS sem tributo declarado
        t10 = {'id': 'T10_PROPRIA_BASE', 'consulta': '024', 'pis': 1.0, 'calculo': {'descricao': 'base já sem ICMS'}}
        frete = {'id': 'R13_FRETE_VENDA', 'consulta': 'AP_frete_d105', 'pis': 1.0}
        energia = {'id': 'R13_ENERGIA_RATEIO', 'consulta': '012'}
        icms = {'id': 'O14_CIAP', 'consulta': '040'}
        sn = {'id': 'O16_SN_2025', 'consulta': 'AP_ir_csll'}
        self.assertEqual([AUD.dominio(x) for x in (t10, frete, energia, icms, sn)],
                         ['PISCOFINS', 'PISCOFINS', 'PISCOFINS', 'ICMSIPI', 'FEDERAIS'])

    def test_markdown_gera_blocos_e_rv(self):
        md = AUD.markdown({'ICMSIPI': self.res(item(veredito='refutado', rv='RV-A201', motivo='crédito inexistente'))})
        self.assertIn('### T15_IPI', md)
        self.assertIn('- RV-A201 [Alto] T15_IPI — refutado', md)
        self.assertNotIn('### Domínio', md)        # não vira bloco de achado


class TestDivergencia(unittest.TestCase):
    def test_achado_em_divergencia_nao_e_confirmado(self):
        cli = Path(tempfile.mkdtemp())
        try:
            d = cli / '2. Diagnóstico' / '.scratch' / 'diagnostico'
            d.mkdir(parents=True)
            (d / 'divergencias.json').write_text(json.dumps([{'rv': 'RV-A3', 'achados': ['T19_PG']}]), encoding='utf-8')
            aprovado = {'id': 'T19_PG', 'status': 'aprovado'}
            self.assertTrue(CD.controle_divergencia([aprovado], cli))
            self.assertEqual(CD.controle_divergencia([dict(aprovado, status='pendente')], cli), [])
        finally:
            shutil.rmtree(cli, ignore_errors=True)

    def test_segunda_reabertura_vira_divergencia(self):
        sys.path.insert(0, str(AQUI))
        import supervisor as S
        import tickets as T
        from test_supervisor import Base, opts
        b = Base()
        b.setUp()
        try:
            sup = S.Supervisor(b.cli, opts())
            sup.est = S.Estado(b.tr)
            (b.tr.raiz / 'revisao.md').write_text('## Assertividade\n- RV-A3 [Alto] T19_PG — já pedido no PER 1711\n',
                                                  encoding='utf-8')
            b.tr.saida('93').mkdir(parents=True, exist_ok=True)
            ver = b.tr.saida('93') / 'verificacao.json'
            import auditoria_pareto as AP
            rv = AP.apontamentos(b.tr)['RV-A3']
            for rodada in (1, 2):
                ver.write_text(json.dumps({'verificador': 'v', 'itens': {'RV-A3': {'rv_sha': rv['rv_sha'], 'fontes': [str(b.tr.raiz / 'revisao.md')], 'estado': 'reaberto',
                                                                                    'falta': 'T19_PG ainda pede o 1T/2024'}}}),
                               encoding='utf-8')
                sup._rodadas_93()
                estado = json.loads(ver.read_text(encoding='utf-8'))['itens']['RV-A3']['estado']
                self.assertEqual(estado, 'reaberto' if rodada == 1 else 'divergencia')
            divs = json.loads((b.tr.raiz / 'divergencias.json').read_text(encoding='utf-8'))
            self.assertEqual([(x['rv'], x['achados']) for x in divs], [('RV-A3', ['T19_PG'])])
            self.assertIn('divergencia', T.VERIFICACAO_OK)
        finally:
            b.tearDown()


if __name__ == '__main__':
    unittest.main()
