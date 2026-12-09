"""Confere o formato de uma planilha do Pool preenchida a partir do modelo oficial."""
import argparse
from contextlib import ExitStack, closing
from copy import copy
from pathlib import Path
import sys
import warnings

from openpyxl import load_workbook
from openpyxl.utils.cell import quote_sheetname

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pool import CAMPOS, GRADE, identificar, validacoes


def exigir(condicao, motivo):
    if not condicao:
        raise ValueError(motivo)


def dimensoes(aba):
    colunas = {k: (d.width, d.min, d.max, d.hidden, d.outlineLevel)
               for k, d in aba.column_dimensions.items()}
    linhas = {k: (d.height, d.hidden, d.outlineLevel) for k, d in aba.row_dimensions.items()}
    return (aba.max_row, aba.max_column, colunas, linhas, aba.freeze_panes,
            set(str(r) for r in aba.merged_cells.ranges), set(aba.tables),
            aba.auto_filter.ref, aba.sheet_state)


def formato(celula):
    return tuple(copy(getattr(celula, k)) for k in (
        'font', 'fill', 'border', 'alignment', 'number_format', 'protection'))


def conferir_modelo(modelo, resultado):
    """Confere as abas originais, alterações autorizadas e navegação das evidências."""
    modelo, resultado = Path(modelo), Path(resultado)
    exigir(modelo.name == resultado.name, 'O nome e a extensão devem ser os do arquivo original do Pool')
    exigir(identificar(modelo) and identificar(resultado), 'Modelo ou resultado não pertence ao Pool')
    exigir(validacoes(modelo) == validacoes(resultado), 'Listas de seleção foram alteradas')
    with warnings.catch_warnings(), ExitStack() as pilha:
        # A validação OOXML acima também confere as extensões do Excel que openpyxl omite ao ler.
        warnings.filterwarnings('ignore', message='Data Validation extension is not supported.*')
        origem, saida = (pilha.enter_context(closing(load_workbook(p))) for p in (modelo, resultado))
        originais = origem.sheetnames
        exigir(saida.sheetnames[:len(originais)] == originais, 'Abas originais renomeadas, removidas ou reordenadas')
        novas = saida.sheetnames[len(originais):]
        grade = saida[GRADE]
        preenchidas = {n for n in range(6, grade.max_row + 1)
                       if any(grade.cell(n, i).value is not None for i in CAMPOS)}
        exigir(preenchidas, 'Grade sem apontamentos')
        exigir(preenchidas == set(range(6, 6 + len(preenchidas))), 'Preencha a grade a partir da primeira posição')
        esperadas = set()
        for n in sorted(preenchidas):
            exigir(all(grade.cell(n, i).value not in (None, '') for i in CAMPOS if i != 8),
                   f'Linha {n}: campos obrigatórios não preenchidos')
            exigir(grade[f'D{n}'].value in ('Oportunidade', 'Risco')
                   and grade[f'E{n}'].value in ('Administrativo', 'Judicial')
                   and grade[f'I{n}'].value in ('Baixo', 'Médio', 'Alto'), f'Linha {n}: valor fora das listas')
            valor = grade[f'H{n}'].value
            exigir(valor is None or (type(valor) in (int, float) and valor >= 0), f'Linha {n}: valor inválido')
            ida = grade[f'F{n}'].hyperlink
            exigir(ida and not ida.target and ida.location, f'Linha {n}: falta vínculo interno para evidência')
            aba = next((k for k in novas if ida.location == quote_sheetname(k) + '!A1'), None)
            exigir(aba and aba not in esperadas, f'Linha {n}: vínculo inválido ou evidência compartilhada')
            volta = saida[aba]['A1'].hyperlink
            exigir(volta and not volta.target and volta.location == quote_sheetname(GRADE) + f'!F{n}',
                   f'Linha {n}: falta retorno da evidência')
            esperadas.add(aba)
        exigir(set(novas) == esperadas, 'O arquivo contém aba nova sem vínculo com a grade')
        for nome in originais:
            antiga, atual = origem[nome], saida[nome]
            exigir(dimensoes(antiga) == dimensoes(atual), f'Layout ou visibilidade alterados em {nome}')
            for linha_antiga, linha_atual in zip(antiga, atual):
                for antes, depois in zip(linha_antiga, linha_atual):
                    if antes._style != depois._style:
                        exigir(formato(antes) == formato(depois), f'Formatação alterada em {nome}!{antes.coordinate}')
                    if nome == GRADE and antes.row in preenchidas and antes.column in CAMPOS:
                        continue
                    exigir(antes.value == depois.value, f'Célula original alterada em {nome}!{antes.coordinate}')
        return len(preenchidas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modelo')
    parser.add_argument('resultado')
    args = parser.parse_args()
    try:
        linhas = conferir_modelo(args.modelo, args.resultado)
    except (OSError, ValueError) as erro:
        print(f'[ERRO] {erro}', file=sys.stderr)
        return 1
    print(f'Pool conferido: {linhas} linhas e {linhas} abas de evidência. Nome, layout e abas originais preservados.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
