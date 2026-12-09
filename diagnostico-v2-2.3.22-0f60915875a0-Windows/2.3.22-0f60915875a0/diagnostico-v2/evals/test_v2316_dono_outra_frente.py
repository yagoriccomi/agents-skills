"""P1-15 (2.3.16, caso de referência 17:39): pendência que só o dono de outra frente resolve (família encerrada no 15 e com
achado do 23) vai ao dono com a pendência; o 23 espera sem gastar tentativa e fecha pela saída preservada quando o dono
fecha. Antes: o 23 esgotou três tentativas e a rodada parou com 80 a 97 bloqueados."""
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
from test_supervisor import Base, aceite_falso  # noqa: E402

MSG = ('família CRED_ICMS está como sem_achado no ticket 15, mas o achado T23_ICMS_DIESEL_FRETE do ticket 23 pertence a '
       'ela: o dono muda o estado (investigada, com o achado) ou o achado vai para a família certa')


class TestDonoDeOutraFrente(Base):
    def setUp(self):
        super().setUp()
        self.frente('15', status='done')
        s15 = self.tr.saida('15')
        s15.mkdir(parents=True, exist_ok=True)
        (s15 / 'ok_executor').write_text('ok', encoding='utf-8')
        (s15 / 'julgamento.json').write_text(json.dumps({'familias': {'CRED_ICMS': {'estado': 'sem_achado'}}}),
                                             encoding='utf-8')
        self.frente('23')

        def aceite(cliente, nn):
            r = aceite_falso(cliente, nn)
            if nn == '23':
                j = json.loads((T.Tracker(cliente).saida('15') / 'julgamento.json').read_text(encoding='utf-8'))
                if j['familias']['CRED_ICMS']['estado'] == 'sem_achado':
                    r.falhas = r.falhas + [f'contrato do motor: {MSG}']
            return r
        T.aceite = aceite
        self.roteiro({'15:executor': ['adotar_familia']})

    def test_dono_reaberto_e_ticket_fecha_sem_nova_execucao(self):
        self.assertEqual(self.rodar(), 0)
        c = [x['tickets'] for x in self.chamadas()]
        self.assertEqual(c.count('23'), 1)                         # o 23 não é relançado: revalida a saída preservada
        self.assertEqual(c.count('15'), 1)                         # o dono roda uma vez, com a pendência
        self.assertLess(c.index('23'), c.index('15'))
        self.assertIn('aceite do 23', (self.tr.saida('15') / '_devolucao.md').read_text(encoding='utf-8'))
        for n in ('15', '23'):
            self.assertEqual(self.tr.ticket(n).status, 'done')
        ev = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertTrue(any(e.get('tipo') == 'devolvido' and e.get('ticket', e.get('nn')) in (None, '15') for e in ev))
        self.assertTrue(any(e.get('tipo') == 'revalidado' for e in ev))
        est = json.loads((self.tr.raiz / 'supervisor' / 'estado.json').read_text(encoding='utf-8'))
        self.assertEqual(est['tickets']['23']['reprovacoes'], 0)    # a pendência do dono não conta contra o 23

    def test_falha_propria_continua_com_o_ticket(self):
        self.roteiro({'15:executor': ['adotar_familia'], '23:executor': ['sem_ok', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = [x['tickets'] for x in self.chamadas()]
        self.assertEqual(c.count('23'), 2)                         # a falha própria (saída incompleta) volta ao 23
        self.assertEqual(self.tr.ticket('23').status, 'done')


if __name__ == '__main__':
    unittest.main()
