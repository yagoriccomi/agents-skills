"""2.2.7: aprendizados da auditoria de assertividade da 444 incorporados na origem (rotinas, aceite, despacho).

- Rotinas com dados reais (cópia isolada da 444, se existir): combustível (teto, sinais, reconciliação de litros),
  CIAP com prazo, saldo credor de ICMS, serviços tomados (pedágio separado como controverso).
- Aceite: cobra sustentação (premissas com fonte, causa investigada do sinal, teto/estimado/comprovado distintos, prazo
  que vira item, tese controvertida com fato) e não reprova valor por ser alto.
- D9 (o 93 edita o plano.md) e vínculo dos entregáveis ao identificador exato do pacote final.
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402

COPIA_444 = (Path(__file__).resolve().parent / '_acervos' / '444')
FRENTE = """# 13: ICMS e combustível

**O que entrega:** destino de cada item do escopo.
**Blocked by:** 07
**Status:** claimed
**Tipo:** investigação
**Frente:** icms
**Escopo:** indícios COMB-TETO-AD-REM, COMB-COERENCIA, IM-CIAP-PRAZO; famílias TESE_PROPRIA_BASE

## Critérios de aceite
- [ ] aceite
"""
PID = '20261126T150439Z-8cedc723763b'


@unittest.skipUnless(COPIA_444.is_dir(), 'cópia isolada da 444 ausente')
class TestRotinasDados444(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import rodar_rotinas
        cls.erros = rodar_rotinas.rodar(str(COPIA_444), so=None, imprimir=lambda *_: None)
        p = COPIA_444 / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'papeis'
        cls.p = {n: json.loads((p / f'{n}.json').read_text(encoding='utf-8'))
                 for n in ('combustivel', 'imobilizado', 'saldo_credor_icms', 'servicos_tomados')}

    def ind(self, rotina, iid):
        return next((i for i in self.p[rotina]['indicios'] if i['id'].startswith(iid)), None)

    def test_combustivel_teto_sinais_e_reconciliacao(self):
        x = self.p['combustivel']['indicadores']
        self.assertAlmostEqual(x['litros_monofasico'], 475916.50, delta=1)        # EFD, sem ARLA, com 09/2026
        self.assertGreater(x['combustivel_sobre_receita'], 1.0)                    # 143%: sinal, não limite
        self.assertAlmostEqual(x['debito_icms_prestacoes'], 104874.11, delta=0.01)
        self.assertIn('1556', x['litros_por_cfop_janela'])                         # uso e consumo declarado
        self.assertIsNotNone(self.ind('combustivel', 'COMB-TETO-AD-REM'))
        co = self.ind('combustivel', 'COMB-COERENCIA')
        self.assertIsNone(co['valor_referencia'])                                  # sinal sem valor: não reduz nada
        self.assertIn('Investigar a causa', co['contraprova'])

    def test_ciap_com_prazo(self):
        i = self.ind('imobilizado', 'IM-CIAP-PRAZO')
        self.assertEqual(i['data_limite'], '2027-01-04')
        self.assertIn('29741', i['memoria'])

    def test_saldo_credor_icms(self):
        self.assertAlmostEqual(self.ind('saldo_credor_icms', 'ICMS-SALDO-CREDOR')['valor_referencia'], 19123.25, delta=0.01)

    def test_servicos_com_pedagio_controverso(self):
        x = self.p['servicos_tomados']['indicadores']
        self.assertAlmostEqual(x['base_controversa'], 129103.86, delta=0.01)
        self.assertIsNotNone(self.ind('servicos_tomados', 'SERV-SEM-CREDITO'))
        self.assertIsNotNone(self.ind('servicos_tomados', 'SERV-CONTROVERSO'))


class TestAceiteSustentacao(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'EMPRESA - 999'
        (self.cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(self.cli)
        self.tr = T.Tracker(self.cli)
        (self.tr.issues / '13-icms.md').write_text(FRENTE, encoding='utf-8')
        pap = self.tr.base / 'papeis'
        pap.mkdir(parents=True, exist_ok=True)
        (pap / 'combustivel.json').write_text(json.dumps({'indicios': [
            {'id': 'COMB-TETO-AD-REM', 'valor_referencia': 498944.71}, {'id': 'COMB-COERENCIA', 'valor_referencia': None}]}),
            encoding='utf-8')
        (pap / 'imobilizado.json').write_text(json.dumps({'indicios': [
            {'id': 'IM-CIAP-PRAZO', 'valor_referencia': 620000.0, 'data_limite': '2027-01-04'}]}), encoding='utf-8')
        self.t = self.tr.ticket('13')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def item(valor, **extra):
        return dict({'familia': 'CRED_ICMS', 'natureza': 'pacificado', 'fundamento': 'LC 87/1996, art. 20',
                     'composicao': [{'parcela': 'diesel', 'valor': valor, 'situacao': 'credito_nao_tomado',
                                     'prova': 'estimativa'}]}, **extra)

    def falhas(self, julg, rec=''):
        return T._checar_sustentacao(self.tr, self.t, julg, rec)

    def test_valor_alto_com_sustentacao_passa(self):
        # valor alto não reprova por ser alto: com premissas, causa investigada e camadas, passa
        julg = {'carteira': {'O13_DIESEL': self.item(480000.0, premissas=[
            {'premissa': 'todo diesel consumido em prestação tributada pelo RS', 'fonte': 'controle de abastecimento × MDF-e',
             'tipo': 'dado_da_empresa'}],
            coerencia={'sinal': 'combustível 143% da receita', 'causa_investigada': 'receita omitida provada no razão',
                       'fontes': ['ECD 4105', 'D190'], 'conclusao': 'consumo provado; risco de receita registrado'},
            valores={'teto_teorico': 498944.71, 'estimado': 480000.0, 'comprovado': 480000.0},
            nota='cita COMB-TETO-AD-REM e COMB-COERENCIA')},
            'indicios_descartados': {'IM-CIAP-PRAZO': {'motivo': 'x', 'contraprova': 'y'}}}
        self.assertEqual(self.falhas(julg), [])

    def test_premissa_sem_fonte_e_sinal_sem_causa_reprovam(self):
        julg = {'carteira': {'O13_DIESEL': self.item(339858.20, nota='COMB-TETO-AD-REM COMB-COERENCIA')}}
        f = '\n'.join(self.falhas(julg))
        self.assertIn('coerencia', f)
        self.assertIn('valores', f)
        self.assertIn('premissas', f)

    def test_parametro_setorial_exige_fundamento_e_motivo(self):
        julg = {'carteira': {'O13_DIESEL': self.item(90764.20, premissas=[
            {'premissa': 'combustível 35% da receita', 'fonte': 'média do setor', 'tipo': 'parametro_setorial'}])}}
        self.assertIn('parâmetro setorial', '\n'.join(self.falhas(julg)))

    def test_prazo_correndo_nao_fica_so_como_pendencia(self):
        julg = {'indicios_pendentes': {'IM-CIAP-PRAZO': {'documento': 'NF 29741', 'destrava': 'x', 'fontes_lidas': 'y',
                                                         'trabalho_local_esgotado': True}}}
        self.assertIn('prazo correndo', '\n'.join(self.falhas(julg)))
        julg['carteira'] = {'O13_CIAP': {'familia': 'CRED_ICMS', 'prescricao': {'data_limite': '2027-01-04'},
                                         'nota': 'IM-CIAP-PRAZO'}}
        self.assertNotIn('prazo correndo', '\n'.join(self.falhas(julg)))

    def test_tese_controvertida_com_fato_nao_fica_sem_achado(self):
        fam = {'estado': 'sem_achado', 'verificacao': {'criterio': 'c', 'resultado': 'r', 'referencia': 'f'}}
        self.assertIn('TESE_PROPRIA_BASE', '\n'.join(T._checar_teses_sem_fato(self.t, {'familias': {'TESE_PROPRIA_BASE': fam}})))
        fam['verificacao']['sem_fato'] = True
        self.assertEqual(T._checar_teses_sem_fato(self.t, {'familias': {'TESE_PROPRIA_BASE': fam}}), [])


class TestPacoteEDespacho(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'EMPRESA - 999'
        (self.cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(self.cli)
        self.tr = T.Tracker(self.cli)
        self.tr.base.mkdir(parents=True, exist_ok=True)
        (self.tr.base / 'fechamento.json').write_text(json.dumps(
            {'pacote': f'C:/x/Execucoes PF/diagnosticos/{PID}'}), encoding='utf-8')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_entregavel_cita_o_pacote_final(self):
        p = self.tr.raiz / 'pedido-documentos.md'
        p.write_text('Pedido sobre a versão de 26/11/2026', encoding='utf-8')
        self.assertTrue(T._checar_pacote_citado(self.tr, [p], 'pedido'))       # só a data não basta
        p.write_text(f'Pedido sobre o pacote {PID}', encoding='utf-8')
        self.assertEqual(T._checar_pacote_citado(self.tr, [p], 'pedido'), [])

    def test_d9_despacho_do_93_libera_o_plano(self):
        desp = (AQUI.parent / 'references' / 'despacho.md').read_text(encoding='utf-8')
        self.assertIn('o 93 o edita quando o RV aponta o plano', desp)

    def test_assertividade_do_92_vai_a_fonte_cruzada(self):
        desp = (AQUI.parent / 'references' / 'despacho.md').read_text(encoding='utf-8')
        sec = desp.split('## Revisão independente (92): eixo Assertividade')[1].split('\n## ')[0]
        for termo in ('não repete o que a frente fez', 'Coerência operacional', 'CIAP', 'E110', 'A100', 'pendente no STF',
                      'fonte que você usou e que a frente não usou'):
            self.assertIn(termo, sec)


if __name__ == '__main__':
    unittest.main()
