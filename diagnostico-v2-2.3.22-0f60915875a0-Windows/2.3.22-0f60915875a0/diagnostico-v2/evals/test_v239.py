"""2.3.9: os quatro defeitos do 98 da caso de referência (Sumário com tabela vazia, achados sumindo dos entregáveis, rótulo
interno no Item, agenda de prazos de rodada anterior)."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI.parent.parent / 'email-diagnostico-tributario-fiscal' / 'scripts'))
import conferir_entrega as CE  # noqa: E402
import tickets as T  # noqa: E402
import validar_especificacao as VE  # noqa: E402


def _achado(i, tipo, titulo, valor, classe='estimada', status='pendente', **ap):
    return {'id': i, 'tipo': tipo, 'status': status, 'valor': valor,
            'apresentacao': dict({'titulo': titulo, 'classe': classe, 'periodo': '2022-01 a 2026-07', 'grau': 'Médio',
                                  'premissa': 'Premissa.', 'pendencia': 'Documento X.', 'documentos': []}, **ap)}


def _registro_112():
    """Recorte real da 112: R24 contido no R1 (exclusivo), dois previdenciários em períodos distintos, uma oportunidade
    com rótulo interno, uma impedida e a totalização do motor."""
    ach = [
        _achado('R1_F100_EXTEMP_4T24', 'Risco', 'Crédito extemporâneo de 2022–2024 agrupado no F100 de 12/2024', 4711821.33),
        _achado('R24_F100', 'Risco', 'F100 de 2024 sem custo correspondente na ECD', 2734774.40,
                sobreposicao=[{'id': 'R1_F100_EXTEMP_4T24', 'tipo': 'integral'}]),
        _achado('R25_PREV_2022_2024', 'Risco', 'CP patronal sobre a folha 2022–2024', 11040330.49,
                sobreposicao=[{'id': 'R25_PREV_COMERC_FOLHA', 'tipo': 'periodos_distintos'}]),
        _achado('O1_CRED101_022024', 'Oportunidade', 'Crédito 101 de 02/2024 abandonado no controle de saldos', 3311.50,
                catalogo='saldo_credor_quebra'),
        _achado('O14A', 'Oportunidade', 'Crédito sobre adubos (insumo a alíquota zero)', 2569371.04,
                impedimento={'questao_decidida': 'vedação do art. 3º, §2º, II', 'precedente_ou_norma': 'Lei 10.833/2003'}),
    ]
    tz = {'Oportunidade': {'confirmado': {'quantidade': 0, 'bruto': 0.0, 'ajustes': [], 'liquido': 0.0},
                           'estimado': {'quantidade': 1, 'bruto': 3311.50, 'ajustes': [], 'liquido': 3311.50}},
          'Risco': {'confirmado': {'quantidade': 0, 'bruto': 0.0, 'ajustes': [], 'liquido': 0.0},
                    'estimado': {'quantidade': 3, 'bruto': 18486926.22,
                                 'ajustes': [{'entre': ['R1_F100_EXTEMP_4T24', 'R24_F100'], 'tipo': 'exclusivo',
                                              'valor': 2734774.40, 'mantido': 'R1_F100_EXTEMP_4T24'}],
                                 'liquido': 15752151.82}}}
    return {'achados': ach, 'totalizacao': tz, 'data_analise': '2026-11-27',
            'totais_por_status': {'Oportunidade': {'aprovado': {'valor': 0.0, 'quantidade': 0}}},
            'carteira': {'itens': []}}


class TestRotuloInterno(unittest.TestCase):
    def test_chave_interna_nao_vai_ao_cliente(self):
        import montagem_spec as MS
        for t in ('saldo_credor_quebra', 'credito_despesa_venda', 'PREV_REGIME', '017_INS', 'R1_F100_EXTEMP_4T24'):
            self.assertEqual(MS.rotulo_ao_cliente(t), '', t)
        for t in ('PC-067 — Crédito de energia', 'Saldo credor abandonado', 'Energia', 'ICMS'):
            self.assertEqual(MS.rotulo_ao_cliente(t), t, t)

    def test_quadro_de_pendentes_sem_id_nem_codigo(self):
        import montagem_spec as MS
        reg = _registro_112()
        for a in reg['achados']:
            a['base'] = 'bases/x.xlsx'
        reg['achados'][1]['apresentacao']['catalogo'] = 'credito_extemporaneo_f100'
        linhas = {l['id']: l for l in MS.pendentes_validacao(reg)}
        r24 = linhas['R24_F100']
        self.assertIn('Crédito extemporâneo de 2022–2024', r24['sobreposicao'])   # título do R1, não o id
        self.assertNotIn('R1_F100_EXTEMP_4T24', r24['sobreposicao'])
        self.assertEqual(r24['referencia'], '')                                   # código interno não vai
        for l in linhas.values():
            self.assertEqual(CE.linguagem_cliente(' '.join(str(l.get(k) or '') for k in ('sobreposicao', 'referencia')),
                                                  [a['id'] for a in reg['achados']]), [])


class TestReconciliacaoEmail(unittest.TestCase):
    def test_achado_ausente_e_liquido_ausente_reprovam(self):
        reg = _registro_112()
        corpo = 'Crédito 101 de 02/2024 abandonado no controle de saldos. Total R$ 3.311,50.'
        f = CE.reconciliar_email(reg, corpo)
        self.assertTrue(any(x.startswith('EMAIL-OMITE') and 'CP patronal' in x for x in f), f)
        self.assertTrue(any('EMAIL-OMITE' in x and 'adubos' in x for x in f), f)          # impedida também aparece
        self.assertTrue(any(x.startswith('EMAIL-TOTAL') and '15.752.151,82' in x for x in f), f)

    def test_email_completo_passa(self):
        reg = _registro_112()
        corpo = ' '.join(a['apresentacao']['titulo'] for a in reg['achados']) + ' R$ 3.311,50 R$\xa015.752.151,82'
        self.assertEqual(CE.reconciliar_email(reg, corpo), [])


class TestBlocosEmail(unittest.TestCase):
    def _pacote(self):
        reg = _registro_112()
        pac = Path(tempfile.mkdtemp()) / '20261127T160639Z-cd5d8e997482'
        pac.mkdir()
        (pac / 'diagnostico.json').write_text(json.dumps({'estado': 'concluído'}), encoding='utf-8')
        (pac / 'achados.json').write_text(json.dumps(reg, ensure_ascii=False), encoding='utf-8')
        cart = {'data_analise': '2026-11-27', 'itens': [
            {'id': 'O1_CRED101_022024', 'valor': 3311.50, 'como': 'retificar a EFD de 02/2024 e transmitir o PER',
             'prescricao': {'primeira_competencia': '2024-02', 'data_limite': '2029-02-28'}},
            {'id': 'O14A', 'valor': 2569371.04, 'como': 'ação judicial antes da data',
             'prescricao': {'primeira_competencia': '2022-01', 'data_limite': '2027-01-31'}}]}
        (pac / 'carteira.json').write_text(json.dumps(cart, ensure_ascii=False), encoding='utf-8')
        return pac, reg

    def test_blocos_trazem_riscos_impedidas_totais_e_prazos_sem_id(self):
        import importlib.util
        arq = AQUI.parent / 'email' / 'scripts' / 'estimadas_email.py'
        spec = importlib.util.spec_from_file_location('estimadas_email_v239', arq)
        EE = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(EE)
        pac, reg = self._pacote()
        txt = EE.gerar(pac)
        for a in reg['achados']:                                  # todo achado, pelo título
            self.assertIn(a['apresentacao']['titulo'], txt)
        self.assertIn('líquido R$ 15.752.151,82', txt)
        self.assertIn('ajuste de sobreposição −R$ 2.734.774,40', txt)
        self.assertIn('**31/01/2027**', txt)                      # vence em 65 dias: entra
        self.assertNotIn('28/02/2029', txt)                       # fora dos 90 dias: não entra
        for i in ('R24_F100', 'R1_F100_EXTEMP_4T24', 'O1_CRED101_022024'):
            self.assertNotIn(i, txt)                              # nada de id interno
        self.assertEqual(CE.reconciliar_email(reg, txt), [])      # o que o gerador produz passa na conferência
        tab_op = txt.split('| Oportunidade |')[1].split('\n\n')[0] if '| Oportunidade |' in txt else ''
        self.assertNotIn('CP patronal', tab_op)                   # risco nunca na tabela de oportunidades


class TestPrazosSemObjeto(unittest.TestCase):
    REC = {'data_analise': '2026-11-27', 'prazos': [
        {'id': 'O13E', 'data_limite': '2027-01-31', 'data': '31/01/2027', 'valor': 109948.01, 'competencia': '2022-01',
         'medida': 'retificar a EFD'},
        {'id': 'O23L', 'data_limite': '2027-02-28', 'data': '28/02/2027', 'valor': 129085.95, 'competencia': '2022-02',
         'medida': 'retificar a EFD'}]}

    def test_agenda_velha_da_112_reprova(self):
        txt = ('## Prazos em até 90 dias\n'
               '- 24/12/2026 a 31/01/2027 — IRPJ/CSLL 11/2021, 12/2021 e 4T21: PER/DCOMP ou retificação.\n'
               '- IRPJ/CSLL 11/2021, 12/2021 e 4T21: transmitir PER/DCOMP.\n')
        f = T.checar_prazos_entrega(txt, self.REC, com_ids=False)
        self.assertTrue(any('24/12/2026' in x for x in f), f)
        self.assertTrue(any('competência 11/2021' in x for x in f), f)
        self.assertTrue(any('competência 12/2021' in x for x in f), f)
        self.assertTrue(any('trimestre 4T21' in x for x in f), f)

    def test_agenda_da_carteira_passa(self):
        txt = ('## Prazos em até 90 dias\n'
               '- **31/01/2027** — Crédito de energia (competência 01/2022): retificar a EFD.\n'
               '- **31/01/2027** — ICMS na base da energia antes de 05/2023: pedido acessório.\n'   # período do título
               '- **28/02/2027** — Locação (competência 02/2022): retificar a EFD.\n')
        self.assertEqual(T.checar_prazos_entrega(txt, self.REC, com_ids=False), [])


class TestMontadorSemLinhas(unittest.TestCase):
    def test_montador_sk_nao_apaga_a_ultima_linha(self):
        ps = (AQUI.parent / 'scripts' / 'montar.ps1').read_text(encoding='utf-8')
        bloco = ps.split('if($linhas.Count -lt 1){', 1)[1].split('continue', 1)[0]
        self.assertNotRegex(bloco, r'ListRows\.Count\s+-gt\s+0\)')          # o defeito da 112
        self.assertIn('ListRows.Count -gt 1', bloco)                          # fica uma linha neutra
        self.assertIn('Sem itens desta categoria', bloco)


if __name__ == '__main__':
    unittest.main()
