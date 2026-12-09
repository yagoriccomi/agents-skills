import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from levantamento import Contexto, demonstracao_conjunta


class TestConclusaoConjunta(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        wb = openpyxl.Workbook()
        wb.active.title = 'Apuração'
        wb.active.append(['Competência', 'Apuração original', 'Apuração revista', 'Diferença tributária'])
        wb.active.append(['03/2025', 100, 85, 15])
        wb.save(self.root / 'BAT.xlsx')
        wb.close()
        spec = dict(versao=1, data_analise='2026-01-10', saida='ensaio', demonstracao_conjunta=True,
                    consultas={'098': dict(arquivo='BAT.xlsx', aba_base='Apuração', coluna_periodo='Competência')})
        p = self.root / 'spec.json'
        p.write_text(json.dumps(spec), encoding='utf8')
        self.ctx = Contexto(p)
        self.inv = dict(conclusao='confirmado', situacao='O valor apurado supera o tributo recalculado.',
                        natureza='Redução do imposto apurado', quitacao='Sem pedido ou uso anterior na conciliação.',
                        sobreposicoes='Somente a operação da linha 2.', recomendacao='Corrigir a apuração.',
                        fontes=[dict(consulta='098', localizador='Apuração!A2:D2', resultado='100 menos 85 = 15')])
        self.kw = dict(id='Prova', tipo='Oportunidade', consulta='098', linhas=self.ctx.consulta('098'),
                       filtros='Competência 03/2025', exclusoes=[], decisao='aprovado', investigacao=self.inv,
                       bloco_m=dict(status='nao_aplicavel', fonte='Apuração de ICMS'),
                       evidencia=dict(tipo='documental', aba_origem='Apuração', faixa_origem='A1:D2', celula_valor='D2'),
                       apresentacao=dict(classe='confirmada', titulo='Diferença de ICMS', periodo='03/2025', grau='Baixo'),
                       calculo=dict(descricao='Diferença de ICMS', valor_coluna='Diferença tributária',
                                    memoria=dict(recuperacao=dict(natureza='credito_escritural', tributo='ICMS'))))

    def prova(self):
        self.ctx.registrar(**self.kw)
        p = self.ctx.saida / 'demonstracoes' / 'Prova.json'
        quadro = json.loads(p.read_text(encoding='utf8'))
        a = self.ctx.achados[0]
        self.assertEqual(quadro, a['memoria']['demonstracao'])
        self.assertEqual(quadro['base_sha256'], a['base_sha256'])
        self.assertEqual(quadro['competencias'], ['2025-03'])
        self.assertEqual(quadro['valor'], 15)
        self.assertEqual(len(quadro['fontes'][0]['sha256']), 64)
        return quadro

    def test_confirmada(self):
        self.assertEqual(self.prova()['confronto']['original'], 100)

    def test_condicionada_sem_disponibilidade_nao_perde_estimativa(self):
        self.kw['apresentacao'].update(classe='estimada', catalogo='ICMS', premissa='Operação elegível',
                                      pendencia='Confirmar destinação na requisição de março.')
        self.inv.update(conclusao='potencial_condicionado', quitacao='Disponibilidade não comprovada.')
        self.kw.update(decisao='pendente')
        self.assertIn('requisição', self.prova()['condicao'])

    def test_risco_quantificado(self):
        self.kw.update(tipo='Risco')
        self.inv.update(natureza='Exposição por excesso de crédito', situacao='Apropriação superior ao limite.')
        self.assertEqual(self.prova()['tipo'], 'Risco')

    def test_descarte_tecnico_preserva_recorte(self):
        self.kw.update(decisao='cancelado')
        self.inv.update(conclusao='descartado_tecnicamente', contraprova='A parcela já foi descontada na linha 2.')
        self.assertIn('linha 2', self.prova()['contraprova'])

    def test_fonte_acessivel_nao_e_impedimento(self):
        self.inv['fontes'].append(dict(arquivo='BAT.xlsx', localizador='Apuração!A2', impedimento='Não encontrado'))
        with self.assertRaisesRegex(ValueError, 'disponível sem confronto'):
            self.ctx.registrar(**self.kw)
        self.assertFalse(self.ctx.achados)

    def test_dinamica_bat_nao_pode_ser_ignorada(self):
        with patch('layout_auto._fonte_tem_dinamica', return_value=True):
            with self.assertRaisesRegex(ValueError, 'dinâmica BAT'):
                self.ctx.registrar(**self.kw)

    def test_adulteracao_da_base(self):
        self.prova()
        a = self.ctx.achados[0]
        Path(a['base']).write_bytes(b'alterado')
        with self.assertRaisesRegex(ValueError, 'base alterada'):
            demonstracao_conjunta(self.ctx, a, self.inv)

    def test_sem_evidencia(self):
        self.kw.pop('evidencia')
        with self.assertRaisesRegex(ValueError, 'vincule'):
            self.ctx.registrar(**self.kw)

    def test_mesmo_risco_estimado_sem_relacao_nao_soma_duas_vezes(self):
        self.kw.update(tipo='Risco', decisao='pendente')
        self.inv.update(conclusao='potencial_condicionado')
        self.kw['apresentacao'].update(classe='estimada', catalogo='ICMS', premissa='Saída tributada',
                                      pendencia='Conferir entrega ao destinatário.')
        self.prova()
        self.kw.update(id='Segundo')
        with self.assertRaisesRegex(ValueError, 'sobreposição sem tratamento'):
            self.ctx.registrar(**self.kw)

    def test_fonte_pertinente_sem_destino(self):
        self.ctx.spec['carteira'] = {'Prova': dict(fontes_pertinentes=['098', 'DARF.pdf'])}
        with self.assertRaisesRegex(ValueError, 'fonte pertinente sem destino'):
            self.ctx.registrar(**self.kw)

    def test_recebimento_novo_e_legado(self):
        import instrucoes
        import tickets
        from types import SimpleNamespace
        tr = SimpleNamespace(saida=lambda nn: self.root / nn)
        self.assertFalse(tickets._exige_demonstracao(tr.saida('10')))
        instrucoes.registrar_entrega(tr, ['10', '92'], 'teste', [], 'references/conciliacao-evidencias.md')
        self.assertTrue(tickets._exige_demonstracao(tr.saida('10')))
        self.assertFalse(tickets._exige_demonstracao(tr.saida('92')))

    def test_ausencia_de_disponibilidade_nao_justifica_inconclusivo(self):
        self.inv.update(conclusao='inconclusivo')
        with self.assertRaisesRegex(ValueError, 'incompatível'):
            self.ctx.registrar(**self.kw)

    def test_revisao_preserva_anterior(self):
        self.inv.update(conclusao='revisado')
        self.kw.update(aprovado=19, causa='Excluídos quatro reais apropriados anteriormente.')
        self.assertEqual(self.prova()['diferenca_anterior'], -4)

    def test_aceite_anterior_nao_exige_metadado_novo(self):
        self.ctx.spec.pop('demonstracao_conjunta')
        self.kw.pop('investigacao')
        self.ctx.registrar(**self.kw)
        self.assertNotIn('demonstracao', self.ctx.achados[0]['memoria'])
