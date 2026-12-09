"""P1 (2.3.16): leitura das fontes da conferência de origem com cache por assinatura do conteúdo. O resultado é o mesmo
com e sem cache; o arquivo mudado (mesmo nome, mesmo tamanho) invalida."""
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402
import memoria as MEM  # noqa: E402
import metricas as MET  # noqa: E402


def planilha(arq, valor):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Base'
    ws.append(['Chave', 'Valor'])
    for i in range(1, 6):
        ws.append([f'k{i}', valor * i])
    wb.save(arq)


class TestCacheFontes(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        (self.raiz / '2. Diagnóstico').mkdir()
        self.arq = self.raiz / '2. Diagnóstico' / 'fonte.xlsx'
        planilha(self.arq, 10)
        self.met = self.raiz / 'met.jsonl'
        os.environ['DIAG_V2_METRICAS'] = str(self.met)
        MEM._CACHE_FONTES.clear()
        MEM._CACHE_MAPAS.clear()
        MEM._SIG.clear()

    def tearDown(self):
        os.environ.pop('DIAG_V2_METRICAS', None)
        shutil.rmtree(self.raiz, ignore_errors=True)

    def caches(self):
        return [e['cache'] for e in MET.ler(self.met) if e['tipo'] == 'leitura_fonte']

    def test_mesmo_resultado_e_uma_leitura_so(self):
        a = MEM.ler_fonte(self.raiz, '2. Diagnóstico/fonte.xlsx')
        b = MEM.ler_fonte(self.raiz, '2. Diagnóstico/fonte.xlsx')
        MEM._CACHE_FONTES.clear()
        c = MEM.ler_fonte(self.raiz, '2. Diagnóstico/fonte.xlsx')       # outro processo: disco
        pd.testing.assert_frame_equal(a, b)
        pd.testing.assert_frame_equal(a, c)
        self.assertEqual(self.caches(), ['miss', 'hit_memoria', 'hit_disco'])

    def test_conteudo_mudado_invalida(self):
        MEM.ler_fonte(self.raiz, '2. Diagnóstico/fonte.xlsx')
        st = self.arq.stat()
        planilha(self.arq, 20)
        os.utime(self.arq, ns=(st.st_atime_ns, st.st_mtime_ns))           # mesma data: só o conteúdo muda
        MEM._SIG.clear()
        df = MEM.ler_fonte(self.raiz, '2. Diagnóstico/fonte.xlsx')
        self.assertEqual(float(df['Valor'].iloc[0]), 20.0)
        self.assertEqual(self.caches()[-1], 'miss')

    def test_conferencia_de_origem_igual_com_cache(self):
        linhas = pd.DataFrame({'ck': [f'k{i}' for i in range(1, 6)], 'v': [10.0 * i for i in range(1, 6)]})
        decl = {'tipo': 'linha', 'fonte': '2. Diagnóstico/fonte.xlsx', 'campo': 'Valor', 'chave': {'ck': 'Chave'}}
        r1 = MEM.conferir_origem(self.raiz, 'v', decl, linhas)
        MEM._CACHE_FONTES.clear()
        MEM._CACHE_MAPAS.clear()
        r2 = MEM.conferir_origem(self.raiz, 'v', decl, linhas)
        self.assertEqual(r1, r2)
        self.assertEqual(r1[0], [])
        linhas.loc[0, 'v'] = 999.0
        self.assertTrue(MEM.conferir_origem(self.raiz, 'v', decl, linhas)[0])      # divergência continua acusada


if __name__ == '__main__':
    unittest.main()
