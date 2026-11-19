"""Gera o Sumário oficial, o Termo, o e-mail e a lista de documentos a partir da carteira revisada no painel final.

Uso:  python gerar_entrega.py "<carteira.json>" "<decisoes_carteira.json>"

É o que o botão "Gerar Sumário e e-mail" do painel final ([PF] do Processar NCM.bat) executa. Usa exatamente a
carteira e as decisões recebidas (hashes gravados em `_revisao/revisao.json`), escolhe o modelo (SK ou Pool) e roda
o pipeline oficial: diagnosticar.py → apresentar.py (montar.ps1 + conferir_evidencia.ps1). Depois monta o e-mail
(Markdown e HTML) e a lista de documentos, e confere que os valores dos arquivos são os do painel.
Só gera arquivos para revisão: não envia e-mail, não transmite, não compensa.
"""
from __future__ import annotations
import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import carteira as C          # noqa: E402
from contrato import caminho  # noqa: E402


class Falha(Exception):
    """Geração interrompida com mensagem para o painel."""


def _skill(nome):
    """Pasta de uma skill irmã, com ou sem o sufixo '-fiscal'."""
    base = AQUI.parent.parent
    for n in (nome + '-fiscal', nome):
        if (base / n / 'scripts').is_dir():
            return base / n
    raise Falha(f'Skill {nome} não encontrada em {base}')


def _python():
    if 'python' in Path(sys.executable).name.lower():
        return sys.executable
    return str(Path(os.environ.get('LOCALAPPDATA', '')) / 'Python' / 'pythoncore-3.14-64' / 'python.exe')


def _rodar(cmd, log, titulo):
    log(titulo)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1')
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    saida = (p.stdout or '') + (p.stderr or '')
    if p.returncode:
        linhas = [l for l in saida.strip().splitlines() if l.strip()]
        raise Falha(f'{titulo} falhou: ' + (' | '.join(linhas[-4:]) if linhas else f'código {p.returncode}'))
    return saida


def _rel(raiz, p):
    return Path(p).resolve().relative_to(Path(raiz).resolve()).as_posix()


def _layout_revisado(base, efetiva, registro, raiz, destino):
    """Layout da versão revisada: só as linhas com achado aprovado e ativo; texto da linha refeito pelos números atuais."""
    layout = json.loads(json.dumps(base))
    ativos = {a['id']: a for a in registro['achados'] if a['status'] == 'aprovado'}
    por_achado = {ach: it for it in efetiva['itens'] for ach in it.get('achados') or []}
    tot = C.totais(efetiva)
    linhas = []
    for l in layout['linhas']:
        comps = [c for c in l['componentes'] if c in ativos]
        if not comps:
            continue
        nova = dict(l, componentes=comps)
        it = por_achado.get(comps[0])
        if it and (it.get('layout') or {}).get('situacao'):
            nova['situacao'] = C.render(it['layout']['situacao'], efetiva, tot)
        linhas.append(nova)
    sem_linha = set(ativos) - {c for l in linhas for c in l['componentes']}
    if sem_linha:
        raise Falha('Achado aprovado sem linha no layout do Sumário: ' + ', '.join(sorted(sem_linha)))
    tipos_base = {t['tipo'] for t in layout['sumario']['tabelas']}
    tipos_ativos = {ativos[l['componentes'][0]]['tipo'] for l in linhas}
    if tipos_base - tipos_ativos:
        raise Falha('Depois dos descartes não sobrou linha confirmada de ' + ', '.join(sorted(tipos_base - tipos_ativos))
                    + '. O modelo do Sumário tem essa tabela: use um modelo sem ela (regra do motor: não preencher com linha fictícia) '
                      'ou reabra um item.')
    layout['linhas'] = linhas
    layout['destino'] = _rel(raiz, destino)
    return layout


def gerar(arq_carteira, arq_decisoes, log=print):
    arq_carteira, arq_decisoes = Path(arq_carteira).resolve(), Path(arq_decisoes).resolve()
    cart = C.carregar(arq_carteira)
    raiz = C.raiz_cliente(arq_carteira.parent)
    erros, _ = C.validar(cart)
    if erros:
        raise Falha('Carteira com %d falha(s) de validação: %s' % (len(erros), ' | '.join(erros[:3])))
    decisoes = C.ler_decisoes(arq_decisoes)
    efetiva = C.aplicar(cart, decisoes)
    tot = C.totais(efetiva)
    modelo = C.modelo(cart, raiz)
    pipe = cart.get('pipeline') or {}
    for campo in ('especificacao', 'layout', 'saida'):
        if not pipe.get(campo):
            raise Falha(f'carteira.json sem pipeline.{campo}')
    carimbo = datetime.datetime.now().strftime('%Y-%m-%d %Hh%Mm%S')
    pasta = caminho(raiz, pipe['saida']) / f'Entrega revisada {carimbo}'
    rev = pasta / '_revisao'
    rev.mkdir(parents=True, exist_ok=False)
    log(f'Modelo: {modelo}. Saída: {pasta}')

    # 1. congela exatamente a versão revisada
    shutil.copy2(arq_carteira, rev / 'carteira.json')
    if arq_decisoes.is_file():
        shutil.copy2(arq_decisoes, rev / 'decisoes_carteira.json')
    else:
        C.gravar_atomico(rev / 'decisoes_carteira.json', decisoes)
    congelado = {'carteira_sha256': C.sha_arquivo(rev / 'carteira.json'),
                 'decisoes_sha256': C.sha_arquivo(rev / 'decisoes_carteira.json'),
                 'gerado': C.agora(), 'responsavel': C.responsavel(), 'modelo': modelo, 'totais_painel': tot,
                 'achados': C.revisao_motor(efetiva)}
    C.gravar_atomico(rev / 'revisao.json', congelado)

    # 2. motor oficial com as decisões
    spec_base = caminho(raiz, pipe['especificacao'])
    spec = json.loads(spec_base.read_text(encoding='utf-8-sig'))
    arq_rev_motor = spec_base.with_name('revisao_painel.json')
    C.gravar_atomico(arq_rev_motor, congelado)
    spec['revisao'] = _rel(raiz, arq_rev_motor)
    spec_rev = spec_base.with_name('especificacao_revisada.json')
    C.gravar_atomico(spec_rev, spec)
    py = _python()
    diag = _skill('diagnostico-tributario-consultas')
    saida = _rodar([py, '-X', 'utf8', '-I', diag / 'scripts' / 'diagnosticar.py', spec_rev], log, 'Diagnóstico (versão revisada)')
    pacote = Path([l for l in saida.strip().splitlines() if l.strip()][-1].strip())
    if not (pacote / 'achados.json').is_file():
        raise Falha('Diagnóstico não devolveu o pacote da versão: ' + saida[-300:])
    registro = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))

    # 3. valores do motor = valores do painel (por achado e nos totais)
    esperado = C.esperado_por_achado(efetiva)
    difs = []
    for a in registro['achados']:
        if a['status'] == 'cancelado' or a['valor'] is None or a['id'] not in esperado:
            continue
        if abs(C.D(a['valor']) - C.D(esperado[a['id']])) > C.CENTAVO:
            difs.append(f'{a["id"]}: motor {C.reais(a["valor"])} × painel {C.reais(esperado[a["id"]])}')
    tps = registro['totais_por_status']
    pares = [('confirmado', tps['Oportunidade']['aprovado']['valor'], tot['confirmado']),
             ('riscos confirmados', tps['Risco']['aprovado']['valor'], tot['riscos_confirmados'])]
    ap_op = tps['Oportunidade'].get('apresentacao') or {}
    if 'estimado_sem_sobreposicao' in ap_op:
        pares.append(('estimado sem sobreposição', ap_op['estimado_sem_sobreposicao'], tot['estimado']))
    for nome, motor, painel in pares:
        if abs(C.D(motor) - C.D(painel)) > C.CENTAVO:
            difs.append(f'total {nome}: motor {C.reais(motor)} × painel {C.reais(painel)}')
    if difs:
        raise Falha('Valores do motor diferentes dos do painel (nada foi montado): ' + ' | '.join(difs[:4]))
    log(f'Valores conferidos: confirmado {C.reais(tot["confirmado"])}; estimado {C.reais(tot["estimado"])}; '
        f'riscos confirmados {C.reais(tot["riscos_confirmados"])}')

    # 4. Sumário oficial (e Termo, no modelo SK) com evidências
    layout_base = json.loads(caminho(raiz, pipe['layout']).read_text(encoding='utf-8-sig'))
    destino = pasta / Path(layout_base['destino']).name
    layout = _layout_revisado(layout_base, efetiva, registro, raiz, destino)
    arq_layout = raiz / 'layout_revisado_painel.json'       # na raiz do cliente: o conferidor localiza o ISS por ela
    C.gravar_atomico(arq_layout, layout)
    shutil.copy2(arq_layout, rev / 'layout_revisado.json')
    apres = (_skill('montar-sumario-evidencias') if modelo == 'Pool' else diag) / 'scripts' / 'apresentar.py'
    try:
        _rodar([py, '-X', 'utf8', '-I', apres, pacote, arq_layout], log, f'Montagem do Sumário ({modelo}) e conferência')
    except Falha as erro:
        estado = C.ler_json(pacote.parent.parent / 'apresentacoes' / pacote.name / 'estado.json', {}) or {}
        raise Falha(f'{erro} {estado.get("erro", "")}'.strip())
    estado = C.ler_json(pacote.parent.parent / 'apresentacoes' / pacote.name / 'estado.json', {}) or {}
    conferencia = C.ler_json(estado.get('conferencia', ''), {}) or {}
    sumario = destino if destino.is_file() else Path(estado.get('arquivo', ''))
    if not sumario.is_file():
        raise Falha('Montagem concluída sem o arquivo do Sumário')
    if sumario != destino:
        shutil.copy2(sumario, destino)
        sumario = destino

    # 5. ajustes do cliente e padrão do Termo, depois o conferidor oficial no arquivo final
    for script in pipe.get('pos_montagem') or []:
        _rodar(['pwsh', '-NoProfile', '-File', caminho(raiz, script), '-Arquivo', sumario], log, f'Ajuste do cliente: {Path(script).name}')
    # textos fixos do modelo que citam números de um cartão: refeitos pelos valores revisados (cartão descartado = texto vazio)
    textos = []
    for it in efetiva['itens']:
        for t in (it.get('layout') or {}).get('textos') or []:
            textos.append({'aba': t['aba'], 'celula': t['celula'], 'contem': t['contem'],
                           'texto': C.render(t['texto'], efetiva, tot) if it.get('ativo', True) else t.get('texto_descartado', '')})
    if textos:
        C.gravar_atomico(rev / 'textos_modelo.json', textos)
        _rodar(['pwsh', '-NoProfile', '-File', AQUI / 'sumario_textos.ps1', '-Arquivo', sumario, '-Json', rev / 'textos_modelo.json'],
               log, 'Textos do modelo ligados aos cartões')
    termo = {}
    if modelo == 'SK' and layout.get('termo'):
        saida = _rodar(['pwsh', '-NoProfile', '-File', AQUI / 'termo_padrao.ps1', '-Arquivo', sumario,
                        '-Aba', layout['termo']['aba'], '-Texto', C.TERMO_SK,
                        '-ColunasAutorizacao', ','.join(sorted({b['coluna_autorizacao'] for b in layout['termo']['blocos']}))],
                       log, 'Termo de Autorização: padrão SK')
        termo = json.loads([l for l in saida.strip().splitlines() if l.startswith('{')][-1])
        if termo.get('autorizados_sim') or not termo.get('texto_ok'):
            raise Falha('Termo fora do padrão SK: ' + json.dumps(termo, ensure_ascii=False))
    arq_log = rev / 'conferir_evidencia.log'
    prova = subprocess.run(['pwsh', '-NoProfile', '-File', str(diag / 'scripts' / 'conferir_evidencia.ps1'), '-Arquivo', str(sumario),
                            '-Raiz', str(raiz)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    arq_log.write_text((prova.stdout or '') + (prova.stderr or ''), encoding='utf-8')
    ultima = [l for l in (prova.stdout or '').splitlines() if l.startswith('RESULTADO:')]
    if prova.returncode or not ultima or ultima[-1].strip() != 'RESULTADO: 0 falha(s)':
        raise Falha('Conferidor oficial reprovou o Sumário final. Veja ' + str(arq_log))
    log('Conferidor oficial: ' + ultima[-1])

    # 6. e-mail (Markdown e HTML) e lista de documentos
    email_md = email_html = None
    if (cart.get('email') or {}).get('blocos'):
        email_md = pasta / (cart['email'].get('arquivo') or 'E-mail Diagnostico.md')
        email_md.write_text(C.email_md(efetiva), encoding='utf-8')
        _rodar([py, '-X', 'utf8', _skill('email-diagnostico-tributario') / 'scripts' / 'md_para_html.py', email_md], log, 'E-mail em HTML')
        email_html = email_md.with_suffix('.html')
    pend = C.pendencias(efetiva)
    lista_xlsx, lista_csv = C.exportar_pendencias(pend, pasta)

    # 7. registro da revisão e resultado
    desc = [(k, v) for k, v in decisoes['decisoes'].items() if v.get('estado') == 'descartada']
    linhas = [f'# Registro da revisão — {cart.get("cliente", {}).get("nome", raiz.name)}', '',
              f'Gerado em {congelado["gerado"]} por {congelado["responsavel"]}. Modelo {modelo}. Nada foi enviado, transmitido ou compensado.', '',
              '## Totais do painel reproduzidos nos arquivos', '',
              f'- Confirmado: {C.reais(tot["confirmado"])}',
              f'- Estimado (fora do confirmado, sem sobreposição): {C.reais(tot["estimado"])}',
              f'- Com aproveitamento economicamente demonstrado: {C.reais(tot["demonstrado"])}',
              f'- Em monitoramento: {C.reais(tot["monitoramento"])}',
              f'- Riscos confirmados: {C.reais(tot["riscos_confirmados"])}; estimados: {C.reais(tot["riscos_estimados"])}', '',
              '## Decisões de descarte', '']
    linhas += [f'- {k} ({v.get("nivel")}): {v.get("motivo")} — {v.get("quando")}, {v.get("responsavel")}' for k, v in desc] or ['- Nenhuma.']
    linhas += ['', '## Rastreabilidade', '', f'- Versão do diagnóstico: {pacote.name}',
               f'- carteira.json SHA-256: {congelado["carteira_sha256"]}', f'- decisões SHA-256: {congelado["decisoes_sha256"]}',
               f'- Conferidor oficial: {ultima[-1]} (log em _revisao/conferir_evidencia.log)',
               f'- Termo: {"padrão SK, Autorizado? = Não em todas as linhas" if termo else "não se aplica ao modelo"}']
    (pasta / 'Registro da revisão.md').write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    resultado = {'ok': True, 'pasta': str(pasta), 'sumario': str(sumario), 'email_md': str(email_md) if email_md else None,
                 'email_html': str(email_html) if email_html else None, 'lista_documentos': str(lista_xlsx),
                 'lista_documentos_csv': str(lista_csv), 'pendencias': len(pend), 'registro': str(pasta / 'Registro da revisão.md'),
                 'modelo': modelo, 'versao_diagnostico': pacote.name, 'totais': tot, 'conferidor': ultima[-1],
                 'conferencia_montagem': {'falhas': conferencia.get('falhas'), 'totais': conferencia.get('totais')},
                 'termo': termo, 'gerado': congelado['gerado'],
                 'carteira_sha256': congelado['carteira_sha256'], 'decisoes_sha256': congelado['decisoes_sha256']}
    C.gravar_atomico(rev / 'resultado.json', resultado)
    log('Arquivos prontos para revisão. Nada foi enviado.')
    return resultado


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    try:
        print(json.dumps(gerar(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2))
    except Falha as erro:
        raise SystemExit('[ERRO] ' + str(erro))
