"""2.3.6: cabeçalho do decisoes.md quando a fixação da versão já o criou (CLIENTE_910 119: o 01 esgotou na largada) e existência
do id de sobreposição de outro ticket no teste por ticket quando os outros produtores já concluíram (auditoria da 112)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import supervisor as S  # noqa: E402
import tickets as T  # noqa: E402
import totalizacao as TZ  # noqa: E402


class TestDecisoes01(unittest.TestCase):
    def test_versao_gravada_antes_do_01_nao_impede_o_cabecalho(self):
        cli = Path(tempfile.mkdtemp()) / 'EMPRESA - 998'
        tr = T.Tracker(cli)
        tr.raiz.mkdir(parents=True)
        linha = '- Versão da skill desta execução: 2.3.6 (x), hash abc.'
        (tr.raiz / 'decisoes.md').write_text(linha + '\n', encoding='utf-8')
        S.det_01(tr, SimpleNamespace(alcance='sumario', modelo='opus', esforco='low'))
        txt = (tr.raiz / 'decisoes.md').read_text(encoding='utf-8')
        self.assertIn('**Alcance:**', txt)
        self.assertIn('**Modelo:**', txt)
        self.assertIn(linha, txt)                           # a linha da versão fixada é preservada
        S.det_01(tr, SimpleNamespace(alcance='sumario', modelo='opus', esforco='low'))
        self.assertEqual((tr.raiz / 'decisoes.md').read_text(encoding='utf-8').count('**Alcance:**'), 1)   # idempotente


class TestIdsExternos(unittest.TestCase):
    def test_motor_usa_os_ids_externos_no_teste_parcial(self):
        import levantamento as L
        tmp = Path(tempfile.mkdtemp()) / 'ids.json'
        tmp.write_text(json.dumps(['R1_OUTRA']), encoding='utf-8')
        a = [{'id': 'R24', 'valor': 1.0, 'apresentacao': {'sobreposicao': [{'id': 'R1_NAO_HA', 'tipo': 'integral'}]}}]
        self.assertTrue(TZ.validar(a, {'R24'} | {'R1_OUTRA'}))           # o motor recebe os externos e acusa
        self.assertFalse(TZ.validar(a, None))                            # sem externos (produtor aberto): fica para o 90
        src = Path(L.__file__).read_text(encoding='utf-8')
        self.assertIn('DIAG_V2_IDS_EXTERNOS', src)


if __name__ == '__main__':
    unittest.main()
