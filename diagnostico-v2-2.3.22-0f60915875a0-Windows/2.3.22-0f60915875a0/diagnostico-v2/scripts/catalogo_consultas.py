"""Catálogo de consultas do MA, extraído do `$Mapa` do Renomear.ps1 (somente leitura).

Fonte da verdade do inventário: o renomeador que o projeto já usa. Uso:
    python catalogo_consultas.py "<caminho do Renomear.ps1>" [saida.json]
Sem saída, imprime o JSON. O resultado é versionado em `references/catalogo_consultas.json` (dado da skill, não do cliente).
"""
import json
from pathlib import Path
import re
import sys

PADRAO = re.compile(r"Codigo='(\d{3})'\s*;\s*Radical=(?:'((?:[^']|'')*)'|\$null)\s*;\s*NomeFinal='((?:[^']|'')*)'\s*;\s*Manual=\$(true|false)")
# Regras de varredura do renomeador (Renomear.ps1): raiz + só estas subpastas de tributo; só estas extensões.
SUBPASTAS_TRIBUTO = ('ICMS E IPI', 'IRPJ E CSLL', 'PIS E COFINS')
EXTENSOES = ('.xls', '.xlsx', '.xlsm', '.xlsb', '.csv')


def extrair(ps1):
    texto = Path(ps1).read_text(encoding='utf-8-sig')
    consultas = {}
    for codigo, radical, nome, manual in PADRAO.findall(texto):
        consultas[codigo] = {'nome': nome.replace("''", "'"), 'manual': manual == 'true',
                             'radical': radical.replace("''", "'") or None}
    if not consultas:
        raise ValueError('nenhum item de $Mapa encontrado: o formato do Renomear.ps1 mudou?')
    return {'versao': 1, 'fonte': Path(ps1).name, 'subpastas': list(SUBPASTAS_TRIBUTO), 'extensoes': list(EXTENSOES),
            'consultas': dict(sorted(consultas.items()))}


if __name__ == '__main__':
    dados = extrair(sys.argv[1])
    saida = json.dumps(dados, ensure_ascii=False, indent=2)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(saida, encoding='utf-8')
        print(f"{len(dados['consultas'])} consultas gravadas em {sys.argv[2]}")
    else:
        print(saida)
