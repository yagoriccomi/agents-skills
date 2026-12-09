"""caso de referência (2.3.15, 15:47): o claim falhou ao gravar o status (WinError 5) e a trava do ticket ficou com o pid do
próprio supervisor, vivo; o ticket nunca mais foi lançado. O claim libera a trava quando falha, e a trava própria órfã
(ticket fora de execução e de validação, de volta à fila) é liberada antes do próximo claim."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
from test_supervisor import Base, opts  # noqa: E402


class TestTravaDoClaim(Base):
    def sup(self):
        s = S.Supervisor(self.cli, opts())
        s.est = S.Estado(self.tr)
        return s

    def lock(self, nn):
        return self.tr.raiz / 'supervisor' / 'travas' / f'{nn}.lock'

    def test_falha_ao_gravar_o_status_libera_a_trava(self):
        self.frente('13')
        s = self.sup()
        with mock.patch.object(T, 'mudar_status', side_effect=PermissionError(13, 'Acesso negado')):
            with self.assertRaises(PermissionError):
                s.claim('13', 'sup-13')
        self.assertFalse(self.lock('13').exists())
        self.assertTrue(s.claim('13', 'sup-13'))                     # a volta seguinte lança
        self.assertEqual(self.tr.ticket('13').status, 'claimed')

    def test_trava_propria_orfa_e_liberada(self):
        self.frente('13')
        S.travar_ticket(self.tr, '13', 'sup-13')                        # sobra de um claim antigo deste processo
        s = self.sup()
        self.assertTrue(s.claim('13', 'sup-13'))
        ev = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertTrue(any(e.get('tipo') == 'trava_orfa' for e in ev))

    def test_trava_de_ticket_em_validacao_nao_e_mexida(self):
        self.frente('13')
        S.travar_ticket(self.tr, '13', 'sup-13')
        s = self.sup()
        s.validando.append({'nns': ['13'], 'fut': None, 'aplicar': None, 'origem': 't', 'desde': 0})
        self.assertFalse(s.claim('13', 'sup-13'))
        self.assertTrue(self.lock('13').exists())


if __name__ == '__main__':
    unittest.main()
