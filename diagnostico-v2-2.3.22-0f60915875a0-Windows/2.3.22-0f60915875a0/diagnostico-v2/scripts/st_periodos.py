"""Confere a taxa modal da simulação pelo mês da 011 e pela UF de cada estabelecimento informado.

A alíquota modal sem FECP por UF e vigência vem de `references/aliquotas_modais_uf.json`. UF sem linha na tabela usa a
alíquota que o analista informou na especificação (`parametros_uf['011_ST']`, com fonte). Sem uma nem outra, a
competência fica sem taxa e a pendência diz qual UF falta parametrizar.
"""
import datetime
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import openpyxl
from revisao_ncm import aba

TABELA = Path(__file__).resolve().parent.parent / 'references' / 'aliquotas_modais_uf.json'
# Fonte da versão anterior (RJ); mantida para quem importa a constante.
FONTE = 'https://portal.fazenda.rj.gov.br/icms/wp-content/uploads/sites/42/2023/10/Tributacao-RJ-consumidor-final.pdf'
ABA = 'Exclusão do ICMS ST'
# Texto que o BAT grava na aba quando a 011 não tem venda no recorte da dinâmica.
SENTINELA_SEM_LANCAMENTOS = 'sem lançamentos neste recorte'


def sem_uf(uf):
    return f'UF {uf} sem alíquota parametrizada: informar alíquota e fonte em parametros_uf'


def carregar_tabela(parametros=None, caminho=None):
    """Linhas da tabela de referência e, depois, as informadas pelo analista (só para UF/período que a tabela não cobre)."""
    dados = json.loads(Path(caminho or TABELA).read_text(encoding='utf-8'))
    linhas = [dict(x, origem='tabela') for x in dados['aliquotas']]
    for x in parametros or []:
        faltam = [k for k in ('uf', 'inicio', 'aliquota', 'fonte') if not x.get(k)]
        if faltam:
            raise ValueError(f"parametros_uf.011_ST: linha sem {', '.join(faltam)}: {x}")
        linhas.append(dict(x, uf=str(x['uf']).upper(), aliquota=str(x['aliquota']), origem='analista'))
    for x in linhas:
        for k in ('inicio', 'fim', 'valido_ate'):
            if x.get(k) is not None and (len(str(x[k])) != 6 or not str(x[k]).isdigit()):
                raise ValueError(f'aliquotas por UF: {k} deve ser AAAAMM em {x}')
        a = Decimal(str(x['aliquota']))
        if not Decimal('0') < a < Decimal('1'):
            raise ValueError(f'aliquotas por UF: alíquota fora de (0,1) em {x}')
    return linhas


def _cobre(x, mes):
    if not x['inicio'] <= mes or (x.get('fim') and mes > x['fim']):
        return False
    limite = x.get('valido_ate') or (str(x['conferido_em'])[:7].replace('-', '') if x.get('conferido_em') else None)
    return x['origem'] == 'analista' and not limite or (limite is not None and mes <= limite)


def _linhas_uf(tabela, uf, mes):
    da_tabela = [x for x in tabela if x['uf'] == uf and x['origem'] == 'tabela']
    validas = [x for x in da_tabela if _cobre(x, mes)]
    if not validas:   # o analista só completa o que a tabela não cobre
        validas = [x for x in tabela if x['uf'] == uf and x['origem'] == 'analista' and _cobre(x, mes)]
    return validas, bool(da_tabela)


def taxa_uf(tabela, uf, mes):
    """(alíquota, transição, fontes, nota). transição = (dia, antes, depois) quando a vigência muda no meio do mês."""
    linhas, uf_na_tabela = _linhas_uf(tabela, uf, mes)
    if not linhas:
        if uf_na_tabela or any(x['uf'] == uf for x in tabela):
            return None, None, [], f'UF {uf}: legislação do período {mes} a verificar (fora da vigência conferida); informar em parametros_uf'
        return None, None, [], sem_uf(uf)
    fontes = sorted({x['fonte'] for x in linhas})
    meio = [x for x in linhas if x.get('inicio_data') and x['inicio_data'][:7].replace('-', '') == mes and int(x['inicio_data'][8:]) > 1]
    if not meio:
        if len(linhas) > 1 and len({Decimal(str(x['aliquota'])) for x in linhas}) > 1:
            return None, None, fontes, f'UF {uf}: vigências sobrepostas em {mes} na tabela de alíquotas'
        return Decimal(str(linhas[0]['aliquota'])), None, fontes, f"Modal {uf} ({linhas[0]['origem']})"
    depois = meio[0]
    antes = [x for x in linhas if x is not depois]
    if len(antes) != 1:
        return None, None, fontes, f'UF {uf}: vigência iniciada no meio de {mes} sem alíquota anterior parametrizada'
    return None, (int(depois['inicio_data'][8:]), Decimal(str(antes[0]['aliquota'])), Decimal(str(depois['aliquota']))), fontes, ''


def _detalhar(mes, base, ufs, dias, concorrentes, tabela):
    if concorrentes:
        return None, 'Confirmar UF e versão da EFD', []
    if not ufs:
        return None, 'UF do estabelecimento não informada na EFD (0140) da competência', []
    taxas = {uf: taxa_uf(tabela, uf, mes) for uf in sorted(ufs)}
    sem = [t[3] for t in taxas.values() if t[0] is None and t[1] is None]
    if sem:
        return None, '; '.join(sem), []
    fontes = sorted({f for t in taxas.values() for f in t[2]})
    if len({(t[0], t[1]) for t in taxas.values()}) > 1:
        return None, 'Estabelecimentos em UFs com alíquotas distintas na competência: a base mensal não separa a UF', fontes
    aliq, trans, _, nota = next(iter(taxas.values()))
    uf_txt = '/'.join(sorted(ufs))
    if trans is None:
        return aliq, nota, fontes
    dia, a1, a2 = trans
    sufixo = mes[4:] + mes[:4]
    antes = sum(Decimal(v) for d, v in dias.items() if d[2:] == sufixo and int(d[:2]) < dia)
    depois = sum(Decimal(v) for d, v in dias.items() if d[2:] == sufixo and int(d[:2]) >= dia)
    if not antes + depois or abs(antes + depois - base) > Decimal('.01'):
        return None, 'Base diária da EFD diverge da base mensal filtrada', fontes
    return ((antes * a1 + depois * a2) / (antes + depois),
            f'Base até dia {dia - 1} = {antes}. Base desde dia {dia} = {depois}. ({uf_txt})', fontes)


def avaliar(mes, base, ufs, dias, concorrentes=0, tabela=None):
    """(alíquota ou None, critério). Mesma regra: alíquota modal sem FECP por UF e vigência."""
    aliq, nota, _ = _detalhar(mes, base, set(ufs), dias, concorrentes, tabela if tabela is not None else carregar_tabela())
    return aliq, nota


def meses_transicao(tabela=None):
    """Competências AAAAMM em que alguma vigência começa no meio do mês (exigem a base diária da EFD)."""
    tabela = tabela if tabela is not None else carregar_tabela()
    return sorted({x['inicio_data'][:7].replace('-', '') for x in tabela if x.get('inicio_data') and int(x['inicio_data'][8:]) > 1})


def _mes_seguinte(m):
    return f'{int(m[:4]) + (m[4:] == "12")}{(int(m[4:]) % 12) + 1:02d}'


def _mes_anterior(m):
    return f'{int(m[:4]) - (m[4:] == "01")}{(int(m[4:]) - 2) % 12 + 1:02d}'


def _meio(x):
    return bool(x.get('inicio_data')) and int(x['inicio_data'][8:]) > 1


def formula_excel(tabela, ufs, linha, marco=None):
    """Fórmula da coluna M da 011 (taxa pela data da competência na coluna A), montada pela tabela da UF.
    Mês de transição: alíquota ponderada (marco) só se a base da linha for a base conferida; senão NA().
    Devolve None quando as UFs da 011 não têm uma única sequência de vigências."""
    seqs = set()
    for uf in ufs:
        seqs.add(tuple(sorted((x['inicio'], x.get('inicio_data') or '', x.get('fim') or '', str(Decimal(str(x['aliquota']))))
                              for x in tabela if x['uf'] == uf)))
    if len(seqs) != 1 or not next(iter(seqs)):
        return None
    linhas = [dict(inicio=a, inicio_data=b, fim=c or None, aliquota=d) for a, b, c, d in next(iter(seqs))]
    trans = f'IF(ABS(B{linha}-{marco["base"]})<=0.01,{marco["aliquota"]},NA())' if marco else 'NA()'
    segs = []
    for x in linhas:
        ini, fim = x['inicio'], x['fim']
        if _meio(x):
            segs.append((ini, ini, trans)); ini = _mes_seguinte(ini)
        if fim and any(_meio(y) and y['inicio'] == fim for y in linhas if y is not x):
            fim = _mes_anterior(fim)
        if fim is None or ini <= fim:
            segs.append((ini, fim, x['aliquota']))
    segs.sort(key=lambda s: s[0])
    def data(m):
        return f'DATE({int(m[:4])},{int(m[4:])},1)'
    ini, fim, valor = segs[-1]
    expr = valor if fim is None else f'IF(A{linha}<{data(_mes_seguinte(fim))},{valor},NA())'
    for ini, fim, valor in reversed(segs[:-1]):
        expr = f'IF(A{linha}<{data(_mes_seguinte(fim))},{valor},{expr})'
    return f'IF(A{linha}<{data(segs[0][0])},NA(),{expr})'


def gerar(d, out, efd, parametros=None):
    """Lê a aba "Exclusão do ICMS ST" de cada 011 e devolve a taxa de cada competência e o estado da aba."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from localizar import candidatos
    tabela = carregar_tabela(parametros)
    arquivos = [c.caminho for c in candidatos(d, '011', incluir_vazias=False)]
    estados = defaultdict(set)
    for m, filial, uf in efd['estabelecimentos']:
        estados[m].add(uf)
    por_periodo = efd.get('arquivos_por_periodo') or {}
    w = openpyxl.Workbook(); w.remove(w.active); linhas = []; matriz = {}; estado_aba = {}
    for a in arquivos:
        rel = a.relative_to(d).as_posix()
        livro = openpyxl.load_workbook(a, read_only=True, data_only=True)
        try:
            if ABA not in livro.sheetnames:
                estado_aba[rel] = 'ausente'
                continue
            cab = False; texto = []; n_comp = 0
            # D17 (440, 2.2.11): dinâmica vazia (filtro CST 01 e CFOP 5405 sem venda) sai do BAT com o cabeçalho
            # "Período" sem a coluna simulada e só a linha "Total Geral" sem valor; era lida como layout desconhecido
            # e a 011_ST ficava pendente para sempre, embora a base não tivesse venda com ST.
            cab_vazio = False; datas_sem_coluna = 0
            for n, r in enumerate(livro[ABA].values, 1):
                if r and isinstance(r[0], str):
                    texto.append(r[0])
                if len(r) >= 5 and r[0] == 'Período' and r[4] == 'ICMS se devido fosse':
                    cab = True; continue
                if r and r[0] == 'Período' and not cab:
                    cab_vazio = True; continue
                if cab_vazio and not cab and r and isinstance(r[0], (datetime.datetime, datetime.date)):
                    datas_sem_coluna += 1
                if not cab or not isinstance(r[0], (datetime.datetime, datetime.date)) or not isinstance(r[1], (int, float)):
                    continue
                mes = r[0].strftime('%Y%m'); base = Decimal(str(r[1])).quantize(Decimal('.01'))
                # Versões concorrentes contam por competência: a UF e a base diária daquele mês é que ficam em dúvida.
                concorrentes = (len(por_periodo.get(mes, [])) > 1) if por_periodo else efd['competencias_concorrentes']
                aliq, nota, fontes = _detalhar(mes, base, estados[mes], efd['base_st_por_dia'], concorrentes, tabela)
                n_comp += 1
                linhas.append([rel, n, r[0], float(base), ','.join(sorted(estados[mes])), float(aliq) if aliq else None, nota,
                               float(base * aliq) if aliq else None, ' | '.join(fontes)])
                matriz.setdefault(rel, {})[mes] = {'linha': n, 'base': str(base), 'aliquota': str(aliq) if aliq else None, 'criterio': nota,
                                                   'ufs': sorted(estados[mes])}
            if n_comp:
                estado_aba[rel] = 'com_competencias'
            elif any(SENTINELA_SEM_LANCAMENTOS in t for t in texto):
                estado_aba[rel] = 'sem_lancamentos_bat'
            elif cab or (cab_vazio and not datas_sem_coluna):
                estado_aba[rel] = 'sem_competencias'
            else:
                estado_aba[rel] = 'layout_nao_reconhecido'
        finally:
            livro.close()
    aba(w, 'Alíquota por competência', ['Consulta', 'Linha da 011', 'Competência', 'Base filtrada na dinâmica', 'UF na EFD',
        'Alíquota modal sem FECP', 'Critério', 'ICMS simulado', 'Fonte'], linhas)
    trans = set(meses_transicao(tabela))
    dias = []
    for k, v in sorted(efd['base_st_por_dia'].items()):
        mes = k[4:] + k[2:4]
        if mes not in trans:
            continue
        aliqs = {taxa_uf(tabela, uf, mes)[1] for uf in estados[mes]}
        t = next(iter(aliqs)) if len(aliqs) == 1 else None
        dias.append((datetime.datetime.strptime(k, '%d%m%Y'), float(v), float(t[1] if int(k[:2]) < t[0] else t[2]) if t else None))
    aba(w, 'Por dia em mês de transição', ['Data da venda', 'Base CST 01 e CFOP 5405 ou 6404', 'Alíquota modal'], dias)
    aba(w, 'Ajustes escriturados', ['EFD', 'Linha', 'Competência', 'Registro', 'Indicador', 'Valor do ajuste', 'Código', 'Documento', 'Descrição', 'Data', 'Conta'], efd['ajustes'])
    for cel in list(w.worksheets[0].columns)[5][1:]:
        cel.number_format = '0.0000%'
    aba(w, 'Leitura', ['Assunto', 'Critério'], [
        ('Simulação', 'A alíquota modal sem FECP por UF e vigência serve ao cenário padrão. Confirmar alíquota específica do produto e ICMS-ST efetivamente suportado.'),
        ('Tabela', 'references/aliquotas_modais_uf.json; UF fora dela só com alíquota e fonte informadas pelo analista em parametros_uf.'),
        ('Ajustes', 'Ajustes M110 e M510 têm indicações de redução e acréscimo. Vincular ao crédito de origem antes de compensar qualquer risco.')])
    p = out / '011 - ICMS-ST por competência e ajustes.xlsx'; tmp = p.with_suffix('.part.xlsx'); w.save(tmp); w.close(); tmp.replace(p)
    pend = sorted({x[6] for x in linhas if x[5] is None})
    return dict(planilha=p.name, competencias=len(linhas), preenchidas=sum(x[5] is not None for x in linhas), por_arquivo=matriz,
                ajustes=len(efd['ajustes']), estado_aba=estado_aba, consultas=len(arquivos), criterios_sem_taxa=pend)
