"""Autoteste da avaliação do ISS pelo caminho de produção (iss_base.py, validar_iss.py, diagnosticar.py, apresentar.py, conferir_evidencia.ps1).

Uso:  python -I _selftest_iss.py        (cria uma empresa sintética em pasta temporária; não toca em dado de cliente)

Cenários: (1) nota mista CST 01/06; (2) competência com VL_ISS vazio e ISS na DRE; (3) retomada de rodada antiga
(EFD nova depois da avaliação; versão do diagnóstico anterior à regra); (4) teste decisivo: remove o registro de avaliação
do ISS, mostra a falha do validador, restaura, roda de novo e confere que o resultado aparece uma única vez.
"""
from __future__ import annotations
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PY = sys.executable
FALHAS = []


def check(ok, texto):
    print(('OK   ' if ok else 'FALHA ') + texto)
    if not ok:
        FALHAS.append(texto)


def a100(cod, iss, num, cod_sit='00', ind_oper='1'):
    p = ['', 'A100', ind_oper, '0', cod, cod_sit, '', '', str(num), 'NFSE' + str(num), '01012026', '01012026', '1000,00', '0', '0,00',
         '0,00', '0,00', '0,00', '0,00', '0,00', '0,00', iss, '']
    return '|'.join(p)


def a170(n, valor, cst, ap, ac, bc=None):
    bc = valor if bc is None else bc
    p = ['', 'A170', str(n), 'S1', 'Servico', f'{valor:.2f}'.replace('.', ','), '0,00', '', '', cst, f'{bc:.2f}'.replace('.', ','), f'{ap:.2f}'.replace('.', ','),
         '0,00', cst, f'{bc:.2f}'.replace('.', ','), f'{ac:.2f}'.replace('.', ','), '0,00', '', '']
    return '|'.join(p)


def efd(pasta, comp, ts, tipo, linhas):
    nome = f'PISCOFINS_{comp}01_{comp}28_11111111000111_{tipo}_{ts}_ABC.txt'
    (pasta / nome).write_text('\n'.join(['|0000|', '|0150|T1|MUNICIPIO TESTE|'] + linhas + ['|9999|']) + '\n', encoding='latin-1')


def montar_cliente(raiz):
    rb = raiz / '1. Documentos' / 'ReceitaBX'
    rb.mkdir(parents=True)
    dg = raiz / '2. Diagnóstico'
    (dg / '_Análise das consultas').mkdir(parents=True)
    # Jan/2026: uma nota de CST único (ISS 50 sobre 1000, 5%) e uma nota mista CST 01 (600) + CST 06 (400) com ISS 50.
    efd(rb, '202601', '20260225000000', 'Original', [
        a100('T1', '50,00', 1), a170(1, 1000.0, '01', 0.65, 3.0),
        a100('T1', '50,00', 2), a170(1, 600.0, '01', 0.65, 3.0), a170(2, 400.0, '06', 0.0, 0.0)])
    # Fev/2026: VL_ISS vazio, CST 01 (1000). A DRE tem ISS no trimestre.
    efd(rb, '202602', '20260330000000', 'Original', [a100('T1', '', 3), a170(1, 1000.0, '01', 0.65, 3.0)])
    # Mar/2026: original e retificadora (vale a última); só CST 06 na retificadora.
    efd(rb, '202603', '20260429000000', 'Original', [a100('T1', '20,00', 4), a170(1, 800.0, '01', 0.65, 3.0)])
    efd(rb, '202603', '20260520000000', 'Retificadora', [a100('T1', '20,00', 4), a170(1, 800.0, '06', 0.0, 0.0)])
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Base'
    ws.append(['CNPJ', 'Data Inicial', 'Data Final', 'Período Apuração', 'Conta', 'Descrição Conta Societária', 'Vlr Saldo Final'])
    ws.append(['11111111000111', datetime.datetime(2026, 1, 1), datetime.datetime(2026, 3, 31), 'T1', '321010003', '  (-) ISS S/FATURAMENTO', 100.0])
    ws.append(['11111111000111', datetime.datetime(2026, 1, 1), datetime.datetime(2026, 3, 31), 'T1', '311010002', '  RECEITA DE SERVIÇOS', 5000.0])
    wb.save(dg / '082 - TESTE - DRE.xlsx')
    # consulta e recortes mínimos para o caminho de produção (diagnosticar.py)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Base'
    ws.append(['Período', 'Valor'])
    ws.append([datetime.datetime(2026, 1, 1), 100.0])
    wb.save(dg / '024 - TESTE - consulta.xlsx')
    (dg / '_Análise das consultas' / 'bloco_m.md').write_text('# Bloco M\n\nSem ajustes.\n', encoding='utf-8')
    (dg / '_Análise das consultas' / 'recortes.py').write_text(
        'def levantar(ctx):\n    df = ctx.consulta("C024")\n    ctx.registrar(id="O1", tipo="Oportunidade", consulta="C024", linhas=df,\n'
        '        filtros={"Período": "teste"}, exclusoes=[], calculo={"descricao": "soma", "valor_coluna": "Valor"},\n'
        '        bloco_m={"status": "conferido", "fonte": "2. Diagnóstico/_Análise das consultas/bloco_m.md"}, decisao="pendente",\n'
        '        pendencias=["teste"])\n', encoding='utf-8')
    spec = {'versao': 1, 'data_analise': '2026-11-15', 'cliente': 'EMPRESA SINTETICA', 'raiz_cliente': '.',
            'saida': '2. Diagnóstico/_Análise das consultas/montagem', 'recortes': '2. Diagnóstico/_Análise das consultas/recortes.py',
            'consultas': {'C024': {'arquivo': '2. Diagnóstico/024 - *.xlsx', 'aba_base': 'Base', 'coluna_periodo': 'Período'}},
            'arquivos_analise': ['2. Diagnóstico/_Análise das consultas/bloco_m.md']}
    (raiz / 'especificacao.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding='utf-8')


def roda(args, **kw):
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    return subprocess.run([PY, '-X', 'utf8', '-I'] + [str(a) for a in args], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, **kw)


def main(sem_excel=False):
    tmp = Path(tempfile.mkdtemp(prefix='iss_selftest_'))
    raiz = tmp / 'EMPRESA SINTETICA - 999'
    raiz.mkdir()
    try:
        montar_cliente(raiz)
        aval = raiz / '2. Diagnóstico' / '_Análise das consultas' / 'iss_avaliacao.json'
        spec = raiz / 'especificacao.json'
        print('== Cenário 0: sem avaliação, o validador acusa a omissão')
        r = roda([AQUI / 'validar_iss.py', raiz])
        print(r.stdout.strip())
        check(r.returncode == 1 and 'ISS-OMITIDA' in r.stdout, 'validador acusa ISS-OMITIDA quando não há registro')

        print('\n== Cenário 1 e 2: avaliação pelas notas')
        r = roda([AQUI / 'iss_base.py', raiz])
        print(r.stdout.strip())
        d = json.loads(aval.read_text(encoding='utf-8'))
        per = {p['competencia']: p for p in d['periodos']}
        jan, fev, mar = per['2026-01'], per['2026-02'], per['2026-03']
        # nota única: 50 × 0,65% = 0,325 e 50 × 3% = 1,50; nota mista: ISS rateado 50×600/1000 = 30 → 0,195 e 0,90 (estimado)
        check(abs(jan['efeito_pis'] - 0.33) < 0.011 and abs(jan['efeito_cofins'] - 1.5) < 0.011, f"nota de CST único: PIS {jan['efeito_pis']} e COFINS {jan['efeito_cofins']} (esperado 0,33 e 1,50)")
        check(jan['notas_mistas'] == 1 and abs(jan['estimado_rateio_pis'] - 0.2) < 0.011 and abs(jan['estimado_rateio_cofins'] - 0.9) < 0.011,
              f"nota mista CST 01/06: ISS rateado, estimado PIS {jan['estimado_rateio_pis']} e COFINS {jan['estimado_rateio_cofins']} (esperado 0,20 e 0,90)")
        check(jan['resultado'] == 'PENDENTE' and 'rateado' in jan['dado_faltante'], 'competência com nota mista fica PENDENTE com o critério do rateio exposto')
        check(fev['resultado'] == 'PENDENTE' and fev['notas_iss_vazio'] == 1 and 'VL_ISS vazio' in fev['dado_faltante'], 'VL_ISS vazio vira pendência com o dado faltante')
        check(fev['iss_dre_trimestre'] == 100.0, 'DRE 082 informa o ISS do trimestre como conferência (R$ 100,00)')
        check(fev['previa_iss_vazio_cofins'] > 0, f"pendência traz prévia pela alíquota implícita do tomador (COFINS {fev['previa_iss_vazio_cofins']})")
        check(mar['resultado'] == 'SEM_EFEITO_JUSTIFICADO' and mar['base_tributada'] == 0, 'vale a retificadora: 03/2026 só em CST 06 = sem efeito justificado')
        check(d['totais']['apurado_total'] == 0.0, 'pendências e estimativas ficam fora do total confirmado do lote')
        check(d['cenarios']['previa'] >= d['cenarios']['piso_iss_informado'] and d['cenarios']['teto_aliquota_maxima_5pct'] > 0, 'cenários piso/prévia/teto presentes')
        r = roda([AQUI / 'validar_iss.py', raiz])
        check(r.returncode == 0 and 'RESULTADO ISS: 0 falha(s)' in r.stdout, 'validador aceita a avaliação completa')

        print('\n== Cenário 3a: retomada — EFD nova chega depois da avaliação')
        efd(raiz / '1. Documentos' / 'ReceitaBX', '202604', '20260529000000', 'Original', [a100('T1', '10,00', 9), a170(1, 200.0, '01', 0.65, 3.0)])
        r = roda([AQUI / 'validar_iss.py', raiz])
        print(r.stdout.strip())
        check(r.returncode == 1 and 'ISS-DESATUALIZADA' in r.stdout and 'ISS-SEM-RESULTADO' in r.stdout, 'avaliação antiga reprovada: desatualizada e competência sem resultado')
        roda([AQUI / 'iss_base.py', raiz])
        r = roda([AQUI / 'validar_iss.py', raiz])
        check(r.returncode == 0, 'refeita a avaliação, o validador volta a aceitar')

        print('\n== Cenário 3b: retomada — versão do diagnóstico anterior à regra do ISS')
        antigo = raiz / '2. Diagnóstico' / '_Análise das consultas' / 'montagem' / 'diagnosticos' / '20260101T000000Z-antigo'
        antigo.mkdir(parents=True)
        (antigo / 'achados.json').write_text(json.dumps({'achados': [], 'totais': {}}), encoding='utf-8')
        import hashlib
        sha = hashlib.sha256((antigo / 'achados.json').read_bytes()).hexdigest()
        (antigo / 'diagnostico.json').write_text(json.dumps({'versao_analise': antigo.name, 'estado': 'concluído', 'registro_sha256': sha,
                                                              'raiz_cliente': str(raiz)}), encoding='utf-8')
        (raiz / 'layout.json').write_text('{}', encoding='utf-8')
        r = roda([AQUI / 'apresentar.py', antigo, raiz / 'layout.json'])
        print((r.stderr.strip().splitlines() or [''])[-1])
        check(r.returncode != 0 and 'ISS-OMITIDA' in r.stderr, 'apresentar.py recusa versão antiga sem avaliação do ISS')
        shutil.rmtree(antigo.parent)

        print('\n== Cenário 4 (decisivo): produção via diagnosticar.py')
        guarda = aval.read_text(encoding='utf-8')
        aval.unlink()
        r = roda([AQUI / 'diagnosticar.py', spec])
        msg = (r.stderr.strip().splitlines() or [''])[-1]
        print('Mensagem de erro:', msg[:300])
        check(r.returncode != 0 and 'Conferência ISS reprovada' in msg and 'ISS-OMITIDA' in msg, 'sem o registro do ISS, o diagnóstico NÃO é concluído e a mensagem aponta a omissão')
        vers = sorted((raiz / '2. Diagnóstico' / '_Análise das consultas' / 'montagem' / 'diagnosticos').glob('*'))
        estados = [json.loads((v / 'diagnostico.json').read_text(encoding='utf-8')).get('estado') for v in vers]
        check(estados == ['falhou'], f'a rodada reprovada fica registrada como "falhou": {estados}')
        r = roda([AQUI / 'validar_iss.py', raiz])
        print(r.stdout.strip())
        aval.write_text(guarda, encoding='utf-8')
        r = roda([AQUI / 'diagnosticar.py', spec])
        check(r.returncode == 0, 'restaurado o registro, o diagnóstico conclui')
        pacote = Path(r.stdout.strip().splitlines()[-1])
        resumo = (pacote / 'resumo.txt').read_text(encoding='utf-8').splitlines()
        linhas_iss = [l for l in resumo if l.startswith('ISS (Tema 118/STF)')]
        print('resumo.txt:', linhas_iss[0] if linhas_iss else '(ausente)')
        ach = json.loads((pacote / 'achados.json').read_text(encoding='utf-8'))
        arqs_iss = [k for k in ach['documentos_arquivados'] if k.endswith('iss_avaliacao.json')]
        check(len(linhas_iss) == 1, 'o resultado do ISS aparece uma única vez no resumo')
        check('iss' in ach and len(arqs_iss) == 1, 'achados.json traz o bloco "iss" e a avaliação arquivada uma única vez')
        r2 = roda([AQUI / 'diagnosticar.py', spec])
        pacote2 = Path(r2.stdout.strip().splitlines()[-1])
        resumo2 = [l for l in (pacote2 / 'resumo.txt').read_text(encoding='utf-8').splitlines() if l.startswith('ISS (Tema 118/STF)')]
        check(len(resumo2) == 1, 'nova rodada (retomada) também mostra o resultado uma única vez')

        if sem_excel:
            # Execução sem COM, para máquina onde outra automação usa o Excel. O trecho abaixo NÃO foi executado.
            print('\n== Conferência de evidência (Excel): NÃO EXECUTADA (--sem-excel). Validar em máquina livre.')
            print('\nRESULTADO DO AUTOTESTE (SEM EXCEL): ' + ('cenários 0 a 4 passaram; Excel pendente' if not FALHAS else f'{len(FALHAS)} FALHA(S): ' + '; '.join(FALHAS)))
            return 1 if FALHAS else 0
        print('\n== Conferência de evidência (Excel): "0 falha(s)" só com o ISS avaliado')
        cand =raiz / '2. Diagnóstico' / '_Análise das consultas' / 'montagem' / 'apresentacoes' / 'x' / 'candidato.xlsx'
        cand.parent.mkdir(parents=True)
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active['A1'] = 'teste'
        wb.save(cand)
        ps = shutil.which('pwsh') or 'pwsh'
        aval.unlink()
        r = subprocess.run([ps, '-NoProfile', '-File', str(AQUI / 'conferir_evidencia.ps1'), '-Arquivo', str(cand)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace')
        saida = [l for l in r.stdout.splitlines() if l.startswith(('FALHA', 'RESULTADO'))]
        print('\n'.join(saida))
        check(any('ISS-OMITIDA' in l for l in saida) and any(l.startswith('RESULTADO: 1 falha') for l in saida) and r.returncode != 0,
              'conferir_evidencia.ps1 acusa a omissão do ISS antes de emitir resultado e termina com erro (sem "0 falha(s)")')
        aval.write_text(guarda, encoding='utf-8')
        roda([AQUI / 'iss_base.py', raiz])
        r = subprocess.run([ps, '-NoProfile', '-File', str(AQUI / 'conferir_evidencia.ps1'), '-Arquivo', str(cand)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace')
        saida = [l for l in r.stdout.splitlines() if l.startswith(('FALHA', 'RESULTADO'))]
        print('\n'.join(saida))
        check(any(l == 'RESULTADO: 0 falha(s)' for l in saida), 'com o registro restaurado, a conferência emite "RESULTADO: 0 falha(s)"')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('\nRESULTADO DO AUTOTESTE: ' + ('TODOS OS TESTES PASSARAM' if not FALHAS else f'{len(FALHAS)} FALHA(S): ' + '; '.join(FALHAS)))
    return 1 if FALHAS else 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError as erro:
        # D4 (F0): erro recuperável, igual ao validar_iss.py: o autoteste segue e informa pelo código de saída.
        print(f'[AVISO] saída sem UTF-8 ({erro})', file=sys.stderr)
    sys.exit(main(sem_excel='--sem-excel' in sys.argv[1:]))
