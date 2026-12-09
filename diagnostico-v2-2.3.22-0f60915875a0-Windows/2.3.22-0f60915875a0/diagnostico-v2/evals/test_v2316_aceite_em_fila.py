"""P1-07 (2.3.16): o aceite de quem terminou roda em fila e a volta do supervisor segue recolhendo e despachando workers
independentes. O ticket fica claimed até o resultado ser aplicado (dependente não começa antes), ticket em validação não é
órfão, e dependência que reabre durante a validação faz o ticket esperar com a saída preservada."""
import json
import sys
import time
import types
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
from test_supervisor import Base, FRENTE, aceite_falso, opts  # noqa: E402


class TestAceiteEmFila(Base):
    def frente_dep(self, nn, bloqueador):
        (self.tr.issues / f'{nn}-teste.md').write_text(
            FRENTE.format(nn=nn).replace('**Blocked by:** 07', f'**Blocked by:** {bloqueador}'), encoding='utf-8')

    def test_worker_independente_roda_enquanto_o_aceite_valida(self):
        self.frente('10')
        self.frente('20')
        self.frente_dep('30', '10')
        visto = {}

        def aceite_lento(cliente, nn):
            if nn == '10' and 'durante' not in visto:
                # segura o aceite do 10 até o worker do 20 ter sido despachado (ou desiste em 30 s)
                fim = time.time() + 30
                while time.time() < fim and not any(c['tickets'] == '20' for c in self.chamadas()):
                    time.sleep(0.05)
                visto['durante'] = any(c['tickets'] == '20' for c in self.chamadas())
                visto['status_10'] = T.Tracker(cliente).ticket('10').status
                visto['30_comecou'] = any(c['tickets'] == '30' for c in self.chamadas())
            return aceite_falso(cliente, nn)

        T.aceite = aceite_lento
        self.assertEqual(self.rodar(paralelo=1), 0)
        self.assertTrue(visto['durante'], 'a volta ficou parada no aceite do 10')
        self.assertEqual(visto['status_10'], 'claimed')        # o resultado ainda não foi aplicado
        self.assertFalse(visto['30_comecou'])                   # dependente do 10 não começa antes do done
        ordem = [c['tickets'] for c in self.chamadas()]
        self.assertLess(ordem.index('10'), ordem.index('30'))
        for n in ('10', '20', '30'):
            self.assertEqual(self.tr.ticket(n).status, 'done')
        met = (self.tr.raiz / 'supervisor' / 'metricas.jsonl').read_text(encoding='utf-8')
        self.assertIn('"validacao"', met)

    def test_modo_sincrono_continua_valido(self):
        self.frente('10')
        self.assertEqual(self.rodar(aceite_em_fila=False), 0)
        self.assertEqual(self.tr.ticket('10').status, 'done')

    def test_reprovado_na_fila_volta_ao_mesmo_processo(self):
        self.frente('10')
        self.roteiro({'10:executor': ['sem_ok', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual(len(c), 2)
        self.assertEqual(c[0]['sessao'], c[1]['sessao'])
        self.assertEqual(self.tr.ticket('10').status, 'done')


class TestEstadoDaFila(Base):
    def sup(self):
        s = S.Supervisor(self.cli, opts())
        s.est = S.Estado(self.tr)
        return s

    def test_ticket_em_validacao_nao_e_orfao(self):
        self.frente('10', status='claimed')
        s = self.sup()
        chamou = []
        s.reconciliar = lambda nn, origem: chamou.append(nn)
        s.validando.append({'nns': ['10'], 'fut': None, 'aplicar': None, 'origem': 't', 'desde': 0})
        s._orfaos('fim')
        self.assertEqual(chamou, [])
        s.validando.clear()
        s._orfaos('fim')
        self.assertEqual(chamou, ['10'])

    def test_dependencia_reaberta_durante_a_validacao_espera(self):
        self.frente('10', status='claimed')
        self.tr.gravar_status('07', 'ready-for-agent')
        s = self.sup()
        p = types.SimpleNamespace(sessao='sess-1', papel='executor', nns=['10'])
        s._aplicar_aceite(p, ['10'], {}, {'10': T.Resultado()})
        self.assertEqual(self.tr.ticket('10').status, 'ready-for-agent')
        ag = s.est.t('10')['aguardando']
        self.assertEqual(ag['bloqueadores'], ['07'])
        self.assertEqual(ag['sessao'], 'sess-1')
        ev = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertTrue(any(e.get('tipo') == 'aguardando_dependencias' and e.get('origem') == 'validacao' for e in ev))


if __name__ == '__main__':
    unittest.main()
