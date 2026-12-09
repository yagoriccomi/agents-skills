"""P1-27 (2.3.16, caso de referência 2.3.15, 29/11): o revisor do Plano numerou RV-P1 e RV-P2 três vezes cada (um por frente).
O verificador do 93, sem id único, gravou chaves qualificadas ("Plano RV-P1", "RV-P1-H25"); o aceite do 93 aceita a
chave qualificada pelo eixo, mas `registrar_revisao` buscava só o id exato, marcava o RV como pendente e o
conferir_entrega do 98 acusava REVISAO-ALTA-SEM-TRATAMENTO. Duas causas, duas correções: o revisao.md sai com id único
dentro de cada eixo (renumeração só de formato, como a letra do eixo) e o registro usa a mesma chave do aceite do 93."""
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
from test_supervisor import Base, opts  # noqa: E402

PLANO = """# Plano

### Frente 21
- RV-P1 [Alto] H25 / frente 21 — hipótese sem fonte.
- RV-P2 [Médio] H26 / frente 21 — prazo ausente.

### Frente 22
- RV-P1 [Alto] H31 / frente 22 — consulta não lida.

### Frente 23
- RV-P1 [Médio] H40 / frente 23 — sem limitação registrada.
"""


class TestRvRepetido(Base):
    def test_id_repetido_no_mesmo_eixo_vira_id_unico(self):
        s92 = self.tr.saida('92')
        s92.mkdir(parents=True, exist_ok=True)
        (s92 / 'Regras.md').write_text('# Regras\n\n- RV-R1 [Médio] regra\n', encoding='utf-8')
        (s92 / 'Plano.md').write_text(PLANO, encoding='utf-8')
        (s92 / 'Assertividade.md').write_text('# Assertividade\n\n- RV-A1 [Médio] premissa\n', encoding='utf-8')
        sup = S.Supervisor(self.cli, opts())
        sup.est = S.Estado(self.tr)
        sup.fechar = lambda nn, r=None: []
        sup.revisao_92()
        txt = (self.tr.raiz / 'revisao.md').read_text(encoding='utf-8')
        plano = [(e, n) for e, n in T._rvs_por_eixo(txt) if e == 'Plano']
        self.assertEqual(len(plano), 4, txt)                      # os quatro apontamentos continuam, cada um com id próprio
        self.assertIn('RV-P1 [Alto] H25', txt)                    # o primeiro mantém o id
        self.assertIn('RV-P3 [Alto] H31', txt)
        self.assertIn('RV-P4 [Médio] H40', txt)
        self.assertEqual(T._checar_rv_unicos(txt), [])

    def test_letra_de_outro_eixo_nao_colide_com_id_existente(self):
        # 449 e 453 reais: o revisor do Plano escreveu RV-P1..P2 e RV-A1; trocar só a letra fazia o RV-A1 virar RV-P1
        plano = ('# Plano\n- RV-P1 [Alto] H9 / ticket 11 — sem fonte\n- RV-P2 [Alto] H10 — o mesmo defeito do RV-P1\n'
                 '- RV-A1 [Médio] Ponto LC224 — tese controvertida (ver RV-A1)\n')
        out = S._normalizar_ids(plano, 'P')
        self.assertIn('RV-P1 [Alto] H9', out)
        self.assertIn('RV-P2 [Alto] H10 — o mesmo defeito do RV-P1', out)
        self.assertIn('RV-P3 [Médio] Ponto LC224 — tese controvertida (ver RV-P3)', out)
        self.assertEqual(T._checar_rv_unicos('## Plano\n' + out), [])

    def test_registro_aceita_a_chave_qualificada_pelo_eixo_como_o_aceite_do_93(self):
        v = self.tr.an / 'Execucoes PF' / 'diagnosticos' / '20261129T000000Z-x'
        v.mkdir(parents=True)
        (v / 'achados.json').write_text('{}', encoding='utf-8')
        (self.tr.raiz / 'revisao.md').write_text('## Plano\n- RV-P1 [Alto] H25 / frente 21 — sem fonte\n\n'
                                                 '## Assertividade\n- RV-A1 [Alto] prazo fora\n', encoding='utf-8')
        self.tr.saida('93').mkdir(parents=True, exist_ok=True)
        import auditoria_pareto as AP
        def prova(codigo):
            tr_local = self.tr
            rv = AP.apontamentos(tr_local)[codigo]
            fontes = [str(tr_local.raiz / 'revisao.md')]
            hashes = AP._dependencias_rv(tr_local, [], fontes)
            return dict(rv_sha=rv['rv_sha'], fontes=fontes, hashes=hashes, vinculo=AP._vinculo(rv, hashes))
        (self.tr.saida('93') / 'verificacao.json').write_text(json.dumps({'verificador': 'aud', 'itens': {
            'Plano RV-P1': {**prova('RV-P1'), 'estado': 'resolvido', 'evidencia': 'saidas/21/resumo.md'},
            'Assertividade:RV-A1': {**prova('RV-A1'), 'estado': 'resolvido', 'evidencia': 'e-mail linha 10'}}}), encoding='utf-8')
        r = json.loads(S.registrar_revisao(self.tr).read_text(encoding='utf-8'))
        self.assertEqual([(a['id'], a['tratamento']) for a in r['apontamentos']],
                         [('RV-P1', 'corrigido'), ('RV-A1', 'corrigido')])


if __name__ == '__main__':
    unittest.main()
