"""P1-02/03 (2.3.16): o cache do aceite não cai por mudança de status de outro ticket e cai por mudança material
(saída, consulta, base, código). O veredito da existência dos ids externos é o mesmo de antes."""
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402


def frente(raiz, nn, rec, status='done'):
    (raiz / 'issues' / f'{nn}-f.md').write_text(f'# {nn}: F\n\n**Blocked by:** 07\n**Status:** {status}\n', encoding='utf-8')
    s = raiz / 'saidas' / nn
    s.mkdir(parents=True, exist_ok=True)
    (s / 'recortes.py').write_text(rec, encoding='utf-8')
    (s / 'julgamento.json').write_text('{}', encoding='utf-8')


class TestIdsExternos(unittest.TestCase):
    def setUp(self):
        self.cli = Path(tempfile.mkdtemp()) / 'X - 1'
        self.raiz = self.cli / '2. Diagnóstico' / '.scratch' / 'diagnostico'
        (self.raiz / 'issues').mkdir(parents=True)
        frente(self.raiz, '10', 'def levantar_t10(ctx):\n    ctx.registrar(id="O1", apresentacao={"sobreposicao": [{"id": "R2", "tipo": "integral"}]})\n')
        frente(self.raiz, '20', 'def levantar_t20(ctx):\n    ctx.registrar(id="R2")\n')
        frente(self.raiz, '30', 'def levantar_t30(ctx):\n    ctx.registrar(id="R3")\n')
        self.tr = T.Tracker(str(self.cli))
        self.teste = self.tr.saida('10') / '_teste'

    def tearDown(self):
        shutil.rmtree(self.cli.parent, ignore_errors=True)

    def conteudo(self):
        arq = T._ids_externos(self.tr, '10', self.teste)
        return arq.read_text(encoding='utf-8') if arq else None

    def test_status_de_outro_ticket_nao_muda_a_lista(self):
        antes = self.conteudo()
        mtime = (self.teste / 'ids_externos.json').stat().st_mtime_ns
        time.sleep(0.01)
        self.tr.gravar_status('30', 'ready-for-agent')
        self.assertEqual(self.conteudo(), antes)
        self.assertEqual((self.teste / 'ids_externos.json').stat().st_mtime_ns, mtime)   # nem regravado
        self.assertEqual(json.loads(antes), ['R2'])

    def test_id_citado_inexistente_com_produtor_aberto_fica_para_o_90(self):
        frente(self.raiz, '20', 'def levantar_t20(ctx):\n    ctx.registrar(id="R9")\n', status='claimed')
        self.assertIsNone(self.conteudo())

    def test_id_citado_inexistente_com_todos_done_acusa(self):
        frente(self.raiz, '20', 'def levantar_t20(ctx):\n    ctx.registrar(id="R9")\n')
        self.assertEqual(json.loads(self.conteudo()), [])               # R2 não existe: a conferência acusa


class TestChaveTestar(unittest.TestCase):
    def setUp(self):
        self.cli = Path(tempfile.mkdtemp()) / 'X - 1'
        self.raiz = self.cli / '2. Diagnóstico' / '.scratch' / 'diagnostico'
        (self.raiz / 'issues').mkdir(parents=True)
        frente(self.raiz, '10', 'def levantar_t10(ctx):\n    pass\n')
        frente(self.raiz, '20', 'def levantar_t20(ctx):\n    pass\n')
        (self.cli / '2. Diagnóstico' / '012 - x.xlsx').write_bytes(b'abc')
        self.base = self.cli / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'papeis'
        self.base.mkdir(parents=True)
        (self.base / 'p.json').write_text('{}', encoding='utf-8')
        self.tr = T.Tracker(str(self.cli))
        self.teste = self.tr.saida('10') / '_teste'
        self.teste.mkdir(parents=True)
        (self.teste / 'm.py').write_text('x', encoding='utf-8')
        (self.teste / 'e.json').write_text('{}', encoding='utf-8')
        self.spec = {'consultas': {'012': {'arquivo': '2. Diagnóstico/012 - *.xlsx'}}}

    def tearDown(self):
        shutil.rmtree(self.cli.parent, ignore_errors=True)

    def chave(self):
        return T._chave_testar(self.tr, '10', self.spec, self.teste / 'e.json', self.teste / 'm.py', None)

    def test_status_nao_muda_e_material_muda(self):
        k = self.chave()
        self.tr.gravar_status('20', 'ready-for-agent')
        self.assertEqual(self.chave(), k)
        (self.cli / '2. Diagnóstico' / '012 - x.xlsx').write_bytes(b'abcd')          # consulta mudou
        self.assertNotEqual(self.chave(), k)
        k2 = self.chave()
        (self.base / 'p.json').write_text('{"novo": 1}', encoding='utf-8')            # papel da rotina mudou
        self.assertNotEqual(self.chave(), k2)
        k3 = self.chave()
        (self.tr.saida('10') / 'julgamento.json').write_text('{"a": 1}', encoding='utf-8')   # a própria saída mudou
        self.assertNotEqual(self.chave(), k3)
        k4 = self.chave()
        (self.teste / 'cache_qualquer.pkl').write_bytes(b'1')                         # o _teste não entra
        self.assertEqual(self.chave(), k4)
        (self.base.parent / 'cache_universo.json').write_text('{"x": 1}', encoding='utf-8')   # cache de contagem
        self.assertEqual(self.chave(), k4)

    def test_registro_do_modelo_e_cache_do_universo_nao_regravam_igual(self):
        import recibos_checklist as RC
        arq = self.base.parent / 'cache_universo.json'
        RC.gravar_se_mudou(arq, {'a': 1})
        m = arq.stat().st_mtime_ns
        time.sleep(0.01)
        self.assertFalse(RC.gravar_se_mudou(arq, {'a': 1}))
        self.assertEqual(arq.stat().st_mtime_ns, m)


if __name__ == '__main__':
    unittest.main()
