"""Apresentação WGM sobre bases aceitas. Datas não passam pela conversão regional do Excel."""

from datetime import date, datetime
import json
import re
import unicodedata


DATA = 'dd/mm/yyyy'
COMPETENCIA = 'mm/yyyy'


# Legendas de medidas usadas pelo montador de memórias. As posições do
# confronto são invariantes; o rótulo depende da natureza daquele cálculo.
MEDIDAS = {
    'O11_PROPRIA_BASE': ('PIS/Cofins antes da exclusão', 'PIS/Cofins após a exclusão', 'Diferença sem Selic'),
    'T14_ZFM': ('Débito escriturado', 'Débito após o recorte da ZFM', 'Diferença estimada'),
    'T12_ISS': ('PIS/Cofins com ISS na base', 'PIS/Cofins sem ISS na base', 'Diferença bruta antes da sobreposição'),
    'T17_F150': ('Crédito de estoque apropriado', 'Crédito de estoque elegível', 'Crédito adicional estimado'),
    'T15_EMPREIT_NC': ('Débito no regime não cumulativo', 'Débito no regime cumulativo', 'Diferença antes do estorno'),
    'O16_DEVOL': ('Crédito escriturado na devolução', 'Crédito calculado na devolução', 'Crédito adicional'),
    'O16_FRETE': ('Crédito de frete escriturado', 'Crédito de frete calculado', 'Crédito adicional estimado'),
    'T23_IRRF_APLIC': ('IRRF deduzido na ECF', 'IRRF sobre aplicações', 'IRRF a conciliar'),
    'T21_SN_3T25': ('IRPJ antes da retenção', 'Saldo após a retenção', 'Saldo negativo apurado'),
    'T21_PRESUNCAO': ('Tributo pela presunção original', 'Tributo pela presunção simulada', 'Diferença estimada por tributo'),
    'T21_CSLL_1T24': ('CSLL na apuração declarada', 'CSLL sem a adição questionada', 'Diferença estimada de CSLL'),
    'T23_INSS_RET': ('Retenções deduzidas ou já pedidas', 'Retenções informadas na Reinf', 'Diferença de retenções a conciliar'),
    'T25_DIFAL_OBRA': ('DIFAL pago', 'DIFAL após simular o rateio', 'DIFAL estimado das obras'),
    'T19_ANTEC_RS': ('Crédito de ICMS localizado', 'ICMS antecipado debitado', 'Crédito de ICMS não localizado'),
    'T18_IPI_RESSARC': ('Ressarcimento informado', 'Saldo de IPI após o rateio', 'Saldo de IPI ainda não pedido'),
    'T18_IPI_ATAC': ('IPI registrado na entrada', 'Crédito de IPI calculado', 'Crédito adicional de IPI'),
    'T22_PAG_DUPLICADO': ('Pago mais compensado', 'Débito declarado', 'Duplicidade estimada de quitação'),
    'R15_RATEIO_CUM': ('Crédito de PIS/Cofins antes do rateio', 'Crédito ligado à receita não cumulativa', 'Crédito a revisar pelo rateio'),
    'T22_PISCOF_CODIGO': ('Débito declarado na DCTFWeb', 'Débito escriturado na EFD', 'Efeito monetário da troca de código'),
    'R24_RECEITA_SEM_DEBITO': ('Base tributável por lançamento', 'Alíquota por lançamento', 'Exposição estimada por lançamento'),
    'T20_SALDO_PC': ('Saldo de crédito declarado', 'Saldo de crédito reconstruído', 'Excesso de saldo escritural'),
    'T22_PISCOF_ABERTO': ('Pago mais compensado', 'Tributo a recolher na escrituração', 'Diferença de quitação a confirmar'),
    'R10_BC_EXCESSO': ('Crédito pela base escriturada', 'Crédito pela base recalculada', 'Excesso estimado de crédito'),
    'R16_F100_FRETE': ('Crédito antes do rateio', 'Crédito após o rateio', 'Parcela a revisar pelo rateio'),
    'T21_RISCO_ECF_DCTF': ('Valor declarado ou pago localizado', 'Tributo apurado na ECF', 'Diferença de quitação a confirmar'),
    'T19_DUP_0327': ('Crédito de ICMS aproveitado', 'ICMS antecipado debitado', 'Excesso de crédito aproveitado'),
    'R18_ESTORNO_OBRA': ('Ressarcimento de IPI informado', 'Ressarcimento após simular o rateio', 'Parcela potencialmente sujeita a glosa'),
}

CENARIOS = {
    'R16_COMB': ('Crédito escriturado de combustível', 'A conferência depende da destinação dos abastecimentos. O crédito registrado não quantifica a glosa.'),
    'T17_MAQ_PROD': ('Crédito estimado de máquinas', 'Confrontar o uso do bem na produção e os créditos registrados na escrituração.'),
    'T21_RISCO_ADICOES': ('Impacto estimado das adições', 'Conferir o efeito dos ajustes da base de cálculo sobre o tributo do período.'),
    'T21_JCP': ('Economia anual estimada', 'Cenário anual. A base, as taxas e o cálculo estão na memória e na fórmula da base.'),
    'R15_EMPREIT_CUM': ('Débito no cenário cumulativo', 'Simulação das contribuições pelo regime cumulativo. O valor do cenário não comprova desembolso adicional.'),
    'R15_AJUSTES_SEM_DESC': ('Redução de PIS/Cofins a verificar', 'A base discrimina reduções de base e reduções diretas da contribuição.'),
    'R16_F100_ICMS': ('Crédito escriturado sob revisão', 'O valor mede o crédito registrado. A evidência ainda não quantifica uma glosa.'),
    'T21_RISCO_ECF_2021': ('Tributo apurado na ECF a conciliar', 'IRPJ e CSLL apurados por trimestre. Confirmar as declarações e a quitação nos períodos indicados.'),
    'R28_IOF_MUTUO_SOCIO': ('IOF estimado na hipótese de mútuo', 'A hipótese pressupõe que os repasses aos sócios sejam empréstimos. A base discrimina lançamento, valor e dias.'),
}

# Cabeçalhos recorrentes das consultas e memórias. A letra da origem fica
# no título para permitir localizar a coluna da consulta sem uma segunda base.
NOMES = {
    'cfop': 'CFOP da operação', 'cst': 'CST da operação', 'icms': 'ICMS do item', 'ipi': 'IPI do item',
    'vlr indebito': 'Valor do possível indébito', 'vlr falta': 'Diferença de quitação',
    'vlr nunca informado': 'Retenção sem pedido localizado', 'vlr a verificar': 'Retenção a conciliar',
    'vlr divergencia': 'Volume com código divergente', 'vlr irrf nao deduzido': 'IRRF ainda não deduzido',
    'icms_antes_0523': 'ICMS anterior a maio de 2023', 'exclusao_alem_icms': 'Exclusão além do ICMS',
    'ipi_fora_da_base': 'IPI fora da base', 'base_credito': 'Base do crédito',
    'base_tributavel': 'Base tributável', 'debito_cumulativo': 'Débito no regime cumulativo',
    'codigo_chave': 'Código da receita para conciliação', 'lancamento': 'Número do lançamento',
    'conta': 'Conta contábil', 'arquivo': 'Arquivo de origem', 'linha': 'Linha do arquivo de origem',
    'periodo': 'Competência', 'competencia': 'Competência', 'pa': 'Competência de apuração',
    'dt_ini': 'Competência da escrituração', 'dt_doc': 'Data do documento',
    'dt_a_p': 'Data da aquisição ou da prestação do serviço', 'data': 'Data do lançamento',
    'data documento': 'Data do documento', 'data execucao servico': 'Data de execução do serviço',
    'data lancamento': 'Data do lançamento', 'data lancamento extemporaneo': 'Data do lançamento extemporâneo',
    'mes apropriacao credito': 'Competências de apropriação do crédito',
    'primeira transmissao': 'Data da primeira transmissão',
    'data limite per': 'Data-limite do pedido de ressarcimento',
    'prazo_lancamento': 'Competência-limite de lançamento',
    'cnpj': 'CNPJ do estabelecimento', 'cnpj participante': 'CNPJ da contraparte',
    'id_sup': 'Identificador do estabelecimento na consulta',
    'id_import': 'Identificador da importação', 'ind_oper': 'Indicador de entrada ou saída',
    'ind_emit': 'Indicador de emissão própria ou de terceiro', 'cod_part': 'Código da contraparte',
    'cnpj_part': 'CNPJ da contraparte', 'cpf_part': 'CPF da contraparte', 'nome_part': 'Nome da contraparte',
    'cod_mod': 'Código do modelo do documento', 'cod_sit': 'Código da situação do documento',
    'ser': 'Série do documento', 'sub': 'Subsérie do documento', 'num_doc': 'Número do documento',
    'chv_cte': 'Chave do CT-e', 'tp_ct_e': 'Tipo do CT-e', 'chv_cte_ref': 'Chave do CT-e referenciado',
    'vl_doc': 'Valor do documento', 'vl_desc': 'Desconto no documento', 'ind_frt': 'Indicador do frete',
    'vl_serv': 'Valor do serviço', 'vl_bc_icms': 'Base de cálculo do ICMS', 'vl_icms': 'Valor do ICMS',
    'vl_nt': 'Valor não tributado', 'cod_inf': 'Código de informação complementar',
    'cod_cta': 'Código da conta contábil', 'nome_cta': 'Nome da conta contábil',
    'ind_nat_frt': 'Indicador da natureza do frete', 'vl_item': 'Valor do item',
    'cst_pis_cofins': 'CST de PIS/Cofins', 'nat_bc_cred': 'Natureza da base do crédito',
    'vl_bc_pis_cofins': 'Base de cálculo de PIS/Cofins', 'vl_pis': 'Valor de PIS',
    'vl_cofins': 'Valor de Cofins', 'aliq_pis': 'Alíquota de PIS', 'aliq_cofins': 'Alíquota de Cofins',
    'meses': 'Competências abrangidas', 'valor_ajuste': 'Valor do ajuste informado',
    'efeito_tributo': 'Efeito tributário registrado', 'conta_no_valor': 'Parcela que compõe o valor do cenário',
    'efeito_calc': 'Efeito tributário recalculado',
    'receita_nc': 'Receita não cumulativa', 'credito_vinc_calc': 'Crédito cumulativo calculado',
    'credito_vinculado_cumulativa': 'Crédito vinculado à receita cumulativa',
    'proporcao_cumulativa': 'Proporção da receita cumulativa',
    'fator_obra': 'Fator do rateio para obras', 'fator_obra_remessa': 'Fator de obras nas remessas',
    'participacao obra': 'Participação dos materiais de obras',
    'per transmitido e530 103': 'Ressarcimento informado no E530, código 103',
    'pago_darf': 'Valor pago em DARF', 'compensado_dcomp': 'Valor compensado em DCOMP',
    'credito_da_dcomp': 'Crédito usado na DCOMP', 'codigo_sped': 'Código na escrituração EFD',
    'codigo_dctfweb': 'Código declarado na DCTFWeb', 'debito_sped_cumulativo': 'Débito cumulativo escriturado',
    'declarado_dctfweb_nao_cumulativo': 'Débito não cumulativo declarado',
    'a_recolher': 'Tributo a recolher na escrituração', 'debito': 'Débito tributário',
    'declarado': 'Valor declarado', 'pago': 'Valor pago', 'compensado': 'Valor compensado',
    'descto': 'Desconto do item', 'bc': 'Base de cálculo escriturada', 'esperada': 'Base de cálculo esperada',
    'excesso': 'Diferença de base de cálculo', 'razao_item': 'Proporção do item',
    'selic acumulada': 'Taxa Selic acumulada',
    'linha_xlsx': 'Linha na planilha de origem', 'dc': 'Indicador de débito ou crédito',
    'd/c': 'Indicador de débito ou crédito', 'd/c moeda funcional': 'Débito ou crédito em moeda funcional',
    'base': 'Base de cálculo da memória', 'valor': 'Valor apurado na memória',
    'excesso_bruto': 'Diferença bruta da simulação', 'estorno_vinculado': 'Estorno vinculado',
    'liquido': 'Diferença após o estorno', 'liquido_pis': 'Diferença líquida de PIS',
    'liquido_cofins': 'Diferença líquida de Cofins',
}


# Os nomes curtos são rótulos de navegação. O título completo fica em A1.
ABAS = {
    'O11_PROPRIA_BASE': 'Contribuições na base', 'T14_ZFM': 'Zona Franca de Manaus',
    'T12_ISS': 'ISS na base de PIS e Cofins', 'T17_F150': 'Estoque de abertura',
    'T15_EMPREIT_NC': 'Empreitada e estornos', 'O16_DEVOL': 'Crédito de devolução',
    'O16_FRETE': 'Crédito de fretes', 'T21_JCP': 'Juros sobre capital próprio',
    'T23_IRRF_APLIC': 'IR sobre aplicações', 'T21_SN_3T25': 'Saldo negativo de IRPJ',
    'T21_PRESUNCAO': 'Presunção na empreitada', 'T21_CSLL_1T24': 'Adição na base da CSLL',
    'T23_INSS_RET': 'Retenções de INSS', 'T25_DIFAL_OBRA': 'DIFAL nas obras',
    'T19_ANTEC_RS': 'ICMS antecipado', 'T18_IPI_RESSARC': 'Saldo credor de IPI',
    'T18_IPI_ATAC': 'IPI nas compras', 'T22_PAG_DUPLICADO': 'Possível quitação em dobro',
    'R15_RATEIO_CUM': 'Rateio de créditos', 'T22_PISCOF_CODIGO': 'Códigos e compensações',
    'R15_EMPREIT_CUM': 'Simulação de empreitada', 'R24_RECEITA_SEM_DEBITO': 'Receitas sem débito',
    'R15_AJUSTES_SEM_DESC': 'Ajustes sem descrição', 'T20_SALDO_PC': 'Saldo de PIS e Cofins',
    'T22_PISCOF_ABERTO': 'Conciliação de quitações', 'R10_BC_EXCESSO': 'ICMS na base de créditos',
    'R16_F100_ICMS': 'Exclusão do ICMS a conferir', 'R16_F100_FRETE': 'Rateio dos fretes',
    'T21_RISCO_ECF_2021': 'Apuração trimestral da ECF', 'T21_RISCO_ECF_DCTF': 'ECF e quitação',
    'T19_DUP_0327': 'Créditos repetidos de ICMS', 'R18_ESTORNO_OBRA': 'IPI de materiais em obras',
    'R28_IOF_MUTUO_SOCIO': 'IOF a verificar',
}


def chave(titulo):
    return ''.join(c for c in unicodedata.normalize('NFD', str(titulo).casefold().strip())
                   if not unicodedata.combining(c))


def nome_coluna(titulo):
    padrao = chave(titulo)
    if padrao in NOMES:
        return NOMES[padrao]
    rotulo = re.sub(r'\bVlr\b', 'Valor', str(titulo), flags=re.IGNORECASE)
    rotulo = re.sub(r'\bQtde\b', 'Quantidade', rotulo, flags=re.IGNORECASE)
    rotulo = re.sub(r'(?<!\w)(?:Aliquota|Analise|Situacao|Codigo|Memoria)(?!\w)',
                    lambda m: {'aliquota': 'Alíquota', 'analise': 'Análise', 'situacao': 'Situação',
                               'codigo': 'Código', 'memoria': 'Memória'}[m[0].lower()], rotulo,
                    flags=re.IGNORECASE)
    rotulo = rotulo.replace('_', ' ')
    return rotulo[:1].upper() + rotulo[1:]


def formato_temporal(titulo):
    h = chave(titulo)
    if h in ('periodo', 'competencia', 'pa', 'dt_ini', 'mes apropriacao credito', 'prazo_lancamento', 'meses'):
        return COMPETENCIA
    if h in ('dt_doc', 'dt_a_p', 'primeira transmissao') or h == 'data' or h.startswith('data '):
        return DATA
    return None


def data_fonte(valor, formato):
    """Interpreta apenas datas de colunas tipadas. A ordem com barras é brasileira."""
    if isinstance(valor, datetime):
        dia = valor.date()
    elif isinstance(valor, date):
        dia = valor
    else:
        texto = str(valor).strip()
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:[T ].*)?', texto):
            dia = date.fromisoformat(texto[:10])
        elif re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}(?: .*)?', texto):
            d, m, a = map(int, texto.split()[0].split('/'))
            dia = date(a, m, d)
        elif formato == COMPETENCIA and re.fullmatch(r'(?:19|20)\d{4}(?:\.0)?', texto):
            dia = date(int(texto[:4]), int(texto[4:6]), 1)
        elif formato == COMPETENCIA and re.fullmatch(r'\d{4}-\d{2}', texto):
            dia = date.fromisoformat(texto + '-01')
        elif formato == COMPETENCIA and re.fullmatch(r'\d{1,2}/\d{4}', texto):
            m, a = map(int, texto.split('/'))
            dia = date(a, m, 1)
        elif formato == DATA and re.fullmatch(r'\d{7,8}(?:\.0)?', texto):
            digitos = texto.split('.')[0].zfill(8)
            dia = date(int(digitos[4:]), int(digitos[2:4]), int(digitos[:2]))
        else:
            return None
    return dia.replace(day=1) if formato == COMPETENCIA else dia


def varias_competencias(valor):
    if not isinstance(valor, str):
        return None
    separador = ' a ' if ' a ' in valor else ';' if ';' in valor else None
    if not separador:
        return None
    meses = [data_fonte(v, COMPETENCIA) for v in valor.split(separador)]
    if not all(meses) or separador == ' a ' and (len(meses) != 2 or meses[0] > meses[1]):
        raise ValueError('Intervalo de competências inválido na fonte: ' + valor)
    return (' · ' if separador == ';' else separador).join(m.strftime('%m/%Y') for m in meses)


def componente(titulo, quadro):
    tributo, sep, medida = titulo.partition(' · ')
    if sep and tributo in ('PIS', 'Cofins') and medida in ('Original', 'Revisto', 'Diferença'):
        nome = quadro[('Original', 'Revisto', 'Diferença').index(medida)]
        return tributo + ' · ' + nome.replace('PIS/Cofins ', '')
    return nome_coluna(titulo)


def _formato_taxa(titulo, cab):
    h = chave(titulo)
    if h in ('percentual rateio', 'fator_obra', 'fator_obra_remessa', 'participacao obra',
             'proporcao_cumulativa', 'fracao cumulativa', 'aliquota', 'razao_item'):
        return '0,00##%'
    if (h in ('selic acumulada', 'aliq_pis', 'aliq_cofins', 'aliquota ipi - tipi', 'aliquota ipi') or
            h in ('aliquota pis', 'aliquota cofins') and 'Percentual Rateio' in cab):
        # As consultas EFD trazem estas alíquotas em pontos percentuais.
        return '0,00##"%"'
    return None


def _rotulos_quadro(id_, antigos, medida=None):
    if antigos[1] == 'Parcela da memória':
        nome = CENARIOS.get(id_, (medida or 'Valor calculado na memória', ''))[0]
        return ('Valor calculado por parcela', 'Nota da parcela', nome,
                ('Linhas da fonte', 'Natureza do valor', nome))
    labels = MEDIDAS.get(id_)
    if not labels and antigos[1] == 'Base tributável':
        labels = ('Base tributável', 'Alíquota por documento', 'Exposição estimada')
    if not labels:
        labels = ('Apuração de origem', 'Apuração após o ajuste', 'Diferença da apuração')
    return (*labels, labels)


def _grupos(antigos, cab, normalizadas):
    if all(chave(v) in ('pis', 'cofins', 'irpj', 'csll', 'icms', 'ipi', 'inss', 'iof') for v in antigos):
        return 'Tributo', antigos, '@'
    colunas = [i for i, h in enumerate(cab) if formato_temporal(h) == COMPETENCIA]
    principal = next((i for i in colunas if chave(cab[i]) in ('periodo', 'competencia', 'pa', 'dt_ini')), None)
    datas = normalizadas.get(principal)
    periodos, sufixos = [], []
    for n, antigo in enumerate(antigos):
        texto, separador, sufixo = str(antigo).partition(' · ')
        # Confrontos multifonte já identificam competência e tributo pela ECF.
        # Nos demais, a competência vem da linha assinada da própria consulta.
        mes = data_fonte(texto, COMPETENCIA) if separador else None
        if datas and (not separador or not mes):
            mes = datas[n]
        if mes is None:
            mes = data_fonte(texto, COMPETENCIA)
        periodos.append(mes)
        sufixos.append(sufixo)
    if all(periodos) and not any(sufixos):
        return 'Competência', periodos, COMPETENCIA
    if all(periodos) and any(sufixos):
        retorno = [p.strftime('%m/%Y') + (' · ' + s if s else '') for p, s in zip(periodos, sufixos, strict=True)]
        return 'Competência e tributo', retorno, '@'
    return ('Trimestre' if 'Trimestre' in cab else 'Referência da parcela'), antigos, '@'


def _formato_excel(livro, formato):
    if formato not in (DATA, COMPETENCIA):
        return formato
    ano, mes, dia = (str(x) for x in livro.Application.International[18:21])
    return formato.replace('yyyy', ano*4).replace('mm', mes*2).replace('dd', dia*2)


MOEDA = '"R$" #.##0,00'


def formato_fonte(h, cab):
    """A unidade decorre da medida e do esquema de origem, nunca da magnitude."""
    fmt = formato_temporal(h) or _formato_taxa(h, cab)
    if fmt:
        return fmt
    nome = chave(nome_coluna(h))
    if nome.startswith('quantidade') or nome == 'dias ponderados':
        return '0,00##'
    if nome.startswith(('cnpj', 'cpf', 'chave', 'codigo', 'cnae', 'cfop', 'cst', 'ncm', 'numero ',
                        'identificador', 'conta contabil', 'serie', 'subserie', 'arquivo de origem', 'situacao')):
        return '@'
    if nome.startswith(('valor ', 'saldo ', 'credito ', 'creditos ', 'debito ', 'debitos ',
                        'base ', 'estorno ', 'ressarc', 'retido ', 'retencao ', 'ir retido', 'ir deduzido',
                        'irrf ', 'pago ', 'descontado ', 'deduzido ', 'diferenca ', 'receita ', 'efeito ',
                        'estoque ', 'risco estimado', 'sobra ', 'divergencia ', 'variacao ', 'entradas 2556',
                        'desconto ', 'icms ', 'ipi ', 'exclusao ', 'tributo a recolher', 'volume com codigo',
                        'pis creditos', 'pis saldo', 'pis descontado', 'cofins creditos', 'cofins saldo', 'cofins descontado')):
        return MOEDA
    if h == 'item' and 'bc' in cab and 'descto' in cab:
        return MOEDA
    return None


def titulo_fonte(h, cab):
    if h == 'item' and 'bc' in cab and 'descto' in cab:
        return 'Valor da operação por item'
    if h == 'Aliquota' and 'Valor_ajuste' in cab:
        return 'Fator aplicado ao ajuste (100% se direto)'
    if chave(h) == 'valor' and 'dias_ponderados' in cab:
        return 'Valor transferido'
    if chave(h) == 'situacao':
        return 'Situação do documento fiscal' if any(chave(v).startswith(('cst', 'cfop', 'data doc', 'dt_doc')) for v in cab) else 'Situação da conciliação'
    if chave(h) == 'item' and 'Tributo' in cab:
        return 'Referência da memória'
    if chave(h) == 'codigo' and 'Tributo' in cab:
        return 'Código de receita'
    return nome_coluna(h)


def preparar(livro, doc, lista, pacote, ler_origem, exigir):
    """Adapta o livro comercial em staging. Preserva a evidência assinada."""
    from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, to_excel

    epoca = CALENDAR_MAC_1904 if livro.Date1904 else CALENDAR_WINDOWS_1900
    fontes = doc['escopo_wgm']['fontes']
    registro = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))
    origens = {a['id']: a for a in registro['achados']}
    controles = {}
    for ponto in lista:
        nome = ponto['aba']
        planilha = livro.Worksheets(nome)
        destinos = [h.SubAddress.rsplit('!', 1) for h in planilha.Hyperlinks
                    if h.Range.Row == 3 and h.Range.Column == 4 and not h.Address and '!' in h.SubAddress]
        exigir(len(destinos) == 1, nome + ' vínculo da base analítica ausente')
        destino, endereco = destinos[0]
        exigir(destino.strip("'").replace("''", "'") == nome and
               re.fullmatch(r'\$?A\$?[1-9]\d*', endereco), nome + ' destino da base divergente')
        linha_cab = planilha.Range(endereco).Row
        ultima_coluna = planilha.Cells(linha_cab, 1).End(-4161).Column
        ultima_linha = planilha.Cells(planilha.Rows.Count, 5).End(-4162).Row
        exigir(planilha.Cells(linha_cab, 5).Value2 == 'Linha da base' and
               ultima_linha > linha_cab and ultima_coluna > 5, nome + ' intervalo da base inválido')
        base = planilha.Range(planilha.Cells(linha_cab, 1), planilha.Cells(ultima_linha, ultima_coluna))
        matriz = base.Value2
        cabecalhos = matriz[0]
        ident = ponto['id']
        cab, linhas = ler_origem(pacote, fontes[ident])
        offset = len(cabecalhos) - len(cab)
        exigir(offset >= 5 and all(str(cabecalhos[offset+i]).split(' · ', 1)[-1] == str(h)
                                   for i, h in enumerate(cab)), nome + ' cabeçalhos sem vínculo com a origem')
        registros = []
        for row in matriz[1:]:
            n = row[4]
            exigir(isinstance(n, (int, float)) and int(n) == n and 2 <= n <= len(linhas)+1,
                   nome + ' linha da consulta inválida')
            registros.append(linhas[int(n)-2])
        ini = base.Row + 1
        fim = ini + len(registros) - 1
        formatos, normalizadas = {}, {}

        def preencher(col, valores, fmt):
            faixa = planilha.Range(planilha.Cells(ini, col), planilha.Cells(fim, col))
            faixa.NumberFormatLocal = _formato_excel(livro, fmt)
            faixa.Value2 = tuple((to_excel(v, epoch=epoca) if isinstance(v, date) else v,) for v in valores)
            if fmt in (DATA, COMPETENCIA, '@'):
                formatos[col] = (fmt, tuple(valores))

        for i, h in enumerate(cab):
            col = offset + i + 1
            fmt = formato_temporal(h)
            if h == 'Trimestre' and all(i < len(r) and re.fullmatch(r'\d{4}-(?:03|06|09|12)', str(r[i])) for r in registros):
                fmt = COMPETENCIA
            if fmt:
                valores = [r[i] if i < len(r) else None for r in registros]
                multiplas = {}
                if fmt == COMPETENCIA:
                    for n, valor in enumerate(valores):
                        if intervalo := varias_competencias(valor):
                            multiplas[n] = intervalo
                convertidas = [data_fonte(v, fmt) for v in valores]
                normalizadas[i] = convertidas
                exigir(all(d is not None or v is None or str(v).strip() in ('', '—', '-', 'N/A')
                           or fmt == COMPETENCIA and re.fullmatch(r'\d{4}|\d{4}Q[1-4]|[1-4]T\d{2,4}', str(v))
                           or n in multiplas
                           for n, (d, v) in enumerate(zip(convertidas, valores, strict=True))),
                       nome + ' data ilegível na coluna ' + str(h))
                preencher(col, [d or multiplas.get(n, v) for n, (d, v) in
                                enumerate(zip(convertidas, valores, strict=True))], fmt)
            elif unidade := formato_fonte(h, cab):
                if unidade == '@':
                    ids = [str(r[i]) if i < len(r) and r[i] is not None else None for r in registros]
                    preencher(col, ids, '@')
                else:
                    planilha.Range(planilha.Cells(ini, col), planilha.Cells(fim, col)).NumberFormat = unidade

        havia = planilha.PivotTables().Count
        agregacoes = []
        if havia:
            exigir(havia == 1, nome + ' múltiplas dinâmicas no confronto')
            pt = planilha.PivotTables(1)
            pos = pt.TableRange2.Cells(1, 1).Address
            for campo in pt.DataFields:
                agregacoes.append((cabecalhos.index(campo.SourceName), campo.Function,
                                   pt.GetPivotData(campo.Caption).Value2))
            pt.TableRange2.Clear()

        agrupamento, grupos, tipo = _grupos([r[0] for r in matriz[1:]], cab, normalizadas)
        preencher(1, grupos, tipo)
        for j, campo in enumerate(cabecalhos[5:offset], 6):
            if campo == 'Período e tributo' and agrupamento == 'Competência e tributo':
                exigir(all(re.fullmatch(r'\d{4}-\d\d · .+', str(r[j-1])) and
                           r[j-1][5:7] + '/' + r[j-1][:4] + r[j-1][7:] == g
                           for r, g in zip(matriz[1:], grupos, strict=True)), nome + ' chave do confronto divergente')
                preencher(j, grupos, '@')
        origem = origens[ident]
        exigir(origem['base_sha256'] == fontes[ident]['base_sha256'], nome + ' base da origem divergente')
        referencia = str(origem['consulta'])
        referencia = ('Papel de trabalho ' + referencia[3:].replace('_', ' ') if referencia.startswith('AP_')
                      else 'Consulta ' + referencia)
        meses = sorted({v for v in grupos if isinstance(v, date)})
        if agrupamento == 'Competência e tributo':
            meses = sorted({data_fonte(v.split(' · ')[0], COMPETENCIA) for v in grupos})
        if not meses:
            meses = sorted({v for j, valores in normalizadas.items()
                            if chave(cab[j]) in ('competencia', 'periodo', 'pa') for v in valores if v})
        periodo = ''
        if meses:
            periodo = meses[0].strftime('%m/%Y')
            if len(meses) > 1:
                periodo += f' a {meses[-1]:%m/%Y} ({len(meses)} competências na base)'
        fonte = ' · '.join(x for x in (referencia, origem['origem'], periodo) if x)
        nota = planilha.Range('A12')
        if str(nota.Value2 or '').startswith('Fonte: ') and not nota.HasFormula:
            nota.Value2 = fonte + '   |   ' + nota.Value2
        b, c, d, quadro = _rotulos_quadro(ident, cabecalhos, planilha.Range('C5').Value2)
        extras = [componente(h, quadro) for h in cabecalhos[5:offset]]
        cols = [f'{h.split(" · ", 1)[0]} · {titulo_fonte(s, cab)}' for h, s in zip(cabecalhos[offset:], cab, strict=True)]
        if 'Trimestre' in cab and cab.index('Trimestre') in normalizadas:
            idx = cab.index('Trimestre')
            cols[idx] = cols[idx].split(' · ')[0] + ' · Mês de fechamento do trimestre'
        if agrupamento == 'Tributo' and 'Tributo' in cab:
            agrupamento = 'Tributo do confronto'
            cols[cab.index('Tributo')] = 'A · Tributo da linha de origem'
        titulos = (agrupamento, b, c, d, 'Linha da base', *extras, *cols)
        exigir(len(set(titulos)) == len(titulos), nome + ' cabeçalhos duplicados')
        base.Rows(1).Value2 = (titulos,)
        base.Rows(1).WrapText = True
        base.Rows(1).RowHeight = 75
        base.WrapText = True
        if not planilha.AutoFilterMode:
            base.AutoFilter()
        base.Rows(1).RowHeight = 75
        for j, titulo in enumerate(titulos, 1):
            if j > 5 and any(t in chave(titulo) for t in ('chave', 'arquivo', 'historico', 'descricao', 'memoria', 'fonte')):
                base.Columns(j).ColumnWidth = 45
        planilha.Range(f'A{ini}:A{fim}').EntireRow.AutoFit()
        for i, titulo in enumerate(cabecalhos[5:offset], 6):
            if titulo in ('Alíquota', 'Fração cumulativa'):
                continue
            if titulo.startswith(('PIS ·', 'Cofins ·', 'Base ', 'Pago em', 'Estorno ', 'Variação ', 'Débito ')):
                planilha.Range(planilha.Cells(ini, i), planilha.Cells(fim, i)).NumberFormat = MOEDA
        planilha.Range('A5:H5').EntireRow.RowHeight = 48
        planilha.Range('A5:C5').Value2 = (quadro,)
        planilha.Range('A5:H5').WrapText = True
        planilha.Rows(5).RowHeight = 48
        # A legenda ocupa a linha reservada acima dos textos técnicos.
        planilha.Range('A8:H8').Merge()
        fato = (doc.get('situacoes_sumario') or {}).get(ident)
        planilha.Range('A8').Value2 = ('Em resumo · ' + fato if fato else
                                       'Como conferir · Abra a base analítica para consultar as fórmulas e a origem dos valores.')
        planilha.Range('A8').WrapText = True
        planilha.Rows(8).RowHeight = 34
        resumo = str(planilha.Range('A4').Value2 or '')
        if ' → ' in resumo and ident in MEDIDAS:
            resumo = 'Comparação entre ' + b + ' e ' + c + '.'
        resumo = re.sub(r'(\d+)\.(\d+)%', r'\1,\2%', resumo)
        resumo = re.sub(r'\b(20\d\d)-(0[1-9]|1[0-2])\b(?!-)', r'\2/\1', resumo)
        resumo = resumo.replace('Vlr ', 'Valor ').replace('Participacao Obra', 'participação das obras').replace('Fator_obra', 'fração destinada a obras')
        if not planilha.Range('A4').HasFormula:
            planilha.Range('A4').Value2 = resumo
        if ident in CENARIOS and c == 'Nota da parcela':
            planilha.Range('B6').NumberFormat = '@'
            planilha.Range(f'C{ini}:C{fim}').NumberFormat = '@'
        if ident == 'R10_BC_EXCESSO':
            planilha.Range('A4').Value2 = 'A base revista tem piso zero. A variação compara o crédito recalculado com o da memória anterior.'
        if ident in CENARIOS:
            planilha.Range('A4').Value2 = CENARIOS[ident][1]
        if ident == 'R24_RECEITA_SEM_DEBITO':
            planilha.Range('B5').Value2 = 'Alíquota variável por lançamento'
        for i, h in enumerate(cabecalhos[5:offset], 6):
            if h in ('Alíquota', 'Fração cumulativa'):
                planilha.Range(planilha.Cells(ini, i), planilha.Cells(fim, i)).NumberFormat = '0,00##%'

        if havia:
            cache = livro.PivotCaches().Create(1, "'" + nome.replace("'", "''") + "'!" + base.Address)
            cache.MissingItemsLimit = 0
            pt = cache.CreatePivotTable(planilha.Range(pos))
            pt.EnableDrilldown = True
            campo = pt.PivotFields(agrupamento)
            campo.Orientation = 1
            pt.CompactLayoutRowHeader = agrupamento
            if tipo == COMPETENCIA:
                campo.NumberFormat = _formato_excel(livro, COMPETENCIA)
            for indice, operacao, valor in agregacoes:
                legenda = 'Total · ' + titulos[indice]
                novo = pt.AddDataField(pt.PivotFields(titulos[indice]), legenda, operacao)
                novo.NumberFormat = MOEDA
                atual = pt.GetPivotData(legenda).Value2
                exigir(isinstance(atual, (float, int)) and abs(atual-valor) < 0.000001,
                       nome + ' total da dinâmica mudou em ' + legenda)
            pt.TableRange2.Rows(1).WrapText = True
            pt.TableRange2.Rows(1).RowHeight = 65
            pt.DataBodyRange.NumberFormat = MOEDA
        for linha in (4, 7, 11, 12):
            texto = str(planilha.Cells(linha, 1).Value2 or '')
            if texto:
                planilha.Rows(linha).RowHeight = max(planilha.Rows(linha).RowHeight, min(405, 19*(2+len(texto)//110)))
        controles[ident] = (ini, fim, titulos, formatos)
    return controles


def conferir(livro, lista, controles, exigir):
    """Confere tipo, valor e amostras de exibição no Excel reaberto."""
    from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, to_excel

    epoca = CALENDAR_MAC_1904 if livro.Date1904 else CALENDAR_WINDOWS_1900
    datas = abas = 0
    for ponto in lista:
        id_ = ponto['id']
        exigir(id_ in controles, 'evidência sem conferência de apresentação ' + id_)
        abas += 1
        ini, fim, rotulos, formatos = controles[id_]
        planilha = livro.Worksheets(ponto['destino'])
        exigir(planilha.Range(planilha.Cells(ini-1, 1), planilha.Cells(ini-1, len(rotulos))).Value2[0] == rotulos,
               planilha.Name + ' cabeçalhos alterados após salvar')
        for col, (fmt, esperados) in formatos.items():
            faixa = planilha.Range(planilha.Cells(ini, col), planilha.Cells(fim, col))
            reais = faixa.Value2
            if len(esperados) == 1:
                reais = ((reais,),)
            exigir(faixa.NumberFormatLocal == _formato_excel(livro, fmt), planilha.Name + ' formato de data divergente')
            primeira = True
            for n, (esperado, (real,)) in enumerate(zip(esperados, reais, strict=True)):
                if fmt == '@':
                    exigir(real == esperado or (not real and not esperado), planilha.Name + ' identificador alterado')
                elif isinstance(esperado, date):
                    exigir(real == to_excel(esperado, epoch=epoca), planilha.Name + ' data alterada após salvar')
                    datas += 1
                    if primeira:
                        visual = planilha.Cells(ini+n, col).Text
                        exigir(visual == esperado.strftime('%d/%m/%Y' if fmt == DATA else '%m/%Y'),
                               planilha.Name + ' data exibida incorretamente: ' + visual)
                        primeira = False
                elif isinstance(esperado, str) and (' · ' in esperado or ' a ' in esperado):
                    exigir(esperado == real, planilha.Name + ' período agregado alterado')
    return dict(abas=abas, datas_excel=datas,
                cabecalhos=sum(len(controles[p['id']][2]) for p in lista))
