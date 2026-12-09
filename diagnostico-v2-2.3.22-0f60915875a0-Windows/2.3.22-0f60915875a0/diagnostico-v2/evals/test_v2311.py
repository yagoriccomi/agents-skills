"""2.3.11: metodologia da auditoria independente da CLIENTE_910 119 (fontes primárias).

Prejuízo fiscal e base negativa: a rotina dava R$ 292.045 como compensação a maior pelo saldo refeito pela Parte A, mas a
ECF 2024 estornou a Parte B inteira (M410, 1T/2024). Sustentado pela Parte B declarada: só o 4T/2023 (R$ 45.641,78 na
auditoria); o resto é condicional ao restabelecimento."""
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))

BASE = (Path(__file__).resolve().parent / '_acervos' / '119' / '2. Diagnóstico') / '_Análise das consultas' / '_base'


@unittest.skipUnless((BASE / 'papeis').is_dir(), 'cópia da _base da CLIENTE_910 ausente')
class TestPrejuizoMix(unittest.TestCase):
    def test_sustentado_pela_parte_b_declarada(self):
        from rotinas import prejuizo_fiscal as P
        P.executar(str(BASE))
        p = json.loads((BASE / 'papeis' / 'prejuizo_fiscal.json').read_text(encoding='utf-8'))
        v = {i['id']: i['valor_referencia'] for i in p['indicios']}
        self.assertAlmostEqual(v['PF-COMPENSACAO-ABAIXO-I'] + v['PF-COMPENSACAO-ABAIXO-C'], 45641.78, delta=1.0)
        mem = next(i['memoria'] for i in p['indicios'] if i['id'] == 'PF-COMPENSACAO-ABAIXO-I')
        self.assertIn('Condicional ao restabelecimento da Parte B', mem)


class TestArmadilhas2311(unittest.TestCase):
    def test_aprendizados_da_auditoria_registrados(self):
        txt = (AQUI.parent / 'references' / 'armadilhas.md').read_text(encoding='utf-8')
        for chave in ('Regime de PIS/COFINS do NCM tirado de memória', 'Tese de débito sem a composição do pagamento',
                      'Prejuízo fiscal e base negativa pelo saldo refeito', 'Devolução de compra sem estorno do crédito',
                      'PER/DCOMP do acervo esquecido', 'Critério de desconto aplicado sem testar a nota',
                      'Indício citado não é indício tratado'):
            self.assertEqual(txt.count(chave), 1, chave)


class TestLinguagemEEncerramento(unittest.TestCase):
    """112 na 2.3.10: documentos com "decisão do Diego" passaram no aceite; encerramento disse entregue com o 98 esgotado."""

    def test_documentos_do_quadro_de_pendentes_passam_pela_linguagem(self):
        import conferir_entrega as C
        reg = {'achados': [{'id': 'T14_X', 'status': 'pendente', 'apresentacao': {'documentos': [
            {'documento': 'Nenhum: impedimento normativo', 'conferir': 'inclusao so por decisao do Diego'}]}}]}
        textos = dict(C.textos_ao_cliente({}, reg))
        self.assertIn('T14_X.apresentacao.documentos[0].conferir', textos)
        self.assertTrue(any('bastidor' in p for p in C.linguagem_cliente(textos['T14_X.apresentacao.documentos[0].conferir'])))
        self.assertEqual(C.linguagem_cliente('Retificar a EFD-Contribuições de 11/2021 até 24/12/2026'), [])

    def test_uma_lista_so_de_termos_internos(self):
        import conferir_entrega as C
        import tickets as T
        self.assertIs(T.TEXTO_INTERNO, C.TEXTO_INTERNO)

    def test_encerramento_confere_o_98(self):
        src = (AQUI.parent / 'scripts' / 'encerramento.py').read_text(encoding='utf-8')
        self.assertIn('_checar_texto_interno', src)
        self.assertIn("t98.status != 'done'", src)


class TestManifestoDinamicaEmSubpasta(unittest.TestCase):
    """CLIENTE_910 119: o .dp.json do 035 ficou na raiz e a planilha de origem foi movida pelo BAT para ICMS E IPI; o 91 acusou
    falha de leitura de um arquivo que existe."""

    def test_origem_resolvida_na_subpasta(self):
        import hashlib
        import tempfile
        import linhas_consultas as L
        d = Path(tempfile.mkdtemp()) / '2. Diagnóstico'
        (d / 'ICMS E IPI').mkdir(parents=True)
        base = d / 'ICMS E IPI' / '035 - X - 070 - Saídas.xlsx'
        base.write_bytes(b'conteudo')
        (d / '035 - X - 070 - Saídas - Dinâmicas.xlsx.dp.json').write_text(json.dumps(
            {'origens': [{'nome': base.name, 'sha256': hashlib.sha256(b'conteudo').hexdigest()}]}), encoding='utf-8')
        f = L.fontes(d)
        self.assertIn(base, f)
        self.assertFalse([p for p in f if not p.is_file()])

    def test_origem_inexistente_continua_acusada(self):
        import tempfile
        import linhas_consultas as L
        d = Path(tempfile.mkdtemp()) / '2. Diagnóstico'
        d.mkdir(parents=True)
        (d / '035 - Y - Dinâmicas.xlsx.dp.json').write_text(json.dumps(
            {'origens': [{'nome': '035 - Y.xlsx', 'sha256': '0' * 64}]}), encoding='utf-8')
        self.assertTrue([p for p in L.fontes(d) if not p.is_file()])


class TestPrazosSemFalsoPositivo(unittest.TestCase):
    """449/453: data passada de referência e prazo administrativo de item sem prescrição não são "prazo sem objeto"."""
    REC = {'data_analise': '2026-11-27', 'ids_carteira': ['O19_ICMS_XML', 'O26_FAP'], 'prazos': [
        {'id': 'O19_ICMS_XML', 'data_limite': '2027-01-03', 'data': '03/01/2027', 'valor': 194001.19, 'medida': 'E111'}]}

    def test_data_passada_e_referencia(self):
        import tickets as T
        txt = '## Prazos\n| 03/01/2027 | O19_ICMS_XML (NF de 03/01/2022) | 194.001,19 | E111 |\n'
        self.assertEqual(T.checar_prazos_entrega(txt, self.REC), [])

    def test_item_da_carteira_sem_prescricao(self):
        import tickets as T
        txt = ('## Prazos\n| 30/11/2026 | O26_FAP: contestação do FAP 2027 | transmitir até 30/11/2026 |\n'
               '| 03/01/2027 | O19_ICMS_XML | E111 |\n')
        self.assertEqual(T.checar_prazos_entrega(txt, self.REC), [])

    def test_continua_pegando_prazo_sem_objeto(self):
        import tickets as T
        txt = '## Prazos\n| 30/11/2026 | Retificação das competências 2021-11 e 2021-12 | PER/DCOMP |\n'
        self.assertTrue(T.checar_prazos_entrega(txt, self.REC))


if __name__ == '__main__':
    unittest.main()
