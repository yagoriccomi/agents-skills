"""ADR 0001 (Diego, 29/11/2026): Selic na 024 só sobre o indébito de pagamento efetivo.

A regra do pool somava a Selic do "Total a Recuperar" mesmo com o débito extinto por crédito escritural. As conferências
independentes da 2.3.16 apontaram R$ 189,4 mil de Selic indevida no T11 da 453 e R$ 10,7 mil no T10 da 449.

A redução abate primeiro o valor a recolher da competência; o excedente é recomposição escritural, sem Selic. A parcela
que reduz o valor a recolher segue a forma de extinção dele: DARF leva Selic; DCOMP preserva o crédito de origem, sem
outra atualização; parcelamento e débito em aberto também não levam. O saldo recomposto absorve o que foi pago depois,
e esse pagamento vira indébito com a Selic da competência dele."""
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import consulta_024 as C  # noqa: E402
import validar_especificacao as V  # noqa: E402


def l024(*itens):
    """{(tributo, competência): {'principal', 'atualizado'}} a partir de (tributo, comp, diferença, total a recuperar)."""
    return {(t, c): {'principal': D(str(p)), 'atualizado': D(str(a))} for t, c, p, a in itens}


def q(pago=0, compensado=0, parcelado=0, aberto=0, docs=None):
    return {'pago': pago, 'compensado': compensado, 'parcelado': parcelado, 'aberto': aberto, 'comp_por_doc': docs or {}}


class TestSegregacao(unittest.TestCase):
    def soma_confere(self, t):
        partes = (t['indebito_pagamento'] + sum(t['dcomp'].values()) + t['parcelado'] + t['reducao_debito_nao_pago']
                  + t['a_identificar'] + t['recomposicao_escritural'])
        self.assertAlmostEqual(partes, t['principal'], places=2)
        self.assertAlmostEqual(t['valor_linha'], t['principal'] + t['selic'], places=2)

    def test_debito_extinto_por_credito_escritural_nao_leva_selic(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 0.0}, {}, {})['totais']
        self.assertEqual((r['selic'], r['recomposicao_escritural'], r['valor_linha']), (0.0, 100.0, 100.0))
        self.soma_confere(r)

    def test_pagamento_em_darf_leva_selic_da_competencia(self):
        r = C.segregar(l024(('COFINS', '202401', 100, 130)), {('COFINS', '202401'): 300.0},
                       {('COFINS', '202401'): q(pago=300)}, {})['totais']
        self.assertEqual((r['indebito_pagamento'], r['selic'], r['valor_linha']), (100.0, 30.0, 130.0))
        self.soma_confere(r)

    def test_reducao_abate_o_recolhido_e_o_excedente_e_recomposicao(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 40.0},
                       {('PIS', '202401'): q(pago=40)}, {})['totais']
        self.assertEqual((r['indebito_pagamento'], r['selic'], r['recomposicao_escritural'], r['valor_linha']),
                         (40.0, 12.0, 60.0, 112.0))
        self.soma_confere(r)

    def test_dcomp_preserva_o_credito_de_origem_sem_nova_atualizacao(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 100.0},
                       {('PIS', '202401'): q(compensado=100, docs={'111.222': 100})},
                       {'111.222': 'Saldo Negativo de IRPJ'})['totais']
        self.assertEqual(r['dcomp'], {'Saldo Negativo de IRPJ': 100.0})
        self.assertEqual(r['selic'], 0.0)
        self.soma_confere(r)

    def test_debito_em_aberto_e_reducao_de_debito_nao_pago(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 100.0},
                       {('PIS', '202401'): q(aberto=100)}, {})['totais']
        self.assertEqual((r['reducao_debito_nao_pago'], r['selic']), (100.0, 0.0))
        self.soma_confere(r)

    def test_parcelamento_fica_a_parte_sem_selic_da_024(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 100.0},
                       {('PIS', '202401'): q(parcelado=100)}, {})['totais']
        self.assertEqual((r['parcelado'], r['selic']), (100.0, 0.0))

    def test_recomposicao_repercute_no_pagamento_posterior_com_selic_dele(self):
        lin = l024(('PIS', '202401', 100, 130), ('PIS', '202402', 10, 12))
        rec = {('PIS', '202401'): 0.0, ('PIS', '202402'): 50.0}
        r = C.segregar(lin, rec, {('PIS', '202402'): q(pago=50)}, {})
        t = r['totais']
        # 02/2024: 10 da própria redução (Selic 2) + 40 absorvidos pelo saldo recomposto de 01/2024 (Selic 40 × 0,2 = 8)
        self.assertEqual((t['indebito_pagamento'], t['repercussao'], t['selic'], t['recomposicao_escritural']),
                         (50.0, 40.0, 10.0, 60.0))
        self.assertEqual(t['valor_linha'], 120.0)
        self.soma_confere(t)
        c2 = next(c for c in r['competencias'] if c['competencia'] == '202402')
        self.assertEqual(c2['repercussao'], 40.0)

    def test_repercussao_em_competencia_sem_linha_na_024(self):
        # 03/2024 não tem diferença na 024, mas foi paga em DARF: o saldo recomposto de 01/2024 a absorve
        lin = l024(('PIS', '202401', 100, 130))
        r = C.segregar(lin, {('PIS', '202401'): 0.0, ('PIS', '202403'): 30.0},
                       {('PIS', '202403'): q(pago=30)}, {})['totais']
        self.assertEqual((r['repercussao'], r['indebito_pagamento'], r['recomposicao_escritural']), (30.0, 30.0, 70.0))
        self.assertEqual((r['selic'], r['repercussao_sem_fator']), (0.0, 30.0))   # Selic a calcular, não presumida
        self.soma_confere(r)

    def test_saldo_de_um_tributo_nao_absorve_o_outro(self):
        lin = l024(('PIS', '202401', 100, 130), ('COFINS', '202402', 10, 12))
        r = C.segregar(lin, {('PIS', '202401'): 0.0, ('COFINS', '202402'): 50.0},
                       {('COFINS', '202402'): q(pago=50)}, {})['totais']
        self.assertEqual((r['repercussao'], r['selic']), (0.0, 2.0))

    def test_sem_quitacao_identificada_nao_presume_pagamento(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {('PIS', '202401'): 100.0}, {}, {})['totais']
        self.assertEqual((r['a_identificar'], r['selic']), (100.0, 0.0))
        self.soma_confere(r)

    def test_sem_bloco_m_da_competencia_nao_presume_pagamento(self):
        r = C.segregar(l024(('PIS', '202401', 100, 130)), {}, {}, {})['totais']
        self.assertEqual((r['a_identificar'], r['selic']), (100.0, 0.0))


def achado(valor, selic, natureza='nao_pacificado', excecao=None, principal=100.0):
    calc = {'valor_principal': principal, 'selic': selic, 'valor_atualizado_pool': 130.0,
            'segregacao_024': {'indebito_pagamento': 0.0, 'recomposicao_escritural': principal,
                               'reducao_debito_nao_pago': 0.0, 'dcomp': {}}}
    if excecao:
        calc['selic_excecao'] = excecao
    return {'id': 'T10_PROPRIA_BASE', 'consulta': '024', 'tipo': 'Oportunidade', 'valor': valor, 'calculo': calc,
            'apresentacao': {'natureza': natureza}}


class TestControle(unittest.TestCase):
    def setUp(self):
        self._apurar = C.apurar
        C.apurar = lambda raiz: {'estado': 'APURADO', 'valor_principal': 100.0, 'valor_atualizado_pool': 130.0,
                                 'segregacao': {'selic': 0.0, 'principal': 100.0, 'valor_linha': 100.0}}

    def tearDown(self):
        C.apurar = self._apurar

    def test_aceita_o_principal_sem_selic_no_credito_escritural(self):
        e, _ = V.controles_024([achado(100.0, 0.0)], '.')
        self.assertEqual(e, [])

    def test_recusa_a_metodologia_do_pool_com_selic_sobre_recomposicao(self):
        e, _ = V.controles_024([achado(130.0, 30.0)], '.')
        self.assertTrue(any('SELIC_024' in x for x in e), e)

    def test_recusa_valor_diferente_de_principal_mais_selic(self):
        e, _ = V.controles_024([achado(115.0, 0.0)], '.')
        self.assertTrue(any('principal' in x and 'Selic' in x for x in e), e)

    def test_excecao_so_com_fundamentacao_juridica_especifica(self):
        curta = V.controles_024([achado(130.0, 30.0, excecao={'fundamento': 'jurisprudência'})], '.')[0]
        self.assertTrue(any('SELIC_024' in x for x in curta), curta)
        fund = ('Pagamento por DARF em 02/2023 não registrado em debitos_quitacao.json; comprovante 0716... '
                'anexado, art. 39, §4º, Lei 9.250/1995')
        e, a = V.controles_024([achado(130.0, 30.0, excecao={'fundamento': fund})], '.')
        self.assertEqual(e, [])
        self.assertTrue(any('exceção' in x for x in a), a)

    def test_exige_a_segregacao_no_calculo(self):
        x = achado(100.0, 0.0)
        del x['calculo']['segregacao_024']
        e, _ = V.controles_024([x], '.')
        self.assertTrue(any('segregacao_024' in m for m in e), e)

    def test_024_e_tese_judicial_nao_pacificada(self):
        e, _ = V.controles_024([achado(100.0, 0.0, natureza='pacificado')], '.')
        self.assertTrue(any('não pacificada' in x for x in e), e)


if __name__ == '__main__':
    unittest.main()


def test_confronto_exige_mesma_base_e_debito_do_grupo():
    import pytest
    grupo = {'PIS': (10000, '1.65', 165), 'COFINS': (10000, '7.6', 760)}
    par = C.confronto_mensal_024([800, 9200], grupo)
    assert par['PIS'][2] == D('15.26') and par['COFINS'][2] == D('70.30')
    with pytest.raises(ValueError):
        C.confronto_mensal_024([800], grupo)
    grupo['COFINS'] = (10000, '7.6', 20)
    with pytest.raises(ValueError):
        C.confronto_mensal_024([800, 9200], grupo)


def test_iss_so_abate_registro_comum_e_base_comprovada():
    import iss_base
    def linha(integra, chave):
        return iss_base.intersecao_024(1000, ('1.65', '7.6'), integra, chave)
    assert linha(True, ('competencia', 'item')) == (D('92.5'), D('8.55625'), D('83.94375'))
    assert linha(True, False) == (D('92.5'), 0, D('92.5'))
    assert linha(False, ('competencia', 'item')) is None
    assert linha(True, None) is None
