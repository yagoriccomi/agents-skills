"""Regras do grupo 3 (29/11/2026): saldo negativo de IRPJ/CSLL não pedido e retenções não deduzidas (motor da Central)."""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import duckdb

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
from rotinas import retencoes_nao_deduzidas as RET  # noqa: E402
from rotinas import saldo_negativo_nao_pedido as SN  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / '1. Documentos' / 'Dados').mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def ctx(self, con):
        con.execute('CREATE TABLE catalogo (view VARCHAR)')
        for (v,) in con.execute('SHOW TABLES').fetchall():
            if v != 'catalogo':
                con.execute('INSERT INTO catalogo VALUES (?)', [v])
        return {'base': self.d, 'con': con, 'manifesto': {}, 'cliente': self.d, 'hoje': date(2026, 11, 29)}


class TestSaldoNegativo(Base):
    def _ecf(self, linhas):
        con = duckdb.connect()
        con.execute('CREATE TABLE ecf_0000 (arquivo VARCHAR)')
        con.execute('CREATE TABLE ecf_n630 (arquivo VARCHAR, linha INTEGER, competencia VARCHAR, campos VARCHAR[])')
        con.execute('CREATE TABLE ecf_n670 (arquivo VARCHAR, linha INTEGER, competencia VARCHAR, campos VARCHAR[])')
        for n, (v, arq, ano, desc, val) in enumerate(linhas, 1):
            con.execute(f'INSERT INTO {v} VALUES (?, ?, ?, ?)', [arq, n, f'{ano}-01', ['26', desc, val]])
        return con

    def test_sem_pedido_no_prazo_pedido_e_prescrito(self):
        con = self._ecf([('ecf_n630', 'ECF_2021_a.txt', '2021', 'IMPOSTO DE RENDA A PAGAR', '-20041,87'),
                         ('ecf_n670', 'ECF_2021_a.txt', '2021', 'CSLL A PAGAR', '-5000,00'),
                         ('ecf_n630', 'ECF_2020_a.txt', '2020', 'IMPOSTO DE RENDA A PAGAR', '-9000,00'),   # fora do prazo
                         ('ecf_n630', 'ECF_2019_a.txt', '2019', 'IMPOSTO DE RENDA A PAGAR', '-100,00')])
        (self.d / '1. Documentos' / 'Dados' / 'perdcomp_saldo_credito.json').write_text(json.dumps(
            {'creditos': [{'tipo_credito': 'Saldo Negativo de CSLL', 'periodo': 'Ano-calendário 2021'}]}), encoding='utf-8')
        p = SN.executar(self.d, self.ctx(con))
        i = p['indicios'][0]
        self.assertAlmostEqual(i['valor_referencia'], 20041.87)       # só o IRPJ 2021: CSLL pedida, 2020 e 2019 prescritos
        self.assertEqual(i['categoria'], 'A')

    def test_ultima_ecf_do_ano_prevalece_e_sem_lista_vira_b(self):
        con = self._ecf([('ecf_n630', 'ECF_2023_a.txt', '2023', 'IMPOSTO DE RENDA A PAGAR', '-500,00'),
                         ('ecf_n630', 'ECF_2023_b.txt', '2023', 'IMPOSTO DE RENDA A PAGAR', '3000,00')])   # retificadora
        p = SN.executar(self.d, self.ctx(con))
        self.assertEqual(p['estado'], 'sem_ocorrencia')
        con2 = self._ecf([('ecf_n630', 'ECF_2023_a.txt', '2023', 'IMPOSTO DE RENDA A PAGAR', '-5000,00')])
        self.assertEqual(SN.executar(self.d, self.ctx(con2))['indicios'][0]['categoria'], 'B')


class TestRetencoes(Base):
    def test_acoes_da_central_com_prazo(self):
        (self.d / '1. Documentos' / 'Dados' / 'retencoes_fonte.json').write_text(json.dumps({'fontes': [], 'resumo': {'acoes': [
            {'n': 'R01', 'tipo': 'Oportunidade', 'tema': 'IR de aplicação', 'tributo': 'IR', 'ano': '2020', 'valor': 100},
            {'n': 'R02', 'tipo': 'Oportunidade', 'tema': 'IR de aplicação', 'tributo': 'IR', 'ano': '2023', 'valor': 2500.5,
             'fazer': 'Súmula CARF 80'}]}}), encoding='utf-8')
        p = RET.executar(self.d, self.ctx(duckdb.connect()))
        self.assertAlmostEqual(p['indicios'][0]['valor_referencia'], 2500.5)   # 2020 prescrito

    def test_sem_arquivo_e_sem_fonte(self):
        self.assertEqual(RET.executar(self.d, self.ctx(duckdb.connect()))['estado'], 'sem_fonte')


if __name__ == '__main__':
    unittest.main()
