"""P1-12 (2.3.16): gravação atômica segura com concorrência: temporário único por processo e thread, e nova tentativa
quando o Windows ou a rede recusa o replace por compartilhamento."""
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402


class TestGravar(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_recusa_transitoria_tenta_de_novo(self):
        real = Path.replace
        falhas = {'n': 0}

        def replace_instavel(self_, alvo):
            if falhas['n'] < 3:
                falhas['n'] += 1
                raise PermissionError(13, 'arquivo em uso')
            return real(self_, alvo)
        with mock.patch.object(Path, 'replace', replace_instavel), mock.patch.object(T.time, 'sleep', lambda s: None):
            T._gravar(self.d / 'a.json', '{"x": 1}')
        self.assertEqual((self.d / 'a.json').read_text(encoding='utf-8'), '{"x": 1}')
        self.assertEqual(list(self.d.glob('*.parte')), [])

    def test_recusa_permanente_propaga_sem_deixar_temporario(self):
        def sempre(self_, alvo):
            raise PermissionError(13, 'arquivo em uso')
        with mock.patch.object(Path, 'replace', sempre), mock.patch.object(T.time, 'sleep', lambda s: None):
            with self.assertRaises(PermissionError):
                T._gravar(self.d / 'a.json', 'x')
        self.assertEqual(list(self.d.glob('*.parte')), [])

    def test_threads_no_mesmo_arquivo_terminam_com_um_conteudo_inteiro(self):
        alvo = self.d / 'b.json'
        textos = [f'{i:03d}' * 2000 for i in range(8)]
        erros = []

        def gravar(t):
            try:
                for _ in range(20):
                    T._gravar(alvo, t)
            except Exception as e:                    # noqa: BLE001
                erros.append(e)
        th = [threading.Thread(target=gravar, args=(t,)) for t in textos]
        [x.start() for x in th]
        [x.join() for x in th]
        self.assertEqual(erros, [])
        self.assertIn(alvo.read_text(encoding='utf-8'), textos)
        self.assertEqual(list(self.d.glob('*.parte')), [])


if __name__ == '__main__':
    unittest.main()
