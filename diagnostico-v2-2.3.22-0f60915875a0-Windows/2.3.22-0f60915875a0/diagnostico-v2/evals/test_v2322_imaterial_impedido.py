"""Achado juridicamente impedido não cai na regra dos R$ 3.000: a tese obrigatória exige registrá-lo "mesmo imaterial"
e ele fica fora dos totais. Na CLIENTE_906 449, o O12M (frete monofásico, Tema 1.093, R$ 1.307,81) reprovava nos dois
controles ao mesmo tempo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import tickets as T  # noqa: E402

FONTE = '''
def recortes(ctx):
    ctx.registrar(id='O12M', tipo='Oportunidade', bloco_m={{'nota': 'x'}},
                  apresentacao={{'faixa': [0.0, 1307.81]{extra}}})
'''
CARTEIRA = {'carteira': {'O12M': {'perspectiva': 'x'}}}


def _imaterial(extra):
    return [f for f in T._checar_recortes('12', FONTE.format(extra=extra), CARTEIRA) if 'imaterial' in f]


def test_impedido_passa_e_comum_continua_reprovando():
    assert _imaterial(", 'impedimento': {'precedente': 'Tema 1.093'}") == []
    assert len(_imaterial('')) == 1
