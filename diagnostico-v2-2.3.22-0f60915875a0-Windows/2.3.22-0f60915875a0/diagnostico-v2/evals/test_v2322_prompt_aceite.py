"""O worker Claude só tem Bash(python *): o pedido manda rodar o aceite com `python` e caminho absoluto, sem `cd`.
Na CLIENTE_906 449, `cd ... && python tickets.py aceite` era negado e os tickets 12, 19 e 24 esgotaram 8 tentativas
sem o worker ver a reprovação."""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import supervisor as S  # noqa: E402
from tickets import Tracker  # noqa: E402

ACEITE = f'`python "{AQUI.parent / "scripts" / "tickets.py"}" aceite . NN`'


def test_despacho_e_retomada_trazem_aceite_sem_cd(tmp_path):
    retomada = S.prompt_de(Tracker(tmp_path), ['05'], 'executor', retomar_sessao='sessao',
                           orientacao='O que falta:\n  - x')
    for prompt in (S.MODO_PROCESSO, retomada):          # MODO_PROCESSO abre todo despacho completo (pedido())
        assert ACEITE in prompt
        assert 'sem `cd`, `&&`, `;` ou `|`' in prompt
