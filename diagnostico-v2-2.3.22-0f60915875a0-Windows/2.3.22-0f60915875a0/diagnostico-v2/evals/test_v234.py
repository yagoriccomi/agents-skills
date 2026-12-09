"""2.3.4: sobreposição fora do formato (112, frente 26: `apresentacao.sobreposicao = 'periodos_distintos'` passou no aceite e
no teste por ticket; o motor do 94 percorreu o texto letra por letra e a pendência foi ao 10, sem relação)."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import contrato_tickets as C  # noqa: E402
import supervisor as S  # noqa: E402
import totalizacao as TZ  # noqa: E402
import validar_especificacao as V  # noqa: E402

R25 = 'R25_PREV_COMERC_FOLHA'


def achado(sob, i=R25):
    return {'id': i, 'valor': 100.0, 'apresentacao': {'sobreposicao': sob}}


class TestFormato(unittest.TestCase):
    def test_texto_no_lugar_da_lista_e_recusado_tambem_no_teste_por_ticket(self):
        erros = TZ.validar([achado('periodos_distintos')], None)          # None = teste por ticket (DIAG_V2_TESTE_PARCIAL)
        self.assertEqual(len(erros), 1)
        self.assertTrue(erros[0].startswith(f'SOBREPOSICAO_FORMATO: {R25}:'))
        self.assertNotIn('inexistente p', ' '.join(erros))
        self.assertEqual(TZ.relacoes(achado('periodos_distintos')), [])  # nunca letra por letra

    def test_dict_sem_tipo_ou_tipo_invalido_e_recusado(self):
        self.assertTrue(TZ.validar([achado([{'id': 'R1'}])], None))
        self.assertTrue(TZ.validar([achado([{'id': 'R1', 'tipo': 'parecido'}])], None))
        self.assertTrue(TZ.validar([achado(['periodos_distintos'])], None))   # tipo no lugar do id
        self.assertTrue(TZ.validar([achado({'id': 'R1', 'tipo': 'integral'})], None))   # objeto solto, não lista

    def test_formas_validas_continuam(self):
        ids = {R25, 'R1', 'R2'}
        validos = [achado([{'id': 'R1', 'tipo': 'periodos_distintos'}]), achado(['R2']), achado([]), achado(None),
                   {'id': 'R9', 'valor': 1.0}]
        for a in validos:
            self.assertEqual(TZ.validar([a], ids | {a['id']}), [], a)

    def test_inexistente_leva_o_achado_como_chave(self):
        e = TZ.validar([achado([{'id': 'NAO_HA', 'tipo': 'integral'}])], {R25})
        self.assertEqual(V._item('erro', e[0])['chave'], R25)


class TestRoteamento(unittest.TestCase):
    def test_item_da_validacao_vai_so_a_frente_que_gravou_o_achado(self):
        it = V._item('erro', TZ.validar([achado('periodos_distintos')], None)[0])
        self.assertEqual((it['tipo'], it['chave']), ('SOBREPOSICAO_FORMATO', R25))
        prov = {R25: {'produtor': '26', 'campo': 'recortes'}, 'PERIODOS': {'produtor': '10', 'campo': 'recortes'}}
        self.assertEqual(C.responsavel(it, prov, {}), ('26', 'produtor'))

    def test_erro_do_motor_no_fechar_vira_item_estruturado(self):
        out = ('[ERRO] fechamento: ValueError: SOBREPOSICAO_FORMATO: R25_PREV_COMERC_FOLHA: apresentacao.sobreposicao '
               "deve ser lista; recebido str 'periodos_distintos' | SOBREPOSICAO_INEXISTENTE: O1: sobreposição com "
               'achado inexistente X\n')
        itens = S.itens_sobreposicao(out)
        self.assertEqual([(i['tipo'], i['chave']) for i in itens],
                         [('SOBREPOSICAO_FORMATO', R25), ('SOBREPOSICAO_INEXISTENTE', 'O1')])
        self.assertTrue(all(i['nivel'] == 'erro' for i in itens))


class TestRessalvaBat(unittest.TestCase):
    """CLIENTE_910 119: o manifesto do BAT V5 segrega 010 e 017 (desconto maior que o item, critério mantido pelo Diego)."""

    def setUp(self):
        import json
        import tempfile
        self.cli = Path(tempfile.mkdtemp()) / 'EMPRESA - 999'
        cf = self.cli / '2. Diagnóstico' / '_controle_fluxo'
        cf.mkdir(parents=True)
        (cf / 'manifesto_bat.json').write_text(json.dumps({
            'versao': 1, 'empresa': {'nome': 'EMPRESA - 999'},
            'bat': {'versao': 'v5', 'hash_conjunto': 'abc'}, 'fluxo': {'situacao': 'concluido_com_ressalvas'},
            'integridade_geral': 'parcial', 'uso_pela_skill': {'condicao': 'apta_com_ressalvas'},
            'valores_afetados': [{'etapa': 12, 'tipo': 'desconto_maior_que_item', 'chave': '010',
                                  'mensagem': '010: desconto maior que os itens; critério mantido'}]}), encoding='utf-8')
        import manifesto_bat
        self.RB = manifesto_bat

    def test_aprovado_sobre_consulta_afetada_sem_demonstracao_e_recusado_com_chave(self):
        a = {'id': 'O10_INSUMOS', 'consulta': '010', 'status': 'aprovado', 'apresentacao': {}}
        e = self.RB.controles([a], self.cli)
        self.assertEqual(len(e), 1)
        self.assertEqual(V._item('erro', e[0])['chave'], 'O10_INSUMOS')

    def test_estimada_outra_consulta_ou_base_refeita_passam(self):
        dem = 'base refeita pelo C170 sem VL_DESC nas linhas em que VL_ITEM já é líquido (papel AP_o10_sem_desc)'
        casos = [{'id': 'A', 'consulta': '010', 'status': 'pendente'},
                 {'id': 'B', 'consulta': '011', 'status': 'aprovado'},
                 {'id': 'C', 'consulta': '017', 'status': 'aprovado'},
                 {'id': 'D', 'consulta': '010', 'status': 'aprovado', 'apresentacao': {'ressalva_bat': dem}}]
        self.assertEqual(self.RB.controles(casos, self.cli), [])

    def test_resumo_vai_para_as_decisoes(self):
        txt = self.RB.resumo(self.cli)
        self.assertIn('consulta 010', txt)
        self.assertIn('ressalva_bat', txt)
        self.assertEqual(self.RB.resumo(self.cli.parent / 'sem'), '')


if __name__ == '__main__':
    unittest.main()
