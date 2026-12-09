"""2.2.9: contratos verificados no produtor com as mesmas regras do fechamento (revisão transversal depois da 440).

- D11: a evidência de cada ponto passa por recibos_checklist.da_conclusao (fonte existente, localizador para todo tipo
  de arquivo, regra de evidência, universo contável).
- D12: um responsável por ponto do checklist; ponto de outra frente é recusado no aceite; transferência formal; a junção
  cita os dois produtores e devolve ao responsável pela inconsistência, não ao dono legítimo.
- Antecipações: conflito de julgamento pela própria função da junção; consulta fechada por uma saída e usada em achado
  de outra; trilha para ponto sem conclusão ou aba inexistente.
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
import supervisor as S  # noqa: E402

MODELO = """# {nn}: Frente {nn}

**O que entrega:** destino de cada item do escopo.
**Blocked by:** 07
**Status:** claimed
**Tipo:** investigação
**Frente:** f{nn}
**Escopo:** {escopo}

- [ ] aceite
"""
FONTE_OK = [{'arquivo': '_base/sped/efd_contrib/C170.parquet', 'localizador': 'C170'}]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'EMPRESA - 999'
        (self.cli / '2. Diagnóstico').mkdir(parents=True)
        T.iniciar(self.cli)
        self.tr = T.Tracker(self.cli)
        sped = self.tr.base / 'sped' / 'efd_contrib'
        sped.mkdir(parents=True)
        import pandas as pd
        pd.DataFrame({'CST': ['01', '06'], 'VL': [1.0, 2.0]}).to_parquet(sped / 'C170.parquet')
        self.ticket('12', 'consultas 019; pontos ST_C170')
        self.ticket('15', 'consultas 005; pontos TEMA69_ITEM')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ticket(self, nn, escopo):
        (self.tr.issues / f'{nn}-f.md').write_text(MODELO.format(nn=nn, escopo=escopo), encoding='utf-8')

    def gravar(self, nn, pontos=None, trilhas=None, transferencias=None, julg=None, rec=''):
        s = self.tr.saida(nn)
        s.mkdir(parents=True, exist_ok=True)
        ck = {'pontos': pontos or {}}
        if trilhas:
            ck['trilhas'] = trilhas
        if transferencias:
            ck['transferencias'] = transferencias
        (s / 'checklist.json').write_text(json.dumps(ck, ensure_ascii=False), encoding='utf-8')
        (s / 'julgamento.json').write_text(json.dumps(julg or {}, ensure_ascii=False), encoding='utf-8')
        if rec:
            (s / 'recortes.py').write_text(rec, encoding='utf-8')

    @staticmethod
    def ponto(resultado='r', fontes=None):
        return {'estado': 'sem_achado', 'resultado': resultado, 'fontes': FONTE_OK if fontes is None else fontes}

    def dono(self, nn):
        s = self.tr.saida(nn)
        return T._checar_dono_checklist(self.tr, self.tr.ticket(nn), json.loads((s / 'checklist.json').read_text('utf-8')))


class TestD11Evidencia(Base):
    def test_parquet_sem_localizador_e_recusado_como_no_fechamento(self):
        f = T._checar_fontes_checklist(self.tr, {'TEMA69_ITEM': self.ponto(fontes=[
            {'arquivo': '_base/sped/efd_contrib/C170.parquet'}])})
        self.assertTrue(f and 'fonte inexistente ou sem localizador' in f[0], f)

    def test_fonte_inventada_e_recusada(self):
        f = T._checar_fontes_checklist(self.tr, {'X': self.ponto(fontes=[
            {'arquivo': '_base/consultas/096__2_ajustes.parquet', 'localizador': 'Base'}])})
        self.assertTrue(f and 'fonte inexistente' in f[0], f)

    def test_evidencia_valida_passa(self):
        self.assertEqual(T._checar_fontes_checklist(self.tr, {'TEMA69_ITEM': self.ponto()}), [])

    def test_a_regra_e_a_do_motor_e_nao_uma_copia(self):
        import inspect
        fonte = inspect.getsource(T._checar_fontes_checklist)
        self.assertIn('rc.da_conclusao', fonte)
        self.assertNotIn('def proibida', fonte)


class TestD12Responsavel(Base):
    def test_cenario_440_ponto_de_outra_frente_reprova_quem_gravou(self):
        self.gravar('15', {'TEMA69_ITEM': self.ponto('dono')})
        self.gravar('12', {'ST_C170': self.ponto(), 'TEMA69_ITEM': self.ponto('intruso')})
        f12 = '\n'.join(self.dono('12'))
        self.assertIn('TEMA69_ITEM gravado no checklist, mas o responsável é o ticket 15', f12)
        self.assertEqual(self.dono('15'), [], 'o dono legítimo não responde pelo registro alheio')

    def test_juncao_cita_os_dois_e_devolve_ao_responsavel_pela_inconsistencia(self):
        self.gravar('15', {'TEMA69_ITEM': self.ponto('dono')})
        self.gravar('12', {'TEMA69_ITEM': self.ponto('intruso')})
        with self.assertRaises(T.ErroTicket) as cm:
            T.juntar(self.cli)
        linhas = S._linhas_erro(cm.exception)
        self.assertIn('entre as saídas 12 e 15', linhas[0])
        por, sem = S.rotear(self.tr, linhas)
        self.assertEqual(sorted(por), ['12'])
        self.assertEqual(sem, [])

    def test_juncao_acusa_todos_os_conflitos_de_uma_vez(self):
        self.ticket('16', 'consultas 006; pontos P2')
        self.gravar('15', {'TEMA69_ITEM': self.ponto('a')})
        self.gravar('16', {'P2': self.ponto('b')})
        self.gravar('12', {'TEMA69_ITEM': self.ponto('c'), 'P2': self.ponto('d')})
        with self.assertRaises(T.ErroTicket) as cm:
            T.juntar(self.cli)
        self.assertEqual(len(S._linhas_erro(cm.exception)), 2)

    def test_transferencia_formal_quando_o_dono_nao_concluiu(self):
        self.gravar('15', {})
        self.gravar('12', {'TEMA69_ITEM': self.ponto()},
                    transferencias={'TEMA69_ITEM': {'de': '15', 'motivo': 'a 019 é desta frente e decide o ponto'}})
        self.assertEqual(self.dono('12'), [])
        self.assertEqual(T._dono_checklist(self.tr)['TEMA69_ITEM'], '12')
        # o dono original não fica cobrado pelo ponto transferido
        falhas = T._checar_escopo(self.tr, self.tr.ticket('15'))
        self.assertFalse(any('TEMA69_ITEM sem conclusão' in x for x in falhas), falhas)

    def test_transferencia_invalida_se_o_dono_ja_concluiu(self):
        self.gravar('15', {'TEMA69_ITEM': self.ponto('dono')})
        self.gravar('12', {'TEMA69_ITEM': self.ponto()},
                    transferencias={'TEMA69_ITEM': {'de': '15', 'motivo': 'x'}})
        f = '\n'.join(self.dono('12'))
        self.assertIn('transferência de TEMA69_ITEM inválida', f)

    def test_hipotese_nova_continua_livre(self):
        # ponto que nenhum escopo tem (frente nova da investigação aberta) não é bloqueado pelo responsável
        self.gravar('12', {'FRENTE_NOVA': self.ponto()}, julg={'frentes': [{'chave': 'NOVA', 'titulo': 'x'}]})
        self.assertEqual(self.dono('12'), [])


class TestAntecipacoes(Base):
    def test_conflito_de_carteira_pela_funcao_da_juncao(self):
        self.gravar('15', julg={'carteira': {'O1': {'familia': 'A', 'valor': 1}}})
        self.gravar('12', julg={'carteira': {'O1': {'familia': 'B', 'valor': 2}}})
        f = T._checar_juncao_previa(self.tr, self.tr.ticket('12'),
                                    json.loads((self.tr.saida('12') / 'julgamento.json').read_text('utf-8')), '')
        self.assertTrue(f and 'conflito em carteira.O1' in f[0] and 'a junção recusaria' in f[0], f)

    def test_consulta_fechada_por_um_e_usada_em_achado_de_outro(self):
        rec = "def levantar(ctx):\n    ctx.registrar(id='O9', consulta='005', titulo='t')\n"
        self.gravar('15', julg={'consultas_inventario': {'005': {'estado': 'analisada_sem_apontamentos'}}})
        self.gravar('12', rec=rec)
        f = T._checar_juncao_previa(self.tr, self.tr.ticket('12'), {}, rec)
        self.assertTrue(any('consulta 005 declarada' in x for x in f), f)

    def test_trilha_para_ponto_sem_conclusao_e_aba_inexistente(self):
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.title = 'Base'
        wb.save(self.tr.d / '019 - X - Exclusão ICMS.xlsx')
        self.gravar('12', {'ST_C170': self.ponto()}, trilhas={'019 - X - Exclusão ICMS.xlsx|Itens': 'CAD_FILIAIS'})
        ck = json.loads((self.tr.saida('12') / 'checklist.json').read_text('utf-8'))
        f = '\n'.join(T._checar_trilhas(self.tr, self.tr.ticket('12'), ck))
        self.assertIn('nenhuma saída concluiu', f)
        self.assertIn('a aba "Itens" não existe', f)

    def test_trilha_de_arquivo_fora_da_pasta_de_consultas_nao_e_cobrada(self):
        # 451: AP_t19_saldo_credor.xlsx|Base — o motor ignora; o aceite não é mais rígido que o fechamento
        self.gravar('12', {'ST_C170': self.ponto()}, trilhas={'AP_t19.xlsx|Base': 'ST_C170'})
        ck = json.loads((self.tr.saida('12') / 'checklist.json').read_text('utf-8'))
        self.assertEqual(T._checar_trilhas(self.tr, self.tr.ticket('12'), ck), [])


if __name__ == '__main__':
    unittest.main()
