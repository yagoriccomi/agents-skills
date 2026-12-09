"""2.3.10: contrato estrutural das saídas e aceite/supervisor à prova de exceção (CLIENTE_910 119: frentes como objeto nas
frentes 13, 14 e 27; o aceite delas passou e o aceite da 27, lendo a 14, derrubou o supervisor com código 3)."""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import contrato_saida as CS  # noqa: E402
import tickets as T  # noqa: E402

VALIDO = {
    'frentes': [{'chave': 'monofasia', 'destino': 'achado', 'titulo': 'Monofasia', 'consulta': '011', 'achado_id': 'O10',
                 'valor_preliminar': 10.0}],
    'consultas': {'011': {'arquivo': '011 - X.xlsx', 'aba_base': 'Base', 'coluna_periodo': 'Período'}},
    'consultas_inventario': {'011': {'estado': 'analisada', 'frentes': ['monofasia']}},
    'carteira': {'O10': {'perspectiva': {}}}, 'familias': {'MONO': {'estado': 'investigada'}},
    'limitacoes': ['sem XML'], 'indicios_descartados': {'I1': {'motivo': 'x', 'contraprova': 'y'}},
    'consultas_nao_analisadas': {'099': 'fora do escopo'}, 'triagens_por_linha': [{'arquivo': 'a.xlsx', 'aba': 'Base'}],
    'painel': {'tributos': []}, 'perfil': {'cnae': '4644'}, 'escopo': 'texto livre'}

# (campo, valor inválido) — variações do mesmo defeito, para não descobrir a próxima na próxima empresa
INVALIDOS = [
    ('frentes', {'monofasia': {'achados': ['O10']}}),           # o caso da CLIENTE_910
    ('frentes', ['monofasia']),                                    # lista de texto
    ('frentes', [{'destino': 'achado'}]),                          # objeto sem chave
    ('frentes', [{'chave': 'x', 'sobreposicao': 'periodos_distintos'}]),
    ('frentes', [{'chave': 'x', 'valor_preliminar': '10,00'}]),
    ('consultas', {'011': '011 - X.xlsx'}),
    ('consultas', ['011']),
    ('consultas_inventario', {'011': 'analisada'}),
    ('consultas_inventario', {'011': {'frentes': ['x']}}),         # sem estado
    ('consultas_inventario', {'011': {'estado': 'analisada', 'frentes': 'x'}}),
    ('carteira', [{'id': 'O10'}]),
    ('carteira', {'O10': 'oportunidade'}),
    ('familias', {'MONO': ['investigada']}),
    ('limitacoes', 'sem XML'),
    ('limitacoes', [{'texto': 'sem XML'}]),
    ('indicios_descartados', ['I1']),
    ('indicios_pendentes', {'I1': 'pendente'}),
    ('consultas_nao_analisadas', {'099': {'motivo': 'x'}}),
    ('triagens_por_linha', {'arquivo': 'a.xlsx'}),
    ('triagens_por_linha', [{'arquivo': 'a.xlsx'}]),               # sem aba
    ('painel', 'tributos'),
    ('perfil', ['cnae']),
]
CHECKLIST_INVALIDOS = [('pontos', [{'ICMS_ST': 'concluido'}]), ('pontos', {'ICMS_ST': 'concluido'}),
                       ('trilhas', {'a.xlsx': {'Base': 'X'}}), ('transferencias', {'a': 'b'})]


def _saida(pasta, julg=None, ck=None):
    pasta.mkdir(parents=True, exist_ok=True)
    if julg is not None:
        (pasta / 'julgamento.json').write_text(json.dumps(julg, ensure_ascii=False), encoding='utf-8')
    if ck is not None:
        (pasta / 'checklist.json').write_text(json.dumps(ck, ensure_ascii=False), encoding='utf-8')
    return pasta


class TestContrato(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_valido_passa(self):
        s = _saida(self.tmp / '10', VALIDO, {'pontos': {'P': {'estado': 'sem_achado'}}, 'trilhas': {'a.xlsx': 'P'}})
        self.assertEqual(CS.validar_saida(s, '10'), [])

    def test_cada_variacao_invalida_e_acusada_com_arquivo_campo_e_produtor(self):
        for campo, valor in INVALIDOS:
            j = copy.deepcopy(VALIDO)
            j[campo] = valor
            e = CS.validar_saida(_saida(self.tmp / '14', j), '14')
            self.assertTrue(e, (campo, valor))
            self.assertTrue(all(i['produtor'] == '14' and i['arquivo'] == 'saidas/14/julgamento.json'
                                and i['campo'].startswith(campo) and 'ticket 14' in i['mensagem'] for i in e), e)
        for campo, valor in CHECKLIST_INVALIDOS:
            e = CS.validar_saida(_saida(self.tmp / '15', {}, {campo: valor}), '15')
            self.assertTrue(e and e[0]['arquivo'] == 'saidas/15/checklist.json', (campo, valor))

    def test_raiz_e_json_ilegivel(self):
        s = _saida(self.tmp / '16', ['lista'])
        self.assertEqual(CS.validar_saida(s, '16')[0]['campo'], '<raiz>')
        (s / 'julgamento.json').write_text('{"frentes": [', encoding='utf-8')
        self.assertIn('ilegível', CS.validar_saida(s, '16')[0]['mensagem'])

    def test_vazio_vale_ausente(self):
        s = _saida(self.tmp / '17', {'consultas': [], 'frentes': None, 'carteira': {}})
        self.assertEqual(CS.validar_saida(s, '17'), [])

    def test_higienizado_nunca_quebra_a_juncao(self):
        for campo, valor in INVALIDOS:
            j = copy.deepcopy(VALIDO)
            j[campo] = valor
            limpo = CS.higienizar(j)
            self.assertEqual(CS.erros_julgamento(limpo), [], campo)
            T._juntar_julgamento([('10', CS.higienizar(VALIDO)), ('14', limpo)])     # não levanta

    def test_saidas_reais_sem_falso_positivo(self):
        reg = (Path(__file__).resolve().parent / '_acervos' / '112') / '2. Diagnóstico' / '.scratch' / 'diagnostico' / 'saidas'
        if not reg.is_dir():
            self.skipTest('regressão da 112 ausente')
        ruins = {s.name: CS.validar_saida(s, s.name) for s in reg.iterdir() if s.is_dir() and s.name.isdigit()
                 and int(s.name) < 90}
        self.assertEqual({k: v for k, v in ruins.items() if v}, {})


class TestAceiteAprovaNada(unittest.TestCase):
    def test_excecao_no_validador_reprova_com_causa(self):
        tr_dir = Path(tempfile.mkdtemp()) / 'EMP - 1'
        T.iniciar(tr_dir)
        tr = T.Tracker(tr_dir)
        nn = sorted(t.id for t in tr.tickets())[0]
        orig = T._aceite_interno
        self.addCleanup(setattr, T, '_aceite_interno', orig)

        def quebra(tr, t):
            return {}['x']
        T._aceite_interno = quebra
        r = T.aceite(tr_dir, nn)
        self.assertFalse(r.ok)
        self.assertIn('ERRO_VALIDADOR', r.falhas[0])
        self.assertIn('KeyError', r.falhas[0])


REG_MIX = (Path(__file__).resolve().parent / '_acervos' / '119')


@unittest.skipUnless((REG_MIX / '2. Diagnóstico' / '.scratch' / 'diagnostico' / 'saidas' / '14').is_dir(),
                     'regressão da CLIENTE_910 ausente')
class TestRegressaoMix(unittest.TestCase):
    """Estado real da CLIENTE_910: a 27 terminou enquanto a 14 estava com frentes em objeto."""

    def setUp(self):
        os.environ['DIAG_V2_FIXADA'] = '1'
        self.orig = T.TESTAR_NO_ACEITE
        T.TESTAR_NO_ACEITE = False
        self.addCleanup(setattr, T, 'TESTAR_NO_ACEITE', self.orig)
        self.j14 = REG_MIX / '2. Diagnóstico' / '.scratch' / 'diagnostico' / 'saidas' / '14' / 'julgamento.json'
        self.bak = self.j14.read_bytes()
        self.addCleanup(self.j14.write_bytes, self.bak)

    def test_27_com_14_invalida(self):
        r27, r14 = T.aceite(REG_MIX, '27'), T.aceite(REG_MIX, '14')
        # 2.3.16: a regra nova do texto que vai à memória do Sumário acusa "ticket 10" no motivo de exclusão do 27 real
        # (correta); a propriedade aqui é o 27 não depender da validade do 14
        # P1-28: os dados reais da CLIENTE_910 são anteriores ao texto ao empresário (apresentacao.cliente), que a regra nova cobra
        self.assertEqual([f for f in r27.falhas if 'texto de bastidor' not in f and 'CLIENTE_TEXTO' not in f], [],
                         r27.falhas)
        self.assertFalse(r14.ok)
        self.assertIn('ticket 14', r14.falhas[0])
        with self.assertRaises(T.ErroTicket) as c:
            T.juntar(REG_MIX)
        self.assertTrue(str(c.exception).startswith('contrato da saída: ticket 14'))
        import supervisor as S
        por, sem = S.rotear(T.Tracker(REG_MIX), S._linhas_erro(c.exception))
        self.assertEqual(sorted(por), ['14'])

    def test_toda_variacao_na_14_nunca_derruba_o_aceite_da_27(self):
        base = json.loads(self.bak.decode('utf-8'))
        for campo, valor in INVALIDOS:
            j = dict(base)
            j[campo] = valor
            self.j14.write_text(json.dumps(j, ensure_ascii=False), encoding='utf-8')
            r = T.aceite(REG_MIX, '27')                      # não levanta
            self.assertFalse(any('ERRO_VALIDADOR' in f for f in r.falhas), (campo, r.falhas[:2]))


class TestSupervisorErroInterno(unittest.TestCase):
    def test_registra_causa_e_encerra_controlado(self):
        import supervisor as S
        tr_dir = Path(tempfile.mkdtemp()) / 'EMP - 2'
        T.iniciar(tr_dir)
        sup = object.__new__(S.Supervisor)
        sup.tr = T.Tracker(tr_dir)
        avisos = []
        sup.avisar = avisos.append
        try:
            raise AttributeError("'str' object has no attribute 'get'")
        except AttributeError as e:
            a = sup.erro_interno('teste', e, '27')
        self.assertTrue(a.startswith('AttributeError@'))
        self.assertIn('ERRO INTERNO em teste', avisos[0])
        ev = [json.loads(l) for l in (sup.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertEqual(ev[-1]['tipo'], 'erro_interno')
        self.assertIn('pilha', ev[-1])

    def test_laco_com_a_mesma_falha_encerra_sem_cair(self):
        import supervisor as S
        tr_dir = Path(tempfile.mkdtemp()) / 'EMP - 3'
        T.iniciar(tr_dir)
        sup = object.__new__(S.Supervisor)
        sup.tr = T.Tracker(tr_dir)
        sup.est = S.Estado(sup.tr)
        sup.opts = SimpleNamespace(intervalo=0, alcance='pf')
        sup.rodando, sup.erros_seguidos, sup.erro_fatal = [], {}, None
        sup.avisar = lambda m: None
        sup.preparar = lambda: None
        voltas = []

        def passo():
            voltas.append(1)
            return {}['frentes']
        sup.passo = passo
        sup.rodar()                                        # não levanta
        self.assertEqual(len(voltas), 3)
        rel = json.loads((sup.tr.raiz / 'supervisor' / 'relatorio.json').read_text(encoding='utf-8'))
        self.assertTrue(rel['erro_interno'].startswith('KeyError@'))
        self.assertFalse(rel['entregue'])


if __name__ == '__main__':
    unittest.main()
