"""P0-13: controles determinísticos das conclusões tributárias (catálogo R11, R12, R13 e R15).

Cada controle tem caso positivo (o erro real que motivou a regra) e negativo (a situação legítima que não pode ser
acusada). Os dados reais das cópias, quando presentes, provam que o detector acha o caso conhecido e não acusa as
outras empresas."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import controles_deterministicos as CD  # noqa: E402

ARQ = 'PISCOFINS_20230501_20230531_12345678000199_Original_20230620000000_X.txt'


def sped(dir_, c100=(), c191=(), c170=(), p150=(), s1100=(), s1500=()):
    import pandas as pd
    b = Path(dir_) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib'
    b.mkdir(parents=True)
    pd.DataFrame(list(c100) or [{'arquivo': ARQ, 'linha': 1, 'competencia': '2023-05', 'IND_OPER': '0', 'COD_PART': 'X',
                                 'VL_DOC': '1'}]).to_parquet(b / 'C100.parquet')
    pd.DataFrame(list(p150) or [{'arquivo': ARQ, 'COD_PART': 'X', 'CNPJ': '1', 'CPF': ''}]).to_parquet(b / '0150.parquet')
    if c191:
        pd.DataFrame(list(c191)).to_parquet(b / 'C191.parquet')
    if c170:
        pd.DataFrame(list(c170)).to_parquet(b / 'C170.parquet')
    for reg, linhas in (('1100', s1100), ('1500', s1500)):
        if linhas:
            pd.DataFrame(list(linhas)).to_parquet(b / f'{reg}.parquet')


def l191(linha, part, valor, comp='2023-05', cfop='1124', pis=None):
    pis = round(valor * 0.0165, 2) if pis is None else pis
    return {'arquivo': ARQ, 'linha': linha, 'competencia': comp, 'campos': [part, '50', cfop, str(valor), '0', str(valor),
                                                                             '1,65', '', '', str(pis), 'c']}


def saldo(comp='RESSARC', natureza='ressarcimento', tributo='COFINS', valor=100000.0, comps=('2026-09',), **kw):
    a = {'id': comp, 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': valor, 'competencias': list(comps),
         'calculo': {'memoria': {'recuperacao': {'natureza': natureza, 'tributo': tributo}}}}
    a.update(kw)
    return a


class TestLinhaAtipica(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        CD._CACHE.clear()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)
        CD._CACHE.clear()

    def test_linha_incompativel_com_o_historico_bloqueia_o_saldo_que_ela_formou(self):
        hist = [l191(i, '99000001000101', 7000.0 + i) for i in range(2, 12)]
        sped(self.d, c191=hist + [l191(1, '99000001000101', 17820000.0)])
        at = CD.linhas_atipicas(self.d)
        self.assertEqual([(x['competencia'], x['valor']) for x in at], [('2023-05', 17820000.0)])
        e = CD.controle_linha_atipica([saldo()], self.d)
        self.assertTrue(e and 'LINHA_ATIPICA' in e[0], e)
        just = saldo()
        just['calculo']['memoria']['justificativas'] = {'linha_atipica': 'Excluído do saldo o C191 de 05/2023 de R$ 17,82 mi '
                                                                         '(NF-e 1234 de R$ 17.820,00: digitação ×1000).'}
        self.assertEqual(CD.controle_linha_atipica([just], self.d), [])

    def test_compra_grande_legitima_nao_e_acusada(self):
        # máquina de R$ 2 mi com a nota no C100 do mesmo participante no mês
        sped(self.d, c100=[{'arquivo': ARQ, 'linha': 1, 'competencia': '2023-05', 'IND_OPER': '0', 'COD_PART': 'P1',
                            'VL_DOC': '2000000'}], p150=[{'arquivo': ARQ, 'COD_PART': 'P1', 'CNPJ': '111', 'CPF': ''}],
             c191=[l191(1, '111', 2000000.0)] + [l191(i, '111', 5000.0) for i in range(2, 8)])
        self.assertEqual(CD.linhas_atipicas(self.d), [])

    def test_retorno_sem_credito_e_importacao_ficam_fora(self):
        sped(self.d, c191=[l191(1, '9', 900000.0, cfop='1902', pis=0.0), l191(2, '9', 5000.0, cfop='1902', pis=0.0),
                           l191(3, '8', 5000000.0, cfop='3101'), l191(4, '8', 1000.0, cfop='3101')])
        self.assertEqual(CD.linhas_atipicas(self.d), [])

    def test_dados_reais(self):
        empresa_a = (Path(__file__).resolve().parent / '_acervos' / '453')
        milho = (Path(__file__).resolve().parent / '_acervos' / '449')
        if not empresa_a.is_dir() or not milho.is_dir():
            self.skipTest('cópias reais ausentes')
        at = CD.linhas_atipicas(empresa_a)
        self.assertEqual([(x['competencia'], x['participante'], x['valor']) for x in at],
                         [('2023-05', '99000001000101', 17820000.0)])
        self.assertEqual(CD.linhas_atipicas(milho), [])


class TestSaldoDisponivel(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def _sped(self):
        arq = 'PISCOFINS_20260901_20260930_1_Original_20261020000000_X.txt'
        sped(self.d, s1500=[{'arquivo': arq, 'competencia': '2026-09', 'COD_CRED': '201', 'SLD_CRED_FIM': '150000'},
                            {'arquivo': arq, 'competencia': '2026-09', 'COD_CRED': '101', 'SLD_CRED_FIM': '50000'}])

    def test_ressarcimento_acima_do_saldo(self):
        self._sped()
        e = CD.controle_saldo_disponivel([saldo('A', valor=150000.0), saldo('B', valor=100000.0)], self.d)
        self.assertTrue(e and 'SALDO_INDISPONIVEL' in e[0], e)

    def test_dentro_do_saldo(self):
        self._sped()
        self.assertEqual(CD.controle_saldo_disponivel([saldo('A', valor=150000.0), saldo('B', valor=40000.0)], self.d), [])


class TestRevendaESelic(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def _achado(self, cfops, params):
        import pandas as pd
        base = self.d / 'b.xlsx'
        pd.DataFrame({'c170_cfop': cfops, 'valor': [1.0] * len(cfops)}).to_excel(base, sheet_name='Base', index=False)
        return {'id': 'O_INS', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 5000.0, 'base': str(base),
                'calculo': {'memoria': {'recuperacao': {'natureza': 'credito_escritural', 'tributo': 'PIS/COFINS'},
                                        'parametros': params}}}

    def test_revenda_com_rateio_e_acusada(self):
        e = CD.controle_revenda_rateada([self._achado(['1102', '1101'], {'fator_rateio': {'valor': 0.2}})])
        self.assertTrue(e and 'REVENDA_RATEADA' in e[0], e)

    def test_fracao_que_separa_revenda_de_producao_nao_e_rateio(self):
        # 449 O_T12_PRESUMIDO: milho comprado (1102) usado em parte na ração; a fração é segregação, não rateio do 0111
        p = {'fracao_racao': {'como': 'receita de ração própria 2309 x 50% de participação do milho'}}
        self.assertEqual(CD.controle_revenda_rateada([self._achado(['1102'], p)]), [])
        q = {'fator': {'como': 'soma(base x REC_BRU_NCUM_TRIB_MI/REC_BRU_TOTAL)'}}
        self.assertTrue(CD.controle_revenda_rateada([self._achado(['1102'], q)]))

    def test_insumo_com_rateio_ou_revenda_sem_rateio_passam(self):
        self.assertEqual(CD.controle_revenda_rateada([self._achado(['1101', '2101'], {'fator_rateio': {'valor': 0.2}})]), [])
        self.assertEqual(CD.controle_revenda_rateada([self._achado(['1102'], {'aliquota': {'valor': 0.0925}})]), [])

    def test_selic_em_credito_escritural(self):
        a = saldo(natureza='credito_escritural')
        a['calculo']['selic'] = 1500.0
        self.assertTrue(CD.controle_selic_escritural([a]))
        b = saldo(natureza='repeticao_indebito')
        b['calculo']['selic'] = 1500.0
        self.assertEqual(CD.controle_selic_escritural([b]), [])


class TestEstimadas(unittest.TestCase):
    """R25 (regra do Diego, 29/11/2026, empresa_a): estimada com documento específico e procedimento; a apurar só sem base."""

    def _a(self, classe='estimada', valor=99862.42, docs=None, **ap):
        apr = {'classe': classe, 'documentos': docs if docs is not None else [
            {'documento': 'XML das 374 NF-e de diesel de 2022-2025 (lista anexa por fornecedor e chave)',
             'apos_receber': 'conferir o ICMS destacado nota a nota e confirmar ou ajustar os R$ 99.862,42'}]}
        apr.update(ap)
        return {'id': 'O_DIESEL', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': valor, 'apresentacao': apr}

    def test_estimada_especifica_passa(self):
        self.assertEqual(CD.controle_estimadas([self._a()]), [])

    def test_pedido_generico_ou_sem_procedimento_reprova(self):
        e = CD.controle_estimadas([self._a(docs=[{'documento': 'documentos comprobatórios do crédito'}])])
        self.assertTrue(any('DOCUMENTO_GENERICO' in x for x in e), e)
        self.assertTrue(any('DOCUMENTO_SEM_PROCEDIMENTO' in x for x in e), e)
        self.assertTrue(any('ESTIMADA_SEM_DOCUMENTO' in x for x in CD.controle_estimadas([self._a(docs=[])])))

    def test_a_apurar_com_base_em_valores_reprova(self):
        import pandas as pd
        d = Path(tempfile.mkdtemp())
        try:
            base = d / 'b.xlsx'
            pd.DataFrame({'icms': [100.0, 250.0]}).to_excel(base, index=False)
            a = self._a(classe='a_apurar', valor=None)
            a.update(base=str(base), calculo={'valor_coluna': 'icms'})
            self.assertTrue(any('A_APURAR_COM_BASE' in x for x in CD.controle_estimadas([a])))
            a['apresentacao']['sem_base_de_calculo'] = ('a base só lista as notas; o ICMS não está no SPED nem no XML do '
                                                        'acervo, e o fornecedor não destaca o imposto')
            # R27: a impossibilidade de estimar exige também as fontes esgotadas
            self.assertTrue(any('OPORTUNIDADE_SEM_VALOR' in x for x in CD.controle_estimadas([a])))
            a['apresentacao']['fontes_examinadas'] = ['EFD ICMS/IPI C170 2022-2025', 'pasta XML do acervo (vazia)']
            self.assertEqual(CD.controle_estimadas([a]), [])
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestQuantificacao(unittest.TestCase):
    """R26/R27 (Diego, 29/11/2026): toda oportunidade tem valor confirmado ou estimado; sem valor só com a impossibilidade
    demonstrada, e então sai da carteira como pendência documental excepcional."""

    def test_oportunidade_sem_valor_e_sem_demonstracao_reprova(self):
        a = {'id': 'O_SEGURO', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': None,
             'apresentacao': {'classe': 'a_apurar', 'documentos': [
                 {'documento': 'Apólices de seguro de 2021 a 2025 dos veículos da frota', 'apos_receber': 'calcular o crédito sobre os prêmios pagos'}]}}
        self.assertTrue(any('OPORTUNIDADE_SEM_VALOR' in x for x in CD.controle_estimadas([a])))
        a['valor'] = 1234.5
        a['apresentacao']['classe'] = 'estimada'
        self.assertEqual(CD.controle_estimadas([a]), [])

    def test_risco_sem_valor_nao_e_alcancado(self):
        a = {'id': 'R_X', 'tipo': 'Risco', 'status': 'pendente', 'valor': None, 'apresentacao': {'classe': 'a_apurar'}}
        self.assertEqual(CD.controle_estimadas([a]), [])

if __name__ == '__main__':
    unittest.main()
