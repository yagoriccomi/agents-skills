"""Contratos entre tickets (2.2.1): regressões dos defeitos D1, D2 e D3 da homologação da 444 e da reprovação do 90 da
451 (CRED_ICMS), sem rodar diagnóstico. A regra de contrato usada aqui é a do motor (familias.avaliar_investigacao,
frentes.validar_motivo), não uma cópia.

- D2: decisão do plano (06) em formato incompatível volta ao 06 (produtor), não às frentes; o aceite do 06 roda o
  contrato do motor sobre o que ele grava.
- D1: erro verdadeiro seguido de avisos extensos: o roteamento lê os itens estruturados e ignora os avisos.
- Repetição sem progresso aciona a recuperação especializada uma vez e para (sem cinco voltas iguais).
- Correção mecânica de formato não chama agente nem reabre dependentes.
- A guarda desfaz mudança de conclusão fora do alvo.
- D3: toda reprovação de 90 vira evento `reprovado` com assinatura, responsáveis e itens.
"""
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import contrato_tickets as C  # noqa: E402
import familias as FA  # noqa: E402
import supervisor as S  # noqa: E402
import tickets as T  # noqa: E402
from test_supervisor import Base, opts  # noqa: E402

MOTIVO_444 = ('ATIVIDADE_INCOMPATIVEL: transportadora que só emite CT-e; não industrializa nem é equiparada a industrial, '
              'logo não é contribuinte do IPI (art. 51 do CTN; arts. 8º e 9º do RIPI/2010)')
FRENTE_13 = """# 13: ICMS, CIAP e IPI

**O que entrega:** destino de cada item do escopo.
**Blocked by:** 07
**Status:** done
**Tipo:** investigação
**Frente:** icms
**Escopo:** consultas 013; famílias CRED_IPI, CRED_ICMS

## Critérios de aceite
- [ ] aceite
"""


def det90_motor(tr, opts_):
    """90 de teste: junta as famílias das saídas e aplica o gate real do motor (familias.avaliar_investigacao); devolve
    os itens das famílias declaradas (as não declaradas acusariam FAMILIA_SEM_ESTADO, fora deste cenário)."""
    fams = {}
    for s in sorted(tr.saidas.iterdir()):
        j = T._ler_json(s / 'julgamento.json', {}) or {}
        fams.update(j.get('familias') or {})
    inv = FA.avaliar_investigacao({'familias': fams}, [])
    itens = [{'nivel': 'pendencia', 'tipo': p['tipo'], 'chave': p['chave'], 'mensagem': p['mensagem']}
             for p in inv['pendencias'] if p.get('chave') in fams]
    if not itens:
        tr.saida('90').mkdir(parents=True, exist_ok=True)
        (tr.saida('90') / 'ok_executor').write_text('ok', encoding='utf-8')   # o aceite falso do 90 lê isto
        return 'junção e validação ok'
    return S._reprovacao(tr, itens, [], 'aceite do 90 reprovado')


class Cenario(Base):
    def setUp(self):
        super().setUp()
        (self.tr.issues / '13-icms.md').write_text(FRENTE_13, encoding='utf-8')
        self.tr.saida('13').mkdir(parents=True, exist_ok=True)
        (self.tr.saida('13') / 'ok_executor').write_text('ok', encoding='utf-8')
        self.julg06({'CRED_IPI': {'estado': 'inaplicavel', 'motivo': MOTIVO_444}})
        self.reabrir('90')
        self._det90 = S.EXECUTORES['90']
        S.EXECUTORES['90'] = det90_motor

    def tearDown(self):
        S.EXECUTORES['90'] = self._det90
        super().tearDown()

    def julg06(self, familias):
        (self.tr.saida('06') / 'julgamento.json').write_text(json.dumps({'familias': familias}, ensure_ascii=False),
                                                              encoding='utf-8')

    def eventos(self, **filtro):
        evs = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        return [e for e in evs if all(e.get(k) == v for k, v in filtro.items())]


class TestRoteamento(Cenario):
    def test_decisao_do_06_volta_ao_06_e_nao_as_frentes(self):
        ret = det90_motor(self.tr, opts())
        self.assertEqual([i['tipo'] for i in ret.itens], ['FAMILIA_MOTIVO_AUSENTE'])
        self.assertEqual(list(ret.por), ['06'])                   # produtor da decisão, não a frente que investiga
        it = ret.por['06'][0]
        self.assertEqual((it['papel'], it['campo'], it['arquivo']), ('produtor', 'familias', 'saidas/06/julgamento.json'))

    def test_dado_que_falta_vai_ao_investigador(self):
        prov, inv = C.proveniencia(self.tr), C.investigadores(self.tr)
        item = {'tipo': 'FAMILIA_SEM_ESTADO', 'chave': 'CRED_ICMS', 'mensagem': 'FAMILIA_SEM_ESTADO: CRED_ICMS'}
        self.assertEqual(C.responsavel(item, prov, inv), ('13', 'investigador'))

    def test_erro_verdadeiro_seguido_de_avisos_extensos(self):
        # D1: na 444 a cauda de 600 caracteres tinha só avisos (O13_DIESEL, R16_RECEITA, O10M, T12_TEMA69_FRETE)
        validacao = {'erros': [], 'pendencias': ["FAMILIA_MOTIVO_AUSENTE: família CRED_IPI exige motivo estruturado"],
                     'avisos': [f'[AVISO] CATALOGO_INEXISTENTE: O13_DIESEL: texto longo {i} ' + 'x' * 200 for i in range(40)]
                     + ['[AVISO] ACAO_ANTERIOR_NAO_VERIFICADA: O10M', '[AVISO] R16_RECEITA', '[AVISO] T12_TEMA69_FRETE'],
                     'itens': [{'nivel': 'pendencia', 'tipo': 'FAMILIA_MOTIVO_AUSENTE', 'chave': 'CRED_IPI',
                                'mensagem': 'FAMILIA_MOTIVO_AUSENTE: família CRED_IPI exige motivo estruturado'}]}
        for nn, aid in (('10', 'O10M'), ('12', 'T12_TEMA69_FRETE'), ('16', 'R16_RECEITA')):
            self.tr.saida(nn).mkdir(parents=True, exist_ok=True)
            (self.tr.saida(nn) / 'julgamento.json').write_text(json.dumps({'carteira': {aid: {}}}), encoding='utf-8')
        itens = C.itens_validacao(validacao)
        self.assertEqual(len(itens), 1)
        por, sem = C.rotear_itens(self.tr, itens)
        self.assertEqual((list(por), sem), (['06'], []))

    def test_validador_legado_sem_itens_tambem_ignora_avisos(self):
        itens = C.itens_validacao({'erros': [], 'pendencias': ['FAMILIA_MOTIVO_AUSENTE: família CRED_IPI ...'],
                                   'avisos': ['[AVISO] O13_DIESEL']})
        self.assertEqual([i['tipo'] for i in itens], ['FAMILIA_MOTIVO_AUSENTE'])
        por, _ = C.rotear_itens(self.tr, itens)
        self.assertEqual(list(por), ['06'])

    def test_validador_do_motor_grava_tipo_e_chave(self):
        import validar_especificacao as V
        r = V._estruturar({'erros': ['RECORTES: erro de sintaxe'], 'pendencias': [
            'FAMILIA_MOTIVO_AUSENTE: x', 'CONSULTA_PARCIAL: 010'], 'avisos': ['[AVISO] y']},
            [{'tipo': 'FAMILIA_MOTIVO_AUSENTE', 'chave': 'CRED_IPI', 'mensagem': 'x'}])
        self.assertEqual([(i['nivel'], i['tipo'], i['chave']) for i in r['itens']],
                         [('erro', 'RECORTES', None), ('pendencia', 'FAMILIA_MOTIVO_AUSENTE', 'CRED_IPI'),
                          ('pendencia', 'CONSULTA_PARCIAL', None)])


class TestAceiteDoProdutor(Cenario):
    def test_aceite_do_06_roda_o_contrato_do_motor(self):
        T.aceite = self._aceite                               # aceite real do 06; o contrato é o gate real do motor
        orig, T._validar_contrato = T._validar_contrato, lambda tr, t: [
            p['mensagem'] for p in FA.avaliar_investigacao(
                {'familias': (T._ler_json(tr.saida(t.id) / 'julgamento.json', {}) or {}).get('familias')}, [])
            ['pendencias'] if p.get('chave') == 'CRED_IPI']
        try:
            f = T.aceite(self.cli, '06').falhas
            self.assertTrue(any('contrato do motor: FAMILIA_MOTIVO_AUSENTE' in x for x in f), f)
            self.julg06({'CRED_IPI': {'estado': 'inaplicavel', 'motivo': {
                'codigo': 'ATIVIDADE_INCOMPATIVEL', 'atividade': 'transporte', 'norma': 'CTN art. 51'},
                'elegibilidade_juridica': {'status': 'inelegivel'}}})
            self.assertFalse([x for x in T.aceite(self.cli, '06').falhas if 'contrato do motor' in x])
        finally:
            T._validar_contrato = orig


class TestRecuperacao(Cenario):
    def test_responsavel_corrige_na_primeira_devolucao(self):
        self.roteiro({'06:executor': ['corrigir_motivo']})
        self.assertEqual(self.rodar(), 0)
        self.assertEqual([(c['tickets'], c['papel']) for c in self.chamadas()], [('06', 'executor')])
        self.assertEqual(self.tr.ticket('90').status, 'done')
        self.assertEqual(self.tr.ticket('13').status, 'done')         # a frente não foi devolvida
        dev = self.eventos(tipo='devolvido')
        self.assertEqual([(e['ticket'], e['papel']) for e in dev], [('06', ['produtor'])])
        rep = self.eventos(ticket='90', para='reprovado')               # D3: a reprovação do 90 é evento
        self.assertEqual(len(rep), 1)
        self.assertEqual(rep[0]['responsaveis'], ['06'])
        self.assertTrue(rep[0]['assinatura'])
        self.assertTrue(self.eventos(ticket='90', tipo='resolvido'))
        self.assertEqual(self.eventos(ticket='06', tipo='correcao_contrato')[0]['natureza'], 'formato')

    def test_sem_progresso_aciona_recuperacao_uma_vez(self):
        self.roteiro({'06:executor': ['ok'], '06:recuperador': ['corrigir_motivo']})
        self.assertEqual(self.rodar(), 0)
        self.assertEqual([(c['tickets'], c['papel']) for c in self.chamadas()], [('06', 'executor'), ('06', 'recuperador')])
        self.assertEqual(len(self.eventos(ticket='90', para='sem_progresso')), 1)
        self.assertTrue(self.eventos(ticket='06', tipo='recuperacao'))
        self.assertEqual(self.tr.ticket('90').status, 'done')

    def test_recuperacao_sem_efeito_para_sem_laco(self):
        self.roteiro({'06:executor': ['ok'], '06:recuperador': ['ok']})
        self.assertEqual(self.rodar(), 2)
        self.assertEqual(len(self.chamadas()), 2)                     # executor + recuperador, não 5 voltas de 4 frentes
        self.assertTrue(self.eventos(ticket='90', para='esgotado'))
        self.assertEqual(len(self.eventos(ticket='90', para='reprovado')), 3)

    def test_guarda_desfaz_mudanca_fora_do_alvo(self):
        self.julg06({'CRED_IPI': {'estado': 'inaplicavel', 'motivo': MOTIVO_444},
                     'RET_INSS': {'estado': 'inaplicavel', 'motivo': {'codigo': 'REGIME_INCOMPATIVEL', 'regime': 'x',
                                                                      'periodo': '2022-2026'}}})
        self.roteiro({'06:executor': ['corrigir_e_mudar_outra']})
        self.assertEqual(self.rodar(), 0)
        fams = json.loads((self.tr.saida('06') / 'julgamento.json').read_text(encoding='utf-8'))['familias']
        self.assertEqual(fams['RET_INSS']['estado'], 'inaplicavel')    # a guarda desfez
        self.assertEqual(fams['CRED_IPI']['motivo']['codigo'], 'ATIVIDADE_INCOMPATIVEL')   # a correção do alvo ficou
        self.assertTrue(self.eventos(ticket='06', tipo='guarda'))

    def test_correcao_mecanica_sem_agente_e_sem_reabrir_dependentes(self):
        self.julg06({'CRED_IPI': {'estado': 'Inaplicável', 'motivo': {
            'codigo': 'ATIVIDADE_INCOMPATIVEL', 'atividade': 'transporte', 'norma': 'CTN art. 51'},
            'elegibilidade_juridica': {'status': 'inelegivel'}}})
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.chamadas(), [])
        fams = json.loads((self.tr.saida('06') / 'julgamento.json').read_text(encoding='utf-8'))['familias']
        self.assertEqual(fams['CRED_IPI']['estado'], 'inaplicavel')
        self.assertTrue(self.eventos(ticket='06', tipo='correcao_mecanica'))
        self.assertFalse([e for e in self.eventos(para='ready-for-agent') if 'reconferência' in str(e.get('origem'))])
        self.assertEqual({t.id: t.status for t in self.tr.tickets() if t.id in ('06', '07', '13')},
                         {'06': 'done', '07': 'done', '13': 'done'})


class TestGuarda(unittest.TestCase):
    def test_pendencia_de_forma_nao_muda_conclusao(self):
        antes = {'familias': {'CRED_IPI': {'estado': 'inaplicavel', 'motivo': 'ATIVIDADE_INCOMPATIVEL: x'}}}
        depois = {'familias': {'CRED_IPI': {'estado': 'sem_achado', 'motivo': {'codigo': 'ATIVIDADE_INCOMPATIVEL'}}}}
        it = [{'tipo': 'FAMILIA_MOTIVO_AUSENTE', 'chave': 'CRED_IPI'}]
        novo, desfeitos = C.aplicar_guarda(antes, depois, it)
        self.assertEqual(novo['familias']['CRED_IPI'], {'estado': 'inaplicavel', 'motivo': {'codigo': 'ATIVIDADE_INCOMPATIVEL'}})
        self.assertTrue(desfeitos)

    def test_pendencia_de_conteudo_pode_mudar_o_alvo(self):
        # 451: CRED_ICMS pendente_prova com achado O18_CIAP da frente 18 (FAMILIA_ESTADO_INCOERENTE): o dono muda o estado
        antes = {'familias': {'CRED_ICMS': {'estado': 'pendente_prova'}}}
        depois = {'familias': {'CRED_ICMS': {'estado': 'investigada', 'achados': ['O18_CIAP_1']}}}
        novo, desfeitos = C.aplicar_guarda(antes, depois, [{'tipo': 'FAMILIA_ESTADO_INCOERENTE', 'chave': 'CRED_ICMS'}])
        self.assertEqual((novo, desfeitos), (depois, []))
        self.assertEqual(C.natureza_da_mudanca(antes, depois), 'conteudo')

    def test_assinatura_ignora_texto_e_ordem(self):
        a = C.assinatura([{'tipo': 'X', 'chave': 'A', 'mensagem': 'um'}, {'tipo': 'Y', 'chave': 'B', 'mensagem': 'x'}])
        b = C.assinatura([{'tipo': 'Y', 'chave': 'B', 'mensagem': 'y'}, {'tipo': 'X', 'chave': 'A', 'mensagem': 'dois'}])
        self.assertEqual(a, b)


if __name__ == '__main__':
    unittest.main()


RODADAS_91_444 = [   # pendências reais do 91 na retomada da 444 (26/11/2026, 10:34–10:40), por volta
    [('15', 'ABERTO 9 · 104 - e-CAC - Pagamentos x PER-DCOMP.xlsx: DARF_DUPLICADO, DARF_EXCESSO, PER_COBERTURA'),
     ('13', 'ABERTO 6 · inaplicável sem fato e fundamento: IPI_AJUSTES, IPI_ATACADO'),
     ('11', 'ABERTO 2 · universo da conclusão ilegível ou repetido: COF_AJUSTES, PIS_AJUSTES'),
     ('16', 'ABERTO 1 · 105 - e-CAC - Monetização por Tributo.xlsx: 105_ROTAS'),
     ('16', 'PENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) de leitura e 9 aba(s) com linhas sem destinação')],
    [('15', 'ABERTO 3 · inaplicável sem fato e fundamento: DCOMP_DESTINO, PER_COBERTURA, PER_PROCESSO'),
     ('16', 'ABERTO 1 · 105 - e-CAC - Monetização por Tributo.xlsx: 105_ROTAS'),
     ('16', 'PENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) de leitura e 6 aba(s) com linhas sem destinação')],
    [('15', 'ABERTO 9 · 104 - e-CAC - Pagamentos x PER-DCOMP.xlsx: DARF_DUPLICADO, DARF_EXCESSO, PER_COBERTURA'),
     ('16', 'ABERTO 1 · 105 - e-CAC - Monetização por Tributo.xlsx: 105_ROTAS'),
     ('16', 'PENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) de leitura e 9 aba(s) com linhas sem destinação')],
    [('16', 'ABERTO 1 · 105 - e-CAC - Monetização por Tributo.xlsx: 105_ROTAS'),
     ('16', 'PENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) de leitura e 6 aba(s) com linhas sem destinação')],
    [('16', 'ABERTO 1 · 105 - e-CAC - Monetização por Tributo.xlsx: 105_ROTAS'),
     ('16', 'PENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) de leitura e 6 aba(s) com linhas sem destinação')],
]


class TestProgressoD4(Base):
    """D4 (retomada da 444): o teto geral contou voltas com progresso (43 → 13 → 27 → 7 pontos) e esgotou o 91 no mesmo
    passo em que lançou a recuperação da 16; ninguém conferiu se ela resolveu."""

    def setUp(self):
        super().setUp()
        for nn in ('11', '13', '15', '16'):
            self.frente(nn, 'done')
            (self.tr.saida(nn) / 'ok_executor').parent.mkdir(parents=True, exist_ok=True)
            (self.tr.saida(nn) / 'ok_executor').write_text('ok', encoding='utf-8')
        self.reabrir('91')
        self.voltas = [list(r) for r in RODADAS_91_444]
        self._det91 = S.EXECUTORES['91']

        def det91(tr, opts_):
            if self.voltas:
                por = {}
                for nn, m in self.voltas.pop(0):
                    por.setdefault(nn, []).append(m)
                return S.Retorno('fechar código 2', por_texto=por)
            tr.saida('91').mkdir(parents=True, exist_ok=True)
            (tr.saida('91') / 'ok_executor').write_text('ok', encoding='utf-8')
            return 'fechar código 0'
        S.EXECUTORES['91'] = det91

    def tearDown(self):
        S.EXECUTORES['91'] = self._det91
        super().tearDown()

    def test_progresso_nao_esgota_e_recuperacao_e_conferida(self):
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.tr.ticket('91').status, 'done')
        evs = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        rep = [e for e in evs if e['ticket'] == '91' and e['para'] == 'reprovado']
        self.assertEqual([e['tamanho'] for e in rep], [27, 10, 19, 7, 7])
        self.assertEqual([e['progresso'] for e in rep], [True, True, False, True, False])
        self.assertFalse([e for e in evs if e['para'] == 'esgotado'])
        self.assertTrue([c for c in self.chamadas() if c['papel'] == 'recuperador' and c['tickets'] == '16'])

    def test_assinatura_de_texto_ignora_contagens(self):
        a = C.assinatura([{'tipo': 'TEXTO', 'mensagem': 'ABERTO 9 · x: A, B'}, {'tipo': 'TEXTO', 'mensagem': '9 aba(s)'}])
        b = C.assinatura([{'tipo': 'TEXTO', 'mensagem': 'ABERTO 3 · x: A, B'}, {'tipo': 'TEXTO', 'mensagem': '6 aba(s)'}])
        self.assertEqual(a, b)
        self.assertEqual(C.tamanho([{'mensagem': 'ABERTO 9 · x'}, {'mensagem': 'linhas: 0 falha(s) e 6 aba(s) com'}]), 15)


class TestFechamentoD5(Base):
    """D5 (retomada da 444 em 2.2.2): o fechar mostra "ABERTO 1 · # - ...: papel #/# e monetização da Centr: 105_ROTAS"
    (números trocados por # e motivo cortado); a frente 16 recebeu isso 6 vezes e nunca soube que o motor recusa o papel
    105 como fonte. A cobertura de linhas sem dono era ignorada a cada volta."""

    def setUp(self):
        super().setUp()
        for nn in ('10', '16'):
            self.frente(nn, 'done')
            self.tr.saida(nn).mkdir(parents=True, exist_ok=True)
        ck = {'pontos': {'105_ROTAS': {'estado': 'sem_achado', 'resultado': 'r', 'fontes': [
            {'arquivo': '2. Diagnóstico/105 - X - e-CAC - Monetização por Tributo.xlsx', 'localizador': 'Rotas'}]}}}
        (self.tr.saida('16') / 'checklist.json').write_text(json.dumps(ck, ensure_ascii=False), encoding='utf-8')
        (self.tr.saida('10') / 'checklist.json').write_text(json.dumps({'pontos': {'010_X': {'fontes': [
            {'arquivo': '2. Diagnóstico/Exceções por Item.xlsx', 'localizador': 'Exceções'}]}}}, ensure_ascii=False),
            encoding='utf-8')
        self.tr.base.mkdir(parents=True, exist_ok=True)
        v = self.tr.an / 'Execucoes PF' / 'diagnosticos' / '20261126T000000Z-x'
        v.mkdir(parents=True)
        self.cobertura = v / 'cobertura_de_linhas.json'

    def det_fechar(self):
        def fechar_falso(*a, **k):      # o fechar.py grava os dois arquivos estruturados durante a execução
            (self.tr.base / 'recibos_checklist.json').write_text(json.dumps({'abertos': {
                '105_ROTAS': '105 - X - e-CAC - Monetização por Tributo.xlsx: papel 104/105 e monetização da Central '
                             'são regravados depois do motor'}}), encoding='utf-8')
            self.cobertura.write_text(json.dumps({'abas_sem_trilha': [
                {'fonte': 'Exceções por Item.xlsx', 'aba': 'Exceções', 'linhas_com_conteudo': 126},
                {'fonte': 'DCTFWeb - Débitos Mensais 2026 - X.xlsx', 'aba': 'Resumo Mensal', 'linhas_com_conteudo': 27}]},
                ensure_ascii=False), encoding='utf-8')
            return 2, ('ABERTO 1 · # - X - e-CAC - Monetização por Tributo.xlsx: papel #/# e monetização da Centr: '
                       '105_ROTAS\nPENDÊNCIA · COBERTURA_DE_LINHAS · linhas: 0 falha(s) e 2 aba(s)')
        orig = S._py
        S._py = fechar_falso
        try:
            return S.det_fechar('91')(self.tr, opts())
        finally:
            S._py = orig

    def test_motivo_inteiro_ao_produtor_do_ponto(self):
        ret = self.det_fechar()
        self.assertIn('16', ret.por)
        it = [i for i in ret.por['16'] if i['tipo'] == 'CHECKLIST_ABERTO'][0]
        self.assertIn('regravados depois do motor', it['mensagem'])          # a causa inteira, não "papel #/#"
        self.assertEqual(it['papel'], 'produtor')
        self.assertIn('recibos_checklist.proibida', C.contrato_do_tipo(it))
        cob = [i for i in ret.por.get('10', []) if i['tipo'] == 'COBERTURA_DE_LINHAS']
        self.assertEqual([i['chave'] for i in cob], ['Exceções por Item.xlsx'])   # quem cita o arquivo responde por ele
        self.assertEqual(len(ret.sem), 1)                                     # DCTFWeb: ninguém cita nem investiga
        self.assertFalse(ret.por_texto)

    def test_sem_dono_vai_ao_agente_do_fechamento_depois_dos_donos(self):
        ret = self.det_fechar()
        sup = S.Supervisor(self.cli, opts())
        sup.preparar()
        self.tr.gravar_status('91', 'claimed')
        sup.devolucao('91', sup.est.t('91'), ret)
        self.assertTrue(sup.est.t('91').get('via_agente'))
        self.assertIn('DCTFWeb', (self.tr.saida('91') / '_devolucao.md').read_text(encoding='utf-8'))
        self.assertEqual(self.tr.ticket('16').status, 'ready-for-agent')

    def test_aceite_recusa_fonte_que_o_motor_recusa(self):
        p = self.cli / '2. Diagnóstico' / '105 - X - e-CAC - Monetização por Tributo.xlsx'
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.title = 'Rotas'
        wb.save(p)
        ck = json.loads((self.tr.saida('16') / 'checklist.json').read_text(encoding='utf-8'))['pontos']
        f = T._checar_fontes_checklist(self.tr, ck)
        self.assertTrue(any('o fechamento recusa' in x and 'regravados depois do motor' in x for x in f), f)


class TestIndicacaoD6(Base):
    """D6 (retomada da 444 em 2.2.3): o agente do 91 achou o dono das abas do DCTFWeb sem ponto (15), mas só grava na
    própria saída e não tinha como encaminhar; reprovou três vezes e esgotou."""

    def setUp(self):
        super().setUp()
        self.frente('15', 'done')
        self.tr.saida('15').mkdir(parents=True, exist_ok=True)
        (self.tr.saida('15') / 'ok_executor').write_text('ok', encoding='utf-8')
        self.reabrir('91')
        self.voltas = 0
        self._det91 = S.EXECUTORES['91']

        def det91(tr, opts_):
            self.voltas += 1
            if self.voltas == 1:          # sem dono: vai ao agente do 91
                return S.Retorno('fechar código 2', sem=['DCTFWeb - Débitos Mensais › Resumo Mensal: 27 linha(s)'])
            tr.saida('91').mkdir(parents=True, exist_ok=True)
            (tr.saida('91') / 'ok_executor').write_text('ok', encoding='utf-8')
            return 'fechar código 0'
        S.EXECUTORES['91'] = det91

    def tearDown(self):
        S.EXECUTORES['91'] = self._det91
        super().tearDown()

    def test_agente_indica_o_dono_e_a_rotina_roda_de_novo(self):
        self.roteiro({'91:executor': ['indicar_15']})
        self.assertEqual(self.rodar(), 0)
        c = [(x['tickets'], x['papel']) for x in self.chamadas()]
        self.assertEqual(c, [('91', 'executor'), ('15', 'executor')])   # agente do 91 indica; o 15 corrige
        self.assertEqual(self.voltas, 2)                                  # a rotina voltou como máquina
        evs = [json.loads(x) for x in (self.tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertTrue([e for e in evs if e.get('tipo') == 'indicacao' and e['tickets'] == ['15']])
        self.assertTrue([e for e in evs if e.get('tipo') == 'devolvido' and e['ticket'] == '15'])
        self.assertEqual(self.tr.ticket('91').status, 'done')
