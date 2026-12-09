"""Monta a seleção por meio das evidências WGM persistidas e certifica os arquivos finais.
Não recalcula o diagnóstico, não envia e-mail e não grava registros no RADAR.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import carteira_painel as C   # noqa: E402
import layout_auto            # noqa: E402
import estrategia_tributos    # noqa: E402
from contrato import caminho, carregar_spec  # noqa: E402

class Falha(Exception):
    """Geração interrompida com mensagem para o painel."""


INTERNAS = {'email-diagnostico-tributario': 'email', 'montar-sumario-evidencias': 'sumario'}


def _skill(nome):
    """Resolve o componente na mesma publicação que gerou a entrega."""
    interna = AQUI.parent / INTERNAS.get(nome, '-')
    if (interna / 'scripts').is_dir():
        return interna
    raise Falha(f'Componente {nome} ausente da publicação: {interna}')


def _python():
    exe = Path(sys.executable)
    if 'python' in exe.name.lower() and 'pythonw' not in exe.name.lower():
        return str(exe)
    return shutil.which('python') or 'python'


def _rodar(cmd, log, titulo):
    log(titulo)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1', DIAGNOSTICO_SCRIPTS=str(AQUI))   # 2.3.3: esta v2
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
RESUMO_EMAIL = '**1. Resumo financeiro**'


def linhas_resumo_email(tot):
    linhas = [
        ('Oportunidades confirmadas — teses pacificadas', 'confirmado'),
        ('Oportunidades estimadas — teses pacificadas', 'estimado'),
        ('Oportunidades confirmadas — teses não pacificadas', 'confirmado_nao_pacificado'),
        ('Oportunidades estimadas — teses não pacificadas', 'estimado_nao_pacificado'),
        ('Exposição confirmada', 'riscos_confirmados'),
        ('Exposição estimada', 'riscos_estimados'),
        ('Monetização comprovada', 'demonstrado'),
    ]
    if tot.get('monitoramento'):
        linhas.append(('Valores em monitoramento', 'monitoramento'))
    return [(f'| {rotulo} | {C.reais(tot[chave])} |', C.reais(tot[chave])) for rotulo, chave in linhas]


def _texto_comercial(texto, ids_internos):
    texto = re.sub(r'\b(?:tickets?|consultas? (?:internas? )?(?:n[º°.]?\s*)?)\s+\d+(?:\s+(?:e|a)\s+\d+)?\b',
                   'análise fiscal', texto, flags=re.I)
    if ids_internos:
        texto = ids_internos.sub('a análise fiscal', texto)
    return ' '.join(texto.split())


def perfil_email(d, doc, cart):
    """Lê a identificação no livro e no cadastro. Contato comercial explícito tem prioridade."""
    import openpyxl
    from qualidade_comercial import sha, exigir
    ctrl = C.ctrl(d)
    livro = ctrl / doc['arquivo']
    exigir(livro.resolve().is_relative_to(ctrl.resolve()) and sha(livro) == doc['sha256'], 'livro sem assinatura válida')
    wb = openpyxl.load_workbook(livro, read_only=True, data_only=True)
    try:
        rows = list(wb.worksheets[0].iter_rows(max_row=5, max_col=8, values_only=True))
    finally:
        wb.close()
    raiz = d.parent
    cadastro = C.ler_json(raiz / '1. Documentos/Dados/situacao_fiscal.json', {}) or {}
    cab = cadastro.get('cabecalho') or {}
    cfg = {**cart.get('cliente', {}), **(C.ler_json(ctrl/'comunicacao.json', {}) or {})}
    cnpj = re.sub(r'\D', '', str(rows[1][0] or cab.get('cnpj') or cfg.get('cnpj') or ''))
    exigir(len(cnpj) == 14 and all(re.sub(r'\D', '', str(x)) == cnpj for x in
           [cab.get('cnpj'), cfg.get('cnpj')] if x), 'CNPJ divergente no cadastro')
    projeto = re.search(r'[-–—]\s*(\d{1,6})$', raiz.name)
    numero = str(cfg.get('projeto') or (projeto[1] if projeto else ''))
    ano = str(cfg.get('ano_projeto') or cart.get('data_analise', '')[:4])
    exigir(numero.isdigit() and re.fullmatch('20[0-9]{2}', ano), 'confirmar número e ano do projeto')
    responsavel = cfg.get('destinatario')
    assinatura = cfg.get('assinatura')
    exigir(rows[3][5] == doc['faturamento'], 'faturamento divergente')
    perfil = dict(nome=rows[1][3] or cab.get('nome'), cnpj=f'{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}',
                  projeto=numero, ano=ano, destinatario=responsavel, assinatura=assinatura, atividade=rows[3][3],
                  regime=' e '.join(str(v) for v in (rows[4][0], rows[3][0]) if v),
                  periodo=rows[1][5], janela=doc.get('periodo_receita') or rows[3][6], faturamento=doc['faturamento'],
                  meses=doc.get('meses_faturamento', 12))
    exigir(isinstance(perfil['meses'], int) and 1 <= perfil['meses'] <= 12, 'janela de faturamento inválida')
    for k,v in perfil.items():
        if k == "destinatario" and not v:
            continue
        exigir(v is not None and str(v).strip() and not re.search(r'[\[\]{}|\r\n]|placeholder|a definir|nome do parceiro', str(v), re.I),
               'confirmar ' + k + ' da comunicação antes de gerar')
    if doc.get('fontes_faturamento'):
        competencias = doc.get('competencias_faturamento') or []
        observadas = doc.get('competencias_janela') or []
        exigir(len(set(competencias)) == len(competencias) == perfil['meses']
               and set(competencias) <= set(observadas) and len(observadas) <= 12,
               'cobertura do faturamento divergente')
        perfil['fontes_faturamento'] = doc['fontes_faturamento']
        perfil['meses_observados'] = len(observadas)
    perfil['tem_termo'] = str((cart.get('cliente') or {}).get('modelo') or '').upper() in ('SK', 'JP')
    return perfil


def projecao_email(dados, dest):
    from qualidade_comercial import br
    c = estrategia_tributos.cenarios_prazo(dados, dest)
    f = c.get('federal')
    linhas = []
    if dest['saldo'] and dest.get('prazo'):
        f = dict(anterior=0, conjunto=dest['saldo'], media=dados['demanda']['absorvido']['projecao'],
                 meses=dest['prazo'][1], isolado=dest['prazo'][1])
    if f and f['media'] and f['meses']:
        media = C.D(f['media'])
        anterior, total = C.D(f['anterior']), C.D(f['conjunto'])
        novos = total-anterior
        linhas += [f"**Projeção federal após a liberação dos créditos**", '',
                   f"Se os débitos elegíveis de folha e retenções mantiverem a média líquida de {br(media)} por mês, os {br(novos)} ocupariam até o {f['isolado']}º mês sem concorrência. "
                   "O prazo começa com a disponibilidade dos créditos e não inclui a análise da Receita Federal.", '']
        if anterior:
            linhas += [f"Se os pedidos anteriores de IPI ocuparem primeiro os mesmos débitos, a fila de {br(anterior)} elevará o volume a {br(total)}. A utilização terminaria no {f['meses']}º mês. O saldo desses pedidos ainda depende da decisão e dos usos posteriores.", '']
        linhas += ['| Competência | Novos créditos utilizados | Uso da capacidade mensal |', '|---|---|---|']
        # Compactar sequências de meses inteiros sem perder os centavos dos dois extremos.
        ini = int(anterior // media) + 1
        fim = int((total / media).to_integral_value(rounding='ROUND_CEILING'))
        trechos = [(ini,ini),(ini+1,fim-1),(fim,fim)] if fim-ini>4 else [(m,m) for m in range(ini,fim+1)]
        for a,b in trechos:
            uso = min(total, b*media) - max(anterior,(a-1)*media)
            if uso <= 0:
                continue
            pct = max(1,min(100, round(100 * uso / ((b-a+1)*media))))
            periodo = f'{a}º mês' if a == b else f'{a}º ao {b}º mês'
            linhas.append(f'| {periodo} | {br(uso)} | {pct}% |')
        linhas.append('')
    else:
        linhas += ['Sem capacidade líquida comprovada para projetar um prazo federal de compensação dos créditos selecionados.', '']
    if 'icms' in c:
        i = c['icms']
        tempo = f"{i['duracao']:.2f}".replace('.', ',')
        linhas += [f"**ICMS.** A média a recolher dos últimos seis meses foi de {br(i['media'])}. O saldo credor de {br(i['saldo'])} concorre com os créditos extemporâneos estimados no quadro de escrituração. Juntos, somam {br(i['total'])} e consumiriam {tempo} meses de débitos, até a {i['meses']}ª competência."
                   + (f" Nas últimas {i['zeros']} competências não houve imposto a recolher. O prazo só se aplica se os débitos voltarem a esse ritmo." if i['zeros'] else ''), '']
    elif dest['grupos'].get('ICMS', {}).get('escritural'):
        linhas += ['Não há série suficiente de débitos e saldo credor para estimar a absorção do ICMS.', '']
    return linhas


def _linhas_executivas(pontos):
    from html import escape
    from qualidade_comercial import br, liquido

    grupos = {}
    for ponto in pontos:
        tributo = ponto['tax']
        grupos[tributo] = grupos.get(tributo, C.D(0)) + liquido(ponto)
    linhas = []
    for tributo, valor in sorted(grupos.items(), key=lambda par: (-par[1], par[0])):
        nome = 'Contribuições previdenciárias' if tributo == 'Previdenciário' else tributo
        linhas.append(f'<tr><td style="border:1px solid #d6e1e4;padding:8px 12px;">{escape(nome)}</td>'
                      f'<td align="right" style="border:1px solid #d6e1e4;padding:8px 12px;white-space:nowrap;">{br(valor)}</td></tr>')
    if not grupos:
        return '<tr><td colspan="2" style="border:1px solid #d6e1e4;padding:8px 12px;">Sem valores somados nesta seleção.</td></tr>'
    estilo = 'border:1px solid #d6e1e4;padding:10px 12px;font-weight:bold;color:#16364a;'
    linhas.append(f'<tr style="background-color:#eaf2f2;"><td style="{estilo}">Total</td>'
                  f'<td align="right" style="{estilo}white-space:nowrap;">{br(sum(grupos.values()))}</td></tr>')
    return '\n'.join(linhas)


def _markdown_executivo(html, perfil):
    """Transcrição para a conferência independente. O HTML é a única matriz de apresentação."""
    from html import unescape
    assunto = (f"**Assunto:** [Projeto {perfil['projeto']}-{perfil['ano']}] - {perfil['nome']} "
               f"– CNPJ {perfil['cnpj']} - Levantamento de Oportunidades e Compliance")
    linhas = [assunto, '']
    for linha in html.splitlines():
        if linha.startswith(('<p ', '<div ', '<h2 ', '<ul ')):
            texto = unescape(re.sub('<[^>]*>', '', linha.replace('</li><li>', '\n- ')))
            if linha.startswith('<h2 '):
                texto = '**' + texto + '**'
            linhas.extend([texto, ''])
        elif linha.startswith('<tr') and ('<th ' in linha or '</td></tr>' in linha):
            campos = re.findall(r'<t[hd] [^>]*>([^<>]*)</t[hd]>', linha)
            if campos:
                linhas.append('| ' + ' | '.join(map(unescape, campos)) + ' |')
                if '<th ' in linha:
                    linhas.append('|---|---|')
    return '\n'.join(linhas)


def _periodo_executivo(periodo):
    """Conserva lacunas e quantidades de meses. Expande apenas intervalos reconhecidos."""
    meses = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
             'agosto', 'setembro', 'outubro', 'novembro', 'dezembro')
    nomes = {m[:3]: m for m in meses}
    def expandir(match):
        nome = nomes.get(match[1].lower())
        return f'{nome} de {match[2]}' if nome else match[0]
    periodo = re.sub(r'\b([A-Za-z]{3})/(20\d{2})\b', expandir, periodo)
    return re.sub(r'\((\d+) meses de EFD-Contribuiç(?:ões|oes)\)', r'(\1 meses analisados)', periodo, flags=re.I)


def email_executivo(perfil, pontos, ef, dados, dest, prazos, *, html=False):
    from html import escape
    from qualidade_comercial import br, exigir, liquido, totalizar

    quadros = dict(totalizar(pontos))
    totais = {nome: sum((liquido(p) for p in grupo), C.D(0)) for nome, grupo in quadros.items()}
    oportunidades, riscos = totais['Oportunidades'], totais['Riscos']
    adm, teses = totais['Administrativas'], totais['Teses judiciais']
    exigir(adm + teses == oportunidades, 'oportunidades sem classificação jurídica conciliada')
    contato = str(perfil.get('destinatario') or '').strip()
    saudacao = f'Olá, {escape(contato)}!' if contato else 'Prezados,'
    previa = ''
    if any(p.get('pendente_aceite') for p in pontos):
        previa = ('<p style="margin:0 0 13px 0;color:#874800;"><strong>Prévia para revisão comercial.</strong> '
                  'Há valores revisados que ainda aguardam aprovação.</p>')
    alcance = 'Os totais refletem os itens selecionados para esta apresentação.'
    if any(not p['totalizar'] or p.get('abatimento') for p in pontos):
        alcance += ' As parcelas em comum são contadas uma única vez. As referências fora dos totais constam nas evidências.'
    observacao = 'O potencial identificado depende das condições de cada oportunidade.'
    if any(p.get('condicionado') for p in quadros['Oportunidades']):
        observacao = 'Parte do potencial depende da confirmação dos documentos e das condições indicadas no Sumário.'
    if any(v.get('escritural') for v in dest.get('grupos', {}).values()):
        observacao += ' Os créditos escriturais podem reduzir débitos futuros conforme a apuração de cada período.'
    detalhes = []
    marcados = {i['id'] for i in ef['itens'] if i.get('ativo') and (i.get('canais') or {}).get('detalhar_email')}
    for ponto in pontos:
        if marcados.intersection(ponto['origens']):
            texto = _texto_comercial(ponto['desc'], None)
            detalhes.append('<p style="margin:0 0 12px 0;"><strong>' + escape(ponto['title']) + '</strong> · '
                            + escape(ponto['condicao']) + '. ' + escape(texto) + '</p>')
    modelo = _skill('email-diagnostico-tributario') / 'assets' / 'executivo_evox.html'
    conteudo = modelo.read_text(encoding='utf-8-sig').format(
        empresa=escape(perfil['nome']), projeto=escape(f"{perfil['projeto']}-{perfil['ano']}"),
        periodo=escape(_periodo_executivo(perfil['periodo'])), saudacao=saudacao, assinatura=escape(perfil['assinatura'].upper()),
        previa=previa, escopo=alcance, detalhes='\n'.join(detalhes), observacao=observacao,
        introducao_oportunidades=(f'Identificamos um potencial de <strong>{br(oportunidades)}</strong> '
                                  'em oportunidades de recuperação e economia tributária.' if oportunidades else
                                  'A seleção atual não apresenta valor adicional quantificado em oportunidades.'),
        linhas_oportunidades=_linhas_executivas(quadros['Oportunidades']),
        classificacao=(f'Do potencial identificado, <strong>{br(adm)}</strong> correspondem a oportunidades com '
                       f'entendimento jurídico pacificado e <strong>{br(teses)}</strong> a questões com entendimento '
                       'não pacificado, que exigem avaliação jurídica específica.' if oportunidades else
                       'A classificação jurídica e as condições de cada ponto constam nas evidências.'),
        introducao_riscos=(f'Identificamos <strong>{br(riscos)} em exposições tributárias estimadas</strong> '
                           'que merecem atenção.' if riscos else
                           'A seleção atual não apresenta exposição adicional quantificada.'),
        linhas_riscos=_linhas_executivas(quadros['Riscos']))
    return conteudo if html else _markdown_executivo(conteudo, perfil)


def email_md(cart, ef, tot, tela, pre, plano=None, *, pontos=None):
    from conferir_canais import classe_canal, valor_canal
    nome = (cart.get('cliente') or {}).get('nome', '')
    ids = sorted({str(i) for it in ef['itens'] for i in [it['id'], *(it.get('achados') or [])]
                  if re.fullmatch(r'[A-Z]+\d+[A-Z0-9_]*', str(i))}, key=len, reverse=True)
    codigos = re.compile(r'(?<![\w-])(?:' + '|'.join(map(re.escape, ids)) + r')(?![\w-])') if ids else None
    L = [f"**Assunto:** {'[PRELIMINAR — NÃO VALIDADO] ' if pre else ''}Diagnóstico Tributário – {nome}", '',
         'Prezados,', '',
         'Concluímos a revisão do diagnóstico tributário. O resumo separa as oportunidades dos riscos e '
         'indica os pontos que ainda dependem de validação.', '']
    if pre:
        L += [f"> PRELIMINAR — NÃO VALIDADO · cobertura incompleta ({len(pre.get('pendencias') or [])} pendência(s)). "
              'Valores estimados não constituem crédito confirmado ou disponível.', '']
    if pontos is not None:
        return email_executivo(plano['perfil'], pontos, ef, plano['dados'], plano['conciliacao'], plano['prazos'])
    L += [RESUMO_EMAIL, '', '| Classificação | Valor |', '|---|---:|']
    L += [linha for linha, _ in linhas_resumo_email(tot)]
    L += ['', 'As estimativas ficam fora dos valores confirmados. Os subtotais consideram as sobreposições '
          'registradas na totalização da carteira e devem ser lidos separadamente. A monetização comprovada '
          'indica a parte com destinação demonstrada.', '']

    def linha(it):
        ex = it.get('executivo') or {}
        v = valor_canal(it)
        classe = classe_canal(it)
        if v is None:
            montante = 'valor a apurar'
        elif classe == 'impedida':
            montante = f'valor teórico estimado de {C.reais(v)}'
        elif classe == 'confirmada':
            montante = ('exposição confirmada de ' if it['tipo'] == 'Risco' else 'confirmado em ') + C.reais(v)
        else:
            montante = f'estimativa de {C.reais(v)}'
        texto = f"- **{_texto_comercial(ex.get('titulo') or it['titulo'], codigos)} — {montante}.**"
        if classe == 'impedida':
            texto += ' Hipótese juridicamente impedida, fora dos totais.'
        elif classe == 'nao_pacificada':
            texto += ' Tese não pacificada.'
        situacao = ex.get('situacao') or ''
        # O valor já consta do título. Mantém impactos com informação adicional.
        situacao = re.sub(r'\s+Impacto:\s+R\$ [\d.]+,\d{2} (?:estimados|comprovados)(?: de exposição)?\.\s*$',
                          '', situacao, flags=re.I)
        rec = ex.get('recomendacao') or it.get('falta') or ''
        partes = re.split(r'\s+Documentos(?: pendentes| necessários)?:\s*', rec, maxsplit=1, flags=re.I)
        rec = partes[0]
        if len(partes) > 1:
            prazo = re.search(r'Prazo para agir:\s*(?:até )?(\d{2}/\d{2}/\d{4})', partes[1], re.I)
            if prazo and prazo[1] not in f'{situacao} {rec}':
                rec = f'{rec.rstrip()} Prazo para agir até {prazo[1]}.'
        situacao = _texto_comercial(situacao, codigos)
        rec = _texto_comercial(rec, codigos)
        if situacao:
            texto += ' ' + situacao
        if rec:
            texto += ' **Próximo passo.** ' + rec
        if it.get('monitoramento'):
            condicao = _texto_comercial(it['monitoramento']['condicao_retomada'], codigos)
            texto += f' Em monitoramento, prazo não demonstrado. Condição para retomar: {condicao}.'
        if plano and it['tipo'] == 'Oportunidade':
            alocadas = plano['alocacoes'].get(it['id'], [])
            vias = plano['vias'].get(it['id'], [])
            if alocadas:
                destinos = ', '.join(f"{_texto_comercial(a['via'], codigos)} ({C.reais(a['valor'])})" for a in alocadas)
                texto += f' Destinação comprovada: {destinos}.'
            elif vias:
                opcoes = ', '.join(_texto_comercial(via, codigos) for via in vias)
                texto += f' Via prevista: {opcoes}. Valor aproveitável pendente de validação.'
        if it.get('sobreposicao'):
            texto += ' Considere a sobreposição registrada no Sumário ao comparar os valores.'
        return texto

    ativos = [it for it in ef['itens'] if it.get('ativo', True)]
    grupos = {tipo: {} for tipo in ('Oportunidade', 'Risco')}
    sem_valor = []
    for it in ativos:
        if it['tipo'] == 'Oportunidade' and valor_canal(it) is None and not it.get('impedida'):
            sem_valor.append(it)
        elif it['tipo'] in grupos:
            grupos[it['tipo']].setdefault(estrategia_tributos.tributo_executivo(it), []).append(it)
    for titulo, tipo in (('**2. Oportunidades**', 'Oportunidade'), ('**3. Riscos**', 'Risco')):
        if grupos[tipo]:
            L += [titulo, '']
            for tributo, itens in grupos[tipo].items():
                L += [f'**{tributo}**', '', *(linha(it) for it in itens), '']
    if sem_valor:
        L += ['**4. Pontos que dependem de documentação**', '', *(linha(it) for it in sem_valor), '']
    if plano:
        L += [_texto_comercial(l, codigos) for l in estrategia_tributos.linhas_plano_executivo(plano)]
    if C.pendencias(ef):
        L += ['Os pedidos estão reunidos no anexo **Lista de documentos — e-mail.xlsx**, '
              'com a competência e o ponto que cada documento comprova.', '']
    L += ['O Termo de Autorização acompanha o Sumário. Itens estimados ou a apurar ficam fora do Termo até a validação técnica.', '',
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


def revisao_do_pacote(pacote, registro, raiz):
    """Lê a revisão arquivada e vinculada à especificação que produziu o pacote."""
    pacote = Path(pacote)
    spec = caminho(raiz, registro['especificacao'])
    revisao = caminho(raiz, C.ler_json(spec, {})['revisao'])
    provas = [v for k, v in registro['documentos_arquivados'].items() if caminho(raiz, k) == revisao]
    if len(provas) != 1:
        raise Falha('Origem da revisão ausente ou ambígua no pacote')
    prova = provas[0]
    copia = caminho(pacote, prova['copia'])
    if C.sha_arquivo(copia) != prova['sha256']:
        raise Falha('Revisão arquivada do motor com hash divergente')
    return C.ler_json(copia, {})


def conferir_congelado(rev, registrado, esperado):
    for nome, chave in (('carteira_congelada.json', 'carteira_sha256'),
                        ('decisoes_carteira.json', 'decisoes_sha256')):
        if C.sha_arquivo(rev / nome) != registrado.get(chave) or registrado.get(chave) != esperado.get(chave):
            raise Falha('Carteira ou decisões divergentes da revisão do motor')


def reutilizar_pacote(spec, esperado):
    """Retoma um pacote concluído específico. Sem retentativa automática do motor."""
    _, raiz, saida = carregar_spec(spec)
    base = saida / 'diagnosticos'
    for pacote in sorted(base.iterdir(), reverse=True):
        meta = C.ler_json(pacote / 'diagnostico.json', {}) or {}
        if meta.get('estado') not in ('concluído', 'trabalho_local_pendente'):
            continue
        arquivo = pacote / 'achados.json'
        reg = C.ler_json(arquivo, {}) or {}
        try:
            especificacao = caminho(raiz, reg.get('especificacao') or '.')
        except ValueError:
            continue
        if especificacao.name != spec.name or especificacao.parent.name != spec.parent.name:
            continue
        if not especificacao.is_file() or not especificacao.samefile(spec):
            continue
        if C.sha_arquivo(arquivo) != meta.get('registro_sha256'):
            raise Falha('Integridade do pacote revisado não confere')
        revisao = revisao_do_pacote(pacote, reg, raiz)
        for k in ('carteira_sha256', 'decisoes_sha256', 'achados'):
            if revisao.get(k) != esperado.get(k):
                raise Falha('Pacote revisado incompatível com as decisões atuais')
        return pacote
    raise Falha('Pacote do motor não localizado para a tentativa informada')


# --------------------------------------------------------------------------- geração
def mensagem_conferida(pacote, *, perfil=None, pontos=None, html=False):
    """Reproduz a mensagem com a seleção vigente, inclusive quando não há nenhum destaque."""
    import qualidade_comercial as Q
    import arquivos_producao as AP
    pacote = Path(pacote).resolve()
    d = pacote.parents[3]
    cart = C.carregar(AP.carteira(d))
    ctrl = C.ctrl(d)
    dec = C.ler_decisoes(ctrl/C.ARQ_DECISOES)
    doc = C.ler_json(ctrl/'evidencias_wgm.json')
    Q.exigir(doc['diagnostico'] == cart['versao_diagnostico'] == pacote.name and
             Q.sha(pacote/'achados.json') == C.ler_json(pacote/'diagnostico.json')['registro_sha256'],
             'identidade da comunicação divergente')
    if pontos is None:
        pontos = Q.projetar(doc,cart,dec,'email')
    dados = estrategia_tributos.ler_conciliacao(d,cart,True)
    Q.exigir(dados, 'conciliação financeira ausente ou alterada')
    ef = Q.canal_wgm(doc,cart,dec,'email')
    financeiro = Q.canal_wgm(doc,cart,dec,'email',financeiro=True)
    if perfil is None:
        # O verificador roda em outro processo e recompõe a mensagem a partir da carteira e das fontes congeladas.
        from cabecalho_sumario import comprovar_cobertura_legada
        doc.update(comprovar_cobertura_legada(d.parent, doc))
        perfil = perfil_email(d, doc, cart)
    config = C.ler_json(ctrl/'comunicacao.json', {}) or {}
    situacoes = Q._situacoes_sumario(config, pontos)
    pontos = [dict(p, desc=situacoes.get(p['id'], p['desc'])) for p in pontos]
    dados_perfil = dict(perfil)
    dados_perfil['cobertura'] = (len({k for p in pontos for k in p['origens']}), len(cart['itens']))
    destino = estrategia_tributos.destinar_conciliacao(dados, cart, financeiro, pontos)
    return email_executivo(dados_perfil, pontos, ef, dados, destino, (), html=html)


def gerar(arq_carteira, arq_decisoes, log=print, *, retomar=None):
    from arquivos_producao import resolver, fonte
    arq_carteira = resolver(arq_carteira).resolve()
    arq_decisoes = fonte(C.raiz_cliente(arq_carteira.parent), Path(arq_decisoes).absolute())
    import atualizacao_pf
    # A entrada de qualidade_comercial.gerar verifica a publicação e todos os bloqueios.
    log('Carregando o pacote comercial persistido…')
    cart = C.carregar(arq_carteira)
    raiz = C.raiz_cliente(arq_carteira.parent)
    erros, _ = C.validar(cart)
    if erros:
        raise Falha('Carteira com %d falha(s) de validação: %s' % (len(erros), ' | '.join(erros[:3])))
    decisoes = C.ler_decisoes(arq_decisoes)
    ef = C.para_canal(cart, decisoes, 'sumario')
    ef_email = C.para_canal(cart, decisoes, 'email')
    if cart.get('aprovacao_obrigatoria') and not any(it.get('ativo') for it in ef['itens'] + ef_email['itens']):
        raise Falha('Nenhum item aprovado no painel: aprove (Aprovar) o que vai às evidências e ao e-mail e gere de novo')
    tot = C.totais(ef)
    tela = C.primeira_tela(cart, ef)
    pre = cart.get('preliminar') or None
    pipe = cart.get('pipeline') or {}
    if not pipe.get('especificacao') and not pipe.get('pacote'):
        raise Falha('carteira.json sem identificação do pacote')
    # Evidências WGM materializadas no fechamento são imutáveis até revisão técnica.
    indice = C.ctrl(arq_carteira.parent) / 'evidencias_wgm.json'
    if not indice.is_file():
        raise Falha('Sem evidências WGM validadas. A geração legada está bloqueada.')
    import qualidade_comercial as Q
    def confirmar():
        atualizacao_pf.publicacao_ativa()
        if C.carregar(arq_carteira) != cart or C.ler_decisoes(arq_decisoes) != decisoes:
            raise Falha('A seleção mudou durante a geração. Nenhuma entrega liberada.')

    def redigir(tmp, alvo, pontos, doc):
        md = tmp / 'E-mail.md'
        pacote = atualizacao_pf._origem(arq_carteira,cart)[1]
        if pacote.name != cart['versao_diagnostico']:
            raise Falha('Pacote de comunicação diferente do diagnóstico.')
        log('Conferindo os totais e as decisões comerciais do e-mail…')
        perfil = perfil_email(raiz / '2. Diagnóstico', doc, cart)
        md.write_text(mensagem_conferida(pacote, perfil=perfil, pontos=pontos), encoding='utf-8')
        html = _md_para_html(md, log, pacote)
        return {'email_md': str(alvo / md.name), 'email_html': str(alvo / html.name)}
    try:
        return Q.gerar(indice, cart, decisoes, arq_carteira.parent, log,
                       confirmar=confirmar, email=redigir)
    except (ValueError, OSError, KeyError) as exc:
        raise Falha('Entrega WGM bloqueada. ' + str(exc)) from exc


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('carteira')
    parser.add_argument('decisoes')
    parser.add_argument('--retomar', help='Pasta de uma tentativa com os pacotes revisados já concluídos')
    args = parser.parse_args()
    try:
        print(json.dumps(gerar(args.carteira, args.decisoes, retomar=args.retomar), ensure_ascii=False, indent=2))
    except Falha as erro:
        raise SystemExit('[ERRO] ' + str(erro))
