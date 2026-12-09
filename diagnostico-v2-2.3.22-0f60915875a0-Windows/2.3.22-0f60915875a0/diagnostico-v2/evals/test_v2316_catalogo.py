"""Catálogo de regras (29/11/2026): identificadores únicos, em sequência, e campos obrigatórios em toda regra."""
import json
import unittest
from pathlib import Path

CAT = Path(__file__).resolve().parent.parent / 'conhecimento' / 'catalogo_regras.json'
CAMPOS = ('id', 'titulo', 'categoria', 'problema', 'fundamentacao', 'vigencia', 'requisitos', 'excecoes', 'fontes',
          'metodologia', 'exemplos', 'testes', 'limitacoes', 'maturidade', 'implementacao')


class TestCatalogo(unittest.TestCase):
    def test_ids_unicos_e_em_sequencia(self):
        cat = json.loads(CAT.read_text(encoding='utf-8'))
        ids = [r['id'] for r in cat['regras']]
        self.assertEqual(len(ids), len(set(ids)), 'id repetido no catálogo')
        nums = [int(i[1:]) for i in ids]
        self.assertEqual(nums, sorted(nums), 'numeração fora de ordem')
        reservados = {k for k in cat.get('reservados', {}) if not k.startswith('_')}
        self.assertFalse(reservados & set(ids), 'número reservado reutilizado')
        self.assertEqual(set(range(1, max(nums) + 1)) - set(nums), {int(k[1:]) for k in reservados}, 'lacuna sem reserva')

    def test_campos_obrigatorios_nas_regras_novas(self):
        for r in json.loads(CAT.read_text(encoding='utf-8'))['regras']:
            if int(r['id'][1:]) >= 25:
                faltam = [k for k in CAMPOS if not r.get(k)]
                self.assertEqual(faltam, [], r['id'])


if __name__ == '__main__':
    unittest.main()
