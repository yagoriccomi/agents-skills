"""Etapa B/C: transforma o registro e as decisões de layout em montagem.json.

Não lê consultas nem recalcula tributos. IDs de origem permanecem estáveis;
numeração de apresentação e agrupamentos pertencem à especificação do cliente.
"""
import argparse
import hashlib
from decimal import Decimal
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato import carregar_spec, caminho, dinheiro, salvar_json, parametros_analise, versao_arquivo, hash_base, origens_consulta
from frentes import estado_cobertura, faixa_cobertura


def montar_spec(especificacao):
    spec, raiz, saida = carregar_spec(especificacao)
    registro = json.loads((saida / 'achados.json').read_text(encoding='utf-8-sig'))
    if caminho(raiz, registro['especificacao']) != Path(especificacao).resolve() or registro['data_analise'] != spec['data_analise']:
        raise ValueError('Registro pertence a outra especificação/data; executar a etapa A correta')
    if registro.get('parametros_analise') != parametros_analise(spec) or 'documentos' not in registro:
        raise ValueError('Parâmetros de análise alterados ou registro anterior ao controle: repetir etapa A')
    if not registro.get('motor_sha256'):
        raise ValueError('Registro sem identificação do motor de análise')
    for relativo, versao in registro['documentos'].items():
        arquivo = caminho(raiz, relativo)
        if not arquivo.is_file() or versao_arquivo(arquivo) != versao:
            raise ValueError(f'Documento alterado: {relativo}; repetir etapa A')
    if registro.get('recortes_sha256') and registro['recortes_sha256'] != hashlib.sha256(caminho(raiz, spec['recortes']).read_bytes()).hexdigest():
        raise ValueError('Recortes mudaram: repetir etapa A')
    from arquivos_producao import fonte as localizar
    for codigo, fonte in registro['fontes'].items():
        cfg = spec['consultas'][codigo]
        origens = origens_consulta(raiz, cfg['arquivo'], saida, sha256=cfg.get('sha256') or fonte.get('sha256'))
        if origens != [localizar(raiz, fonte['arquivo'], sha256=fonte.get('sha256'))]:
            raise ValueError('Seleção de origem mudou: repetir etapa A')
        st = origens[0].stat()
        identidade = [fonte['arquivo'], spec['consultas'][codigo]['aba_base'], st.st_size, st.st_mtime_ns]
        if hashlib.sha256(json.dumps(identidade).encode()).hexdigest() != fonte['versao']:
            raise ValueError('Consulta mudou: repetir etapa A')
    return preparar_layout(spec, raiz, saida, registro, Path(especificacao))


TITULO_PENDENTES = 'Fora do total confirmado: oportunidades estimadas, teses não pacificadas, riscos e pendências documentais excepcionais'
ROTULO_CLASSE = {'estimada': 'Oportunidade estimada — pendente de validação documental',
                 # R26/R27 (Diego, 29/11/2026): sem valor não é oportunidade; é pendência documental excepcional
                 'a_apurar': 'Pendência documental excepcional — sem base para estimativa; não é oportunidade'}


def formatar_reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def evidencia_da_base(a, base_achado):
    """Evidência documental padrão (24/11/2026) para achado aprovado cuja fonte não tem dinâmica (papel de rotina AP_*,
    papel de apoio): o quadro é a própria base do achado gravada pelo motor (exatamente as linhas que compõem o valor),
    copiada para A3, e o valor fica numa célula à direita com a mesma conta do motor (`levantamento.registrar`).
    Não se aplica a consulta com dinâmica: ali a evidência continua sendo a aba da dinâmica (tipo consulta)."""
    import openpyxl
    from openpyxl.utils import get_column_letter as letra
    wb = openpyxl.load_workbook(base_achado, read_only=True)
    try:
        ws = wb['Base'] if 'Base' in wb.sheetnames else wb.worksheets[0]
        linhas = ws.iter_rows(values_only=True)
        cab = [str(c) if c is not None else '' for c in next(linhas, [])]
        dados = [r for r in linhas if r and any(v is not None for v in r)]
        n = len(dados)
        aba = ws.title
    finally:
        wb.close()
    if not cab or not n:
        raise ValueError(f"{a['id']}: base do achado vazia; evidência automática impossível")
    def faixa(coluna):
        if coluna not in cab:
            raise ValueError(f"{a['id']}: coluna {coluna} ausente da base do achado")
        c = letra(cab.index(coluna) + 1)
        return f'{c}4:{c}{n + 3}'                    # cabeçalho copiado na linha 3, dados da 4 em diante
    calc = a.get('calculo') or {}
    if a.get('deducoes'):
        raise ValueError(f"{a['id']}: achado com deduções exige evidência registrada no recorte")
    if 'valor_coluna' in calc:
        formula = f"=ROUND(SUM({faixa(calc['valor_coluna'])}),2)"
    elif 'base_coluna' in calc:
        formula = (f"=ROUND(SUM({faixa(calc['base_coluna'])})*({float(calc['aliquota_pis'])}"
                   f"+{float(calc['aliquota_cofins'])}),2)")
    elif 'pis_coluna' in calc and 'cofins_coluna' in calc:
        formula = f"=ROUND(SUM({faixa(calc['pis_coluna'])})+SUM({faixa(calc['cofins_coluna'])}),2)"
    else:
        raise ValueError(f"{a['id']}: cálculo sem coluna de valor; registre a evidência no recorte")
    rotulo, valor = letra(len(cab) + 2), letra(len(cab) + 3)
    formulas = {f'{rotulo}3': 'Valor do achado', f'{valor}3': formula}
    # 2.3.16 (caso de referência, T17_SN_CSLL25): o valor do achado é o líquido da memória (bruto menos o já escriturado, pago,
    # pedido ou compensado: R$ 3.063.547,56 de DCOMP); a evidência somava só a base (R$ 3.109.615,12 contra 46.067,56) e
    # a montagem recusava. O aproveitamento vai numa célula própria e sai do valor.
    aprov = sum(float(x.get('valor') or 0) for x in ((a.get('memoria') or {}).get('aproveitamento') or [])
                if isinstance(x, dict))
    if aprov > 0:
        formulas[f'{rotulo}4'] = 'Já escriturado, pago, pedido ou compensado (memória de cálculo)'
        formulas[f'{valor}4'] = f'={round(aprov, 2)!r}'          # fórmula em sintaxe inglesa (independe da localidade)
        formulas[f'{valor}3'] = formula.replace('=ROUND(', '=ROUND((', 1).rsplit(',2)', 1)[0] + f')-{valor}4,2)'
    formulas.update(_quadro_mensal(cab, dados, calc, faixa, len(cab) + 2)
                    or {f'{rotulo}6': 'Período', f'{valor}6': str((a.get('apresentacao') or {}).get('periodo') or 'Todo o período da base'),
                        f'{rotulo}7': 'Valor no período', f'{valor}7': formula})  # ticket 06: base sem competência
    return {'aba_origem': aba, 'faixa_origem': f'A1:{letra(len(cab))}{n + 1}', 'celula_valor': f'{valor}3',
            'formulas': formulas}


COL_PERIODO = __import__('re').compile(r'(?i)^(per[ií]odo|compet[eê]ncia|m[eê]s|dt_?ini|data)')


def _competencia(v):
    """(ano, mês) de data, 'MM/AAAA', 'AAAA-MM' ou 'AAAAMM'; None se não for competência."""
    import re
    if hasattr(v, 'year') and hasattr(v, 'month'):
        return v.year, v.month
    s = str(v or '').strip()
    m = (re.fullmatch(r'(\d{1,2})/(\d{4})', s) or re.fullmatch(r'\d{1,2}/(\d{1,2})/(\d{4})', s[:10]))
    if m:
        return int(m.group(2)), int(m.group(1))
    m = re.fullmatch(r'(\d{4})-?(\d{2})(?:-\d{2}.*)?', s)
    return (int(m.group(1)), int(m.group(2))) if m and 1 <= int(m.group(2)) <= 12 else None


# texto que o MATCH da fórmula cobre ("MM/AAAA", "AAAA-MM", "AAAAMM"); outro formato cai na coluna única "Período"
TEXTO_MES = __import__('re').compile(r'(0[1-9]|1[0-2])/\d{4}|\d{4}-?(0[1-9]|1[0-2])')

def _quadro_mensal(cab, dados, calc, faixa, col0):
    """Padrão WGM (09/12/2026): achado sem dinâmica ganha tabela mensal em colunas (competências no cabeçalho, linha 6;
    valor do mês, linha 7, por fórmula sobre a base copiada). Sem coluna de competência na base: {} (evidencia_da_base
    grava a coluna única "Período").
    ponytail: só o valor bruto do mês; o aproveitamento da memória fica fora do quadro (o total do achado segue em E3)."""
    from openpyxl.utils import get_column_letter as letra
    for i, h in enumerate(cab):
        col = [r[i] if i < len(r) else None for r in dados] if COL_PERIODO.match(h) else []
        data = bool(col) and all(hasattr(x, 'year') for x in col)   # tipo uniforme: data em todas, ou texto coberto
        if col and (data or all(isinstance(x, str) and TEXTO_MES.fullmatch(x) for x in col)):
            meses = [_competencia(x) for x in col]
            break
    else:
        return {}
    p = faixa(cab[i])
    if 'valor_coluna' in calc:
        v = faixa(calc['valor_coluna'])
    elif 'base_coluna' in calc:
        v = f"{faixa(calc['base_coluna'])}*({float(calc['aliquota_pis'])}+{float(calc['aliquota_cofins'])})"
    else:
        v = f"({faixa(calc['pis_coluna'])}+{faixa(calc['cofins_coluna'])})"
    out = {f'{letra(col0)}6': 'Competência', f'{letra(col0)}7': 'Valor no mês'}
    for k, (ano, mes) in enumerate(sorted(set(meses)), 1):
        c = letra(col0 + k)
        out[f'{c}6'] = f'=DATE({ano},{mes},1)'
        cond = (f'(YEAR({p})={ano})*(MONTH({p})={mes})' if data
                else f'(ISNUMBER(MATCH({p},{{"{mes:02d}/{ano}","{ano}-{mes:02d}","{ano}{mes:02d}"}},0)))')
        # ponytail: cada mês arredonda a 2 casas; a soma dos meses pode diferir de E3 em centavos (sem coluna de ajuste)
        out[f'{c}7'] = f'=ROUND(SUMPRODUCT({cond}*{v}),2)'
    return out


CHAVE_INTERNA = __import__('re').compile(r'[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+')


def rotulo_ao_cliente(valor):
    """2.3.9 (112): rótulo que pode ir ao cliente; chave interna (palavras_com_sublinhado, sem espaço: "saldo_credor_quebra",
    "PREV_REGIME", "017_INS", id de achado) devolve ''. O Rótulo do Catálogo do Pool ("PC-067 — ...") passa."""
    t = str(valor or '').strip()
    return '' if not t or CHAVE_INTERNA.fullmatch(t) else t


def trocar_ids(texto, titulos):
    """2.3.9 (112: sobreposicao_externa "R1_F100_EXTEMP_4T24 (ticket 10): ..."): no texto livre que vai ao cliente, o id
    de achado vira o título entre aspas e a referência ao ticket sai."""
    import re as _re
    t = _re.sub(r'\s*\(ticket \d{2}\)', '', str(texto or ''))
    for i in sorted((k for k in titulos if k), key=len, reverse=True):
        if titulos[i]:
            t = _re.sub(r'(?<![\w])' + _re.escape(i) + r'(?![\w])', f'"{titulos[i]}"', t)
    return t


def pendentes_validacao(registro):
    """Linhas do quadro de pendentes do Sumário (regra de 16/11/2026).

    Inclusão automática: achado pendente com apresentacao.classe estimada ou a_apurar.
    Não somam ao total confirmado nem entre si quando houver sobreposição declarada.
    """
    linhas = []
    classificacao = classificacao_da_carteira(registro)
    perspectiva = perspectiva_da_carteira(registro)
    import comunicacao as CO
    CO.carregar_executivo(registro.get('raiz_cliente'))
    cart_itens = {x.get('id'): x for x in (registro.get('carteira') or {}).get('itens', []) if x.get('id')}
    for a in registro['achados']:
        ap = a.get('apresentacao') or {}
        # 2.3.17 (porta da regra da skill antiga, 04/12/2026): risco apurado com valor tem destino na entrega
        if (a['tipo'] == 'Risco' and a['status'] == 'pendente' and a.get('valor')
                and not ap.get('impedimento') and ap.get('classe') not in ('estimada', 'a_apurar')):
            raise ValueError(f"RISCO_APURADO_SEM_APRESENTACAO: {a['id']}: "
                             "registre apresentacao.classe='estimada', período, premissa e condição de validação")
        impedida = bool(ap.get('impedimento'))
        # hipótese juridicamente impedida incluída pelo Diego (25/11/2026): só neste quadro, fora de qualquer total
        if impedida and a['status'] == 'cancelado':
            continue
        if not impedida and (a['status'] != 'pendente' or ap.get('classe') not in ROTULO_CLASSE):
            continue
        if impedida:
            valor_txt = (formatar_reais(a['valor']) + ' (valor teórico)') if a.get('valor') is not None else 'Valor teórico não apurado'
        elif ap['classe'] == 'a_apurar':
            valor_txt = 'A apurar — ' + ap['destrava']
        elif ap.get('faixa'):
            valor_txt = f"{formatar_reais(a['valor'])} (faixa {formatar_reais(ap['faixa'][0])} a {formatar_reais(ap['faixa'][1])})"
        else:
            valor_txt = formatar_reais(a['valor'])
        for s in ap.get('subtotais') or []:
            valor_txt += f"; {s['rotulo']}: {formatar_reais(s['valor'])}"
        docs = '; '.join(f"{d['documento']}" + (f" (conferir: {d['conferir']})" if d.get('conferir') else '')
                         for d in CO._ap(a).get('documentos') or [] if isinstance(d, dict) and d.get('documento'))
        # R25: o procedimento após o recebimento vem do documento (apos_receber) ou, em empresa já diagnosticada, da
        # finalidade gravada no executivo.json; na falta dos dois, da recomendação executiva (que o traz por regra)
        docs_x = [d for d in (CO._ap(a).get('documentos') or []) if isinstance(d, dict)]
        apos = '; '.join(dict.fromkeys(str(d.get('apos_receber') or d.get('finalidade') or '').strip() for d in docs_x
                                       if str(d.get('apos_receber') or d.get('finalidade') or '').strip()))
        if not apos and CO.valido(a):
            apos = CO.recomendacao(a)
        if len(docs) > 4000:
            docs = f"{len(ap.get('documentos') or [])} documentos identificados na Lista de documentos.xlsx desta versão, por chave/nota, parcela e condição. A base detalhada da evidência acompanha o Sumário."
        sobre = __import__('totalizacao').ids({'apresentacao': ap}) + ([ap['sobreposicao_externa']] if ap.get('sobreposicao_externa') else [])
        # 2.3.9 (112: o quadro dizia "Possível sobreposição com R1_F100_EXTEMP_4T24"): ao cliente vai o título do outro item
        titulos = {x['id']: (x.get('apresentacao') or {}).get('titulo') or '' for x in registro['achados']}
        sobre = [titulos.get(s) or ('outro item deste diagnóstico' if rotulo_ao_cliente(s) == ''
                                    else trocar_ids(s, titulos)) for s in sobre]
        if impedida:                  # campos de estimada que a impedida confirmada não tem: vêm do impedimento
            imp = ap['impedimento']
            ap = dict(ap, premissa=ap.get('premissa') or imp['alcance'],
                      pendencia=ap.get('pendencia') or ('Impedimento: ' + imp['precedente_ou_norma']),
                      catalogo=ap.get('catalogo') or ('Hipótese juridicamente impedida: ' + imp['questao_decidida']))
        linhas.append({'id': a['id'], 'tipo': a['tipo'], 'classe': 'impedida' if impedida else ap['classe'],
                       'grupo': grupo_do_quadro(a, ap, impedida, registro),
                       'memoria': pasta_do_sumario(a).get('arquivo'),
                       'memoria_sha256': pasta_do_sumario(a).get('sha256'),
                       'rotulo_classe': (ROTULO_IMPEDIDA if impedida else 'Risco estimado — fora do confirmado' if a['tipo'] == 'Risco' and ap['classe'] == 'estimada' else 'Risco a apurar' if a['tipo'] == 'Risco' else ROTULO_CLASSE[ap['classe']]),
                       'base_recortada': a['base'], 'calculo': a.get('calculo'), 'fonte_original': a.get('fonte'),
                       'titulo': ap['titulo'], 'periodo': ap['periodo'], 'valor': a['valor'], 'valor_texto': valor_txt,
                       'grau': classificacao.get(a['id']) or ap['grau'], 'premissa': ap['premissa'], 'pendencia': ap['pendencia'], 'documentos': docs,
                       # R25 (29/11/2026): os cinco blocos da evidência da estimada (valor, memória, motivo, documentos e
                       # procedimento após o recebimento)
                       'motivo': (ap.get('sem_base_de_calculo') or ap.get('pendencia') or '') if ap.get('classe') == 'a_apurar' else (ap.get('pendencia') or ''),
                       'apos_receber': apos,
                       # padrão executivo (29/11/2026): os mesmos textos do Painel Final e do e-mail na aba de evidência
                       'situacao_exec': CO.situacao(a, (cart_itens.get(a['id']) or {}).get('natureza', '')) if CO.valido(a) else '',
                       'recomendacao_exec': CO.recomendacao(a, CO.prazo_de(cart_itens.get(a['id']))) if CO.valido(a) else '',
                       # A perspectiva de monetização (19/11/2026) vai na coluna de efeito: é informação independente do estado técnico.
                       'efeito': ' '.join(x for x in (ap.get('efeito', ''), perspectiva.get(a['id'], {}).get('frase', '')) if x),
                       'monetizacao': perspectiva.get(a['id'], {}).get('monetizacao'), 'esforco': perspectiva.get(a['id'], {}).get('esforco'),
                       'sobreposicao': ('Possível sobreposição com ' + ', '.join(sobre) + ': fora de qualquer subtotal conjunto até a conciliação') if sobre else '',
                       # 2.3.9 (112: "PREV_REGIME", "017_INS", "Papel de trabalho: AP_..." na coluna do cliente):
                       # código de classificação e papel interno não vão ao Sumário
                       'referencia': rotulo_ao_cliente(ap.get('catalogo')) or (
                           'Mapeamento no catálogo pendente' if not ap.get('catalogo') else '')})
    linhas.sort(key=lambda l: (ORDEM_GRUPOS.index(l['grupo']), -(l['valor'] or 0)))
    return linhas


ROTULO_IMPEDIDA = 'Hipótese juridicamente impedida — valor teórico, fora de qualquer total (não é crédito disponível)'
# 2.3.14 (caso de referência): um quadro por classificação, nesta ordem, abaixo da grade de confirmadas
ORDEM_GRUPOS = ('estimada_pacificada', 'condicionada', 'nao_pacificada', 'risco', 'impedida', 'a_apurar')
TITULOS_GRUPOS = {
    'estimada_pacificada': 'Oportunidades estimadas, tese pacificada (valor calculado; falta a prova de premissa nomeada)',
    'condicionada': 'Oportunidades com valor provado e realização condicionada (dependem de retificação ou ato prévio)',
    'nao_pacificada': 'Teses não pacificadas (dependem de decisão judicial; fora de qualquer total executável)',
    'a_apurar': 'Pendências documentais excepcionais (não são oportunidades: sem base para estimativa; fora da carteira e de qualquer total)',
    'risco': 'Riscos estimados e a apurar (líquidos de sobreposição)',
    'impedida': 'Hipóteses juridicamente impedidas (valor teórico; não é crédito disponível)',
}


def textos_sem_itens(pendentes):
    """Texto da linha neutra da grade quando não há confirmadas: reconcilia com o que está nos quadros e aponta o quadro
    (a grade não mostra R$ 0,00 sem explicação)."""
    out = {}
    for tipo, grupos in (('Oportunidade', ('estimada_pacificada', 'condicionada', 'nao_pacificada', 'a_apurar')),
                         ('Risco', ('risco',))):
        partes = []
        for g in grupos:
            itens = [p for p in pendentes if p['grupo'] == g and p['tipo'] == tipo]
            if not itens:
                continue
            soma = sum(float(p['valor']) for p in itens if p.get('valor') is not None)
            sem = sum(1 for p in itens if p.get('valor') is None)
            partes.append(f'{len(itens)} em "{TITULOS_GRUPOS[g].split(" (")[0]}"'
                          + (f', {formatar_reais(soma)}' if soma else '') + (f' ({sem} a apurar)' if sem else ''))
        nome = 'Nenhuma oportunidade confirmada' if tipo == 'Oportunidade' else 'Nenhum risco confirmado'
        out[tipo] = (f'{nome} nesta grade. ' +('Fora dela, nos quadros abaixo: ' + '; '.join(partes) + '.' if partes
                     else 'Nenhum item fora da grade.'))
    return out


def pasta_do_sumario(a) -> dict:
    """2.3.16 (P1-11): memória acima de LINHAS_MAX_PASTA vai ao Sumário pelo resumo por competência (mesmo valor,
    conferido no motor); a completa fica no pacote."""
    pasta = (a.get('memoria') or {}).get('pasta') or {}
    return pasta.get('resumo') or pasta


def _memoria_conferida(id, arquivo, sha, valor, base_dir):
    """Caminho da memória de cálculo do achado no pacote, conferida pelo sha256 do motor. Achado com valor e sem
    memória não tem evidência que reconstrua o total (2.3.14): a montagem para aqui, não no Excel."""
    if valor is None:
        return None
    if not arquivo:
        raise ValueError(f'EVIDENCIA_SEM_MEMORIA: {id}: achado com valor sem memória de cálculo no pacote; o motor da '
                         '2.3.14 grava bases/<id>_memoria.xlsx (refaça o pacote nesta versão)')
    p = Path(arquivo)
    if not p.is_absolute():
        p = caminho(base_dir, arquivo)
    if not p.is_file():
        alt = Path(base_dir) / 'bases' / Path(arquivo).name
        p = alt if alt.is_file() else p
    if not p.is_file():
        raise ValueError(f'EVIDENCIA_SEM_MEMORIA: {id}: memória {arquivo} ausente no pacote')
    import hashlib
    if sha and hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError(f'EVIDENCIA_SEM_MEMORIA: {id}: memória do pacote diferente da que o motor gravou')
    return str(p)


def grupo_do_quadro(a, ap, impedida, registro):
    if impedida:
        return 'impedida'
    if a['tipo'] == 'Risco':
        return 'risco'
    if ap.get('classe') == 'a_apurar':
        return 'a_apurar'
    item = next((x for x in (registro.get('carteira') or {}).get('itens', []) if x.get('id') == a['id']), {})
    if item.get('natureza') == 'nao_pacificado':
        return 'nao_pacificada'
    rec = ((a.get('memoria') or {}).get('recuperacao') or {}).get('natureza')
    if item.get('realizacao') == 'condicionada' or rec == 'realizacao_condicionada':
        return 'condicionada'
    return 'estimada_pacificada'


def perspectiva_da_carteira(registro):
    """Perspectiva de monetização por achado (carteira do registro): frase ao cliente, estado e esforço decidido.
    Versão sem a triagem devolve vazio e o quadro sai como antes."""
    import monetizacao
    return {x['id']: {'frase': monetizacao.frase(x['perspectiva']), 'monetizacao': x['perspectiva']['monetizacao'],
                      'esforco': x['perspectiva']['esforco']}
            for x in (registro.get('carteira') or {}).get('itens', []) if x.get('perspectiva')}


NAO_PACIFICADO = 'Não pacificado'
MARCA_ESTIMADA = ' — estimada, fora do total'      # vai na coluna de classificação; montar.ps1 soma só o que não traz "fora do total"
# Regra de entrega do Diego (29/11/2026, caso de referência): tese não pacificada aprovada aparece com a classificação, em
# subtotal próprio, e nunca no total confirmado.
MARCA_NAO_PACIFICADA = ' — tese não pacificada, fora do total confirmado'


def classificacao_da_carteira(registro):
    """Rótulo que vai ao cliente por achado: "Pacificado" ou "Não pacificado" (regra de 18/11/2026). Vem da carteira gravada no
    registro; versão sem carteira devolve vazio e a montagem mantém o grau do layout, como antes."""
    return {x['id']: x['classificacao'] for x in (registro.get('carteira') or {}).get('itens', []) if x.get('classificacao')}


def autorizacao_do_termo(layout, tipo):
    """Autorização no Termo: NENHUMA linha nasce autorizada (nem por grau de risco, nem pelo padrão do modelo).

    O padrão é "Não" e significa "sem decisão expressa registrada" (provisório), não rejeição. "Sim" exige `autorizacao_termo: "Sim"` e
    `decisao_autorizacao {por, data (AAAA-MM-DD), referencia}` no layout. Tese judicial (grau Alto) não entra na autorização administrativa.
    """
    aut, dec = layout.get('autorizacao_termo'), layout.get('decisao_autorizacao')
    ident = layout.get('item') or layout.get('aba')
    if aut not in (None, 'Sim', 'Não'):
        raise ValueError(f"{ident}: autorizacao_termo deve ser 'Sim' ou 'Não', não {aut!r}")
    if aut != 'Sim':
        return {'autorizacao_termo': 'Não', 'decisao_autorizacao': None}
    if tipo == 'Oportunidade' and (layout.get('grau') in ('Alto', 'Muito alto', NAO_PACIFICADO)
                                   or str(layout.get('classificacao') or '').startswith(NAO_PACIFICADO) or layout.get('impedida')):
        raise ValueError(f"TERMO-ALTO-NAO-AUTORIZAVEL: {ident} é tese judicial (grau Alto) e não entra na autorização administrativa")
    faltam = [c for c in ('por', 'data', 'referencia') if not str((dec or {}).get(c) or '').strip()]
    if faltam or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(dec['data'])):
        raise ValueError(f"TERMO-AUTORIZACAO-SEM-DECISAO: {ident} só vai 'Sim' com decisao_autorizacao {{por, data AAAA-MM-DD, referencia}} registrada; faltam/invalidos: {faltam or ['data']}")
    return {'autorizacao_termo': 'Sim', 'decisao_autorizacao': {c: str(dec[c]).strip() for c in ('por', 'data', 'referencia')}}


def preparar_layout(spec, raiz, saida, registro, especificacao, pacote=None):
    # hipótese juridicamente impedida nunca é linha da tabela que soma o total confirmado (25/11/2026): vai ao quadro
    ativos = {a['id']: a for a in registro['achados'] if a['status'] == 'aprovado'
              and not (a.get('apresentacao') or {}).get('impedimento')}
    cancelados = spec.get('cancelados', [])
    if len(set(cancelados)) != len(cancelados) or not set(cancelados) <= ativos.keys():
        raise ValueError('Cancelamento deve identificar componentes aprovados distintos')
    for id in cancelados:
        del ativos[id]
    # Estimadas (18/11/2026): oportunidade pendente com valor entra na tabela principal quando o layout a lista, com aba de
    # evidência própria. Fica marcada, fora do total confirmado e fora do Termo. Sem linha no layout, segue no quadro inferior.
    estimaveis = {a['id']: a for a in registro['achados'] if a['status'] == 'pendente' and a['tipo'] == 'Oportunidade'
                  and (a.get('apresentacao') or {}).get('classe') == 'estimada' and a.get('valor') is not None
                  and not (a.get('apresentacao') or {}).get('impedimento')}
    if spec.get('formato_modelo', 'SK') != 'Pool':
        # Regra de entrega do Diego (29/11/2026, caso de referência): a tabela principal do SK é a das confirmadas; a estimada
        # vai ao quadro da sua classificação (estimadas, condicionadas, não pacificadas), com aba de evidência própria.
        spec = dict(spec, linhas=[l for l in spec['linhas'] if not (l.get('componentes') and set(l['componentes']) <= set(estimaveis))])
        estimaveis = {}
    linhas, usados, nomes = [], set(), set()
    classificacao = classificacao_da_carteira(registro)
    frase_judicial = {x['id']: x['judicial_frase'] for x in (registro.get('carteira') or {}).get('itens', []) if x.get('judicial_frase')}
    perspectiva = perspectiva_da_carteira(registro)
    fontes_verificadas = set()
    numeros = {'Oportunidade': 0, 'Risco': 0}
    for layout in spec['linhas']:
        ids = layout['componentes']
        if not ids or len(ids) != len(set(ids)) or set(ids) & usados: raise ValueError('Componente duplicado')
        componentes = []
        for id in ids:
            origem = ativos if id in ativos else estimaveis
            if id not in origem: raise ValueError(f'{id}: pendente, cancelado ou ausente; não pode integrar o total')
            a = dict(origem[id])
            ev = dict(a.get('evidencia') or {})
            ev.update(spec.get('evidencias', {}).get(id, {}))
            automatica = ev.get('origem') == 'base_do_achado'
            if ev.get('tipo') not in ('consulta', 'documental') or (not automatica and ev.get('aba_origem') not in a['fonte']['abas']):
                raise ValueError(f'{id}: origem da evidência ausente ou inválida no layout')
            if pacote:
                fonte = caminho(pacote, a['fonte']['copia'])
                if a['consulta'] not in fontes_verificadas:
                    if hash_base(fonte) != a['fonte']['sha256']:
                        raise ValueError(f'{id}: cópia da consulta diverge da versão salva')
                    fontes_verificadas.add(a['consulta'])
                a['base'] = str(caminho(pacote, a['base']))
            else:
                fonte = caminho(raiz, a['fonte']['arquivo'])
            if ev['tipo'] == 'consulta' and hash_base(caminho(raiz, a['base'])) != a.get('base_sha256'):
                raise ValueError(f'{id}: base recortada diferente do registro')
            if automatica:
                base_achado = caminho(raiz, a['base'])
                ev.update(evidencia_da_base(a, base_achado))
                ev['arquivo'] = str(base_achado)
            else:
                ev['arquivo'] = str(fonte)
            a['evidencia'] = ev
            a['aba'] = ev['aba_destino']
            a['base_aba'] = 'Base ' + id
            a['tabela'] = 'Base_' + id
            # 2.3.14: a memória de cálculo vai junto, em aba própria com as fórmulas; a linha da grade aponta para ela
            pasta = pasta_do_sumario(a)
            a['memoria_pasta'] = _memoria_conferida(id, pasta.get('arquivo'), pasta.get('sha256'), a.get('valor'), pacote or raiz)
            a['memoria_aba'] = ('Mem ' + id)[:31]
            componentes.append(a)
        tipos = {c['tipo'] for c in componentes}
        if len(tipos) != 1: raise ValueError('Não agrupar oportunidade e risco')
        tipo = tipos.pop(); numeros[tipo] += 1
        # Classificação que vai ao cliente: só "Pacificado" ou "Não pacificado", vinda da carteira. Vai em campo próprio
        # (`classificacao`); o `grau` do layout não muda de significado. montar.ps1 escreve a classificação quando ela existe.
        rotulos = {classificacao.get(c['id']) for c in componentes}
        rotulo = None
        if tipo == 'Oportunidade' and None not in rotulos:
            if len(rotulos) > 1:
                raise ValueError(f"{layout.get('item') or layout.get('aba')}: não agrupar pacificado com não pacificado na mesma linha")
            rotulo = rotulos.pop()
        estimada = {c['id'] in estimaveis for c in componentes}
        if len(estimada) != 1:
            raise ValueError(f"{layout.get('item') or layout.get('aba')}: não agrupar confirmada e estimada na mesma linha")
        estimada = estimada.pop()
        if estimada:
            if layout.get('autorizacao_termo') == 'Sim':
                raise ValueError(f"TERMO-ESTIMADA-NAO-AUTORIZAVEL: {layout.get('item') or layout.get('aba')} é estimada e não entra no Termo")
            rotulo = (rotulo or str(layout.get('grau') or '')) + MARCA_ESTIMADA
        nao_pacificada = not estimada and rotulo == NAO_PACIFICADO
        if nao_pacificada:
            rotulo += MARCA_NAO_PACIFICADA
        valor = dinheiro(sum(Decimal(str(c['valor'])) for c in componentes))
        nova = dict(layout, tipo=tipo, numero=numeros[tipo], valor=valor, componentes=componentes, classificacao=rotulo, estimada=estimada,
                    nao_pacificada=nao_pacificada, fora_do_total=estimada or nao_pacificada)
        frases = []
        for c in componentes:        # verificação judicial da tese aparece sozinha na situação da linha
            f = frase_judicial.get(c['id'])
            if f and f not in frases:
                frases.append(f)
        for c in componentes:        # perspectiva de monetização (janela de 6 meses e prazo), também nas estimadas da tabela principal
            f = perspectiva.get(c['id'], {}).get('frase')
            if f and f not in frases:
                frases.append(f)
        if frases:
            nova['situacao'] = (str(layout.get('situacao') or '').rstrip() + ' ' + ' '.join(frases)).strip()
        if estimada:
            # P1-31 (29/11/2026): a linha estimada diz que é estimada também na Situação (a grade do Pool não tem coluna
            # de classificação; a do SK traz a marca na classificação)
            nova['situacao'] = 'Valor estimado, fora do total confirmado. ' + str(nova.get('situacao') or layout.get('situacao') or '')
        nova.update({'autorizacao_termo': 'Não', 'decisao_autorizacao': None} if estimada
                    else autorizacao_do_termo(dict(layout, classificacao=rotulo), tipo))
        locais = ([nova['aba']] + [c['aba'] for c in componentes] + [c['base_aba'] for c in componentes]
                  + [c['memoria_aba'] for c in componentes if c.get('memoria_pasta')])
        if len(componentes) == 1 and nova['aba'] == componentes[0]['aba']: locais.pop(1)
        for nome in locais:
            if not nome or len(nome) > 31 or re.search(r'[\\/*?:\[\]]', nome): raise ValueError(f'Aba inválida: {nome}')
            # Linha simples usa a própria evidência; grupo ganha uma aba de soma.
            if nome in nomes: raise ValueError(f'Aba repetida: {nome}')
            nomes.add(nome)
        if len(componentes) == 1 and nova['aba'] != componentes[0]['aba']:
            raise ValueError('Linha simples deve apontar para a própria evidência')
        usados.update(ids); linhas.append(nova)
    # O Termo espelha as primeiras linhas da tabela do Sumário: as estimadas vão para o fim (ordem estável) e a numeração segue essa ordem.
    linhas.sort(key=lambda l: l['estimada'])
    contagem = {'Oportunidade': 0, 'Risco': 0}
    for l in linhas:
        contagem[l['tipo']] += 1
        l['numero'] = contagem[l['tipo']]
    if usados - set(estimaveis) != set(ativos): raise ValueError(f'Achados aprovados sem linha: {sorted(set(ativos)-usados)}')
    # total confirmado: aprovado e pacificado. Tese não pacificada aprovada tem subtotal próprio (regra de 29/11/2026).
    totais = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t and not l['fora_do_total'])) for t in numeros}
    totais_nao_pacificado = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t and l['nao_pacificada'])) for t in numeros}
    totais_tabela = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t)) for t in numeros}
    for tipo in numeros:
        retirado = sum(Decimal(str(a['valor'])) for a in registro['achados'] if a['id'] in cancelados and a['tipo'] == tipo)
        if dinheiro(Decimal(str(totais[tipo])) + Decimal(str(totais_nao_pacificado[tipo])) + retirado) != registro['totais'][tipo]:
            raise ValueError('Totais de layout diferentes do registro')
    tipos = {l['tipo'] for l in linhas}
    tabelas = spec['sumario']['tabelas']
    if not tipos <= {t['tipo'] for t in tabelas} or len({t['tipo'] for t in tabelas}) != len(tabelas) or len({t['nome'].casefold() for t in tabelas}) != len(tabelas):
        raise ValueError('Sumário exige uma tabela distinta por tipo ativo')
    if spec.get('termo'):
        blocos = [b['tipo'] for b in spec['termo']['blocos']]
        if not tipos <= set(blocos) or len(blocos) != len(set(blocos)):
            raise ValueError('Termo exige um bloco por tipo ativo')
    pendentes = [p for p in pendentes_validacao(registro) if p['id'] not in usados]     # a estimada que foi para a tabela não se repete no quadro
    for p in pendentes:
        if p.get('base_recortada'):
            base = caminho(pacote or raiz, p['base_recortada'])
            ach = next(a for a in registro['achados'] if a['id'] == p['id'])
            if not base.is_file() or hash_base(base) != ach.get('base_sha256'):
                raise ValueError(f"{p['id']}: base pendente ausente ou diferente do registro")
            p['base_recortada'] = str(base)
        p['memoria'] = _memoria_conferida(p['id'], p.get('memoria'), p.get('memoria_sha256'), p.get('valor'), pacote or raiz)
    montagem = {'versao': 1, 'raiz_cliente': str(raiz), 'cancelados': cancelados, 'especificacao': str(Path(especificacao).resolve()),
        'pendentes_validacao': pendentes, 'quadro_pendentes': dict({'titulo': TITULO_PENDENTES}, **spec['sumario'].get('pendentes', {})),
        'modelo': str(caminho(raiz, spec['modelo'])), 'destino': str(caminho(raiz, spec['destino'])),
        'candidato': str(saida / ('candidato' + Path(spec['destino']).suffix)), 'registro': str((pacote or saida) / 'achados.json'),
        'conferencia': str(saida / 'conferencia.json'), 'sumario': spec['sumario'], 'termo': spec.get('termo'),
        'abas_remover': spec.get('abas_remover', []), 'abas_muito_ocultas': spec.get('abas_muito_ocultas', []),
        'linhas': linhas, 'totais': totais, 'totais_nao_pacificado': totais_nao_pacificado, 'totais_tabela': totais_tabela,
        'cobertura': {'estado': estado_cobertura(registro), 'faixa': faixa_cobertura(registro)},
        # 2.3.14 (caso de referência): quadros separados por classificação, cabeçalho do acervo e grade sem zero sem explicação
        'titulos_grupos': TITULOS_GRUPOS,
        'sem_itens': textos_sem_itens(pendentes),
        'cabecalho': __import__('cabecalho_sumario').calcular(Path(raiz), registro) if spec.get('formato_modelo', 'SK') != 'Pool' else {}}
    if Path(montagem['modelo']) == Path(montagem['candidato']) or Path(montagem['destino']) == Path(montagem['candidato']):
        raise ValueError('Candidato deve ser diferente do modelo e do destino')
    if spec.get('confrontos_pf'):
        montagem['confrontos_pf'] = spec['confrontos_pf']
    salvar_json(saida / 'montagem.json', montagem)
    return montagem


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('especificacao'); args = p.parse_args()
    m = montar_spec(args.especificacao)
    print(json.dumps({'totais': m['totais'], 'linhas': len(m['linhas'])}, ensure_ascii=False))
