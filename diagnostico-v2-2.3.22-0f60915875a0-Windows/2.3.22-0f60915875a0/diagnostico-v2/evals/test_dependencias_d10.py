"""2.2.8 (D10, caso de referência): ticket que cria os próprios bloqueadores durante a execução.

Cenário real: o 80 (Blocked by 07, frentes) criou as frentes 24 e 25 enquanto rodava; o supervisor as lançou em paralelo;
o 80 terminou antes delas, o `done` levantou "ticket 80 bloqueado por 24, 25" e o 80 ficou claimed sem processo até o
fim da rodada (código 2). Aqui o supervisor deve: identificar o bloqueador novo, preservar a saída, esperar, revalidar o
aceite (ou retomar só o que falta), reconciliar claimed sem processo antes de encerrar, recusar ciclo e duplicata, parar
o ciclo sem progresso e registrar tudo em eventos.jsonl.
"""
import json
import unittest

from test_supervisor import Base, S, T  # noqa: F401  (Base troca o aceite pelo falso: ok_executor na saída)


class _Ajuda:
    def eventos(self, tipo=None):
        linhas = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        return [e for e in linhas if tipo is None or e.get('tipo') == tipo]

    def chamadas_de(self, nn):
        return [c for c in self.chamadas() if c['tickets'] == nn]


class TestD10(_Ajuda, Base):
    def setUp(self):
        super().setUp()
        self.frente('10', status='done')
        self.reabrir('80')

    def eventos(self, tipo=None):
        linhas = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        return [e for e in linhas if tipo is None or e.get('tipo') == tipo]

    def relatorio(self):
        return json.loads((self.tr.raiz / 'supervisor' / 'relatorio.json').read_text(encoding='utf-8'))

    def chamadas_de(self, nn):
        return [c for c in self.chamadas() if c['tickets'] == nn]

    def test_cenario_440_80_cria_24_e_25_espera_e_revalida_sem_nova_execucao(self):
        self.roteiro({'80:executor': ['criar:24,25']})
        self.assertEqual(self.rodar(), 0)
        for n in ('80', '24', '25'):
            self.assertEqual(self.tr.ticket(n).status, 'done', n)
        self.assertEqual(len(self.chamadas_de('80')), 1, 'saída preservada: o 80 não roda de novo')
        self.assertEqual(sorted(e['ticket'] for e in self.eventos('ticket_novo')), ['24', '25'])
        self.assertTrue(any(e['ticket'] == '80' for e in self.eventos('novo_bloqueador')))
        esp = self.eventos('aguardando_dependencias')
        self.assertEqual(esp[0]['ticket'], '80')
        self.assertTrue(esp[0]['saida_preservada'])
        self.assertEqual(self.eventos('revalidado')[0]['ticket'], '80')
        self.assertEqual(self.relatorio()['claimed_sem_processo'], [])
        self.assertTrue((self.tr.saida('80') / 'ok_executor').is_file())
        claims = [e['ts'] for e in self.eventos() if e['ticket'] == '80' and e['para'] == 'claimed']
        self.assertEqual(self.tr.ticket('80').desde, claims[0], 'a revalidação mantém a hora do claim original')

    def test_retomada_da_440_80_claimed_orfao_com_24_e_25_concluidas(self):
        # estado em que a rodada da 440 parou: 80 claimed sem processo, 24 e 25 done, saída do 80 gravada
        for n in ('24', '25'):
            self.frente(n, status='done')
        self.tr.gravar_status('80', 'claimed', 'sup-80')
        self.tr.saida('80').mkdir(parents=True, exist_ok=True)
        (self.tr.saida('80') / 'ok_executor').write_text('ok', encoding='utf-8')
        est = S.Estado(self.tr)
        est.t('80').update(pid=999999999)
        est.gravar()
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.chamadas(), [], 'as 16 frentes e o 80 preservados: nada é refeito')
        self.assertEqual(self.tr.ticket('80').status, 'done')
        self.assertEqual(self.eventos('reconciliado')[0]['resultado'], 'done')

    def test_claimed_orfao_ainda_bloqueado_espera_a_dependencia(self):
        self.frente('24')
        self.tr.gravar_status('80', 'claimed', 'sup-80')
        self.tr.saida('80').mkdir(parents=True, exist_ok=True)
        (self.tr.saida('80') / 'ok_executor').write_text('ok', encoding='utf-8')
        self.assertEqual(self.rodar(), 0)
        self.assertEqual([c['tickets'] for c in self.chamadas()], ['24'])
        self.assertEqual(self.tr.ticket('80').status, 'done')
        self.assertEqual(self.eventos('aguardando_dependencias')[0]['bloqueadores'], ['24'])

    def test_aceite_reprovado_apos_dependencias_retoma_so_o_que_falta(self):
        self.roteiro({'80:executor': ['criar_ruim:24', 'ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas_de('80')
        self.assertEqual(len(c), 2)
        self.assertEqual(c[1]['modo'], 'retomar')
        self.assertEqual(c[0]['sessao'], c[1]['sessao'], 'retoma a sessão do executor, não refaz o ticket')
        self.assertTrue(c[1]['tem_orientacao'])
        self.assertEqual(self.eventos('retomada_parcial')[0]['ticket'], '80')

    def test_ticket_novo_em_ciclo_e_recusado_e_o_criador_avisado(self):
        self.roteiro({'80:executor': ['ciclo:26', 'ok']})
        self.assertEqual(self.rodar(), 0)
        self.assertFalse(list(self.tr.issues.glob('26-*.md')))
        self.assertTrue(list((self.tr.raiz / 'issues_recusados').glob('*26-nova.md')))
        self.assertEqual(self.eventos('ciclo')[0]['criadores'], ['80'])
        c = self.chamadas_de('80')
        self.assertEqual(len(c), 2)
        self.assertTrue(c[1]['tem_orientacao'])
        self.assertEqual(self.tr.ticket('80').status, 'done')
        self.assertEqual(self.relatorio()['claimed_sem_processo'], [])

    def test_ticket_duplicado_e_recusado_sem_refazer_o_criador(self):
        self.roteiro({'80:executor': ['dup:27']})
        self.assertEqual(self.rodar(), 0)
        self.assertFalse(list(self.tr.issues.glob('27-*.md')))
        self.assertIn('10', self.eventos('ticket_duplicado')[0]['motivo'])
        self.assertEqual(len(self.chamadas_de('80')), 1)
        self.assertEqual(self.tr.ticket('80').status, 'done')

    def test_ciclo_sem_progresso_termina_e_nada_fica_claimed(self):
        self.roteiro({'80:executor': ['criar_ruim:24', 'criar_ruim:25', 'criar_ruim:26', 'criar_ruim:27', 'ok']})
        self.assertEqual(self.rodar(), 2)
        self.assertEqual(len(self.chamadas_de('80')), S.MAX_ESPERAS + 1)
        self.assertEqual(self.eventos('sem_progresso')[0]['ticket'], '80')
        rel = self.relatorio()
        self.assertIn('80', rel['esgotados'])
        self.assertEqual(rel['claimed_sem_processo'], [])


if __name__ == '__main__':
    unittest.main()


class TestRevalidacaoPorVersao(_Ajuda, Base):
    """2.2.12 (460): retomada com outra versão reconfere os done pelo aceite novo e retoma só o que falta."""

    def test_done_que_nao_passa_mais_volta_na_sessao_do_executor(self):
        self.frente('10', status='done')
        self.tr.saida('10').mkdir(parents=True, exist_ok=True)
        (self.tr.saida('10') / 'ok_executor').write_text('ok', encoding='utf-8')
        est = S.Estado(self.tr)
        est.t('10').update(sessao_executor='sessao-antiga')
        est.dados['versao_skill'] = '2.2.11'
        est.gravar()
        (self.tr.saida('10') / 'ok_executor').unlink()            # a regra nova reprova a saída fechada
        self.roteiro({'10:executor': ['ok']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas_de('10')
        self.assertEqual(len(c), 1)
        self.assertEqual((c[0]['modo'], c[0]['sessao']), ('retomar', 'sessao-antiga'))
        self.assertTrue(c[0]['tem_orientacao'])
        self.assertEqual(self.eventos('revalidado_por_versao')[0]['ticket'], '10')

    def test_entregavel_acima_de_90_tambem_e_reconferido(self):
        """2.2.13 (460): o 98 fechou sem Sumário; o aceite novo (encerramento) o reabre quando nada abaixo de 90 reabriu."""
        import inspect
        src = inspect.getsource(S.Supervisor._revalidar_versao)
        self.assertIn('if not reabertos:', src)
        self.assertIn('int(t.id) >= 90', src)

    def test_mesma_versao_nao_reconfere(self):
        self.frente('10', status='done')
        est = S.Estado(self.tr)
        est.dados['versao_skill'] = (S.T._ler_json(S.SKILL / 'skill_release.json', {}) or {}).get('versao')
        est.gravar()
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.chamadas_de('10'), [])
