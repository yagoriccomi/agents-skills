"""2.2.10: o que a retomada da 440 pela 2.2.9 ainda mostrou só no fechamento.

- D13: consulta da pasta sem ponto no roteiro (papel 106 da Central) aparece no ticket 03, pela mesma função do motor;
  o 106 tem pontos no roteiro.
- D14: o SPED é localizado pela regra única da base (subpastas de ReceitaBX incluídas) em todo script do motor.
- D15: o selo do roteiro (checklist_fontes.json) confere com as referências; mudar o roteiro sem refazer o selo reprova
  aqui, não na empresa (RECONCILIAR_ROTEIRO).
- D16: plano (06), estratégia (81) e demais produtores passam pelas mesmas checagens de checklist das frentes.
- Trilha só aponta para ponto do roteiro do motor (ROTEIRO_<código> nunca fecha).
"""
import hashlib
import inspect
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
sys.path.insert(0, str(SKILL / 'scripts'))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
import checklist_execucao as ce  # noqa: E402
from test_contratos_229 import Base  # noqa: E402


class TestSeloDoRoteiro(unittest.TestCase):
    def test_selo_confere_com_as_referencias(self):
        ref = SKILL / 'references'
        selo = json.loads((ref / 'checklist_fontes.json').read_text(encoding='utf-8-sig'))
        diferentes = [n for n, h in selo.items()
                      if hashlib.sha256((ref / n).read_text(encoding='utf-8-sig').encode('utf-8')).hexdigest() != h]
        self.assertEqual(diferentes, [], 'referência do roteiro mudou sem refazer o selo: o motor abriria '
                                         'RECONCILIAR_ROTEIRO em toda empresa')

    def test_106_tem_pontos_no_roteiro(self):
        r = ce.roteiro(SKILL / 'references' / 'checklist_pontos.txt')
        self.assertTrue([k for k, (orig, _) in r.items() if '106' in orig])


class TestD13ConsultaSemRoteiro(Base):
    def test_consulta_desconhecida_aparece_no_03(self):
        import openpyxl
        for nome in ('999 - X - Papel novo.xlsx', '106 - X - e-CAC - Cruzamentos.xlsx'):
            wb = openpyxl.Workbook()
            wb.active.append(['a'])
            wb.active.append([1])
            wb.save(self.tr.d / nome)
        self.assertEqual(S.consultas_sem_roteiro(self.tr), ['999'])


class TestD14Sped(unittest.TestCase):
    def test_regra_unica_recursiva(self):
        import tempfile
        import shutil
        import base_dados
        tmp = Path(tempfile.mkdtemp())
        try:
            sub = tmp / '1. Documentos' / 'ReceitaBX' / 'Escrituração Fiscal Digital'
            sub.mkdir(parents=True)
            (sub / 'PISCOFINS_x.txt').write_text('|0000|', encoding='latin1')
            self.assertEqual([p.name for p in base_dados.arquivos_sped(tmp)], ['PISCOFINS_x.txt'])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_scripts_do_motor_usam_a_regra_unica(self):
        import f100_documental
        import f100_razao
        import documentos_operacoes
        for m in (f100_documental, f100_razao, documentos_operacoes):
            fonte = inspect.getsource(m)
            self.assertIn('arquivos_sped', fonte, m.__name__)
            self.assertNotIn("ReceitaBX').glob(", fonte, m.__name__)


class TestD16TodoProdutor(Base):
    def test_plano_com_fonte_sem_localizador_reprova_no_proprio_aceite(self):
        self.gravar('06', {'ISS_BASE': {'estado': 'inaplicavel', 'resultado': 'r', 'fato': 'f', 'fundamento': 'g',
                                        'fontes': [{'arquivo': '_base/sped/efd_contrib/C170.parquet'}]}})
        falhas = '\n'.join(T._checar_produtor_comum(self.tr, self.tr.ticket('06')))
        self.assertIn('fonte inexistente ou sem localizador', falhas)

    def test_aceite_do_plano_chama_as_checagens_comuns(self):
        fonte = inspect.getsource(T.aceite) + inspect.getsource(getattr(T, '_aceite_interno', T.aceite))
        self.assertIn('_checar_produtor_comum', fonte)


class TestTrilhaSoNoRoteiro(Base):
    def test_trilha_para_roteiro_sempre_aberto_reprova(self):
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.title = 'Resumo'
        wb.save(self.tr.d / '106 - X - e-CAC - Cruzamentos.xlsx')
        self.gravar('12', {'ST_C170': self.ponto(), 'ROTEIRO_106': self.ponto()},
                    trilhas={'106 - X - e-CAC - Cruzamentos.xlsx|Resumo': 'ROTEIRO_106'})
        ck = json.loads((self.tr.saida('12') / 'checklist.json').read_text('utf-8'))
        f = '\n'.join(T._checar_trilhas(self.tr, self.tr.ticket('12'), ck))
        self.assertIn('não é ponto do roteiro do motor', f)


if __name__ == '__main__':
    unittest.main()


class TestD17DinamicaVazia(unittest.TestCase):
    """2.2.11 (440): dinâmica da 011 vazia (filtro sem venda) não é "layout não reconhecido"."""

    def estado(self, linhas):
        import tempfile
        import shutil
        import openpyxl
        import st_periodos
        tmp = Path(tempfile.mkdtemp())
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = st_periodos.ABA
            for ln in linhas:
                ws.append(ln)
            wb.save(tmp / '011 - X - EFD - Contribuições.xlsx')
            efd = {'estabelecimentos': [], 'base_st_por_dia': {}, 'competencias_concorrentes': 0, 'ajustes': [],
                   'arquivos_por_periodo': {}}
            (tmp / 'saida').mkdir()
            r = st_periodos.gerar(tmp, tmp / 'saida', efd)
            return list(r['estado_aba'].values())[0]
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_dinamica_vazia_do_bat_e_sem_competencias(self):
        self.assertEqual(self.estado([['Período', 'Soma de Vlr Base Cálculo Cofins', 'Soma de Vlr PIS'],
                                      ['Total Geral', None, None]]), 'sem_competencias')

    def test_competencias_sem_a_coluna_simulada_continua_layout_desconhecido(self):
        import datetime
        self.assertEqual(self.estado([['Período', 'Soma de Vlr Base Cálculo Cofins'],
                                      [datetime.datetime(2024, 1, 1), 100.0]]), 'layout_nao_reconhecido')
