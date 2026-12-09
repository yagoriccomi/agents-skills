"""Aceite da reescrita depende dos bytes presentes no registro do tratamento."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import instrucoes as INS
from tickets import Tracker


def test_registro_da_reescrita(tmp_path):
    tr = Tracker(tmp_path)
    origem = 'docs/adr/0007-regime.md'
    adr = tr.raiz.parent.parent / origem
    adr.parent.mkdir(parents=True)
    adr.write_bytes(b'# Ticket 05\nOriginal\n')
    x, = INS.vigentes(tr, '05')
    INS.registrar_entrega(tr, ['05'], 'teste', [dict(x, ticket='05', pontos=['ADR0007'])], 'ADR0007')
    adr.write_bytes(b'# Ticket 05\nDecisao registrada\n')
    (tr.saida('05') / 'memoria.txt').write_text('ADR0007: 59 competencias')
    respostas = {'ADR0007': {'assinatura': x['sha256'][:12], 'estado': 'acatado',
                 'resposta': 'Conferi o registro 0110 nas 59 competencias da memoria fiscal.',
                 'evidencia': [origem, 'memoria.txt']}}
    INS.registrar_tratamento(tr, '05', respostas)
    assert INS.conferir(tr, '05') == []
    adr.write_bytes(adr.read_bytes().replace(b'\n', b'\r\n'))
    assert any('DEVOLUCAO_RESPOSTA_DESATUALIZADA' in f for f in INS.conferir(tr, '05'))
    legado = tr.saida('05') / 'tratamento.json'
    legado.write_text(json.dumps(respostas), encoding='utf-8')
    assert any('novo registro' in f for f in INS.conferir(tr, '05'))
    adr.write_bytes(b'# Ticket 05\nOriginal\n')
    assert INS.conferir(tr, '05') == []
