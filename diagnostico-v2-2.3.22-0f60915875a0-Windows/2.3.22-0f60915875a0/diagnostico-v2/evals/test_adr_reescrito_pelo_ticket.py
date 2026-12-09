"""ADR que é a própria saída do ticket: o worker reescreve o ADR, o hash muda e a resposta não pode virar desatualizada."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import instrucoes as INS


class TR:
    def __init__(self, d): self.d = d
    def saida(self, nn): return self.d


def _conferir(evidencia):
    d = Path(tempfile.mkdtemp())
    x = {'id': 'ADR0007', 'tipo': 'adr', 'origem': 'docs/adr/0007-regime.md', 'sha256': 'b' * 64, 'substituida_por': None,
         'pontos': [{'id': 'ADR0007', 'achado': None, 'texto': '0007 cita este ticket'}]}
    (d / 'tratamento.json').write_text(json.dumps({'ADR0007': {
        'assinatura': 'a' * 12, 'estado': 'acatado', 'evidencia': evidencia,
        'resposta': 'Li 0110.parquet: COD_INC_TRIB=1 em 59 competências; M600 2025 = 235.845,56.'}}), encoding='utf-8')
    orig = INS.vigentes, INS._historico, INS._ids_do_ticket, INS._evidencias, INS._menciona
    INS.vigentes = lambda tr, nn: [x]
    INS._historico = lambda tr, nn: {'ADR0007': ['a' * 64]}
    INS._ids_do_ticket = lambda tr, nn: set()
    INS._evidencias = lambda tr, nn, r, o: (list(r.get('evidencia') or []), [])
    INS._menciona = lambda *a: True
    try:
        return INS.conferir(TR(d), '05')
    finally:
        INS.vigentes, INS._historico, INS._ids_do_ticket, INS._evidencias, INS._menciona = orig


def test_adr_reescrito_pelo_proprio_ticket_nao_fica_desatualizado():
    assert _conferir(['docs/adr/0007-regime.md', '_base/sped/0110.parquet']) == []


def test_adr_mudado_por_terceiro_segue_desatualizado():
    assert any(f.startswith('DEVOLUCAO_RESPOSTA_DESATUALIZADA') for f in _conferir(['_base/sped/0110.parquet']))
