"""Regressão do cabeçalho WGM, sem Excel nem execução de diagnóstico."""
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cabecalho_sumario import comprovar_cobertura_legada, periodo_e_faturamento


class Receita(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)
        self.b = self.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped'
        self.arqs = {}
        self.mes('2026-01')

    def linha(self, reg, mes, **campos):
        tipo = 'efd_icms' if reg in ('C190', 'D100', 'D190') else 'efd_contrib'
        linhas = self.arqs.setdefault(tipo + '/' + reg, [])
        d = dict(arquivo=tipo + mes, linha=len(linhas)+1, competencia=mes, cnpj_estab='12345678000190')
        d.update(campos)
        linhas.append(d)
        return d

    def mes(self, mes):
        self.linha('0000', mes)

    def frete(self, mes='2026-01', valor=100., numero=1, ref=''):
        self.linha('D200', mes, CFOP='6932', COD_SIT='00', COD_MOD='57', SER='1', SUB='',
                   NUM_DOC_INI=str(numero), NUM_DOC_FIN=str(numero), VL_DOC=valor)
        pai = self.linha('D100', mes, IND_OPER='1', IND_EMIT='0', COD_SIT='00', COD_MOD='57',
                         CHV_CTE=str(numero).zfill(44), TP_CTE='3' if ref else '0', CHV_CTE_REF=ref, VL_DOC=valor)
        return self.linha('D190', mes, pai_linha=pai['linha'], CFOP='6932', VL_OPR=valor)

    def nf(self, mes='2026-01', numero=1):
        return self.linha('A100', mes, NUM_DOC=str(numero), SER='1', SUB='', CHV_NFSE=str(numero).zfill(50),
                          IND_OPER='1', IND_EMIT='0', COD_SIT='00', VL_DOC=45.21)

    def apurar(self):
        for nome, linhas in self.arqs.items():
            arq = self.b / (nome + '.parquet')
            arq.parent.mkdir(exist_ok=True, parents=True)
            pd.DataFrame(linhas).to_parquet(arq)
        doc = {}
        periodo_e_faturamento(self.raiz, janela=doc)
        return doc

    def test_fontes_independentes_contadas_uma_vez(self):
        self.frete()
        self.nf()
        self.nf(numero=2)['IND_OPER'] = '0'
        self.nf(numero=3)['COD_SIT'] = '02'
        self.linha('D190', '2026-01', pai_linha=999, CFOP='1351', VL_OPR=77.)
        self.linha('C190', '2026-01', CFOP='5102', VL_OPR=200.)
        self.linha('C190', '2026-01', CFOP='1202', VL_OPR=10.)
        self.assertEqual(self.apurar()['faturamento'], 335.21)

    def test_venda_sem_servico_preservada(self):
        self.linha('C190', '2026-01', CFOP='5405', VL_OPR=20.)
        self.linha('C190', '2026-01', CFOP='1411', VL_OPR=1.)
        self.linha('C190', '2026-01', CFOP='5551', VL_OPR=55.)
        doc = self.apurar()
        self.assertEqual(doc['faturamento'], 19.)
        legado = {k: doc[k] for k in ('faturamento', 'meses_faturamento', 'periodo_receita')}
        self.assertEqual(comprovar_cobertura_legada(self.raiz, legado)['fontes_faturamento'], 'EFD ICMS/IPI C190')
        legado['faturamento'] = 20.
        self.assertEqual(comprovar_cobertura_legada(self.raiz, legado), {})

    def test_vendas_legadas_nao_viram_faturamento_total_ao_localizar_servicos(self):
        import qualidade_comercial as q
        self.linha('C190', '2026-01', CFOP='5101', VL_OPR=200.)
        self.linha('C190', '2026-01', CFOP='1202', VL_OPR=10.)
        self.linha('C190', '2026-01', CFOP='5933', VL_OPR=45.21)
        self.nf()
        atual = self.apurar()
        self.assertEqual(atual['faturamento'], 235.21)
        legado = dict(faturamento=190., meses_faturamento=1, periodo_receita=atual['periodo_receita'])
        fonte = comprovar_cobertura_legada(self.raiz, legado)
        self.assertIn('sem receitas de serviços', q.cabecalho_faturamento({**legado, **fonte}))
        self.assertEqual(comprovar_cobertura_legada(self.raiz, dict(legado, faturamento=190.01)), {})
        self.assertEqual(comprovar_cobertura_legada(self.raiz, dict(legado, periodo_receita='Jun/2026')), {})

    def test_textos_e_historico_preservam_origem(self):
        import qualidade_comercial as q
        self.assertEqual(q._regime_executivo('lucro_presumido_2020_2022_lucro_real_2023_em_diante'),
                         'Lucro Presumido (2020 a 2022). Lucro Real (desde 2023).')
        self.assertEqual(q._atividade_executiva('fabricacao + instalacao eletrica'),
                         'Fabricação. Instalação elétrica.')
        linha = dict(id='A', regra='tributo', antes='COFINS', depois='PIS/COFINS')
        hist = q._historico_certificado({'mudancas': {'A/tributo': linha}}, [dict(id='A', grupo_comercial='IPI')])
        self.assertEqual(hist['A/tributo']['grupo_comercial_vigente'], 'IPI')
        self.assertEqual(hist['A/tributo']['depois'], 'PIS/COFINS')
        self.assertNotIn('grupo_comercial_vigente', linha)

    def test_servico_sem_icms_ultimas_doze(self):
        for num, mes in enumerate(pd.period_range('2026-01', periods=13, freq='M')):
            if num:
                self.mes(str(mes))
            self.nf(str(mes), num+1)['VL_DOC'] = float(num+1)
        doc = self.apurar()
        self.assertEqual(doc['faturamento'], 90.)
        self.assertEqual(doc['meses_faturamento'], 12)
        self.assertEqual(doc['periodo_receita'], 'Fev/2026 a Jan/2027')

    def test_diferenca_de_centavo_nao_vira_receita_parcial(self):
        self.frete()
        self.mes('2026-02')
        self.frete('2026-02', numero=2)['VL_OPR'] = 99.99
        self.nf('2026-02')
        self.mes('2026-03')
        self.nf('2026-03', 2)
        doc = self.apurar()
        self.assertEqual(doc['faturamento'], 145.21)
        self.assertEqual(doc['periodo_receita'], 'Jan/2026, Mar/2026')
        self.assertEqual(doc['competencias_faturamento'], ['2026-01', '2026-03'])
        self.assertEqual(doc['competencias_janela'], ['2026-01', '2026-02', '2026-03'])
        self.assertEqual(doc['fontes_faturamento'],
                         'EFD-Contribuições A100 e EFD-Contribuições D200 conciliado com D100/D190')
        self.assertTrue(doc['conciliacao_servicos']['2026-02']['restricoes'])

    def test_mesmo_total_em_estabelecimentos_distintos_nao_concilia(self):
        self.frete()['cnpj_estab'] = '12345678000271'
        self.arqs['efd_icms/D100'][0]['cnpj_estab'] = '12345678000271'
        self.assertNotIn('faturamento', self.apurar())

    def test_substituicao_nao_soma_original(self):
        self.frete()
        self.frete(valor=80., numero=2, ref='1'.zfill(44))
        self.assertEqual(self.apurar()['faturamento'], 80.)

    def test_chave_repetida_entre_notas(self):
        self.nf()
        self.nf(numero=2)['CHV_NFSE'] = '1'.zfill(50)
        self.assertNotIn('faturamento', self.apurar())

    def test_mesma_chave_em_duas_fontes(self):
        self.frete()
        self.nf()['CHV_NFSE'] = '1'.zfill(44)
        self.assertNotIn('faturamento', self.apurar())

    def test_falta_contraparte_nao_fabrica_zero(self):
        self.frete()
        del self.arqs['efd_icms/D190']
        self.assertNotIn('faturamento', self.apurar())

    def test_sem_origem_federal_valida(self):
        self.nf()['arquivo'] = 'outra transcricao'
        self.assertNotIn('faturamento', self.apurar())

    def test_dois_rateios_do_mesmo_cte_conferem_o_total(self):
        self.frete()['VL_OPR'] = 38.15
        self.linha('D190', '2026-01', pai_linha=1, CFOP='6352', VL_OPR=61.85)
        self.assertEqual(self.apurar()['faturamento'], 100.)

    def test_divergencia_no_documento_mesmo_com_brutos_iguais(self):
        self.frete()
        self.arqs['efd_icms/D100'][0]['VL_DOC'] = 85.
        self.assertNotIn('faturamento', self.apurar())

    def test_substituicao_sem_origem_e_janela_antiga(self):
        self.frete(ref='9'.zfill(44))
        self.assertNotIn('faturamento', self.apurar())
        doc = {'faturamento': 500., 'meses_faturamento': 12, 'periodo_receita': 'antigo'}
        periodo_e_faturamento(self.raiz, janela=doc)
        self.assertNotIn('faturamento', doc)
        self.assertNotIn('periodo_receita', doc)

    def test_mes_sem_d100_nao_invalida_outro_mes_de_servico(self):
        self.frete()
        del self.arqs['efd_icms/D100']
        self.mes('2026-02')
        self.nf('2026-02')
        self.assertEqual(self.apurar()['faturamento'], 45.21)
