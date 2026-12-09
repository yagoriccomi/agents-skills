"""caso de referência (execução integrada da 2.3.16): a dinâmica 909 da consulta 021 trouxe a coluna "BAT Situação" em B; o
tema69 lia por posição e quebrou (str - float). Pior: só converter o texto em número trocaria as colunas e concluiria
"exclusão feita" onde a empresa não excluiu o ICMS. A leitura vai pelo cabeçalho; o leiaute original continua valendo."""
import datetime
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tema69_desconto as T69  # noqa: E402


def planilha(arq, com_situacao):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '909 - C180'
    cab = ['Período'] + (['BAT Situação'] if com_situacao else []) + [
        'Soma de Vlr Operacional - CON', 'Soma de Vlr Desconto - CON', 'Soma de Vlr ICMS Rateio',
        'Soma de Vlr Base Cálculo PIS/Cofins', 'Soma de Vlr Base Cálculo - STF', 'Soma de Vlr Diferença Base',
        'Soma de Vlr Diferença PIS', 'Soma de Vlr Diferença Cofins']
    ws.append(['título'])
    ws.append(cab)
    for m in (1, 2):
        ws.append([datetime.datetime(2024, m, 1)] + (['Não excluiu o ICMS'] if com_situacao else []) +
                  [1000.0, 0.0, 180.0, 1000.0, 820.0, 180.0, 2.97, 13.68])
    wb.save(arq)


class TestLer909(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_coluna_a_mais_lida_pelo_cabecalho(self):
        arq = self.d / 'a.xlsx'
        planilha(arq, True)
        ms = T69.ler_909(arq, '202401')
        self.assertEqual([(x['op'], x['desc'], x['icms'], x['base'], x['dif_pis'], x['dif_cofins']) for x in ms],
                         [(1000.0, 0.0, 180.0, 1000.0, 2.97, 13.68)] * 2)
        tot, linhas, nao_excl = T69.avaliar(ms)
        self.assertEqual(len(nao_excl), 2)                      # desconto 0 com ICMS: deixou de excluir

    def test_leiaute_original_igual(self):
        arq = self.d / 'b.xlsx'
        planilha(arq, False)
        ms = T69.ler_909(arq, '202401')
        self.assertEqual(ms[0]['op'], 1000.0)
        self.assertEqual(ms[0]['icms'], 180.0)
        self.assertEqual(ms[0]['dif_cofins'], 13.68)



class TestEtapaComErroVaiAsLimitacoes(unittest.TestCase):
    def test_det_02_registra_a_etapa_que_falhou(self):
        import json
        import types
        from unittest import mock
        import tickets as T
        import supervisor as S
        tmp = Path(tempfile.mkdtemp())
        try:
            cli = tmp / 'X - 1'
            (cli / '2. Diagnóstico').mkdir(parents=True)
            T.iniciar(cli)
            tr = T.Tracker(cli)
            tr.base.mkdir(parents=True, exist_ok=True)
            (tr.base / 'PREPARACAO.md').write_text('| tema69 | erro | 0.4 | TypeError: str - float |', encoding='utf-8')
            (tr.base / 'preparacao.json').write_text(json.dumps({'etapas': [
                {'etapa': 'tema69', 'estado': 'erro', 'erros': ['Traceback', "TypeError: unsupported operand"]},
                {'etapa': 'iss', 'estado': 'ok'}]}), encoding='utf-8')
            with mock.patch.object(S, '_py', return_value=(0, '')):
                S.det_02(tr, types.SimpleNamespace())
            lim = json.loads((tr.saida('02') / 'julgamento.json').read_text(encoding='utf-8'))['limitacoes']
            self.assertTrue(any('tema69' in x and 'TypeError' in x for x in lim), lim)
            self.assertFalse(any('etapa iss' in x for x in lim))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
