"""Conferência obrigatória da avaliação do ISS (exclusão do ISS da base do PIS/COFINS).

Uso:  python validar_iss.py "<pasta do cliente>"      (saída 0 = sem falhas; 1 = falhas)

Roda dentro de `diagnosticar.py` (antes de gravar a versão), de `apresentar.py` (retomada de versão antiga) e de
`conferir_evidencia.ps1` (antes de emitir "RESULTADO: 0 falha(s)"). Acusa a omissão quando:
  - não há `iss_avaliacao.json` na pasta do cliente;
  - a avaliação foi feita sobre outra escrituração (EFD mudou/chegou depois): avaliação desatualizada;
  - alguma competência da EFD-Contribuições não tem resultado rastreável;
  - o resultado não traz a justificativa, o dado faltante ou os valores que o tipo exige;
  - há receita de serviços e todas as competências foram marcadas como inaplicáveis.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from iss_base import caminho_avaliacao, efd_validas, impressao_digital

RESULTADOS = ('APURADO', 'SEM_EFEITO_JUSTIFICADO', 'INAPLICAVEL_FUNDAMENTADO', 'PENDENTE')
AJUDA = 'Execute: python scripts/iss_base.py "<pasta do cliente>" (e revise o resultado por competência).'


def validar(raiz):
    raiz = Path(raiz)
    falhas = []
    arq = caminho_avaliacao(raiz)
    if not arq.is_file():
        return [f'ISS-OMITIDA: não há registro de avaliação do ISS ({arq.name}). A exclusão do ISS da base do PIS/COFINS '
                f'precisa ser avaliada em toda rodada. {AJUDA}']
    try:
        dados = json.loads(arq.read_text(encoding='utf-8-sig'))
    except ValueError as erro:
        return [f'ISS-INVALIDA: {arq.name} ilegível ({erro}). {AJUDA}']
    efd = efd_validas(raiz)
    if dados.get('entradas_hash') != impressao_digital(efd):
        falhas.append('ISS-DESATUALIZADA: a avaliação foi feita sobre outra escrituração (EFD-Contribuições mudou ou foi acrescentada). '
                      f'Refaça a avaliação. {AJUDA}')
    por_comp = {p.get('competencia'): p for p in dados.get('periodos', [])}
    for comp in efd:
        chave = f'{comp[:4]}-{comp[4:]}'
        p = por_comp.get(chave)
        if p is None:
            falhas.append(f'ISS-SEM-RESULTADO: competência {chave} sem resultado da avaliação do ISS.')
            continue
        r = p.get('resultado')
        if r not in RESULTADOS:
            falhas.append(f'ISS-RESULTADO-INVALIDO: {chave}: resultado "{r}" não é um dos permitidos ({", ".join(RESULTADOS)}).')
        elif r == 'PENDENTE' and not (p.get('dado_faltante') or '').strip():
            falhas.append(f'ISS-PENDENCIA-SEM-DADO: {chave}: pendência sem indicar o dado que falta.')
        elif r in ('SEM_EFEITO_JUSTIFICADO', 'INAPLICAVEL_FUNDAMENTADO') and not (p.get('justificativa') or '').strip():
            falhas.append(f'ISS-SEM-FUNDAMENTO: {chave}: {r} sem justificativa.')
        elif r == 'APURADO' and p.get('efeito_total') is None:
            falhas.append(f'ISS-APURADO-SEM-VALOR: {chave}: resultado apurado sem valor.')
    extras = set(por_comp) - {f'{c[:4]}-{c[4:]}' for c in efd}
    if extras:
        falhas.append(f'ISS-COMPETENCIA-ESTRANHA: resultados de competências sem EFD na pasta: {sorted(extras)[:5]}.')
    rs = dados.get('receita_servicos', {})
    if rs.get('detectada') and efd and all(p.get('resultado') == 'INAPLICAVEL_FUNDAMENTADO' for p in por_comp.values()):
        falhas.append('ISS-INCONSISTENTE: há receita de serviços, mas todas as competências foram marcadas como inaplicáveis.')
    if not efd:
        # Sem EFD não há como avaliar por competência: só vale o registro explícito de inaplicabilidade fundamentada.
        if not (dados.get('inaplicabilidade') or '').strip():
            falhas.append('ISS-SEM-EFD: sem EFD-Contribuições na pasta; registre "inaplicabilidade" fundamentada ou colete a EFD.')
    return falhas


def main(pasta):
    falhas = validar(pasta)
    for f in falhas:
        print('FALHA ' + f)
    print(f'RESULTADO ISS: {len(falhas)} falha(s)')
    return 1 if falhas else 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError as erro:
        # D4 (F0): erro recuperável. Saída sem reconfigure: o texto pode perder acentos, mas o resultado do
        # portão é o código de saída (0/1), que não depende da codificação. Avisa em vez de calar.
        print(f'[AVISO] saída sem UTF-8 ({erro})', file=sys.stderr)
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
