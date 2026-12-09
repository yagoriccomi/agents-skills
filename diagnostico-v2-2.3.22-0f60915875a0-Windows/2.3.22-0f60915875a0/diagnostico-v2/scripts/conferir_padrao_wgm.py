"""Confere as abas de evidência contra o padrão do modelo WGM (decisões de 09/12/2026).

Padrão: nome `NN. Tema` (oportunidade) ou `RNN. Tema` (risco), numeração sem salto, nenhuma célula mesclada,
tabela dinâmica na aba ou, quando a consulta não tem dinâmica, tabela mensal em colunas (competências no cabeçalho),
e o valor do achado numa célula com fórmula, para a qual a grade aponta.

Lê o xlsx pelo zip (não abre o Excel, não altera o arquivo). Aba fora do padrão não bloqueia a entrega: é listada e,
com --marcar, ganha cor laranja e uma linha na aba `Fora do padrão` (pelo Excel, com backup em BAK/).

Uso: python conferir_padrao_wgm.py "<planilha.xlsx>" [--marcar]
"""
import operator
import math
import posixpath
from xml.etree import ElementTree as ET
import re
import sys
import zipfile
from html import unescape

# abas que não são evidência: grade, apoio do modelo e as que a montagem cria ao lado da evidência
APOIO = {'oportunidades e riscos', 'catálogo', 'instruções', 'identificação', 'sumário executivo',
         'termo de autorização', 'resumo', 'fundamentação técnica', 'frentes fora da grade', 'notas das evidências',
         'fora do padrão'}
NOME = re.compile(r'^(R?)(\d\d)\. \S')
ABA_MARCA = 'Fora do padrão'


def _abas(z):
    wb = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')
    alvo = {}
    for r in re.findall(r'<Relationship\b[^>]*>', rels):
        i, t = re.search(r'\bId="([^"]+)"', r), re.search(r'\bTarget="([^"]+)"', r)
        if i and t:
            alvo[i.group(1)] = posixpath.normpath(posixpath.join('xl', t.group(1))) if not t.group(1).startswith('/') else t.group(1)[1:]
    abas = []
    for s in re.findall(r'<sheet\b[^>]*>', wb):
        nome = unescape(re.search(r'\bname="([^"]*)"', s).group(1))
        rid = re.search(r'\br:id="([^"]+)"', s).group(1)
        abas.append((nome, 'state="' not in s or 'state="visible"' in s, alvo[rid]))
    nomes = {(n.get('localSheetId'), n.attrib['name'].casefold()): n.text or ''
             for n in ET.fromstring(wb).findall('{*}definedNames/{*}definedName')}
    return abas, nomes


def _dinamicas(z, parte):
    rel = posixpath.join(posixpath.dirname(parte), '_rels', posixpath.basename(parte) + '.rels')
    return z.read(rel).decode('utf-8').count('pivotTable') if rel in z.namelist() else 0


def _mensal(xml, periodo=None):
    """Cabeçalho com competências em colunas: 2 ou mais datas (número de série de 2000 a 2100) numa das 8 primeiras linhas.
    Ou coluna única: texto "Período" (índice `periodo` em sharedStrings, ou inline) na linha 6, rótulo do quadro (o
    cabeçalho da base copiada em A3 não conta). Devolve as colunas com competência (vazio na coluna única), ou None."""
    for n, corpo in re.findall(r'<row\b[^>]*\br="(\d+)"[^>]*>(.*?)</row>', xml, flags=re.S):
        if int(n) > 8:
            break
        datas = set()
        for col, attrs, v in re.findall(r'<c\b[^>]*\br="([A-Z]+)\d+"([^>]*)>(?:<f[^>]*/>|<f[^>]*>[^<]*</f>)?<v>([^<]+)</v>', corpo):
            if col != 'A' and 't="' not in attrs and re.fullmatch(r'\d{5}(\.0+)?', v) and 36526 <= float(v) <= 73050:
                datas.add(col)
        if len(datas) >= 2:
            return datas
        if n == '6':
            from xml.etree import ElementTree as ET
            from openpyxl.utils.cell import column_index_from_string, get_column_letter
            cells = {c.get('r'): c for c in ET.fromstring('<root>' + corpo + '</root>').findall('c')}
            for addr, cell in cells.items():
                if not (cell.findtext('is/t') == 'Período' or (periodo is not None and cell.get('t') == 's' and cell.findtext('v') == str(periodo))):
                    continue
                col = get_column_letter(column_index_from_string(addr[:-1]) + 1)
                value = cells.get(col + '6')
                if value is not None and ''.join(value.itertext()).strip() and _tem_formula(xml, col + '7'):
                    return set()
    return None


def _tem_formula(xml, celula):
    m = re.search(r'<c\b[^>]*\br="' + celula + r'"[^>]*>(.*?)</c>', xml, flags=re.S)
    return bool(m and '<f' in m.group(1))


_TOKEN = re.compile(r'\s*(\$?[A-Z]{1,3}\$?[1-9][0-9]*|[0-9]{1,15}|[-+*/()])', re.I | re.ASCII)
_OP = {'+': operator.add, '-': operator.sub, '*': operator.mul, '/': operator.floordiv}
_PRECEDENCIA = {'+': 1, '-': 1, '*': 2, '/': 2}


def _resultado_numerico(cell, celulas):
    passos = 0

    def finito(n):
        if not math.isfinite(n):
            raise ValueError
        return n

    def valor(c, caminho):
        if c is None or c.get('t', 'n') != 'n' or c.get('r') in caminho or len(caminho) >= 16:
            raise ValueError
        cache = c.findtext('{*}v')
        if cache:
            if re.fullmatch(r'[+-]?[0-9]{1,15}', cache):
                return int(cache)
            return finito(float(cache))
        formula = (c.findtext('{*}f') or '').strip()
        if len(formula) > 512:
            raise ValueError
        caminho = caminho | {c.get('r')}
        pos = 0

        def proximo():
            nonlocal pos, passos
            if pos == len(formula):
                return ''
            m = _TOKEN.match(formula, pos)
            passos += 1
            if not m or passos > 128:
                raise ValueError
            pos = m.end()
            return m[1].upper()

        token = proximo()

        def expressao(minimo):
            nonlocal token
            atual, token = token, proximo()
            if atual in ('+', '-'):
                n = expressao(4)
                if not isinstance(n, int):
                    raise ValueError
                if atual == '-':
                    n = -n
            elif atual == '(':
                n = expressao(1)
                if token != ')':
                    raise ValueError
                token = proximo()
            elif atual.startswith('$') or atual[:1].isalpha():
                n = valor(celulas.get(atual.replace('$', '')), caminho)
            else:
                n = int(atual)
            while _PRECEDENCIA.get(token, 0) >= minimo:
                op, token = token, proximo()
                direita = expressao(_PRECEDENCIA[op] + 1)
                # ponytail: fora dos inteiros exatos de até 15 dígitos, exigir cache do Excel.
                if not isinstance(n, int) or not isinstance(direita, int):
                    raise ValueError
                if op == '/' and (not direita or n % direita):
                    raise ValueError
                n = _OP[op](n, direita)
                if abs(n) >= 10**15:
                    raise ValueError
            return n

        resultado = expressao(1)
        if token:
            raise ValueError
        return resultado

    try:
        valor(cell, set())
        return True
    except (ArithmeticError, ValueError):
        return False


def conferir(arquivo):
    """Devolve [(aba, [motivos])] das abas de evidência visíveis; lista de motivos vazia = no padrão."""
    with zipfile.ZipFile(arquivo) as z:
        abas, nomes = _abas(z)
        evid = [(n, p) for n, vis, p in abas if vis and n.casefold() not in APOIO and not n.startswith(('Mem ', 'Base '))]
        grade = next((p for n, _, p in abas if n.casefold() == 'oportunidades e riscos'), None)
        grade = grade or next((p for n, _, p in abas if n.casefold() == 'resumo'), None)
        formulas = [unescape(f) for f in re.findall(r'<f\b[^>]*>([^<]*)</f>', z.read(grade).decode('utf-8'))] if grade else []
        # O WGM usa +referência; o montador usa ROUND(referência,2).
        # Valide o operando inteiro, nunca um endereço encontrado dentro de texto.
        operandos = []
        for formula in formulas:
            f = formula.strip().removeprefix('+').strip()
            arred = re.fullmatch(r'ROUND\(\s*(.*?)\s*,\s*2\s*\)', f, re.I | re.S)
            operandos.append(arred[1] if arred else f)
        escopo = next((str(i) for i, (_, _, p) in enumerate(abas) if p == grade), None)
        locais = {}
        for i, (aba, _, _) in enumerate(abas):
            locais["'" + aba.casefold().replace("'", "''") + "'"] = str(i)
            locais[aba.casefold()] = str(i)
        vinculos = []
        for op in operandos:
            aba, qualificado, chave = op.casefold().rpartition('!')
            if qualificado:
                vinculos.append(nomes.get((locais[aba], chave), op) if aba in locais else op)
            else:
                vinculos.append(nomes.get((escopo, chave), nomes.get((None, chave), op)))
        res, seq = [], {'': 0, 'R': 0}
        ss = z.read('xl/sharedStrings.xml').decode('utf-8') if 'xl/sharedStrings.xml' in z.namelist() else ''
        textos = [unescape(re.sub(r'<[^>]+>', '', t)) for t in re.findall(r'<si>(.*?)</si>', ss, flags=re.S)]
        periodo = textos.index('Período') if 'Período' in textos else None
        for nome, parte in evid:
            xml = z.read(parte).decode('utf-8', 'replace')
            motivos = []
            m = NOME.match(nome)
            if not m:
                motivos.append('nome fora do padrão (esperado "01. Tema" ou "R01. Tema")')
            else:
                seq[m.group(1)] += 1
                if int(m.group(2)) != seq[m.group(1)]:
                    motivos.append(f'numeração com salto (esperado {m.group(1)}{seq[m.group(1)]:02d})')
                    seq[m.group(1)] = int(m.group(2))
            mescladas = xml.count('<mergeCell ')
            if mescladas:
                motivos.append(f'{mescladas} célula(s) mesclada(s)')
            dinamica = _dinamicas(z, parte)
            mensal = _mensal(xml, periodo)
            if not dinamica and mensal is None:
                motivos.append('sem tabela dinâmica e sem tabela mensal em colunas')
            ref = "'" + nome.replace("'", "''") + "'!"
            endereco = re.compile(re.escape(ref) + r'\$?([A-Z]+)\$?(\d+)', re.I)
            calculo = [c for v in vinculos if (m := endereco.fullmatch(v))
                       if (c := (m[1] + m[2]).upper()) != 'A1']
            if not calculo:
                motivos.append('a grade não aponta para a célula de cálculo desta aba')
            # na tabela mensal o achado pode ser o saldo do último mês, lido da escrituração (WGM `09. Saldo Credor de ICMS`!BI20)
            else:
                celulas = {c.get('r'): c for c in ET.fromstring(xml).iterfind('.//{*}sheetData/{*}row/{*}c')}
                candidatos = [cell for addr in calculo if (cell := celulas.get(addr)) is not None
                              if cell.find('{*}f') is not None
                              or re.match(r'[A-Z]+', addr).group() in (mensal or ())]
                if not candidatos:
                    motivos.append(f'valor do achado digitado em {calculo[0]} (sem fórmula)')
                elif not any(_resultado_numerico(cell, celulas) for cell in candidatos):
                    motivos.append(f'resultado não numérico ou não verificável em {calculo[0]}')
            res.append((nome, motivos))
        return res


def marcar(arquivo, fora):
    """Cor laranja na aba e uma linha por aba em `Fora do padrão`. Só Excel preserva as dinâmicas ao salvar."""
    if not fora:
        return                                      # tudo no padrão: não abre o Excel
    import shutil, time
    from pathlib import Path
    import win32com.client
    p = Path(arquivo).resolve()
    if (p.parent / ('~$' + p.name)).exists():
        raise SystemExit('A planilha está aberta no Excel: feche antes de marcar.')
    (p.parent / 'BAK').mkdir(exist_ok=True)
    shutil.copy2(p, p.parent / 'BAK' / f'{p.stem}_{time.strftime("%Y%m%d_%H%M%S")}.bak{p.suffix}')
    xl = win32com.client.DispatchEx('Excel.Application')
    xl.DisplayAlerts = False
    xl.AutomationSecurity = 3
    try:
        wb = xl.Workbooks.Open(str(p), 0)
        for s in wb.Worksheets:
            if s.Name == ABA_MARCA:
                s.Delete()
                break
        nota = wb.Worksheets.Add(None, wb.Worksheets(wb.Worksheets.Count))
        nota.Name = ABA_MARCA
        nota.Range('A1:B1').Value2 = (('Aba', 'Motivo'),)
        nota.Range('A1:B1').Font.Bold = True
        for i, (nome, motivos) in enumerate(fora, 2):
            wb.Worksheets(nome).Tab.Color = 49407
            nota.Cells(i, 1).Value2 = nome
            nota.Cells(i, 2).Value2 = '; '.join(motivos)
        nota.Columns('A').ColumnWidth = 34
        nota.Columns('B').ColumnWidth = 110
        nota.Tab.Color = 49407
        wb.Save()
        wb.Close(False)
    finally:
        xl.Quit()


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--marcar']
    if len(args) != 1:
        raise SystemExit(__doc__)
    res = conferir(args[0])
    for nome, motivos in res:
        print(('FORA DO PADRÃO' if motivos else 'ok') + ' | ' + nome + (' | ' + '; '.join(motivos) if motivos else ''))
    fora = [r for r in res if r[1]]
    print(f'PADRÃO WGM: {len(res) - len(fora)} de {len(res)} aba(s) de evidência no padrão')
    if fora and '--marcar' in sys.argv:
        marcar(args[0], fora)
        print(f'marcadas: {len(fora)} aba(s), listadas em "{ABA_MARCA}"')
