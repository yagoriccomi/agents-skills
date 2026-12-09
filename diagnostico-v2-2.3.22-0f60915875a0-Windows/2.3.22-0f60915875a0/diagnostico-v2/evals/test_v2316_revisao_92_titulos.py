"""caso de referência (execução integrada da 2.3.16): o revisor de Regras escreveu "## Plano" e "## Assertividade" dentro do
próprio arquivo; no revisao.md, o RV-R1 dele passou a contar como de Assertividade e o 92 reprovou por id repetido,
relançando os três revisores. Os títulos de dentro de cada eixo descem de nível; só "## <eixo>" delimita o eixo."""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
sys.path.insert(0, str(AQUI))
import tickets as T  # noqa: E402
import supervisor as S  # noqa: E402
from test_supervisor import Base, opts  # noqa: E402

REGRAS = """# Revisão — Regras

## Regras
- RV-R1 [Alto] PG_MULTA × T19_PG — mesmos DARF nos dois itens.

## Plano
- RV-R2 [Médio] estratégia sem prazo.

## Assertividade
- RV-R1 [Alto] total inclui PG_MULTA, que se sobrepõe ao T19_PG.
"""


class TestTitulosDosEixos(Base):
    def test_titulos_internos_nao_mudam_o_eixo(self):
        s92 = self.tr.saida('92')
        s92.mkdir(parents=True, exist_ok=True)
        (s92 / 'Regras.md').write_text(REGRAS, encoding='utf-8')
        (s92 / 'Plano.md').write_text('# Plano\n\n- RV-P1 [Baixo] ok\n', encoding='utf-8')
        (s92 / 'Assertividade.md').write_text('# Assertividade\n\n- RV-A1 [Médio] premissa\n', encoding='utf-8')
        sup = S.Supervisor(self.cli, opts())
        sup.est = S.Estado(self.tr)
        sup.fechar = lambda nn, r=None: []
        sup.revisao_92()
        txt = (self.tr.raiz / 'revisao.md').read_text(encoding='utf-8')
        self.assertEqual(T._checar_rv_unicos(txt), [])
        eixos = dict((n, e) for e, n in T._rvs_por_eixo(txt))
        self.assertEqual(eixos['RV-R1'], 'Regras')
        self.assertEqual(eixos['RV-A1'], 'Assertividade')
        self.assertEqual([l for l in txt.splitlines() if l.startswith('## ')], ['## Regras', '## Plano', '## Assertividade'])


if __name__ == '__main__':
    unittest.main()
