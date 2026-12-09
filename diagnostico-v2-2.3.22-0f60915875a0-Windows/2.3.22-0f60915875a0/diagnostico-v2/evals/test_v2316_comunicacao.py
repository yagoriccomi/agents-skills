"""P1-28 (aprovação da caso de referência, 29/11/2026): cartões do Painel Final, Sumário e e-mail com texto técnico, longo e
inadequado para o empresário. Cada oportunidade ou risco se entende em cerca de 30 segundos (o que identificamos, por
que é oportunidade ou risco, impacto, como recuperar ou regularizar, o que precisamos fazer, pendências e prazos); a
fundamentação técnica fica inteira numa seção separada."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import comunicacao as CO  # noqa: E402

BOM = {'o_que': 'A empresa pagou contribuição sobre o valor do imposto estadual incluído no preço das vendas.',
       'por_que': 'A Justiça já decidiu que esse imposto não faz parte do faturamento tributado.',
       'como': 'Corrigindo as declarações dos meses afetados e compensando o valor com tributos futuros.',
       'acao': 'Autorizar a correção das declarações e enviar as notas fiscais de venda do período.'}
TECNICO = ('Tese pendente no STF (Tema 1.067, RE 1.233.096); depende de ação judicial. Débito pago com crédito '
           'escritural: com o êxito e o estorno do saldo 106/201 glosável, deduz débito futuro.')


def achado(cliente=None, **kw):
    ap = {'classe': 'estimada', 'premissa': TECNICO, 'fundamento': 'Leis 10.637/2002 e 10.833/2003, art. 1º',
          'pendencia': 'Retificar M200/M600 e o 1100 de 2025.', 'documentos': [{'documento': 'Notas fiscais de venda'}]}
    if cliente is not None:
        ap['cliente'] = cliente
    a = {'id': 'T10_PROPRIA_BASE', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 60262.03, 'apresentacao': ap}
    a.update(kw)
    return a


class TestComunicacao(unittest.TestCase):
    def test_texto_do_cartao_responde_as_seis_perguntas_sem_jargao(self):
        a = achado(BOM)
        self.assertEqual(CO.checar(a), [])
        t = CO.texto_cartao(a, natureza='nao_pacificado', prazo='prazo: até 31/03/2027')
        for rotulo in ('O que identificamos:', 'Por que é uma oportunidade:', 'Impacto financeiro: R$ 60.262,03 estimados',
                       'Como recuperar:', 'O que precisamos fazer:', 'Pendências e prazos: valor estimado, a confirmar com notas fiscais de venda', '31/03/2027',
                       'dependem de decisão judicial'):
            self.assertIn(rotulo, t)
        self.assertIsNone(CO.RX_TECNICO.search(t.replace('R$ 60.262,03', '')))
        self.assertLess(len(t), 900)                # ~30 s de leitura

    def test_contrato_do_painel_compacto(self):
        # o painel do BAT (dg-reeng-231126) agrupa pelo "Tributo de origem" e lista "Campo: texto" separados por " • "
        t = CO.texto_cartao(achado(BOM), prazo='prazo para agir: até 31/03/2027')
        partes = t.split(' • ')
        self.assertTrue(partes[0].startswith('Tributo de origem: '))
        campos = [x.split(': ', 1)[0] for x in partes]
        self.assertEqual(campos, ['Tributo de origem', 'O que identificamos', 'Por que é uma oportunidade',
                                  'Impacto financeiro', 'Como recuperar', 'O que precisamos fazer', 'Pendências e prazos'])

    def test_fundamentacao_tecnica_preserva_tudo_em_separado(self):
        f = CO.fundamentacao_tecnica(achado(BOM), via='Ação judicial e retificação em cadeia')
        for parte in ('Tema 1.067', 'art. 1º', 'M200/M600', 'Ação judicial'):
            self.assertIn(parte, f)

    def test_recusa_texto_ausente_longo_ou_tecnico(self):
        self.assertTrue(any('CLIENTE_TEXTO_AUSENTE' in x for x in CO.checar(achado())))
        longo = dict(BOM, o_que='x ' * 200)
        self.assertTrue(any('CLIENTE_TEXTO_LONGO' in x for x in CO.checar(achado(longo))))
        for jargao in ('conforme o art. 3º da norma vigente aplicável ao caso', 'pela Lei 10.833 a empresa tem o direito',
                       'o registro C170 mostra os créditos não tomados', 'itens com CST 06 na saída de produtos',
                       'o achado T10_PROPRIA_BASE mostra o valor', 'o Tema 1.067 ainda será julgado pelo tribunal',
                       'a consulta 024 apurou a diferença no período'):
            f = CO.checar(achado(dict(BOM, por_que=jargao)))
            self.assertTrue(any('CLIENTE_TEXTO_TECNICO' in x for x in f), (jargao, f))

    def test_valores_e_anos_nao_sao_confundidos_com_registro(self):
        self.assertEqual(CO.checar(achado(dict(BOM, o_que='A empresa pagou R$ 1.234,56 a mais em 2024 e 2025 sobre fretes.'))), [])

    def test_risco_sem_exposicao_e_impacto_de_risco(self):
        r = achado(BOM, tipo='Risco')
        r['apresentacao']['sem_exposicao'] = {'motivo': 'pedido sem compensação: indeferimento não gera débito'}
        t = CO.texto_cartao(r)
        self.assertIn('Por que é um risco:', t)
        self.assertIn('Como regularizar:', t)
        self.assertIn('de exposição, sem desembolso previsto', t)

    def test_sumario_divide_situacao_e_recomendacao(self):
        a = achado(BOM)
        s, r = CO.situacao_sumario(a), CO.recomendacao_sumario(a, 'prazo: até 31/03/2027')
        self.assertIn(BOM['o_que'], s)
        self.assertIn('Impacto: R$ 60.262,03', s)
        self.assertIn(BOM['acao'], r)
        self.assertIn('31/03/2027', r)


class TestExecutivo(unittest.TestCase):
    """Padrão definitivo do Sumário executivo interativo (Diego, 29/11/2026; modelo visual da caso de referência): uma fonte
    única de título, tributo de origem, situação identificada, recomendação e documentos para PF, Sumário, Ev_ e e-mail."""

    SIT = ('Em compras de insumos de 11/2021 a 10/2026, a empresa calculou o crédito sobre valor menor que o da nota, '
           'sem desconto que explique a diferença.')
    REC = 'Vamos retificar as declarações dos meses afetados e abater o crédito das contribuições a pagar.'

    def _a(self, **ap):
        a = achado(None)
        a['apresentacao'].update(situacao=self.SIT, recomendacao=self.REC, **ap)
        a['apresentacao']['documentos'] = [{'documento': 'XML das notas de compra de insumos de 11/2021 a 10/2026',
                                            'apos_receber': 'conferir valor e desconto nota a nota e confirmar ou ajustar o valor',
                                            'finalidade': 'Confirma valor, desconto e uso como insumo de cada item.'}]
        return a

    def test_situacao_e_recomendacao_diretas_valem_como_texto_ao_cliente(self):
        a = self._a()
        self.assertEqual(CO.checar(a), [])
        self.assertTrue(CO.valido(a))
        ex = CO.executivo(a, prazo='prazo para agir: até 31/03/2027', titulo='Crédito calculado a menor')
        self.assertEqual(set(ex), {'titulo', 'tributo_origem', 'situacao', 'recomendacao', 'documentos'})
        self.assertTrue(ex['situacao'].startswith(self.SIT))
        self.assertIn('Impacto: R$ 60.262,03 estimados', ex['situacao'])
        # estimada: documentos e procedimento de validação na recomendação, depois o prazo
        self.assertIn('Documentos: XML das notas de compra', ex['recomendacao'])
        self.assertIn('Ao receber, vamos conferir valor e desconto', ex['recomendacao'])
        self.assertIn('Prazo para agir: até 31/03/2027', ex['recomendacao'])
        self.assertEqual(ex['documentos'][0]['finalidade'], 'Confirma valor, desconto e uso como insumo de cada item.')

    def test_sem_fundamentacao_legal_na_apresentacao(self):
        a = self._a()
        a['apresentacao']['situacao'] = self.SIT + ' Conforme o art. 3º da Lei 10.833/2003.'
        self.assertTrue(any('CLIENTE_TEXTO_TECNICO' in f for f in CO.checar(a)))

    def test_aprovada_nao_repete_documentos_e_sumario_usa_o_mesmo_texto(self):
        a = self._a()
        a['status'] = 'aprovado'
        self.assertNotIn('Documentos:', CO.recomendacao(a))
        self.assertEqual(CO.situacao_sumario(a), CO.situacao(a))
        self.assertEqual(CO.recomendacao_sumario(a, 'x prazo'), CO.recomendacao(a, 'x prazo'))

    def test_compatibilidade_com_as_quatro_frases(self):
        a = achado(BOM)
        ex = CO.executivo(a)
        self.assertIn(BOM['o_que'], ex['situacao'])
        self.assertIn(BOM['como'], ex['recomendacao'])


class TestExecutivoEmpresaAnterior(unittest.TestCase):
    """Empresa já diagnosticada: textos executivos em 2. Diagnóstico/executivo.json (formato da caso de referência), sem alterar
    o registro selado; item material sem texto executivo bloqueia a entrega (EXECUTIVO-AUSENTE)."""

    def tearDown(self):
        CO._OVR.clear()

    def test_executivo_json_prevalece_na_apresentacao_e_libera_a_entrega(self):
        import json
        import tempfile
        raiz = Path(tempfile.mkdtemp())
        (raiz / '2. Diagnóstico').mkdir()
        a = achado(None)                       # achado antigo: só premissa técnica, sem texto ao empresário
        reg = {'achados': [a]}
        self.assertEqual(CO.pendentes_executivo(reg), ['T10_PROPRIA_BASE'])
        (raiz / '2. Diagnóstico' / 'executivo.json').write_text(json.dumps({'itens': {'T10_PROPRIA_BASE': {
            'titulo': 'Contribuições cobradas sobre o imposto estadual (Tema 69)', 'tributo_origem': 'PIS/COFINS',
            'situacao': 'De 2021 a 2025 a empresa pagou as contribuições sobre o imposto estadual incluído no preço de venda.',
            'recomendacao': 'Vamos retificar as declarações dos meses afetados e compensar o valor com tributos federais.',
            'documentos': [{'documento': 'Notas fiscais de venda', 'finalidade': 'Confirma o imposto destacado em cada venda.'}]}}}),
            encoding='utf-8')
        self.assertEqual(CO.carregar_executivo(raiz), 1)
        self.assertEqual(CO.pendentes_executivo(reg), [])
        ex = CO.executivo(a)
        self.assertEqual(ex['titulo'], 'Contribuições cobradas sobre o imposto estadual')   # sem a referência legal
        self.assertTrue(ex['situacao'].startswith('De 2021 a 2025'))
        self.assertEqual(ex['documentos'][0]['finalidade'], 'Confirma o imposto destacado em cada venda.')
        self.assertNotIn('situacao', a['apresentacao'])      # o registro não muda

if __name__ == '__main__':
    unittest.main()
