"""Lê os PDFs da DCTFWeb (DeclaracaoCompleta_*.pdf do e-CAC) e grava um csv por débito: PA, código da receita,
descrição, débito apurado, deduções/créditos vinculados, saldo a pagar e arquivo.

Uso: python dctfweb_pdf.py <pasta dos PDFs> <saida.csv>

Nasceu na frente 24 da 414 (DCTFWeb só em PDF, sem consulta do MA). O csv vira consulta de apoio legível pelo motor com
`tickets.py apoio NN <saida.csv> PA` (aba Base). Só lê: não interpreta o débito nem decide nada.
"""
import csv
import glob
import os
import re
import sys


def _num(x):
    return float(x.replace('.', '').replace(',', '.')) if x else 0.0


def ler(pasta):
    import pypdf
    linhas = []
    for f in sorted(glob.glob(os.path.join(pasta, '**', 'DeclaracaoCompleta_*.pdf'), recursive=True)):
        t = '\n'.join((pg.extract_text() or '') for pg in pypdf.PdfReader(f).pages)
        pa = re.search(r'Período apuração\s+(\S+)', t)
        pa = pa.group(1) if pa else os.path.basename(f)
        for b in t.split('Débito Apurado e Crédito Vinculado')[1:]:
            c = re.search(r'Código da Receita\s+(\d{4}-\d\d)\s+Descrição\s+([^\n]+)', b)
            v = re.search(r'Débito Apurado\s+([\d\.]+,\d\d)', b)
            s = re.search(r'Saldo a Pagar\s+([\d\.]+,\d\d)', b)
            dd = re.findall(r'\n([^\n:]{3,60}):\s*([\d\.]+,\d\d)', b)
            linhas.append([pa, c.group(1) if c else '', c.group(2).strip()[:70] if c else '',
                           _num(v.group(1) if v else None),
                           ' | '.join(f'{a.strip()}={x}' for a, x in dd if 'Débito' not in a),
                           _num(s.group(1) if s else None), os.path.basename(f)])
    return linhas


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 1
    linhas = ler(argv[0])
    with open(argv[1], 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['PA', 'codigo', 'descricao', 'debito', 'deducoes', 'saldo', 'arquivo'])
        w.writerows(linhas)
    print(f'{len(linhas)} débito(s) lido(s) de {argv[0]}')
    return 0 if linhas else 1


if __name__ == '__main__':
    sys.exit(main())
