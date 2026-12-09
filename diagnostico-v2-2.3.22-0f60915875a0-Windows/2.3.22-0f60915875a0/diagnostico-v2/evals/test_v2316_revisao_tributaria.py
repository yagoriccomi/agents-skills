"""P0-2 (2.3.16): revisão tributária independente por achado material, em dez dimensões, com fonte; diagnóstico anterior
reprovado exige justificativa de manutenção ou alteração. Vale para empresa inédita (sem reprovação) e para a 112."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import instrucoes as INS  # noqa: E402
import revisao_tributaria as RT  # noqa: E402
import tickets as T  # noqa: E402
from test_v2316_instrucoes import _copia_112, R112, B112, TEM_112, HOMOLOGACAO  # noqa: E402

PAC_REPROVADO = (B112 / '2. Diagnóstico' / '_Análise das consultas' / 'Execucoes PF' / 'diagnosticos'
                 / '20261128T004839Z-561ffef0dc29')
ACHADOS = [{'id': 'O1', 'tipo': 'Oportunidade', 'status': 'aprovado', 'valor': 10000.0},
           {'id': 'O2', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 2000.0},       # imaterial
           {'id': 'R1', 'tipo': 'Risco', 'status': 'pendente', 'valor': 50000.0},
           {'id': 'R2', 'tipo': 'Risco', 'status': 'pendente', 'valor': 9000.0}]


def bloco(i, sufixo='', veredito='sustentado'):
    return '\n'.join([f'### {i}'] + [
        f'- Elegibilidade tributária: insumo da atividade, C170 de {i}{sufixo}, Lei 10.833/2003, art. 3º, II',
        f'- Legislação vigente na competência: redação de 2024 da Lei 10.833 para {i}{sufixo}',
        f'- Universo de documentos considerado: 1.234 itens do C170 de {i}{sufixo} (consulta 036.xlsx)',
        f'- Exclusões e justificativas: 12 linhas fora (CFOP 5949) em {i}{sufixo}',
        f'- Créditos já apropriados: F100 sem crédito na natureza 02 para {i}{sufixo}',
        f'- Pagamentos, pedidos, ressarcimentos e compensações: nenhum PER/DCOMP para {i}{sufixo} (perdcomp.json)',
        f'- Sobreposições: não se aplica: {i}{sufixo} não divide linha com outro achado',
        f'- Saldo efetivamente disponível: M200 de 2024 absorve o débito de {i}{sufixo}',
        f'- Classificação: estimada até o XML da NF 12345 de {i}{sufixo}; documento nomeado',
        f'- Monetização e prazos: compensação até 31/01/2029 para {i}{sufixo}',
        f'Veredito: {veredito}'])


class TestEmpresaInedita(unittest.TestCase):
    def test_exame_completo_passa(self):
        txt = '\n\n'.join(bloco(i) for i in ('O1', 'R1', 'R2'))
        self.assertEqual(RT.conferir_assertividade(txt, ACHADOS), [])

    def test_achado_material_sem_exame_reprova_e_imaterial_nao_cobra(self):
        f = RT.conferir_assertividade(bloco('O1') + '\n\n' + bloco('R1'), ACHADOS)
        self.assertTrue(any(x.startswith('REVISAO_ACHADO_SEM_EXAME: R2') for x in f))
        self.assertFalse(any('O2' in x for x in f))

    def test_dimensao_generica_ou_copiada_reprova(self):
        generico = bloco('O1').replace('- Elegibilidade tributária: insumo da atividade, C170 de O1, Lei 10.833/2003, art. 3º, II',
                                       '- Elegibilidade tributária: conferida e adequada')
        f = RT.conferir_assertividade(generico + '\n\n' + bloco('R1') + '\n\n' + bloco('R2'), ACHADOS)
        self.assertTrue(any(x.startswith('REVISAO_DIMENSAO_GENERICA: O1') for x in f))
        copia = '\n\n'.join(bloco(i).replace(f'de {i}', 'de todos').replace(f'para {i}', 'para todos')
                            .replace(f'em {i}', 'em todos').replace(f'{i} não', 'o item não')
                            .replace(f'XML de {i}', 'XML') for i in ('O1', 'R1', 'R2'))
        self.assertTrue(any('foi copiada em 3 achados' in x for x in RT.conferir_assertividade(copia, ACHADOS)))

    def test_ajuste_sem_rv_reprova(self):
        txt = bloco('O1', veredito='ajustar') + '\n\n' + bloco('R1') + '\n\n' + bloco('R2')
        self.assertTrue(any(x.startswith('REVISAO_VEREDITO_SEM_RV: O1') for x in RT.conferir_assertividade(txt, ACHADOS)))
        txt = bloco('O1', veredito='ajustar (RV-A3)') + '\n\n' + bloco('R1') + '\n\n' + bloco('R2')
        self.assertEqual(RT.conferir_assertividade(txt, ACHADOS), [])

    def test_sem_reprovacao_nao_cria_obrigacao(self):
        cli = Path(tempfile.mkdtemp()) / 'NOVA - 1'
        (cli / '2. Diagnóstico' / '.scratch' / 'diagnostico' / 'issues').mkdir(parents=True)
        tr = T.Tracker(str(cli))
        self.assertEqual(RT.reprovacoes(tr), [])
        shutil.rmtree(cli.parent, ignore_errors=True)


@unittest.skipUnless(TEM_112 or HOMOLOGACAO, 'caso de referência indisponível (não homologado)')
class TestBonella112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not TEM_112 or not (PAC_REPROVADO / 'achados.json').is_file():
            raise AssertionError('HOMOLOGAÇÃO: a 112 e o pacote reprovado são obrigatórios')
        cls.cli = _copia_112()
        cls.tr = T.Tracker(str(cls.cli))
        cls.reg = json.loads((PAC_REPROVADO / 'achados.json').read_text(encoding='utf-8'))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.cli.parent, ignore_errors=True)

    def test_revisao_da_entrega_reprovada_nao_passaria(self):
        """A revisão (92) da execução reprovada não examinou os achados nas dez dimensões: o aceite novo recusa."""
        txt = (R112 / 'revisao.md').read_text(encoding='utf-8') if (R112 / 'revisao.md').is_file() else ''
        f = RT.conferir_assertividade(txt, self.reg['achados'])
        self.assertTrue(any(x.startswith('REVISAO_ACHADO_SEM_EXAME: R14_CAFE') for x in f), f[:3])

    def test_reprovacao_registrada_vira_ponto_da_frente_dona(self):
        RT.reprovar(self.tr, PAC_REPROVADO, 'memória de cálculo ausente e premissas não reconciliadas', por='Diego')
        ids = {p['id'] for p in INS.pontos(self.tr, '14')}
        self.assertTrue({'REPROV1-R14_CAFE', 'REPROV1-O14A'} <= ids, sorted(ids)[:12])
        self.assertTrue(any(f.startswith('DEVOLUCAO_SEM_TRATAMENTO: REPROV1-R14_CAFE') for f in INS.conferir(self.tr, '14')))

    def test_valor_mantido_sem_justificativa_reprova(self):
        RT.reprovar(self.tr, PAC_REPROVADO, 'memória de cálculo ausente', por='Diego')
        nn, aid = '24', 'R24_F100'
        teste = self.tr.saida(nn) / '_teste'
        teste.mkdir(parents=True, exist_ok=True)
        ant = next(a for a in self.reg['achados'] if a['id'] == aid)
        (teste / 'achados.json').write_text(json.dumps({'achados': [ant]}), encoding='utf-8')     # mesmo valor e classe
        x, p = next((x, p) for x in INS.vigentes(self.tr, nn) for p in x['pontos'] if p['id'] == f'REPROV1-{aid}')
        (self.tr.saida(nn) / 'ev.md').write_text(f'{p["id"]} {aid}: R$ 2.734.774,40 reconferido no F100 (C170)', encoding='utf-8')
        trat = {p['id']: {'assinatura': x['sha256'][:12], 'estado': 'acatado', 'evidencia': ['ev.md'],
                          'resposta': f'{aid}: reconferi o F100 de 12/2024 linha a linha, R$ 2.734.774,40, natureza 13.'}}
        (self.tr.saida(nn) / 'tratamento.json').write_text(json.dumps(trat, ensure_ascii=False), encoding='utf-8')
        try:
            self.assertTrue(any(f.startswith(f'REPROVACAO_MANTIDA_SEM_JUSTIFICATIVA: REPROV1-{aid}')
                                for f in INS.conferir(self.tr, nn)))
            trat[p['id']]['manutencao'] = ('O valor se mantém porque o mérito do F100 natureza 13 continua sem prova de '
                                           'insumo: 1.533 linhas de despesa administrativa (contas 4.1.1), Lei 10.833, art. 3º.')
            (self.tr.saida(nn) / 'tratamento.json').write_text(json.dumps(trat, ensure_ascii=False), encoding='utf-8')
            self.assertFalse(any(f.startswith(f'REPROVACAO_MANTIDA_SEM_JUSTIFICATIVA: REPROV1-{aid}')
                                 for f in INS.conferir(self.tr, nn)))
        finally:
            shutil.rmtree(teste, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
