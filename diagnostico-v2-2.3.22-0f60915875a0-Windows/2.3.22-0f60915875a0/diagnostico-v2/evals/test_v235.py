"""2.3.5: leitura determinística do manifesto do BAT (pedido do Diego e P3 da sessão do BAT, 27/11/2026)."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPTS = AQUI.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import manifesto_bat as MB  # noqa: E402

CLIENTE_910 = (Path(__file__).resolve().parent / '_acervos' / '119')


def etapa(n, script, resultado='SUCESSO', integridade='nao_comprovada', universo=None, **kw):
    return dict(numero=n, script=script, resultado=resultado, integridade=integridade, universo=universo, itens=[],
                evidencias=[], **kw)


class _Cliente(unittest.TestCase):
    NOME = 'EMPRESA TESTE - 999'

    def setUp(self):
        self.cli = Path(tempfile.mkdtemp()) / self.NOME
        self.d = self.cli / '2. Diagnóstico'
        (self.d / '_controle_fluxo' / 'logs').mkdir(parents=True)
        (self.d / '010 - EMPRESA - EFD - Contribuições - 037 - Entradas.xlsx').write_bytes(b'conteudo 010')
        self._fluxo('2026-11-26T23:24:11')

    def _fluxo(self, fim):
        (self.d / '_controle_fluxo' / 'logs' / 'fluxo_1_1.jsonl').write_text(
            json.dumps({'tipo': 'etapa', 'numero': 25, 'fim': fim}) + '\n', encoding='utf-8')

    def manifesto(self, **kw):
        import hashlib
        m = {'versao': 1, 'gerado_em': '2026-11-26T23:25:11',
             'empresa': {'nome': self.NOME, 'pasta': str(self.d), 'cnpj_raiz': None, 'cnpj_raiz_motivo': 'não lido'},
             'bat': {'versao': 'v5', 'hash_conjunto': 'abc'}, 'fluxo': {'fase': 'concluido'},
             'consultas': {'disponiveis': [{'codigo': '010', 'arquivo': '010 - EMPRESA - EFD - Contribuições - 037 - Entradas.xlsx',
                                            'sha256': hashlib.sha256(b'conteudo 010').hexdigest()}],
                           'ausentes': ['095'], 'inaplicaveis': [{'codigo': '073', 'motivo': "resposta 'Levantar IPI? N'"}]},
             'etapas': [etapa(2, 'processar-ncm.py', integridade='comprovada',
                              universo={'consultas': [{'codigo': '010', 'linhas_esperadas': 10, 'linhas_lidas': 10}]})],
             'pendencias': {'documentais': [], 'tributarias': []}, 'falhas': [], 'valores_afetados': [],
             'integridade_geral': 'parcial', 'uso_pela_skill': {'condicao': 'apta', 'motivos': []}}
        m.update(kw)
        (self.d / '_controle_fluxo' / 'manifesto_bat.json').write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
        return m

    def rodar_f1(self):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(SCRIPTS / 'rodar_f1.py'), str(self.cli), '--so-conferir'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
        f1 = json.loads((self.d / '_Análise das consultas' / '_base' / 'f1.json').read_text(encoding='utf-8'))
        return f1, r.stdout


class TestMixReal(unittest.TestCase):
    """Manifesto real da CLIENTE_910-119 (BAT v5, 26/11/2026), na cópia isolada: só leitura."""

    @unittest.skipUnless((CLIENTE_910 / '2. Diagnóstico' / '_controle_fluxo' / 'manifesto_bat.json').is_file(), 'cópia da CLIENTE_910 ausente')
    def test_mix(self):
        L = MB.ler(CLIENTE_910)
        self.assertEqual((L['estado'], L['usar'], L['precisa_f1']), ('apta_com_ressalvas', True, False))
        self.assertEqual(L['consultas_trocadas'], [])
        self.assertEqual([e['numero'] for e in L['etapas_comprovadas']], [2, 3, 12, 17])
        self.assertEqual(L['consultas_lidas_por_inteiro']['011'][0]['linhas_lidas'], 10776472)   # 11 partes
        ids = [i['id'] for i in MB.indicios(L)]
        self.assertEqual([i for i in ids if i.startswith('BAT_T')], ['BAT_T03', 'BAT_T23'])
        self.assertEqual(len([i for i in ids if i.startswith('BAT_D')]), 4)
        self.assertEqual([i for i in ids if i.startswith('BAT_A')], ['BAT_A010', 'BAT_A017'])
        self.assertEqual(sorted(i['codigo'] for i in L['inaplicaveis']), ['037', '072', '073', '081'])
        self.assertEqual(L['consultas_comprometidas'], [])
        self.assertIn('BAT apta_com_ressalvas', L['limitacoes'][0])


class TestEstados(_Cliente):
    def test_apta_reaproveita_sem_f1(self):
        self.manifesto()
        f1, out = self.rodar_f1()
        self.assertFalse(f1['precisou'])
        self.assertEqual(f1['criterio'], 'manifesto do BAT apta')

    def test_nao_apta_pede_f1_e_mostra_motivos(self):
        self.manifesto(etapas=[etapa(12, 'tabelas-dinamicas.py', 'FALHA_IMPEDITIVA', 'falhou', aplicavel=True)],
                       uso_pela_skill={'condicao': 'nao_apta', 'motivos': ['consulta 011 bruta',
                                                                         'etapa 12: falha impeditiva de integridade']})
        L = MB.ler(self.cli)
        self.assertTrue(L['precisa_f1'])
        self.assertIn('consulta 011 bruta', L['motivos_f1'])
        f1, out = self.rodar_f1()
        self.assertTrue(f1['precisou'])
        self.assertIn('motivo do BAT: etapa 12: falha impeditiva de integridade', out)

    def test_sem_manifesto_mantem_o_criterio_anterior(self):
        L = MB.ler(self.cli)
        self.assertEqual((L['estado'], L['precisa_f1']), ('ausente', None))
        self.assertIn('procedimento anterior', L['limitacoes'][0])
        f1, _ = self.rodar_f1()
        self.assertTrue(f1['criterio'].startswith('procedimento anterior'))
        self.assertFalse(f1['precisou'])                      # sem bruta e com o fluxo na etapa 25: critério de antes

    def test_vencido_avisa_e_nao_confia(self):
        self.manifesto()
        self._fluxo('2026-11-27T08:00:00')
        L = MB.ler(self.cli)
        self.assertEqual((L['estado'], L['usar'], L['precisa_f1']), ('vencido', False, None))
        self.assertIn('vencido', L['limitacoes'][0])
        self.assertEqual(MB.indicios(L), [])

    def test_incompativel_outra_empresa_ou_versao(self):
        self.manifesto(empresa={'nome': 'OUTRA EMPRESA - 998'}, valores_afetados=[{'chave': '010', 'mensagem': 'x'}])
        self.assertEqual(MB.ler(self.cli)['estado'], 'incompativel')
        self.assertEqual(MB.controles([{'id': 'A', 'consulta': '010', 'status': 'aprovado'}], self.cli), [])
        self.manifesto(versao=2)
        self.assertEqual(MB.ler(self.cli)['estado'], 'incompativel')


class TestInvestigacoes(_Cliente):
    def test_falha_limita_so_a_consulta_comprometida(self):
        self.manifesto(etapas=[etapa(17, 'consolidar-icms.py', 'FALHA_RECUPERAVEL', 'falhou',
                                     universo={'consultas': [{'codigo': '034'}]})],
                       uso_pela_skill={'condicao': 'apta_com_ressalvas', 'motivos': ['etapa 17: falha recuperável']})
        MB.gravar(self.cli)
        L = json.loads((self.d / '_Análise das consultas' / '_base' / 'bat_leitura.json').read_text(encoding='utf-8'))
        self.assertEqual(L['consultas_comprometidas'], ['034'])
        e = MB.controles([{'id': 'O34', 'consulta': '034', 'status': 'aprovado'},
                          {'id': 'O10', 'consulta': '010', 'status': 'aprovado'}], self.cli)
        self.assertEqual(len(e), 1)
        self.assertIn('O34', e[0])

    def test_consulta_trocada_depois_da_rodada(self):
        self.manifesto()
        arq = self.d / '010 - EMPRESA - EFD - Contribuições - 037 - Entradas.xlsx'
        arq.write_bytes(b'outra coisa')
        L = MB.ler(self.cli)
        self.assertEqual([t['codigo'] for t in L['consultas_trocadas']], ['010'])
        self.assertIn('010', L['consultas_comprometidas'])

    def test_pendencias_viram_indicios_cobrados_pelo_plano(self):
        self.manifesto(pendencias={'tributarias': [{'etapa': 3, 'mensagem': 'NCM sem regra'}],
                                   'documentais': [{'etapa': 13, 'mensagem': 'falta a lista 095'}]},
                       valores_afetados=[{'etapa': 12, 'tipo': 'desconto_maior_que_item', 'chave': '010', 'mensagem': 'x'}],
                       uso_pela_skill={'condicao': 'apta_com_ressalvas', 'motivos': []})
        MB.gravar(self.cli)
        import tickets as T
        por = T.indicios_por_rotina(T.Tracker(self.cli))
        self.assertEqual(por['bat_manifesto'], ['BAT_T03', 'BAT_D13a', 'BAT_A010'])   # entram no universo do plano (06)


class TestRoteamentoTexto(unittest.TestCase):
    """Auditoria da 112: "consultas" de "_Análise das consultas" casava com o nome de campo e a pendência ia ao 10."""

    def test_nome_de_campo_e_caminho_nao_identificam_dono(self):
        import contrato_tickets as C
        prov = {'consultas': {'produtor': '10', 'campo': 'consultas'}, 'carteira': {'produtor': '10', 'campo': 'carteira'},
                'R25_PREV': {'produtor': '26', 'campo': 'recortes'}}
        it = {'nivel': 'erro', 'tipo': '', 'chave': None,
              'mensagem': r'falha em S:\2. Diagnóstico\_Análise das consultas\_base\x.json: R25_PREV sem carteira'}
        self.assertEqual(C.responsavel(it, prov, {}), ('26', 'produtor'))
        it2 = dict(it, mensagem=r'falha em C:\x\_Análise das consultas\y.json')
        self.assertEqual(C.responsavel(it2, prov, {}), (None, None))


if __name__ == '__main__':
    unittest.main()
