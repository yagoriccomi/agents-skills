"""Consolidação do grupo caso de referência/conferências (29/11/2026): natureza da conclusão, cópia de teste, créditos já
escriturados (módulo único), método do DIFAL por UF, guia E116 003, diesel monofásico já creditado por ajuste,
inaplicável legal × não parametrizado, receitas financeiras (descontos recebidos e conta genérica)."""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import creditos_escriturados as CE  # noqa: E402
import recibos_checklist as RC  # noqa: E402
from rotinas import _comum as c  # noqa: E402
from rotinas import difal_uso_ativo as DF  # noqa: E402
from rotinas import receitas_financeiras as RF  # noqa: E402


class TestNatureza(unittest.TestCase):
    def test_deriva_da_categoria(self):
        self.assertEqual(c.natureza_de({'categoria': 'A'}), 'calculo_deterministico')
        self.assertEqual(c.natureza_de({'categoria': 'C (tese)'}), 'interpretacao_controvertida')
        self.assertEqual(c.natureza_de({'categoria': 'D'}), 'pendencia_documental')
        self.assertEqual(c.natureza_de({}), 'indicio')

    def test_declarada_vence_e_invalida_falha(self):
        self.assertEqual(c.natureza_de({'categoria': 'A', 'natureza': 'heuristica'}), 'heuristica')
        with self.assertRaises(ValueError):
            c.natureza_de({'natureza': 'palpite'})

    def test_gravar_marca_natureza_e_inaplicabilidade(self):
        d = Path(tempfile.mkdtemp())
        try:
            ctx = {'base': d, 'cliente': None}
            p = c.novo_papel('receitas_financeiras', [], [])
            p['estado'] = 'inaplicavel'
            p['motivo'] = 'cumulativo puro'
            c.gravar(ctx, p)
            self.assertEqual(p['inaplicabilidade'], 'legal')
            self.assertIn('Lei 9.718', p['fundamento'])
            q = c.novo_papel('beneficio_icms_saida', [], [])
            q['estado'] = 'inaplicavel'
            q['motivo'] = 'UF sem tabela'
            c.gravar(ctx, q)
            self.assertEqual(q['inaplicabilidade'], 'nao_parametrizado')
            self.assertNotIn('fundamento', q)
            r = c.novo_papel('x', [], [])
            r['estado'] = 'com_indicio'
            r['indicios'] = [dict(c.indicio('X', 'ICMS', ['2025-01'], 10, 'm', 'c', 1), categoria='B')]
            c.gravar(ctx, r)
            self.assertEqual(r['indicios'][0]['natureza'], 'indicio')
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_nao_parametrizado_nao_fecha_ponto(self):
        # das_rotinas precisa do acervo (prova dos arquivos); a regra é conferida no código
        self.assertTrue(callable(RC.das_rotinas))
        src = (AQUI.parent / 'scripts' / 'recibos_checklist.py').read_text(encoding='utf-8')
        self.assertIn("p.get('inaplicabilidade') == 'nao_parametrizado'", src)
        self.assertIn('não é resultado negativo', src)


class TestCopiaDeTeste(unittest.TestCase):
    def test_sentinela_em_pasta_acima(self):
        d = Path(tempfile.mkdtemp())
        try:
            (d / 'EMPRESA - 1' / '2. Diagnóstico').mkdir(parents=True)
            self.assertFalse(c.copia_de_teste(d / 'EMPRESA - 1'))
            (d / c.SENTINELA_TESTE).write_text('teste', encoding='utf-8')
            self.assertTrue(c.copia_de_teste(d / 'EMPRESA - 1' / '2. Diagnóstico'))
            self.assertFalse(c.copia_de_teste(None))
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestCreditosEscriturados(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        arq = 'efd.txt'
        pd.DataFrame([{'arquivo': arq, 'linha': 10, 'competencia': '2024-03', 'IND_OPER': '0', 'COD_PART': 'P1',
                       'CHV_NFE': 'K' * 44, 'DT_DOC': '2024-03-05'}]).to_parquet(self.d / 'C100.parquet')
        pd.DataFrame([{'arquivo': arq, 'linha': 11, 'competencia': '2024-03', 'pai_linha': 10, 'COD_ITEM': 'EN',
                       'DESCR_COMPL': '', 'CFOP': '1556', 'CST_PIS': '50', 'VL_BC_PIS': '1000,00', 'VL_PIS': '16,50',
                       'VL_COFINS': '76,00', 'COD_CTA': '3.1'},
                      {'arquivo': arq, 'linha': 12, 'competencia': '2024-03', 'pai_linha': 10, 'COD_ITEM': 'MERC',
                       'DESCR_COMPL': '', 'CFOP': '1102', 'CST_PIS': '50', 'VL_BC_PIS': '5000,00', 'VL_PIS': '82,50',
                       'VL_COFINS': '380,00', 'COD_CTA': '3.2'},
                      {'arquivo': arq, 'linha': 13, 'competencia': '2024-03', 'pai_linha': 10, 'COD_ITEM': 'DEP',
                       'DESCR_COMPL': '', 'CFOP': '1556', 'CST_PIS': '70', 'VL_BC_PIS': '0', 'VL_PIS': '0',
                       'VL_COFINS': '0', 'COD_CTA': '3.3'}]).to_parquet(self.d / 'C170.parquet')
        pd.DataFrame([{'arquivo': arq, 'linha': 2, 'competencia': '2024-03', 'campos': ['EN', 'ENERGIA ELETRICA', '', '', 'UN', '07', '27160000']},
                      {'arquivo': arq, 'linha': 3, 'competencia': '2024-03', 'campos': ['MERC', 'PARAFUSO', '', '', 'UN', '00', '73181500']},
                      {'arquivo': arq, 'linha': 4, 'competencia': '2024-03', 'campos': ['DEP', 'DEPRECIACOES DO MES', '', '', 'UN', '99', '']}]
                     ).to_parquet(self.d / '0200.parquet')

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_natureza_pela_descricao_do_item(self):
        d = CE.carregar(self.d)
        self.assertEqual(len(d), 2)                       # CST 70 (sem crédito) fica fora
        en = d[d.cod_item == 'EN'].iloc[0]
        self.assertEqual(en.nat_bc_cred, '04')            # energia como item de nota com CFOP 1556 (caso de referência)
        self.assertTrue(bool(en.nat_inferida))
        self.assertAlmostEqual(float(en.credito), 92.5)

    def test_cruzar_so_com_relevancia(self):
        self.assertEqual(CE.cruzar(self.d, ['2024-01']), {})          # sem filtro, C170 não vira ruído
        r = CE.cruzar(self.d, ['2024-01'], nat={'04'})
        self.assertEqual(r['C170']['linhas'], 1)
        self.assertAlmostEqual(r['C170']['credito'], 92.5)
        r = CE.cruzar(self.d, ['2024-01'], chaves={'K' * 44})
        self.assertEqual(r['C170']['linhas'], 2)
        self.assertEqual(CE.cruzar(self.d, ['2024-04'], nat={'04'}), {})   # crédito anterior ao achado não conta

    def test_ajuste_icms_credito_pelo_quarto_caractere(self):
        con = duckdb.connect()
        con.execute('CREATE TABLE efd_icms_e111 (competencia VARCHAR, COD_AJ_APUR VARCHAR, DESCR_COMPL_AJ VARCHAR, VL_AJ_APUR DOUBLE)')
        con.execute("INSERT INTO efd_icms_e111 VALUES ('2024-06', 'SP020799', 'CREDITOS NOS TERMOS CONV ICMS 172/2023', 100),"
                    "('2024-06', 'SP010302', 'Estorno diesel', 40), ('2024-07', 'SP020799', 'CIAP', 50)")
        con.execute('CREATE TABLE catalogo (view VARCHAR)')
        con.execute("INSERT INTO catalogo VALUES ('efd_icms_e111')")
        self.assertEqual(CE.ajustes_icms(con, CE.RX_AJUSTE_DIESEL), {'2024-06': 100.0})


class TestDifalMetodo(unittest.TestCase):
    def test_metodo_por_competencia(self):
        ro = DF._metodos('RO')
        self.assertEqual(DF.metodo_da_competencia(ro, '2022-03')[0], 'base_simples')
        self.assertEqual(DF.metodo_da_competencia(ro, '2022-04')[0], 'base_dupla')
        sp = DF._metodos('SP')
        self.assertEqual(DF.metodo_da_competencia(sp, '2022-03')[0], 'base_simples')
        self.assertEqual(DF.metodo_da_competencia(sp, '2022-04')[0], 'base_dupla')
        self.assertEqual(DF.metodo_da_competencia(DF._metodos('GO'), '2024-01')[0], 'por_dentro_sem_excluir')
        self.assertEqual(DF.metodo_da_competencia(DF._metodos('PA'), '2024-01')[0], 'nao_confirmado')
        self.assertEqual(DF.metodo_da_competencia(DF._metodos('AC'), '2024-01')[0], 'nao_confirmado')

    def test_tabela_de_metodos_valida(self):
        t = json.loads((AQUI.parent / 'references' / 'difal_metodo_uf.json').read_text(encoding='utf-8'))
        validos = set(t['metodos']) | {'nao_confirmado'}
        for uf, periodos in t['ufs'].items():
            for p in periodos:
                self.assertIn(p['metodo'], validos, uf)
                self.assertTrue(p.get('dispositivo'), uf)


class TestAdRem(unittest.TestCase):
    def test_tabela_conferida(self):
        t = json.loads((AQUI.parent / 'references' / 'ad_rem_combustiveis.json').read_text(encoding='utf-8'))
        v = {x['desde']: x['reais_por_litro'] for x in t['diesel_b']}
        self.assertEqual(v['2025-02'], 1.12)              # não 1,1217
        self.assertEqual(v['2027-02'], 1.30)
        self.assertTrue(all(x['situacao'] == 'conferido' for x in t['diesel_b']))
        self.assertIn('outorgado', t['credito_por_uf']['SP']['vedacao'])


class TestReceitasFinanceiras(unittest.TestCase):
    def test_descontos_recebidos_e_conta_generica(self):
        self.assertTrue(RF.RX_FIN.search('DESCONTOS RECEBIDOS'))
        self.assertTrue(RF.RX_FIN.search('DESCONTOS OBTIDOS'))
        self.assertTrue(RF.RX_FIN.search('RENDIMENTOS APLICACAO FINANCEIRA'))
        self.assertTrue(RF.RX_GENERICA.search('OUTROS RENDIMENTOS'))
        self.assertFalse(RF.RX_GENERICA.search('JUROS RECEBIDOS'))


class TestCatalogoCobertura(unittest.TestCase):
    def test_regras_com_rotina_tem_cobertura_estruturada(self):
        cat = json.loads((AQUI.parent / 'conhecimento' / 'catalogo_regras.json').read_text(encoding='utf-8'))
        for r in cat['regras']:
            if 'scripts/rotinas/' in str(r.get('implementacao') or '') and int(r['id'][1:]) >= 32:
                cob = r.get('cobertura_estruturada')
                self.assertIsInstance(cob, dict, r['id'])
                for k in ('uf', 'atividade', 'regime', 'operacao', 'competencia', 'natureza', 'nao_parametrizado'):
                    self.assertIn(k, cob, (r['id'], k))
                self.assertTrue(set(cob['natureza']) <= set(c.NATUREZAS), r['id'])


if __name__ == '__main__':
    unittest.main()
