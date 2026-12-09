"""2.3.14: o e-mail abre pela conclusão efetiva do diagnóstico (reprovação do Diego na caso de referência, 28/11/2026).

O e-mail da 112 trazia a relação genérica de oportunidades, quase tudo "a verificar", "monetização a verificar" e
"prazo não demonstrado", embora a carteira já tivesse via, data limite e valor. Aqui: o critério dos quatro grupos
(`conclusao_email.py`), o conferente novo (`conferir_comunicacao.py`) reprovando o formato antigo da caso de referência e da CLIENTE_910,
e o e-mail gerado pela função nova passando. Fixtures mínimas com títulos e valores reais dos dois casos.
"""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EMAIL = AQUI.parent / 'email' / 'scripts'
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import conferir_entrega as CE  # noqa: E402


def _carregar(nome):
    """Carrega os scripts de e-mail da mesma versão da skill."""
    if str(EMAIL) not in sys.path:
        sys.path.insert(0, str(EMAIL))
    spec = importlib.util.spec_from_file_location(nome, EMAIL / f'{nome}.py')
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


CONC = _carregar('conclusao_email')
CC = _carregar('conferir_comunicacao')
EE = _carregar('estimadas_email')

T_ENERGIA = 'Crédito de PIS/COFINS sobre energia elétrica não tomado (base sem ICMS)'
T_SALDO_NEG = 'Saldo negativo de IRPJ 2025: IRRF de aplicação financeira não deduzido na ECF'
T_SALDO_CRED = 'Saldo credor de PIS/COFINS não transportado (1100/1500)'
T_CSLL = 'Saldo negativo de CSLL 2024 já declarado na ECF e não pedido'
T_PEDAGIO = 'Crédito de PIS/COFINS sobre pedágio da frota própria (não pacificado)'
T_ADUBOS = 'Crédito sobre adubos (insumo à alíquota zero) - juridicamente impedido'
T_CIAP = 'CIAP de ICMS sobre ativo não escriturado (sem G125 no período)'
T_ALEM = 'Crédito de PIS/COFINS: base do crédito reduzida além do ICMS nas compras'
T_EMBAL = 'Crédito de PIS/COFINS sobre embalagens de transporte'
T_R1 = 'Crédito extemporâneo de 2022–2024 agrupado no F100 de 12/2024'
T_R24 = 'Crédito de insumos de 2024 lançado em bloco no F100 de 12/2024'
T_R27 = 'DIFAL de uso/consumo e ativo não lançado (filiais MG e SP)'


def _achado(i, tipo, titulo, valor, classe='estimada', status='pendente', docs=(), **extra):
    ap = {'titulo': titulo, 'classe': classe, 'periodo': '2022-01 a 2026-08', 'grau': 'Médio', 'premissa': 'Premissa.',
          'pendencia': 'Documento indicado.', 'destrava': 'XML das notas', 'documentos':
          [{'documento': d, 'conferir': 'base e destaque'} for d in docs]}
    ap.update(extra.pop('ap', {}))
    return dict({'id': i, 'tipo': tipo, 'status': status, 'valor': valor, 'apresentacao': ap}, **extra)


def _persp(m, prazo_meses=None, prazo_texto='prazo não demonstrado', checagem='', via=''):
    return {'esforco': 'checagem_pontual', 'monetizacao': m, 'prazo_meses': prazo_meses, 'prazo_texto': prazo_texto,
            'checagem': checagem, 'falta_na_outra_via': '', 'via_aproveitamento': via, 'pagamento_recuperavel': 0.0,
            'vias_demonstradas': ['absorcao_por_debito_futuro'] if m == 'demonstrada' else [],
            'premissas': 'capacidade média de R$ 47.877,15/mês em COFINS', 'motivo': '', 'retomar_se': '', 'razao': '',
            'janela': {'informada': True, 'fim': '2026-08', 'defasagem_meses': 2, 'periodo': 'mar/2026 a ago/2026'}}


def _item(i, titulo, valor, classe='estimada', natureza='pacificado', vias=('ressarcimento', 'compensacao'),
          como='', condicao='', realizacao='direta', limite='2027-01-31', dias=65, persp=None, pend='', **extra):
    return dict({'id': i, 'titulo': titulo, 'classe': classe, 'natureza': natureza,
                 'classificacao': 'Pacificado' if natureza == 'pacificado' else 'Não pacificado', 'valor': valor,
                 'vias': list(vias), 'como': como, 'condicao': condicao, 'realizacao': realizacao,
                 'prescricao': {'primeira_competencia': '2022-01', 'data_limite': limite} if limite else {},
                 'dias_ate_o_prazo': dias if limite else None, 'perspectiva': persp, 'pendencia_documental': pend,
                 'impedida': None, 'sobreposicao': [], 'sobreposicao_rel': []}, **extra)


def _caso():
    """Recorte da 112 (energia, saldo negativo, pedágio, adubos, CIAP, F100) e da 119 (saldo credor, base além do ICMS)."""
    ach = [
        _achado('O13E', 'Oportunidade', T_ENERGIA, 109948.01, docs=['Contas de energia CEMIG/CPFL 2022-2026']),
        _achado('O17SN', 'Oportunidade', T_SALDO_NEG, 324109.02, docs=['Informes de rendimentos financeiros 2025']),
        _achado('O11_SALDO', 'Oportunidade', T_SALDO_CRED, 544701.68, classe='confirmada', status='aprovado',
                memoria={'recuperacao': {'natureza': 'credito_escritural'}, 'bruto': 600000.00, 'aproveitado': 55298.32,
                         'liquido': 544701.68, 'pasta': {'arquivo': 'memorias/O11_SALDO.xlsx'}}),
        _achado('O19_CSLL', 'Oportunidade', T_CSLL, 41250.00, classe='confirmada', status='aprovado',
                memoria={'recuperacao': {'natureza': 'saldo_negativo'}, 'bruto': 41250.00, 'aproveitado': 0,
                         'liquido': 41250.00, 'pasta': {'arquivo': 'memorias/O19_CSLL.xlsx'}}),
        _achado('O21PED', 'Oportunidade', T_PEDAGIO, 285999.28, docs=['Extratos Sem Parar 2022-2025']),
        _achado('O14A', 'Oportunidade', T_ADUBOS, 2569371.04, docs=['Nenhum documento: o impedimento é normativo'],
                ap={'impedimento': {'questao_decidida': 'Aquisição não sujeita ao pagamento não dá crédito',
                                    'precedente_ou_norma': 'Lei 10.833/2003, art. 3º, §2º, II'}}),
        _achado('O13C', 'Oportunidade', T_CIAP, None, classe='a_apurar', docs=['XML das NF-e de entrada de ativo']),
        _achado('T13_ALEM', 'Oportunidade', T_ALEM, 507395.64, docs=['XML das NF-e de compra com base reduzida']),
        _achado('O30_EMB', 'Oportunidade', T_EMBAL, 12000.50),
        _achado('R1', 'Risco', T_R1, 4711821.33, docs=['Memória do F100 de 12/2024']),
        _achado('R24', 'Risco', T_R24, 2734774.40, ap={'sobreposicao': [{'id': 'R1', 'tipo': 'integral'}]}),
        _achado('R27', 'Risco', T_R27, 746246.55),
        _achado('O99', 'Oportunidade', 'Oportunidade cancelada na revisão', 999.99, status='cancelado'),
    ]
    tz = {'Oportunidade': {'confirmado': {'quantidade': 2, 'bruto': 585951.68, 'ajustes': [], 'liquido': 585951.68},
                           'estimado': {'quantidade': 5, 'bruto': 1239452.45, 'ajustes': [], 'liquido': 1239452.45}},
          'Risco': {'confirmado': {'quantidade': 0, 'bruto': 0.0, 'ajustes': [], 'liquido': 0.0},
                    'estimado': {'quantidade': 3, 'bruto': 8192842.28,
                                 'ajustes': [{'entre': ['R1', 'R24'], 'tipo': 'exclusivo', 'valor': 2734774.40,
                                              'mantido': 'R1'}],
                                 'liquido': 5458067.88}}}
    itens = [
        _item('O13E', T_ENERGIA, 109948.01, como='Retificação da EFD-Contribuições e PER/DCOMP do crédito mantido',
              persp=_persp('a_verificar', checagem='Conferir 3 contas de energia e o histórico de PER no e-CAC')),
        _item('O17SN', T_SALDO_NEG, 324109.02, vias=('compensacao', 'restituicao'), limite='2030-12-31', dias=1491,
              como='Retificar a ECF 2025 (Y570 e N630 linha 20) e transmitir PER/DCOMP de saldo negativo de IRPJ',
              persp=_persp('a_verificar', checagem='Conferir os informes de rendimentos 2025')),
        _item('O11_SALDO', T_SALDO_CRED, 544701.68, classe='confirmada',
              vias=('deducao_escrituracao', 'compensacao', 'restituicao'), limite='2027-02-28', dias=93,
              como='Retificar EFD-Contribuições (1100/1500, M200/M600) e DCTF das competências seguintes',
              persp=_persp('demonstrada', 29.4, 'cerca de 29,4 mês(es)', via='compensação com débitos de PIS/COFINS'),
              sobreposicao_rel=[{'id': 'R27', 'tipo': 'parcial'}]),
        _item('O19_CSLL', T_CSLL, 41250.00, classe='confirmada', vias=('compensacao', 'restituicao'),
              limite='2029-12-31', dias=1126, como='PER/DCOMP do saldo negativo de CSLL de 2024, já declarado na ECF',
              persp=_persp('demonstrada', None, 'conforme o pedido', via='compensação com débitos de IRPJ/CSLL')),
        _item('O21PED', T_PEDAGIO, 285999.28, natureza='nao_pacificado', vias=('acao_judicial',),
              realizacao='condicionada', condicao='êxito judicial; sem precedente vinculante específico',
              persp=_persp('a_verificar')),
        _item('O14A', T_ADUBOS, 2569371.04, natureza='nao_pacificado', vias=('acao_judicial',),
              realizacao='condicionada', impedida_=True, persp=_persp('a_verificar')),
        _item('O13C', T_CIAP, None, classe='a_apurar', vias=('saldo_escritural',), limite=None,
              como='Escrituração do CIAP no bloco G (G125/G130) e do crédito no E111', persp=_persp('a_verificar')),
        _item('T13_ALEM', T_ALEM, 507395.64, vias=('deducao_escrituracao', 'compensacao'), limite='2026-11-30', dias=2,
              como='retificar EFD-Contribuições (crédito extemporâneo) e usar o saldo',
              persp=_persp('demonstrada', 42.8, 'cerca de 42,8 mês(es)', via='compensação com débitos de PIS/COFINS')),
        _item('O30_EMB', T_EMBAL, 12000.50, persp=None),
    ]
    for it in itens:
        if it.pop('impedida_', None):
            it['impedida'] = True
    reg = {'achados': ach, 'totalizacao': tz, 'data_analise': '2026-11-28',
           'validacao_cobertura': {'cobertura': 'cobertura_completa'},
           'totais_por_status': {'Oportunidade': {'aprovado': {'valor': 585951.68, 'quantidade': 2}}},
           'carteira': {'itens': copy.deepcopy(itens)}}
    cart = {'data_analise': '2026-11-28', 'itens': itens}
    return reg, cart


def _pacote(reg, cart):
    pac = Path(tempfile.mkdtemp()) / '20261128T004839Z-561ffef0dc29'
    pac.mkdir()
    (pac / 'diagnostico.json').write_text(json.dumps({'estado': 'concluído'}), encoding='utf-8')
    (pac / 'achados.json').write_text(json.dumps(reg, ensure_ascii=False), encoding='utf-8')
    (pac / 'carteira.json').write_text(json.dumps(cart, ensure_ascii=False), encoding='utf-8')
    # pacote da diagnostico-v2: as regras novas do e-mail valem para ele (a V1 segue como era)
    (pac / 'skill_versao.json').write_text(json.dumps({'versao_skill': {'nome': 'diagnostico-v2'}}), encoding='utf-8')
    return pac


CABECALHO = ['**Assunto:** Diagnóstico Tributário – caso de referência', '', 'A/C [nome do parceiro]', '',
             'Prezados,', '', 'Concluímos o diagnóstico tributário da empresa para o período de 11/2021 a 09/2026 '
             '(prazo prescricional de 60 meses).', '']
SECOES_1_2 = ['**1. Descrição da empresa**', '', '| Dado | Informação |', '|---|---|', '| CNPJ | 99.000.002/0001-48 |', '',
              '**2. Débitos mensais – Capacidade de monetização**', '', 'Débitos declarados na DCTFWeb.', '']
FIM = ['', '**4. Documentos pendentes**', '', '- Ver acima.', '', '**5. Termo de autorização**', '',
       'Fico à disposição para quaisquer esclarecimentos.', '', 'Atenciosamente,', '', 'Diego Herrera Pinatti']


def _email_antigo_bonella():
    """Formato do e-mail reprovado da 112: sem conclusão, tabela inteira "a verificar" / "prazo não demonstrado"."""
    linhas = CABECALHO + SECOES_1_2 + [
        'Para todas as oportunidades, a via de monetização segue "a verificar".', '',
        '**3. Oportunidades identificadas**', '', 'Total confirmado: R$ 585.951,68 (2 oportunidade(s) aprovada(s)).', '',
        '| Oportunidade | Período | Valor identificado | Classificação | Situação | Via de monetização | Prazo estimado de realização |',
        '|---|---|---|---|---|---|---|',
        f'| {T_SALDO_NEG} | 2025-01 a 2025-12 | R$ 324.109,02 | Pacificado | Estimada — pendente de validação | a verificar | prazo não demonstrado |',
        f'| {T_ENERGIA} | 2022-01 a 2026-08 | R$ 109.948,01 | Pacificado | Estimada — pendente de validação | a verificar | prazo não demonstrado |',
        f'| {T_CIAP} | 2021-12 a 2026-08 | valor a apurar | Pacificado | Identificada — valor a apurar | a verificar | prazo não demonstrado |',
        '',
        f'- **{T_ENERGIA} — R$ 109.948,01 (estimativa).** Monetização a verificar (prazo não demonstrado): Conferir 3 contas.',
    ] + FIM
    return '\n'.join(linhas) + '\n'


def _email_antigo_mix():
    """Formato do e-mail da 119: sem conclusão e "a verificar" em item com a monetização demonstrada na carteira."""
    linhas = CABECALHO + SECOES_1_2 + [
        '**3. Oportunidades identificadas**', '',
        '| Oportunidade | Período | Valor identificado | Classificação | Situação | Via de monetização | Prazo estimado de realização |',
        '|---|---|---|---|---|---|---|',
        f'| {T_ALEM} | 2021-11 a 2026-09 | R$ 507.395,64 | Pacificado | Estimada — pendente de validação | a verificar | prazo não demonstrado |',
        f'| {T_ENERGIA} | 2022-01 a 2026-08 | R$ 109.948,01 | Pacificado | Estimada — pendente de validação | demonstrada | cerca de 35,2 mês(es) |',
    ] + FIM
    return '\n'.join(linhas) + '\n'


def _email_novo(pac):
    """E-mail no modelo: abertura, conclusão gerada, seções 1 e 2, e os blocos de `estimadas_email.py` na seção 3."""
    blocos = EE.gerar(pac, conclusao=True)
    conclusao, resto = blocos.split('Total confirmado:', 1)
    linhas = CABECALHO + conclusao.rstrip().split('\n') + [''] + SECOES_1_2 \
        + ['**3. Oportunidades identificadas**', '', 'Total confirmado:' + resto] + FIM
    return '\n'.join(linhas) + '\n'


def _conferir(pac, texto):
    arq = pac / 'E-mail Diagnóstico.md'
    arq.write_text(texto, encoding='utf-8')
    return CC.conferir(pac, arq)


class TestCriterio(unittest.TestCase):
    def setUp(self):
        self.reg, self.cart = _caso()
        self.ach = {a['id']: a for a in self.reg['achados']}
        self.it = {x['id']: x for x in self.cart['itens']}

    def g(self, i):
        return CONC.classificar(self.it[i], self.ach.get(i))

    def test_quatro_grupos(self):
        self.assertEqual(self.g('O19_CSLL'), (CONC.EXECUTAVEL, ''))      # confirmada, pacificada, direta, sem pendência
        self.assertEqual(self.g('O11_SALDO'), (CONC.RETIFICACAO, ''))    # via deducao_escrituracao / "Retificar EFD"
        self.assertEqual(self.g('O13E'), (CONC.DOCUMENTACAO, ''))        # estimada com documento pendente
        self.assertEqual(self.g('O13C'), (CONC.DOCUMENTACAO, ''))        # a apurar com documento pendente
        self.assertEqual(self.g('O21PED'), (CONC.JUDICIAL, ''))          # não pacificado
        self.assertEqual(self.g('O14A'), (CONC.IMPEDIDA, ''))            # impedida: bloco próprio, sem "ajuizar" (2.3.15)

    def test_retificacao_pela_condicao(self):
        it = dict(self.it['O19_CSLL'], condicao='depende de retificar a DCTFWeb de 12/2024')
        self.assertEqual(CONC.classificar(it, self.ach['O19_CSLL'])[0], CONC.RETIFICACAO)

    def test_judicial_precede_documento(self):
        it = dict(self.it['O13E'], vias=['acao_judicial'])
        self.assertEqual(CONC.classificar(it, self.ach['O13E'])[0], CONC.JUDICIAL)

    def test_falta_dado_diz_a_causa(self):
        g, causa = self.g('O30_EMB')
        self.assertEqual(g, CONC.SEM_DADOS)
        self.assertIn('sem documento pendente', causa)
        g, causa = CONC.classificar(dict(self.it['O19_CSLL'], classe=None), None)
        self.assertEqual(g, CONC.SEM_DADOS)
        self.assertIn('classe', causa)
        g, causa = CONC.classificar(dict(self.it['O19_CSLL'], realizacao='condicionada', condicao='trânsito do PER'),
                                    self.ach['O19_CSLL'])
        self.assertEqual(g, CONC.SEM_DADOS)
        self.assertIn('trânsito do PER', causa)

    def test_memoria_vale_o_liquido_e_diz_o_aproveitado(self):
        v = CONC.valor_texto(self.it['O11_SALDO'], self.ach['O11_SALDO'])
        self.assertIn('R$ 544.701,68', v)
        self.assertIn('já aproveitado R$ 55.298,32', v)
        self.assertIn('bruto R$ 600.000,00', v)

    def test_sem_memoria_funciona(self):
        for a in self.reg['achados']:
            a.pop('memoria', None)
        txt = CONC.gerar_md(self.reg, self.cart)
        self.assertIn('R$ 544.701,68', txt)
        self.assertNotIn('aproveitado', txt)

    def test_prazo_vem_da_data_limite(self):
        self.assertEqual(CONC.prazo_texto(self.it['O13E']), 'até 31/01/2027 (65 dias)')
        self.assertIn('uso em cerca de 29,4 mês(es)', CONC.prazo_texto(self.it['O11_SALDO']))
        self.assertNotIn('não demonstrado', CONC.prazo_texto(self.it['O13C']))


class TestConclusaoGerada(unittest.TestCase):
    def setUp(self):
        self.reg, self.cart = _caso()
        self.txt = CONC.gerar_md(self.reg, self.cart)

    def test_ordem_itens_e_riscos(self):
        t = self.txt
        pos = [t.index(f'**{r} (') for _, r in CONC.GRUPOS] + [t.index('**Riscos, à parte')]
        self.assertEqual(pos, sorted(pos))
        self.assertLess(t.index(T_CSLL), t.index('**Depende de retificação'))
        self.assertLess(t.index('**Exige decisão judicial'), t.index(T_ADUBOS))
        self.assertIn('Documento: Contas de energia CEMIG/CPFL 2022-2026', t)
        self.assertIn('Retificar EFD-Contribuições, DCTF', t)
        self.assertNotIn('cancelada', t)
        self.assertNotIn('Nenhum documento', t)

    def test_sem_texto_generico(self):
        for proibido in ('a verificar', 'prazo não demonstrado', 'O13E', 'R24'):
            self.assertNotIn(proibido, self.txt)

    def test_riscos_liquidos_de_sobreposicao(self):
        r = self.txt.split('**Riscos, à parte')[1]
        self.assertIn('exposição líquida de sobreposição R$ 5.458.067,88', r)
        self.assertIn('sobreposição −R$ 2.734.774,40', r)
        linha_r24 = next(l for l in r.split('\n') if l.startswith(f'| {T_R24} |'))
        self.assertIn('fora do líquido', linha_r24)
        self.assertIn(T_R1, linha_r24)

    def test_sobreposicao_dita_no_item(self):
        linha = next(l for l in self.txt.split('\n') if l.startswith(f'| {T_SALDO_CRED} |'))
        self.assertIn(f'não somar com {T_R27}', linha)


class TestConferente(unittest.TestCase):
    def setUp(self):
        self.reg, self.cart = _caso()
        self.pac = _pacote(self.reg, self.cart)

    def codigos(self, falhas):
        return {f.split(':')[0] for f in falhas}

    def test_email_antigo_bonella_reprova(self):
        f = _conferir(self.pac, _email_antigo_bonella())
        c = self.codigos(f)
        self.assertIn('CONCLUSAO-AUSENTE', c, f)
        self.assertIn('PRAZO-NAO-DEMONSTRADO-COM-DATA', c, f)
        self.assertIn('TABELA-GENERICA-A-VERIFICAR', c, f)
        self.assertTrue(any(T_ENERGIA in x and '2027-01-31' in x for x in f if x.startswith('PRAZO-')), f)
        self.assertFalse(any(T_CIAP in x for x in f if x.startswith('PRAZO-')), f)     # sem data limite: não acusa

    def test_email_antigo_mix_reprova(self):
        f = _conferir(self.pac, _email_antigo_mix())
        c = self.codigos(f)
        self.assertIn('CONCLUSAO-AUSENTE', c, f)
        self.assertTrue(any(x.startswith('MONETIZACAO-A-VERIFICAR-DEMONSTRADA') and T_ALEM in x for x in f), f)
        self.assertNotIn('TABELA-GENERICA-A-VERIFICAR', c, f)                         # uma linha já tem a via

    def test_email_gerado_passa(self):
        texto = _email_novo(self.pac)
        self.assertEqual(_conferir(self.pac, texto), [])
        self.assertEqual(CE.reconciliar_email(self.reg, texto), [])

    def test_conclusao_depois_da_secao_1_reprova(self):
        texto = _email_novo(self.pac)
        conc = CONC.gerar(self.pac)
        texto = texto.replace(conc.rstrip(), '').replace('**2. Débitos', conc + '\n**2. Débitos')
        self.assertIn('CONCLUSAO-FORA-DA-ABERTURA', self.codigos(_conferir(self.pac, texto)))

    def test_item_no_grupo_errado_reprova(self):
        texto = _email_novo(self.pac)
        linha = next(l for l in texto.split('\n') if l.startswith(f'| {T_ENERGIA} |'))
        texto = texto.replace(linha + '\n', '').replace(
            '**Depende de retificação (EFD, ECF, DCTFWeb) (1)**\n\n| Oportunidade | Valor | O que falta | Prazo |\n|---|---|---|---|\n',
            '**Depende de retificação (EFD, ECF, DCTFWeb) (1)**\n\n| Oportunidade | Valor | O que falta | Prazo |\n|---|---|---|---|\n'
            + linha + '\n')
        f = _conferir(self.pac, texto)
        self.assertTrue(any(x.startswith('CONCLUSAO-GRUPO-ERRADO') and T_ENERGIA in x for x in f), f)

    def test_grupo_ausente_e_riscos_ausentes_reprovam(self):
        texto = re.sub(r'\*\*Exige decisão judicial \(\d+\)\*\*', 'Exige decisão judicial', _email_novo(self.pac))
        texto = texto.replace('**Riscos, à parte das oportunidades (3)**', 'Riscos (3)')
        c = self.codigos(_conferir(self.pac, texto))
        self.assertIn('CONCLUSAO-GRUPO-AUSENTE', c)
        self.assertIn('CONCLUSAO-SEM-RISCOS', c)

    def test_revisao_interna_do_pf_nao_e_o_modelo_do_parceiro(self):
        texto = '\n'.join(CABECALHO + ['**1. Resumo**', '', f'- **{T_ENERGIA} — estimativa de R$ 109.948,01.** '
                                       'Em monitoramento, prazo não demonstrado.']) + '\n'
        self.assertEqual(_conferir(self.pac, texto), [])

    def test_total_oficial_nao_e_subtotal_de_estimativas(self):
        # o líquido dos riscos (R1 + R27) é a totalização do motor, exigida no e-mail: não é soma proibida
        f = _conferir(self.pac, _email_novo(self.pac))
        self.assertFalse(any(x.startswith('SUBTOTAL-CONJUNTO') for x in f), f)


class TestTabelaDeEstimadas(unittest.TestCase):
    def test_via_e_prazo_saem_da_carteira(self):
        reg, cart = _caso()
        txt = EE.gerar(_pacote(reg, cart))
        linha = next(l for l in txt.split('\n') if l.startswith(f'| {T_ENERGIA} |'))
        self.assertIn('pedido de ressarcimento ou compensar por PER/DCOMP', linha)
        self.assertIn('até 31/01/2027', linha)
        self.assertNotIn('a verificar', txt)
        self.assertNotIn('prazo não demonstrado', txt)
        linha = next(l for l in txt.split('\n') if l.startswith(f'| {T_ALEM} |'))
        self.assertIn('uso demonstrado', linha)
        self.assertIn('uso em cerca de 42,8 mês(es)', linha)


if __name__ == '__main__':
    unittest.main()
