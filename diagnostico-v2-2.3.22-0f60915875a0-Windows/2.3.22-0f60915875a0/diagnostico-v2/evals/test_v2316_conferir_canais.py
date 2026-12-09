"""P1-31 (regra do Diego, 29/11/2026): conferência item a item entre o Painel Final, o Sumário, as abas de evidência,
o e-mail e as listas de documentos; não só totais. Nenhuma estimada mantida desaparece da entrega."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import conferir_canais as CC  # noqa: E402


def item(i, tipo, titulo, valor, classe, natureza='pacificado', sobre=()):
    return {'id': i, 'tipo': tipo, 'titulo': titulo, 'natureza': natureza, 'achados': [i], 'sobreposicao': list(sobre),
            'executivo': {'titulo': titulo, 'situacao': 'A empresa fez x.', 'recomendacao': 'Vamos fazer y.'},
            'parcelas': [{'id': i + '-1', 'valor': valor, 'classe': classe}],
            'pendencias': [{'documento': 'XML das notas de ' + titulo, 'parcelas': [i + '-1']}] if classe == 'estimada' else []}


CART = {'itens': [item('O1', 'Oportunidade', 'Saldo negativo de 2025', 1000.0, 'confirmada'),
                  item('O2', 'Oportunidade', 'Crédito sobre insumos da fábrica', 2500.5, 'estimada', sobre=['O3']),
                  item('O3', 'Oportunidade', 'Crédito sobre diesel da frota', 800.0, 'estimada')]}


class TestConferirCanais(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def _sumario(self, linhas):
        import openpyxl
        from openpyxl.workbook.defined_name import DefinedName
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Grade'
        for n, (i, valor, classe) in enumerate(linhas, 6):
            ws.cell(n, 2, 'item ' + i)
            ws.cell(n, 8, valor)
            ws.cell(n, 9, classe)
            ev = wb.create_sheet('Ev_' + i)
            ev['C6'] = valor
            for r, (k, v) in enumerate((('Valor estimado', 'R$ x'), ('Memória de cálculo', 'nesta aba'),
                                        ('Por que ainda não está confirmada', 'falta x'),
                                        ('Documentos específicos', 'XML'),
                                        ('O que faremos ao receber os documentos', 'conferir')), 1):
                ev.cell(r, 5, k)
                ev.cell(r, 6, v)
            wb.defined_names['Linha_' + i] = DefinedName('Linha_' + i, attr_text=f"'Grade'!$A${n}:$J${n}")
            wb.defined_names['Achado_' + i] = DefinedName('Achado_' + i, attr_text=f"'Ev_{i}'!$C$6")
        arq = self.d / 'sumario.xlsx'
        wb.save(arq)
        return arq

    def _lista(self, docs):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(['Cartão', 'Documento'])
        for x in docs:
            ws.append(['t', x])
        arq = self.d / ('lista%d.xlsx' % len(list(self.d.iterdir())))
        wb.save(arq)
        return arq

    def _email(self, linhas):
        arq = self.d / 'email.md'
        arq.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
        return arq

    def _ok(self):
        s = self._sumario([('O1', 1000.0, 'Pacificado'), ('O2', 2500.5, 'Pacificado — estimada, fora do total'),
                           ('O3', 800.0, 'Pacificado — estimada, fora do total')])
        e = self._email(['- **Saldo negativo de 2025 — confirmado R$ 1.000,00.** Situação identificada: x.',
                         '- **Crédito sobre insumos da fábrica — estimativa de R$ 2.500,50.** Não somamos com o diesel.',
                         '- **Crédito sobre diesel da frota — estimativa de R$ 800,00.**'])
        docs = ['XML das notas de Crédito sobre insumos da fábrica', 'XML das notas de Crédito sobre diesel da frota']
        return s, e, self._lista(docs), self._lista(docs)

    def test_entrega_coerente_passa(self):
        s, e, l1, l2 = self._ok()
        f, _, itens = CC.conferir(CART, {}, sumario=s, email_md=e, lista=l1, lista_email=l2)
        self.assertEqual(f, [])
        self.assertEqual(len(itens), 6)          # três cartões em dois canais, conferidos um a um

    def test_estimada_mantida_nao_pode_sumir(self):
        _, e, l1, l2 = self._ok()
        s = self._sumario([('O1', 1000.0, 'Pacificado'), ('O2', 2500.5, 'Pacificado — estimada, fora do total')])
        f, _, _ = CC.conferir(CART, {}, sumario=s, email_md=e, lista=l1, lista_email=l2)
        self.assertTrue(any('CANAL-SUMARIO-AUSENTE: O3' in x and 'desapareceu' in x for x in f), f)

    def test_valor_classe_sobreposicao_e_documento(self):
        s = self._sumario([('O1', 1000.0, 'Pacificado'), ('O2', 2400.0, 'Pacificado'), ('O3', 800.0, 'estimada')])
        e = self._email(['- **Saldo negativo de 2025 — confirmado R$ 1.000,00.**',
                         '- **Crédito sobre insumos da fábrica — R$ 2.500,50.**',
                         '- **Crédito sobre diesel da frota — estimativa de R$ 800,00.**'])
        f, _, _ = CC.conferir(CART, {}, sumario=s, email_md=e, lista=self._lista([]), lista_email=None)
        txt = '\n'.join(f)
        self.assertIn('CANAL-SUMARIO-VALOR: O2', txt)
        self.assertIn('CANAL-SUMARIO-CLASSE: O2', txt)
        self.assertIn('CANAL-EMAIL-CLASSE: O2', txt)
        self.assertIn('CANAL-EMAIL-SOBREPOSICAO: O2', txt)
        self.assertIn('CANAL-DOCUMENTO-AUSENTE: sumario', txt)

    def test_decisao_comercial_por_canal(self):
        s, e, l1, l2 = self._ok()
        dec = {'decisoes': {'O3': {'estado': 'mantida', 'canais': {'email': False}}}}
        f, _, _ = CC.conferir(CART, dec, sumario=s, email_md=e, lista=l1, lista_email=self._lista(
            ['XML das notas de Crédito sobre insumos da fábrica']))
        self.assertTrue(any('CANAL-EMAIL-DESCARTADO: O3' in x for x in f), f)
        self.assertFalse(any('SUMARIO' in x for x in f), f)

    def test_item_sem_texto_executivo_reprova(self):
        cart = {'itens': [dict(CART['itens'][0], executivo=None)]}
        s = self._sumario([('O1', 1000.0, 'Pacificado')])
        e = self._email(['- **Saldo negativo de 2025 — confirmado R$ 1.000,00.**'])
        f, _, _ = CC.conferir(cart, {}, sumario=s, email_md=e)
        self.assertTrue(any('CANAL-SEM-EXECUTIVO: O1' in x for x in f), f)


if __name__ == '__main__':
    unittest.main()
