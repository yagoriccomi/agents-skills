"""2.3.0: versão imutável por execução (pedido do Diego; 112 pegou a skill alterada no meio da execução)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import versoes  # noqa: E402


class _Versoes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {'DIAG_V2_VERSOES': str(self.tmp / 'versoes'),
                                                'DIAG_V2_BAT': str(self.tmp / 'sem_bat')})
        self.env.start()
        self.addCleanup(self.env.stop)


class TestPublicacao(_Versoes):
    def test_publica_uma_vez_e_confere_integridade(self):
        a = versoes.publicar()
        b = versoes.publicar()
        self.assertEqual(a, b)                                   # mesma árvore, mesmo hash, sem cópia nova
        self.assertEqual(versoes.conferir(a['caminho']), [])
        self.assertEqual(len([h for h in versoes.listar() if h['acao'] == 'publicada']), 1)
        alvo = Path(a['caminho']) / 'diagnostico-v2' / 'scripts' / 'tickets.py'
        alvo.write_text(alvo.read_text(encoding='utf-8') + '\n# alterado\n', encoding='utf-8')
        self.assertTrue(any('alterado: diagnostico-v2/scripts/tickets.py' in f for f in versoes.conferir(a['caminho'])))

    def test_tres_irmas_na_versao(self):
        a = versoes.publicar()
        for s in versoes.IRMAS:
            self.assertTrue((Path(a['caminho']) / s).is_dir(), s)


class TestFixacao(_Versoes):
    def raiz(self):
        r = self.tmp / 'cliente' / '2. Diagnóstico' / '.scratch' / 'diagnostico'
        r.mkdir(parents=True)
        return r

    def test_fixar_registra_versao_decisoes_e_bat(self):
        r = self.raiz()
        reg = versoes.fixar(r, versoes.publicar())
        self.assertEqual(versoes.versao_da_execucao(r)['hash'], reg['hash'])
        self.assertIn('Versão da skill desta execução', (r / 'decisoes.md').read_text(encoding='utf-8'))
        self.assertIn('bat', reg)

    def test_adocao_e_migracao_registradas_em_adr(self):
        r = self.raiz()
        versoes.fixar(r, versoes.publicar(), origem='adocao', anterior='2.2.12')
        reg = versoes.migrar(r, versoes.publicar(), 'correção da totalização')
        self.assertEqual(reg['migracoes'][-1]['motivo'], 'correção da totalização')
        adrs = sorted((r.parent.parent / 'docs' / 'adr').glob('*.md'))
        self.assertEqual([p.name[5:] for p in adrs], ['adocao-de-versao.md', 'migracao-de-versao.md'])

    def test_supervisor_relanca_da_copia_fixada_e_para_se_ela_mudar(self):
        import supervisor as S
        import tickets as T
        cli = self.tmp / 'cliente'
        (cli / '2. Diagnóstico').mkdir(parents=True)
        tr = T.Tracker(cli)
        o = type('O', (), {'migrar_versao': ''})()
        with mock.patch.dict(os.environ, {'DIAG_V2_FIXADA': ''}), mock.patch.object(S.subprocess, 'call',
                                                                                     return_value=0) as call:
            self.assertEqual(S.executar_na_versao_fixada(tr, o, ['rodar', str(cli)]), 0)
            cmd, env = call.call_args[0][0], call.call_args[1]['env']
            pin = versoes.versao_da_execucao(tr.raiz)
            self.assertEqual(Path(cmd[4]), Path(pin['caminho']) / 'diagnostico-v2' / 'scripts' / 'supervisor.py')
            self.assertEqual(env['DIAG_V2_FIXADA'], '1')
            # a instalada mudar não muda a execução: continua a mesma versão fixada
            self.assertEqual(versoes.versao_da_execucao(tr.raiz)['hash'], pin['hash'])
            alvo = Path(pin['caminho']) / 'diagnostico-v2' / 'SKILL.md'
            alvo.write_text('mudou', encoding='utf-8')
            self.assertEqual(S.executar_na_versao_fixada(tr, o, ['rodar', str(cli)]), 5)

    def test_vigiar_nao_relanca_quando_a_versao_foi_alterada(self):
        import supervisor as S
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest import mock
        with mock.patch.dict(os.environ, {'DIAG_V2_FIXADA': ''}), \
                mock.patch.object(S.EX, 'selecionar', return_value=SimpleNamespace(fornecedor='codex')), \
                mock.patch.object(S.CTRL, 'exclusao', return_value=nullcontext()), \
                mock.patch.object(S.CTRL, 'verificar_pausa'), \
                mock.patch.object(S, 'executar_na_versao_fixada', return_value=5) as fixar:
            self.assertEqual(S.main(['vigiar', str(self.tmp / 'cliente')]), 5)
        fixar.assert_called_once()


if __name__ == '__main__':
    unittest.main()


class TestConferencia96(unittest.TestCase):
    def setUp(self):
        import tickets as T
        self.T = T
        self.cli = Path(tempfile.mkdtemp()) / 'CLIENTE - 900'
        (self.cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(self.cli)
        self.tr = T.Tracker(self.cli)
        pac = self.tr.an / 'Execucoes PF' / 'diagnosticos' / '20261127T000000Z-abc'
        pac.mkdir(parents=True)
        ach = [{'id': 'R1', 'tipo': 'Risco', 'status': 'pendente', 'valor': 4711821.33, 'apresentacao': {'classe': 'estimada'}},
               {'id': 'R24', 'tipo': 'Risco', 'status': 'pendente', 'valor': 2734774.40,
                'apresentacao': {'classe': 'estimada', 'sobreposicao': [{'id': 'R1', 'tipo': 'integral'}]}}]
        (pac / 'achados.json').write_text(json.dumps({'achados': ach}), encoding='utf-8')
        (pac / 'carteira.json').write_text(json.dumps({'totais': {}}), encoding='utf-8')
        (pac / 'revisao_independente.json').write_text('{}', encoding='utf-8')
        self.e = self.tr.raiz / 'entrega.md'

    def test_assinatura_vale_ate_a_entrega_mudar_e_exige_o_liquido(self):
        self.e.write_text('Riscos estimados: R$ 7.446.595,73\nConferido por: x · hoje\n', encoding='utf-8')
        self.T.assinar_96(self.cli, 'x')
        f = self.T.checar_assinatura_96(self.tr)
        self.assertTrue(any('R$ 4.711.821,33' in m for m in f), f)              # o líquido (R24 contido no R1)
        self.e.write_text('Riscos estimados: líquido R$ 4.711.821,33 (bruto R$ 7.446.595,73)\nConferido por: x · hoje\n',
                          encoding='utf-8')
        self.assertTrue(any('mudou depois da assinatura' in m for m in self.T.checar_assinatura_96(self.tr)))
        self.T.assinar_96(self.cli, 'x')
        self.assertEqual(self.T.checar_assinatura_96(self.tr), [])


class TestDefeitosOperacionais112(unittest.TestCase):
    def test_status_open_e_normalizado_pelo_supervisor(self):
        import inspect
        import supervisor as S
        src = inspect.getsource(S.Supervisor._vigiar_tickets)
        self.assertIn("if t.status not in T.ESTADOS:", src)
        self.assertIn("status_normalizado", src)

    def test_validacao90_resolve_os_dois_lados(self):
        import inspect
        import tickets as T
        self.assertIn('pasta = pasta.resolve()', inspect.getsource(T._aceite_fixo))

    def test_dinamica_com_origem_na_propria_aba_e_aba_comum(self):
        import trilhas_auto
        import zipfile
        tmp = Path(tempfile.mkdtemp()) / 'x.xlsx'
        with zipfile.ZipFile(tmp, 'w') as z:
            z.writestr('xl/workbook.xml', '<x/>')
        with mock.patch('conferir_trilhas.origens_dinamicas', return_value={'02 · DRE - ECF'}):
            out = trilhas_auto.abas_dinamicas(tmp, {'02 · DRE - ECF': {'parte': 'xl/worksheets/sheet3.xml'}})
        self.assertEqual(out, {})

    def test_chave_de_trilha_com_pasta_casa_pelo_nome(self):
        import trilhas_auto
        an = Path(tempfile.mkdtemp())
        (an / 'checklist_conclusoes.json').write_text(json.dumps(
            {'trilhas': {'2. Diagnóstico/Exceções por Item.xlsx|Exceções': 'NCM_EXCECOES'}}), encoding='utf-8')
        self.assertEqual(trilhas_auto.destinos_declarados(an), {'exceções por item.xlsx|exceções': 'NCM_EXCECOES'})

    def test_trilha_para_ponto_fora_do_roteiro_e_recusada_no_aceite(self):
        import inspect
        import tickets as T
        src = inspect.getsource(T._checar_trilhas)
        self.assertIn('if roteiro and ponto not in roteiro:', src)
        self.assertNotIn("not ponto.startswith('FRENTE_')", src)

    def test_papel_ap_sem_destino_vai_ao_ticket_da_pasta(self):
        import contrato_tickets as C
        import tickets as T
        cli = Path(tempfile.mkdtemp()) / 'CLIENTE - 901'
        (cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(cli)
        tr = T.Tracker(cli)
        tr.saida('22').mkdir(parents=True)
        por, sem = C.rotear_itens(tr, [{'tipo': 'COBERTURA_DE_LINHAS', 'chave': None,
                                        'mensagem': 'saidas/22/papeis/AP_iss_base.xlsx › Base: 40 linha(s) sem destino'}])
        self.assertEqual(list(por), ['22'])
        self.assertEqual(sem, [])


class TestRevisaoPorEixo449(unittest.TestCase):
    TXT = ('# Revisão independente\n## Regras\n## Apontamentos\n- RV-R1 [Alto] x\n## Plano\n## Apontamentos\n'
           '- RV-A1 [Médio] y\n## Assertividade\n## 3. Apontamentos\n- RV-A1 [Alto] z\n')

    def test_rv_por_eixo_e_duplicado_entre_eixos(self):
        import tickets as T
        self.assertEqual(T._rvs_por_eixo(self.TXT), [('Regras', 'RV-R1'), ('Plano', 'RV-A1'), ('Assertividade', 'RV-A1')])
        self.assertTrue(T._checar_rv_unicos(self.TXT))


class TestPacoteAnteriorAMigracao453(unittest.TestCase):
    def test_so_pacote_gerado_depois_da_fixacao_precisa_ser_da_versao_fixada(self):
        import inspect
        import encerramento
        src = inspect.getsource(encerramento.verificar)
        self.assertIn('gerado >= marco', src)


class TestMigracaoPeloSupervisor(_Versoes):
    def test_migrar_versao_pelo_supervisor_registra_e_relanca(self):
        import supervisor as S
        import tickets as T
        cli = self.tmp / 'cliente'
        (cli / '2. Diagnóstico').mkdir(parents=True)
        tr = T.Tracker(cli)
        with mock.patch.dict(os.environ, {'DIAG_V2_FIXADA': ''}), mock.patch.object(S.subprocess, 'call', return_value=0):
            S.executar_na_versao_fixada(tr, type('O', (), {'migrar_versao': ''})(), ['rodar', str(cli)])
            self.assertEqual(S.executar_na_versao_fixada(tr, type('O', (), {'migrar_versao': 'teste'})(),
                                                         ['rodar', str(cli), '--migrar-versao', 'teste']), 0)
        self.assertEqual(versoes.versao_da_execucao(tr.raiz)['migracoes'][-1]['motivo'], 'teste')
        ev = (tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8')
        self.assertIn('migracao_versao', ev)
