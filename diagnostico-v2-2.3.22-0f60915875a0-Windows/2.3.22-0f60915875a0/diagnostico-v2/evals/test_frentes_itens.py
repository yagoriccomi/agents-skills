import sys
import tempfile
import unittest
from pathlib import Path

import duckdb
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from frentes_itens import executar


class TestConsultaDeEntradas(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.diagnostico = Path(pasta.name)
        self.saida = self.diagnostico / 'trilhas'
        self.saida.mkdir()
        self.vazias = self.diagnostico / 'consultas vazias'
        self.vazias.mkdir()
        self.colunas = ['Registros', 'Conta Contábil', 'Vlr Base Cálculo Cofins', 'Vlr Desconto Item', 'Vlr ICMS']

    def gravar_consulta(self, pasta, colunas, linhas=()):
        livro = openpyxl.Workbook()
        aba = livro.active
        aba.title = 'Planilha'
        aba.append(colunas)
        for linha in linhas:
            aba.append(linha)
        livro.save(pasta / '010 - Entradas.xlsx')
        livro.close()

    def gravar_revisao_ncm(self, *linhas):
        with duckdb.connect() as con:
            con.execute('''create table revisao (
                origem varchar, arquivo varchar, aba varchar, linha bigint,
                periodo varchar, cst_cofins varchar, cst_pis varchar, pis decimal(24,2),
                cofins decimal(24,2), cnpj varchar, ncm8 varchar, regra_efetiva varchar,
                natureza varchar, valor decimal(24,2), cfop varchar
            )''')
            for linha in linhas:
                con.execute('insert into revisao values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', linha)
            con.table('revisao').write_parquet(str(self.saida / 'Revisão NCM - linhas.parquet'))

    def linha_revisao(self, numero):
        return ('037', '010 - Entradas.xlsx', 'Planilha', numero, '01/12/2026', '50', '50',
                '1.00', '2.00', '00000000000000', '72081000', '70', '02', '150.00', '2102')

    def test_consulta_so_com_cabecalho_encerra_quatro_triagens_com_universo_zero(self):
        self.gravar_consulta(self.vazias, self.colunas)
        self.gravar_revisao_ncm()

        resultado = executar(self.diagnostico, self.saida)

        for frente in ('010_IND', '010_PRE', '010_POS', '010_F100'):
            with self.subTest(frente=frente):
                dados = resultado[frente]
                self.assertEqual(dados['estado'], 'triagem executada', dados)
                self.assertEqual((dados['universo'], dados['candidatas'], dados['demais']), (0, 0, 0))
                with duckdb.connect() as con:
                    linhas = con.execute(
                        'select count(*) from read_parquet(?)', [str(self.saida / dados['detalhe'])]
                    ).fetchone()[0]
                    self.assertEqual(linhas, 0)

    def test_consulta_ausente_permanece_pendente(self):
        self.gravar_revisao_ncm()
        frente = executar(self.diagnostico, self.saida)['010_F100']
        self.assertEqual(frente['estado'], 'pendente de execução')
        self.assertEqual(frente['erro'], 'Base da consulta 010 indisponível')

    def test_arquivo_sem_cabecalho_da_consulta_permanece_pendente(self):
        self.gravar_consulta(self.vazias, ['Coluna sem relação com as entradas'])
        self.gravar_revisao_ncm()
        self.assertEqual(executar(self.diagnostico, self.saida)['010_F100']['estado'], 'pendente de execução')

    def test_consulta_com_linha_de_dados_fora_da_revisao_permanece_pendente(self):
        self.gravar_consulta(self.vazias, self.colunas, [('F100', '1', '150.00', '0', '0')])
        self.gravar_revisao_ncm()
        self.assertEqual(executar(self.diagnostico, self.saida)['010_F100']['estado'], 'pendente de execução')

    def test_cruzamento_perdendo_linha_permanece_pendente(self):
        self.gravar_consulta(self.diagnostico, self.colunas, [('F100', '1', '150.00', '0', '0')])
        self.gravar_revisao_ncm(self.linha_revisao(2), self.linha_revisao(3))
        frente = executar(self.diagnostico, self.saida)['010_F100']
        self.assertEqual(frente['estado'], 'pendente de execução')
        self.assertEqual(frente['erro'], '1 linhas cruzadas de 2 linhas de origem')

    def test_cruzamento_com_linha_de_dados_mantem_a_triagem(self):
        self.gravar_consulta(self.diagnostico, self.colunas, [('F100', '1', '150.00', '0', '0')])
        self.gravar_revisao_ncm(self.linha_revisao(2))
        frente = executar(self.diagnostico, self.saida)['010_F100']
        self.assertEqual((frente['estado'], frente['universo'], frente['candidatas']),
                         ('triagem executada', 1, 1), frente)


if __name__ == '__main__':
    unittest.main()
