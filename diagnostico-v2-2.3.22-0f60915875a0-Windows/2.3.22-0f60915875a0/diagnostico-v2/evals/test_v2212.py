"""2.2.12: o que a empresa nova (460) mostrou no fechamento ou deixou passar.

- D22: a transição de alíquota informada só nos parametros_uf (PR em 13/03/2023 e 18/03/2024) faz o extrair ler a base
  diária desses meses (a mesma tabela do confronto).
- D21: "débito compensado" exige a DCOMP já no aceite; a DCOMP provada segue até a parcela do painel.
- D20: hipótese nova do 80 vira frente (tickets.py frente-nova) ou descarte; "a abrir pelo coordenador" reprova.
- D19: a contagem do aceite vai para o cache do motor (o fechamento não reconta).
- D18: consulta declarada sem leitura nem motivo reprova no produtor, pela função do motor.
"""
import inspect
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402
from test_contratos_229 import Base  # noqa: E402

PR = [{'uf': 'PR', 'inicio': '202001', 'fim': '202303', 'aliquota': '0.18', 'fonte': 'Lei 11.580/1996'},
      {'uf': 'PR', 'inicio': '202303', 'inicio_data': '2023-03-13', 'fim': '202403', 'aliquota': '0.19',
       'fonte': 'Lei 21.308/2022'},
      {'uf': 'PR', 'inicio': '202403', 'inicio_data': '2024-03-18', 'aliquota': '0.195', 'fonte': 'Lei 21.850/2023'}]


class TestD22Transicao(unittest.TestCase):
    def test_transicao_dos_parametros_entra_na_leitura_diaria(self):
        import st_periodos as S
        meses = set(S.meses_transicao(S.carregar_tabela(PR)))
        self.assertTrue({'202303', '202403'} <= meses)

    def test_extrair_recebe_a_tabela_do_confronto(self):
        import f100_documental
        import conferir_trilhas
        self.assertIn('tabela=None', inspect.signature(f100_documental.extrair).__str__())
        self.assertIn("extrair(raiz,suporte,carregar_tabela(", inspect.getsource(conferir_trilhas.incorporar_documentos))


class TestD21Dcomp(Base):
    @staticmethod
    def julg(dcomp=None, origem='debito_compensado'):
        pas = {'origem': origem, 'pagamento_menor': 10.0, 'fonte': 'f'}
        if dcomp is not None:
            pas['dcomp'] = dcomp
        return {'carteira': {'O1': {'perspectiva': {'passado': pas}}}}

    def test_debito_compensado_sem_dcomp_reprova(self):
        self.assertIn('exige perspectiva.passado.dcomp', '\n'.join(T._checar_dcomp(self.julg())))

    def test_com_a_dcomp_completa_passa(self):
        dc = {'numero': '1', 'credito_origem': 'PIS', 'debito': 'COFINS 2022-01', 'estado': 'homologada',
              'procedimento': 'nenhum'}
        self.assertEqual(T._checar_dcomp(self.julg(dc)), [])
        self.assertEqual(T._checar_dcomp(self.julg(origem='a_verificar')), [])

    def test_a_dcomp_segue_ate_a_parcela(self):
        import carteira_automatica
        import monetizacao
        self.assertIn("get('dcomp_passado')", inspect.getsource(carteira_automatica.montar))
        self.assertIn("'dcomp_passado'", inspect.getsource(monetizacao))


class TestD20Hipoteses(Base):
    def test_pendente_a_abrir_pelo_coordenador_reprova(self):
        r = '## Hipóteses novas\n- **H20 · ICMS-ST pelo preço efetivo.** Destino: pendente — ticket a abrir pelo coordenador\n'
        self.assertIn('H20 sem frente nem descarte', '\n'.join(T._checar_hipoteses_80(self.tr, r)))

    def test_descarte_ou_frente_passam(self):
        r = '## Hipóteses novas\n- **H21** · Destino: descartada (sem operação)\n'
        self.assertEqual(T._checar_hipoteses_80(self.tr, r), [])
        arq = T.frente_nova(self.cli, 'ICMS-ST pelo preço efetivo', 'icms_st', 'hipóteses H20; consultas 038')
        self.assertTrue(arq.name.startswith('10-icms_st'))
        t = T.ler_ticket(arq)
        self.assertEqual((t.status, t.bloqueadores, t.escopo['hipoteses']), ('ready-for-agent', ['07'], ['H20']))
        r = '## Hipóteses novas\n- **H20** · Destino: frente 10\n'
        self.assertEqual(T._checar_hipoteses_80(self.tr, r), [])


class TestD19Cache(Base):
    def test_contagem_do_aceite_fica_no_cache_do_motor(self):
        arq = self.tr.base / 'cache_universo.json'
        self.assertFalse(arq.is_file())
        self.assertEqual(T._checar_fontes_checklist(self.tr, {'TEMA69_ITEM': self.ponto()}), [])
        self.assertTrue(json.loads(arq.read_text(encoding='utf-8')).get('contagem'))


class TestD18ConsultaLida(Base):
    def test_declarada_sem_leitura_nem_motivo_reprova(self):
        j = {'consultas': {'016': {'arquivo': '2. Diagnóstico/016 - *.xlsx'}}}
        self.assertIn('016: consulta declarada sem leitura', '\n'.join(
            T._checar_consultas_lidas(self.tr, self.tr.ticket('12'), j, '')))
        j['consultas_nao_analisadas'] = {'016': 'risco medido pelo papel AP_t11'}
        self.assertEqual(T._checar_consultas_lidas(self.tr, self.tr.ticket('12'), j, ''), [])

    def test_lida_por_outro_recorte_passa(self):
        self.gravar('15', rec="def levantar_t15(ctx):\n    df = ctx.consulta('016')\n")
        j = {'consultas': {'016': {'arquivo': 'x'}}}
        self.assertEqual(T._checar_consultas_lidas(self.tr, self.tr.ticket('12'), j, ''), [])


if __name__ == '__main__':
    unittest.main()
