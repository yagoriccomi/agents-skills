"""2.3.8: falso SOBREPOSICAO_INEXISTENTE no aceite (112, revalidação 12:09: R24 → R1 do ticket 10, que existe). A
especificação parcial do aceite só tem os achados do ticket; sem a lista completa dos outros produtores, a existência do
id de outro ticket fica para o 90."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import totalizacao as TZ  # noqa: E402
import validar_especificacao as V  # noqa: E402

R24 = [{'id': 'R24_F100', 'valor': 10.0,
        'apresentacao': {'sobreposicao': [{'id': 'R1_F100_EXTEMP_4T24', 'tipo': 'integral'}]}}]


class TestExistenciaNoAceite(unittest.TestCase):
    def setUp(self):
        self.teste = Path(tempfile.mkdtemp()) / 'saidas' / '24' / '_teste'
        self.teste.mkdir(parents=True)
        self.spec = self.teste / 'especificacao.json'

    def test_parcial_sem_lista_externa_nao_acusa(self):
        self.assertIsNone(V.ids_para_existencia(self.spec, R24))
        self.assertEqual(TZ.validar(R24, V.ids_para_existencia(self.spec, R24)), [])

    def test_parcial_com_lista_completa(self):
        (self.teste / 'ids_externos.json').write_text(json.dumps(['R1_F100_EXTEMP_4T24']), encoding='utf-8')
        self.assertEqual(TZ.validar(R24, V.ids_para_existencia(self.spec, R24)), [])
        (self.teste / 'ids_externos.json').write_text(json.dumps(['OUTRO']), encoding='utf-8')
        self.assertTrue(TZ.validar(R24, V.ids_para_existencia(self.spec, R24)))   # inexistente de fato

    def test_especificacao_completa_confere_contra_ela(self):
        spec = Path(tempfile.mkdtemp()) / 'especificacao.json'
        self.assertTrue(TZ.validar(R24, V.ids_para_existencia(spec, R24)))
        self.assertEqual(TZ.validar(R24 + [{'id': 'R1_F100_EXTEMP_4T24', 'valor': 20.0}],
                                    V.ids_para_existencia(spec, R24 + [{'id': 'R1_F100_EXTEMP_4T24'}])), [])


class TestInventarioBat03(unittest.TestCase):
    """CLIENTE_910 119 (2.3.5/2.3.6): o 03 gravava inventario_bat no julgamento.json e o próprio aceite recusava a chave."""

    def test_03_grava_fora_do_julgamento_e_o_aceite_passa(self):
        from types import SimpleNamespace
        import supervisor as S
        import tickets as T
        cli = Path(tempfile.mkdtemp()) / 'EMPRESA - 997'
        d = cli / '2. Diagnóstico'
        for c in ('098', '100', '101'):
            (d / f'{c} - EMPRESA - papel.xlsx').parent.mkdir(parents=True, exist_ok=True)
            (d / f'{c} - EMPRESA - papel.xlsx').write_bytes(b'')
        tr = T.Tracker(cli)
        tr.base.mkdir(parents=True)
        (tr.base / 'bat_leitura.json').write_text(json.dumps({'usar': True, 'estado': 'apta', 'inaplicaveis': [
            {'codigo': '073', 'motivo': 'IPI = N'}], 'ausentes': [], 'consultas_lidas_por_inteiro': {'010': []}}),
            encoding='utf-8')
        orig = S.consultas_sem_roteiro
        self.addCleanup(setattr, S, 'consultas_sem_roteiro', orig)
        S.consultas_sem_roteiro = lambda tr: []
        S.det_03(tr, SimpleNamespace())
        j = json.loads((tr.saida('03') / 'julgamento.json').read_text(encoding='utf-8'))
        self.assertNotIn('inventario_bat', j)
        self.assertTrue((tr.saida('03') / 'inventario_bat.json').is_file())
        self.assertFalse([k for k in j if k not in T.CHAVES_JULGAMENTO])


if __name__ == '__main__':
    unittest.main()
