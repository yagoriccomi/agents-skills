"""Sumário e evidências do pacote final pelo fluxo oficial (2.2.13) — o passo determinístico do ticket 98.

1. pacote final: o último com revisão independente (encerramento.pacote_final);
2. modelo: modelos.resolver — o da pasta do cliente quando serve; ausente, o oficial central do escritório com evidência
   (sem evidência do escritório: para aqui, com o motivo, sem inventar modelo nem escolher escritório);
3. layout: layout_auto.montar sobre o registro do pacote (grade, evidências, frentes fora da grade/quadro de pendentes),
   gravado em saidas/98/layout.json; o arquivo montado vai para saidas/98/papeis/;
4. montador do formato: Pool -> montar-sumario-evidencias/apresentar.py; SK -> apresentar.py desta skill;
5. imprime JSON com o arquivo montado, o modelo usado e as pendências externas do modelo.

Não envia nada ao cliente. Uso: python sumario_pacote.py "<cliente>"
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RX_EVIDENCIA = re.compile(r'Evid\S{1,3}ncia(?: reaberta)? ([A-Za-z][A-Za-z0-9_]*)\s*:\s*([-\d.,E]+)\s*!=\s*([-\d.,E]+)')
sys.path.insert(0, str(AQUI))


def _ler(p: Path, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def montar(cliente) -> dict:
    import encerramento
    import layout_auto
    import modelos
    raiz = Path(cliente).resolve()
    an = raiz / '2. Diagnóstico' / '_Análise das consultas'
    pacote = encerramento.pacote_final(an)
    if pacote is None:
        return {'ok': False, 'erro': 'nenhum pacote final com revisão independente'}
    mod = modelos.resolver(raiz)
    if not mod.get('arquivo'):
        return {'ok': False, 'erro': mod.get('motivo'), 'modelo': mod}
    registro = _ler(pacote / 'achados.json', {})
    __import__('comunicacao').carregar_executivo(raiz)      # textos executivos de empresa já diagnosticada
    econ = _ler(pacote / 'carteira.json')
    from arquivos_producao import tracker
    saida = tracker(raiz / '2. Diagnóstico') / 'saidas' / '98'
    destino = saida / 'papeis' / Path(mod['arquivo']).name
    destino.parent.mkdir(parents=True, exist_ok=True)
    status = {a['id']: a.get('status') for a in registro.get('achados') or []}
    excluir = {}                            # estimada cuja evidência não confere no Excel: fora da grade, com o motivo
    arq_layout = saida / 'layout.json'
    apres = (layout_auto.POOL_SCRIPTS / 'apresentar.py') if mod['formato'] == 'Pool' else AQUI / 'apresentar.py'
    pasta = an / 'Execucoes PF' / 'apresentacoes' / pacote.name
    tentativas = 0
    while True:
        try:
            layout = layout_auto.montar(registro, raiz, mod['formato'], Path(mod['arquivo']), destino, econ,
                                        layout_auto.layout_do_cliente(raiz), pacote=pacote, excluir=excluir)
        except ValueError as erro:         # contrato da frente dona (Rótulo, evidência): volta ao ticket dono
            return {'ok': False, 'pacote': pacote.name, 'formato': mod['formato'], 'modelo': mod['arquivo'],
                    'erro': str(erro)}
        arq_layout.write_text(json.dumps(layout, ensure_ascii=False, indent=1), encoding='utf-8')
        # 2.2.13 (460): o Excel rejeita chamada COM de forma intermitente (0x80010001, 2 em 4 montagens medidas);
        # é falha de ambiente, não de contrato: até 3 tentativas. Outro erro não se repete.
        tentativas += 1
        p = subprocess.run([sys.executable, '-X', 'utf8', '-I', str(apres), str(pacote), str(arq_layout)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env=dict(os.environ, DIAGNOSTICO_SCRIPTS=str(AQUI)))   # 2.3.3: o montador usa esta v2
        estado = {}
        ests = sorted(pasta.glob('*/estado.json'), key=lambda x: x.stat().st_mtime)
        if ests:
            estado = _ler(ests[-1], {}) or {}
        ok = p.returncode == 0 and estado.get('estado') == 'concluída' and Path(estado.get('arquivo') or '').is_file()
        log = ests[-1].parent / 'montagem.log' if ests else None
        texto = (log.read_text(encoding='utf-8', errors='replace') if log and log.is_file() else '') + (p.stderr or '')
        if ok or tentativas >= 3 + len(excluir):
            break
        # 2.2.13 (454): a evidência de uma ESTIMADA não confere no Excel (célula × valor do achado). Não derruba o
        # Sumário inteiro nem se fabrica outra evidência: a estimada fica fora da grade, preservada com valor,
        # metodologia e este motivo. Aprovado não: a falha volta à frente dona.
        m = RX_EVIDENCIA.search(texto)
        if m and status.get(m[1]) not in (None, 'aprovado') and m[1] not in excluir:
            excluir[m[1]] = (f'A evidência registrada não confere na planilha (a célula dá {m[2]}, o valor estimado é '
                             f'{m[3]}): validar a memória de cálculo com a frente; fora do total confirmado')
            continue
        if not re.search(r'0x80010001|0x8001010A|RPC_E_CALL_REJECTED', texto):
            break
    if not ok and ests:                     # o log do Excel diz qual evidência falhou (achado e frente dona)
        log = ests[-1].parent / 'montagem.log'
        if log.is_file():
            estado['erro'] = (estado.get('erro') or '') + ' | montagem.log: ' + \
                log.read_text(encoding='utf-8', errors='replace')[-800:]
    return {'ok': ok, 'pacote': pacote.name, 'formato': mod['formato'], 'modelo_origem': mod.get('origem'),
            'escritorio': mod.get('escritorio'), 'modelo': mod['arquivo'], 'arquivo': estado.get('arquivo'),
            'layout': str(arq_layout), 'linhas_grade': len(layout.get('linhas') or []),
            'fora_da_grade': len(layout.get('frentes_fora_da_grade') or []),
            'pendencias_modelo': mod.get('pendencias') or [],
            'estimadas_fora_por_evidencia': excluir,
            **({} if ok else {'erro': (estado.get('erro') or '') + ' ' + (p.stderr or p.stdout)[-1500:]})}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = montar(sys.argv[1])
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(0 if r.get('ok') else 2)
