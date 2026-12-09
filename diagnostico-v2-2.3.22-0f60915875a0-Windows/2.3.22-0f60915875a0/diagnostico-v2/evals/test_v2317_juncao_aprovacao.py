"""2.3.17 (Diego, 04/12/2026): uma skill só (montador e e-mail dentro da diagnostico-v2), painel traz tudo e só o
aprovado vai às evidências e ao e-mail, resumo com Pacificado / Não pacificado em todo ponto."""
import importlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
V2 = AQUI.parent
sys.path.insert(0, str(V2 / 'scripts'))
import carteira_painel as C  # noqa: E402
import resumo_pontos as RP  # noqa: E402


def cart(aprovacao=True):
    it = lambda id_, tipo, nat, valor, padrao=None: dict(
        {'id': id_, 'tipo': tipo, 'titulo': id_, 'tributo': 'PIS/COFINS', 'natureza': nat, 'classificacao': '',
         'fundamento': 'Lei', 'o_que_aconteceu': 'fato',
         'parcelas': [{'id': id_ + '-1', 'valor': valor, 'classe': 'confirmada'}]}, **({'canais_padrao': padrao} if padrao else {}))
    c = {'itens': [it('A', 'Oportunidade', 'pacificado', 100.0), it('B', 'Oportunidade', 'nao_pacificado', 50.0),
                   it('C', 'Risco', 'pacificado', 30.0),
                   it('D', 'Oportunidade', 'pacificado', 10.0, padrao={'sumario': False, 'email': False})]}
    if aprovacao:
        c['aprovacao_obrigatoria'] = True
    return c


def dec(**estados):
    return {'decisoes': {k: {'estado': v} for k, v in estados.items()}, 'historico': []}


class TestJuncao(unittest.TestCase):
    def test_destaque_independente_da_selecao_legada(self):
        c = cart()
        d = dec(A='mantida', B='mantida', C='mantida')
        d['decisoes']['A']['canais'] = {'email': True}
        d['decisoes']['B']['canais'] = {'email': False}
        d['decisoes']['C']['canais'] = {'sumario': False, 'detalhar_email': True}
        def ler():
            return [(x['id'], x['canais']['detalhar_email']) for x in C.para_canal(c,d,'email')['itens'] if x['ativo']]
        self.assertEqual(ler(), [('A', False)])
        d['decisoes']['A']['canais']['detalhar_email'] = True
        self.assertEqual(ler(), [('A', True)])

    def test_projecao_considera_fila_e_centavos(self):
        import gerar_entrega as G
        from unittest.mock import patch
        cenario = dict(anterior=150, conjunto=380.01, media=100, meses=4, isolado=3)
        with patch.object(G.estrategia_tributos, 'cenarios_prazo', return_value={'federal': cenario}):
            linhas = G.projecao_email({}, {'saldo':0,'grupos':{}})
        self.assertEqual([l for l in linhas if ' | R$ ' in l],
                         ['| 2º mês | R$ 50,00 | 50% |','| 3º mês | R$ 100,00 | 100% |','| 4º mês | R$ 80,01 | 80% |'])

    def test_montador_e_email_dentro_da_skill(self):
        for rel in ('sumario/scripts/apresentar.py', 'sumario/scripts/pool.py', 'sumario/scripts/montar.ps1',
                    'email/scripts/md_para_html.py', 'email/scripts/conferir_comunicacao.py', 'email/assets'):
            self.assertTrue((V2 / rel).exists(), rel)
        # SKILL.md interno viraria outra skill na lista do Codex
        self.assertFalse((V2 / 'sumario' / 'SKILL.md').exists())
        self.assertFalse((V2 / 'email' / 'SKILL.md').exists())

    def test_resolucao_interna_primeiro(self):
        import layout_auto
        self.assertEqual(Path(layout_auto.POOL_SCRIPTS), V2 / 'sumario' / 'scripts')
        import gerar_entrega
        self.assertEqual(gerar_entrega._skill('email-diagnostico-tributario'), V2 / 'email')
        self.assertEqual(gerar_entrega._skill('montar-sumario-evidencias'), V2 / 'sumario')
        import importlib.util
        import os
        # carrega o _irma interno pelo caminho (outro teste pode ter importado o da skill irmã instalada)
        spec = importlib.util.spec_from_file_location('_irma_interno', V2 / 'email' / 'scripts' / '_irma.py')
        irma = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(irma)
        antes = os.environ.pop('DIAGNOSTICO_SCRIPTS', None)
        try:
            self.assertEqual(irma.scripts_diagnostico('carteira_painel.py'), V2 / 'scripts')
        finally:
            if antes is not None:
                os.environ['DIAGNOSTICO_SCRIPTS'] = antes

    def test_versao_publica_uma_arvore(self):
        import versoes
        self.assertEqual(versoes.IRMAS, ('diagnostico-v2',))


class TestAprovacao(unittest.TestCase):
    def test_sem_decisao_nada_vai_aos_canais(self):
        for canal in ('sumario', 'email'):
            ef = C.para_canal(cart(), dec(), canal)
            self.assertFalse(any(i['ativo'] for i in ef['itens']), canal)

    def test_so_o_aprovado_vai_inclusive_tese_e_risco(self):
        ef = C.para_canal(cart(), dec(A='mantida', B='mantida', C='mantida', D='descartada'), 'sumario')
        ativos = {i['id'] for i in ef['itens'] if i['ativo']}
        self.assertEqual(ativos, {'A', 'B', 'C'})

    def test_aprovado_ignora_padrao_de_fora_do_canal(self):
        ef = C.para_canal(cart(), dec(D='mantida'), 'email')
        self.assertEqual({i['id'] for i in ef['itens'] if i['ativo']}, {'D'})

    def test_carteira_antiga_continua_como_antes(self):
        ef = C.para_canal(cart(aprovacao=False), dec(), 'sumario')
        self.assertEqual({i['id'] for i in ef['itens'] if i['ativo']}, {'A', 'B', 'C'})   # D tem padrão fora


class TestResumo(unittest.TestCase):
    def test_coluna_pacificado_em_todo_ponto(self):
        ef = C.para_canal(cart(), dec(A='mantida', B='mantida', C='mantida'), 'sumario')
        ls = RP.linhas(ef)
        self.assertEqual([x[0] for x in ls], ['O01', 'O02', 'R01'])
        self.assertEqual([x[4] for x in ls], ['Pacificado', 'Não pacificado', 'Pacificado'])
        self.assertEqual(ls[0][7], 100.0)
        d = Path(tempfile.mkdtemp())
        try:
            arq = RP.gravar(ef, 'EMPRESA', d / 'Resumo.xlsx')
            import openpyxl
            ws = openpyxl.load_workbook(arq).active
            self.assertEqual(ws['E5'].value, 'Pacificado / Não pacificado')
            self.assertEqual(ws['H5'].value, 'Valor R$ (principal)')
            self.assertEqual(ws['E7'].value, 'Não pacificado')
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()


class TestRiscosForaDaGrade(unittest.TestCase):
    """Porta da regra da skill antiga (04/12/2026): risco apurado estimado sem linha na grade vai a Frentes fora da grade."""

    def test_risco_estimado_entra_fora_da_grade(self):
        sys.path.insert(0, str(V2 / 'sumario' / 'scripts'))
        import importlib.util
        spec = importlib.util.spec_from_file_location('pool_interno', V2 / 'sumario' / 'scripts' / 'pool.py')
        pool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pool)
        pend = [{'id': 'R1', 'tipo': 'Risco', 'classe': 'estimada', 'titulo': 'Possível omissão de receita', 'valor': 10.0,
                 'pendencia': 'informe', 'rotulo_classe': 'Risco estimado', 'periodo': '2024'},
                {'id': 'O1', 'tipo': 'Oportunidade', 'classe': 'estimada', 'titulo': 'x', 'valor': 1.0,
                 'pendencia': '', 'rotulo_classe': '', 'periodo': ''}]
        out = pool.completar_riscos_fora_da_grade([], pend)
        self.assertEqual([x['id'] for x in out], ['R1'])
        self.assertEqual(out[0]['valor'], 10.0)
