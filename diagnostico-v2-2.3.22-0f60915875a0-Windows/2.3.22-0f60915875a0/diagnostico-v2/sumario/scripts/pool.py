"""Contrato de importação da grade do Pool. Os modelos são abertos apenas para leitura."""
from contextlib import ExitStack, closing
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.utils.cell import quote_sheetname

GRADE = 'Oportunidades e Riscos'
FORA = 'Frentes fora da grade'   # aba visível com as frentes sem linha na grade (ver montar.ps1)
FUNDAMENTACAO = 'Fundamentação técnica'   # P1-28: a técnica de cada item, separada do texto ao empresário
IDENT = 'Identificação'
CAB = ('Ponto', 'Oportunidade', 'Escopo', 'Risco ou Oportunidade',
       'Administrativo/Judicial', 'Situação Identificada', 'Base Legal',
       'Valor Oportunidade R$ (atualizado)', 'Grau de Risco', 'Recomendação')
CAMPOS = {2: 'item', 4: 'tipo', 5: 'esfera', 6: 'situacao', 8: 'valor',
          9: 'grau', 10: 'recomendacao'}


def identificar(modelo):
    with closing(load_workbook(modelo, read_only=True)) as wb:
        identificacao = {}
        if IDENT in wb:
            identificacao = {r[0]: r[1] for r in wb[IDENT].values if len(r) >= 2}
        if GRADE not in wb and not {'trabalho_id', 'numero_projeto'} <= identificacao.keys():
            return False
        if GRADE not in wb or not all(identificacao.get(k) for k in
                                     ('trabalho_id', 'numero_projeto', 'cnpj', 'versao_layout')):
            raise ValueError('Grade ou identificação interna do Pool incompleta')
        if next(wb[GRADE].iter_rows(min_row=5, max_row=5, values_only=True)) != CAB:
            raise ValueError('Cabeçalho do Pool incompatível')
        return True


def completar_riscos_fora_da_grade(frentes, pendentes):
    """Layouts manuais também levam os riscos apurados que não têm linha na grade."""
    por_id = {frente['id']: dict(frente) for frente in frentes}
    for risco in pendentes:
        if risco['tipo'] != 'Risco' or risco['classe'] != 'estimada':
            continue
        linha = por_id.setdefault(risco['id'], {
            'id': risco['id'], 'tipo': 'Risco', 'classificacao': '', 'via': '',
            'motivo': 'Pendente de validação técnica',
        })
        linha.update(titulo=risco['titulo'], valor=risco['valor'], falta=risco['pendencia'],
                     situacao=f"{risco['rotulo_classe']} · {risco['periodo']}")
    return list(por_id.values())


def preparar(modelo, plano):
    with closing(load_workbook(modelo, read_only=True)) as wb:
        grade = list(wb[GRADE].values)
        if len(plano['linhas']) > len(grade) - 5:
            raise ValueError('Achados excedem a capacidade da grade do Pool')
        catalogo = {r[0] for r in wb['Catálogo'].values}
        for i, linha in enumerate(plano['linhas']):
            anterior = grade[i + 5]
            if anterior[0] != i + 1 or linha['item'] not in catalogo:
                raise ValueError('Ponto ou item incompatível com o catálogo do Pool')
            for col, campo in CAMPOS.items():
                if campo not in linha and anterior[1] == linha['item']:
                    linha[campo] = anterior[col - 1]
                if linha.get(campo) in (None, ''):
                    raise ValueError(f'Ponto {i+1}: falta {campo}')
                if isinstance(anterior[col-1], str) and anterior[col-1].startswith('='):
                    raise ValueError(f'Ponto {i+1}: fórmula em coluna de entrada')
            if linha['esfera'] not in ('Administrativo', 'Judicial') or linha['grau'] not in ('Baixo','Médio','Alto'):
                raise ValueError(f'Ponto {i+1}: valor fora das listas de seleção')
        for r in grade[5 + len(plano['linhas']):]:
            if any(r[col-1] is not None for col in CAMPOS):
                raise ValueError('Grade contém achados excedentes: usar modelo de origem sem excedentes')
        reservados = set()
        for linha in plano['linhas']:
            a = linha['componentes'][0]
            reservados.update(('Linha_'+a['id'], 'Achado_'+a['id']))
        if {n.casefold() for n in reservados} & {n.casefold() for n in wb.defined_names}:
            raise ValueError('Modelo já contém vínculos reservados para os achados da tentativa')
        plano['abas_pool'] = wb.sheetnames


def validacoes(arquivo):
    # O openpyxl não expõe as listas x14; comparar também a representação OOXML.
    with ZipFile(arquivo) as z:
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        aba = next(s for s in wb.findall('.//{*}sheet') if s.get('name') == GRADE)
        rid = next(v for k,v in aba.attrib.items() if k.endswith('}id'))
        rel = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        alvo = next(r.get('Target') for r in rel if r.get('Id') == rid)
        xml = ET.fromstring(z.read(alvo.lstrip('/') if alvo.startswith('/') else 'xl/'+alvo))
        def nome(el):
            return el.tag.rsplit('}', 1)[-1]
        def assinatura(el):
            # O Excel regrava a lista que aponta para outra aba na extensão x14 (<xm:f> e <xm:sqref>) e sem o "=" inicial:
            # a assinatura compara o conteúdo (tipo, alvo e fórmula), não essa forma de gravação.
            attrs = dict(el.attrib)
            for key in list(attrs):
                if key.endswith('}uid') or (key in ('allowBlank','showDropDown','showErrorMessage','showInputMessage') and attrs[key] in ('0','false')):
                    del attrs[key]
            texto, filhos = (el.text or '').strip(), []
            for filho in el:
                if nome(filho) == 'sqref':
                    attrs['sqref'] = (filho.text or '').strip()
                elif nome(el) in ('formula1', 'formula2') and nome(filho) == 'f':
                    texto = (filho.text or '').strip()
                else:
                    filhos.append(assinatura(filho))
            if nome(el) in ('formula1', 'formula2'):
                texto = texto.lstrip('=')
            return (nome(el), tuple(sorted(attrs.items())), texto, tuple(filhos))
        return sorted(assinatura(el) for el in xml.findall('.//{*}dataValidation'))


def altura_equivalente(antes, depois):
    """O Excel grava a altura em múltiplos do pixel da tela (32,0 vira 31,95): tolera até meio ponto."""
    return antes == depois or (antes is not None and depois is not None and abs(antes - depois) <= 0.5)
def conferir(modelo, resultado, plano):
    from openpyxl.utils import get_column_letter
    def exigir(ok, motivo):
        if not ok:
            raise ValueError('Pool: ' + motivo)
    def centavos(v):
        return Decimal(str(v)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    with ExitStack() as pilha:
        def livro(f, dados=False):
            w = load_workbook(f, data_only=dados)
            pilha.callback(w.close)
            return w
        antes, depois, dados = livro(modelo), livro(resultado), livro(resultado, True)
        exigir(Path(resultado).name==Path(modelo).name, 'nome do arquivo')
        nomes = antes.sheetnames
        novos = [a[chave] for l in plano['linhas'] for a in l['componentes']
                 for chave in (['aba','base_aba'] if a['evidencia']['tipo']=='consulta' else ['aba'])]
        fora = plano.get('frentes_fora') or []
        if fora:
            novos.append(FORA)
        # 2.3.14: abas da memória de cálculo (grade e frentes fora da grade com valor)
        novos += [a['memoria_aba'] for l in plano['linhas'] for a in l['componentes'] if a.get('memoria_pasta')]
        novos += [f['memoria_aba'] for f in fora if f.get('memoria')]
        fund = plano.get('fundamentacao') or []
        if fund:                           # P1-28: a fundamentação técnica de cada item, em aba própria, visível
            novos.append(FUNDAMENTACAO)
        exigir(depois.sheetnames[:len(nomes)] == nomes and
               sorted(depois.sheetnames[len(nomes):]) == sorted(novos), 'abas ou ordem')
        if fora:
            exigir(depois[FORA].sheet_state == 'visible', 'aba das frentes fora da grade oculta')
            exigir(not plano.get('faixa_preliminar') or depois[FORA]['A3'].value == plano['faixa_preliminar'], 'faixa preliminar na aba das frentes')
            for i, f in enumerate(fora, 5):
                exigir(depois[FORA][f'A{i}'].value == f['id'] and depois[FORA][f'C{i}'].value == f['titulo'], f'frente fora da grade {i}')
                v = depois[FORA][f'D{i}'].value
                exigir((f.get('valor') is None and v == 'a apurar') or
                       (f.get('valor') is not None and v is not None and centavos(v) == centavos(f['valor'])), 'valor da frente '+f['id'])
            exigir(depois[FORA][f'A{5+len(fora)}'].value is None, 'frentes fora da grade excedentes')
        if fund:
            exigir(depois[FUNDAMENTACAO].sheet_state == 'visible', 'aba da fundamentação técnica oculta')
            for i, x in enumerate(fund, 5):
                exigir(depois[FUNDAMENTACAO][f'A{i}'].value == x['id'] and
                       str(depois[FUNDAMENTACAO][f'D{i}'].value or '') == str(x.get('texto') or ''),
                       f'fundamentação técnica {i}')
        linhas = plano['linhas']
        for nome in nomes:
            a,b = antes[nome],depois[nome]
            exigir(a.sheet_state == b.sheet_state, 'visibilidade de '+nome)
            exigir((a.max_column,a.max_row)==(b.max_column,b.max_row), 'dimensões de '+nome)
            exigir(set(a.tables)==set(b.tables), 'tabelas de '+nome)
            for row in a:
                for c in row:
                    atual=b[c.coordinate]
                    if nome==GRADE and 6<=c.row<6+len(linhas) and c.column in CAMPOS:
                        esperado=linhas[c.row-6][CAMPOS[c.column]]
                    elif nome==GRADE and c.coordinate=='A4' and plano.get('faixa_preliminar'):
                        esperado=plano['faixa_preliminar']
                    else:
                        esperado=c.value
                    exigir(atual.value==esperado, f'{nome}!{c.coordinate} diverge')
                    if nome==GRADE and c.data_type=='f':
                        exigir(dados[nome][c.coordinate].data_type!='e', 'erro em '+c.coordinate)
            if nome==GRADE:
                for i in range(1,a.max_column+1):
                    col=get_column_letter(i)
                    exigir(a.column_dimensions[col].width==b.column_dimensions[col].width,'largura '+col)
        for i in range(1,antes[GRADE].max_row+1):
            if not 6 <= i < 6+len(linhas):
                exigir(altura_equivalente(antes[GRADE].row_dimensions[i].height, depois[GRADE].row_dimensions[i].height),
                       f'altura da linha {i}')
        exigir(validacoes(modelo)==validacoes(resultado),'listas de seleção alteradas')
        totais={'Oportunidade':Decimal(0),'Risco':Decimal(0)}
        confirmados={'Oportunidade':Decimal(0),'Risco':Decimal(0)}   # só as linhas que não são estimadas
        for i,l in enumerate(linhas,6):
            a=l['componentes'][0]; id=a['id']; aba=a['aba']; cel=a['evidencia']['celula_valor']
            for key,coord in [('Linha_'+id,(GRADE,f'A{i}:J{i}')),('Achado_'+id,(aba,cel))]:
                dest=list(depois.defined_names[key].destinations)
                exigir(len(dest)==1 and (dest[0][0],dest[0][1].replace('$',''))==coord,'vínculo '+key)
            ida=depois[GRADE][f'F{i}'].hyperlink
            volta=depois[aba]['A1'].hyperlink
            exigir(ida and ida.location==quote_sheetname(aba)+'!A1' and volta and
                   volta.location==quote_sheetname(GRADE)+f'!F{i}', 'navegação '+id)
            v=centavos(dados[GRADE][f'H{i}'].value)
            exigir(v==centavos(a['valor'])==centavos(dados[aba][cel].value),'valor '+id)
            totais[l['tipo']]+=v
            if not l.get('fora_do_total', l.get('estimada')):
                confirmados[l['tipo']]+=v
        # Estimadas entram na grade (marcadas na situação) e fora do total confirmado: a soma da grade é a da tabela, a das confirmadas é o total.
        exigir(all(v==centavos(plano['totais'][k]) for k,v in confirmados.items()),'totais confirmados')
        exigir(all(v==centavos(plano.get('totais_tabela',plano['totais'])[k]) for k,v in totais.items()),'totais da grade')

def executar_excel(plano, comando, log):
    """Limita os caminhos vistos pelo Excel; o pacote permanece na pasta do cliente."""
    import json
    import shutil
    import subprocess
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix='pool_') as tmp:
        pasta = Path(tmp)
        local = deepcopy(plano)
        def copiar(origem, nome):
            destino = pasta / (nome + Path(origem).suffix)
            shutil.copyfile(origem, destino)
            return str(destino)
        local['modelo'] = copiar(plano['modelo'], 'modelo')
        local['destino'] = local['modelo']
        local['candidato'] = str(pasta / ('resultado'+Path(plano['modelo']).suffix))
        for linha in local['linhas']:
            a = linha['componentes'][0]
            ev = a['evidencia']
            ev['arquivo'] = copiar(ev['arquivo'], 'consulta_'+a['id'])
            if ev['tipo']=='consulta':
                a['base'] = copiar(a['base'], 'base_'+a['id'])
        spec = pasta/'plano.json'
        spec.write_text(json.dumps(local, ensure_ascii=False), encoding='utf8')
        rc = subprocess.run([*comando[:-1],str(spec)], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
        if not rc:
            shutil.copyfile(local['candidato'], plano['candidato'])
        return rc
