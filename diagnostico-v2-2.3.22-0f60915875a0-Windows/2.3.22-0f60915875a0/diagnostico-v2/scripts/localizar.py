"""Acha a consulta `NNN - ...xlsx` em `2. Diagnóstico` e nas subpastas que o BAT cria.

A etapa 25 do BAT move as consultas para `ICMS E IPI` e `IRPJ E CSLL`; as sem linhas vão para `consultas vazias`.
Consulta em `consultas vazias` é encontrada, mas sai marcada `vazia=True`: ausência de linhas não é ausência da consulta.

Tolerâncias: nome com ou sem a empresa (`011 - EMPRESA - ...` e `011 - ...`), consulta dupla (`007 e 008 - ...`),
caixa e acento no nome da subpasta, `&` e caminho longo no Windows (prefixo `\\\\?\\` só para abrir o arquivo).

Uso:  python localizar.py "<2. Diagnóstico>" 011 [032 ...]
"""
from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import sys
import unicodedata

VAZIAS = 'consultas vazias'
TRIBUTOS = ('icms e ipi', 'irpj e csll')
IGNORAR = ('_analise das consultas', 'bak', 'historico', 'backups')
EXTENSOES = ('.xlsx', '.xlsm')


def normal(texto):
    t = unicodedata.normalize('NFKD', str(texto)).encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'\s+', ' ', t).strip().lower()


def longo(caminho):
    """Caminho para abrir no Windows mesmo acima de 260 caracteres."""
    s = str(Path(caminho).resolve())
    if os.name == 'nt' and len(s) >= 240 and not s.startswith('\\\\?\\'):
        if s.startswith('\\\\'):  # UNC (unidade mapeada resolve para \\servidor\share): prefixo \\?\UNC\
            return '\\\\?\\UNC\\' + s[2:]
        return '\\\\?\\' + s
    return s


@dataclass
class Consulta:
    codigo: str
    caminho: Path
    pasta: str            # '' = raiz de 2. Diagnóstico; senão o nome da subpasta
    vazia: bool
    alternativas: list = field(default_factory=list)

    @property
    def abrir(self):
        return longo(self.caminho)

    def registro(self):
        return dict(codigo=self.codigo, arquivo=self.caminho.name, pasta=self.pasta or '.', vazia=self.vazia,
                    alternativas=[p.name for p in self.alternativas])


def _casa(nome, codigo):
    if nome.startswith('~$') or not nome.lower().endswith(EXTENSOES):
        return False
    return re.match(r'^' + re.escape(codigo) + r'(?:\s*-\s|\s+e\s+\d{3}\s*-\s|\s*_|\s*\.)', nome, re.I) is not None


def candidatos(d, codigo, incluir_vazias=True, incluir_dinamicas=False):
    """Todas as consultas do código, na ordem de preferência: raiz, subpasta de tributo, outras, vazias."""
    d = Path(d)
    if not d.is_dir():
        raise FileNotFoundError(f'pasta de consultas inexistente: {d}')
    achados = []
    for atual, pastas, nomes in os.walk(longo(d)):
        rel = Path(atual).relative_to(Path(longo(d))) if atual != longo(d) else Path('.')
        pastas[:] = [p for p in pastas if normal(p) not in IGNORAR and not normal(p).startswith('_')]
        partes = [normal(p) for p in rel.parts]
        vazia = VAZIAS in partes
        for nome in nomes:
            if not _casa(nome, codigo):
                continue
            if not incluir_dinamicas and ' - Dinâmicas' in nome:
                continue
            if vazia and not incluir_vazias:
                continue
            if not partes:
                rank = 0
            elif partes[0] in TRIBUTOS:
                rank = 1
            elif vazia:
                rank = 3
            else:
                rank = 2
            achados.append((rank, len(partes), nome.lower(), Consulta(codigo, d / rel / nome, '/'.join(rel.parts), vazia)))
    return [c for *_, c in sorted(achados, key=lambda x: x[:3])]


def localizar(d, codigo, incluir_vazias=True, obrigatoria=False, incluir_dinamicas=False):
    """A consulta preferida do código (ou None). Com mais de uma com conteúdo, avisa e usa a da raiz/subpasta de tributo."""
    lista = candidatos(d, codigo, incluir_vazias, incluir_dinamicas)
    if not lista:
        if obrigatoria:
            raise FileNotFoundError(f'consulta {codigo} não encontrada em {Path(d).name} nem nas subpastas')
        return None
    escolhida = lista[0]
    escolhida.alternativas = [c.caminho for c in lista[1:]]
    com_conteudo = [c for c in lista if not c.vazia]
    if len(com_conteudo) > 1:
        print(f'[AVISO] consulta {codigo}: {len(com_conteudo)} arquivos com conteúdo; usado {escolhida.pasta or "."}/{escolhida.caminho.name}',
              file=sys.stderr)
    return escolhida


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    if len(sys.argv) < 3:
        print('[ERRO] uso: python localizar.py "<2. Diagnóstico>" NNN [NNN ...]', file=sys.stderr)
        sys.exit(2)
    try:
        for cod in sys.argv[2:]:
            c = localizar(sys.argv[1], cod)
            print(cod, '-> ausente' if c is None else f"{c.pasta or '.'} | {c.caminho.name} | vazia={c.vazia}")
    except OSError as erro:
        print(f'[ERRO] {erro}', file=sys.stderr)
        sys.exit(1)
