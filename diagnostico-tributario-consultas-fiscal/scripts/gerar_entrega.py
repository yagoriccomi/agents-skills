"""Gera o Sumário oficial, o e-mail e a lista de documentos a partir da carteira revisada no painel final [PF].

Uso:  python -I gerar_entrega.py "<carteira.json>" "<decisoes_carteira.json>"

É o que o botão "Gerar Sumário e e-mail" executa. Usa exatamente a carteira e as decisões recebidas (hashes em
`_revisao/revisao.json`) e roda o pipeline oficial, sem preparação por cliente:
  1. diagnosticar.py de novo, com as decisões em spec['revisao'] (o motor tira as competências descartadas e cancela o
     achado descartado; nunca promove estimada nem cria valor);
  2. layout_auto.py monta o layout da versão revisada (layout manual do cliente, quando existe, e o resto automático);
  3. montador conforme o modelo: Pool -> montar-sumario-evidencias/apresentar.py (grade + "Frentes fora da grade" +
     faixa PRELIMINAR, inclusive com zero confirmado); SK -> apresentar.py desta skill;
  4. e-mail (Markdown e HTML), lista de documentos e registro da revisão.
Só gera arquivos para revisão: não envia e-mail, não transmite, não compensa.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import carteira_painel as C   # noqa: E402
import layout_auto            # noqa: E402
import estrategia_tributos    # noqa: E402
from contrato import caminho  # noqa: E402

SKILLS = AQUI.parents[1]


class Falha(Exception):
    """Geração interrompida com mensagem para o painel."""


def _skill(nome):
    for n in (nome, nome + '-fiscal'):
        if (SKILLS / n / 'scripts').is_dir():
            return SKILLS / n
    raise Falha(f'Skill {nome} não encontrada em {SKILLS}')


def _python():
    exe = Path(sys.executable)
    if 'python' in exe.name.lower() and 'pythonw' not in exe.name.lower():
        return str(exe)
    return shutil.which('python') or 'python'


def _rodar(cmd, log, titulo):
    log(titulo)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1')
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8', errors='replace',
                       env=env, stdin=subprocess.DEVNULL)
    saida = (p.stdout or '') + (p.stderr or '')
    if p.returncode:
        linhas = [l for l in saida.strip().splitlines() if l.strip()]
        raise Falha(f'{titulo} falhou: ' + (' | '.join(linhas[-4:]) if linhas else f'código {p.returncode}'))
    return p.stdout or ''


def _rel(raiz, p):
    return Path(p).resolve().relative_to(Path(raiz).resolve()).as_posix()


# --------------------------------------------------------------------------- e-mail genérico a partir da carteira revisada
def _valor_cartao(it):
    vals = [C.D(p['valor']) for p in it.get('parcelas') or [] if p.get('ativo', True) and not p.get('etapa_de') and p.get('valor') is not None]
    return C.dinheiro(sum(vals, Decimal(0))) if vals else None


def email_md(cart, ef, tot, tela, pre):
    nome = (cart.get('cliente') or {}).get('nome', '')
    L = [f"**Assunto:** {'[PRELIMINAR — NÃO VALIDADO] ' if pre else ''}Diagnóstico Tributário – {nome}", '',
         'A/C [nome do parceiro]', '', 'Prezados,', '',
         f'Concluímos a revisão da carteira do diagnóstico tributário de {nome}. '
         + ('Esta versão é PRELIMINAR e NÃO VALIDADA. ' if pre else '')
         + f"O total confirmado é {C.reais(tot['confirmado'])}; os demais valores são estimativas, fora desse total.", '']
    if pre:
        L += [f"> PRELIMINAR — NÃO VALIDADO · cobertura incompleta ({len(pre.get('pendencias') or [])} pendência(s)). "
              'Valores estimados não constituem crédito confirmado ou disponível.', '']
    # Estimativas não se somam no e-mail (conferir_comunicacao: subtotal conjunto de estimativas é barrado): o resumo traz
    # só o confirmado e o que tem monetização comprovada; o resto vem frente a frente, cada valor qualificado.
    ops = [it for it in ef['itens'] if it['tipo'] == 'Oportunidade' and it.get('ativo', True)]
    conta = lambda f: sum(1 for it in ops if f(it))
    L += ['**1. Resumo**', '', '| Quadro | Situação |', '|---|---|',
          f"| Confirmado (aprovado tecnicamente) | {C.reais(tot['confirmado'])} |",
          f"| Com monetização comprovada | {C.reais(tot['demonstrado'])} |",
          f"| Estimadas, fora do total confirmado | {conta(lambda it: not it.get('monitoramento') and _valor_cartao(it) is not None)} frente(s), valores abaixo, sem soma |",
          f"| Em monitoramento, prazo não demonstrado | {conta(lambda it: it.get('monitoramento'))} frente(s) |",
          f"| A apurar | {conta(lambda it: _valor_cartao(it) is None)} frente(s) |",
          f"| Riscos | {sum(1 for it in ef['itens'] if it['tipo'] == 'Risco' and it.get('ativo', True))} frente(s), valores abaixo, sem soma |"]
    if cart.get('estrategia_tributos'):
        L += ['', estrategia_tributos.email(cart, ef).replace('**Estratégia de aproveitamento por tributo**', '**2. Oportunidades e monetização por tributo**'), '']
    else:
        L += ['', '**2. Oportunidades selecionadas**', '']
    por_tipo = lambda t: [it for it in ef['itens'] if it['tipo'] == t and it.get('ativo', True)]
    for it in ([] if cart.get('estrategia_tributos') else por_tipo('Oportunidade')):
        v = _valor_cartao(it)
        rot = ('confirmado' if all(p['classe'] == 'confirmada' for p in it['parcelas'] if p.get('ativo', True) and p.get('valor') is not None)
               else 'estimativa de') if v is not None else 'valor a apurar'
        txt = f"- **{it['titulo']} — {rot + ' ' + C.reais(v) if v is not None else rot}.**"
        if it.get('monitoramento'):
            txt += f" Em monitoramento, prazo não demonstrado. Retomar se: {it['monitoramento']['condicao_retomada']}."
        elif it.get('falta'):
            txt += f" {it['falta'].rstrip('.')}."
        L.append(txt)
    ris = por_tipo('Risco')
    if ris:
        L += ['', '**3. Riscos**', '']
        for it in ris:
            v = _valor_cartao(it)
            L.append(f"- **{it['titulo']} — {'estimativa de ' + C.reais(v) if v is not None else 'valor a apurar'}.**"
                     + (f" {it['falta'].rstrip('.')}." if it.get('falta') else ''))
    pend = C.pendencias(ef)
    if pend:
        L += ['', '**4. Documentos pendentes**', '']
        grupos = {}
        for p in pend:
            grupos.setdefault(p.get('titulo') or p.get('cartao'), []).append(p)
        L += [f"- **{titulo}:** {len(pp)} documento(s) individualizados na Lista de documentos — e-mail.xlsx." for titulo, pp in grupos.items()]
        L += ['A lista do canal e-mail identifica cada nota, pagamento ou pedido, a competência e a parcela que o documento comprova.']
    L += ['', '**5. Termo de autorização**', '',
          'O Termo de Autorização acompanha o Sumário. Itens estimados ou a apurar não entram no Termo até a validação técnica.', '',
          'Fico à disposição para quaisquer esclarecimentos.', '', 'Atenciosamente,', '']
    return '\n'.join(L) + '\n'


def _md_para_html(md, log, pacote, termo=None, montagem=None):
    """HTML do e-mail com a conferência obrigatória da skill de e-mail (valores e frases contra a versão montada)."""
    s = _skill('email-diagnostico-tributario') / 'scripts' / 'md_para_html.py'
    if not s.is_file():
        raise Falha('md_para_html.py da skill de e-mail não encontrado')
    extra = ['--pacote', pacote]
    if termo and montagem and Path(montagem).is_file():          # SK: confere também o Termo montado (andam juntos)
        extra += ['--termo', termo, '--montagem', montagem]
    _rodar([_python(), '-X', 'utf8', s, md] + extra, log, 'E-mail em HTML (com conferência)')
    return md.with_suffix('.html')


# --------------------------------------------------------------------------- geração
def gerar(arq_carteira, arq_decisoes, log=print):
    arq_carteira, arq_decisoes = Path(arq_carteira).resolve(), Path(arq_decisoes).resolve()
    cart = C.carregar(arq_carteira)
    raiz = C.raiz_cliente(arq_carteira.parent)
    erros, _ = C.validar(cart)
    if erros:
        raise Falha('Carteira com %d falha(s) de validação: %s' % (len(erros), ' | '.join(erros[:3])))
    decisoes = C.ler_decisoes(arq_decisoes)
    ef = C.para_canal(cart, decisoes, 'sumario')
    ef_email = C.para_canal(cart, decisoes, 'email')
    tot = C.totais(ef)
    tela = C.primeira_tela(cart, ef)
    pre = cart.get('preliminar') or None
    pipe = cart.get('pipeline') or {}
    if not pipe.get('especificacao') or not pipe.get('saida'):
        raise Falha('carteira.json sem pipeline.especificacao ou pipeline.saida')
    tipo_modelo, arq_modelo = layout_auto.detectar_modelo(raiz)
    if pipe.get('modelo_arquivo'):
        arq_modelo = caminho(raiz, pipe['modelo_arquivo'])
    tipo_modelo = (cart.get('cliente') or {}).get('modelo') or tipo_modelo
    if not arq_modelo or not Path(arq_modelo).is_file():
        raise Falha(f'Modelo do Sumário ({tipo_modelo}) não encontrado em "2. Diagnóstico": '
                    + ('a Planilha de Cálculo das Oportunidades e Riscos do Pool, com a grade vazia' if tipo_modelo == 'Pool'
                       else 'Sumário Executivo*.xlsm'))
    carimbo = datetime.datetime.now().strftime('%Y-%m-%d %Hh%Mm%S')
    pasta = caminho(raiz, pipe['saida']) / f'Entrega revisada {carimbo}'
    rev = pasta / '_revisao'
    rev.mkdir(parents=True, exist_ok=False)
    log(f'Modelo: {tipo_modelo}. Saída: {pasta}')

    # 1. congela a versão revisada (o nome não é carteira.json: o painel não deve abrir a cópia congelada)
    shutil.copy2(arq_carteira, rev / 'carteira_congelada.json')
    if arq_decisoes.is_file():
        shutil.copy2(arq_decisoes, rev / 'decisoes_carteira.json')
    else:
        C.gravar_atomico(rev / 'decisoes_carteira.json', decisoes)
    congelado = {'carteira_sha256': C.sha_arquivo(rev / 'carteira_congelada.json'),
                 'decisoes_sha256': C.sha_arquivo(rev / 'decisoes_carteira.json'), 'gerado': C.agora(),
                 'responsavel': C.responsavel(), 'modelo': tipo_modelo, 'totais_painel': tot, 'primeira_tela': tela,
                 'achados': C.revisao_motor(ef), 'totais_canais': {'sumario': C.totais(ef), 'email': C.totais(ef_email)}}
    C.gravar_atomico(rev / 'revisao.json', congelado)

    # 2. motor oficial com as decisões
    spec_base = caminho(raiz, pipe['especificacao'])
    spec = json.loads(spec_base.read_text(encoding='utf-8-sig'))
    spec['revisao'] = _rel(raiz, rev / 'revisao.json')
    spec_rev = rev / 'especificacao_revisada.json'
    # a especificação revisada mora na pasta da entrega; os caminhos relativos dela continuam relativos à raiz do cliente
    if spec.get('raiz_cliente'):
        spec['raiz_cliente'] = os.path.relpath((spec_base.parent / spec['raiz_cliente']).resolve(), spec_rev.parent)
    C.gravar_atomico(spec_rev, spec)
    py = _python()
    saida = _rodar([py, '-X', 'utf8', '-I', AQUI / 'diagnosticar.py', spec_rev], log, 'Diagnóstico (versão revisada)')
    pacote = Path([l for l in saida.strip().splitlines() if l.strip()][-1].strip())
    if not (pacote / 'achados.json').is_file():
        raise Falha('Diagnóstico não devolveu o pacote da versão: ' + saida[-300:])
    registro = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))

    # 3. valores do motor = valores do painel (por achado; tolerância só do arredondamento por competência)
    esperado = C.esperado_por_achado(ef)
    difs = []
    for a in registro['achados']:
        if a['status'] == 'cancelado' or a['valor'] is None or a['id'] not in esperado:
            continue
        n = sum(1 for it in ef['itens'] for p in it['parcelas'] if p.get('ativo', True) and a['id'] in (it.get('achados') or []))
        if abs(C.D(a['valor']) - C.D(esperado[a['id']])) > C.CENTAVO * max(n, 1):
            difs.append(f'{a["id"]}: motor {C.reais(a["valor"])} × painel {C.reais(esperado[a["id"]])}')
    ativos_painel = {ach for it in ef['itens'] if it.get('ativo', True) for ach in it.get('achados') or []}
    for a in registro['achados']:
        if a['status'] == 'cancelado' and a['id'] in ativos_painel:
            difs.append(f'{a["id"]}: o motor cancelou um achado ativo no painel')
    if difs:
        raise Falha('Valores do motor diferentes dos do painel (nada foi montado): ' + ' | '.join(difs[:4]))
    log(f'Valores conferidos com o motor: confirmado {C.reais(registro["totais"]["Oportunidade"])}')

    # 4. layout automático e montagem oficial do Sumário
    econ = json.loads((pacote / 'carteira.json').read_text(encoding='utf-8-sig')) if (pacote / 'carteira.json').is_file() else None
    destino = pasta / Path(arq_modelo).name
    manual = caminho(raiz, pipe['layout']) if pipe.get('layout') else layout_auto.layout_do_cliente(raiz)
    try:
        layout = layout_auto.montar(registro, raiz, tipo_modelo, Path(arq_modelo), destino, econ, manual)
    except ValueError as erro:
        raise Falha(str(erro))
    arq_layout = rev / 'layout_revisado.json'
    C.gravar_atomico(arq_layout, layout)
    apres = (_skill('montar-sumario-evidencias') / 'scripts' / 'apresentar.py') if tipo_modelo == 'Pool' else AQUI / 'apresentar.py'
    estado_arq = pacote.parent.parent / 'apresentacoes' / pacote.name / 'estado.json'
    try:
        _rodar([py, '-X', 'utf8', '-I', apres, pacote, arq_layout], log, f'Montagem do Sumário ({tipo_modelo}) e conferência')
    except Falha as erro:
        estado = C.ler_json(estado_arq, {}) or {}
        raise Falha(f'{erro} {estado.get("erro", "")}'.strip())
    estado = C.ler_json(estado_arq, {}) or {}
    montado = Path(estado.get('arquivo', ''))
    if not montado.is_file():
        raise Falha('Montagem concluída sem o arquivo do Sumário')
    marca = ' - PRELIMINAR' if pre else ''
    sumario = pasta / (Path(arq_modelo).stem + marca + ' (revisão ' + carimbo[:10] + ')' + Path(arq_modelo).suffix)
    shutil.copy2(montado, sumario)
    log(f'Sumário: {sumario.name}')

    # 5. e-mail, lista de documentos e registro
    email = pasta / f'E-mail Diagnóstico{marca}.md'
    rev_email = rev / 'email'
    rev_email.mkdir()
    C.gravar_atomico(rev_email / 'revisao.json', dict(congelado, achados=C.revisao_motor(ef_email)))
    spec_email = json.loads(spec_base.read_text(encoding='utf-8-sig'))
    spec_email['revisao'] = _rel(raiz, rev_email / 'revisao.json')
    if spec_email.get('raiz_cliente'):
        spec_email['raiz_cliente'] = os.path.relpath((spec_base.parent / spec_email['raiz_cliente']).resolve(), rev_email)
    C.gravar_atomico(rev_email / 'especificacao.json', spec_email)
    out_email = _rodar([py, '-X', 'utf8', '-I', AQUI / 'diagnosticar.py', rev_email / 'especificacao.json'], log, 'Diagnóstico do canal e-mail')
    pacote_email = Path([l for l in out_email.strip().splitlines() if l.strip()][-1].strip())
    email.write_text(email_md(cart, ef_email, C.totais(ef_email), C.primeira_tela(cart, ef_email), pre), encoding='utf-8')
    montagem = pacote.parent.parent / 'apresentacoes' / pacote.name / str(estado.get('tentativa', '')) / 'montagem.json'
    email_html = _md_para_html(email, log, pacote_email)
    pend = C.pendencias(ef)
    lista_xlsx, lista_csv = C.exportar_pendencias(pend, pasta)
    lista_email_xlsx, lista_email_csv = C.exportar_pendencias(C.pendencias(ef_email), pasta, 'Lista de documentos — e-mail')
    desc = [(k, v) for k, v in decisoes['decisoes'].items() if v.get('estado') == 'descartada']
    linhas = [f'# Registro da revisão — {(cart.get("cliente") or {}).get("nome", raiz.name)}', '',
              f'Gerado em {congelado["gerado"]} por {congelado["responsavel"]}. Modelo {tipo_modelo}. '
              + ('PRELIMINAR. ' if pre else '') + 'Nada foi enviado, transmitido ou compensado.', '',
              '## Primeira tela reproduzida nos arquivos', '']
    for q in tela or []:
        linhas.append(f"- {q['rotulo']}: " + (f"{len(q['ativos'])} frente(s)" if q['medida'] == 'a_apurar' else C.reais(q['valor'])))
    linhas += [f'- Riscos estimados: {C.reais(tot["riscos_estimados"])}', '', '## Decisões de descarte', '']
    linhas += [f'- {k} ({v.get("nivel")}): {v.get("motivo")} — {v.get("quando")}, {v.get("responsavel")}' for k, v in desc] or ['- Nenhuma.']
    linhas += ['', '## Rastreabilidade', '', f'- Versão do diagnóstico revisada: {pacote}',
               f'- Layout: {"manual do cliente + automático" if manual else "automático"} ({_rel(raiz, arq_layout)})',
               f'- carteira SHA-256: {congelado["carteira_sha256"]}', f'- decisões SHA-256: {congelado["decisoes_sha256"]}']
    if pre:
        linhas += ['', '## Por que PRELIMINAR', ''] + [f'- {x}' for x in pre.get('pendencias') or []]
    registro_md = pasta / 'Registro da revisão.md'
    registro_md.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    resultado = {'ok': True, 'pasta': str(pasta), 'sumario': str(sumario), 'email_md': str(email), 'email_html': str(email_html),
                 'lista_documentos': str(lista_xlsx), 'lista_documentos_csv': str(lista_csv),
                 'lista_documentos_email': str(lista_email_xlsx), 'lista_documentos_email_csv': str(lista_email_csv), 'pendencias': len(pend),
                 'registro': str(registro_md), 'modelo': tipo_modelo, 'versao_diagnostico': pacote.name, 'totais': tot,
                 'primeira_tela': tela, 'preliminar': bool(pre), 'gerado': congelado['gerado'],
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
