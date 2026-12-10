"""P0 da homologação (caso de referência, 28/11/2026): nenhuma instrução de revisão, correção ou devolução se perde, e o aceite
cobra o tratamento fundamentado de cada ponto. Regressões com o caso real da 112 (cópia só de leitura) e fluxo completo
pelo supervisor (devolução → despacho → aceite reprovado → retomada → tratamento → done → fechamento).

Com DIAG_V2_HOMOLOGACAO=1, o caso real indisponível FALHA em vez de pular: sem a 112, a regressão não é homologada.
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import instrucoes as INS  # noqa: E402
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
from test_supervisor import Base, aceite_falso  # noqa: E402

B112 = (Path(__file__).resolve().parent / '_acervos' / '112')
R112 = B112 / '2. Diagnóstico' / '.scratch' / 'diagnostico'
FRENTES = ('10', '13', '14', '23', '24', '26')
HOMOLOGACAO = os.environ.get('DIAG_V2_HOMOLOGACAO') == '1'
TEM_112 = (R112 / 'saidas' / '14' / '_devolucao.md').is_file()


def _copia_112():
    cli = Path(tempfile.mkdtemp(prefix='p0_112_')) / B112.name
    raiz = cli / '2. Diagnóstico' / '.scratch' / 'diagnostico'
    shutil.copytree(R112 / 'issues', raiz / 'issues')
    for nn in FRENTES:
        for n in ('_devolucao.md', 'julgamento.json', 'recortes.py', 'resumo.md', 'checklist.json'):
            o = R112 / 'saidas' / nn / n
            if o.is_file():
                (raiz / 'saidas' / nn).mkdir(parents=True, exist_ok=True)
                shutil.copy2(o, raiz / 'saidas' / nn / n)
    rc = R112 / 'contraprova' / 'revisao_critica'
    for md in list(rc.glob('*.md')) + list(rc.glob('*/revisao.md')):
        d = raiz / 'contraprova' / 'revisao_critica' / (md.parent.name if md.name == 'revisao.md' else '')
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy2(md, d / md.name)
    shutil.copytree(B112 / '2. Diagnóstico' / 'docs' / 'adr', cli / '2. Diagnóstico' / 'docs' / 'adr')
    return cli


def _responder(tr, nn, estado='acatado', mudar=None):
    """Tratamento completo e fundamentado de todos os pontos vigentes (o que um worker sério faria), com evidência
    própria que cita cada ponto. `mudar`: {ponto: dict} sobrescreve respostas."""
    vs = INS.vigentes(tr, nn)
    pts = [(x, p) for x in vs if not x['substituida_por'] for p in x['pontos']]
    linhas, trat = [], {}
    atuais = INS._ids_do_ticket(tr, nn)
    for x, p in pts:
        linhas.append(f'{p["id"]} {p["achado"] or ""}: conferido na fonte (C170/0200 do SPED), R$ 48.869.222,34 de base; '
                      f'Lei 10.925/2004, art. 1º, XXI.')
        r = {'assinatura': x['sha256'][:12], 'estado': estado,
             'resposta': f'{p["id"]}: reexecutei o cálculo da revisão contra o SPED (C170 + 0200), 143 itens, '
                         f'R$ 48.869.222,34; conclusão registrada na memória.',
             'evidencia': ['evidencias_tratamento.md']}
        if p['achado'] and p['achado'] not in atuais:
            r['descarte'] = {'motivo': f'{p["achado"]} descartado: a premissa não se sustenta na fonte (alíquota zero, '
                                       'Lei 10.925/2004, art. 1º, XXI).', 'evidencia': ['evidencias_tratamento.md']}
        if p.get('conflito'):
            r['prevalece'] = p['conflito'][-1]
        trat[p['id']] = r
    trat.update(mudar or {})
    (tr.saida(nn) / 'evidencias_tratamento.md').write_text('\n'.join(linhas), encoding='utf-8')
    (tr.saida(nn) / 'tratamento.json').write_text(json.dumps(trat, ensure_ascii=False), encoding='utf-8')
    return pts


@unittest.skipUnless(TEM_112 or HOMOLOGACAO, 'tracker da caso de referência indisponível (não homologado)')
class TestBonella112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not TEM_112:
            raise AssertionError('HOMOLOGAÇÃO: o caso real da caso de referência é obrigatório e o S: está indisponível')
        cls.cli = _copia_112()
        cls.tr = T.Tracker(str(cls.cli))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.cli.parent, ignore_errors=True)

    def tearDown(self):
        for nn in FRENTES:
            for n in ('tratamento.json', 'evidencias_tratamento.md', '_instrucoes_entregues.json'):
                (self.tr.saida(nn) / n).unlink(missing_ok=True)

    def test_identificacao_unica_origem_versao_assinatura(self):
        texto, man = INS.compor(self.tr, ['14'])
        ids = [m['id'] for m in man]
        self.assertEqual(len(ids), len(set(ids)))
        for m in man:
            self.assertTrue(m['origem'] and len(m['sha256']) == 64 and m['versao'] >= 1)
            self.assertIn(m['sha256'][:12], texto)
        self.assertIn('RC-R14_CAFE', ids)
        self.assertIn('ADR0016', ids)
        self.assertTrue((self.tr.saida('14') / '_instrucoes_vigentes.md').is_file())

    def test_1_orientacao_nao_desaparece_em_nenhuma_modalidade(self):
        falhas_aceite = 'Ticket 14: a sua saída foi preservada; não refaça o que já está feito.\nO que falta:\n  - x'
        casos = {'despacho_completo': dict(retomar_sessao=None, orientacao=''),
                 'retomada_parcial': dict(retomar_sessao='sessao-1', orientacao=falhas_aceite),
                 'migracao_de_versao': dict(retomar_sessao='sessao-1', orientacao=falhas_aceite, modalidade='migracao_de_versao'),
                 'retomada_nova_sessao': dict(retomar_sessao=None, orientacao=falhas_aceite)}
        for nome, kw in casos.items():
            prompt = S.prompt_de(self.tr, ['14'], 'executor', **kw)
            for trecho in ('rodada 2', 'RC-R14_CAFE', 'ADR0016', 'tratamento.json'):
                self.assertIn(trecho, prompt, f'{nome}: falta "{trecho}"')
            self.assertIn(INS.REGISTRAR, prompt)
            self.assertNotIn('python tickets.py', prompt)
            self.assertIn('Não edite tratamento.json diretamente', prompt)
            self.assertNotIn('registre as instruções vigentes em tratamento.json', prompt)
            if kw.get('orientacao'):
                self.assertIn('O que falta', prompt, f'{nome}: a orientação do momento sumiu')
        hist = json.loads((self.tr.saida('14') / '_instrucoes_entregues.json').read_text(encoding='utf-8'))
        self.assertEqual({h['modalidade'].split(':')[0] for h in hist}, set(casos))
        self.assertTrue(all(h['prompt_contem_todas'] and h['pontos_no_prompt'] for h in hist))

    def test_2_frente_que_ignora_a_revisao_nao_passa(self):
        falhas = INS.conferir(self.tr, '14')
        self.assertTrue(any('RC-R14_CAFE' in f and f.startswith('DEVOLUCAO_SEM_TRATAMENTO') for f in falhas), falhas[:5])
        for nn in ('13', '24'):
            self.assertTrue(any(f.startswith('DEVOLUCAO_SEM_TRATAMENTO') for f in INS.conferir(self.tr, nn)), nn)

    def test_3_divergencia_fundamentada_e_aceita(self):
        S.prompt_de(self.tr, ['14'], 'executor')          # a instrução foi entregue (rastro)
        pts = _responder(self.tr, '14', mudar=None)
        o14a = next((x, p) for x, p in pts if p['id'] == 'RC-O14A')
        div = {'RC-O14A': {'assinatura': o14a[0]['sha256'][:12], 'estado': 'divergente',
                           'resposta': 'RC-O14A: divirjo em parte. O frete pago a transportadora PJ na compra do adubo não é '
                                       'alcançado pela vedação do insumo (art. 3º, § 2º, II, da Lei 10.833/2003): é tese não '
                                       'pacificada; fica a apurar, com a busca no D100 registrada.',
                           'evidencia': ['evidencias_tratamento.md']}}
        _responder(self.tr, '14', mudar=div)
        self.assertEqual(INS.conferir(self.tr, '14'), [])
        div['RC-O14A']['evidencia'] = ['nao_existe.xlsx']
        _responder(self.tr, '14', mudar=div)
        self.assertTrue(any(f.startswith('DEVOLUCAO_EVIDENCIA_INEXISTENTE: RC-O14A') for f in INS.conferir(self.tr, '14')))

    def test_respostas_genericas_circulares_e_desatualizadas_reprovam(self):
        S.prompt_de(self.tr, ['14'], 'executor')
        pts = _responder(self.tr, '14')
        x, p = next((x, p) for x, p in pts if p['id'] == 'RC-R14_CAFE')
        casos = {
            'DEVOLUCAO_RESPOSTA_GENERICA': {'resposta': 'Tratado conforme a orientação recebida, sem pendências.'},
            'DEVOLUCAO_EVIDENCIA_CIRCULAR': {'evidencia': ['tratamento.json']},
            'DEVOLUCAO_RESPOSTA_DESATUALIZADA': {'assinatura': '000000000000'},
            'DEVOLUCAO_SEM_VINCULO': {'assinatura': ''},
            'DEVOLUCAO_DESCARTE_SEM_JUSTIFICATIVA': {'descarte': {}},
        }
        for codigo, troca in casos.items():
            base = json.loads((self.tr.saida('14') / 'tratamento.json').read_text(encoding='utf-8'))[p['id']]
            _responder(self.tr, '14', mudar={p['id']: dict(base, **troca)})
            self.assertTrue(any(f.startswith(f'{codigo}: RC-R14_CAFE') for f in INS.conferir(self.tr, '14')), codigo)

    def test_4_cadeia_de_fechamento_trava(self):
        pend = INS.pendencias_fechamento(self.tr)
        self.assertTrue(any(p.startswith('ticket 14:') and 'RC-R14_CAFE' in p for p in pend))
        orig = T._aceite_fixo
        T._aceite_fixo = lambda tr, t: []
        try:
            for nn in ('90', '94', '96', '98'):
                self.assertTrue(any(f.startswith('fechamento travado:') for f in
                                    T._aceite_interno(self.tr, self.tr.ticket(nn)).falhas), nn)
        finally:
            T._aceite_fixo = orig

    def test_descarte_do_r14_nao_elimina_a_obrigacao(self):
        """Na rodada 2 a frente 14 descartou o R14_CAFE: o ponto continua e exige a justificativa do descarte."""
        self.assertNotIn('R14_CAFE', INS._ids_do_ticket(self.tr, '14'))
        self.assertIn('RC-R14_CAFE', [p['id'] for p in INS.pontos(self.tr, '14')])


class TestRegrasSinteticas(unittest.TestCase):
    """5. Nada é descartado em silêncio; substituída preservada sem obrigar; conflito identificado; tamanho sem omissão."""

    def setUp(self):
        self.cli = Path(tempfile.mkdtemp(prefix='p0_sint_')) / 'CLIENTE - 999'
        raiz = self.cli / '2. Diagnóstico' / '.scratch' / 'diagnostico'
        (raiz / 'issues').mkdir(parents=True)
        (raiz / 'issues' / '10-frente.md').write_text('# 10 · Frente\n\n**Status:** done\n', encoding='utf-8')
        s = raiz / 'saidas' / '10'
        s.mkdir(parents=True)
        (s / 'recortes.py').write_text('def levantar_t10(ctx):\n    ctx.registrar(id="O1", consulta="012")\n', encoding='utf-8')
        (s / 'julgamento.json').write_text('{}', encoding='utf-8')
        (s / '_devolucao.md').write_text(
            '## 2026-11-26T19:52:36 — 91: pendência em texto\n- automática do motor\n\n'
            '## Orientação do coordenador, rodada 1\n- O1: recalcule a base sem ICMS\n- O1: conferir o F100\n\n'
            '## Orientação do coordenador, rodada 2 (substitui DEV1)\n- O1: use a memória da revisão crítica\n\n'
            '## Complemento: acentuação\nCorrija os acentos do título.\n', encoding='utf-8')
        self.tr = T.Tracker(str(self.cli))

    def tearDown(self):
        shutil.rmtree(self.cli.parent, ignore_errors=True)

    def test_5_rodadas_somam_e_substituida_fica_no_historico_sem_obrigar(self):
        texto, man = INS.compor(self.tr, ['10'])
        for trecho in ('recalcule a base sem ICMS', 'use a memória da revisão crítica', 'Corrija os acentos'):
            self.assertIn(trecho, texto)
        self.assertIn('SUBSTITUÍDA por DEV2', texto)
        self.assertEqual([p['id'] for p in INS.pontos(self.tr, '10')], ['DEV2.1', 'DEV3'])
        self.assertNotIn('automática do motor', texto)

    def test_5_instrucao_entregue_antes_nao_some_quando_sai_da_fonte(self):
        (self.tr.saida('10') / '_instrucoes_entregues.json').write_text(json.dumps([{'ts': 'x', 'modalidade': 'd',
            'instrucoes': [{'ticket': '10', 'id': 'RC-O99', 'pontos': ['RC-O99'], 'sha256': 'x' * 64}]}]), encoding='utf-8')
        self.assertIn('RC-O99', {p['id'] for p in INS.pontos(self.tr, '10')})

    def test_conflito_entre_instrucoes_e_identificado(self):
        with open(self.tr.saida('10') / '_devolucao.md', 'a', encoding='utf-8') as f:
            f.write('\n## Orientação do coordenador, rodada 3\n- O1: mantenha o valor do F100 como está\n')
        adr = self.tr.d / 'docs' / 'adr'
        adr.mkdir(parents=True)
        (adr / '0020-o1.md').write_text('# 0020 — O1\n\nDescarte o O1: a premissa não se sustenta.\n', encoding='utf-8')
        pts = {p['id']: p for p in INS.pontos(self.tr, '10')}
        self.assertIn('CONF-O1', pts)
        self.assertTrue(set(pts['CONF-O1']['conflito']) >= {'ADR0020'})
        self.assertTrue(any(f.startswith('DEVOLUCAO_SEM_TRATAMENTO: CONF-O1') for f in INS.conferir(self.tr, '10')))

    def test_tamanho_nunca_omite_ponto_material(self):
        velho = INS.LIMITE_PROMPT
        INS.LIMITE_PROMPT = 10
        try:
            texto, man = INS.compor(self.tr, ['10'])
        finally:
            INS.LIMITE_PROMPT = velho
        self.assertIn('LEIA-O INTEIRO', texto)
        for p in INS.pontos(self.tr, '10'):
            self.assertIn(f'- {p["id"]} · assinatura', texto)
        integral = (self.tr.saida('10') / '_instrucoes_vigentes.md').read_text(encoding='utf-8')
        self.assertIn('recalcule a base sem ICMS', integral)

    def test_correcao_por_auditoria_independente_e_ponto_do_93(self):
        (self.tr.raiz / 'issues' / '93-correcao.md').write_text('# 93 · Correção\n\n**Status:** claimed\n', encoding='utf-8')
        (self.tr.raiz / 'revisao.md').write_text('## Assertividade\n- RV-A1 [Alto] 14 — R14_CAFE sobre café com alíquota zero — '
                                                 'Lei 10.925 — descartar\n- RV-A2 [Baixo] texto\n', encoding='utf-8')
        self.assertEqual([p['id'] for p in INS.pontos(self.tr, '93')], ['RV-A1'])


def aceite_com_instrucoes(cliente, nn):
    """Aceite falso dos testes do supervisor + a cobrança real das instruções (a parte sob teste)."""
    r = aceite_falso(cliente, nn)
    tr = T.Tracker(cliente)
    if int(nn) < 90:
        r.falhas += INS.conferir(tr, nn)
    elif nn in ('90', '91', '94', '96', '98'):
        r.falhas += [f'fechamento travado: {m}' for m in INS.pendencias_fechamento(tr)]
    return r


class TestFluxoCompleto(Base):
    """Devolução → despacho → aceite reprovado por falta de tratamento → retomada com as instruções → tratamento → done."""

    def setUp(self):
        super().setUp()
        T.aceite = aceite_com_instrucoes
        self.frente('10')
        s = self.tr.saida('10')
        s.mkdir(parents=True, exist_ok=True)
        (s / 'recortes.py').write_text('def levantar_t10(ctx):\n    ctx.registrar(id="O1", consulta="010")\n', encoding='utf-8')
        (s / '_devolucao.md').write_text('## Orientação do coordenador, rodada 1\n- O1: recalcule sem o ICMS na base\n',
                                         encoding='utf-8')

    def test_fluxo_devolucao_ate_done(self):
        self.roteiro({'10:executor': ['ok', 'tratar']})
        self.assertEqual(self.rodar(), 0)
        c = self.chamadas()
        self.assertEqual([x['acao'] for x in c[:2]], ['ok', 'tratar'])
        self.assertTrue(c[0]['tem_instrucoes'] and c[1]['tem_instrucoes'])       # despacho e retomada levam as instruções
        self.assertEqual(c[1]['modo'], 'retomar')
        self.assertEqual(self.tr.ticket('10').status, 'done')
        hist = json.loads((self.tr.saida('10') / '_instrucoes_entregues.json').read_text(encoding='utf-8'))
        self.assertEqual([h['modalidade'].split(':')[0] for h in hist][:2], ['despacho_completo', 'retomada_parcial'])

    def test_resposta_generica_nao_fecha(self):
        self.roteiro({'10:executor': ['tratar_generico']})
        self.rodar()
        self.assertNotEqual(self.tr.ticket('10').status, 'done')
        self.assertTrue(INS.conferir(self.tr, '10'))

    def test_fechamento_nao_avanca_com_ponto_aberto(self):
        self.tr.gravar_status('10', 'done')
        for nn in ('90', '94', '96', '98'):
            self.assertTrue(any(f.startswith('fechamento travado') for f in aceite_com_instrucoes(self.cli, nn).falhas))


if __name__ == '__main__':
    unittest.main()
