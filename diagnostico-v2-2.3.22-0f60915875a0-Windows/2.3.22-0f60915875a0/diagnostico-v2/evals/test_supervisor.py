"""Testes do supervisor determinístico (scripts/supervisor.py) com worker falso: claim antes do processo, trava contra
execução dupla, falha recuperável retomada na mesma sessão, teto de tentativas, aceite reprovado devolvido ao mesmo
processo, retomada depois da morte do supervisor, roteamento de pendências e revisão em três eixos."""
import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402

FRENTE = """# {nn}: Frente de teste

**O que entrega:** destino de cada item do escopo.
**Blocked by:** 07
**Status:** ready-for-agent
**Tipo:** investigação
**Frente:** iss
**Escopo:** consultas 0{nn}; famílias FAM_{nn}

## Critérios de aceite
- [ ] aceite
"""


def opts(**kw):
    base = dict(alcance='pf', paralelo=3, modelo='opus', esforco='low', intervalo=0.05, abrir_pf=False, claude='',
                comando_worker=f'{sys.executable} {AQUI / "fake_worker.py"}', relancamentos=0, apenas=set())
    base.update(kw)
    return types.SimpleNamespace(**base)


class EscritaPrompt(unittest.TestCase):
    def test_worker_termina_entre_registro_e_escrita(self):
        worker = MagicMock()
        worker.poll.return_value = None

        def registrar(reserva, processo):
            self.assertIs(processo, worker)
            processo.poll.return_value = 7

        def escrever(prompt):
            self.assertEqual(worker.poll(), 7)
            raise BrokenPipeError()

        worker.stdin.write.side_effect = escrever
        with tempfile.TemporaryDirectory() as pasta, patch.object(S.subprocess, 'Popen', return_value=worker), \
                patch.object(S.CTRL, 'registrar_worker', side_effect=registrar):
            tr = types.SimpleNamespace(cli=Path(pasta), raiz=Path(pasta))
            processo = S.Processo(tr, opts(), ['01'], 'teste', 'investigacao', 'prompt local', reserva='teste')
            with processo.out:
                worker.stdin.write.assert_called_once_with('prompt local')
                self.assertEqual(processo.p.poll(), 7)


def aceite_falso(cliente, nn):
    tr = T.Tracker(cliente)
    r = T.Resultado()
    s = tr.saida(nn)
    if nn == '92':
        txt = (tr.raiz / 'revisao.md').read_text(encoding='utf-8') if (tr.raiz / 'revisao.md').is_file() else ''
        r.falhas = [f'sem {e}' for e in ('## Regras', '## Plano', '## Assertividade') if e not in txt]
    elif nn == '93':
        r.falhas = [] if (s / 'ok_verificador93').is_file() and (s / 'ok_executor').is_file() else ['sem verificação']
    elif nn == '96':
        r.falhas = [] if (s / 'ok_conferente96').is_file() else ['sem conferência']
    else:
        r.falhas = [] if (s / 'ok_executor').is_file() else ['saída incompleta']
    return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'EMPRESA - 999'
        (self.cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(self.cli)
        self.tr = T.Tracker(self.cli)
        for t in self.tr.tickets():
            self.tr.gravar_status(t.id, 'done')
            s = self.tr.saida(t.id)
            s.mkdir(parents=True, exist_ok=True)
            for n in ('ok_executor', 'ok_verificador93', 'ok_conferente96'):
                (s / n).write_text('ok', encoding='utf-8')
        (self.tr.raiz / 'revisao.md').write_text('## Regras\n## Plano\n## Assertividade\n', encoding='utf-8')
        self._aceite = T.aceite
        T.aceite = aceite_falso
        S.ESPERA_BASE = 0
        import encerramento              # entregáveis simulados como comprovados (o encerramento tem teste próprio)
        self._verificar = encerramento.verificar
        encerramento.verificar = lambda cliente, alcance='sumario': {'entregue': True}
        est = S.Estado(self.tr)        # rodada da versão atual (a reconferência por troca de versão tem teste próprio)
        est.dados['versao_skill'] = (T._ler_json(S.SKILL / 'skill_release.json', {}) or {}).get('versao')
        est.gravar()

    def tearDown(self):
        import encerramento
        encerramento.verificar = self._verificar
        T.aceite = self._aceite
        shutil.rmtree(self.tmp, ignore_errors=True)

    def reabrir(self, nn):
        self.tr.gravar_status(nn, 'ready-for-agent')
        shutil.rmtree(self.tr.saida(nn), ignore_errors=True)
        if nn == '92':
            (self.tr.raiz / 'revisao.md').unlink()

    def frente(self, nn, status='ready-for-agent'):
        (self.tr.issues / f'{nn}-teste.md').write_text(FRENTE.format(nn=nn).replace('ready-for-agent', status),
                                                     encoding='utf-8')

    def roteiro(self, d):
        (self.cli / 'roteiro_falso.json').write_text(json.dumps(d), encoding='utf-8')

    def chamadas(self):
        p = self.cli / 'chamadas_falsas.jsonl'
        return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()] if p.is_file() else []

    def rodar(self, **kw):
        return S.Supervisor(self.cli, opts(**kw)).rodar()


class TestSupervisor(Base):
    def test_ticket_claimed_antes_do_processo_e_fechado_pelo_aceite(self):
        self.frente('10')
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual(c[0]['status_no_inicio'], {'10': 'claimed'})
        self.assertEqual(self.tr.ticket('10').status, 'done')
        ex = (self.tr.raiz / 'supervisor' / 'execucoes.jsonl').read_text(encoding='utf-8').splitlines()
        self.assertEqual(json.loads(ex[0])['carga_inicial'], 9002)

    def test_falha_recuperavel_retoma_a_mesma_sessao(self):
        self.frente('10')
        self.roteiro({'10:executor': ['crash', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual([x['acao'] for x in c], ['crash', 'ok'])
        self.assertEqual(c[1]['modo'], 'retomar')
        self.assertEqual(c[0]['sessao'], c[1]['sessao'])
        self.assertEqual(self.tr.ticket('10').status, 'done')

    def test_teto_de_tentativas_sem_laco_infinito(self):
        self.frente('10')
        self.roteiro({'10:executor': ['crash']})
        self.assertEqual(self.rodar(), 2)
        self.assertEqual(len(self.chamadas()), S.MAX_FALHAS)
        self.assertEqual(self.tr.ticket('10').status, 'ready-for-agent')
        rel = json.loads((self.tr.raiz / 'supervisor' / 'relatorio.json').read_text(encoding='utf-8'))
        self.assertEqual(rel['esgotados'], ['10'])

    def test_aceite_reprovado_volta_ao_mesmo_processo_com_a_lista(self):
        self.frente('10')
        self.roteiro({'10:executor': ['ruim', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual(c[1]['modo'], 'retomar')
        self.assertTrue(c[1]['tem_orientacao'])

    def test_frentes_em_paralelo_respeitam_o_limite(self):
        for nn in ('10', '11', '12', '13'):
            self.frente(nn)
        self.assertEqual(self.rodar(paralelo=2), 0)
        self.assertTrue(all(self.tr.ticket(n).status == 'done' for n in ('10', '11', '12', '13')))

    def test_trava_impede_execucao_dupla(self):
        self.frente('10')
        self.assertTrue(S.travar_ticket(self.tr, '10', 'a'))
        self.assertFalse(S.travar_ticket(self.tr, '10', 'b'))
        p = self.tr.raiz / 'supervisor' / 'travas' / '10.lock'
        p.write_text(json.dumps({'pid': 999999999}), encoding='utf-8')     # processo morto
        self.assertTrue(S.travar_ticket(self.tr, '10', 'c'))

    def test_segundo_supervisor_recusado(self):
        trava = S.travar_supervisor(self.tr)
        self.assertIsNotNone(trava)
        import os
        self.assertTrue(S.vivo(os.getpid()))
        (trava).write_text(json.dumps({'pid': os.getppid()}), encoding='utf-8')   # outro processo vivo
        self.assertIsNone(S.travar_supervisor(self.tr))

    def test_retomada_depois_da_morte_do_supervisor(self):
        self.frente('10', status='claimed')
        (self.tr.saida('10')).mkdir(parents=True, exist_ok=True)
        (self.tr.saida('10') / 'ok_executor').write_text('ok', encoding='utf-8')
        est = S.Estado(self.tr)
        est.t('10').update(pid=999999999)
        est.gravar()
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.chamadas(), [], 'trabalho já feito: fecha pelo aceite sem novo processo')
        self.assertEqual(self.tr.ticket('10').status, 'done')

    def test_revisao_em_tres_eixos_independentes(self):
        self.reabrir('92')
        self.assertEqual(self.rodar(), 0)
        papeis = sorted(x['papel'] for x in self.chamadas())
        # P0-13: o eixo Assertividade é a auditoria, um auditor por tributo
        self.assertEqual(papeis, ['revisor:Assertividade-FEDERAIS', 'revisor:Assertividade-ICMSIPI',
                                  'revisor:Assertividade-PISCOFINS', 'revisor:Plano', 'revisor:Regras'])
        txt = (self.tr.raiz / 'revisao.md').read_text(encoding='utf-8')
        self.assertTrue(all(f'## {e}' in txt for e in ('Regras', 'Plano', 'Assertividade')))

    def test_93_corrige_e_auditor_independente_verifica(self):
        self.reabrir('93')
        self.roteiro({'93:verificador93': ['ruim', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual([x['papel'] for x in c], ['executor', 'verificador93', 'executor', 'verificador93'])
        self.assertEqual(c[2]['sessao'], c[0]['sessao'], 'o corretor retoma a própria sessão')
        self.assertNotEqual(c[1]['sessao'], c[0]['sessao'], 'o auditor é outro processo')
        self.assertNotEqual(c[3]['sessao'], c[1]['sessao'], 'cada verificação é um auditor novo')

    def test_07_retoma_a_sessao_do_06(self):
        self.reabrir('06')
        self.reabrir('07')
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual([x['tickets'] for x in c], ['06', '07'])
        self.assertEqual(c[1]['modo'], 'retomar')
        self.assertEqual(c[1]['sessao'], c[0]['sessao'])

    def test_roteamento_devolve_ao_dono(self):
        self.frente('10')
        self.frente('11')
        por, sem = S.rotear(self.tr, ['[PENDENCIA] FAMILIA_ESTADO_INCOERENTE: FAM_11 está como pendente_prova',
                                      'conflito em consultas_inventario.011: tickets 10 e 11',
                                      '[AVISO] algo sem dono'])
        self.assertEqual(sorted(por), ['10', '11'])
        self.assertEqual(sem, ['[AVISO] algo sem dono'])
        S.devolver(self.tr, {'11': ['FAM_11 incoerente']}, 'teste')
        self.assertIn('FAM_11 incoerente', (self.tr.saida('11') / '_devolucao.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()


class TestMaquina(Base):
    def test_juncao_sempre_monta_a_especificacao(self):
        # Correção da 451: o supervisor juntava sem montar a especificação; o 94 fechou sobre a especificação antiga.
        chamadas = []
        orig = (T.juntar, T.montar_spec)
        T.juntar = lambda cli, substituir=False: chamadas.append('juntar')
        T.montar_spec = lambda cli: chamadas.append('montar') or []
        try:
            S.juntar_e_montar(self.tr)
        finally:
            T.juntar, T.montar_spec = orig
        self.assertEqual(chamadas, ['juntar', 'montar'])

    def test_fechamento_com_pendencia_devolve_ao_dono(self):
        self.frente('15')
        T.mudar_status(self.cli, '15', 'claimed', agente='x')
        (self.tr.saida('15')).mkdir(parents=True, exist_ok=True)
        (self.tr.saida('15') / 'ok_executor').write_text('ok', encoding='utf-8')
        T.mudar_status(self.cli, '15', 'done')
        orig = S._py
        S._py = lambda *a, **k: (1, '[ERRO] especificação reprovada na validação prévia\n'
                                    '[PENDENCIA] COMPOSICAO_NAO_FECHA: FAM_15 não fecha')
        try:
            ret = S.det_fechar('91')(self.tr, opts())
        finally:
            S._py = orig
        self.assertIn("['15']", ret.msg)                      # a rotina identifica; quem devolve é o supervisor
        sup = S.Supervisor(self.cli, opts())
        sup.preparar()
        self.tr.gravar_status('91', 'claimed')
        sup.devolucao('91', sup.est.t('91'), ret)
        self.assertEqual(self.tr.ticket('15').status, 'ready-for-agent')
        self.assertTrue((self.tr.saida('91') / 'resumo.md').is_file())

    def test_ponto_aberto_de_frente_volta_ao_dono(self):
        # 94 da 451: "ABERTO 1 · consulta ausente: AP_t#_base_credito: FRENTE_credito_ipi_revenda_2023", sem [PENDENCIA].
        self.frente('15')
        (self.tr.saida('15')).mkdir(parents=True, exist_ok=True)
        (self.tr.saida('15') / 'julgamento.json').write_text(json.dumps(
            {'frentes': [{'chave': 'credito_ipi_revenda_2023', 'consulta': 'AP_t15_base_credito'}]}), encoding='utf-8')
        msgs = S._mensagens('Recibos: x\nABERTO 1 · consulta ausente: AP_t#_base_credito: FRENTE_credito_ipi_revenda_2023\n'
                            'PENDÊNCIA · CHECKLIST_PONTO_A_PONTO · roteiro: 1 ponto')
        por, _ = S.rotear(self.tr, msgs)
        self.assertEqual(list(por), ['15'])

    def test_maquina_espera_trabalho_local_sem_virar_agente(self):
        # 451: com a 15 aberta, o 94 caiu no ramo de agente e esgotou 3 tentativas à toa.
        self.frente('15')
        self.reabrir('94')
        sup = S.Supervisor(self.cli, opts())
        sup.preparar()
        lancados = []
        sup.iniciar_ticket = lambda lote: lancados.append(lote)
        sup.deterministico = lambda nn: lancados.append(['maq', nn])
        sup.passo()
        self.assertEqual(lancados, [['15']])

    def test_revisao_registrada_na_versao_final(self):
        v = self.tr.an / 'Execucoes PF' / 'diagnosticos' / '20261126T000000Z-x'
        v.mkdir(parents=True)
        (v / 'achados.json').write_text('{}', encoding='utf-8')
        (self.tr.raiz / 'revisao.md').write_text('## Assertividade\n- RV-A1 [Alto] 98 — prazo fora\n- RV-A2 [Baixo] rótulo\n',
                                                 encoding='utf-8')
        import auditoria_pareto as AP
        def prova(codigo):
            tr_local = self.tr
            rv = AP.apontamentos(tr_local)[codigo]
            fontes = [str(tr_local.raiz / 'revisao.md')]
            hashes = AP._dependencias_rv(tr_local, [], fontes)
            return dict(rv_sha=rv['rv_sha'], fontes=fontes, hashes=hashes, vinculo=AP._vinculo(rv, hashes))
        (self.tr.saida('93') / 'verificacao.json').write_text(json.dumps({'verificador': 'aud', 'itens': {
            'RV-A1': {**prova('RV-A1'), 'estado': 'resolvido', 'evidencia': 'e-mail linha 104'}}}), encoding='utf-8')
        destino = S.registrar_revisao(self.tr)
        r = json.loads(destino.read_text(encoding='utf-8'))
        self.assertEqual([(a['id'], a['gravidade'], a['tratamento']) for a in r['apontamentos']],
                         [('RV-A1', 'alta', 'corrigido'), ('RV-A2', 'baixa', 'pendente')])
        sys.path.insert(0, str(AQUI.parent / 'scripts'))
        from conferir_entrega import conferir_revisao
        self.assertEqual(conferir_revisao(destino)[0], [])
