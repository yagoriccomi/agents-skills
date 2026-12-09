# -*- coding: utf-8 -*-
"""Testes do tracker de tickets da diagnostico-v2 (scripts/tickets.py).

Rodar:  python -I -m pytest "<skill>/evals/test_tickets.py" -q
"""
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(S))
import tickets as T  # noqa: E402


def escrever(p: Path, txt: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding='utf-8')


def jdump(p: Path, obj):
    escrever(p, json.dumps(obj, ensure_ascii=False, indent=1))


FRENTE = """# 10: ISS na base do PIS/COFINS

**O que entrega:** ISS por competência avaliado e destino de cada item do escopo.
**Blocked by:** 07
**Status:** ready-for-agent
**Tipo:** investigação
**Frente:** teste
**Escopo:** consultas 011; indícios ISS-1; famílias TESE_ISS_BASE; teses 017_X; hipóteses H1

- [ ] destino para cada item do escopo
"""


# 2.2.9 (D11): a conclusão do checklist passa pela regra de evidência do fechamento (recibos_checklist.da_conclusao):
# resultado e fonte existente com localizador, mesmo quando inaplicável
PONTO_OK = {'estado': 'inaplicavel', 'resultado': 'sem a operação no período', 'fato': 'f',
            'fundamento': 'Fato: sem a operação.',
            'fontes': [{'arquivo': '_base/saidas/ajustes_bloco_m.txt', 'localizador': 'texto'}]}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cli = self.tmp / 'EMPRESA - 999'
        self.d = self.cli / '2. Diagnóstico'
        self.an = self.d / '_Análise das consultas'
        self.base = self.an / '_base'
        # universo mínimo: uma consulta que o analista precisa declarar, uma automática, um indício, catálogos reduzidos
        jdump(self.base / 'consultas_inventario.proposta.json', {'consultas': {
            '011': {'estado_sugerido': {'estado': 'analisada', 'acao': 'analista declara o resultado'}},
            '019': {'estado_sugerido': {'estado': 'inaplicavel', 'motivo': 'vazia'}}}})
        jdump(self.base / 'papeis' / 'iss.json', {'rotina': 'iss', 'estado': 'com_indicio', 'indicios': [{'id': 'ISS-1'}]})
        jdump(self.base / 'papeis' / 'nada.json', {'rotina': 'nada', 'estado': 'sem_ocorrencia', 'indicios': []})
        self.refs = self.tmp / 'refs'
        jdump(self.refs / 'familias_oportunidades.json', {'familias': [{'id': 'TESE_ISS_BASE'}, {'id': 'RET_CONTRIB'}]})
        jdump(self.refs / 'teses_obrigatorias.json', {'pontos': {'017_X': 'tese x'}})
        self._ref_antes, self._testar_antes = T.REFERENCIAS, T.TESTAR_NO_ACEITE
        import encerramento              # o 98 confere os entregáveis reais; aqui, simulados como comprovados
        self._verificar = encerramento.verificar
        encerramento.verificar = lambda cliente, alcance='sumario', **kw: {k: {'ok': True} for k in ('sumario', 'evidencias', 'email')}
        T.REFERENCIAS = self.refs
        T.TESTAR_NO_ACEITE = False          # o motor real não roda sobre as consultas fictícias
        escrever(self.base / 'saidas' / 'ajustes_bloco_m.txt', 'bloco M conferido')

    def tearDown(self):
        T.REFERENCIAS, T.TESTAR_NO_ACEITE = self._ref_antes, self._testar_antes   # sem vazar para os outros testes
        import encerramento
        encerramento.verificar = self._verificar
        shutil.rmtree(self.tmp, ignore_errors=True)

    def iniciar(self):
        T.iniciar(self.cli)
        return T.Tracker(self.cli)

    def forcar(self, tr, *ids):
        for i in ids:
            tr.gravar_status(i, 'done')

    def saida(self, nn, julg=None, recortes=None, resumo='H1 resolvida. Destino: descartada (ISS-1 sem efeito).', checklist=None):
        s = T.Tracker(self.cli).saidas / nn
        escrever(s / 'resumo.md', resumo)
        jdump(s / 'julgamento.json', julg if julg is not None else {})
        if recortes is not None:
            escrever(s / 'recortes.py', recortes)
        if checklist is not None:
            jdump(s / 'checklist.json', checklist)
        return s


class TestUniverso(Base):
    def test_universo_vem_dos_arquivos(self):
        u = T.universo(self.cli)
        self.assertEqual(u['consultas'], ['011'])          # 019 é decidida pela máquina
        self.assertEqual(u['indicios'], ['ISS-1'])         # só papel com_indicio
        self.assertEqual(u['familias'], ['RET_CONTRIB', 'TESE_ISS_BASE'])
        self.assertEqual(u['teses'], ['017_X'])

    def test_universo_segue_o_montador(self):
        import montar_especificacao as M
        self.assertEqual(T.ESTADOS_DECIDIDOS, M.ESTADOS_DECIDIDOS)
        jdump(self.base / 'consultas_inventario.proposta.json', {'consultas': {
            '031': {'estado_sugerido': {'estado': 'nao_classificada', 'acao': 'corrigir ou gerar de novo'}}}})
        self.assertEqual(T.universo(self.cli)['consultas'], ['031'])


class TestF1(Base):
    def xlsx(self, nome, abas):
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.title = abas[0]
        for a in abas[1:]:
            wb.create_sheet(a)
        self.d.mkdir(parents=True, exist_ok=True)
        wb.save(self.d / nome)

    def test_detecta_consulta_bruta(self):
        import rodar_f1 as F1
        self.xlsx('010 - X - Entradas.xlsx', ['Planilha'])
        self.xlsx('011 - X - Saídas.xlsx', ['Base', '037'])
        self.xlsx('085 - X - Lançamentos ECD.xlsx', ['Planilha'])   # aba única por natureza: não é bruta
        self.assertEqual(F1.consultas_brutas(self.cli), ['010'])

    def test_fluxo_incompleto_pelo_registro(self):
        import rodar_f1 as F1
        logs = self.d / '_controle_fluxo' / 'logs'
        escrever(logs / 'fluxo_1.jsonl', '\n'.join(json.dumps({'tipo': 'etapa', 'numero': n}) for n in range(1, 6)))
        self.assertEqual(F1.ultimo_fluxo(self.cli)['etapas'], 5)

    def test_aceite_02_exige_limitacao_para_bruta(self):
        self.iniciar()
        escrever(self.base / 'PREPARACAO.md', 'ok')
        jdump(self.base / 'f1.json', {'brutas': ['010', '024']})
        self.saida('02', {'limitacoes': ['Consulta 010 bruta: o MA travou']})
        falhas = '\n'.join(T.aceite(self.cli, '02').falhas)
        self.assertIn('024', falhas)
        self.assertNotIn('consulta 010', falhas)

    def test_aceite_02_exige_conferencia_do_f1(self):
        self.iniciar()
        escrever(self.base / 'PREPARACAO.md', 'ok')
        self.assertIn('f1.json', '\n'.join(T.aceite(self.cli, '02').falhas))


class TestFixos(Base):
    def test_contexto_exige_conteudo(self):
        tr = self.iniciar()
        escrever(self.d / 'GLOSSARY.md', '# Glossário\n**Tomador**: ...')
        self.saida('04', {'perfil': {'x': 1}})
        escrever(self.an / 'contexto.md', 'texto qualquer')
        self.assertIn('contexto.md sem CNAE', '\n'.join(T.aceite(self.cli, '04').falhas))
        escrever(self.an / 'contexto.md', 'CNAE 4930. Tomadores: PJ. Cenários aplicados: x. Não aplicados: y.')
        self.assertIn('0140', '\n'.join(T.aceite(self.cli, '04').falhas))
        escrever(self.an / 'contexto.md', 'CNAE 4930. Tomadores: PJ. Cenários aplicados: x. Não aplicados: y. Estabelecimentos no 0140: matriz.')
        self.assertTrue(T.aceite(self.cli, '04').ok, T.aceite(self.cli, '04').falhas)

    def test_portoes_exige_as_quatro_adrs(self):
        self.iniciar()
        self.saida('05', {'escopo': 'x'})
        escrever(self.d / 'docs' / 'adr' / '0001-regime.md', '# Regime não cumulativo por trimestre')
        falhas = '\n'.join(T.aceite(self.cli, '05').falhas)
        self.assertIn('forma de tributação', falhas)
        self.assertIn('Situação Fiscal', falhas)

    def test_investigacao_aberta_exige_secoes(self):
        self.iniciar()
        self.saida('80', {}, resumo='## Negócio\nfaz x\n')
        falhas = '\n'.join(T.aceite(self.cli, '80').falhas)
        self.assertIn('Processos do acervo', falhas)
        self.assertNotIn('"## Negócio"', falhas)

    def test_98_exige_prazo_proximo_no_email(self):
        # Homologação 451: carteira com prescrição em 5 dias (30/11/2026) e e-mail citando só 31/12/2026.
        self.iniciar()
        T.criar_apresentacao(self.cli)
        escrever(T.Tracker(self.cli).saidas / '98' / 'conferencia.txt', 'saida=0')
        escrever(T.Tracker(self.cli).saidas / '98' / 'resumo.md', 'Sumário montado.')
        jdump(self.an / 'Execucoes PF' / 'diagnosticos' / '20261126T005733Z-x' / 'carteira.json', {
            'data_analise': '2026-11-25', 'itens': [
                {'id': 'O15_A', 'prescricao': {'data_limite': '2026-11-30'}},
                {'id': 'O15_B', 'prescricao': {'data_limite': '2026-11-30'}},
                {'id': 'O21_S', 'prescricao': {'data_limite': '2026-12-31'}},
                {'id': 'O18_LONGE', 'prescricao': {'data_limite': '2029-09-30'}},
                {'id': 'O22_F', 'prescricao': {'a_confirmar': True, 'data_limite': None}}]})
        self.assertIn('e-mail', '\n'.join(T.aceite(self.cli, '98').falhas))
        escrever(self.d / 'E-mail Diagnóstico EMPRESA.md', 'Prazo crítico 31/12/2026.')
        falhas = '\n'.join(T.aceite(self.cli, '98').falhas)
        self.assertIn('30/11/2026', falhas)
        self.assertIn('O15_A', falhas)
        self.assertNotIn('31/12/2026 ', falhas)
        self.assertNotIn('30/09/2029', falhas)
        escrever(self.d / 'E-mail Diagnóstico EMPRESA.md', 'Prazos: 30/11/2026 (O15_A, O15_B) e 31/12/2026.')
        self.assertTrue(T.aceite(self.cli, '98').ok, T.aceite(self.cli, '98').falhas)

    def test_done_exige_claimed_antes(self):
        tr = self.iniciar()
        with self.assertRaisesRegex(T.ErroTicket, 'claimed'):
            T.mudar_status(self.cli, '01', 'done')


class TestFronteira(Base):
    def test_iniciar_cria_catalogo_fixo_e_fronteira_comeca_no_01(self):
        tr = self.iniciar()
        ids = [t.id for t in tr.tickets()]
        for fixo in ('01', '02', '03', '04', '05', '06', '07', '80', '81', '90', '91', '92', '93', '94', '95', '96', '97'):
            self.assertIn(fixo, ids)
        self.assertEqual([t.id for t in tr.fronteira()], ['01'])

    def test_iniciar_nao_sobrescreve(self):
        self.iniciar()
        with self.assertRaises(T.ErroTicket):
            T.iniciar(self.cli)

    def test_portoes_e_contexto_paralelos(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03')
        self.assertEqual([t.id for t in tr.fronteira()], ['04', '05'])

    def test_token_frentes_bloqueia_ate_todas_as_frentes(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03', '04', '05', '06', '07')
        escrever(tr.issues / '10-iss.md', FRENTE)
        escrever(tr.issues / '11-outra.md', FRENTE.replace('# 10:', '# 11:'))
        self.assertEqual([t.id for t in tr.fronteira()], ['10', '11'])
        self.forcar(tr, '10')
        self.assertNotIn('80', [t.id for t in tr.fronteira()])
        self.forcar(tr, '11')
        self.assertIn('80', [t.id for t in tr.fronteira()])

    def test_ciclo_reprovado(self):
        tr = self.iniciar()
        escrever(tr.issues / '10-a.md', FRENTE.replace('**Blocked by:** 07', '**Blocked by:** 11'))
        escrever(tr.issues / '11-b.md', FRENTE.replace('# 10:', '# 11:').replace('**Blocked by:** 07', '**Blocked by:** 10'))
        with self.assertRaisesRegex(T.ErroTicket, 'ciclo'):
            tr.validar_grafo()

    def test_bloqueador_inexistente_reprovado(self):
        tr = self.iniciar()
        escrever(tr.issues / '10-a.md', FRENTE.replace('**Blocked by:** 07', '**Blocked by:** 55'))
        with self.assertRaisesRegex(T.ErroTicket, '55'):
            tr.validar_grafo()


class TestStatus(Base):
    def test_nao_pega_ticket_bloqueado(self):
        tr = self.iniciar()
        with self.assertRaisesRegex(T.ErroTicket, 'bloqueado'):
            T.mudar_status(self.cli, '02', 'claimed')

    def test_done_exige_aceite_verde(self):
        tr = self.iniciar()
        T.mudar_status(self.cli, '01', 'claimed')
        with self.assertRaises(T.ErroTicket):
            T.mudar_status(self.cli, '01', 'done')     # setup do Matt ainda não rodou
        self.assertEqual(tr.ticket('01').status, 'claimed')

    def test_done_do_setup_com_arquivos_do_matt(self):
        self.iniciar()
        T.mudar_status(self.cli, '01', 'claimed')
        escrever(self.d / 'docs' / 'agents' / 'issue-tracker.md', '# Issue tracker: Local Markdown')
        escrever(self.d / 'docs' / 'agents' / 'domain.md', '# Domain docs')
        escrever(self.d / 'CLAUDE.md', '## Agent skills\n')
        escrever(T.Tracker(self.cli).raiz / 'decisoes.md', 'Alcance: até o PF\nModelo: Opus, esforço baixo\n')
        T.mudar_status(self.cli, '01', 'done')
        self.assertEqual(T.Tracker(self.cli).ticket('01').status, 'done')

    def test_status_invalido(self):
        self.iniciar()
        with self.assertRaises(T.ErroTicket):
            T.mudar_status(self.cli, '01', 'feito')


class TestAceiteFrente(Base):
    def preparar(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03', '04', '05', '06', '07')
        escrever(tr.issues / '10-iss.md', FRENTE)
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        return tr

    def completo(self):
        return {'consultas_inventario': {'011': {'estado': 'analisada'}},
                'familias': {'TESE_ISS_BASE': {'estado': 'investigada', 'achados': ['O10']}},
                'indicios_descartados': {'ISS-1': {'motivo': 'nota cancelada', 'contraprova': 'C100 COD_SIT 02'}},
                'carteira': {'O10': {'perspectiva': {'passado': {}, 'futuro': {}, 'outra_via': {}}}}}

    RECORTE_OK = (
        "import pandas as pd\n"
        "_t10_ALIQ = 0.0925\n"
        "def _t10_base(ctx):\n    return ctx.consulta('011')\n"
        "def levantar_t10(ctx):\n"
        "    ctx.registrar(id='O10', tipo='Oportunidade', consulta='011', linhas=_t10_base(ctx), filtros={},\n"
        "                  exclusoes=[], calculo={'descricao': 'x', 'valor_coluna': 'V'}, decisao='pendente',\n"
        "                  bloco_m={'status': 'conferido', 'fonte': '2. Diagnóstico/_Análise das consultas/_base/saidas/ajustes_bloco_m.txt'})\n")

    def test_sem_destino_lista_o_que_falta(self):
        self.preparar()
        self.saida('10', {'consultas_inventario': {'011': {'estado': 'analisada'}}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        txt = '\n'.join(r.falhas)
        self.assertIn('ISS-1', txt)
        self.assertIn('TESE_ISS_BASE', txt)
        self.assertIn('017_X', txt)

    def test_completo_passa(self):
        self.preparar()
        self.saida('10', self.completo(), self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertTrue(r.ok, r.falhas)

    def test_indicio_citado_no_recorte_conta_como_destino(self):
        self.preparar()
        j = self.completo(); j.pop('indicios_descartados')
        rec = self.RECORTE_OK.replace("filtros={}", "filtros={'indicio': 'ISS-1'}")
        self.saida('10', j, rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertTrue(T.aceite(self.cli, '10').ok)

    def test_hipotese_ausente_do_resumo(self):
        self.preparar()
        self.saida('10', self.completo(), self.RECORTE_OK, resumo='sem citar a hipótese',
                   checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('H1', '\n'.join(r.falhas))

    def test_oportunidade_sem_perspectiva(self):
        self.preparar()
        j = self.completo(); j['carteira'] = {}
        self.saida('10', j, self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('perspectiva', '\n'.join(r.falhas))

    def test_registrar_sem_bloco_m(self):
        self.preparar()
        rec = self.RECORTE_OK.replace(",\n                  bloco_m={'status': 'conferido', 'fonte': '2. Diagnóstico/_Análise das consultas/_base/saidas/ajustes_bloco_m.txt'})", ")")
        self.saida('10', self.completo(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('bloco_m', '\n'.join(r.falhas))

    def test_recorte_com_nome_errado(self):
        self.preparar()
        rec = self.RECORTE_OK.replace('def levantar_t10', 'def levantar')
        self.saida('10', self.completo(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('levantar_t10', '\n'.join(r.falhas))

    def test_recorte_com_auxiliar_sem_prefixo(self):
        self.preparar()
        rec = self.RECORTE_OK.replace('_t10_base', 'base_iss')
        self.saida('10', self.completo(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('_t10_', '\n'.join(r.falhas))

    def test_chave_de_julgamento_nao_permitida(self):
        self.preparar()
        j = self.completo(); j['data_analise'] = '2020-01-01'
        self.saida('10', j, self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('data_analise', '\n'.join(r.falhas))

    def test_iss_roda_o_validador_do_motor(self):
        tr = self.preparar()
        escrever(tr.issues / '10-iss.md', FRENTE.replace('**Frente:** teste', '**Frente:** iss_base'))
        self.saida('10', self.completo(), self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        r = T.aceite(self.cli, '10')
        self.assertFalse(r.ok)
        self.assertIn('validar_iss', '\n'.join(r.falhas))

    def test_indicio_so_em_comentario_nao_conta(self):
        self.preparar()
        j = self.completo(); j.pop('indicios_descartados')
        self.saida('10', j, '# ISS-1 visto\n' + self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('ISS-1', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_indicio_unico_coberto_pela_consulta_de_apoio(self):
        self.preparar()
        j = self.completo(); j.pop('indicios_descartados')
        rec = self.RECORTE_OK.replace("consulta='011'", "consulta='AP_iss'")
        self.saida('10', j, rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertTrue(T.aceite(self.cli, '10').ok, T.aceite(self.cli, '10').falhas)

    def test_consulta_so_em_nao_analisadas_nao_basta(self):
        self.preparar()
        j = self.completo(); j.pop('consultas_inventario'); j['consultas_nao_analisadas'] = {'011': 'sem tempo'}
        self.saida('10', j, self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('consultas_inventario.011', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_familia_fora_do_escopo_reprova(self):
        self.preparar()
        j = self.completo(); j['familias']['RET_CONTRIB'] = {'estado': 'sem_achado'}
        j['consultas_inventario']['AP_iss'] = {'estado': 'apoio', 'papel': 'cruzamento'}
        self.saida('10', j, self.RECORTE_OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        falhas = '\n'.join(T.aceite(self.cli, '10').falhas)
        self.assertIn('RET_CONTRIB', falhas)
        self.assertNotIn('AP_iss', falhas)          # consulta de apoio da rotina pode

    def test_fonte_do_bloco_m_tem_de_existir(self):
        self.preparar()
        rec = self.RECORTE_OK.replace("'fonte': '2. Diagnóstico/_Análise das consultas/_base/saidas/ajustes_bloco_m.txt'",
                                      "'fonte': 'M200 zerado no mês'")
        self.saida('10', self.completo(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('bloco_m.fonte', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_future_no_fragmento_reprova(self):
        self.preparar()
        self.saida('10', self.completo(), 'from __future__ import annotations\n' + self.RECORTE_OK,
                   checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('__future__', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_registrar_com_kwargs_nao_reprova_por_bloco_m(self):
        self.preparar()
        rec = "def levantar_t10(ctx):\n    _t10_kw = {}\n    ctx.registrar(id='O10', tipo='Oportunidade', **_t10_kw)\n"
        self.saida('10', self.completo(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertNotIn('bloco_m', '\n'.join(T.aceite(self.cli, '10').falhas))


class TestCobertura(Base):
    def test_plano_cobre_universo(self):
        tr = self.iniciar()
        escrever(tr.raiz / 'plano.md', '## Problema\n## Solução\n## Hipóteses\nH1. ISS 011 ISS-1 TESE_ISS_BASE 017_X\n'
                                      '## Decisões\n## Pontos de prova\n## Fora de escopo\n')
        r = T.aceite(self.cli, '06')
        self.assertFalse(r.ok)
        self.assertIn('RET_CONTRIB', '\n'.join(r.falhas))
        escrever(tr.raiz / 'plano.md', '## Problema\n## Solução\n## Hipóteses\nH1. ISS 011 ISS-1 TESE_ISS_BASE 017_X\n'
                                      '## Decisões\n## Pontos de prova\n## Fora de escopo\n- RET_CONTRIB: sem serviço\n')
        self.assertTrue(T.aceite(self.cli, '06').ok)

    def test_tickets_cobrem_universo(self):
        tr = self.iniciar()
        escrever(tr.raiz / 'plano.md', '## Hipóteses\nH1. x\nH2. y\n## Fora de escopo\n- RET_CONTRIB\n')
        escrever(tr.issues / '10-iss.md', FRENTE)
        r = T.aceite(self.cli, '07')
        self.assertFalse(r.ok)
        falhas = '\n'.join(r.falhas)
        self.assertIn('RET_CONTRIB', falhas)   # fora de escopo exige destino gravado pelo 06
        self.assertIn('H2', falhas)
        self.saida('06', {'familias': {'RET_CONTRIB': {'estado': 'inaplicavel', 'motivo': 'sem serviço'}}})
        escrever(tr.issues / '11-x.md', FRENTE.replace('# 10:', '# 11:').replace(
            '**Escopo:** consultas 011; indícios ISS-1; famílias TESE_ISS_BASE; teses 017_X; hipóteses H1',
            '**Escopo:** hipóteses H2'))
        self.assertTrue(T.aceite(self.cli, '07').ok, T.aceite(self.cli, '07').falhas)


class TestJuntar(Base):
    def preparar(self):
        tr = self.iniciar()
        for nn in ('10', '12', '13'):
            escrever(tr.issues / f'{nn}-x.md', FRENTE.replace('# 10:', f'# {nn}:'))
        rec10 = "def levantar_t10(ctx):\n    ctx.ordem.append('10')\n"
        rec12 = "_t12_X = 1\ndef levantar_t12(ctx):\n    ctx.ordem.append('12' if _t12_X else '?')\n"
        self.saida('04', {'perfil': {'atividade': 'serviços'}})
        self.saida('10', {'consultas_inventario': {'011': {'estado': 'analisada'}}, 'frentes': [{'chave': 'a', 'destino': 'confirmada'}],
                          'carteira': {'O10': {'perspectiva': {}}}}, rec10,
                   checklist={'pontos': {'P1': {'estado': 'sem_achado'}}})
        self.saida('12', {'familias': {'RET_CONTRIB': {'estado': 'sem_achado'}}, 'frentes': [{'chave': 'b', 'destino': 'risco'}]}, rec12)
        jdump(tr.saidas / '12' / 'aprendizado.json', {'itens': [{'tipo': 'descoberta_cliente'}]})
        return tr

    def test_juntar_grava_insumos_do_motor(self):
        self.preparar()
        T.juntar(self.cli)
        j = json.loads((self.an / 'julgamento.json').read_text(encoding='utf-8'))
        self.assertEqual(j['perfil'], {'atividade': 'serviços'})
        self.assertIn('011', j['consultas_inventario'])
        self.assertIn('RET_CONTRIB', j['familias'])
        self.assertEqual([f['chave'] for f in j['frentes']], ['a', 'b'])
        ck = json.loads((self.an / 'checklist_conclusoes.json').read_text(encoding='utf-8'))
        self.assertEqual(ck['versao'], 1)
        self.assertIn('P1', ck['pontos'])
        ap = json.loads((self.an / 'aprendizado.json').read_text(encoding='utf-8'))
        self.assertEqual(len(ap['itens']), 1)
        mod = types.ModuleType('r')
        exec(compile((self.an / 'recortes.py').read_bytes(), 'recortes.py', 'exec'), mod.__dict__)
        ctx = types.SimpleNamespace(ordem=[])
        mod.levantar(ctx)
        self.assertEqual(ctx.ordem, ['10', '12'])

    def test_conflito_entre_tickets_reprova(self):
        tr = self.preparar()
        self.saida('13', {'consultas_inventario': {'011': {'estado': 'inaplicavel'}}})
        with self.assertRaisesRegex(T.ErroTicket, '011'):
            T.juntar(self.cli)

    def test_aceite_90_exige_juncao_atual(self):
        tr = self.preparar()
        T.juntar(self.cli)
        import time
        time.sleep(1.1)
        escrever(tr.saidas / '12' / 'resumo.md', 'resumo não entra na junção')
        self.assertEqual(T._juncao_atual(tr), [])
        escrever(tr.saidas / '12' / 'julgamento.json', '{}')
        self.assertIn('junção', '\n'.join(T._juncao_atual(tr)))

    def test_nao_sobrescreve_arquivo_feito_a_mao(self):
        self.preparar()
        escrever(self.an / 'recortes.py', 'def levantar(ctx): pass\n')
        with self.assertRaisesRegex(T.ErroTicket, 'recortes.py'):
            T.juntar(self.cli)
        T.juntar(self.cli, substituir=True)
        self.assertTrue(any(p.name.startswith('recortes.py') for p in (self.an / '_antes_dos_tickets').iterdir()))

    def test_pasta_estranha_em_saidas(self):
        tr = self.preparar()
        (tr.saidas / 'rascunho').mkdir()
        with self.assertRaisesRegex(T.ErroTicket, 'rascunho'):
            T.juntar(self.cli)

    def test_fragmento_que_quebra_a_juncao_aponta_o_ticket(self):
        tr = self.preparar()
        escrever(tr.saidas / '12' / 'recortes.py', 'from __future__ import annotations\ndef levantar_t12(ctx):\n    pass\n')
        with self.assertRaisesRegex(T.ErroTicket, '12'):
            T.juntar(self.cli)

    def test_saida_sem_ticket_reprova(self):
        self.preparar()
        self.saida('55', {})
        with self.assertRaisesRegex(T.ErroTicket, '55'):
            T.juntar(self.cli)

    def test_rejuntar_arquivo_gerado_nao_pede_substituir(self):
        self.preparar()
        T.juntar(self.cli)
        T.juntar(self.cli)


class TestFechar(Base):
    def test_pendentes_para_fechar(self):
        tr = self.iniciar()
        self.assertIn('01', T.pendentes_para_fechar(self.cli))
        for t in tr.tickets():
            if int(t.id) < 90:
                tr.gravar_status(t.id, 'done')
        self.assertEqual(T.pendentes_para_fechar(self.cli), [])

    def test_sem_tracker_nao_bloqueia(self):
        self.assertIsNone(T.pendentes_para_fechar(self.cli))

    def test_fechar_recusa_com_ticket_aberto(self):
        import io
        import contextlib
        import fechar as F
        self.iniciar()
        spec = self.an / 'especificacao.json'
        jdump(spec, {'versao': 1, 'raiz_cliente': '../..', 'saida': 'x', 'recortes': 'r.py', 'data_analise': '2026-11-25',
                     'consultas': {}})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            codigo = F.main([str(spec), '--validar-so', '--sem-preparar'])
        self.assertEqual(codigo, 1)
        self.assertIn('tickets abertos', out.getvalue())
        self.assertIn('01', out.getvalue())
        # especificação com BOM (o contrato lê utf-8-sig): a trava continua valendo
        spec.write_bytes(b'\xef\xbb\xbf' + spec.read_bytes())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(F.main([str(spec), '--validar-so', '--sem-preparar']), 1)
        self.assertIn('tickets abertos', out.getvalue())


class TestCorrecoes414(Base):
    """Correções do teste real da TRANS NORTE FLUMINENSE - 414 (25/11/2026)."""

    def frente(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03', '04', '05', '06', '07')
        escrever(tr.issues / '10-iss.md', FRENTE)
        return tr

    OK = TestAceiteFrente.RECORTE_OK

    def julg(self):
        return TestAceiteFrente.completo(None)

    def test_claim_de_investigacao_exige_agente(self):
        self.frente()
        with self.assertRaisesRegex(T.ErroTicket, 'agente'):
            T.mudar_status(self.cli, '10', 'claimed')
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        self.assertIn('**Agente:** sub-10', (T.Tracker(self.cli).issues / '10-iss.md').read_text(encoding='utf-8'))

    def test_reabrir_e_fechar_reconfere_dependentes(self):
        tr = self.frente()
        escrever(self.an / 'inventario.md', 'ok')
        for c in ('098', '100', '101'):
            escrever(self.d / f'{c} - X.xlsx', 'x')
        T.mudar_status(self.cli, '03', 'ready-for-agent')
        T.mudar_status(self.cli, '03', 'claimed')
        reabertos = T.mudar_status(self.cli, '03', 'done')
        self.assertIn('06', reabertos)                      # plano.md ausente: o aceite do 06 não passa mais
        self.assertEqual(T.Tracker(self.cli).ticket('06').status, 'ready-for-agent')

    def test_achado_abaixo_da_materialidade(self):
        self.frente()
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        rec = self.OK.replace("bloco_m=", "apresentacao={'classe': 'estimada', 'faixa': [50.0, 94.54]}, bloco_m=")
        self.saida('10', self.julg(), rec, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('imaterial', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_escrita_fora_da_saida(self):
        self.frente()
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        escrever(self.an / 'Execucoes PF' / 'teste.json', '{}')
        escrever(self.an / 'melhorias.md', '- rotina que falta')      # permitido pelo despacho
        self.saida('10', self.julg(), self.OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        falhas = '\n'.join(T.aceite(self.cli, '10').falhas)
        self.assertIn('Execucoes PF', falhas)
        self.assertNotIn('melhorias.md', falhas)

    def test_escopo_com_pontos_do_checklist(self):
        tr = self.frente()
        escrever(tr.issues / '10-iss.md', FRENTE.replace('hipóteses H1', 'pontos CAD_FILIAIS; hipóteses H1'))
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        self.saida('10', self.julg(), self.OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        self.assertIn('CAD_FILIAIS', '\n'.join(T.aceite(self.cli, '10').falhas))
        self.saida('10', self.julg(), self.OK, checklist={'pontos': {'017_X': dict(PONTO_OK),
                                                                     'CAD_FILIAIS': dict(PONTO_OK)}})
        self.assertTrue(T.aceite(self.cli, '10').ok, T.aceite(self.cli, '10').falhas)

    def test_nao_pega_ticket_fechado(self):
        tr = self.frente()
        with self.assertRaisesRegex(T.ErroTicket, 'done'):
            T.mudar_status(self.cli, '07', 'claimed')

    def test_escrita_depois_de_fechado_nao_conta(self):
        tr = self.frente()
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        self.saida('10', self.julg(), self.OK, checklist={'pontos': {'017_X': dict(PONTO_OK)}})
        T.mudar_status(self.cli, '10', 'done')
        escrever(self.an / 'julgamento.json', '{}')          # a junção (ticket 90) grava depois: não é do ticket 10
        self.assertTrue(T.aceite(self.cli, '10').ok, T.aceite(self.cli, '10').falhas)

    def test_hipotese_exige_destino_registrado(self):
        self.frente()
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        ck = {'pontos': {'017_X': dict(PONTO_OK)}}
        self.saida('10', self.julg(), self.OK, resumo='H1 respondida em prosa.', checklist=ck)
        self.assertIn('Destino', '\n'.join(T.aceite(self.cli, '10').falhas))
        self.saida('10', self.julg(), self.OK, resumo='H1: crédito de ISS. Destino: XPTO_99', checklist=ck)
        self.assertIn('XPTO_99', '\n'.join(T.aceite(self.cli, '10').falhas))
        self.saida('10', self.julg(), self.OK, resumo='H1: crédito de ISS. Destino: O10', checklist=ck)
        self.assertTrue(T.aceite(self.cli, '10').ok, T.aceite(self.cli, '10').falhas)


class TestV21(Base):
    """Correções da v2.1 (homologação): retro da 1ª execução (414) transformada em teste."""

    def frente(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03', '04', '05', '06', '07')
        escrever(tr.issues / '10-iss.md', FRENTE)
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        return tr

    OK = TestAceiteFrente.RECORTE_OK
    CK = {'pontos': {'017_X': dict(PONTO_OK)}}

    def julg(self):
        return TestAceiteFrente.completo(None)

    # 1. universo com os pontos do roteiro desde o plano
    def test_universo_inclui_pontos_abertos(self):
        T._pontos_abertos = lambda tr: ['CAD_FILIAIS', 'NOTA_ITEM']
        try:
            self.assertEqual(T.universo(self.cli)['pontos'], ['CAD_FILIAIS', 'NOTA_ITEM'])
            tr = self.iniciar()
            escrever(tr.raiz / 'plano.md', '## Hipóteses\nH1. x\n## Fora de escopo\n- RET_CONTRIB\n')
            self.saida('06', {'familias': {'RET_CONTRIB': {'estado': 'inaplicavel', 'motivo': 'x'}}})
            escrever(tr.issues / '10-iss.md', FRENTE.replace('hipóteses H1', 'pontos CAD_FILIAIS; hipóteses H1'))
            self.assertIn('NOTA_ITEM', '\n'.join(T.aceite(self.cli, '07').falhas))
        finally:
            T._pontos_abertos = T._pontos_abertos_real

    # 2. validação do contrato do motor por ticket (só o que cita o escopo do ticket)
    def test_filtra_contrato_pelo_escopo(self):
        msgs = ['CONTRATO_INVALIDO: ANALISADA_SEM_FRENTE: 011 foi declarada analisada mas não tem frente',
                'CONTRATO_INVALIDO: ANALISADA_SEM_FRENTE: 099 foi declarada analisada',
                'FAMILIA_SEM_VERIFICACAO: TESE_ISS_BASE sem_achado exige verificacao']
        f = T._filtrar_contrato(msgs, {'011', 'TESE_ISS_BASE'})
        self.assertEqual(len(f), 2)
        self.assertNotIn('099', '\n'.join(f))

    def test_aceite_reprova_contrato_do_motor(self):
        self.frente()
        T._validar_contrato = lambda tr, t: ['ANALISADA_SEM_FRENTE: 011 foi declarada analisada mas não tem frente']
        try:
            self.saida('10', self.julg(), self.OK, checklist=self.CK)
            self.assertIn('contrato do motor', '\n'.join(T.aceite(self.cli, '10').falhas))
        finally:
            T._validar_contrato = T._validar_contrato_real

    def test_parcial_com_documento_externo_reprova(self):
        self.frente()
        j = self.julg(); j['consultas_inventario']['011'] = {'estado': 'parcial', 'pendente': {'descricao': 'falta XML'}}
        self.saida('10', j, self.OK, checklist=self.CK)
        self.assertIn('parcial', '\n'.join(T.aceite(self.cli, '10').falhas))

    def test_descarte_juridico_de_tese_sem_registro(self):
        self.frente()
        ck = {'pontos': {'017_X': {'estado': 'inaplicavel', 'fato': 'f', 'fundamento': 'Tema 69 do STF não se aplica'}}}
        self.saida('10', self.julg(), self.OK, checklist=ck)
        self.assertIn('017_X', '\n'.join(T.aceite(self.cli, '10').falhas))

    # 3. fontes do checklist: aba exata e sem repetição
    def test_fonte_de_planilha_com_aba_errada(self):
        import openpyxl
        wb = openpyxl.Workbook(); wb.active.title = 'Base'; self.d.mkdir(parents=True, exist_ok=True)
        wb.active.append(['CFOP', 'Valor']); wb.active.append(['5102', 10.0])     # universo contável pelo motor
        wb.save(self.d / '011 - X.xlsx')
        os.utime(self.d / '011 - X.xlsx', (1, 1))        # consulta do BAT, anterior ao claimed
        self.frente()
        ck = {'pontos': {'017_X': {'estado': 'sem_achado', 'resultado': 'ok', 'fontes': [
            {'arquivo': '2. Diagnóstico/011 - X.xlsx', 'localizador': 'aba Base, coluna CFOP'}]}}}
        self.saida('10', self.julg(), self.OK, checklist=ck)
        self.assertIn('aba', '\n'.join(T.aceite(self.cli, '10').falhas))
        T.normalizar(self.cli, '10')
        self.assertTrue(T.aceite(self.cli, '10').ok, T.aceite(self.cli, '10').falhas)

    # 4 e 5. junção: consulta sem apontamentos usada por outra frente; achados da família
    def test_juncao_acusa_consulta_sem_apontamentos_usada_em_achado(self):
        tr = self.iniciar()
        for nn in ('10', '12'):
            escrever(tr.issues / f'{nn}-x.md', FRENTE.replace('# 10:', f'# {nn}:'))
        self.saida('10', {'consultas_inventario': {'011': {'estado': 'analisada_sem_apontamentos'}}})
        self.saida('12', {}, "def levantar_t12(ctx):\n    ctx.registrar(id='R12', tipo='Risco', consulta='011', bloco_m={})\n")
        with self.assertRaisesRegex(T.ErroTicket, '011'):
            T.juntar(self.cli)

    def test_juncao_monta_achados_da_familia(self):
        tr = self.iniciar()
        for nn in ('10', '12'):
            escrever(tr.issues / f'{nn}-x.md', FRENTE.replace('# 10:', f'# {nn}:'))
        self.saida('10', {'familias': {'CRED_PISCOFINS_NC': {'estado': 'investigada', 'achados': ['O10']}},
                          'carteira': {'O10': {'familia': 'CRED_PISCOFINS_NC'}}})
        self.saida('12', {'carteira': {'O12': {'familia': 'CRED_PISCOFINS_NC'}}})
        T.juntar(self.cli)
        j = json.loads((self.an / 'julgamento.json').read_text(encoding='utf-8'))
        self.assertEqual(j['familias']['CRED_PISCOFINS_NC']['achados'], ['O10', 'O12'])

    # 6. destino pendente com valor calculado
    def test_destino_pendente_com_valor_reprova(self):
        self.frente()
        self.saida('10', self.julg(), self.OK, checklist=self.CK,
                   resumo='H1 · Destino: pendente: falta o QSA (risco calculado de R$ 1.031.649,76)')
        self.assertIn('valor', '\n'.join(T.aceite(self.cli, '10').falhas))

    # 8. papel csv vira consulta de apoio legível
    def test_apoio_csv_vira_planilha_base(self):
        tr = self.frente()
        p = tr.saida('10') / 'papeis' / 'ret.csv'
        escrever(p, 'Periodo;Valor\n2024-01;10,5\n2024-02;3\n')
        x = T.apoio(self.cli, '10', p, 'Periodo')
        import openpyxl
        wb = openpyxl.load_workbook(x, read_only=True)
        self.assertEqual(wb.sheetnames, ['Base'])
        self.assertEqual(next(wb['Base'].iter_rows(values_only=True)), ('Periodo', 'Valor'))

    # retomada pelo tracker
    def test_retomar_fecha_o_aceito_e_devolve_o_reprovado(self):
        tr = self.frente()
        escrever(tr.issues / '11-x.md', FRENTE.replace('# 10:', '# 11:'))
        T.mudar_status(self.cli, '11', 'claimed', agente='sub-11')
        self.saida('10', self.julg(), self.OK, checklist=self.CK)     # 10 completo; 11 sem saída
        r = T.retomar(self.cli)
        self.assertIn('10', r['fechados'])
        self.assertIn('11', r['devolvidos'])
        self.assertEqual(T.Tracker(self.cli).ticket('11').status, 'ready-for-agent')

    def test_eventos_registram_mudancas_de_status(self):
        tr = self.frente()
        ev = [json.loads(l) for l in (tr.raiz / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertEqual((ev[-1]['ticket'], ev[-1]['para'], ev[-1]['agente']), ('10', 'claimed', 'sub-10'))

    def test_situacao_nao_conclui_com_trabalho_local(self):
        self.iniciar()
        self.assertFalse(T.situacao(self.cli)['concluido'])


if __name__ == '__main__':
    unittest.main()


class TestDonoUnico(Base):
    def test_consulta_com_dois_donos_reprova_o_07(self):
        tr = self.iniciar()
        escrever(tr.issues / '10-a.md', FRENTE)
        escrever(tr.issues / '11-b.md', FRENTE.replace('# 10:', '# 11:').replace('hipóteses H1', 'hipóteses H2'))
        self.assertIn('mais de uma frente (10, 11)', '\n'.join(T.aceite(self.cli, '07').falhas))


class TestRegressao414(Base):
    def test_destino_pendente_com_valor_imaterial_passa(self):
        tr = self.iniciar()
        self.forcar(tr, '01', '02', '03', '04', '05', '06', '07')
        escrever(tr.issues / '10-iss.md', FRENTE)
        T.mudar_status(self.cli, '10', 'claimed', agente='sub-10')
        self.saida('10', TestAceiteFrente.completo(None), TestAceiteFrente.RECORTE_OK, checklist=TestV21.CK,
                   resumo='H1 · Destino: sem achado material (fretes R$ 94,54 imaterial; energia pendente de documento)')
        self.assertNotIn('valor', ' '.join(T.aceite(self.cli, '10').falhas))


class TestV22(Base):
    """Correções da consolidação (homologação 451): causas das reprovações tardias do 90, verificação do auditor no 93,
    anexos e texto interno no 98."""

    def frentes(self, *ids):
        tr = self.iniciar()
        for nn in ids:
            escrever(tr.issues / f'{nn}-x.md', FRENTE.replace('# 10:', f'# {nn}:'))
        return tr

    def test_juntar_promove_familia_pendente_que_recebeu_achado(self):
        # 451: CRED_ICMS "pendente_prova" no 23 e O18_CIAP_2023 do 18 na mesma família reprovou o 90.
        self.frentes('18', '23')
        self.saida('18', {'carteira': {'O18A': {'familia': 'RET_CONTRIB'}}})
        self.saida('23', {'familias': {'RET_CONTRIB': {'estado': 'pendente_prova'}}})
        T.juntar(self.cli)
        f = json.loads((self.an / 'julgamento.json').read_text(encoding='utf-8'))['familias']['RET_CONTRIB']
        self.assertEqual(f['estado'], 'investigada')
        self.assertEqual(f['achados'], ['O18A'])
        self.assertIn('23', f['nota_juncao'])

    def test_juntar_familia_encerrada_com_achado_acusa_os_dois_tickets(self):
        self.frentes('18', '23')
        self.saida('18', {'carteira': {'O18A': {'familia': 'RET_CONTRIB'}}})
        self.saida('23', {'familias': {'RET_CONTRIB': {'estado': 'sem_achado'}}})
        with self.assertRaisesRegex(T.ErroTicket, r'RET_CONTRIB.*23.*O18A.*18'):
            T.juntar(self.cli)

    def test_aceite_acusa_familia_encerrada_com_achado_de_outra_frente(self):
        tr = self.frentes('10', '18', '23')
        self.saida('18', {'carteira': {'O18A': {'familia': 'RET_CONTRIB'}}})
        self.saida('23', {'familias': {'RET_CONTRIB': {'estado': 'inaplicavel'}}})
        julg = json.loads((tr.saidas / '23' / 'julgamento.json').read_text(encoding='utf-8'))
        falhas = T._checar_familias_cruzadas(tr, tr.ticket('23'), julg)
        self.assertTrue(falhas and 'O18A' in falhas[0] and '23' in falhas[0])
        self.assertEqual(T._checar_familias_cruzadas(tr, tr.ticket('10'), {}), [])

    def test_tese_juridica_le_o_criterio_do_roteiro_como_o_motor(self):
        # 451: FRETE_MONOFASICO sem_achado com resultado neutro passou na frente e reprovou no 90 (o motor lê o critério).
        tr = self.frentes('16')
        antigo = T._CRITERIOS
        T._CRITERIOS = {'017_X': 'sem distinção que reabra a tese, registrar como hipótese juridicamente impedida; monofásicos'}
        try:
            ck = {'017_X': {'estado': 'sem_achado', 'resultado': 'Compras de combustível: frete destacado R$ 224,00.'}}
            self.assertTrue(T._checar_teses_juridicas(tr, tr.ticket('16'), ck, ''))
            self.saida('16', {'carteira': {'O16M': {'familia': 'RET_CONTRIB'}, 'O16_X': {}}})
            ck['017_X']['resultado'] = 'Registrado como hipótese juridicamente impedida O16_X, imaterial.'
            self.assertTrue(T._checar_teses_juridicas(tr, tr.ticket('16'), ck, ''), 'id com sublinhado o motor não reconhece')
            ck['017_X']['resultado'] = 'Registrado como hipótese juridicamente impedida O16M, imaterial.'
            self.assertEqual(T._checar_teses_juridicas(tr, tr.ticket('16'), ck, ''), [])
            ck['017_X']['resultado'] = 'Registrado como O99Z, que não existe.'
            self.assertTrue(T._checar_teses_juridicas(tr, tr.ticket('16'), ck, ''), 'id não registrado não vale')
        finally:
            T._CRITERIOS = antigo

    def test_92_exige_eixo_assertividade(self):
        tr = self.iniciar()
        escrever(tr.raiz / 'revisao.md', '## Regras\nok\n## Plano\nok\n')
        self.assertIn('Assertividade', '\n'.join(T._aceite_fixo(tr, tr.ticket('92'))))

    def test_93_exige_verificacao_independente(self):
        tr = self.iniciar()
        escrever(tr.raiz / 'revisao.md', '## Assertividade\n- RV-A1 [Alto] prazo fora do e-mail\n- RV-A2 [Baixo] rótulo\n')
        self.assertIn('verificacao.json ausente', '\n'.join(T._checar_verificacao_93(tr)))
        escrever(tr.raiz / 'eventos.jsonl', json.dumps({'ticket': '93', 'para': 'claimed', 'agente': 'w-93'}) + '\n')
        import auditoria_pareto as AP
        def prova(codigo):
            tr_local = tr
            rv = AP.apontamentos(tr_local)[codigo]
            fontes = [str(tr_local.raiz / 'revisao.md')]
            hashes = AP._dependencias_rv(tr_local, [], fontes)
            return dict(rv_sha=rv['rv_sha'], fontes=fontes, hashes=hashes, vinculo=AP._vinculo(rv, hashes))
        jdump(tr.saida('93') / 'verificacao.json', {'verificador': 'w-93', 'itens': {'RV-A1': {**prova('RV-A1'), 'estado': 'reaberto',
                                                                                             'falta': 'e-mail sem 30/11'}}})
        falhas = '\n'.join(T._checar_verificacao_93(tr))
        self.assertIn('independente', falhas)
        self.assertIn('e-mail sem 30/11', falhas)
        jdump(tr.saida('93') / 'verificacao.json', {'verificador': 'aud-93', 'itens': {'RV-A1': {**prova('RV-A1'),
            'estado': 'resolvido', 'evidencia': 'E-mail cita 30/11/2026 (linha 104)'}}})
        self.assertEqual(T._checar_verificacao_93(tr), [])

    def test_98_anexo_citado_precisa_existir_e_sem_texto_interno(self):
        tr = self.iniciar()
        escrever(self.d / 'E-mail Diagnóstico EMPRESA.md', 'Segue o Sumário Executivo e o Termo de Autorização.')
        falhas = '\n'.join(T._checar_anexos_citados(tr))
        self.assertIn('Sumário Executivo', falhas)
        self.assertIn('Termo de Autorização', falhas)
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.title = 'Oportunidades e Riscos'
        wb.active['A1'] = 'Saldo credor (Triagem do motor: DARF em 3 de 6 meses)'
        wb.create_sheet('Termo de Autorização')
        wb.create_sheet('Catálogo')['A1'] = 'Produtor Rural PF; ticket 10 do modelo'
        p = self.an / 'Execucoes PF' / 'apresentacoes' / '20261126T000000Z-x' / 'id' / 'Planilha.xlsx'
        p.parent.mkdir(parents=True)
        wb.save(p)
        self.assertEqual(['Sumário Executivo' in x for x in T._checar_anexos_citados(tr)], [True])
        interno = T._checar_texto_interno(tr)
        self.assertEqual(len(interno), 1)
        self.assertIn('Triagem do motor', interno[0])
        escrever(self.d / 'E-mail Diagnóstico EMPRESA.md', 'Decisão do Diego pendente.\n\nAtenciosamente,\nDiego Pinatti')
        self.assertTrue(any('e-mail' in x for x in T._checar_texto_interno(tr)))
        escrever(self.d / 'E-mail Diagnóstico EMPRESA.md', 'Segue a planilha.\n\nAtenciosamente,\nDiego Pinatti')
        self.assertFalse(any('e-mail' in x for x in T._checar_texto_interno(tr)))

    def test_escrita_de_ticket_paralelo_nao_reprova(self):
        # Equivalência 25/11/2026: 04 e 13 em paralelo; o GLOSSARY.md do 04 reprovou o 13 três vezes.
        tr = self.frentes('13')
        self.forcar(tr, *[t.id for t in tr.tickets() if t.id not in ('13', '04')])
        T.mudar_status(self.cli, '13', 'claimed', agente='sup-13')
        tr.gravar_status('04', 'ready-for-agent')
        T.mudar_status(self.cli, '04', 'claimed', agente='sup-04')
        escrever(self.d / 'GLOSSARY.md', '# Glossário')
        self.assertEqual(T._checar_escrita_fora(tr, tr.ticket('13')), [])
        escrever(self.d / 'estranho.xlsx', 'x')
        self.assertIn('estranho.xlsx', '\n'.join(T._checar_escrita_fora(tr, tr.ticket('13'))))

    def test_texto_ao_cliente_reprova_na_frente_que_escreve(self):
        # 451: "Triagem do motor" na perspectiva (15, 19) e ids internos na premissa (18, 22) só apareciam no 98.
        tr = self.frentes('15', '18')
        self.saida('18', {'carteira': {'O18A': {'familia': 'RET_CONTRIB'}}})
        julg = {'carteira': {'O15X': {'fundamento': 'Lei 10.833/2003, art. 3º',
                                      'perspectiva': {'motivo': 'Triagem do motor: DARF em 3 de 6 meses',
                                                      'retomar_se': 'decisão do Diego de retificar'}}}}
        jdump(tr.saida('15') / '_teste' / 'achados.json', {'achados': [
            {'id': 'O15X', 'apresentacao': {'premissa': 'Depende do O18A ser provado'}}]})
        falhas = '\n'.join(T._checar_linguagem_cliente(tr, tr.ticket('15'), julg))
        self.assertIn('Triagem do motor', falhas)
        self.assertIn('do Diego', falhas)
        self.assertIn('O18A', falhas)
        julg['carteira']['O15X']['perspectiva'] = {'motivo': 'pagamento em DARF em 3 dos 6 últimos meses',
                                                   'retomar_se': 'se a empresa optar por retificar já'}
        jdump(tr.saida('15') / '_teste' / 'achados.json', {'achados': [
            {'id': 'O15X', 'apresentacao': {'premissa': 'Depende da prova da depreciação das máquinas', 'situacao': 'A empresa depreciou máquinas usadas na produção e não aproveitou o crédito dessa depreciação.', 'recomendacao': 'Vamos confirmar o uso das máquinas na produção e retificar as declarações dos meses afetados.'}}]})
        self.assertEqual(T._checar_linguagem_cliente(tr, tr.ticket('15'), julg), [])

    def test_entrega_feita_sobre_a_versao_final(self):
        # Correção da 451: o 95 citava o pacote anterior porque o fechamento rodou de novo depois dele.
        import os
        import time
        tr = self.iniciar()
        escrever(tr.saida('95') / 'pedido-documentos.md', 'pedido')
        escrever(tr.base / 'fechamento.json', '{}')
        os.utime(tr.saida('95') / 'pedido-documentos.md', (time.time() - 60, time.time() - 60))
        self.assertIn('fechamento.json', '\n'.join(T._depois_do_fechamento(tr, '95')))
        escrever(tr.saida('95') / 'pedido-documentos.md', 'pedido novo')
        self.assertEqual(T._depois_do_fechamento(tr, '95'), [])
        escrever(tr.saida('98') / 'conferencia.txt', 'saida=0')
        os.utime(tr.saida('98') / 'conferencia.txt', (time.time() - 30, time.time() - 30))
        self.assertIn('pedido-documentos.md', '\n'.join(T._depois_do_fechamento(tr, '98')))
