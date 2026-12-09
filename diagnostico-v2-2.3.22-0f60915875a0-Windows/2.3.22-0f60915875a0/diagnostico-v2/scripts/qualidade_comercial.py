"""Projeção editorial do pacote WGM validado. Sem acesso a executor, motor ou RADAR remoto."""
import hashlib
import json
import re
import tempfile
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from decimal import Decimal
from xml.etree import ElementTree as ET

import carteira_painel as C

COLUNAS = ('Nº', 'Tipo', 'Tributo', 'Apontamento', 'Situação identificada', 'Valor',
           'Pacificado/Não Pacificado', 'Recomendação')
RADAR = ('#', 'Item', 'Escopo', 'Situação Identificada', 'Valor (R$)', '% Total', 'Risco', 'Base Legal')
from estrategia_tributos import GRUPOS_COMERCIAIS as GRUPOS, grupo_comercial
MOEDA = '"R$" #.##0,00'


def exigir(ok, msg):
    if not ok:
        raise ValueError('Qualidade comercial: ' + msg)


def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def retidos(doc, cart, decisoes):
    """A seleção não aprova revisão de valor nem supre evidência. Nunca modifica a decisão."""
    escopo = doc.get('escopo_wgm')
    if not escopo:
        return {}
    bloqueios = dict(escopo['segregados'])
    itens = {i['id']: i for i in cart['itens']}
    for k,i in itens.items():
        dec = (decisoes.get('decisoes') or {}).get(k) or {}
        if escopo.get('potencial') and (not dec or (i.get('revisao_material') and
                escopo['equivalentes'].get(k)==i['revisao_material'])):
            continue
        if i.get('revisao_material') and (dec.get('revisao_material')!=i['revisao_material']
                or dec.get('estado') not in ('mantida','descartada')):
            bloqueios.setdefault(k,'Aguardando nova aprovação deste ponto')
        elif escopo.get('potencial') and k in escopo['revisoes'] and i.get('revisao_material'):
            bloqueios.pop(k,None)
    # Sobreposição já tratada na prova não é dependência material.
    while True:
        dependentes = {k:'Dependência técnica pendente' for k,i in itens.items() if k not in bloqueios
                       and any(v in bloqueios or v not in itens for v in i.get('dependencias') or [])}
        if not dependentes:
            return bloqueios
        bloqueios.update(dependentes)


def canal_wgm(doc, cart, decisoes, canal, *, financeiro=False):
    ef = C.para_canal(cart,decisoes,canal)
    bloqueios = retidos(doc,cart,decisoes)
    fora = set(bloqueios)
    esc = doc.get('escopo_wgm') or {}
    if esc.get('potencial') and not financeiro and canal in ('email','sumario') and not cart.get('aprovacao_obrigatoria'):
        # O protocolo permite prévia antes do aceite. Preservar o canal e a
        # pendência, sem autorizar importação ou uso financeiro da revisão.
        fora -= {p['id'] for p in doc['pontos'] if p['id'] in esc['revisoes'] or
                 (p['id'] not in esc['segregados'] and
                  bloqueios.get(p['id'])=='Aguardando nova aprovação deste ponto')}
    if financeiro or canal=='radar':
        fora.update((doc.get('escopo_wgm') or {}).get('condicionados',{}))
    for it in ef['itens']:
        if it['id'] in fora:
            it['ativo'] = False
            for p in it['parcelas']:
                p['ativo'] = False
    return ef


def projetar(doc, cart, decisoes, canal='sumario'):
    exigir(doc['diagnostico'] == cart['versao_diagnostico'], 'pacote de outra versão')
    ativos = {}
    for it in canal_wgm(doc, cart, decisoes, canal)['itens']:
        if it['ativo']:
            ativos[it['id']] = sorted(p['id'] for p in it['parcelas'] if p['ativo'])
    lista, vistos = [], set()
    for ponto in doc['pontos']:
        origens = set(ponto['origens'])
        exigir(origens and not vistos.intersection(origens), 'origem repetida ou ausente')
        vistos.update(origens)
        if not origens.intersection(ativos):
            continue
        exigir(all(ativos.get(k) == sorted(v) for k, v in ponto['origens'].items()),
               'recorte parcial exige memória correspondente para ' + ponto['title'])
        exigir(ponto['jur'] in ('Pacificado', 'Não Pacificado') and ponto['tax'] in GRUPOS
               and ponto['type'] in ('Risco', 'Oportunidade'), 'classificação inválida')
        exigir(all(ponto.get(k) for k in ('id', 'aba', 'title', 'desc', 'rec', 'law', 'condicao')),
               'evidência incompleta')
        comercial = dict(ponto)
        if 'a aprovar' in ponto['condicao'].lower() and any(
                i.get('revisao_material') and i['id'] in origens and
                (decisoes.get('decisoes', {}).get(i['id']) or {}).get('revisao_material') == i['revisao_material']
                for i in cart['itens']):
            comercial['condicao'] = re.sub('valor a aprovar', 'estimativa revisada', ponto['condicao'], flags=re.I)
            comercial['rec'] = re.sub(r'^Aprovar separadamente a redução de R\$ [\d.,]+\.\s*', '', ponto['rec'])
            comercial['ajuste_aprovado'] = True
        lista.append(comercial)
    exigir(not (ativos.keys() - vistos), 'faltam evidências para itens ativos')
    exigir(len({p['id'] for p in lista}) == len(lista), 'ID duplicado')
    lista.sort(key=lambda p: (p['type'] == 'Risco', GRUPOS.index(p['tax']),
                               p['v'] is None, -(p['v'] or 0), p['id']))
    for i, p in enumerate(lista, 1):
        p['ordem'] = i
        p['destino'] = f'{i:02} ' + re.sub(r'^\d+[. ]+', '', p['aba'])[:28]
    for p in lista:
        for key in ('desc', 'rec'):
            for item in doc['pontos']:
                alvo = next((q for q in lista if q['id'] == item['id']), None)
                p[key] = p[key].replace('{' + item['id'] + '}', f"{alvo['ordem']:02}" if alvo else '(fora da seleção)')
    if (doc.get('escopo_wgm') or {}).get('potencial'):
        _somar_potencial(lista,cart)
        suspensos = retidos(doc,cart,decisoes)
        for p in lista:
            if p['id'] in suspensos:
                p['pendente_aceite'] = True
                p['condicao'] += ' · para aceite comercial'
                p['radar'] = False
    return lista


def liquido(p):
    return C.D(p['v']) - C.D(p.get('abatimento'))


def _somar_potencial(lista,cart):
    """O teto comercial é calculado por natureza e seleção, independentemente do caixa."""
    import totalizacao
    itens = {i['id']:i for i in cart['itens']}
    grupos = {}
    for p in lista:
        k = p['id']
        i = itens[k]
        p['desc'] = p['desc'].split('Revisão por frente.')[0].strip()
        p['title'] = re.sub(r'(?i)\s+e nunca compensada nem restituída',' com saldo a validar',p['title'])
        if 'Via de monetização demonstrada:' in p['rec']:
            p['rec'] = p['rec'].split('Via de monetização demonstrada:')[0].rstrip('. ')+'. Conferir os usos anteriores e o saldo efetivamente disponível antes de protocolar.'
        if p.get('condicionado'):
            p['title'] = re.sub(r'(?i)sem DCTF nem DARF.*$','com declaração e pagamento a confirmar',p['title'])
            p['title'] = re.sub(r'(?i)não declarados nem pagos','com declaração e pagamento a confirmar',p['title'])
            p['title'] = re.sub(r'(?i)não recolhido sobre','a verificar sobre',p['title'])
            p['title'] = re.sub(r'(?i)sem amparo$','a validar',p['title'])
            p['title'] = re.sub(r'(?i)débito cumulativo não pago','simulação do débito cumulativo',p['title'])
            anterior = p['title']
            p['title'] = re.sub(r'(?i)\(devia ser (.*?)\)', r'(simulação no regime \1)', anterior)
            p['title'] = re.sub(r'(?i)quitados em duplicidade', 'com possível quitação em duplicidade', p['title'])
            p['title'] = re.sub(r'(?i)ressarcido em PER', 'com pedido de ressarcimento', p['title'])
            if p['title'] != anterior:
                p['titulo_antes_da_ressalva'] = anterior
            rec = re.split(r'Via de monetização demonstrada:|Monetização a verificar|Registrada sem aprofundamento|Última apuração disponível:|Condição para implementar:',p['rec'])[0].strip()
            rec = rec.split('Preservar valor da memória aceita')[0].strip()
            documento = p.get('documentos','').strip()
            if documento and documento not in rec:
                rec = rec.rstrip('. ')+'. Validar antes da implementação — '+documento
            p['rec'] = rec or p['rec']
        if p.get('referencia'):
            p['desc'] += ' '+p['referencia']+'. O valor não compõe a exposição adicional.'
        if i.get('tipo')=='Risco' and 'redução tributária' in p['desc'].lower():
            p['desc'] += ' O cenário máximo pressupõe a rejeição integral dos ajustes, antes da análise dos documentos.'
        from wgm_apresentacao import ABAS
        if k in ABAS and p.get('ordem'):
            p['destino'] = f"{p['ordem']:02} " + ABAS[k]
        p['name'] = p['title']
        p['totalizar'] = p['v'] is not None and not p.get('referencia')
        if not p['totalizar']:
            p['condicao'] = p.get('referencia') or 'Sem valor demonstrado'
            continue
        p['condicao'] = ('Exposição estimada' if i['tipo']=='Risco' else 'Potencial estimado') if any(
            x['classe']=='estimada' for x in i['parcelas']) else 'Valor identificado'
        grupo = p['type'] if p['type']=='Risco' else p['jur']
        rel = i.get('sobreposicao_rel') or [dict(id=x,tipo='a_conciliar') for x in i.get('sobreposicao') or []]
        grupos.setdefault(grupo,[]).append(dict(id=k,valor=p['v'],apresentacao=dict(sobreposicao=rel)))
    mapa = {p['id']:p for p in lista}
    for grupo in grupos.values():
        t = totalizacao.totalizar(grupo)
        for ajuste in t['ajustes']:
            if 'mantido' in ajuste:
                for k in set(ajuste['entre'])-{ajuste['mantido']}:
                    mapa[k].update(totalizar=False,condicao='Sobreposição · valor demonstrado sem nova soma')
            else:
                k = max(ajuste['entre'],key=lambda n:liquido(mapa[n]))
                mapa[k]['abatimento'] = float(C.D(mapa[k].get('abatimento'))+C.D(ajuste['valor']))
                mapa[k]['condicao'] = 'Parte comum deduzida no total'
        exigir(sum(liquido(mapa[v['id']]) for v in grupo if mapa[v['id']]['totalizar'])==C.D(t['liquido']),
               'total comercial divergente da conciliação de sobreposições')


def limpar_nomes_legados(xml):
    # Só descartar nomes já inválidos no próprio modelo oficial, na cópia de saída.
    # Referências ativas a nomes ausentes reprovam após o recálculo integral no Excel.
    if b'#REF!' not in xml:
        return xml
    padrao = rb'<definedName [^>]*>[^<]*#REF![^<]*</definedName>'
    def chave(trecho):
        no = ET.fromstring(trecho)
        return no.get('name'), no.text
    with ZipFile(catalogo_radar()) as modelo:
        originais = {chave(t) for t in re.findall(padrao, modelo.read('xl/workbook.xml'))}
    return re.sub(padrao, lambda m: b'' if chave(m[0]) in originais else m[0], xml)


def corrigir_formatos(origem, destino):
    # OOXML usa ponto decimal mesmo quando a automação local do Excel usa vírgula.
    with ZipFile(origem) as entrada, ZipFile(destino, 'w', ZIP_DEFLATED, compresslevel=2) as saida:
        for k in entrada.namelist():
            b = entrada.read(k)
            if k == 'xl/workbook.xml' and origem.suffix.lower() == '.xlsm':
                b = limpar_nomes_legados(b)
            if k == 'xl/styles.xml':
                b = re.sub(rb'#\.##0{5,}', b'#,##0.000000', b)
                b = b.replace(b'#.##000', b'#,##0.00').replace(b'00,000%', b'0.000%')
            saida.writestr(k, b)


def ref(aba, cel):
    return "'" + aba.replace("'", "''") + "'!" + cel


def br(x):
    return 'R$ ' + f'{x:,.2f}'.translate(str.maketrans(',.', '.,'))


def totalizar(lista):
    for nome, teste in (
        ('Administrativas', lambda p: p['type'] == 'Oportunidade' and p['jur'] == 'Pacificado'),
        ('Teses judiciais', lambda p: p['type'] == 'Oportunidade' and p['jur'] == 'Não Pacificado'),
        ('Oportunidades', lambda p: p['type'] == 'Oportunidade'),
        ('Riscos', lambda p: p['type'] == 'Risco')):
        yield nome, [p for p in lista if p['totalizar'] and p['v'] is not None and teste(p)]


def catalogo_radar():
    import modelos
    return modelos.CENTRAL / modelos.ESCRITORIOS['sk']['arquivo']


def conferir_radar(planilha, pontos):
    """Prévia do contrato local. Não confunde enquadramento avulso com vínculo de catálogo."""
    import openpyxl
    import uuid
    catalogo = {}
    livro = openpyxl.load_workbook(catalogo_radar(), read_only=True, data_only=True)
    try:
        for codigo, nome, grupo, _, natureza in livro['Achados'].iter_rows(min_row=2, max_col=5, values_only=True):
            if codigo and nome and grupo and natureza:
                familia = grupo_comercial({'tributo': grupo})
                catalogo.setdefault(nome.strip(), []).append((codigo, familia, natureza))
    finally:
        livro.close()
    livro = openpyxl.load_workbook(planilha, read_only=True, data_only=True)
    try:
        aba = livro['Sumário Executivo']
        linhas = list(aba.iter_rows(max_col=8, values_only=True))
    finally:
        livro.close()
    cnpj = re.sub(r'\D', '', str(linhas[1][0]))
    exigir(len(cnpj) == 14, 'identificação do cliente ausente na prévia')
    previa, avulsos, codigos = [], [], {}
    for p in pontos:
        if not p['radar']:
            continue
        chave, nome, grupo, texto, valor, _, grau, lei = linhas[p['adaptador'] - 1]
        exigir(chave == p['id'] and grupo == p['tax'] and grupo in GRUPOS and valor == p['v']
               and valor is not None and nome == p['name'] and lei == p['law'] and grau == p['grade']
               and texto == ' | '.join(p[k] for k in ('title','tax','jur','desc','rec')),
               'linha RADAR divergente da seleção')
        correspondencias = catalogo.get(nome.strip(), [])
        natureza = 'Passivo' if p['type'] == 'Risco' else 'Oportunidade'
        if correspondencias:
            exigir(len(correspondencias) == 1 and correspondencias[0][1:] == (grupo, natureza),
                   'catálogo ambíguo ou incompatível com tributo e natureza de ' + nome)
            codigos[chave] = correspondencias[0][0]
        else:
            avulsos.append(chave)
        campos = dict(nome=nome, natureza=natureza.lower(), tributo=grupo, situacao_identificada=texto,
                      recomendacao=p['rec'], valor=valor, grau_risco=grau, tipo=None, planilha_ponto=None)
        previa.append(dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL, 'radar:' + cnpj + ':' + chave)),
                           tabela='riscos' if p['type']=='Risco' else 'oportunidades',
                           naturezaEscolhida=None, campos=campos))
    exigir(len({i['id'] for i in previa}) == len(previa), 'duplicidade na prévia')
    return dict(contrato=dict(linhas=previa, conferencia=dict(cnpjDoArquivo=cnpj, confirmacaoCnpj=None)),
                avulsos=avulsos, catalogo=codigos, gravacao_autorizada=False)


def adaptar(s, lista, inicio, *, texto_da_evidencia=False, situacoes_revisadas=()):
    # Só o adaptador usa o cabeçalho antigo. A chave permanente ocupa o campo # ignorado pelo leitor.
    linha = inicio
    for tipo, titulo in [('Oportunidade', 'OPORTUNIDADES'), ('Risco', 'RISCOS IDENTIFICADOS')]:
        s.Cells(linha, 1).Value = titulo
        s.Range(f'A{linha+1}:H{linha+1}').Value = (RADAR,)
        linha += 2
        for p in lista:
            if p['type'] != tipo or not p['radar']:
                continue
            exigir(p['v'] is not None, 'RADAR não aceita valor ausente')
            r = p['ordem'] + 6
            p['adaptador'] = linha
            desc, rec = ((ref(p['destino'], 'A9'), ref(p['destino'], 'A10'))
                         if texto_da_evidencia else (f'E{r}', f'H{r}'))
            detalhamento = f'=D{r}&" | "&C{r}&" | "&G{r}&" | "&{desc}&" | "&{rec}'
            if not texto_da_evidencia and p['id'] in situacoes_revisadas:
                detalhamento = ' | '.join(p[k] for k in ('title', 'tax', 'jur', 'desc', 'rec'))
            s.Range(f'A{linha}:H{linha}').Value = ((p['id'], p['name'], f'=C{r}',
                detalhamento, f'=F{r}', None, p['grade'], p['law']),)
            linha += 1
        linha += 2
    s.Range(f'A{inicio}:H{linha}').EntireRow.Hidden = True


def cabecalho_faturamento(doc):
    if not doc.get('fontes_faturamento'):
        return None
    meses = doc.get('meses_faturamento')
    competencias = doc.get('competencias_faturamento') or []
    janela = doc.get('competencias_janela') or competencias
    exigir(type(meses) is int and 1 <= meses <= 12 and meses == len(set(competencias)) == len(competencias)
           and len(set(janela)) == len(janela) <= 12 and set(competencias) <= set(janela)
           and all(re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', c) for c in janela),
           'competências do faturamento não conciliadas')
    if doc['fontes_faturamento'] == 'EFD ICMS/IPI C190':
        return 'EFD ICMS/IPI C190. Vendas menos devoluções, sem receitas de serviços.'
    rotulo = 'mês comprovado' if meses == 1 else 'meses comprovados'
    return f'{meses} {rotulo}. Fontes: {doc["fontes_faturamento"]}.'


def _cor_excel(hexadecimal):
    return int.from_bytes(bytes.fromhex(hexadecimal), 'little')


def _formatar(area, tamanho, cor, *, fundo=None, negrito=False, horizontal=-4108, quebra=True):
    area.Font.Name = 'Calibri'
    area.Font.Size = tamanho
    area.Font.Bold = negrito
    area.Font.Color = _cor_excel(cor)
    area.Interior.Pattern = 1 if fundo else -4142
    if fundo:
        area.Interior.Color = _cor_excel(fundo)
    area.HorizontalAlignment = horizontal
    area.VerticalAlignment = -4108
    area.WrapText = quebra


def _resumo_recomendacao(texto):
    """Mostra apenas uma frase terminada quando o texto integral está na evidência."""
    lim = 175
    if len(texto) <= lim:
        return texto
    limites = [m.end() for m in re.finditer(r'[.!?](?=\s+[A-ZÀ-Ú])', texto)
               if m.end() + len(' Ver evidência.') <= lim]
    if not limites:
        return texto
    return texto[:limites[0]] + ' Ver evidência.'


def assinatura_situacao_sumario(p):
    """Vincula a redação ao fato, à medida e ao escopo conferidos."""
    return assinatura([p.get(k) for k in ('id', 'origens', 'title', 'type', 'desc', 'v', 'jur', 'condicao')])


def _situacoes_sumario(cfg, lista):
    registros = cfg.get('situacoes_sumario', {})
    exigir(isinstance(registros, dict), 'situações executivas inválidas')
    situacoes = {}
    for p in lista:
        k = p['id']
        if k not in registros:
            continue
        r = registros[k]
        assinaturas = {assinatura_situacao_sumario(p)}
        if p.get('titulo_antes_da_ressalva'):
            assinaturas.add(assinatura_situacao_sumario(dict(p, title=p['titulo_antes_da_ressalva'])))
        exigir(isinstance(r, dict) and r.get('fonte') in assinaturas,
               'revisar a situação executiva após alteração do apontamento '+k)
        texto = r.get('texto')
        exigir(isinstance(texto, str) and 20 <= len(texto) <= 190 and texto == texto.strip()
               and not re.search(r'[\x00-\x1f]|veja a situação|ver evidência', texto, re.I)
               and texto[0].isalpha() and texto.endswith(('.', '!', '?')),
               'situação executiva precisa explicar o fato em uma ou duas frases em '+k)
        situacoes[k] = texto
    return situacoes


def _grade_textos(doc, p):
    # Uma primeira frase pode ser só a norma ou omitir uma condição material.
    # Preserve o texto de origem quando ainda não houver uma redação validada.
    situacao = (doc.get('situacoes_sumario') or {}).get(p['id'], p['desc'])
    if 'termo_wgm' in doc and (doc.get('escopo_wgm') or {}).get('potencial'):
        return situacao, _resumo_recomendacao(p['rec'])
    return situacao, p['rec']


ALTURAS_CABECALHO = (36, 27, 22.05, 46.95, 54, 37.05)
LARGURAS_GRADE = (7, 17, 20, 34, 52, 24, 22, 54)


def _regime_executivo(valor):
    texto = ' '.join(str(valor or '').replace('_', ' ').split())
    padrao = r'lucro (presumido|real|arbitrado)(?:\s+(20\d\d)(?:\s+(?:a )?(20\d\d)|\s+(em diante))?)?'
    periodos = list(re.finditer(padrao, texto, re.I))
    if not periodos or re.sub(padrao, '', texto, flags=re.I).strip(' ,;.-'):
        return texto
    partes = []
    for trecho in periodos:
        tipo, inicio, fim, aberto = trecho.groups()
        periodo = f'desde {inicio}' if aberto else f'{inicio} a {fim}' if fim else inicio
        partes.append('Lucro ' + tipo.capitalize() + (f' ({periodo})' if periodo else ''))
    return '. '.join(partes) + '.'


def _atividade_executiva(valor):
    texto = ' '.join(str(valor or '').replace('_', ' ').split())
    import unicodedata
    if not texto or not any(c.isalpha() for c in texto):
        return texto
    for termo in ('fabricação', 'painéis', 'instalação', 'elétrica', 'mão', 'comércio',
                  'prestação', 'serviços', 'indústria', 'construção', 'automação'):
        chave = unicodedata.normalize('NFD', termo).encode('ascii', 'ignore').decode()
        texto = re.sub(r'\b' + chave + r'\b', termo, texto, flags=re.I)
    trechos = re.split(r'\s+\+\s+', texto)
    return '. '.join(t[:1].upper() + t[1:].rstrip('.') for t in trechos) + '.'


def _identificar_cabecalho(s, doc):
    s.Range('A4').Value2 = _regime_executivo(s.Range('A4').Value2)
    s.Range('D4').Value2 = _atividade_executiva(s.Range('D4').Value2)
    vendas = doc.get('fontes_faturamento') == 'EFD ICMS/IPI C190'
    meses = doc.get('meses_faturamento')
    rotulo = 'VENDAS NO C190' if vendas else 'FATURAMENTO FISCAL'
    s.Range('F3').Value2 = rotulo + (f"  •  {meses} {'MÊS' if meses == 1 else 'MESES'}" if meses else '')
    fat = cabecalho_faturamento(doc)
    if fat or s.Range('H4').Value2:
        s.Range('H3').Value2 = 'ABRANGÊNCIA DAS VENDAS' if vendas else 'ORIGEM DO FATURAMENTO'
    if fat:
        s.Range('H4').Value2 = fat
    return fat


def _cabecalho_comercial(s, doc, lista):
    s.Range('A1:H5').UnMerge()
    titulo = 'Gestão de Ativos e Passivos | Levantamento de Oportunidades e Compliance'
    if any(p.get('pendente_aceite') for p in lista):
        titulo += ' · para revisão comercial'
    s.Range('A1').Value2 = titulo
    cnpj = re.fullmatch(r'CNPJ\s+(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})', str(s.Range('A2').Value2 or ''))
    if cnpj:
        s.Range('A2').Value2 = f'CNPJ {cnpj[1]}.{cnpj[2]}.{cnpj[3]}/{cnpj[4]}-{cnpj[5]}'
    s.Range('A3').Value2 = 'REGIME TRIBUTÁRIO'
    s.Range('D3').Value2 = 'ATIVIDADE EXERCIDA'
    fat = _identificar_cabecalho(s, doc)
    _formatar(s.Range('A1:H1'), 17, 'FFFFFF', fundo='1E3A5F', negrito=True, horizontal=7, quebra=False)
    _formatar(s.Range('A2:H2'), 11, '1E3A5F', fundo='E8EFF5', negrito=True, horizontal=7, quebra=False)
    _formatar(s.Range('A3:H3'), 10, '52697B', fundo='F4F7F9', negrito=True, horizontal=7, quebra=False)
    _formatar(s.Range('A4:C4'), 11, '223C56', negrito=True, horizontal=7, quebra=False)
    _formatar(s.Range('D4:H4'), 11, '223C56')
    _formatar(s.Range('F4'), 13, '11644F', fundo='E4F3EB', negrito=True, quebra=False)
    _formatar(s.Range('A5:G5'), 10, '49657A', horizontal=7, quebra=False)
    s.Range('D5').WrapText = True
    _formatar(s.Range('H5'), 11, '696969')
    _formatar(s.Range('A6:H6'), 11, 'FFFFFF', fundo='1E3A5F', negrito=True, horizontal=-4131)
    s.Range('A6:H6').IndentLevel = 1
    for linha, altura in enumerate(ALTURAS_CABECALHO, 1):
        s.Rows(linha).RowHeight = altura
    altura = 60 if fat and len(fat) > 145 else ALTURAS_CABECALHO[3]
    s.Range('A4').ShrinkToFit = True
    s.Range('D4:H4').Rows.AutoFit()
    s.Rows(4).RowHeight = max(altura, s.Rows(4).RowHeight)
    doc['cabecalho_conferido'] = {end: s.Range(end).Value2 for end in ('A4', 'D4', 'F3', 'H3', 'H4')}
    doc['altura_cabecalho'] = s.Rows(4).RowHeight


def _formatar_grade(s, lista):
    fim = len(lista) + 6
    for p in lista:
        linha = p['ordem'] + 6
        faixa = s.Range(f'A{linha}:H{linha}')
        fundo = 'EFEEF5' if linha % 2 else 'FFFFFF'
        _formatar(faixa, 10, '1E3A5F', fundo=fundo)
        s.Range(f'A{linha}:B{linha}').Font.Bold = True
        s.Cells(linha, 2).Font.Color = _cor_excel('107554' if p['type'] == 'Oportunidade' else '9F6322')
        _formatar(s.Cells(linha, 4), 11, '004673', fundo=fundo, horizontal=-4131)
        s.Cells(linha, 5).HorizontalAlignment = -4131
        s.Cells(linha, 8).HorizontalAlignment = -4131
        valor = s.Cells(linha, 6)
        valor.HorizontalAlignment = -4152
        valor.Font.Bold = True
        if not p['totalizar']:
            valor.Interior.Color = _cor_excel('FFEFDA')
            valor.Font.Color = _cor_excel('9E6B1F')
        s.Cells(linha, 7).Font.Bold = p['jur'] == 'Não Pacificado'
        borda = faixa.Borders(8)
        if linha == 7 or lista[p['ordem']-2]['tax'] != p['tax']:
            borda.LineStyle = 1
            borda.Weight = 2
            borda.Color = _cor_excel('91ACBE')
        else:
            borda.LineStyle = -4142
    s.Range(f'A7:H{fim}').Rows.AutoFit()
    for i in range(7, fim + 1):
        s.Rows(i).RowHeight = max(43.95, s.Rows(i).RowHeight + 8)


def _formatar_evidencia(b, sh, ponto):
    _formatar(sh.Range('A1').MergeArea, 17, 'FFFFFF', fundo='1E3A5F', negrito=True, horizontal=-4131)
    _formatar(sh.Range('A2').MergeArea, 11, '233B54', fundo='E8EFF5', horizontal=-4131)
    sh.Rows(1).RowHeight = max(44, sh.Rows(1).RowHeight)
    for h in sh.Hyperlinks:
        if h.Range.Row <= 3:
            h.Range.Font.Name = 'Calibri'
            h.Range.Font.Size = 11
            h.Range.Font.Bold = True
            h.Range.Font.Color = _cor_excel('096780')
    sh.Activate()
    b.Application.ActiveWindow.Zoom = 85
    b.Application.ActiveWindow.DisplayGridlines = False
    # O zoom muda o espaço útil no Excel. Ajustar só as células de prova preserva
    # as larguras analíticas e mantém legíveis os valores conferidos no certificado.
    for end in {ponto['celula'], *ponto.get('controle', {})}:
        campo = sh.Range(end)
        if isinstance(campo.Value2, (int, float)):
            campo.ShrinkToFit = True


def _conferir_estilo(b, s, doc, fim):
    s.Activate()
    janela = b.Application.ActiveWindow
    exigir(s.Range('A1:H5').MergeCells is False and janela.Zoom == 75
           and not janela.DisplayGridlines, 'geometria ou visualização do Sumário')
    alturas = [s.Rows(i).RowHeight for i in range(1, 7)]
    esperadas = list(ALTURAS_CABECALHO)
    if len(cabecalho_faturamento(doc) or '') > 145:
        esperadas[3] = 60
    esperadas[3] = doc.get('altura_cabecalho', esperadas[3])
    exigir(all(abs(a - e) < .11 for a,e in zip(alturas, esperadas)), 'alturas do cabeçalho')
    for endereco, texto in doc.get('cabecalho_conferido', {}).items():
        exigir(s.Range(endereco).Value2 == texto, 'texto do cabeçalho divergente em ' + endereco)
    larguras = [s.Columns(i).ColumnWidth for i in range(1, 9)]
    exigir(all(abs(a - e) < .15 for a,e in zip(larguras, LARGURAS_GRADE)), 'larguras da grade')
    modelos = (
        ('A1:H1',17,'FFFFFF','1E3A5F',7,True,False),
        ('A3:H3',10,'52697B','F4F7F9',7,True,False),
        ('A6:H6',11,'FFFFFF','1E3A5F',-4131,True,True),
        (f'E7:E{fim}',10,'1E3A5F',None,-4131,False,True),
        (f'H7:H{fim}',10,'1E3A5F',None,-4131,False,True),
    )
    for ref_area,tam,cor,fundo,alinh,negrito,quebra in modelos:
        x = s.Range(ref_area)
        exigir(x.Font.Name == 'Calibri' and x.Font.Size == tam
               and x.Font.Color == _cor_excel(cor) and (not fundo or x.Interior.Color == _cor_excel(fundo))
               and x.HorizontalAlignment == alinh and x.VerticalAlignment == -4108
               and bool(x.Font.Bold) == negrito and bool(x.WrapText) == quebra,
               'estilo executivo divergente em '+ref_area)
    exigir(s.Range('A6:H6').IndentLevel == 1, 'recuo dos títulos da grade')
    return dict(fonte='Calibri', alturas=alturas, larguras=larguras, zoom=75, grades=False, recuo_cabecalho=1,
                exibicao_evidencias=dict(zoom=85, grades=False))


def montar(b, doc, lista):
    s = b.Worksheets(1)
    if doc.get('escopo_wgm'):
        s.Range('A1').Value2 = ('Sumário Executivo · para revisão comercial'
                               if any(p.get('pendente_aceite') for p in lista) else 'Sumário Executivo')
        # Limpar o adaptador da cópia técnica inteira, inclusive as linhas da seleção anterior.
        inicio = doc['fim_receita']+5
        s.Range(f'A{inicio}:H{inicio+len(doc["pontos"])+8}').ClearContents()
    exigir(tuple(s.Range('A6:H6').Value2[0]) == COLUNAS, 'modelo incompatível')
    exigir(lista, 'seleção sem evidências')
    fim = 6 + len(lista)
    todos = doc['pontos']
    exigir(6 + len(todos) + 8 < doc['receita'], 'área insuficiente no modelo')
    selecionados = {p['aba']: p for p in lista}
    mapa = {p['aba']: p['destino'] for p in lista}
    abas = {p['aba']: b.Sheets(p['aba']) for p in todos}
    # Auxiliares exclusivos de uma evidência retirada podem ter link de volta para ela.
    for nome in doc.get('auxiliares_excluidos', ()):
        b.Sheets(nome).Delete()
    links = []
    for sh in b.Worksheets:
        if sh.Name == s.Name or (sh.Name in abas and sh.Name not in mapa):
            continue
        for link in sh.Hyperlinks:
            if link.Address or '!' not in link.SubAddress:
                continue
            alvo, cel = link.SubAddress.rsplit('!', 1)
            alvo = alvo.strip("'").replace("''", "'")
            if alvo == s.Name and sh.Name in mapa:
                cel = 'D' + str(selecionados[sh.Name]['ordem'] + 6)
            exigir(alvo not in abas or alvo in mapa, 'link para evidência retirada')
            links.append((sh, link.Range.Address, ref(mapa.get(alvo, alvo), cel)))
    tabela = s.ListObjects(1)
    tabela.Resize(s.Range(f'A6:H{fim}'))
    if s.FilterMode:
        s.ShowAllData()
    s.Range(f"A7:H{doc['receita']-1}").ClearContents()
    s.Range(f"A7:H{doc['receita']-1}").ClearHyperlinks()
    s.Range(f"A{fim+1}:H{doc['receita']-1}").Clear()
    for p in todos:
        sh = abas[p['aba']]
        if p['aba'] not in mapa:
            exigir(p.get('recorte_validado'), 'recorte da base compartilhada ainda não validado para ' + p['title'])
            for nome, endereco in p['blocos']:
                if not any([nome, endereco] in q['blocos'] for q in lista):
                    b.Sheets(nome).Range(endereco).Clear()
            sh.Delete()
        else:
            sh.Name = '_evid_' + str(selecionados[p['aba']]['ordem'])
    for p in lista:
        sh = abas[p['aba']]
        sh.Name = p['destino']
        sh.Range('A1').Value = f"{p['ordem']:02}   {p['title']}   |   {p['tax']}"
        sh.Range('A2').Value = p['contexto'] + '   •   ' + p['jur'] + '   •   ' + p['condicao']
        if (doc.get('escopo_wgm') or {}).get('potencial'):
            if 'termo_wgm' in doc and p['id'] in doc.get('situacoes_sumario', {}):
                p['desc'] = doc['situacoes_sumario'][p['id']]
                sh.Range('A8').Value2 = 'Situação identificada'
                sh.Range('A8').Font.Bold = True
                sh.Range('A8').Interior.Color = _cor_excel('E8EFF5')
            sh.Range('A9').Value2 = p['desc']
            sh.Range('A10').Value2 = p['rec']
            for linha,campo in ((9,'desc'),(10,'rec')):
                sh.Rows(linha).RowHeight = min(400, max(64, 24*(len(p[campo])//100+2)))
        if p.get('ajuste_aprovado'):
            rotulo = sh.Cells(sh.Range(p['celula']).Row, 1)
            if rotulo.Value2 == 'Revisado • a aprovar' and not rotulo.HasFormula:
                rotulo.Value2 = 'Revisado • aprovado'
        sh.Range('A1').WrapText = True
        sh.Range('A2').WrapText = True
        sh.Rows(2).RowHeight = 37
        for endereco, texto in p.get('referencias', {}).items():
            for outro in todos:
                token = '{' + outro['id'] + '}'
                if token in texto:
                    dest = selecionados.get(outro['aba'])
                    texto = texto.replace(token, f"{dest['ordem']:02}" if dest else '(fora da seleção)')
            sh.Range(endereco).Value = texto
        for tab in sh.PivotTables():
            tab.EnableDrilldown = True
        for end in p.get('taxas_mistas', []):
            sh.Range(end).NumberFormat = ';;;'
    anterior = s
    for p in lista:
        sh = abas[p['aba']]
        if sh.Index != anterior.Index + 1:
            sh.Move(b.Sheets(anterior.Index + 1))
            exigir(sh.Index == anterior.Index + 1, 'ordem das evidências divergente')
        anterior = sh
    for nome, tipos in doc.get('formatos', {}).items():
        aux = b.Sheets(nome)
        for tipo, enderecos in tipos.items():
            formato = {'dinheiro': '#.##0,00', 'taxa': '0,0000%', 'pontos': '0,00"%"'}[tipo]
            for endereco in enderecos:
                area = aux.Range(endereco)
                area.NumberFormat = formato
                if area.ColumnWidth is None or area.ColumnWidth < 19:
                    for col in area.Columns:
                        if col.ColumnWidth < 19:
                            col.ColumnWidth = 19
    s.Range(f"F{doc['receita']+2}:F{doc['fim_receita']}").NumberFormat = MOEDA
    for sh, endereco, novo in links:
        sh.Range(endereco).Hyperlinks(1).SubAddress = novo
    s.Range('D5').Value = 'Clique no apontamento para abrir a evidência. Valores nominais, sujeitos às condições indicadas.'
    s.Range('D5').WrapText = True
    s.Rows(5).RowHeight = 54
    s.Range('H5').Value = 'Os valores potenciais dependem de validação antes do aproveitamento.'
    s.Range('H5').WrapText = True
    s.Range('H5').Font.Color = 6908265
    s.Range('H5').VerticalAlignment = -4108
    s.Range('H5').HorizontalAlignment = -4108
    for p in lista:
        i = p['ordem'] + 6
        valor = '=' + ref(p['destino'], p['celula']) if p['v'] is not None else None
        desc, rec = _grade_textos(doc, p)
        s.Range(f'A{i}:H{i}').Value = ((i-6, p['type'], p['tax'], p['title'], desc, valor, p['jur'], rec),)
        s.Hyperlinks.Add(s.Cells(i, 4), '', ref(p['destino'], 'A1'), 'Abrir evidência', p['title'])
        if 'termo_wgm' in doc:
            continue
        fundo = 16117487 if i % 2 else 16777215
        s.Range(f'A{i}:H{i}').Interior.Color = fundo
        s.Cells(i, 4).Font.Color = 7554560
        s.Cells(i, 7).Font.Bold = p['jur'] == 'Não Pacificado'
        s.Cells(i, 2).Font.Color = 5534992 if p['type'] == 'Oportunidade' else 2253727
        s.Cells(i, 6).Font.Color = 6240798
        if not p['totalizar']:
            s.Cells(i, 6).Interior.Color = 14348799
            s.Cells(i, 6).Font.Color = 2059166
    s.Range(f'A7:A{fim}').NumberFormat = '00'
    s.Range(f'F7:F{fim}').NumberFormat = MOEDA
    s.Range('F4').NumberFormat = MOEDA
    for col, largura in enumerate(LARGURAS_GRADE, 1):
        s.Columns(col).ColumnWidth = largura
    s.Range(f'A7:H{fim}').WrapText = True
    s.Range(f'A7:H{fim}').VerticalAlignment = -4108
    if 'termo_wgm' not in doc:
        s.Range(f'A7:H{fim}').Rows.AutoFit()
        for i in range(7, fim+1):
            s.Rows(i).RowHeight = max(44, s.Rows(i).RowHeight + 9)
    tabela.ShowAutoFilter = True
    s.Range(f"A{fim+1}:H{fim+6}").EntireRow.Hidden = False
    s.Rows(fim+1).RowHeight = 9
    s.Range(f"A{fim+7}:H{doc['receita']-1}").EntireRow.Hidden = True
    for i, (nome, pontos) in enumerate(totalizar(lista), fim+2):
        a = s.Range(f'A{i}:H{i}')
        a.Interior.Color = 6240798 if i == fim+4 else 15855337
        a.Font.Color = 16777215 if i == fim+4 else 6240798
        a.RowHeight = 38
        a.VerticalAlignment = -4108
        a.WrapText = True
        a.Font.Bold = True
        s.Cells(i, 4).Value = nome
        s.Cells(i, 5).Value = ('Total nominal, inclusive estimativas' if nome != 'Teses judiciais'
                               else 'Não pacificadas. Dependem de decisão aplicável.')
        if (doc.get('escopo_wgm') or {}).get('potencial'):
            s.Cells(i,5).Value = 'Potencial após sobreposições. Inclui estimativas e não representa caixa disponível.'
        refs = [ref(p['destino'], p['celula']) for p in pontos]
        refs.extend('-'+str(p['abatimento']) for p in pontos if p.get('abatimento'))
        s.Cells(i, 6).Formula = '=ROUND(SUM(' + (','.join(refs) or '0') + '),2)'
        s.Cells(i, 6).NumberFormat = MOEDA
        s.Cells(i, 8).Value = ('Não equivale a dívida constituída.' if nome == 'Riscos' else
                              'Benefícios futuros e cenários alternativos ficam fora da soma.')
        for p in pontos:
            if p.get('ressalva'):
                s.Cells(i, 8).Value = p['ressalva']
    s.Rows(fim+6).RowHeight = 5
    s.PageSetup.PrintArea = f'A1:H{fim+5}'
    adaptar(s, lista, doc['fim_receita'] + 5,
            texto_da_evidencia='termo_wgm' in doc and bool((doc.get('escopo_wgm') or {}).get('potencial')),
            situacoes_revisadas=doc.get('situacoes_sumario', {}))
    if 'termo_wgm' in doc:
        import termo_wgm
        termo_wgm.montar(b, doc['termo_wgm'], MOEDA)
        _cabecalho_comercial(s, doc, lista)
        _formatar_grade(s, lista)
        for p in lista:
            _formatar_evidencia(b, b.Sheets(p['destino']), p)
    s.Activate()
    if 'termo_wgm' in doc:
        b.Application.ActiveWindow.Zoom = 75
        b.Application.ActiveWindow.DisplayGridlines = False
    b.Application.Goto(s.Range('A1'), True)


def conferir(b, doc, lista, detalhe=True, log=None):
    s = b.Worksheets(1)
    exigir(not set(doc.get('auxiliares_excluidos', ())).intersection(sh.Name for sh in b.Worksheets),
           'auxiliar exclusivo de ponto retirado permaneceu no arquivo')
    fim = len(lista)+6
    exigir(not s.Range(f'A6:H{fim}').MergeCells and s.ListObjects(1).Range.Rows.Count == len(lista)+1,
           'filtro ou mesclagem')
    exigir(not b.LinkSources(1), 'vínculos externos')
    for p in doc['pontos']:
        if p['id'] not in {item['id'] for item in lista}:
            for nome, area in p['blocos']:
                if not any([nome, area] in item['blocos'] for item in lista):
                    exigir(not b.Application.WorksheetFunction.CountA(b.Sheets(nome).Range(area)),
                           'dados residuais de ponto retirado')
    exigir(tuple(s.Range('A6:H6').Value2[0]) == COLUNAS, 'cabeçalhos')
    exigir(s.Range('F4').Text == br(doc['faturamento']), 'faturamento')
    cabecalho = cabecalho_faturamento(doc)
    if cabecalho and 'termo_wgm' in doc:
        exigir(s.Range('G4').Value2 == doc['periodo_receita'] and s.Range('H4').Value2 == cabecalho,
               'período, competências ou fontes divergentes no cabeçalho')
    termo = estilo = None
    if 'termo_wgm' in doc:
        import termo_wgm
        termo = termo_wgm.conferir(b, doc['termo_wgm'])
        estilo = _conferir_estilo(b, s, doc, fim)
    textos, dinamicas, detalhes = {}, 0, {}
    for p in lista:
        r = p['ordem'] + 6
        sh = b.Sheets(p['destino'])
        grade = s.Range(f'A{r}:H{r}').Value2[0]
        desc, rec = _grade_textos(doc, p)
        exigir(grade == (p['ordem'], p['type'], p['tax'], p['title'], desc, p['v'], p['jur'], rec),
               f'grade divergente {r}: {grade}')
        if (doc.get('escopo_wgm') or {}).get('potencial'):
            exigir((sh.Range('A9').Value2, sh.Range('A10').Value2) == (p['desc'], p['rec']),
                   f'textos integrais ausentes na evidência {r}')
        exigir(s.Cells(r, 1).Text == f"{r-6:02}" and sh.Range('A1').Value2.startswith(f"{r-6:02}   " + p['title']),
               'numeração ou título')
        exigir(sh.Range('A2').Value2 == p['contexto'] + '   •   ' + p['jur'] + '   •   ' + p['condicao'],
               'subtítulo ausente ou divergente em ' + sh.Name)
        exigir(s.Cells(r, 4).Hyperlinks(1).SubAddress == ref(sh.Name, 'A1') and
               any(h.SubAddress == ref(s.Name, 'D'+str(r)) for h in sh.Hyperlinks), 'ida ou volta ' + sh.Name)
        if estilo:
            titulo_evidencia = sh.Range('A1')
            voltar = next(h.Range for h in sh.Hyperlinks if h.SubAddress == ref(s.Name, 'D'+str(r)))
            sh.Activate()
            janela = b.Application.ActiveWindow
            exigir(titulo_evidencia.Font.Name == 'Calibri' and titulo_evidencia.Font.Size == 17
                   and titulo_evidencia.Font.Bold and titulo_evidencia.Font.Color == _cor_excel('FFFFFF')
                   and titulo_evidencia.Interior.Color == _cor_excel('1E3A5F')
                   and voltar.Font.Name == 'Calibri' and voltar.Font.Size == 11 and voltar.Font.Bold
                   and voltar.Font.Color == _cor_excel('096780') and janela.Zoom == 85 and not janela.DisplayGridlines,
                   'estilo ou visualização da evidência '+sh.Name)
        real = s.Cells(r, 6).Text
        exigir(real == (br(p['v']) if p['v'] is not None else ''), f'moeda {r}: {real}')
        textos[p['id']] = real
        if p['v'] is not None:
            cel = sh.Range(p['celula'])
            exigir(cel.Value2 == p['v'] and cel.Text in (real, real[3:]), sh.Name+' valor exibido '+cel.Text)
        for end in p.get('taxas_mistas', []):
            exigir(not sh.Range(end).Text, 'alíquota mista exibida')
        for end, txt in p.get('controle', {}).items():
            exigir(sh.Range(end).Text == txt, sh.Name + ' ' + end + ' exibe ' + sh.Range(end).Text)
        if p['radar']:
            j = p['adaptador']
            esperado = (p['id'], p['name'], p['tax'], ' | '.join((p['title'],p['tax'],p['jur'],p['desc'],p['rec'])),
                        p['v'], None, p['grade'], p['law'])
            exigir(s.Range(f'A{j}:H{j}').Value2[0] == esperado, 'adaptador ' + p['title'])
        exigir(sh.PivotTables().Count == p['pivots'], 'dinâmica ausente')
        for pt in sh.PivotTables():
            dinamicas += 1
            exigir(pt.EnableDrilldown and pt.PivotCache().SourceType == 1, 'fonte ou detalhe')
            if detalhe:
                if log:
                    log(f'Conferindo detalhe {dinamicas} de {sum(x["pivots"] for x in lista)}…')
                sh.Activate()
                bloco = pt.DataBodyRange
                alvo = bloco.Cells(1, 1)
                if not isinstance(alvo.Value2, (float,int)):
                    alvo = bloco.Cells(bloco.Rows.Count, 1)
                alvo.ShowDetail = True
                extra = b.ActiveSheet
                exigir(extra.Name != sh.Name and extra.UsedRange.Rows.Count > 1, 'detalhe ' + sh.Name)
                detalhes[p['id']] = extra.UsedRange.Rows.Count - 1
                extra.Delete()
    totais = {}
    for i,(nome,pontos) in enumerate(totalizar(lista),fim+2):
        esperado = sum(liquido(p) for p in pontos)
        totais[nome] = s.Cells(i,6).Text
        exigir(totais[nome] == br(esperado), nome+' '+totais[nome])
    auxiliares = {}
    for nome, formatos in doc.get('formatos', {}).items():
        aux = b.Sheets(nome)
        for intervalo in formatos['dinheiro']:
            campo = aux.Range(intervalo)
            exigir(campo.NumberFormat == '#.##0,00', nome + ' formato ' + intervalo + ' ' + str(campo.NumberFormat))
            cel = campo.Cells(1, 1)
            if isinstance(cel.Value2, (int, float)):
                exigir(re.fullmatch(r'-?[0-9.]+,[0-9]{2}', cel.Text), nome + ' ' + intervalo + ' ' + cel.Text)
                auxiliares[nome + ' ' + intervalo] = cel.Text
    relatorio = dict(auxiliares=auxiliares, valores=textos, totais=totais, dinamicas=dinamicas, detalhes=detalhes)
    if termo is not None:
        relatorio['termo'] = termo
    if estilo is not None:
        relatorio['estilo_executivo'] = estilo
    if cabecalho:
        relatorio['faturamento'] = dict(valor=doc['faturamento'], meses=doc['meses_faturamento'],
                                      periodo=doc['periodo_receita'], fontes=doc['fontes_faturamento'])
    return relatorio


def examinar_xml(path):
    with ZipFile(path) as z:
        abas = {x.get('name') for x in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')}
        exigir(b'#REF!' not in z.read('xl/workbook.xml'), 'nome definido inválido')
        links = formulas = 0
        for k in z.namelist():
            if re.fullmatch(r'xl/worksheets/sheet\d+.xml', k):
                xml = z.read(k)
                exigir(b't="e"' not in xml and b'#REF!' not in xml, 'erro Excel em '+k)
                formulas += xml.count(b'<f>') + xml.count(b'<f ')
                for loc in re.findall(rb'<hyperlink [^>]*location="([^"]+)"', xml):
                    if b'!' not in loc:
                        continue
                    from html import unescape
                    exigir(unescape(loc.decode()).rsplit('!',1)[0].strip("'").replace("''","'") in abas, str(loc))
                    links += 1
            if k.startswith('xl/pivotCache/pivotCacheDefinition'):
                src = ET.fromstring(z.read(k)).find('.//{*}worksheetSource')
                exigir(src is not None and (src.get('sheet') in abas or src.get('name')), 'cache sem fonte')
        exigir(not re.search(rb'#\.##000|00,000%', z.read('xl/styles.xml')), 'formato incompatível')
        return dict(links=links, formulas=formulas, abas=len(abas))


def conferir_vba(origem, saida):
    with ZipFile(origem) as antes, ZipFile(saida) as depois:
        if antes.read('xl/vbaProject.bin') == depois.read('xl/vbaProject.bin'):
            return
        exigir(not any('vbaProjectSignature' in k for k in antes.namelist()),
               'a assinatura do projeto VBA precisa de nova validação')
    # O Excel recompila o projeto ao salvar, inclusive quando o código é idêntico.
    from oletools.olevba import VBA_Parser
    def modulos(caminho):
        vba = VBA_Parser(str(caminho))
        try:
            def conteudo(nome, codigo):
                # Ao salvar um formulário o Excel recria os dois GUIDs de VB_Base.
                # Não normalizar declarações, corpo, nomes ou atributos de outros módulos.
                if nome.lower().endswith('.frm'):
                    guid = r'\{[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\}'
                    codigo = re.sub(r'(?m)^Attribute VB_Base = "0'+guid+guid+r'"(?=\r?$)',
                                    'Attribute VB_Base = "0{GUID}{GUID}"',codigo,count=1)
                return nome, codigo
            return sorted(conteudo(nome, codigo) for _, _, nome, codigo in vba.extract_macros())
        finally:
            vba.close()
    original = modulos(origem)
    exigir(original and original == modulos(saida), 'o código VBA do modelo foi alterado')


def conferir_recortes(origem, doc, lista):
    """Recupera o intervalo físico da dinâmica nas fontes antigas sem mapa de exclusão."""
    from posixpath import dirname, basename, join, normpath
    from openpyxl.utils.cell import range_boundaries
    retirar = [p for p in doc['pontos'] if p['id'] not in {x['id'] for x in lista}
                and not p.get('recorte_validado')]
    if not retirar:
        return
    with ZipFile(origem) as z:
        def xml(n):
            return ET.fromstring(z.read(n))
        def rels(n, tipo):
            rel = join(dirname(n), '_rels', basename(n) + '.rels')
            if rel not in z.namelist():
                return {}
            return {r.get('Id'): normpath(join(dirname(n), r.get('Target'))).lstrip('/')
                    for r in xml(rel) if r.get('Type').endswith('/' + tipo) and not r.get('TargetMode')}
        livro = 'xl/workbook.xml'
        folhas = rels(livro, 'worksheet')
        abas = {s.get('name'): folhas[s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]
                for s in xml(livro).findall('.//{*}sheet')}
        fontes, tabelas, vinculos = {}, {}, {}
        comerciais = {p['aba'] for p in doc['pontos']}
        auxiliares = set(abas) - comerciais - {next(iter(abas))}
        for nome, folha in abas.items():
            for arquivo in rels(folha, 'table').values():
                tab = xml(arquivo)
                chave = tab.get('displayName', '').casefold()
                exigir(chave and chave not in tabelas, 'nome de tabela ambíguo')
                tabelas[chave] = nome, tab.get('ref')
            if nome in comerciais:
                vinculos[nome] = [(alvo.strip("'").replace("''","'"), cel)
                                  for h in xml(folha).findall('.//{*}hyperlink')
                                  if '!' in h.get('location','')
                                  for alvo,cel in [h.get('location').rsplit('!',1)]]
        remover = set()
        for nome, folha in abas.items():
            fontes[nome] = []
            for pt in rels(folha, 'pivotTable').values():
                caches = list(rels(pt, 'pivotCacheDefinition').values())
                exigir(len(caches) == 1, 'cache ambíguo em ' + nome)
                src = xml(caches[0]).find('.//{*}worksheetSource')
                exigir(src is not None, 'dinâmica sem origem interna')
                if src.get('name'):
                    tabela = tabelas.get(src.get('name').casefold())
                    exigir(tabela and (not src.get('sheet') or src.get('sheet') == tabela[0])
                           and (not src.get('ref') or src.get('ref') == tabela[1]),
                           'tabela dinâmica sem tabela interna inequívoca')
                    fontes[nome].append(tabela)
                    if nome in {p['aba'] for p in retirar}:
                        ligados = {a for a,c in vinculos[nome] if a in auxiliares}
                        exigir(tabela[0] in ligados, 'tabela sem vínculo com a evidência')
                        restantes = {a for outro,vs in vinculos.items() if outro != nome for a,c in vs}
                        exigir(not ligados.intersection(restantes), 'auxiliar nomeado compartilhado')
                        remover.update(ligados)
                else:
                    fontes[nome].append((src.get('sheet'), src.get('ref')))
        if remover:
            # Confirmar isolamento antes de retirar um conjunto de folhas. Referências
            # estruturadas podem existir sem hyperlink e sem nome de aba na fórmula.
            nomes = {chave for chave,(n,_) in tabelas.items() if n in remover}
            for nome in set(abas) - remover - {p['aba'] for p in retirar} - {next(iter(abas))}:
                exigir(not any(n in remover for n,_ in fontes[nome]), 'cache compartilhado com ' + nome)
                dados = z.read(abas[nome]).decode('utf-8').casefold()
                exigir(not any(n.casefold().replace("'","''")+"\'!" in dados or n.casefold()+'!' in dados
                               for n in remover) and not any(chave+'[' in dados for chave in nomes),
                       'referência compartilhada com ' + nome)
            doc['auxiliares_excluidos'] = sorted(remover)
            doc['formatos'] = {n:v for n,v in doc.get('formatos',{}).items() if n not in remover}
        for p in retirar:
            blocos = fontes[p['aba']]
            if not blocos and not p['pivots']:
                # Uma consulta direta usa o bloco contíguo iniciado no hyperlink da base.
                # O último registro deve coincidir com o alcance das fórmulas da evidência.
                from openpyxl.utils.cell import get_column_letter, coordinate_to_tuple
                formulas = [f.text or '' for f in xml(abas[p['aba']]).findall('.//{*}f')]
                for n,cel in vinculos[p['aba']]:
                    if n not in auxiliares or not re.fullmatch(r'\$?A\$?[1-9]\d*',cel):
                        continue
                    chave = re.escape(n.replace("'","''"))
                    refs = [int(v) for f in formulas for par in re.findall(
                        rf"'{chave}'!\$?[A-Z]+\$?(\d+)(?::\$?[A-Z]+\$?(\d+))?",f) for v in par if v]
                    if not refs:
                        continue
                    ini = int(cel.replace('$','')[1:])
                    linhas = {}
                    for row in xml(abas[n]).findall('.//{*}row'):
                        indices = [coordinate_to_tuple(c.get('r'))[1] for c in row.findall('{*}c') if len(c)]
                        if indices:
                            linhas[int(row.get('r'))] = max(indices)
                    restantes = set(refs)
                    while restantes:
                        exigir(ini in linhas and ini < min(restantes) and ini-1 not in linhas,
                               'intervalo de apuração não delimitado em ' + n)
                        fim = ini
                        while fim+1 in linhas:
                            fim += 1
                        exigir(fim in restantes, 'apuração parcial em ' + n)
                        largura = max(linhas[i] for i in range(ini,fim+1))
                        blocos.append((n, f'A{ini}:{get_column_letter(largura)}{fim}'))
                        restantes = {r for r in restantes if r > fim}
                        if restantes:
                            ini = min(restantes)-1
                exigir(blocos, 'consulta sem vínculo numérico de ' + p['title'])
            else:
                exigir(len(blocos) == p['pivots'], 'dinâmica sem origem em ' + p['title'])
            exigir(not p['blocos'],
                   'validar o recorte da consulta de ' + p['title'])
            for nome, area in blocos:
                if nome in remover:
                    continue
                exigir(nome in abas and area and nome not in {x['aba'] for x in doc['pontos']},
                       'fonte da dinâmica sem intervalo auxiliar definido')
                a,b,c,d = range_boundaries(area)
                exigir(a == 1 and b < d and c > a, 'intervalo não delimitado')
                for outro in lista:
                    if outro['aba'] not in vinculos:
                        continue
                    for alvo,cel in vinculos[outro['aba']]:
                        if alvo == nome and re.fullmatch(r'\$?A\$?\d+', cel) and b <= int(cel.replace('$','')[1:]) <= d:
                            exigir((nome,area) in fontes[outro['aba']] or [nome,area] in outro['blocos'],
                                   'base compartilhada sem delimitação em ' + outro['title'])
                for outra, areas in fontes.items():
                    if outra == p['aba']:
                        continue
                    for n, end in areas:
                        if n == nome:
                            exigir(end, 'fonte auxiliar sem endereço')
                            x,y,u,v = range_boundaries(end)
                            if (x,y,u,v) == (a,b,c,d):
                                outro = next((q for q in lista if q['aba'] == outra), None)
                                if outro and [nome,area] not in outro['blocos']:
                                    outro['blocos'].append([nome,area])
                                continue
                            exigir(c < x or u < a or d < y or v < b, 'a base também atende ' + outra)
                p['blocos'].append([nome, area])
            p['recorte_validado'] = True


def demonstracoes_wgm(fonte, doc, pacote, *, preparar=False):
    """Materializa a apresentação técnica uma vez, antes da seleção de venda."""
    import pythoncom
    import shutil
    from datetime import date
    from tempfile import TemporaryDirectory

    versao = assinatura([doc['sha256'], doc['diagnostico'], doc['escopo_wgm']['fontes'],
                          sha(Path(__file__).with_name('wgm_apresentacao.py'))])
    pasta = fonte.parent / ('demonstracao-' + versao)
    recibo = pasta / 'controle.json'
    if not recibo.is_file():
        if not preparar:
            return None
        exigir(sha(fonte) == doc['sha256'], 'livro de demonstrações divergente')
        pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
        try:
            with TemporaryDirectory(prefix='wgm-demonstracao-') as td:
                salvo = Path(td) / ('demonstracoes' + fonte.suffix)
                controles = _excel_sta(fonte, salvo, doc, doc['pontos'], lambda _: None, pacote=pacote)
                exigir(sha(fonte) == doc['sha256'], 'origem alterada durante a preparação')
                with TemporaryDirectory(dir=fonte.parent) as folder:
                    etapa = Path(folder) / 'pronto'
                    etapa.mkdir()
                    shutil.copyfile(salvo, etapa / salvo.name)
                    dados = dict(versao=versao, arquivo=salvo.name, sha256=sha(salvo), controles=controles)
                    (etapa / 'controle.json').write_text(json.dumps(dados, default=date.isoformat), encoding='utf8')
                    if not pasta.exists():
                        etapa.rename(pasta)
        finally:
            pythoncom.CoUninitialize()
    dados = C.ler_json(recibo)
    livro = C.fonte_cliente(pasta, dados['arquivo'])
    exigir(dados['versao'] == versao and livro.parent == pasta.resolve() and
           sha(livro) == dados['sha256'] and set(dados['controles']) == {p['id'] for p in doc['pontos']},
           'demonstração persistida alterada ou incompleta')
    controles = {}
    for ident, (ini, fim, nomes, colunas) in dados['controles'].items():
        campos = {}
        for col, (fmt, valores) in colunas.items():
            campos[int(col)] = fmt, [date.fromisoformat(v) if fmt != '@' and isinstance(v, str)
                                      and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v) else v for v in valores]
        controles[ident] = ini, fim, tuple(nomes), campos
    return livro, controles, dados['sha256']


def excel(origem, saida, doc, lista, log=print, *, pacote=None):
    import pythoncom
    import gc
    import copy
    from tempfile import TemporaryDirectory
    doc = copy.deepcopy(doc)
    log('Conferindo os intervalos das evidências selecionadas…')
    conferir_recortes(origem, doc, lista)
    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        with TemporaryDirectory(prefix='pf-excel-') as pasta:
            local = Path(pasta) / saida.name
            controles = None
            if doc.get('escopo_wgm') and pacote:
                resultado = demonstracoes_wgm(origem, doc, pacote)
                exigir(resultado, 'prepare as demonstrações na atualização do painel')
                origem, controles, hash_livro = resultado
                log('Reutilizando as demonstrações conferidas na atualização…')
            qa = _excel_sta(origem, local, doc, lista, log, controles_wgm=controles)
            if controles:
                exigir(sha(origem) == hash_livro, 'demonstração alterada durante a geração')
                qa['demonstracoes_sha256'] = hash_livro
            import shutil
            shutil.copyfile(local, saida)
            exigir(sha(local) == sha(saida), 'cópia da planilha divergente')
            return qa
    finally:
        gc.collect()
        pythoncom.CoUninitialize()


def _pronto_excel(app):
    """Aguarda o estado Ready do Excel privado antes de enviar comandos de arquivo."""
    import pythoncom
    import time
    limite = time.monotonic() + 10
    while True:
        pythoncom.PumpWaitingMessages()
        try:
            if app.Ready:
                return
        except pythoncom.com_error as e:
            if e.hresult not in (-2146777998, -2147418111) and (e.excepinfo or [None])[-1] != -2146777998:
                raise
        if time.monotonic() >= limite:
            raise ValueError('Excel privado ocupado antes da operação de arquivo. Última entrega preservada.')
        time.sleep(.1)


def _excel_sta(origem, saida, doc, lista, log, preparar=None, *, pacote=None, controles_wgm=None):
    import win32com.client
    import sys
    import wgm_apresentacao
    corrigir_formatos(origem, saida)
    log('Abrindo a cópia local no Excel privado…')
    app = win32com.client.DispatchEx('Excel.Application')
    b = None
    try:
        _pronto_excel(app)
        app.Visible = app.DisplayAlerts = app.ScreenUpdating = app.EnableEvents = False
        app.AutomationSecurity = 3
        _pronto_excel(app)
        b = app.Workbooks.Open(str(saida.resolve()), UpdateLinks=0)
        app.Calculation = -4135
        auto = app.AutoCorrect.AutoFillFormulasInLists
        try:
            app.AutoCorrect.AutoFillFormulasInLists = False
            if preparar:
                preparar(b)
            if pacote:
                log("Padronizando cabeçalhos e datas pelas bases assinadas…")
                controles_wgm = wgm_apresentacao.preparar(b, doc, lista, pacote, _ler_base_apresentacao, exigir)
            else:
                log(f'Montando {len(lista)} evidências, vínculos e totais…')
                montar(b, doc, lista)
        finally:
            app.AutoCorrect.AutoFillFormulasInLists = auto
        app.CalculateFull()
        log('Conferindo a seleção no Excel')
        if not pacote:
            conferir(b, doc, lista, False)
        app.Calculation = -4105
        b.Save()
        b.Close(False)
        b = None
        log('Verificando fórmulas e vínculos no arquivo gravado…')
        qa = examinar_xml(saida)
        if origem.suffix.lower() == '.xlsm':
            conferir_vba(origem, saida)
        _pronto_excel(app)
        b = app.Workbooks.Open(str(saida.resolve()), UpdateLinks=0, ReadOnly=True)
        app.Calculation = -4135
        app.CalculateFull()
        if pacote:
            wgm_apresentacao.conferir(b, lista, controles_wgm, exigir)
            return controles_wgm
        log('Testando a abertura dos detalhes das tabelas dinâmicas…')
        qa.update(conferir(b, doc, lista, log=log))
        if controles_wgm:
            qa["apresentacao_wgm"] = wgm_apresentacao.conferir(b, lista, controles_wgm, exigir)
        return qa
    finally:
        falha = sys.exception()
        try:
            try:
                if b is not None:
                    _pronto_excel(app)
                    b.Close(False)
            finally:
                b = None
                _pronto_excel(app)
                app.Quit()
        except Exception as limpeza:
            if falha is None:
                raise
            falha.add_note('Falha ao liberar o Excel privado: ' + str(limpeza))
        finally:
            app = None


def assinatura_tecnica(cart):
    # A trilha de atualização e a projeção comercial não mudam o livro de origem.
    tecnico = {k: v for k, v in cart.items() if k != 'atualizacao_incremental'}
    tecnico['itens'] = [{k: v for k, v in it.items() if k != 'grupo_comercial'} for it in cart['itens']]
    return assinatura(tecnico)


def conferir_carteira(doc, cart, *, pasta=None, atualizar=False):
    if doc.get('escopo_wgm'):
        _conferir_escopo(doc,cart,Path(pasta))
    if doc.get('recortes'):
        _conferir_recortes_revistos(doc, Path(pasta), cart)
    vinculada = doc['carteira'] in (assinatura(cart), assinatura_tecnica(cart))
    if not vinculada and pasta:
        # A atualização incremental acrescenta campos derivados depois do congelamento.
        # Reproduzir a transformação da cópia assinada. Nenhum valor ou recorte livre é ignorado.
        import atualizacao_pf as A
        import arquivos_producao as AP
        d = AP.diagnostico(Path(pasta).parent)
        pac = d / AP.ANALISE / 'Execucoes PF' / 'diagnosticos' / cart['versao_diagnostico']
        julg, dados = A._fontes(d, pac, cart)
        for arquivo in (Path(pasta) / 'revisoes_incrementais').glob('*.json'):
            original = C.ler_json(arquivo)
            if (not original or not original.get('itens') or sha(arquivo)!=arquivo.stem or
                    doc['carteira'] not in (assinatura(original),assinatura_tecnica(original))):
                continue
            mapa = {i['id']: i for i in original['itens']}
            A._preparar_teses(mapa, julg)
            for i in cart['itens']:
                k = i['id']
                if 'demonstracao_wgm' in i and k in mapa:
                    a = dados.get(k, {})
                    mapa[k]['demonstracao_wgm'] = A._confronto(a, a.get('valor'))
                if i.get('revisao_material') and k in mapa:
                    # O vínculo da aprovação é verificado por processar contra a projeção comercial.
                    mapa[k]['revisao_material'] = i['revisao_material']
            vinculada = assinatura_tecnica(original) == assinatura_tecnica(cart)
            break
    exigir(vinculada,
           'carteira mudou desde a validação das evidências')
    grupos = {i['id']: i.get('grupo_comercial') for i in cart['itens']}
    for p in doc['pontos']:
        exigir(all(not grupos.get(k) or grupos[k] == p['tax'] or
                   (atualizar and grupos[k] == grupo_comercial(next(i for i in cart['itens'] if i['id'] == k)))
                   for k in p['origens']),
               'grupo comercial diverge da evidência de ' + p['title'])


def _historico_certificado(inc, itens):
    # Antes/depois pertencem à data de aplicação da regra. Nunca os usar para totalizar.
    grupos = {i['id']: i.get('grupo_comercial') for i in itens}
    historico = {}
    for chave, registro in inc.get('mudancas', {}).items():
        linha = dict(registro)
        if linha.get('regra') == 'tributo':
            linha['grupo_comercial_vigente'] = grupos.get(linha['id'])
            linha['escopo'] = 'Antes e depois registram a migração. A emissão usa o grupo comercial vigente.'
        historico[chave] = linha
    return historico


def conformidade(cart, decisoes, doc, selecao, publicacao):
    import atualizacao_pf as A
    inc = cart[A.CAMPO]
    regras = {r['id']: r for r in A.regras()}
    aplicadas = {}
    for cod, recibo in inc['recibos'].items():
        k, item = cod.split('/', 1)
        regra = regras[k]
        grupo = aplicadas.setdefault(k, dict(categoria=A.categoria(regra), revisao=regra['revisao'],
                                             resultado='Conferido', itens=[]))
        grupo['itens'].append(item)
    aplicadas['monetizacao'] = dict(categoria='B', revisao=regras['monetizacao']['revisao'],
                                     resultado='Conciliada e vinculada às fontes')
    efetivos = C.aplicar(cart, decisoes)['itens']
    preservadas = {i['id']:i['estado'] for i in efetivos if i['estado'] in ('mantida','descartada')
                   and not i.get('revisao_material')}
    renovadas = {i['id']:i['estado'] for i in efetivos if i.get('revisao_material')
                 and i['estado'] in ('mantida','descartada')}
    return dict(publicacao=publicacao, versao_diagnostico=inc['origem'], pacote=doc['diagnostico'],
                segregados={k:v for k,v in retidos(doc,cart,decisoes).items() if k not in selecao['sumario']},
                para_aceite=sorted(set(retidos(doc,cart,decisoes)) & set(selecao['sumario'])),
                condicionados=sorted(set((doc.get('escopo_wgm') or {}).get('condicionados',{})) & set(selecao['sumario'])),
                origens={p['id']: p['origens'] for p in doc.get('pontos', [])}, arquivados=sorted(doc.get('arquivados', {})),
                melhorias=aplicadas, evidencias_reutilizadas=selecao['sumario'], fonte=doc['sha256'],
                alteracoes=_historico_certificado(inc, cart['itens']), aprovacoes_preservadas=preservadas,
                decisoes_renovadas=renovadas, decisoes_sha256=assinatura(decisoes),
                ia_adicional=dict(despachos=0, tokens=0), gravacao_radar=False)


def conferir_html(md, html):
    """Confere a saída renderizada além da conferência do Markdown contra o pacote."""
    from html import unescape
    from collections import Counter
    bruto = html.read_text(encoding='utf-8-sig')
    texto = unescape(re.sub('<[^>]*>', '', bruto)).replace('\xa0', ' ')
    def valores(t):
        return Counter(re.findall(r'R\$\s*([\d.]+,\d{2})', t))
    original = md.read_text(encoding='utf-8-sig')
    exigir('<html' in bruto.lower() and len(texto.strip()) >= 60 and
           valores(texto) == valores(original), 'HTML incompleto ou diferente do e-mail conferido')


def gerar(manifesto, cart, decisoes, pasta, log=print, *, confirmar=None, email=None):
    """Materializa só a seleção. Publica uma pasta inteira por renomeação local."""
    import arquivos_producao as AP
    manifesto = Path(manifesto).resolve()
    d = AP.diagnostico(manifesto.parent.parent)
    pasta = AP.historico(d)
    import atualizacao_pf as A
    publicacao = A.publicacao_ativa(profunda=True)
    exigir(confirmar and email, 'geração somente pela seleção validada do Painel Final')
    exigir(manifesto.name == 'evidencias_wgm.json' and manifesto.parent.name == '_controle_fluxo',
           'índice fora da carteira de produção')
    exigir(manifesto.parent == AP.interna(d) / AP.CONTROLE, 'atualize a organização pelo painel')
    carteira = AP.carteira(d)
    dec = manifesto.parent / C.ARQ_DECISOES
    log('Validando assinaturas do diagnóstico, das memórias e da seleção…')
    A.exigir(carteira, dec)
    exigir(C.carregar(carteira) == cart and C.ler_decisoes(dec) == decisoes, 'seleção divergente')
    doc = json.loads(manifesto.read_text(encoding='utf-8-sig'))
    fonte = (manifesto.parent / doc['arquivo']).resolve()
    fonte.relative_to(manifesto.parent)
    exigir(sha(fonte) == doc['sha256'], 'evidência modificada desde a validação')
    conferir_carteira(doc, cart, pasta=manifesto.parent)
    from cabecalho_sumario import comprovar_cobertura_legada
    cobertura_legada = comprovar_cobertura_legada(d.parent, doc)
    doc.update(cobertura_legada)
    canais = {nome: projetar(doc, cart, decisoes, nome) for nome in ('sumario', 'email', 'radar')}
    lista = canais['sumario']
    exigir(lista and canais['email'], 'selecione itens para o Sumário e para o e-mail. Entrega anterior preservada')
    import layout_auto
    import termo_wgm
    layout = layout_auto.layout_do_cliente(d.parent)
    layout_sha = sha(layout) if layout else None
    dados_layout = C.ler_json(layout) if layout else {}
    exigir(isinstance(dados_layout, dict), 'layout inválido para conferir a autorização do Termo')
    doc['termo_wgm'] = termo_wgm.configurar(
        fonte, lista, cart, dados_layout, (cart.get('cliente') or {}).get('modelo'))
    nomes = AP.nomes(d, fonte.suffix.lower())
    radar = {p['id'] for p in canais['radar'] if p['radar']}
    for p in lista:
        p['radar'] = p['id'] in radar
    selecao = {k: [p['id'] for p in v if k != 'radar' or p['radar']] for k,v in canais.items()}
    selecao['termo'] = [p['id'] for p in doc['termo_wgm'].get('linhas', [])]
    versoes = {p.name: sha(p) for p in (Path(__file__), Path(C.__file__), Path(__file__).with_name('gerar_entrega.py'))}
    versoes['cabecalho_sumario.py'] = sha(Path(__file__).with_name('cabecalho_sumario.py'))
    versoes['termo_wgm.py'] = sha(Path(termo_wgm.__file__))
    versoes['executivo_evox.html'] = sha(Path(__file__).resolve().parents[1]/'email/assets/executivo_evox.html')
    versoes['wgm_apresentacao.py'] = sha(Path(__file__).with_name('wgm_apresentacao.py'))
    anterior = manifesto.parent / 'radar_importado.json'
    versoes['arquivos_producao.py'] = sha(Path(AP.__file__))
    versoes['catalogo'] = sha(catalogo_radar())
    versoes['estrategia_tributos.py'] = sha(Path(__file__).with_name('estrategia_tributos.py'))
    financeiro = manifesto.parent / 'monetizacao.json'
    if financeiro.is_file():
        versoes['monetizacao.json'] = sha(financeiro)
    certificado = conformidade(cart, decisoes, doc, selecao, publicacao)
    universo = {i['id'] for i in cart['itens']}
    ordens = {p['id']: set(p['origens']) for p in doc['pontos']}
    certificado['cobertura_comercial'] = {}
    for canal, exibidos in selecao.items():
        origens_exibidas = set().union(*(ordens[k] for k in exibidos))
        certificado['cobertura_comercial'][canal] = dict(
            apontamentos=len(exibidos), origens=len(origens_exibidas), universo=len(universo),
            fora_do_canal=sorted(universo - origens_exibidas))
    if cabecalho_faturamento(doc):
        certificado['cobertura_faturamento'] = {k:doc[k] for k in (
            'faturamento','meses_faturamento','periodo_receita','fontes_faturamento',
            'competencias_faturamento','competencias_janela')}
        certificado['cobertura_faturamento']['descricao'] = cabecalho_faturamento(doc)
    certificado['selecao_termo'] = selecao['termo']
    certificado['autorizacao_termo_sha256'] = layout_sha
    if (doc.get('escopo_wgm') or {}).get('potencial'):
        for canal in ('sumario','email'):
            selecionados = {i['id'] for i in C.para_canal(cart,decisoes,canal)['itens'] if i['ativo']}
            exibidos = {k for p in canais[canal] for k in p['origens']}
            faltam = selecionados-exibidos
            exigir(not (exibidos-selecionados) and faltam<=set(retidos(doc,cart,decisoes)),
                   'origem selecionada omitida sem justificativa no canal '+canal)
            exigir(not any(p['id'] in faltam and p['v'] is not None and not cart.get('aprovacao_obrigatoria')
                           and p['id'] not in (doc['escopo_wgm']['segregados']) and not p.get('dependencias')
                           for p in doc['pontos']),'potencial demonstrado omitido')
        certificado['potencial'] = {nome:br(sum(liquido(p) for p in grupo)) for nome,grupo in totalizar(lista)}
        certificado['referencias_sem_soma'] = {p['id']:p['condicao'] for p in lista if not p['totalizar']}
    from datetime import date
    cadastro = d.parent / '1. Documentos/Dados/situacao_fiscal.json'
    comunicacao = (cadastro, manifesto.parent/'comunicacao.json', AP.interna(d)/'_base/modelo_sumario.json')
    def fontes_email():
        return [date.today().isoformat(), *(sha(p) if p.is_file() else None for p in comunicacao)]
    certificado['fontes_email'] = fontes_email()
    cfg = C.ler_json(comunicacao[1], {}) or {}
    exigir(isinstance(cfg, dict), 'configuração comercial inválida')
    if comunicacao[1].is_file():
        exigir(sha(comunicacao[1]) == certificado['fontes_email'][2], 'dados comerciais alterados')
    doc['situacoes_sumario'] = _situacoes_sumario(cfg, lista)
    certificado['situacoes_sumario'] = {
        'revisadas': {k: assinatura(t) for k,t in doc['situacoes_sumario'].items()},
        'texto_da_origem': [p['id'] for p in lista if p['id'] not in doc['situacoes_sumario']]}
    certificado['detalhes_email'] = [i['id'] for i in canal_wgm(doc,cart,decisoes,'email')['itens']
                                     if i['ativo'] and i['canais']['detalhar_email']]
    certificado['geradores'] = versoes
    certificado['destinos_conferidos'] = {k: str(d / n) for k,n in nomes.items()}
    origem = dict(carteira_sha256_origem=sha(carteira), decisoes_sha256_origem=sha(dec))
    entradas = (sha(manifesto), sha(financeiro))
    chave = assinatura([entradas, certificado, selecao, sha(anterior) if anterior.is_file() else None])
    def vigente():
        confirmar()
        exigir(fontes_email() == certificado['fontes_email'], 'dados comerciais alterados durante a geração')
        atual_layout = layout_auto.layout_do_cliente(d.parent)
        exigir(layout == atual_layout and (sha(atual_layout) if atual_layout else None) == layout_sha,
               'autorização do Termo alterada durante a geração')
        exigir(entradas == (sha(manifesto), sha(financeiro)), 'fonte de montagem alterada')
        exigir(publicacao == A.publicacao_ativa(profunda=True), 'publicação mudou durante a geração')
    pasta.mkdir(exist_ok=True, parents=True)
    alvo = pasta / ('Revisão ' + chave[:16])
    exigir(fonte.suffix.lower() in ('.xlsx', '.xlsm'), 'formato não suportado')
    arq = alvo / nomes['sumario']
    if alvo.exists():
        res = json.loads((alvo / '_revisao/resultado.json').read_text('utf-8-sig'))
        exigir(res['chave'] == chave and sha(arq) == res['sha256'] and
               all(sha(alvo / k) == v for k,v in res['arquivos'].items()), 'entrega anterior alterada')
        exigir(arq.name in res['arquivos'] and (not canais['email'] or
               {'E-mail.md', nomes['email_html']} <= res['arquivos'].keys()), 'faltam arquivos no certificado')
        caminho_cert = alvo / '_revisao/certificado.json'
        # Uma falha só na troca do par permite reaproveitar a montagem já conferida.
        salvo = json.loads(caminho_cert.read_text('utf-8-sig')) if caminho_cert.exists() else res['conferencia']
        exigir(assinatura(salvo) == res['certificado_sha256'] and salvo['controles'] == res['qualidade']
               and salvo['arquivos'] == res['arquivos'] and all(assinatura(salvo[k]) == assinatura(v) for k,v in certificado.items()),
               'certificado da entrega anterior divergente')
        def confirmar_troca():
            A.exigir(carteira, dec)
            vigente()
        return AP.disponibilizar(d, alvo, dict(res, **origem), salvo, confirmar_troca)
    with tempfile.TemporaryDirectory(dir=pasta, prefix='.montando-') as tmp:
        pasta_tmp = Path(tmp) / 'validacao'
        rev = pasta_tmp / '_revisao'
        rev.mkdir(parents=True)
        planilha = pasta_tmp / arq.name
        qa = excel(fonte, planilha, doc, lista, log,
                   pacote=manifesto.parent.parent / "Execucoes PF" / "diagnosticos" / doc["diagnostico"])
        if 'potencial' in certificado:
            exigir(qa['totais']==certificado['potencial'] and
                   qa['valores']=={p['id']:br(p['v']) if p['v'] is not None else '' for p in lista},
                   'o Excel não reproduziu o potencial e a seleção conferidos')
        previa = conferir_radar(planilha, lista)
        C.gravar_atomico(rev / 'previa_radar.json', previa)
        qa['radar'] = {'catalogados': len(previa['catalogo']), 'avulsos': previa['avulsos']}
        resultado = dict(chave=chave, pasta=str(alvo), sumario=str(arq), sha256=sha(planilha),
                         versao_diagnostico=doc['diagnostico'], versao_skill=publicacao['versao'],
                         geradores=versoes, evidencias=doc['sha256'], selecao=selecao,
                         comunicacao_sha256=certificado['fontes_email'][2],
                         gerado=datetime.now().astimezone().isoformat(), qualidade=qa,
                         radar='Somente prévia local. Gravação não autorizada.')
        if email and canais['email']:
            resultado.update(email(pasta_tmp, alvo, canais['email'], doc))
            conferir_html(pasta_tmp / 'E-mail.md', pasta_tmp / 'E-mail.html')
            if 'potencial' in certificado:
                from html import unescape
                corpo = unescape(re.sub('<[^>]*>',' ',(pasta_tmp/'E-mail.html').read_text('utf-8-sig')))
                corpo = ' '.join(corpo.split())
                for nome,grupo in totalizar(canais['email']):
                    valor = sum(liquido(p) for p in grupo)
                    exigir(not valor or br(valor) in corpo,'total ausente no e-mail para '+nome)
            (pasta_tmp / 'E-mail.html').rename(pasta_tmp / nomes['email_html'])
            resultado['email_html'] = str(alvo / nomes['email_html'])
            qa['email'] = 'Markdown conferido contra o pacote e valores conferidos no HTML'
        else:
            qa['email'] = 'Nenhum item selecionado no canal'
        resultado['arquivos'] = {p.name: sha(p) for p in pasta_tmp.iterdir() if p.is_file()}
        anterior = manifesto.parent / 'radar_importado.json'
        if anterior.is_file():
            resultado['proposta_radar'] = diferencas_radar(json.loads(anterior.read_text('utf-8-sig')), lista)
        C.gravar_atomico(rev / 'selecao.json', lista)
        exigir(qa.get('abas') and not previa['gravacao_autorizada'], 'conferência final incompleta')
        certificado.update(arquivos=resultado['arquivos'], controles=qa, gerado=resultado['gerado'],
                           radar=resultado['radar'], resultado='Conferido')
        resultado['conferencia'] = certificado
        resultado['certificado_sha256'] = assinatura(certificado)
        resultado['certificado'] = str(alvo / '_revisao/certificado.json')
        C.gravar_atomico(rev / 'resultado.json', resultado)
        exigir(sha(fonte) == doc['sha256'], 'a fonte mudou durante a montagem')
        vigente()
        exigir(all(sha(pasta_tmp / k) == v for k,v in resultado['arquivos'].items()), 'entrega alterada')
        pasta_tmp.rename(alvo)
        def confirmar_troca():
            log('Conferindo as assinaturas finais antes de substituir os dois arquivos…')
            A.exigir(carteira, dec)
            vigente()
        return AP.disponibilizar(d, alvo, dict(resultado, **origem), certificado, confirmar_troca)


def assinatura(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def diferencas_radar(anteriores, atuais):
    def mapa(pontos):
        return {p['id']: [p[k] for k in ('name', 'title', 'type', 'tax', 'jur', 'desc', 'rec', 'v', 'law', 'grade')]
                for p in pontos if p['radar']}
    a, b = mapa(anteriores), mapa(atuais)
    return {'incluir': sorted(b.keys()-a.keys()), 'retirar': sorted(a.keys()-b.keys()),
            'alterar': sorted(k for k in a.keys() & b.keys() if a[k] != b[k])}



def grupos_revisados(pacote, achados):
    """Recupera os grupos de risco do livro conferido, sem promover o livro antigo a WGM."""
    import openpyxl
    raiz = pacote.parent.parent / 'apresentacoes' / pacote.name
    mapas = {}
    for caminho in raiz.glob('*/grupos.json'):
        pasta = caminho.parent
        if not pasta.resolve().is_relative_to(raiz.resolve()):
            continue
        estado = C.ler_json(pasta / 'estado.json') or {}
        if estado.get('estado') != 'concluída' or estado.get('versao_analise') != pacote.name:
            continue
        doc = C.ler_json(caminho)
        conf = C.ler_json(pasta / 'conferencia.json') or {}
        livro = pasta / Path(estado.get('arquivo') or '').name
        if not (livro.is_file() and livro.resolve().parent == pasta.resolve()
                and livro.suffix.lower() in ('.xlsm', '.xlsx') and conf.get('falhas') == []
                and conf.get('pacote') == doc.get('pacote') == pacote.name
                and conf.get('grupos') == doc.get('grupos') and doc.get('grupos')
                and doc.get('sha_achados') == sha(pacote / 'achados.json')
                and doc.get('sha_sumario') == conf.get('sha256') == sha(livro)):
            continue
        grupos = {}
        wb = openpyxl.load_workbook(livro, read_only=True, data_only=True)
        try:
            for g in doc['grupos']:
                nome = g['nome']
                grupo = {'PIS e Cofins': 'PIS/COFINS', 'IRPJ e CSLL': 'IRPJ/CSLL',
                         'IOF': 'Outros'}.get(nome, nome)
                if grupo not in GRUPOS:
                    continue
                aba = wb[g['aba']]
                exigir(aba['A1'].value == g['titulo'] and g['titulo'].endswith('— ' + nome),
                       'título divergente na revisão de riscos')
                ids = {v.split(' · ', 1)[0] for (v,) in aba.iter_rows(min_row=11, min_col=7, max_col=7,
                       values_only=True) if isinstance(v, str) and ' · ' in v}
                exigir(ids and ids == set(g['ids']) and len(ids) == len(g['ids']) and not ids.intersection(grupos)
                       and all(achados.get(k, {}).get('tipo') == 'Risco' for k in ids),
                       'origens divergentes na revisão de riscos')
                for k in ids:
                    grupos[k] = dict(grupo=grupo, nome=nome, aba=g['aba'], fonte=doc['sha_sumario'])
        finally:
            wb.close()
        exigir(sha(livro) == doc['sha_sumario'], 'livro alterado durante a conferência')
        mapas[doc['sha_sumario']] = grupos
    exigir(len(mapas) <= 1, 'há mais de uma revisão assinada dos grupos de risco')
    return next(iter(mapas.values()), {})


def _comparar_memoria(cab, linhas, achado):
    """Reutiliza as expressões aceitas quando a consulta mede também a escrituração original."""
    from decimal import ROUND_HALF_UP
    import memoria as mem
    m = achado.get('memoria') or {}
    c = achado.get('calculo') or {}
    if (not isinstance(c, dict) or m.get('problemas') or achado.get('deducoes')
            or m.get('aproveitado') != 0 or m.get('bruto') != achado['valor']
            or m.get('liquido') != achado['valor'] or len(set(cab)) != len(cab)):
        return None
    rec = m.get('recuperacao') or {}
    credito = achado['tipo'] == 'Oportunidade' and rec.get('natureza') == 'credito_escritural'
    pares = [par for par in [('Vlr PIS','Vlr Cofins'), ('vl_pis','vl_cofins')] if set(par) <= set(cab)]
    if credito and c.get('base_coluna') and len(pares) == 1:
        orig = pares[0]
        medida = 'PIS e Cofins escriturados → crédito pela base e alíquotas da memória'
    elif (credito and rec.get('tributo') == 'IPI' and c.get('valor_coluna') == 'Vlr Possível Crédito'
          and {'Vlr IPI','Vlr Possível Crédito'} <= set(cab)):
        orig = ('Vlr IPI',)
        medida = 'IPI na entrada → crédito possível da consulta'
    elif (achado['tipo'] == 'Risco' and c.get('base_coluna') == 'excesso'
          and {'bc','esperada','excesso','aliquota'} <= set(cab)):
        orig = ('bc','esperada','excesso','aliquota')
        medida = 'Base registrada × alíquota → base esperada × mesma alíquota'
    elif (achado['tipo'] == 'Risco' and c.get('valor_coluna') == 'Valor'
          and {'Memoria','Fonte','Base','Valor','Tributo'} <= set(cab)):
        orig = ('Base','Valor')
        medida = 'DCTF/DARF → valor apurado na ECF'
    else:
        return None
    if c.get('base_coluna') and any(type(c.get(h)) not in (int,float) or not 0 <= c[h] <= 1
                                    for h in ('aliquota_pis','aliquota_cofins')):
        return None
    ordem, arvs = mem._ordem(m.get('colunas') or {})
    params = {k:v['valor'] for k,v in (m.get('parametros') or {}).items()}
    grupos = []
    cent = Decimal('0.01')
    for n, linha in enumerate(linhas,2):
        r = dict(zip(cab,linha))
        if any(type(r.get(h)) not in (int,float) for h in orig):
            return None
        if credito:
            if any(r[h] != 0 for h in orig):
                return None
            for h in ordem:
                if any(r.get(col) is None for col in mem.referencias(arvs[h], 'col')):
                    return None
                r[h] = mem.avaliar(arvs[h],r,params)
            if any(type(r.get(h)) not in (int,float) for h in mem.colunas_do_valor(c)):
                return None
            x = Decimal(0)
            y = sum(Decimal(str(v)) for v in mem._tributos_linha(c,r,rec).values())
        elif c.get('base_coluna'):
            bc, esperada, excesso, taxa = (Decimal(str(r[h])) for h in orig)
            if ((bc-esperada).quantize(cent,ROUND_HALF_UP) != excesso.quantize(cent,ROUND_HALF_UP)
                    or taxa != sum(Decimal(str(c[h])) for h in ('aliquota_pis','aliquota_cofins'))):
                return None
            x, y = bc*taxa, esperada*taxa
        else:
            valor = r'(\d{1,3}(?:\.\d{3})*,\d{2})'
            par = re.fullmatch('ECF '+valor+' - DCTF/DARF '+valor, str(r.get('Memoria')))
            if not par or not r.get('Fonte') or r.get('Tributo') not in ('IRPJ','CSLL'):
                return None
            y,x = (Decimal(v.replace('.','').replace(',','.')) for v in par.groups())
            if y != Decimal(str(r['Base'])) or y-x != Decimal(str(r['Valor'])):
                return None
        reducao = bool(c.get('base_coluna') and not credito)
        if min(x,y) < 0 or (x < y if reducao else x > y):
            return None
        grupos.append((n,x,y,abs(x-y)))
    if not grupos:
        return None
    totais = [sum(g[i] for g in grupos).quantize(cent,ROUND_HALF_UP) for i in (1,2,3)]
    if abs(totais[0]-totais[1]) != totais[2] or totais[2] != Decimal(str(achado['valor'])):
        return None
    return medida, grupos, totais


def _saldo_ecf(pacote, achado, linha):
    """Lê somente a ECF indicada na memória, pelo período de encerramento da linha."""
    exigir(achado['memoria']['recuperacao']['natureza'] == 'saldo_negativo'
           and linha['Tributo'] == 'IRPJ' and linha['Fonte'] == 'ECF N630', 'natureza do saldo')
    raiz = pacote.parents[4]
    origem = achado['memoria']['origem']['Valor']['fonte']
    f = C.fonte_cliente(raiz, origem)
    cadastro = C.ler_json(raiz/'1. Documentos/Dados/situacao_fiscal.json')['cabecalho']
    cnpj = re.sub(r'\D','',cadastro['cnpj'])
    estabelecimentos = C.ler_json(pacote/'achados.json')['parametros_analise']['perfil']['estabelecimentos']
    exigir(cnpj in {re.sub(r'\D','',str(v)) for v in estabelecimentos}, 'cadastro fora do pacote')
    bruto = f.read_bytes()
    campos = bruto.decode('latin1').splitlines()
    exigir(re.fullmatch(r'\d{14}', cnpj) and campos[0].split('|')[1:3] == ['0000','LECF']
           and campos[0].split('|')[4] == cnpj, 'ECF de outra empresa')
    periodo, valores = False, {}
    for txt in campos:
        reg = txt.split('|')
        if txt.startswith('|N030|'):
            periodo = datetime.strptime(reg[3], '%d%m%Y').strftime('%Y-%m') == linha['Periodo']
        if periodo and txt.startswith('|N630|') and reg[2] in ('20','26'):
            exigir(reg[2] not in valores, 'linha de saldo duplicada na ECF')
            valores[reg[2]] = Decimal(reg[4].replace(',','.'))
    exigir(valores['26'] < 0 and valores['20'] == -valores['26'] == Decimal(str(linha['Valor'])),
           'saldo sem conciliação com IRRF')
    return valores['26'], dict(fonte=origem, sha256=hashlib.sha256(bruto).hexdigest())


def teto_conciliado(item, confronto):
    parcelas = item.get('parcelas') or []
    por_mes = {p.get('competencia'):p.get('valor') for p in parcelas}
    return bool(parcelas and len(por_mes)==len(parcelas) and por_mes==confronto.get('teto_por_mes')
                and item['tipo']=='Risco' and all(p.get('quitacao')=='compensacao'
                    and p.get('classe')=='estimada' and not p.get('demonstrado') for p in parcelas))


def _fontes_par(pacote, a, julgamento):
    """Localiza apenas os documentos citados no confronto. Ambiguidade bloqueia o vínculo."""
    from arquivos_producao import consulta_financeira
    raiz = pacote.parents[4]
    ap = julgamento['confronto_tributario_wgm']['apuracao']
    cliente = C.ler_json(pacote/'achados.json')['cliente']
    fontes = {'101':consulta_financeira(pacote.parents[3],'101',pacote,cliente),
              'quitacao':C.fonte_cliente(raiz,'1. Documentos/Dados/debitos_quitacao.json'),
              'cadastro':C.fonte_cliente(raiz,'1. Documentos/Dados/situacao_fiscal.json')}
    pasta = Path('1. Documentos/ReceitaBX')
    if 'revista_se_adicao_indevida' in ap:
        fontes['ecf'] = C.fonte_cliente(raiz,a['memoria']['origem']['Valor']['fonte'])
        texto = julgamento['conciliacoes']['outro']['lacs']
        anos = re.findall(r'ECF (\d{4}) M500 linhas',texto)
        ano, = re.findall(r'ECF (\d{4}) M350/M355 linhas',texto)
        for chave, padrao in [('ecd',f'*-{ano}0101-*SPED-ECD.txt')]+[
                (y,f'SPEDECF-*-{y}0101-*.txt') for y in anos]:
            arquivo, = (raiz/pasta).glob(padrao)
            fontes[chave] = C.fonte_cliente(raiz,arquivo.relative_to(raiz))
    else:
        for p in ap['parcelas']:
            nome = p['fonte']
            exigir(Path(nome).name==nome and nome.startswith('SPEDECF-'),'origem da parcela inválida')
            fontes[nome] = C.fonte_cliente(raiz,pasta/nome)
    return fontes


def _par_documental(pacote, a, julgamento, dados, num, cent):
    """Confere o cenário registrado por período e rubrica, sem inferir crédito disponível."""
    import openpyxl
    j = julgamento['confronto_tributario_wgm']
    ap = j['apuracao']
    fontes = _fontes_par(pacote,a,julgamento)
    raiz = pacote.parents[4].resolve()
    trilha = {nome:dict(fonte=f.resolve().relative_to(raiz).as_posix(),sha256=sha(f)) for nome,f in fontes.items()}
    pacote_info = C.ler_json(pacote/'achados.json')['parametros_analise']
    hashes = {e['sha256'] for r in pacote_info['resultados_checklist'].values()
              for e in r.get('evidencias',[]) if Path(e.get('arquivo','')).name==fontes['101'].name and e.get('sha256')}
    # No legado, sha256_101 identifica o JSON de quitações. O checklist assina o XLSX.
    exigir(hashes=={trilha['101']['sha256']} and
           (('revista_se_adicao_indevida' in ap and 'sha256_101' not in ap)
            or ap.get('sha256_101')==trilha['quitacao']['sha256']),
           'assinatura da consulta ou da base de quitações divergente')
    cnpj = re.sub(r'\D','',C.ler_json(fontes['cadastro'])['cabecalho']['cnpj'])
    exigir(re.fullmatch(r'\d{14}',cnpj) and cnpj in {re.sub(r'\D','',str(x)) for x in
           pacote_info['perfil']['estabelecimentos']},'empresa do confronto divergente')
    quitacao = C.ler_json(fontes['quitacao'])['linhas']
    livro = openpyxl.load_workbook(fontes['101'],read_only=True,data_only=True)
    try:
        linhas = list(livro['IRPJ e CSLL'].values)
    finally:
        livro.close()
    exigir(str(linhas[0][0]).split(' ')[0]==cnpj and linhas[3][7]=='Pago em DARF (principal)'
           and linhas[3][9]=='DARF(s)' and linhas[3][4]=='Declarado (DCTF)','layout da consulta 101')
    def txt(v):
        return Decimal(v.replace(',','.'))
    def periodo(regs, n, reg):
        exigir(type(n)==int and 1<=n<=len(regs),'linha fora do arquivo')
        linha = next((r for r in reversed(regs[:n]) if r[1]==reg),None)
        exigir(linha is not None,'período da escrituração ausente')
        return datetime.strptime(linha[3],'%d%m%Y').strftime('%Y-%m')
    arquivos = {}
    for nome,f in fontes.items():
        if nome in ('101','quitacao','cadastro'):
            continue
        regs = [s.split('|') for s in f.read_text('latin1').splitlines()]
        ecd = nome=='ecd'
        exigir(regs[0][1:3]==['0000','LECD' if ecd else 'LECF'] and regs[0][6 if ecd else 4]==cnpj,
               'escrituração de outra empresa')
        arquivos[nome] = regs
    grupos, detalhes, usados = [], [], set()
    def vincular(n,mes,tributo,codigo,orig,rev,base,nova,fonte,pos,pago,darfs=None):
        q, = [v for v in quitacao if (v['pa'],v['tributo'],v['codigo'])==(mes,tributo,codigo)]
        pa = datetime.strptime(mes,'%Y-%m').strftime('%m/%Y')
        (linha,r), = [(i,r) for i,r in enumerate(linhas,1) if r[:3]==(pa,codigo,tributo)]
        docs = q['darfs'].split()
        exigir(docs and len(docs)==len(set(docs)) and not usados.intersection(docs)
               and q['darfs']==r[9] and (darfs is None or darfs==r[9])
               and num(r[4])==num(q['declarado'])==orig and num(r[7])==num(q['pago'])==num(pago)
               and num(q['compensado'])==0 and r[10] in (0,None) and orig>=rev>=0,
               'DARF duplicado ou incompatível com a apuração')
        usados.update(docs)
        grupos.append((n,orig,rev,orig-rev))
        detalhes.append([mes+' · '+tributo,fonte,pos,float(base),float(nova),codigo,linha,r[9],float(pago)])
    if 'revista_se_adicao_indevida' in ap:
        r, = dados
        c = julgamento['conciliacoes']['outro']
        exigir(c['base_sha256']==j['base_sha256'] and c['tipo']=='outro' and r['Tributo']=='CSLL',
               'conciliação do LACS de outra origem')
        mes,adicao = r['Periodo'],num(r['Base'])
        ecf,ecd = arquivos['ecf'],arquivos['ecd']
        def refs(expr,texto):
            par, = re.findall(expr,texto)
            return map(int,par)
        u,v = refs(r'M350/M355 linhas (\d+)[–-](\d+)',c['lacs'])
        b,t = refs(r'N670 linhas (\d+) e (\d+)',c['trimestres'])
        m,l = ecf[u-1],ecf[v-1]
        exigir(v==u+1 and m[1:3]==['M350','6'] and m[4]=='A' and l[1]=='M355' and l[4]=='D'
               and txt(m[6])==txt(l[3])==adicao>0 and periodo(ecf,u,'M030')==mes
               and ecf[b-1][1:3]==['N670','1'] and ecf[t-1][1:3]==['N670','21']
               and periodo(ecf,b,'N030')==periodo(ecf,t,'N030')==mes,'adição ou trimestre divergente')
        saldos = re.findall(r'ECF (\d{4}) (?:M350/M355 linhas [^;]+; )?M500 linhas ([\d, e]+)',c['lacs'])
        exigir(saldos and saldos[0][0]==mes[:4],'origem do saldo do LACS')
        for ano,numeros in saldos:
            regs = ecf if ano==mes[:4] else arquivos[ano]
            posicoes = list(map(int,re.findall(r'\d+',numeros)))
            exigir(posicoes and len(posicoes)==len(set(posicoes)) and regs[0][10][-4:]==ano,'exercício do LACS')
            for pos in posicoes:
                saldo = regs[pos-1]
                exigir(pos>0 and saldo[1:4]==['M500',l[2],'C'] and txt(saldo[10])==adicao
                       and txt(saldo[8])==0 and saldo[11]=='D','saldo do LACS divergente')
        (conta,pa,linha), = re.findall(r'I050:[^;]+?(\d+); I155 (\d\d/\d{4}) linha (\d+)',c['lacs'])
        i = ecd[int(linha)-1]
        base,orig = txt(ecf[b-1][4]),txt(ecf[t-1][4])
        nova = base-adicao
        rev = cent(nova*Decimal('.09'))
        exigir(any(s[1]=='I050' and s[6]==conta for s in ecd[:int(linha)])
               and i[1:3]==['I155',conta] and periodo(ecd,int(linha),'I150')==mes
               and txt(i[6])==txt(i[7])==orig==cent(base*Decimal('.09'))
               and orig-rev==num(r['Valor']) and pa==datetime.strptime(mes,'%Y-%m').strftime('%m/%Y'),
               'provisão, base ou imposto não conciliado')
        codigo, = re.findall(r'PA '+pa+r', receita (\d+)',c['pagamentos'])
        vincular(2,mes,'CSLL',codigo,orig,rev,base,nova,fontes['ecf'].name,t,ap['pagamento'])
        medida = f'ECF M350/M355 e N670 · adição retirada apenas no cenário. ECD I155, linha {linha}. Pagamento da 101 separado da diferença.'
    else:
        parcelas = {(p['competencia'],p['tributo']):p for p in ap['parcelas']}
        exigir(len(parcelas)==len(ap['parcelas'])==2*len(dados),'parcelas incompletas ou repetidas')
        for n,r in enumerate(dados,2):
            mes,receita = r['Periodo'],num(r['Base'])
            exigir(r['Tributo']=='IRPJ/CSLL' and receita>0 and cent(receita*Decimal('.078'))==num(r['Valor']),
                   'memória consolidada de presunção divergente')
            for tributo in ('IRPJ','CSLL'):
                p = parcelas.pop((mes,tributo))
                regs,pos = arquivos[p['fonte']],p['linha']
                ir = tributo=='IRPJ'
                bloco,cod = ('P300','15') if ir else ('P500','13')
                exigir(periodo(regs,pos,'P030')==mes and regs[pos-1][1:3]==[bloco,cod]
                       and regs[0][10][-4:]==mes[:4] and int(mes[-2:]) in (3,6,9,12),
                       'rubrica ou competência da ECF divergente')
                inicio = max(i for i in range(pos) if regs[i][1]=='P030')
                def rub(reg,idx):
                    val, = [s[4] for s in regs[inicio:pos] if s[1:3]==[reg,idx]]
                    return txt(val)
                base = rub(bloco,'1')
                exigir((rub('P200','8') if ir else rub('P400','4'))==receita==num(p['receita_reenquadrada'])
                       and base==(rub('P200','26') if ir else rub('P400','21')),'receita ou base da ECF')
                nova = base-receita*Decimal('.24' if ir else '.20')
                orig = rub(bloco,cod)
                if ir:
                    exigir(nova>60000,'cenário fora da faixa de adicional da memória')
                    rev = (orig-rub(bloco,'3')-rub(bloco,'4')+cent(nova*Decimal('.15'))
                           +cent((nova-60000)*Decimal('.10')))
                else:
                    rev = orig-rub(bloco,'2')+cent(nova*Decimal('.09'))
                exigir(cent(nova)==num(p['base_revista']) and orig==num(p['apuracao_original'])
                       and rev==num(p['apuracao_revista']) and orig-rev==num(p['diferenca_tributaria']),
                       'revisão por rubrica divergente')
                vincular(n,mes,tributo,p['codigo'],orig,rev,base,nova,p['fonte'],pos,
                         p['pagamento_registrado_101'],p['darfs_101'])
        medida = 'ECF P200/P300 e P400/P500 · cenário por tributo, com deduções preservadas. Arredondamento por rubrica. Pagamentos vinculados pela consulta 101.'
    exigir(sum(num(r['Valor']) for r in dados)==num(a['valor']) and j['dependencia'].strip(),
           'valor anterior ou condicionante ausente')
    return grupos, medida, dict(fontes=list(trilha.values()),dependencia=j['dependencia'],detalhe=detalhes,
        colunas=['Período e tributo','Arquivo ECF','Linha ECF','Base original','Base revista antes de arredondar',
                 'Código de receita','Linha da 101','DARFs vinculados','Pago em DARF'])


def _contribuicoes_wgm(pacote,a,ap,dados,num,cent):
    """Confronta débitos por contribuição. A redução do débito não é o valor líquido do cenário."""
    from collections import Counter
    from estrategia_tributos import _derivadas_aceitas
    m,calc = a['memoria'],a['calculo']
    exigir(m['recuperacao']['natureza']=='realizacao_condicionada','cenário sem condicionante')
    campos = {t:calc[t.lower()+'_coluna'] for t in ('PIS','Cofins')}
    exigir(len(set(campos.values()))==2 and set(campos.values())==set(m['colunas']),'contribuições ambíguas')
    # A planilha legada pode ter persistido o resultado binário da expressão.
    # Reproduzir sem as saídas e comparar cada parcela, antes do arredondamento monetário.
    calculadas = _derivadas_aceitas(pacote,a,[{h:v for h,v in r.items() if h not in m['colunas']} for r in dados])
    def conferir(x,y):
        exigir(abs(x-num(y))<Decimal('0.000000001'),'expressão incompatível com o recorte assinado')
    pars = {h:num(v['valor']) for h,v in m['parametros'].items()}
    iss = 'reconciliacao_por_tributo' in ap
    if iss:
        fator, = pars.values()
        exigir(0<fator<=1,'fator líquido inválido')
    else:
        fator = pars['razao_credito_receita']
        exigir(0<=fator<=1,'proporção de estorno inválida')
    grupos, taxas = [], {}
    somas = {t:Counter() for t in campos}
    desvios = {t:Counter() for t in campos}
    ajuste = Decimal(0)
    for n,(r,recalculada) in enumerate(zip(dados,calculadas,strict=True),2):
        antes = depois = bruto = estorno = Decimal(0)
        if iss:
            base,nova = num(r['Vlr Base Cálculo PIS/Cofins']),num(r['Vlr Base Cálculo - STF'])
            exigir(base>=nova>=0 and base-nova==num(r['Vlr Diferença Base'])==num(r['Vlr ISS - Rateio']),
                   'ISS rateado não concilia com a variação da base')
        else:
            base = num(r['Vlr Base Cálculo PIS'])
            exigir(base==num(r['Vlr Base Cálculo Cofins'])>=0,'bases de débito distintas')
        for t,h in campos.items():
            escriturado = num(r['Vlr '+t])
            if iss:
                taxa = num(r['Alíquota '+t])/100
                x,y = escriturado,num(r['Vlr '+t+' - STF'])
                z = cent((base-nova)*taxa)
                exigir(0<taxa<1 and y==cent(nova*taxa) and z==num(r['Vlr Diferença '+t]),
                       'diferença por contribuição não reproduzida')
                efeito = z*fator
                desvio = z-(x-y)
                desvios[t][format(desvio,'.2f')] += 1
                somas[t].update(original_escriturado=x,revisto_escriturado=y,
                                diferenca_antes_de_arredondar_pontas=z,variacao_arredondamento=desvio)
            else:
                taxa,dif = pars['aliq_'+t.lower()+'_nc'],pars['dif_'+t.lower()]
                exigir(0<dif<taxa<1,'alíquotas de transição inválidas')
                taxas[t] = [float(taxa),float(dif)]
                x,y,z = base*taxa,base*(taxa-dif),base*dif
                estorno += x*fator
                efeito = z-x*fator
                conferir(efeito,r[h])
            conferir(efeito,recalculada[h])
            antes += x
            depois += y
            bruto += z
        if not iss:
            for valor,col in ((bruto,'Excesso_bruto'),(depois,'Debito_cumulativo'),
                              (estorno,'Estorno_vinculado'),(bruto-estorno,'Liquido')):
                conferir(valor,r[col])
        grupos.append((n,antes,depois,bruto))
        ajuste += bruto*(1-fator) if iss else estorno
    x,y,z = [cent(sum(g[i] for g in grupos)) for i in (1,2,3)]
    desconto = cent(ajuste)
    if iss:
        for t,s in somas.items():
            ref = ap['reconciliacao_por_tributo'][t]
            exigir(all(num(ref[h])==v for h,v in s.items()) and dict(desvios[t])==ref['distribuicao_desvio'],
                   'distribuição de arredondamento divergente')
        exigir(x==num(ap['original']) and y==num(ap['revista']) and x-y==num(ap['diferenca_dos_totais'])
               and z==num(ap['ocorrencias']) and desconto==num(ap['sobreposicao']),'sobreposição divergente')
        liquido = num(ap['liquido'])
        medida = 'ISS · diferença por nota e contribuição sobre a variação da base. A sobreposição é descontada uma única vez. Recuperação sujeita à prova de quitação.'
    else:
        exigir(z==num(ap['excesso_bruto']) and desconto==num(ap['estorno_estimado']),'estorno divergente')
        liquido = num(ap['efeito_liquido'])
        medida = 'Débitos calculados pelas alíquotas da memória. O estorno de créditos é estimado. Validar contratos, custos vinculados e quitação antes de recuperar.'
    exigir(z-desconto==liquido==num(a['valor']) and liquido>=0,'líquido do cenário divergente')
    colunas = [t+' · '+nome for t in campos for nome in ('Original','Revisto','Diferença')]
    colunas += ['Variação por arredondamento'] if iss else ['Estorno estimado','Débito escriturado']
    return grupos,medida,dict(ponte='sobreposicao' if iss else 'estorno',fator=float(fator),
                              taxas=taxas,desconto=float(desconto),liquido=float(liquido),colunas=colunas)


def _recorte_wgm(pacote, prova, cab, linhas, aba, analitico):
    """Compara a revisão com o recorte aceito. O julgamento sozinho não prova uma medida."""
    from decimal import ROUND_HALF_UP
    import memoria as M
    k = prova['origem']
    julgamento = C.ler_json(pacote.parents[2]/'julgamento.json')['carteira'][k]
    j = julgamento['confronto_tributario_wgm']
    a, = (v for v in C.ler_json(pacote/'achados.json')['achados'] if v['id']==k)
    m = a['memoria']
    exigir(assinatura(j) == prova['recorte_sha256'] and j['pacote'] == pacote.name == prova['pacote']
           and j['base_sha256'] == prova['base_sha256'] == a['base_sha256']
           and j['base'] == prova['base'] == a['base'] and j['valor_legado'] == prova['valor'] == a['valor']
           and j['memoria_sha256'] == prova['sha256'] == m['pasta']['sha256']
           and a['tipo'] == prova['tipo'] and not m.get('problemas') and len(set(cab)) == len(cab),
           'recorte de outra origem ou memória alterada')
    ap = j.get('apuracao') or {}
    if not ap:
        return None
    def num(v):
        if type(v) not in (int,float,Decimal) or not Decimal(str(v)).is_finite():
            raise ValueError('medida ausente ou inválida')
        return Decimal(str(v))
    def cent(v):
        return v.quantize(Decimal('.01'),ROUND_HALF_UP)
    def igual(v, esperado):
        exigir(cent(v) == num(esperado), 'medida do recorte não conciliada')
    dados = [dict(zip(cab,row)) for row in linhas]
    exigir(len(dados)==j['linhas'] and dados, 'quantidade de linhas divergente')
    grupos, extras = [], {}
    medida = ''
    valor = num(prova['valor'])
    def par(n, x, y):
        grupos.append((n,x,y,abs(x-y)))
    if 'recorte_analitico' in ap:
        # Uma ligação nova referencia as duas medidas da própria base ou da
        # memória vinculada. Nunca usar o total da carteira para preencher uma ponta.
        rec = ap['recorte_analitico']
        exigir(assinatura([k,pacote.name,j['base_sha256'],j['memoria_sha256'],rec])==
               ap['recorte_sha256'], 'assinatura do recorte analítico divergente')
        antes,depois = rec['coluna_original'],rec['coluna_revista']
        exigir(antes!=depois and antes in cab and len(rec['linhas'])==len(dados)
               and set(rec['linhas'])==set(range(2,len(dados)+2)), 'recorte incompleto ou duplicado')
        ordem,arvs = M._ordem(m.get('colunas') or {})
        params = {h:v['valor'] for h,v in (m.get('parametros') or {}).items()}
        for n in rec['linhas']:
            r = dados[n-2]
            x = num(r[antes])
            if depois not in r and depois not in cab:
                for h in ordem:
                    exigir(all(r.get(col) is not None for col in M.referencias(arvs[h],'col')),
                           'insumo ausente no recorte')
                    r[h] = M.avaliar(arvs[h],r,params)
            y = num(r[depois])
            exigir(min(x,y)>=0,'saldo requer prova da apuração assinada')
            par(n,x,y)
        medida = 'Apuração da memória revisada · '+antes+' → '+depois
        if num(ap['diferenca']) != valor:
            extras.update(material=True,legado=float(valor))
            medida += ' · Alteração material pendente de aceite.'
    elif prova['tipo']=='Oportunidade' and ('reconciliacao_por_tributo' in ap or 'estorno_estimado' in ap):
        grupos,medida,extras = _contribuicoes_wgm(pacote,a,ap,dados,num,cent)
    elif prova['tipo']=='Oportunidade' and ('revista_se_adicao_indevida' in ap or 'apuracao_revista' in ap):
        grupos,medida,extras = _par_documental(pacote,a,julgamento,dados,num,cent)
        if 'apuracao_revista' in ap:
            ap = dict(ap,original=ap['apuracao_original'],revista=ap['apuracao_revista'],
                      diferenca=ap['diferenca_tributaria'])
        else:
            extras['conciliacao_sha256'] = assinatura(julgamento['conciliacoes']['outro'])
            ap = dict(ap,revista=ap['revista_se_adicao_indevida'])
    elif 'revista_cenario' in ap and prova['tipo']=='Risco' and 'fracao_cumulativa' in m.get('parametros',{}):
        calc = a['calculo']
        fator = num(m['parametros']['fracao_cumulativa']['valor'])
        formula = m['colunas'][calc['base_coluna']]
        exigir(0 < fator < 1 and re.fullmatch(r'\s*\[Vlr Base Cálculo Cofins\]\s*\*\s*\{fracao_cumulativa\}\s*',formula),
               'rateio sem fórmula vinculada')
        detalhes = []
        for n,r in enumerate(dados,2):
            base = num(r['Vlr Base Cálculo Cofins'])
            for tributo in ('PIS','Cofins'):
                taxa = num(calc['aliquota_'+tributo.lower()])
                x = base*taxa
                exigir(base>0 and 0<taxa<1 and cent(x)==num(r['Vlr '+tributo]),'contribuição escriturada divergente')
                par(n,x,x*(1-fator))
                detalhes.append([tributo,float(taxa),float(fator)])
        extras.update(modelado=True,detalhe=detalhes,colunas=['Contribuição','Alíquota','Fração cumulativa'],
                      dependencia=j['dependencia'])
        ap = dict(ap,revista=ap['revista_cenario'])
        medida = 'Crédito de PIS e Cofins antes e após o rateio. Diferença pela fração cumulativa, com arredondamento somente após somar as contribuições.'
    elif 'apuracao_liquida' in ap and len(dados)==1 and prova['tipo']=='Oportunidade':
        y, extras['documento'] = _saldo_ecf(pacote,a,dados[0])
        igual(y,ap['apuracao_liquida'])
        igual(Decimal(0),ap['imposto_antes_da_retencao'])
        par(2,Decimal(0),y)
        medida = 'ECF N630 · imposto antes do IRRF e saldo após a retenção (linhas 20 e 26). Não comprova disponibilidade.'
    elif 'original_modelada' in ap and 'Base apropriada F150' in cab and prova['tipo']=='Oportunidade':
        params = {h:v['valor'] for h,v in m['parametros'].items()}
        ordem, arvs = M._ordem(m['colunas'])
        base = 'Base não apropriada'
        elegivel, = [h for h in cab if str(h).startswith('Base elegível')]
        taxa = sum(num(M.avaliar(arvs[a['calculo'][h]],{base:1},params)) for h in ('pis_coluna','cofins_coluna'))
        exigir(0 < taxa < 1 and m['recuperacao']['natureza']=='credito_escritural', 'taxa do estoque')
        for n,r in enumerate(dados,2):
            x,y = num(r['Base apropriada F150']),num(r[elegivel])
            exigir(0 <= x <= y and y-x == num(r[base]), 'estoque sem diferença conciliada')
            par(n,x*taxa,y*taxa)
        fator, = [num(v['valor']) for v in m['parametros'].values() if v.get('tipo')=='dado_da_empresa']
        exigir(0 <= fator <= 1, 'fração do estoque')
        medida = f'F150 · bases apropriada e elegível × alíquotas da memória × fração de {fator*100:g}%. Diferença arredondada somente no total.'
        extras['modelado'] = True
    elif 'valor_do_recorte' in ap and prova['tipo']=='Oportunidade':
        from estrategia_tributos import _derivadas_aceitas
        pis,cofins = (a['calculo'][t+'_coluna'] for t in ('pis','cofins'))
        exigir(pis in m['colunas'] and cofins in m['colunas'], 'recorte sem fórmulas de contribuição')
        for n,r in enumerate(_derivadas_aceitas(pacote,a,dados),2):
            x = num(r['Vlr PIS'])+num(r['Vlr Cofins'])
            deducao = num(r[pis])+num(r[cofins])
            exigir(0 <= deducao <= x, 'recorte maior que o débito')
            par(n,x,x-deducao)
        medida = 'Débito escriturado e cenário após o recorte das operações elegíveis. A diferença não comprova pagamento nem disponibilidade.'
    elif 'original_teorico' in ap and prova['tipo']=='Risco' and 'Base_Credito' in cab:
        taxa, = [num(p['valor']) for p in m['parametros'].values() if p.get('tipo')=='norma']
        exigir(0 < taxa < 1, 'alíquota do rateio')
        for n,r in enumerate(dados,2):
            nc,cum = num(r['Receita_NC']),num(r['Receita_Cumulativa'])
            x = num(r['Base_Credito'])*taxa
            exigir(min(nc,cum,x)>=0 and nc+cum>0, 'receita do rateio')
            y = x*nc/(nc+cum)
            igual(x-y,r['Credito_Vinculado_Cumulativa'])
            par(n,x,y)
        medida = 'Crédito teórico e parcela vinculada à receita não cumulativa. Rateio pela receita de cada competência.'
        extras['modelado'] = True
    elif 'linhas_sem_credito' in ap and prova['tipo']=='Risco' and a['calculo'].get('base_coluna')=='excesso':
        afetadas = {(p['arquivo'],p['linha']):p for p in ap['linhas_sem_credito']}
        exigir(len(afetadas)==len(ap['linhas_sem_credito'])>0, 'exceções repetidas')
        taxa = sum(num(a['calculo'][h]) for h in ('aliquota_pis','aliquota_cofins'))
        legado = Decimal(0)
        for n,r in enumerate(dados,2):
            x,y = num(r['bc']),num(r['esperada'])
            exigir(0 < taxa == num(r['aliquota']) <= 1 and x >= 0 and x>=y
                   and cent(x-y)==cent(num(r['excesso'])), 'base de crédito divergente')
            legado += num(r['excesso'])*taxa
            if y < 0:
                p = afetadas.pop((r['arquivo'],r['linha']))
                exigir(x == p['base_escriturada'] == p['base_revista'] == 0 and num(p['excesso_indevido']) == -y
                       and p['competencia']==r['competencia'] and str(p['documento'])==str(r['num_doc']),
                       'piso sem prova documental')
            par(n,x*taxa,max(y,Decimal(0))*taxa)
        igual(legado,valor)
        exigir(not afetadas and valor-num(ap['diferenca'])==num(ap['ajuste']), 'diferença de revisão')
        extras.update(material=True, legado=float(valor))
        medida = 'Base revista limitada a zero nas linhas sem crédito. Revisão material pendente de aceite. O valor anterior permanece na carteira.'
    elif ('diferenca_monetaria' in ap or 'dcomp_registradas_teto_contingente' in ap) and prova['tipo']=='Risco':
        pago = comp = Decimal(0)
        mensal = {}
        for n,r in enumerate(dados,2):
            x,y = num(r['Declarado_DCTFWeb_nao_cumulativo']),num(r['Debito_SPED_cumulativo'])
            d,c = num(r['Pago_DARF']),num(r['Compensado_DCOMP'])
            exigir(r['Codigo_SPED'] and r['Codigo_DCTFWeb'] and str(r['Codigo_SPED'])!=str(r['Codigo_DCTFWeb'])
                   and min(d,c)>=0 and x==y==num(r['Vlr Divergencia'])==d+c, 'reclassificação sem quitação conciliada')
            pago += d
            comp += c
            if 'dcomp_registradas_teto_contingente' in ap:
                linha = mensal.setdefault(r['Periodo'],dict(escriturado=Decimal(0),declarado=Decimal(0),
                                                         darf=Decimal(0),dcomp=Decimal(0),linhas_base=[]))
                for campo,v in zip(('escriturado','declarado','darf','dcomp'),(y,x,d,c)):
                    linha[campo] += v
                linha['linhas_base'].append(n)
            par(n,x,y)
        if mensal:
            exigir(ap['principal_exigivel_confirmado'] is None and ap['diferenca_tributaria_por_codigo']==0
                   and len(ap['parcelas'])==len(mensal)==len({p['competencia'] for p in ap['parcelas']}),
                   'teto sem segregação do principal exigível')
            for p in ap['parcelas']:
                linha = mensal[p['competencia']]
                exigir(linha['linhas_base']==p['linhas_base'],'origem mensal divergente')
                for campo in ('escriturado','declarado','darf','dcomp'):
                    igual(linha[campo],p[campo])
            igual(pago,ap['darfs_localizados_vinculacao_a_validar'])
            igual(comp,ap['dcomp_registradas_teto_contingente'])
            for h in ('escriturado_efd','declarado_dctfweb','divergencia_acessoria'):
                igual(valor,ap[h])
            extras.update(teto=float(comp),teto_por_mes={mes:float(v['dcomp']) for mes,v in mensal.items() if v['dcomp']})
        else:
            igual(pago,ap['darf'])
            igual(comp,ap['dcomp'])
            exigir(ap['diferenca_monetaria']==0, 'diferença financeira de códigos')
        igual(pago+comp,valor)
        extras['volume'] = float(valor)
        medida = 'Código declarado e código da escrituração. O volume reclassificado não mede dívida adicional. Verificar a homologação das compensações.'
    elif 'recorte_por_documento' in ap and prova['tipo']=='Risco':
        docs = {(p['competencia'],str(p['lancamento'])):p for p in ap['recorte_por_documento']}
        exigir(len(docs)==len(dados)==len(ap['recorte_por_documento']), 'lançamentos não unívocos')
        mensal = {}
        for n,r in enumerate(dados,2):
            mes = datetime.strptime(r['Período'],'%d/%m/%Y').strftime('%Y-%m')
            p = docs.pop((mes,str(r['Número Lançamento'])))
            base,taxa = num(r['Base_tributavel']),num(p['aliquota'])
            exigir(p['documento']==r['Descrição Histórico'] and base==num(p['base'])>=0 and 0<taxa<1,
                   'base ou documento divergente')
            efeito = cent(base*taxa)
            igual(efeito,p['diferenca'])
            mensal[mes] = mensal.get(mes,Decimal(0))+efeito
            grupos.append((n,base,taxa,efeito))
        exigir(mensal=={h:num(v) for h,v in ap['diferenca_por_competencia'].items()},'rateio mensal')
        igual(sum(mensal.values()),ap['total'])
        extras['por_documento'] = True
        medida = 'Exposição estimada por documento = base tributável × alíquota. Confirmar cancelamentos, vínculos e débitos antes da regularização.'
    elif 'diferenca_principal' in ap and 'selic' in ap and prova['tipo']=='Oportunidade':
        excluida = ap.get('linha_excluida')
        atualizado = Decimal(0)
        for n,r in enumerate(dados,2):
            tributos = ('PIS','Cofins')
            if n == excluida:
                exigir(str(r['CST PIS/Cofins'])=='49' and all(r.get(prefix+t+suf) is None
                       for t in tributos for prefix,suf in [('Vlr ',''),('Vlr Diferença ',''),('Vlr Total ',' Recuperar')]),
                       'exclusão de operação com débito ou recuperação')
                extras['excluida'] = n
                continue
            x,y,z,w = (sum(num(r[prefix+t+suf]) for t in tributos)
                       for prefix,suf in [('Vlr ',''),('Vlr ',' - STF'),('Vlr Diferença ',''),('Vlr Total ',' Recuperar')])
            exigir(x-y==z and min(x,y)>=0 and (w>=z if z>0 else w<=z if z<0 else w==0),
                   'principal e atualização divergentes')
            atualizado += w
            grupos.append((n,x,y,z))
        exigir(excluida==extras.get('excluida') and atualizado==valor, 'recorte da tese')
        extras.update(selic=float(num(ap['selic'])),direcional=True)
        medida = 'Tributo original e revisto, antes da Selic.' + (f' Linha {excluida} da base excluída por ausência de débito e recuperação.' if excluida else '')
    else:
        return None
    x,y,z = [cent(sum(g[i] for g in grupos)) for i in (1,2,3)]
    if 'ponte' in extras:
        # As rubricas e os dois totais já foram confrontados antes da dedução.
        igual(z-num(extras['desconto']),valor)
    elif extras.get('por_documento'):
        y = None
    else:
        exigir(cent(abs(sum(g[1]-g[2] for g in grupos)))==z,'sentidos divergentes')
        if 'original_modelada' in ap:
            igual(x,ap['original_modelada'])
            igual(y,ap['revista_modelada'])
        elif 'original_teorico' in ap:
            igual(x,ap['original_teorico'])
            igual(y,ap['revista_teorica'])
        elif 'valor_do_recorte' in ap:
            igual(x,ap['original'])
            igual(z,ap['valor_do_recorte'])
        elif 'apuracao_liquida' not in ap and 'teto' not in extras:
            igual(x,ap['original'])
            igual(y,ap['revista'])
    if 'selic' in extras:
        igual(z,ap['diferenca_principal'])
        igual(z+num(ap['selic']),valor)
    elif 'ponte' in extras:
        igual(valor,extras['liquido'])
    elif 'volume' in extras:
        igual(z,ap.get('diferenca_monetaria',ap.get('diferenca_tributaria_por_codigo')))
    else:
        igual(z,ap['total'] if extras.get('por_documento') else ap.get('valor_do_recorte',ap.get('diferenca')))
        if not extras.get('material'):
            igual(z,valor)
    if analitico is not None:
        analitico.extend((n,float(u),float(v),float(d)) for n,u,v,d in grupos)
    return dict(medida=medida,aba=aba,linhas=len(grupos),original=float(x),revisto=None if y is None else float(y),
                diferenca=float(z),composicao=[],arredondar_total=True,recorte_sha256=assinatura(j),**extras)


def confronto_assinado(pacote, prova, *, analitico=None):
    """Mede os dois lados na base aceita. Nunca deduz um lado do valor do cartão."""
    import openpyxl
    base = (pacote / prova['base']).resolve()
    exigir(base.is_relative_to(pacote.resolve()) and sha(base) == prova['base_sha256'], 'base de confronto divergente')
    livro = openpyxl.load_workbook(base, read_only=True, data_only=True)
    try:
        aba = livro.active
        linhas = iter(aba.values)
        cab = tuple(next(linhas, ()))
        if prova.get('recorte_sha256'):
            return _recorte_wgm(pacote, prova, cab, linhas, aba.title, analitico)
        # Cada composição indica o tratamento efetivo, o revisto e o delta da própria consulta.
        regras = [
            ('Oportunidade', ('Deduzido DCTFWeb', 'Crédito informado em PER/DCOMP'),
             ('Retido R-2020',), ('Vlr Nunca Informado','Vlr A Verificar'), 1),
            ('Oportunidade', ('IR deduzido na ECF',), ('IR retido aplicações',), ('Vlr IRRF Nao Deduzido',), 1),
            ('Oportunidade', ('pago','compensado'), ('declarado',), ('Vlr Indebito',), -1),
            ('Risco', ('pago','compensado'), ('a_recolher',), ('Vlr Falta',), 1),
            ('Oportunidade', ('Vlr Crédito RS021408',), ('Vlr Débito RS001503',), ('Vlr Crédito Não Apropriado',), 1),
            ('Risco', ('Vlr Crédito RS021408',), ('Vlr Débito RS001503',), ('Vlr Crédito em Excesso',), -1),
            (prova['tipo'], ('Apuração original',), ('Apuração revista',), ('Diferença tributária',), 0),
        ]
        viaveis = [r for r in regras if r[0] == prova['tipo'] and all(cab.count(c)==1 for c in r[1]+r[2]+r[3])]
        def soma(linha, nomes):
            valores = [linha[cab.index(c)] for c in nomes]
            if any(type(v) not in (int,float) for v in valores):
                raise ValueError('Medida não numérica no confronto')
            return sum(Decimal(str(v)) for v in valores)
        if not viaveis and prova['tipo'] == 'Risco' and cab.count('Vlr Saldo Excedente') == 1:
            cortes = {c[-7:] for c in cab if re.fullmatch(r'(PIS|COFINS) saldo declarado 20\d\d-(?:0[1-9]|1[012])',str(c))}
            if len(cortes) != 1:
                return None
            corte = cortes.pop()
            linha = next(linhas, None)
            if not linha or next(linhas,None) is not None:
                return None
            grupos = []
            for t in ('PIS','COFINS'):
                cols = [t + ' ' + n for n in ('saldo declarado '+corte, 'créditos acumulados',
                        'descontado no mês acumulado', 'descontado de anteriores acumulado')]
                if any(cab.count(c)!=1 for c in cols):
                    return None
                original = soma(linha,cols[:1])
                revisto = soma(linha,cols[1:2]) - soma(linha,cols[2:])
                if not original >= revisto >= 0:
                    return None
                grupos.append((t,original,revisto,original-revisto))
            if sum(g[3] for g in grupos) != soma(linha,['Vlr Saldo Excedente']):
                return None
            dimensao = 'Saldo declarado e reconstruído até ' + corte
        elif not viaveis and prova['tipo'] == 'Oportunidade' and 'PER transmitido E530 103' in cab:
            from decimal import ROUND_HALF_UP
            cols = ('Créditos IPI E520', 'Débitos IPI E520', 'Estorno mudança finalidade E530 101',
                    'Ressarcível do trimestre', 'PER transmitido E530 103', 'Saldo não pedido',
                    'Fator_obra', 'Saldo líquido de obra')
            if any(cab.count(c) != 1 for c in cols + ('CNPJ', 'Trimestre', 'Referência PER')):
                return None
            grupos, vistos = [], set()
            dimensao = 'IPI por estabelecimento e trimestre: PER transmitido e saldo após rateio'
            for n, linha in enumerate(linhas, 2):
                chave = tuple(linha[cab.index(c)] for c in ('CNPJ', 'Trimestre'))
                if not all(chave) or chave in vistos or linha[cab.index('Referência PER')] not in (None, ''):
                    return None
                vistos.add(chave)
                cred, deb, est, bruto, per, saldo, fator, liquido = (soma(linha,[c]) for c in cols)
                # Não presumir saldo livre se a linha sinaliza pedido anterior, mesmo parcial.
                if (per != 0 or min(cred, deb, est, saldo) < 0 or not 0 <= fator <= 1
                        or cred - deb - est != bruto or saldo != bruto):
                    return None
                revisto = (bruto * (1 - fator)).quantize(Decimal('0.01'), ROUND_HALF_UP)
                if revisto != liquido:
                    return None
                grupos.append((n, per, revisto, liquido))
        elif not viaveis and ((prova['tipo']=='Risco' and 'Estorno obra PER transmitido' in cab)
                              or (prova['tipo']=='Oportunidade' and 'Vlr DIFAL Material Obra' in cab)):
            from decimal import ROUND_HALF_UP
            cols = (('PER transmitido E530 103','Fator_obra','Estorno obra PER transmitido')
                    if prova['tipo']=='Risco' else ('Vlr DIFAL Pago','Participacao Obra','Vlr DIFAL Material Obra'))
            if any(cab.count(c)!=1 for c in cols):
                return None
            grupos = []
            dimensao = cols[0]+' × (1 − '+cols[1]+') · simulação do rateio'
            for n, linha in enumerate(linhas,2):
                original, fator, delta = (soma(linha,[c]) for c in cols)
                if original < 0 or not 0 <= fator <= 1:
                    return None
                ajuste = (original*fator).quantize(Decimal('.01'),ROUND_HALF_UP)
                if ajuste != delta:
                    return None
                grupos.append((n,original,original-ajuste,delta))
        elif len(viaveis) == 1:
            _, antes, depois, delta, sinal = viaveis[0]
            grupos = []
            dimensao = ' + '.join(antes)+' → '+' + '.join(depois)
            for n, linha in enumerate(linhas,2):
                if 'IR deduzido na ECF' in antes and ('IR retido serviços' not in cab or soma(linha,['IR retido serviços'])):
                    return None
                x, y, z = (soma(linha, cols) for cols in (antes,depois,delta))
                if min(x,y,z)<0 or ((y-x)*sinal if sinal else abs(y-x)) != z:
                    return None
                grupos.append((n,x,y,z))
        elif not viaveis:
            a = prova
            if prova.get('origem') and not isinstance(prova.get('calculo'),dict):
                achados = C.ler_json(pacote/'achados.json',{}) or {}
                candidatos = [v for v in achados.get('achados',[]) if v.get('id') == prova['origem']]
                if len(candidatos) != 1:
                    return None
                a = candidatos[0]
                if (any(a.get(h) != prova.get(h) for h in ('base','base_sha256','valor','tipo'))
                        or a['memoria']['pasta']['sha256'] != prova['sha256']):
                    return None
            par = _comparar_memoria(cab, linhas, a)
            if not par:
                return None
            dimensao, grupos, totais = par
            if analitico is not None:
                analitico.extend((t,float(x),float(y),float(z)) for t,x,y,z in grupos)
            return dict(medida=dimensao, aba=aba.title, linhas=len(grupos), original=float(totais[0]),
                        revisto=float(totais[1]), diferenca=float(totais[2]), composicao=[], arredondar_total=True)
        else:
            return None
        if (not grupos or sum(g[3] for g in grupos) != Decimal(str(prova['valor']))
                or abs(sum(g[1]-g[2] for g in grupos)) != Decimal(str(prova['valor']))):
            return None
        if analitico is not None:
            analitico.extend((t,float(x),float(y),float(z)) for t,x,y,z in grupos)
        return dict(medida=dimensao, aba=aba.title, linhas=len(grupos),
                    **{k:float(sum(g[n] for g in grupos)) for n,k in enumerate(('original','revisto','diferenca'),1)},
                    composicao=[dict(tributo=t,original=float(x),revisto=float(y),diferenca=float(z))
                                for t,x,y,z in grupos if isinstance(t,str)])
    except (IndexError, ValueError, KeyError, TypeError, ArithmeticError, OSError):
        return None
    finally:
        livro.close()


def _linha_contribuicoes(c,cab,i):
    """O detalhe por duplo clique conserva a mesma linha da consulta para os dois tributos."""
    from openpyxl.utils import get_column_letter
    def ref_col(h):
        return get_column_letter(6+len(c['colunas'])+cab.index(h))+str(i)
    detalhe = []
    for t in ('PIS','Cofins'):
        if c['ponte']=='sobreposicao':
            base,nova = ref_col('Vlr Base Cálculo PIS/Cofins'),ref_col('Vlr Base Cálculo - STF')
            taxa = ref_col('Alíquota '+t)
            detalhe.extend(('='+ref_col('Vlr '+t), '='+ref_col('Vlr '+t+' - STF'),
                            f'=ROUND(ROUND({base}-{nova},2)*{taxa}/100,2)'))
        else:
            taxa,dif = c['taxas'][t]
            base = ref_col('Vlr Base Cálculo '+t)
            detalhe.extend((f'={base}*{taxa}',f'={base}*({taxa}-{dif})',f'={base}*{dif}'))
    if c['ponte']=='sobreposicao':
        detalhe.append(f'=ROUND(D{i}-(B{i}-C{i}),2)')
    else:
        detalhe.extend((f'=B{i}*$G$6','='+ref_col('Vlr PIS')+'+'+ref_col('Vlr Cofins')))
    return f'=F{i}+I{i}',f'=G{i}+J{i}',f'=H{i}+K{i}',tuple(detalhe)


def _cenario_memoria(pacote,prova,linhas):
    """Reproduz a medida assinada por linha. Não infere imposto revisto, pagamento ou disponibilidade."""
    import memoria as M
    import openpyxl
    from openpyxl.utils import get_column_letter
    from decimal import ROUND_HALF_UP
    cent = lambda v: C.D(v).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    a,rev = prova['cenario']
    ap = rev.get('apuracao') or {}
    base = C.fonte_cliente(pacote,a['base'])
    exigir(sha(base)==a['base_sha256']==prova['base_sha256'] and a['id']==prova['origem']
           and assinatura(rev)==prova['recorte'],'base ou parecer divergente')
    w = openpyxl.load_workbook(base,read_only=True,data_only=True)
    try:
        aba = w.active.title
        vals = iter(w.active.values)
        cab = list(next(vals))
        dados = list(vals)
    finally:
        w.close()
    m,c = a['memoria'],a['calculo']
    ordem,arvs = M._ordem(m.get('colunas') or {})
    par = {k:p['valor'] for k,p in (m.get('parametros') or {}).items()}
    def ref_col(n):
        if n in arvs:
            return M.excel(arvs[n],ref_col,lambda k:M._excel_num(par[k]))
        exigir(cab.count(n)==1,'campo de cálculo ambíguo ou ausente')
        return get_column_letter(6+cab.index(n))+'@linha'
    if c.get('base_coluna'):
        fator = C.D(c.get('aliquota_pis'))+C.D(c.get('aliquota_cofins'))
        formula = ref_col(c['base_coluna'])+'*'+str(fator)
    elif c.get('pis_coluna'):
        formula = ref_col(c['pis_coluna'])+'+'+ref_col(c['cofins_coluna'])
    else:
        formula = ref_col(c['valor_coluna'])
    total = excluido = Decimal(0)
    for n,row in enumerate(dados,2):
        r = dict(zip(cab,row))
        for nome in ordem:
            r[nome] = M.avaliar(arvs[nome],r,par)
        exigir(all(r.get(h) is not None for h in M.colunas_do_valor(c)),'parcela sem insumo demonstrado')
        delta = sum(C.D(v) for v in M._tributos_linha(c,r,m.get('recuperacao') or {}).values())
        total += delta
        nota = 'Estimativa'
        f = formula
        if 'linha_sem_dado' in ap:
            if n==ap['linha_sem_dado']:
                exigir(r['Vlr PIS'] is None and r['Vlr Cofins'] is None,'linha sem dado não confirmada')
                excluido += delta
                nota = 'Sem informação de crédito. Fora da soma.'
            else:
                exigir(r['Vlr PIS']==r['Vlr Cofins']==0,'apropriação anterior não conciliada')
        if 'diferenca_parcela' in ap:
            if n==2:
                exigir(cent(C.D(ap['revista_parcela'])-C.D(ap['original_parcela']))==cent(delta)==cent(ap['diferenca_parcela']),
                       'diferença da parcela não reproduzida')
                f = str(ap['revista_parcela'])+'-'+str(ap['original_parcela'])
                nota = 'Revisto menos declarado'
            else:
                taxa = re.search(r'(\d+(?:,\d+)?)\s*%\s*$',str(r.get('Memoria','')))
                exigir(taxa,'taxa da estimativa ausente')
                taxa = Decimal(taxa[1].replace(',','.'))/100
                exigir(cent(C.D(r['Base'])*taxa)==cent(delta),'estimativa divergente da base')
                f = 'ROUND('+ref_col('Base')+'*'+str(taxa)+',2)'
        if 'cenario_recalculado' in ap:
            taxas = re.findall(r'(\d+(?:,\d+)?)\s*%',str(r.get('Memoria','')))
            exigir(len(dados)==1 and len(taxas)>=2,'premissas incompletas')
            a1,a2 = [Decimal(x.replace(',','.'))/100 for x in (taxas[0],taxas[-1])]
            bruto = cent(C.D(r['Base'])*a1)
            exigir(bruto==cent(ap['jcp_bruto_modelado']) and cent(bruto*a2)==cent(ap['cenario_recalculado']),
                   'benefício recalculado divergente')
            f = 'ROUND(ROUND('+ref_col('Base')+'*'+str(a1)+',2)*'+str(a2)+',2)'
            nota = 'Projeção revisada'
        linhas.append((n,f,nota,float(delta)))
    exigir(dados and cent(total)==cent(a['valor'])==cent(rev['valor_legado']),'cenário não reproduz a memória')
    if 'linha_sem_dado' in ap:
        exigir(cent(excluido)==cent(ap['cenario_sem_dado']) and cent(total-excluido)==cent(ap['cenario_dez_sem_credito_escriturado']),
               'parcela sem comprovação divergente')
    valor = float(cent(ap.get('cenario_recalculado',total-excluido)))
    referencia = ''
    if 'original_ncum' in ap:
        exigir(cent(sum(C.D(r[cab.index(h)]) for r in dados for h in ('Vlr PIS','Vlr Cofins')))==cent(ap['original_ncum'])
               and cent(total)==cent(ap['revista_cum']),'débitos de regime divergentes')
        referencia = 'Débito de cenário, sem prova de desembolso adicional'
    elif c.get('pis_coluna') and not ap:
        referencia = 'Crédito escriturado sob revisão, sem glosa quantificada'
    nota = rev['checagem']
    if 'linha_sem_dado' in ap:
        nota += ' Somente '+br(valor)+' com registro de crédito zero. '+br(float(excluido))+' fora da soma.'
    if 'original_ncum' in ap:
        nota += ' O débito não mede o passivo líquido.'
    return dict(cenario=True,medida=c['descricao'].split(' (ticket')[0],rotulo='Referência' if referencia else 'Estimativa',
                referencia=referencia,nota=nota,aba=aba,linhas=len(linhas),original=len(linhas),
                revisto='Referência' if referencia else 'Estimativa',diferenca=valor,excluir=ap.get('linha_sem_dado'))


def _ler_base_apresentacao(pacote, prova):
    import openpyxl

    origem = C.fonte_cliente(pacote, prova['base'])
    exigir(sha(origem) == prova['base_sha256'], 'base alterada antes da apresentação')
    wb = openpyxl.load_workbook(origem, read_only=True, data_only=True)
    try:
        valores = iter(wb.active.values)
        cabecalho = tuple(next(valores))
        linhas = list(valores)
    finally:
        wb.close()
    exigir(sha(origem) == prova['base_sha256'], 'base alterada durante a apresentação')
    return cabecalho, linhas


def _aba_analitica(b, ponto, pacote, prova, modelo):
    """Materializa a apuração assinada na própria aba, sem usar valores da grade como insumo."""
    import openpyxl
    from openpyxl.utils import get_column_letter
    linhas = []
    c = (_cenario_memoria(pacote,prova,linhas) if prova.get('cenario') else
         confronto_assinado(pacote, prova, analitico=linhas))
    exigir(c and c == prova['confronto'], 'confronto divergente da consulta')
    origem = pacote / prova['base']
    wb = openpyxl.load_workbook(origem, read_only=True, data_only=True)
    try:
        valores = iter(wb.active.values)
        cab = tuple(next(valores))
        dados = list(valores)
    finally:
        wb.close()
    exigir(sha(origem) == prova['base_sha256'], 'consulta alterada durante a montagem')
    # No COM dinâmico da thread HTTP, After pode ser ignorado. Inserir antes
    # da folha do modelo mantém o Sumário em primeiro e a ordem das evidências.
    sh = b.Worksheets.Add(modelo)
    exigir(sh.Index == ponto['ordem'] + 1, 'posição da evidência divergente do Sumário')
    sh.Name = ponto['aba']
    for num in (1,2,4,9,10,11,12):
        area = sh.Range(f'A{num}:H{num}')
        area.Merge()
        area.WrapText = True
        area.RowHeight = 40 if num != 10 else 70
        area.VerticalAlignment = -4108
    sh.Columns('A:H').ColumnWidth = 23
    sh.Range('A1:H2').Interior.Color = 6240798
    sh.Range('A1:H2').Font.Color = 16777215
    sh.Range('A1:H2').Font.Bold = True
    sh.Hyperlinks.Add(sh.Range('A3'), '', ref(b.Worksheets(1).Name,'D7'), 'Voltar','← Sumário Executivo')
    sh.Range('A4').Value2 = c['medida']
    documental = c.get('por_documento')
    rotulos = ('Apuração original','Apuração revista','Diferença','Conferência')
    ponte = c.get('ponte')
    if c.get('cenario'):
        rotulos = ('Linhas da fonte','Medida','Valor do cenário','Conferência')
    elif ponte:
        rotulos = (('Débito escriturado','Débito revisto') if ponte=='sobreposicao' else
                   ('Original modelado','Revisto modelado'))+('Diferença bruta','Conferência')
        sh.Range('G6').Value2 = c['fator']
    elif documental:
        rotulos = ('Base tributável','Alíquota por nota','Exposição estimada','Conferência')
    elif c.get('modelado'):
        rotulos = ('Original modelado','Revisto modelado','Diferença exata¹','Conferência')
        sh.Range('A7').Value2 = '¹ Cálculo com precisão integral antes de arredondar. As pontas exibidas podem diferir em um centavo.'
    elif 'volume' in c:
        rotulos = ('Declarado','Escriturado','Efeito monetário','Conferência')
    elif 'documento' in c:
        rotulos = ('Antes da retenção','Saldo após IRRF','Saldo credor','Conferência')
    sh.Range('A5:D5').Value2 = (rotulos,)
    sh.Range('A5:D5').Font.Bold = True
    sh.Range('A5:D5').Interior.Color = 15855337
    sh.Range('A9').Value2 = ponto['desc']
    sh.Range('A10').Value2 = ponto['rec']
    sh.Range('A11').Value2 = ponto['law']
    condicoes = ' · '.join(dict.fromkeys(v for v in (ponto['documentos'],c.get('dependencia')) if v))
    sh.Range('A12').Value2 = 'Fonte: ' + origem.name + ' · ' + c['aba'] + ' · ' + condicoes
    sh.Range('A12').EntireRow.AutoFit()
    sh.Rows(12).RowHeight = 100 if len(condicoes)>275 else 60
    # A base e a dinâmica pertencem à mesma folha. A exclusão não deixa uma aba órfã.
    inicio = 20 + len(linhas)
    fim = inicio + len(linhas)
    exigir(fim <= 1048576, 'base acima do limite de linhas do Excel')
    sh.Hyperlinks.Add(sh.Range('D3'), '', ref(sh.Name, 'A'+str(inicio)), 'Base','Abrir base analítica')
    def seguro(x):
        if hasattr(x,'isoformat'):
            return x.isoformat()
        return "'"+x if isinstance(x,str) and x.startswith(('=','+','-','@')) else x
    def rotulo(r):
        return next((str(r[i]) for i,h in enumerate(cab) if str(h).casefold() in
                     ('competência','competencia','período','periodo','pa','trimestre') and r[i] is not None),None)
    titulos = ('Período ou tributo','Original','Revisto','Diferença apurada','Linha da base')
    if c.get('cenario'):
        titulos = (titulos[0],'Parcela da memória','Situação da parcela','Valor do cenário',titulos[4])
    if documental:
        titulos = (titulos[0], 'Base tributável','Alíquota','Exposição estimada',titulos[4])
    # Prefixos mantêm distintos os títulos das medidas da fonte e do confronto.
    tabela = [titulos + tuple(c.get('colunas',())) + tuple(f'{get_column_letter(i)} · {h}' for i,h in enumerate(cab,1))]
    for idx,(linha,x,y,delta) in enumerate(linhas,inicio+1):
        pos = linha if isinstance(linha,int) else 2
        registro = dados[pos-2]
        # O XLSX pode omitir células vazias no fim de cada linha. O Excel
        # recebe uma matriz retangular por COM e pode ignorar uma matriz irregular.
        exigir(len(registro) <= len(cab), 'linha com dados além do cabeçalho da base')
        registro = tuple(registro) + (None,) * (len(cab) - len(registro))
        chave = linha if isinstance(linha,str) else rotulo(registro) or f'Linha {pos}'
        detalhe = c['detalhe'][idx-inicio-1] if c.get('detalhe') else ()
        if detalhe:
            chave = detalhe[0] if c.get('fontes') else chave+' · '+detalhe[0]
        formula = f'=ABS(C{idx}-B{idx})' if c.get('arredondar_total') else f'=ROUND(ABS(C{idx}-B{idx}),2)'
        if c.get('direcional'):
            formula = f'=ROUND(B{idx}-C{idx},2)'
        elif documental:
            formula = f'=ROUND(B{idx}*C{idx},2)'
        if c.get('cenario'):
            x = '='+x.replace('@linha',str(idx))
            formula = '=""' if pos==c.get('excluir') else f'=B{idx}'
        elif ponte:
            x,y,formula,detalhe = _linha_contribuicoes(c,cab,idx)
        else:
            detalhe = tuple(seguro(v) for v in detalhe)
        tabela.append((seguro(chave),x,y,formula,pos)+detalhe+tuple(seguro(v) for v in registro))
    intervalo = sh.Range(sh.Cells(inicio,1),sh.Cells(fim,len(tabela[0])))
    # Antes da atribuição COM, impedir que o Excel remova zeros ou arredonde identificadores longos.
    for coluna,nome in enumerate(c.get('colunas',()),6):
        if nome in ('Código de receita','DARFs vinculados'):
            sh.Range(sh.Cells(inicio+1,coluna),sh.Cells(fim,coluna)).NumberFormat = '@'
    # Datas mensais e datas de eventos chegam ao Excel em série numérica.
    # Manter todas as demais cadeias literais protegidas da coerção regional.
    import wgm_apresentacao as W
    from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, to_excel
    epoca = CALENDAR_MAC_1904 if b.Date1904 else CALENDAR_WINDOWS_1900
    deslocamento = len(tabela[0]) - len(cab)
    for n, h in enumerate(cab):
        coluna = n + deslocamento
        fmt = W.formato_temporal(h)
        tipo = W.formato_fonte(h, cab)
        if fmt or tipo == '@':
            faixa = sh.Range(sh.Cells(inicio+1, coluna+1), sh.Cells(fim, coluna+1))
            faixa.NumberFormatLocal = W._formato_excel(b, tipo)
            for indice, reg in enumerate(tabela[1:], 1):
                valor = reg[coluna]
                if valor is not None:
                    data = W.data_fonte(valor, fmt) if fmt else None
                    agregado = W.varias_competencias(valor) if fmt == W.COMPETENCIA else None
                    valor = to_excel(data, epoch=epoca) if data else agregado or str(valor)
                    tabela[indice] = reg[:coluna] + (valor,) + reg[coluna+1:]
    sh.Range(f'A{inicio+1}:A{fim}').NumberFormat = '@'
    intervalo.Value = tuple(tabela)
    for coluna,nome in enumerate(c.get('colunas',()),6):
        if nome in ('Código de receita','DARFs vinculados'):
            exigir(all(sh.Cells(linha,coluna).Value2==reg[coluna-1] for linha,reg in enumerate(tabela[1:],inicio+1)),
                   'identificador de quitação alterado pelo Excel')
    intervalo.Rows(1).Font.Bold = True
    intervalo.Rows(1).Interior.Color = 15855337
    intervalo.Rows(1).RowHeight = 58
    intervalo.Rows(1).WrapText = True
    intervalo.Columns.ColumnWidth = 24
    sh.Range(f'B{inicio+1}:D{fim}').NumberFormat = MOEDA
    for col,medida in zip('ABC','BCD'):
        sh.Range(col+'6').Formula = f'=ROUND(SUM({medida}{inicio+1}:{medida}{fim}),2)'
    sh.Range('A6:C6').NumberFormat = MOEDA
    sh.Range('C6').Font.Bold = True
    sh.Range('D6').Formula = '=IF(ROUND(ABS(A6-B6)-C6,2)=0,"Conciliado","Divergente")'
    if c.get('arredondar_total'):
        sh.Range('D6').Formula = (f'=IF(ROUND(ABS(SUM(B{inicio+1}:B{fim})-SUM(C{inicio+1}:C{fim})),2)'
                                  '=C6,"Conciliado","Divergente")')
    if documental:
        sh.Range('B6').ClearContents()
        sh.Range(f'C{inicio+1}:C{fim}').NumberFormat = '0,0000%'
        sh.Range('D6').Formula = (f'=IF(ROUND(SUMPRODUCT(ROUND(B{inicio+1}:B{fim}*C{inicio+1}:C{fim},2)),2)'
                                  '=C6,"Conciliado","Divergente")')
        exigir(sh.Range(f'C{inicio+1}').Text == f'{linhas[0][2]*100:.4f}%'.replace('.',','),
               'alíquota exibida diverge da memória')
    if c.get('cenario'):
        sh.Range('A6').Formula = f'=COUNT(B{inicio+1}:B{fim})'
        sh.Range('A6').NumberFormat = '0'
        sh.Range('B6').Value2 = c['rotulo']
        tirar = '-B'+str(inicio+c['excluir']-1) if c.get('excluir') else ''
        sh.Range('D6').Formula = f'=IF(AND(A6={len(linhas)},C6=ROUND(SUM(B{inicio+1}:B{fim}){tirar},2)),"Conciliado","Divergente")'
        sh.Range('A7').Value2 = c['nota']
        sh.Range('A7:H7').Merge()
        sh.Range('A7:H7').WrapText = True
        sh.Rows(7).RowHeight = 58
    if ponte:
        iss = ponte=='sobreposicao'
        sh.Range('E5:H5').Value2 = (('Líquido condicionado','Sobreposição','Fator líquido','Arredondamento')
                                    if iss else ('Líquido condicionado','Estorno estimado','Fator de estorno','Débito escriturado'),)
        sh.Range('E6').Formula = '=ROUND(C6-F6,2)'
        sh.Range('F6').Formula = '=ROUND(C6*(1-G6),2)' if iss else f'=ROUND(SUM(L{inicio+1}:L{fim}),2)'
        coluna = 'L' if iss else 'M'
        sh.Range('H6').Formula = f'=ROUND(SUM({coluna}{inicio+1}:{coluna}{fim}),2)'
        sh.Range('H6').NumberFormat = MOEDA
        sh.Range('G6').NumberFormat = '0,000000%'
        sh.Range(f'F{inicio+1}:{coluna}{fim}').NumberFormat = MOEDA
        sh.Range('E5:H5').Font.Bold = True
        sh.Range('E6').Font.Bold = True
        sh.Range('A5:H5').WrapText = True
        sh.Rows(5).RowHeight = 34
        if iss:
            sh.Range('D6').Formula = '=IF(ROUND(A6-B6+H6,2)=C6,"Conciliado","Divergente")'
    elif 'selic' in c:
        sh.Range('E5:F5').Value2 = (('Com Selic','Selic'),)
        refs = [get_column_letter(6+cab.index('Vlr Total '+t+' Recuperar')) for t in ('PIS','Cofins')]
        sh.Range('E6').Formula = '=ROUND('+ '+'.join(f'SUM({h}{inicio+1}:{h}{fim})' for h in refs)+',2)'
        sh.Range('F6').Formula = '=ROUND(E6-C6,2)'
    elif 'teto' in c:
        sh.Range('E5:G5').Value2 = (('Teto contingente','DARF localizado','Volume por código'),)
        for col,h in (('E','Compensado_DCOMP'),('F','Pago_DARF')):
            fonte = get_column_letter(6+cab.index(h))
            sh.Range(col+'6').Formula = f'=ROUND(SUM({fonte}{inicio+1}:{fonte}{fim}),2)'
        sh.Range('G6').Formula = '=ROUND(E6+F6,2)'
        sh.Range('G6').NumberFormat = MOEDA
    elif 'volume' in c:
        sh.Range('E5').Value2 = 'Volume reclassificado'
        sh.Range('E6').Formula = '=A6'
    elif c.get('material'):
        sh.Range('E5:F5').Value2 = (('Memória anterior','Variação em análise'),)
        sh.Range('E6').Value2 = c['legado']
        sh.Range('F6').Formula = '=ROUND(C6-E6,2)'
    sh.Range('E6:F6').NumberFormat = MOEDA
    sh.Calculate()
    exigir(sh.Range(ponto['celula']).Value2 == ponto['v'], 'medida comercial divergente')
    if ponte:
        exigir(sh.Range('F6').Value2==c['desconto'] and sh.Range('E6').Value2==c['liquido'],
               'abatimento do cenário divergente')
        for valores,(_,x,y,z) in zip(sh.Range(f'B{inicio+1}:D{fim}').Value2,linhas,strict=True):
            exigir(all(type(v) in (float,int) and abs(v-e)<1e-8 for v,e in zip(valores,(x,y,z))),
                   'confronto das contribuições divergente por linha')
    if 'teto' in c:
        exigir(sh.Range('G6').Value2==c['volume'] and sh.Range('C6').Value2==0,'volume e principal divergentes')
    if 'selic' in c:
        exigir(sh.Range('F6').Value2 == c['selic'], 'Selic divergente')
    exigir(tuple(sh.Range('A6:D6').Value2[0]) == (c['original'],c['revisto'],c['diferenca'],'Conciliado'),
           'apuração visual divergente da memória de ' + ponto['title'])
    if ponto['pivots']:
        cache = b.PivotCaches().Create(1, ref(sh.Name, intervalo.Address))
        pt = cache.CreatePivotTable(sh.Range('A15'))
        pt.EnableDrilldown = True
        pt.PivotFields(titulos[0]).Orientation = 1
        for campo in (titulos[3:4] if c.get('cenario') else titulos[1:2]+titulos[3:4] if documental else titulos[1:4]):
            pt.AddDataField(pt.PivotFields(campo), 'Total · '+campo, -4157)
        if ponte:
            for campo in (c['colunas'][2],c['colunas'][5],c['colunas'][6]):
                pt.AddDataField(pt.PivotFields(campo), 'Total · '+campo, -4157)
        pt.RefreshTable()
        pt.DataBodyRange.NumberFormat = MOEDA
        exigir(round(pt.GetPivotData('Total · '+titulos[3]).Value2,2) == c['diferenca'],
               'diferença da dinâmica divergente da base')
        sh.Range('A13').Value2 = 'Simulação pelos filtros. O valor comercial acima permanece fixo.'


def _conferir_recortes_revistos(doc, controle, cart):
    julg = C.ler_json(controle.parent/'julgamento.json')['carteira']
    itens = {i['id']:i for i in cart['itens']}
    for k, digest in doc.get('recortes',{}).items():
        exigir(re.fullmatch('[0-9a-f]{64}', digest), 'assinatura do recorte inválida')
        arquivo = C.fonte_cliente(controle, 'evidencias/'+digest+'.json')
        recibo = C.ler_json(arquivo)
        rev = julg[k]['confronto_tributario_wgm']
        exigir(assinatura(recibo)==digest and recibo['origem']==k and recibo['revisao']==rev
               and rev['pacote']==cart['versao_diagnostico'], 'recorte revisado mudou em '+k)
        c = recibo['confronto']
        if c.get('conciliacao_sha256'):
            exigir(assinatura(julg[k]['conciliacoes']['outro'])==c['conciliacao_sha256'],
                   'conciliação contábil alterada em '+k)
        for fonte in c.get('fontes',[]):
            f = C.fonte_cliente(controle.parents[2],fonte['fonte'])
            exigir(sha(f)==fonte['sha256'],'fonte do confronto alterada em '+k)
        if 'teto' in c:
            exigir(teto_conciliado(itens[k],c),'teto por competência divergente em '+k)
        if c.get('documento'):
            f = C.fonte_cliente(controle.parents[2],c['documento']['fonte'])
            exigir(sha(f)==c['documento']['sha256'],'documento de saldo alterado em '+k)
        if c.get('por_documento'):
            mensal = {}
            for p in itens[k]['parcelas']:
                if not p.get('etapa_de'):
                    mes = p['competencia']
                    mensal[mes] = mensal.get(mes,Decimal(0))+Decimal(str(p['valor']))
            exigir(mensal=={mes:Decimal(str(v)) for mes,v in rev['apuracao']['diferenca_por_competencia'].items()},
                   'parcelas da carteira divergem do recorte em '+k)


def materializar(pacote, carteira, indice, provas):
    """Uma única montagem técnica por conjunto de provas. Nunca executada pelo botão comercial."""
    import cabecalho_sumario as cab
    import resumo_pontos
    import pythoncom
    import shutil
    cart = C.carregar(carteira)
    an = carteira.parent
    exigir(pacote.resolve() == (an/'Execucoes PF'/'diagnosticos'/cart['versao_diagnostico']).resolve(),
           'pacote técnico de outra carteira')
    elegiveis = {k:v for k,v in provas.items() if v.get('confronto')}
    if not elegiveis or indice.exists():
        return None
    cfg = C.ler_json(an/'_base/modelo_sumario.json') or {}
    raiz = an.parent.parent
    modelo = an/'_base/modelo_oficial'/Path(cfg.get('arquivo','')).name
    exigir(modelo.is_file() and modelo.suffix.lower() in ('.xlsx','.xlsm')
           and sha(modelo) == cfg.get('sha256'), 'modelo oficial ausente ou divergente')
    pasta = indice.parent/'evidencias'
    pasta.mkdir(exist_ok=True,parents=True)
    exigir(pasta.resolve().parent == indice.parent.resolve(), 'pasta de evidências redirecionada')
    itens = {i['id']:i for i in cart['itens']}
    origens = {k:v['arquivados'] for k,v in provas.items() if v.get('arquivados')}
    for k,v in elegiveis.items():
        exigir(k in itens and k == v['origem'] and v['pacote'] == pacote.name
               and resumo_pontos.valor(itens[k]) == v['confronto'].get('teto',v['valor']) and itens[k]['tipo'] == v['tipo']
               and (pacote/v['arquivo']).resolve().is_relative_to(pacote.resolve())
               and sha(pacote/v['arquivo']) == v['sha256'] and sha(pacote/v['base']) == v['base_sha256'],
               'memória ou base divergente da origem ' + k)
    # A revisão de escopo não mudou a montagem das provas. Aceitar o cache do
    # montador anterior somente para as mesmas origens, regras, carteira e modelo.
    entradas = [assinatura_tecnica(cart),provas,cfg['sha256']]
    chave = assinatura(entradas+[sha(Path(__file__))])
    for digest in ('acc22d5694f8e987a6279d256079dc7969b076f2b6c500923ed31741a73f8770',
                   '136734003e92b988f5dbda9697952818b2d17eaafed88a5c6e49e18268a8c0ca'):
        anterior = assinatura(entradas+[digest])
        if (pasta/('tecnico-'+anterior+'.json')).is_file():
            chave = anterior
            break
    mapa = pasta/('tecnico-'+chave+'.json')
    if mapa.exists():
        salvo = C.ler_json(mapa)
        exigir(salvo['chave'] == chave and (indice.parent/salvo['arquivo']).resolve().parent == pasta.resolve()
               and sha(indice.parent/salvo['arquivo']) == salvo['sha256'], 'evidência técnica modificada')
        if salvo.get('recortes'):
            _conferir_recortes_revistos(salvo,indice.parent,cart)
        return salvo
    cad = C.ler_json(raiz/'1. Documentos/Dados/situacao_fiscal.json',{}) or {}
    dados = C.ler_json(pacote/'achados.json')
    perfil = (dados.get('parametros_analise') or {}).get('perfil') or {}
    ident = cad.get('cabecalho') or {}
    cnpj = re.sub(r'\D','',str(ident.get('cnpj') or cart['cliente'].get('cnpj') or ''))
    declarado = re.sub(r'\D','',str(cart['cliente'].get('cnpj') or ''))
    estabelecimentos = {re.sub(r'\D','',str(x)) for x in perfil.get('estabelecimentos') or []}
    exigir(len(cnpj)==14 and (declarado == cnpj if declarado else cnpj in estabelecimentos),
           'CNPJ da carteira sem confirmação no cadastro')
    doc = dict(diagnostico=pacote.name, carteira=assinatura_tecnica(cart), chave=chave, pontos=[],
               arquivados=origens, receita=max(92,len(itens)+20), formatos={}, versao=1)
    per,_ = cab.periodo_e_faturamento(raiz, janela=doc)
    exigir('faturamento' in doc and ident.get('nome') and perfil.get('irpj') and perfil.get('cnae'),
           'conferir cadastro, regime e faturamento da empresa')
    doc['fim_receita'] = doc['receita']+2
    julg = (C.ler_json(an/'julgamento.json',{}) or {}).get('carteira',{})
    for k,v in elegiveis.items():
        i = itens[k]
        c = v['confronto']
        if c.get('recorte_sha256'):
            rev = julg[k]['confronto_tributario_wgm']
            exigir(assinatura(rev)==c['recorte_sha256'], 'julgamento alterado durante a materialização')
            recibo = dict(origem=k,revisao=rev,confronto=c)
            digest = assinatura(recibo)
            arquivo = pasta/(digest+'.json')
            if not arquivo.exists():
                C.gravar_atomico(arquivo,recibo)
            doc.setdefault('recortes',{})[k] = digest
        ex = i.get('executivo') or {}
        jur = resumo_pontos.classificacao(i)
        titulo = ex.get('titulo') or i['titulo']
        trib = i.get('grupo_comercial') or grupo_comercial(i)
        exigir(trib in GRUPOS and jur.casefold() in ('pacificado','não pacificado'), 'classificação pendente em '+k)
        contar = not ('volume' in c or c.get('material') or i.get('sobreposicao') or i.get('sobreposicao_rel') or i.get('sobreposicao_externa')
                      or any(p.get('efeito') == 'uso_futuro' or p.get('etapa_de') for p in i['parcelas']))
        ponto = dict(id=k,origens={k:[p['id'] for p in i['parcelas']]},type=i['tipo'],tax=trib,
                     title=titulo,desc=ex.get('situacao') or i.get('o_que_aconteceu'),
                     rec=ex.get('recomendacao') or i.get('caminho'),law=i.get('fundamento'),
                     jur='Pacificado' if jur.casefold()=='pacificado' else 'Não Pacificado',
                     grade=i.get('grau'),name=titulo,v=c.get('teto',v['valor']),totalizar=contar,radar=contar,
                     condicao='Fora do total' if not contar else 'Ver condições de implementação' if i.get('falta') else 'Conforme memória',
                     documentos=i.get('falta') or '', contexto=trib,celula='C6',blocos=[],recorte_validado=True,
                     pivots=int(v['confronto']['linhas']>1),base_sha256=v['base_sha256'],memoria_sha256=v['sha256'],
                     dependencias=i.get('dependencias') or [],monetizacao=i.get('monetizacao') or {})
        if c.get('material') or 'volume' in c or 'selic' in c or 'ponte' in c:
            ponto['celula'] = 'E6'
        if 'ponte' in c:
            ponto.update(totalizar=False,radar=False,condicao='Cenário condicionado · fora dos totais')
        if c.get('material'):
            ponto['condicao'] = 'Valor anterior · revisão pendente'
        if 'volume' in c:
            ponto['condicao'] = 'Volume reclassificado · fora dos passivos'
        if 'teto' in c:
            ponto['condicao'] = 'Teto contingente · fora dos passivos comprovados'
        exigir(all(ponto[h] for h in ('title','rec','desc','law')), 'texto técnico incompleto em '+k)
        doc['pontos'].append(ponto)
    doc['pontos'].sort(key=lambda p:(p['type']=='Risco',GRUPOS.index(p['tax']),-p['v'],p['id']))
    for n,p in enumerate(doc['pontos'],1):
        p['ordem'] = n
        p['aba'] = p['destino'] = f'{n:02} '+re.sub(r"[\[\]:*?'/\\]",' ',p['title'])[:27].strip()
    doc['revisoes_materiais'] = sorted(k for k,v in elegiveis.items() if v['confronto'].get('material'))
    doc['pendentes'] = sorted((set(itens)-set(elegiveis)-set(origens)) | set(doc['revisoes_materiais']))
    if doc.get('recortes'):
        _conferir_recortes_revistos(doc,indice.parent,cart)
    teses = {}
    for k,i in itens.items():
        if i.get('tese_consolidacao') and k not in origens:
            teses.setdefault(i['tese_consolidacao'],[]).append(k)
    doc['consolidacoes_pendentes'] = [ids for ids in teses.values() if len(ids)>1]
    def preparar(b):
        base = b.Worksheets(1)
        exigir(base.Name in ('Sumário Executivo','Oportunidades e Riscos'), 'modelo de Sumário desconhecido')
        if base.Name == 'Sumário Executivo':
            base.Name = 'Modelo original'
        s = b.Worksheets.Add(base)
        s.Name = 'Sumário Executivo'
        base.Visible = 0
        s.Range('A1').Value2 = ('Conferência técnica parcial' if doc['pendentes'] or doc['consolidacoes_pendentes']
                                else 'Sumário Executivo')
        s.Range('A2').Value2 = 'CNPJ '+cnpj
        s.Range('D2').Value2 = ident['nome']
        s.Range('F2').Value2 = per
        s.Range('A4').Value2 = str(perfil['irpj']).replace('_',' ')
        s.Range('D4').Value2 = str(perfil.get('modelo_receita') or perfil['cnae'])
        s.Range('F4').Value2 = doc['faturamento']
        s.Range('G4').Value2 = doc['periodo_receita']
        s.Range('A1:H5').WrapText = True
        s.Range('A1:H5').RowHeight = 65
        s.Range('A1:H1').Merge()
        s.Range('A1:H1').Interior.Color = 6240798
        s.Range('A1:H1').Font.Color = 16777215
        s.Range('A6:H6').Value2 = (COLUNAS,)
        s.ListObjects.Add(1,s.Range('A6:H7'),None,1)
        for p in doc['pontos']:
            _aba_analitica(b,p,pacote,elegiveis[p['id']],base)
    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        with tempfile.TemporaryDirectory(prefix='pf-wgm-') as td:
            livro = Path(td)/('provas'+modelo.suffix)
            doc['qualidade'] = _excel_sta(modelo,livro,doc,doc['pontos'],lambda _:None,preparar)
            doc['sha256'] = sha(livro)
            alvo = pasta/(doc['sha256']+modelo.suffix)
            if not alvo.exists():
                with tempfile.TemporaryDirectory(dir=pasta) as estagio:
                    copia = Path(estagio)/alvo.name
                    shutil.copyfile(livro,copia)
                    exigir(sha(copia)==doc['sha256'], 'cópia WGM divergente')
                    copia.rename(alvo)
            exigir(sha(alvo)==doc['sha256'], 'fonte WGM divergente')
            doc['arquivo'] = alvo.relative_to(indice.parent).as_posix()
            if doc.get('recortes'):
                _conferir_recortes_revistos(doc,indice.parent,cart)
            C.gravar_atomico(mapa,doc)
    finally:
        pythoncom.CoUninitialize()
    return doc


def arquivar_prova(origem, pasta, item):
    import shutil
    arquivo = (origem / item['arquivo']).resolve()
    arquivo.relative_to(origem.resolve())
    exigir(sha(arquivo) == item['sha256'], 'prova arquivada alterada')
    copia = pasta / 'arquivados' / (item['sha256'] + arquivo.suffix)
    copia.parent.mkdir(parents=True, exist_ok=True)
    exigir(copia.resolve().parent == pasta.resolve()/'arquivados', 'destino de prova redirecionado')
    if not copia.exists():
        with tempfile.TemporaryDirectory(dir=copia.parent) as temporaria:
            tmp = Path(temporaria) / copia.name
            shutil.copyfile(arquivo, tmp)
            exigir(sha(tmp) == item['sha256'], 'cópia arquivada divergente')
            tmp.rename(copia)
    exigir(sha(copia) == item['sha256'], 'cópia arquivada divergente')
    return dict(item, arquivo=copia.relative_to(pasta).as_posix())


def _escopo_tecnico(doc,cart,pacote,provas):
    """Apresentação condicionada requer demonstração reproduzida. Um nominal isolado não basta."""
    from copy import deepcopy
    doc = deepcopy(doc)
    itens = {i['id']:i for i in cart['itens']}
    pontos = {p['id']:p for p in doc['pontos']}
    julg = C.ler_json(pacote.parents[2]/'julgamento.json')['carteira']
    exigir(set(provas)==set(itens) and len(pontos)==len(doc['pontos']) and
           set(pontos)=={k for k,v in provas.items() if v.get('confronto')} and
           set(doc['arquivados'])=={k for k,v in provas.items() if v.get('arquivados')},
           'universo de provas incompleto ou divergente')
    escopo = dict(segregados={},condicionados={},fontes={},revisoes={})
    for k,i in itens.items():
        v = provas[k]
        exigir(v['origem']==k and v['pacote']==pacote.name and v['tipo']==i['tipo'],'origem do escopo divergente')
        fonte = {h:v[h] for h in ('base','base_sha256','arquivo','sha256')}
        rev = (julg.get(k) or {}).get('confronto_tributario_wgm')
        if rev and k not in doc['arquivados']:
            exigir(assinatura(rev)==v.get('recorte_sha256') and rev['base_sha256']==v['base_sha256']
                   and rev['memoria_sha256']==v['sha256'] and rev['pacote']==pacote.name
                   and rev['valor_legado']==v['valor'] and rev['base']==v['base'],'revisão divergente em '+k)
            fonte['recorte'] = assinatura(rev)
        escopo['fontes'][k] = fonte
        if k in doc['arquivados']:
            continue
        p = pontos.get(k)
        c = v.get('confronto') or {}
        if c.get('material') or (rev or {}).get('estado_da_prova')=='ajuste_numerico_material':
            escopo['segregados'][k] = 'Revisão material pendente de validação e aprovação'
            if c.get('material'):
                exigir(c['legado']==v['valor'] and c['diferenca']!=v['valor'],'revisão sem diferença em '+k)
                escopo['revisoes'][k] = dict(anterior=v['valor'],revisto=c['diferenca'])
                escopo['segregados'][k] = f"Revisão de {br(v['valor'])} para {br(c['diferenca'])} · aguarda aceite comercial"
        elif not p:
            estado = (rev or {}).get('estado_da_prova')
            motivo = {'cenario_documentado':'Cenário demonstrado sem exposição líquida comprovada',
                      'parte_numerica_documentada':'Somente parte do valor está demonstrada',
                      'documentacao_e_formato':'Confronto incompleto na base de origem'}.get(estado,
                      'Sem demonstração suficiente da diferença tributária')
            escopo['segregados'][k] = motivo
        else:
            exigir(p['v']==c.get('teto',v['valor']) and p['base_sha256']==v['base_sha256']
                   and p['memoria_sha256']==v['sha256'] and p['law'] and c['linhas']>0
                   and c['medida'] and v['calculo'],'demonstração técnica incompleta em '+k)
            documento = p.get('documentos') or (rev or {}).get('dependencia')
            estimada = any(x.get('classe')=='estimada' for x in i['parcelas'] if not x.get('etapa_de'))
            if documento and (estimada or any(cod.endswith('/'+k) for cod in
                    cart['atualizacao_incremental']['impedimentos'] if not cod.startswith('wgm/'))):
                escopo['condicionados'][k] = dict(metodo=c['medida'],premissas=v['calculo'],documento=documento)
                p.update(totalizar=False,radar=False,condicionado=True,
                         condicao='Cenário condicionado · fora dos totais',documentos=documento)
                p['desc'] = 'Cenário condicionado. '+p['desc']
                p['rec'] = p['rec']+' Condição para implementar: '+documento
    exigir(set(doc['pendentes'])==set(escopo['segregados']),'pendências incompatíveis com a prova técnica')
    doc['escopo_wgm'] = escopo
    return doc


def atualizar_potencial(doc,cart,pac,indice,dec):
    """Atualiza somente a projeção. Anexa medidas antes ausentes em cópia do livro assinado."""
    import resumo_pontos as R
    import shutil
    from copy import deepcopy
    doc = deepcopy(doc)
    esc = doc['escopo_wgm']
    itens = {i['id']:i for i in cart['itens']}
    ctrl = indice.parent
    antiga = {}
    for f in sorted((ctrl/'revisoes_incrementais').glob('*.json'),key=lambda p:p.stat().st_mtime_ns):
        if f.stem!=sha(f):
            continue
        anterior = C.ler_json(f)
        if anterior.get('versao_diagnostico')==pac.name and {i['id'] for i in anterior.get('itens',[])}==set(itens):
            antiga = {i['id']:i for i in anterior['itens']}
            esc['carteira_anterior'] = f.stem
            break
    exigir(sha(pac/'achados.json')==C.ler_json(pac/'diagnostico.json')['registro_sha256'],'registro de achados alterado')
    dados = {a['id']:a for a in C.ler_json(pac/'achados.json')['achados']}
    julg = C.ler_json(ctrl.parent/'julgamento.json')['carteira']
    novas = {}
    for p in doc['pontos']:
        if p.get('condicionado'):
            p['desc'] = p['desc'].removeprefix('Cenário condicionado. ')
            p['condicao'] = 'Estimativa sujeita à validação documental'
        if p['id'] in esc['revisoes']:
            p.update(v=esc['revisoes'][p['id']]['revisto'],celula='C6')
    for k in list(esc['segregados']):
        if k in esc['revisoes']:
            continue
        i,a = itens[k],dados[k]
        rev = (julg.get(k) or {}).get('confronto_tributario_wgm')
        if not rev or not a.get('valor') or rev.get('estado_da_prova') not in (
                'documentacao','documentacao_e_formato','cenario_documentado','parte_numerica_documentada','ajuste_numerico_material'):
            continue
        if not rev.get('dependencia') or not rev.get('checagem') or not a.get('calculo',{}).get('descricao'):
            continue
        if rev['estado_da_prova']=='ajuste_numerico_material' and not (rev.get('apuracao') or {}).get('cenario_recalculado'):
            continue
        fonte = esc['fontes'][k]
        exigir(a['valor']==R.valor(i)==a['memoria']['pasta']['valor_formula'] and
               a['memoria']['pasta']['sha256']==fonte['sha256'] and a['tipo']==i['tipo']
               and not a['memoria'].get('problemas') and a['status'] in ('aprovado','pendente')
               and all(x['classe']=='estimada' for x in i['parcelas'] if not x.get('etapa_de')),
               'identidade da estimativa divergente em '+k)
        prova = dict(fonte,origem=k,cenario=(a,rev))
        c = prova['confronto'] = _cenario_memoria(pac,prova,[])
        ex = i.get('executivo') or {}
        tit = ex.get('titulo') or i['titulo']
        n = len(doc['pontos'])+1
        aba = f'{n:02} '+re.sub(r'[\[\]:*?\x2f\\]',' ',tit)[:27].strip(" '")
        jur = R.classificacao(i).casefold()
        exigir(jur in ('pacificado','não pacificado') and i.get('grupo_comercial') in GRUPOS,'classificação ausente em '+k)
        rec = (ex.get('recomendacao') or i['caminho'])+' '+rev['dependencia']
        p = dict(id=k,origens={k:[x['id'] for x in i['parcelas']]},type=i['tipo'],tax=i['grupo_comercial'],
                 title=tit,aba=aba,destino=aba,ordem=n,desc=c['nota'],rec=rec,law=i['fundamento'],
                 jur='Pacificado' if jur=='pacificado' else 'Não Pacificado',grade=i.get('grau'),name=tit,
                 v=c['diferenca'],totalizar=not c['referencia'],radar=False,referencia=c['referencia'],
                 condicao=c['referencia'] or 'Estimativa',documentos=i.get('falta') or rev['dependencia'],
                 contexto=i['grupo_comercial'],celula='C6',blocos=[],recorte_validado=True,condicionado=True,
                 pivots=int(c['linhas']>1),base_sha256=fonte['base_sha256'],memoria_sha256=fonte['sha256'])
        novas[k] = prova
        doc['pontos'].append(p)
        esc['condicionados'][k] = dict(metodo=c['medida'],premissas=rev['checagem'],documento=p['documentos'])
        if p['v']!=a['valor']:
            esc['revisoes'][k] = dict(anterior=a['valor'],revisto=p['v'])
            esc['segregados'][k] = f"Revisão de {br(a['valor'])} para {br(p['v'])} · aguarda aceite comercial"
        else:
            del esc['segregados'][k]
    esc['equivalentes'] = {}
    for k,i in itens.items():
        z = antiga.get(k)
        if not z or not i.get('revisao_material') or k in esc['revisoes'] or not dec.get(k):
            continue
        if z.get('revisao_material') and z['revisao_material']!=dec[k].get('revisao_material'):
            continue
        if (all(z.get(h)==i.get(h) for h in ('tipo','potencial','conclusao','classificacao_material','parcelas',
                'sobreposicao_rel','dependencias','grau')) and
                (z.get('natureza')==i.get('natureza') or
                 (i['tipo']=='Risco' and not z.get('natureza') and i.get('natureza')=='pacificado'))):
            esc['equivalentes'][k] = i['revisao_material']
    esc.update(potencial=True,livro_anterior=doc['sha256'])
    doc['pendentes'] = sorted(esc['segregados'])
    doc['revisoes_materiais'] = sorted(esc['revisoes'])
    if novas:
        import pythoncom
        origem = ctrl/doc['arquivo']
        def completar(b):
            modelo = b.Worksheets(len(doc['pontos'])-len(novas)+2)
            for p in doc['pontos']:
                if p['id'] in novas:
                    _aba_analitica(b,p,pac,novas[p['id']],modelo)
        pythoncom.CoInitialize()
        try:
            with tempfile.TemporaryDirectory(prefix='wgm-') as td:
                livro = Path(td)/origem.name
                doc['qualidade'] = _excel_sta(origem,livro,doc,doc['pontos'],lambda _:None,completar)
                doc['sha256'] = sha(livro)
                alvo = origem.with_name(doc['sha256']+origem.suffix)
                if not alvo.exists():
                    with tempfile.TemporaryDirectory(dir=alvo.parent) as estagio:
                        tmp = Path(estagio)/alvo.name
                        shutil.copyfile(livro,tmp)
                        exigir(sha(tmp)==doc['sha256'],'cópia técnica divergente')
                        tmp.rename(alvo)
                doc['arquivo'] = alvo.relative_to(ctrl).as_posix()
        finally:
            pythoncom.CoUninitialize()
    return doc


def _conferir_escopo(doc,cart,pasta):
    escopo = doc['escopo_wgm']
    pacote = pasta.parent/'Execucoes PF'/'diagnosticos'/cart['versao_diagnostico']
    julg = C.ler_json(pasta.parent/'julgamento.json')['carteira']
    ids = {i['id'] for i in cart['itens']}
    pontos = {p['id']:p for p in doc['pontos']}
    exigir(set(escopo['fontes'])==ids and set(escopo['segregados'])==set(doc['pendentes'])
           and set(pontos)|set(doc['arquivados'])|set(escopo['segregados'])==ids
           and set(pontos)&set(escopo['segregados'])==set(doc['revisoes_materiais']),
           'cobertura do escopo WGM divergente')
    for k,f in escopo['fontes'].items():
        for h,s in (('base','base_sha256'),('arquivo','sha256')):
            arq = C.fonte_cliente(pacote,f[h])
            exigir(sha(arq)==f[s],'arquivo de origem alterado em '+k)
        rev = (julg.get(k) or {}).get('confronto_tributario_wgm')
        if k not in doc['arquivados']:
            exigir((assinatura(rev) if rev else None)==f.get('recorte'),'revisão do escopo mudou em '+k)
    for k,v in escopo['condicionados'].items():
        p = pontos[k]
        exigir(p.get('condicionado') and (escopo.get('potencial') or not p['totalizar']) and not p['radar'] and
               all(v.get(h) for h in ('metodo','premissas','documento')),'cenário sem condição em '+k)


def congelar(pacote, carteira, indice, *, materializado=None, provas=None):
    """Guarda a evidência que veio do montador. Não recompõe a investigação nem lê decisões."""
    import shutil
    cart = C.carregar(carteira)
    origem = Path(pacote) / 'evidencias_wgm.json'
    if not origem.is_file():
        origem = Path(indice)
    doc = materializado if materializado is not None else json.loads(origem.read_text('utf-8-sig'))
    if materializado is not None and provas is not None:
        doc = _escopo_tecnico(doc,cart,pacote,provas)
    exigir((not doc.get('pendentes') or doc.get('escopo_wgm')) and not doc.get('consolidacoes_pendentes'),
           'evidências ou consolidações ainda incompletas')
    if materializado is not None:
        origem = Path(indice)
    conferir_carteira(doc, cart, pasta=Path(indice).parent)
    exigir(doc['diagnostico'] == cart['versao_diagnostico'],
           'índice fora da versão técnica')
    fonte = (origem.parent / doc['arquivo']).resolve()
    fonte.relative_to(origem.parent.resolve())
    exigir(fonte.suffix.lower() in ('.xlsx', '.xlsm') and sha(fonte) == doc['sha256'], 'assinatura da evidência')
    vistos = set()
    ids = {it['id']: {par['id'] for par in it['parcelas']} for it in cart['itens']}
    for p in doc['pontos']:
        exigir(p['origens'] and p['aba'] and p['law'] and p['rec'] and p['desc'] and p['condicao'],
               'memória incompleta')
        for chave, parcelas in p['origens'].items():
            exigir(chave not in vistos and chave in ids and set(parcelas) <= ids[chave],
                   'origem inválida ou duplicada')
            vistos.add(chave)
    # Migração de entregas antigas: uma fonte arquivada não vira ponto apresentável.
    for chave, fontes in doc.get('arquivados', {}).items():
        exigir(chave in ids and chave not in vistos and fontes, 'arquivamento sem origem')
        for item in fontes:
            item.update(arquivar_prova(origem.parent, indice.parent, item))
        vistos.add(chave)
    vistos.update((doc.get('escopo_wgm') or {}).get('segregados',{}))
    exigir(vistos == set(ids), 'faltam componentes técnicos de cartões da carteira')
    conferir_fonte = examinar_xml(fonte)
    destino = indice.parent / 'evidencias' / (doc['sha256'] + fonte.suffix.lower())
    destino.parent.mkdir(exist_ok=True, parents=True)
    if not destino.exists():
        with tempfile.TemporaryDirectory(dir=destino.parent) as pasta:
            tmp = Path(pasta) / destino.name
            shutil.copyfile(fonte, tmp)
            exigir(sha(tmp) == doc['sha256'], 'cópia técnica divergente')
            tmp.rename(destino)
    exigir(sha(destino) == doc['sha256'], 'arquivo técnico divergente')
    doc['arquivo'] = destino.relative_to(indice.parent).as_posix()
    versao = indice.parent / ('evidencias_wgm-' + assinatura(doc) + '.json')
    if not versao.exists():
        C.gravar_atomico(versao, doc)
    C.gravar_atomico(indice, doc)
    return dict(conferir_fonte, origens=len(vistos), sha256=doc['sha256'])
