"""CLIENTE_906 449, 10/12/2026: o agente do 91 gravou devolver.json no caminho fixo do despacho e criou um segundo tracker
(o real fica em `_Análise das consultas`); e a cópia do 079 no pacote passava de 260 caracteres (WinError 3)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import diagnosticar as D  # noqa: E402
import supervisor as S  # noqa: E402
from tickets import Tracker  # noqa: E402


def test_pedido_aponta_o_tracker_real(tmp_path):
    tr = Tracker(tmp_path)
    (tr.raiz / 'issues').mkdir(parents=True)
    (tr.raiz / 'issues' / '91-fechar.md').write_text('# 91 · Fechar\n\n**Status:** claimed\n', encoding='utf-8')
    texto = S.pedido(tr, ['91'], 'executor')
    assert f'{tr.raiz}\\saidas\\NN\\devolver.json' in texto
    assert '2. Diagnóstico\\.scratch\\diagnostico' not in texto


def test_destino_curto_respeita_o_limite():
    pasta = 'C:\\' + 'p' * 180
    nome = '079 - CLIENTE_906 - ECF - K030, K155, K156 - Detalhe Saldos Contábeis e Mapeamento Referencial.xlsx'
    d = D.destino_curto(pasta, nome)
    assert len(str(d)) <= 259 and d.suffix == '.xlsx' and d.name.startswith('079 - CLIENTE_906')
    assert D.destino_curto('C:\\x', nome).name == nome
