"""Modelos oficiais do Sumário (2.2.13): fonte central versionada, escolha pelo escritório com evidência.

Fonte central: `assets/modelos/<escritorio>/` + `assets/modelos/manifesto.json` (versão, origem, sha256 de cada modelo).
Cada modelo central é a instância oficial em branco do escritório com a identidade do cliente de origem neutralizada
(nenhum dado do cliente de origem fica no arquivo; `conferir_central` prova). Formatos:

- Pool  "Planilha de Cálculo das Oportunidades e Riscos" (.xlsx) emitida pelo sistema do Pool;
- SK    "Sumário Executivo" (.xlsm) — usado pela ESCRITORIO_01 e pela ESCRITORIO_02 (o Termo traz a autorizada de cada uma).

Escritório do cliente (`escritorio`), só por evidência, sem palpite pelo nome da pasta:
  1. modelo oficial já na pasta do cliente (Planilha do Pool; Sumário .xlsm com a autorizada no Termo);
  2. contrato em `1. Documentos` ("Pool Tributário x ...", "ESCRITORIO_01", "ESCRITORIO_02");
  3. raiz do compartilhamento ("1. Diagnostico Tributário - pool" | "... SK" | "... - JP"), no caminho do cliente ou no
     `origem.json` da cópia isolada.
  Evidências que apontam escritórios diferentes = conflito: não escolhe (pendência). Nenhuma evidência: não escolhe.

`resolver(raiz)`: o modelo da pasta do cliente quando existe e serve; senão o oficial central do escritório, materializado
em `_Análise das consultas/_base/modelo_oficial/` com a identidade do cliente tirada das fontes (SPED 0000, nome da
pasta, consultas). O que não tem fonte (ex.: trabalho_id do sistema do Pool) fica marcado como PENDENTE e vira pendência
externa — nunca inventado. Registro em `_base/modelo_sumario.json`.

Uso: python modelos.py escritorio "<cliente>" | resolver "<cliente>" | conferir-central
     python modelos.py atualizar --pool <arq> --sk <arq> --jp <arq>   (nova versão da fonte central)
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

AQUI = Path(__file__).resolve().parent
CENTRAL = AQUI.parent / 'assets' / 'modelos'
MANIFESTO = CENTRAL / 'manifesto.json'
PASTA_DIAG = '2. Diagnóstico'
PENDENTE = 'PENDENTE'

ESCRITORIOS = {
    'pool': {'formato': 'Pool', 'nome': 'Pool Tributário', 'arquivo': 'pool/Planilha de Cálculo das Oportunidades e Riscos.xlsx',
             'contrato': re.compile(r'pool\s+tribut', re.I), 'raiz': re.compile(r'diagnostico tribut\w*\s*-\s*pool\b', re.I)},
    'sk': {'formato': 'SK', 'nome': 'ESCRITORIO_01', 'arquivo': 'sk/Sumário Executivo.xlsm', 'autorizada': 'ESCRITORIO_01',
           'contrato': re.compile(r'\bESCRITORIO_01\b', re.I), 'raiz': re.compile(r'diagnostico tribut\w*\s+sk\b|[\\/]escritorio_01(?:[\\/]|$)|(?:^|[\\/])\d+\.\s[^\\/]*\bsk(?=[\\/]|$)', re.I)},
    'jp': {'formato': 'SK', 'nome': 'ESCRITORIO_02', 'arquivo': 'jp/Sumário Executivo.xlsm', 'autorizada': 'ESCRITORIO_02',
           'contrato': re.compile(r'\bESCRITORIO_02', re.I), 'raiz': re.compile(r'diagnostico tribut\w*\s*-\s*jp\b', re.I)},
}
# células de identidade de cada formato (o resto do modelo é do escritório e fica como está)
ID_POOL = {'Oportunidades e Riscos': ('B1', 'B2'), 'Identificação': ('B2', 'B3', 'B4', 'B5', 'B6')}
ID_SK = {'Sumário Executivo': ('B1', 'B2', 'B3')}


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def _ler(p: Path, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def manifesto() -> dict:
    return _ler(MANIFESTO, {}) or {}


# ------------------------------------------------------------------ edição do pacote (sem openpyxl: preserva VBA,
# validações estendidas, tabelas e formatação do modelo oficial)
def _abas(z: zipfile.ZipFile) -> dict:
    wb = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')
    alvo = {m[0]: m[1] for m in re.findall(r'<Relationship [^>]*?Id="([^"]+)"[^>]*?Target="([^"]+)"', rels)}
    alvo.update({m[1]: m[0] for m in re.findall(r'<Relationship [^>]*?Target="([^"]+)"[^>]*?Id="([^"]+)"', rels)})
    out = {}
    for nome, rid in re.findall(r'<sheet [^>]*?name="([^"]+)"[^>]*?r:id="([^"]+)"', wb):
        t = alvo[rid].lstrip('/')
        out[nome.replace('&amp;', '&')] = t if t.startswith('xl/') else 'xl/' + t
    return out


def _celula_inline(xml: str, ref: str, valor: str) -> str:
    """Troca o conteúdo da célula `ref` por texto inline, mantendo o estilo (s=...)."""
    m = re.search(rf'<c r="{ref}"(?P<att>[^>]*?)(?:/>|>(?P<corpo>.*?)</c>)', xml, re.S)
    if not m:
        raise ValueError(f'célula {ref} não encontrada no modelo')
    att = re.sub(r'\s+t="[^"]*"', '', m['att'])
    novo = f'<c r="{ref}"{att} t="inlineStr"><is><t xml:space="preserve">{escape(valor)}</t></is></c>'
    return xml[:m.start()] + novo + xml[m.end():]


def _hf(texto: str) -> str:
    """Texto como fica no cabeçalho/rodapé de impressão do XML (& vira && e depois entidade XML)."""
    return escape(texto.replace('&', '&&'))


def _trocar(origem: Path, destino: Path, trocas: dict, core_titulo: str | None = None, rodape: tuple | None = None):
    """Copia o pacote trocando células (aba -> {ref: texto}) e, em `rodape` (antigo, novo), o texto dos cabeçalhos e
    rodapés de impressão; textos compartilhados que ficam sem uso são apagados (não deixa o dado antigo escondido)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + '.tmp')
    with zipfile.ZipFile(origem) as zi:
        abas = _abas(zi)
        conteudo = {n: zi.read(n) for n in zi.namelist()}
        infos = {n: zi.getinfo(n) for n in zi.namelist()}
    for aba, celulas in trocas.items():
        parte = abas[aba]
        xml = conteudo[parte].decode('utf-8')
        for ref, valor in celulas.items():
            xml = _celula_inline(xml, ref, valor)
        conteudo[parte] = xml.encode('utf-8')
    if rodape and rodape[0]:
        velho, novo = _hf(rodape[0]), _hf(rodape[1])
        for n in list(conteudo):
            if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'):
                xml = conteudo[n].decode('utf-8')
                xml2 = re.sub(r'(<(odd|even|first)(Header|Footer)>)(.*?)(</\2\3>)',
                              lambda m: m[1] + m[4].replace(velho, novo) + m[5], xml, flags=re.S)
                if xml2 != xml:
                    conteudo[n] = xml2.encode('utf-8')
    ss = 'xl/sharedStrings.xml'
    if ss in conteudo:
        usados = set()
        for n, b in conteudo.items():
            if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'):
                usados |= {int(i) for i in re.findall(rb'<c [^>]*?t="s"[^>]*>\s*<v>(\d+)</v>', b)}
        xml = conteudo[ss].decode('utf-8')
        partes = re.split(r'(<si>.*?</si>|<si/>)', xml, flags=re.S)
        k = 0
        for i, p in enumerate(partes):
            if p.startswith('<si'):
                if k not in usados:
                    partes[i] = '<si><t></t></si>'
                k += 1
        conteudo[ss] = ''.join(partes).encode('utf-8')
    if core_titulo is not None and 'docProps/core.xml' in conteudo:
        core = conteudo['docProps/core.xml'].decode('utf-8')
        core = re.sub(r'<dc:title>.*?</dc:title>', f'<dc:title>{escape(core_titulo)}</dc:title>', core, flags=re.S)
        conteudo['docProps/core.xml'] = core.encode('utf-8')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for n, b in conteudo.items():
            zo.writestr(infos[n], b, compress_type=zipfile.ZIP_DEFLATED)
    if destino.is_file() and _sha(destino) == _sha(tmp):
        tmp.unlink()                              # idêntico: não regrava (o arquivo pode estar aberto)
        return
    tmp.replace(destino)


def _textos(arq: Path) -> str:
    with zipfile.ZipFile(arq) as z:
        return '\n'.join(z.read(n).decode('utf-8', 'replace') for n in z.namelist()
                         if n.endswith(('.xml', '.vml', '.rels')))


# ------------------------------------------------------------------ fonte central
def _neutros(esc: str) -> dict:
    if ESCRITORIOS[esc]['formato'] == 'Pool':
        return {'Oportunidades e Riscos': {'B1': PENDENTE, 'B2': PENDENTE},
                'Identificação': {'B2': PENDENTE, 'B3': PENDENTE, 'B4': PENDENTE, 'B5': PENDENTE, 'B6': PENDENTE}}
    return {'Sumário Executivo': {'B1': PENDENTE, 'B2': f'CNPJ {PENDENTE}', 'B3': f'Atividade (CNAE): {PENDENTE}'}}


GENERICOS = re.compile(r'(cnpj|ltda|atividade|cnae|comercio|industria|servicos?|pendente|eireli|limitada|produtos|'
                       r'distribuidora|transportes?|alimentos|materiais|construcao|construcoes|empreendimentos|'
                       r'solucoes|logistica|holding|participacoes|comercial|industrial|nacional|brasil)', re.I)


def _identidade_lida(arq: Path, esc: str) -> tuple[str, list]:
    """(razão social, textos de identidade) do cliente de origem — para neutralizar o rodapé e provar que nada
    sobrou no modelo central. Texto genérico de catálogo não conta (o CNAE só é conferido inteiro)."""
    from contextlib import closing
    from openpyxl import load_workbook
    pool = ESCRITORIOS[esc]['formato'] == 'Pool'
    with closing(load_workbook(arq, read_only=True, data_only=True)) as wb:
        if pool:
            ident = {r[0]: r[1] for r in wb['Identificação'].values if len(r) >= 2}
            razao = str(ident.get('razao_social') or wb['Oportunidades e Riscos']['B1'].value or '')
            valores = [str(ident.get(k) or '') for k in ('trabalho_id', 'cnpj', 'razao_social')]
            valores.append(str(wb['Oportunidades e Riscos']['B1'].value or ''))
        else:
            ws = wb['Sumário Executivo']
            razao = str(ws['B1'].value or '')
            valores = [razao, str(ws['B2'].value or ''), str(ws['B3'].value or '')]
    termos = {v for v in valores if len(v) >= 5}
    for v in valores:
        dig = re.sub(r'\D', '', v)
        if len(dig) == 14:
            termos.add(dig)
    for t in re.split(r'[\s,;:—–&.\-/()]+', razao):
        if len(t) >= 5 and not re.search(r'\d', t) and not GENERICOS.fullmatch(t):
            termos.add(t)
    return razao, sorted(termos)


def atualizar(fontes: dict, versao: str | None = None) -> dict:
    """Nova versão da fonte central a partir das instâncias oficiais em branco indicadas ({escritorio: arquivo})."""
    man = manifesto()
    itens = dict(man.get('modelos') or {})
    for esc, arq in fontes.items():
        arq = Path(arq)
        info = ESCRITORIOS[esc]
        dest = CENTRAL / info['arquivo']
        razao, termos = _identidade_lida(arq, esc)
        _trocar(arq, dest, _neutros(esc), core_titulo='', rodape=(razao, PENDENTE))
        texto = _textos(dest)
        vazamento = [t for t in termos if t in texto or escape(t) in texto or _hf(t) in texto]
        if vazamento:
            dest.unlink()
            raise ValueError(f'modelo central {esc} ainda traz identidade da origem: {vazamento[:5]}')
        itens[esc] = {'formato': info['formato'], 'escritorio': info['nome'], 'arquivo': info['arquivo'],
                      'sha256': _sha(dest), 'origem': str(arq), 'origem_sha256': _sha(arq),
                      'origem_data': datetime.datetime.fromtimestamp(arq.stat().st_mtime).isoformat(timespec='seconds'),
                      'neutralizado': sorted(f'{a}!{r}' for a, cs in _neutros(esc).items() for r in cs)}
        if info['formato'] == 'Pool':
            from contextlib import closing
            from openpyxl import load_workbook
            with closing(load_workbook(dest, read_only=True)) as wb:
                itens[esc]['catalogo_itens'] = sum(1 for r in wb['Catálogo'].iter_rows(min_row=2, values_only=True)
                                                   if r and r[0])
    n = int(str(man.get('versao') or '0').split('.')[0]) + 1 if not versao else None
    novo = {'versao': versao or f'{n}', 'atualizado_em': datetime.datetime.now().isoformat(timespec='seconds'),
            'regra': 'instância oficial em branco do escritório, identidade neutralizada; trocar só por "atualizar"',
            'modelos': itens}
    MANIFESTO.parent.mkdir(parents=True, exist_ok=True)
    MANIFESTO.write_text(json.dumps(novo, ensure_ascii=False, indent=1), encoding='utf-8')
    return novo


def conferir_central() -> list:
    """Falhas da fonte central: arquivo ausente, sha diferente do manifesto, formato não reconhecido."""
    falhas = []
    man = manifesto()
    if not man.get('modelos'):
        return ['manifesto da fonte central de modelos ausente ou vazio']
    for esc, m in man['modelos'].items():
        p = CENTRAL / m['arquivo']
        if not p.is_file():
            falhas.append(f'{esc}: {m["arquivo"]} ausente')
            continue
        if _sha(p) != m['sha256']:
            falhas.append(f'{esc}: {m["arquivo"]} difere do manifesto (alterado fora de "atualizar")')
        if formato_do_arquivo(p) != m['formato']:
            falhas.append(f'{esc}: {m["arquivo"]} não é reconhecido como {m["formato"]}')
    return falhas


# ------------------------------------------------------------------ reconhecimento dos dois formatos
def formato_do_arquivo(arq: Path):
    """'Pool' | 'SK' | None, pela estrutura do pacote (não pelo nome)."""
    try:
        with zipfile.ZipFile(arq) as z:
            abas = set(_abas(z))
    except (OSError, zipfile.BadZipFile, KeyError):
        return None
    if {'Oportunidades e Riscos', 'Catálogo', 'Identificação'} <= abas:
        return 'Pool'
    if {'Sumário Executivo', 'Termo de Autorização'} <= abas:
        return 'SK'
    return None


def _autorizada_sk(arq: Path):
    texto = _textos(arq).upper()
    hits = [e for e, i in ESCRITORIOS.items() if i.get('autorizada') and i['autorizada'] in texto]
    return hits[0] if len(hits) == 1 else None


# ------------------------------------------------------------------ escritório do cliente
def _candidatos_cliente(raiz: Path, com_raiz: bool = False):
    # 2.3.7 (112): no pool SK o Sumário do cliente fica na raiz da empresa. Na raiz ele é entrega anterior (ex.: _Final):
    # serve de evidência do escritório (com_raiz), nunca de modelo — o modelo vem de 2. Diagnóstico ou do central
    pool, sk = [], []
    for pasta in ((raiz / PASTA_DIAG, raiz) if com_raiz else (raiz / PASTA_DIAG,)):
        pool += sorted((p for p in pasta.glob('*Planilha de Cálculo das Oportunidades e Riscos*.xlsx')
                        if not p.name.startswith('~$')), key=lambda x: len(x.name))
        sk += sorted(p for p in pasta.glob('Sumário Executivo*.xlsm') if not p.name.startswith('~$'))
    return pool, sk


def escritorio(cliente) -> dict:
    raiz = Path(cliente)
    votos = []                                   # (escritorio, evidência)
    pool, sk = _candidatos_cliente(raiz, com_raiz=True)
    for p in pool:
        if formato_do_arquivo(p) == 'Pool':
            votos.append(('pool', f'modelo do Pool na pasta do cliente: {p.name}'))
            break
    for p in sk:
        e = _autorizada_sk(p) if formato_do_arquivo(p) == 'SK' else None
        if e:
            votos.append((e, f'Sumário .xlsm na pasta do cliente com a autorizada {ESCRITORIOS[e]["nome"]}: {p.name}'))
            break
    for pasta in (raiz, raiz / '1. Documentos'):
        if not pasta.is_dir():
            continue
        for p in sorted(pasta.glob('*')):
            if 'contrato' not in p.name.casefold() or not p.is_file():
                continue
            for e, i in ESCRITORIOS.items():
                if i['contrato'].search(p.name):
                    votos.append((e, f'contrato em {pasta.name}: {p.name}'))
    caminhos = [str(raiz.resolve())]
    origem = _ler(raiz / 'origem.json', {}) or {}
    if origem.get('origem'):
        caminhos.append(str(origem['origem']))
    for c in caminhos:
        for e, i in ESCRITORIOS.items():
            if i['raiz'].search(c):
                votos.append((e, f'raiz do compartilhamento: {c}'))
    achados = sorted({e for e, _ in votos})
    r = {'escritorio': achados[0] if len(achados) == 1 else None, 'evidencias': [v for _, v in votos]}
    if len(achados) > 1:
        r['conflito'] = achados
        r['motivo'] = 'evidências apontam escritórios diferentes: ' + ', '.join(achados)
    elif not achados:
        r['motivo'] = ('nenhuma evidência do escritório (sem modelo na pasta, sem contrato reconhecível e fora das raízes '
                       'dos escritórios)')
    return r


# ------------------------------------------------------------------ identidade do cliente (só de fonte)
def _cnpj_fmt(c: str) -> str:
    return f'{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}' if len(c) == 14 else c


def _cnae(raiz: Path):
    import glob
    from contextlib import closing
    from openpyxl import load_workbook
    diag = raiz / PASTA_DIAG
    for f in sorted(glob.glob(str(diag / '0[0-9][0-9] - *.xlsx')))[:12]:
        try:
            with closing(load_workbook(f, read_only=True, data_only=True)) as wb:
                for ws in wb:
                    for linha in ws.iter_rows(min_row=1, max_row=2, values_only=True):
                        for c in linha:
                            if isinstance(c, str) and 'CNAE' in c:
                                m = re.search(r'(\d{4}-?\d/?\d{2}).{0,3}?([^|;\n]*)', c)
                                if m:
                                    return f'{m[1]} — {m[2].strip(" -—–:")}'.strip(' —'), Path(f).name
                    break
        except Exception as erro:                        # noqa: BLE001 — consulta ilegível: tenta a próxima
            print(f'[AVISO] consulta ilegível na pesquisa de identidade: {type(erro).__name__}', file=sys.stderr)
            continue
    return None, None


def identidade(raiz: Path, pool_cliente: Path | None = None) -> tuple[dict, list, list]:
    """(valores, evidências, pendências). Nada sem fonte."""
    sys.path.insert(0, str(AQUI))
    from preparar import _dv_cnpj
    empresas = {}                                 # cnpj -> nome, dos registros 0000 (EFD ICMS vem por estabelecimento)
    for p in sorted((raiz / '1. Documentos').rglob('*.txt'), key=lambda x: x.stat().st_mtime, reverse=True)[:200]:
        try:
            with open(p, encoding='latin-1') as f:
                campos = f.readline().rstrip('\r\n').split('|')
        except OSError:
            continue
        if len(campos) > 2 and campos[1] == '0000':
            for i, c in enumerate(campos):
                if len(c) == 14 and c.isdigit() and _dv_cnpj(c):
                    # EFD/ECD: o nome vem antes do CNPJ; ECF: depois (antes vem a versão do leiaute, ex. "0012")
                    vizinhos = [campos[j].strip() for j in (i - 1, i + 1) if 0 <= j < len(campos)]
                    nome = next((v for v in vizinhos if re.search(r'[A-Za-zÀ-ÿ]{2}', v)), '')
                    if nome and not empresas.get(c):
                        empresas[c] = nome
                    break
    matriz = [c for c in empresas if c[8:12] == '0001']
    cnpj = (matriz or list(empresas) or [''])[0]
    razao = empresas.get(cnpj, '')
    val, ev, pend = {}, [], []
    if cnpj:
        val.update(cnpj=_cnpj_fmt(cnpj), razao=razao)
        ev.append('razão social e CNPJ: registro 0000 do SPED' + (' (estabelecimento matriz)' if matriz else
                                                                    ' (sem SPED da matriz: estabelecimento encontrado)'))
        if not matriz:
            pend.append(f'CNPJ da matriz: os SPEDs só trazem o estabelecimento {_cnpj_fmt(cnpj)}')
    else:
        pend.append('razão social e CNPJ: nenhum SPED com registro 0000 em 1. Documentos')
    origem = (_ler(raiz / 'origem.json', {}) or {}).get('origem')
    for nome in [raiz.name] + ([Path(origem).name] if origem else []):
        m = re.search(r'-\s*(\d{2,5})\s*$', nome)
        if m:
            val['numero_projeto'] = m[1]
            ev.append(f'número do projeto: sufixo da pasta do cliente ({nome})')
            break
    if pool_cliente is not None:                 # planilha do Pool do cliente que não serve de modelo: aproveita a identidade
        from contextlib import closing
        from openpyxl import load_workbook
        try:
            with closing(load_workbook(pool_cliente, read_only=True)) as wb:
                ident = {r[0]: r[1] for r in wb['Identificação'].values if len(r) >= 2}
            if ident.get('trabalho_id'):
                val['trabalho_id'] = str(ident['trabalho_id'])
                ev.append(f'trabalho_id: Identificação da planilha do Pool do cliente ({pool_cliente.name})')
            if ident.get('numero_projeto'):
                val['numero_projeto'] = str(ident['numero_projeto'])
        except Exception as erro:                        # noqa: BLE001
            print(f'[AVISO] identificação da planilha do Pool indisponível: {type(erro).__name__}', file=sys.stderr)
            pass
    cn, fonte = _cnae(raiz)
    if cn:
        val['cnae'] = cn
        ev.append(f'CNAE: cabeçalho da consulta {fonte}')
    return val, ev, pend


# ------------------------------------------------------------------ resolução do modelo do cliente
def _grade_vazia(arq: Path) -> bool:
    from contextlib import closing
    from openpyxl import load_workbook
    with closing(load_workbook(arq, read_only=True)) as wb:
        for r in wb['Oportunidades e Riscos'].iter_rows(min_row=6, values_only=True):
            if any(r[c - 1] is not None for c in (2, 4, 5, 6, 8, 9, 10) if c - 1 < len(r)):
                return False
    return True


def _pool_utilizavel(p: Path) -> bool:
    sys.path.insert(0, str(AQUI))
    from layout_auto import _pool
    pool = _pool()
    try:
        return bool(pool.identificar(p)) and _grade_vazia(p)
    except Exception as erro:                    # noqa: BLE001
        print(f'[AVISO] modelo do Pool do cliente não serve ({p.name}): {erro}', file=sys.stderr)
        return False


def _registro(raiz: Path) -> Path:
    return raiz / PASTA_DIAG / '_Análise das consultas' / '_base' / 'modelo_sumario.json'


def materializar(raiz: Path, esc: str, pool_cliente: Path | None = None) -> dict:
    man = manifesto()
    m = (man.get('modelos') or {}).get(esc)
    if not m:
        raise ValueError(f'fonte central sem modelo do escritório {esc}')
    central = CENTRAL / m['arquivo']
    if _sha(central) != m['sha256']:
        raise ValueError(f'modelo central {esc} difere do manifesto: rode conferir-central')
    val, ev, pend = identidade(raiz, pool_cliente)
    razao = val.get('razao') or PENDENTE
    if m['formato'] == 'Pool':
        num = val.get('numero_projeto') or PENDENTE
        nome0 = re.sub(r'[\\/:*?"<>|]', '', f'Projeto {num} - {razao} - Planilha de Cálculo das Oportunidades e Riscos'
                                            ' - modelo oficial.xlsx')
        gerada = None
        anterior = raiz / PASTA_DIAG / '_Análise das consultas' / '_base' / 'modelo_oficial' / nome0
        if anterior.is_file():                    # mesma emissão: mantém a data (materialização idempotente)
            from contextlib import closing
            from openpyxl import load_workbook
            try:
                with closing(load_workbook(anterior, read_only=True)) as wb:
                    gerada = {r[0]: r[1] for r in wb['Identificação'].values if len(r) >= 2}.get('gerada_em')
            except Exception:                     # noqa: BLE001
                gerada = None
        trocas = {'Oportunidades e Riscos': {'B1': razao, 'B2': val.get('cnpj') or PENDENTE},
                  'Identificação': {'B2': val.get('trabalho_id') or f'{PENDENTE}: emitir a planilha no sistema do Pool',
                                    'B3': val.get('cnpj') or PENDENTE, 'B4': razao, 'B5': num,
                                    'B6': gerada or datetime.datetime.now(datetime.timezone.utc)
                                    .isoformat(timespec='milliseconds').replace('+00:00', 'Z')}}
        if not val.get('trabalho_id'):
            pend.append('trabalho_id do sistema do Pool: a planilha foi montada no modelo oficial central; antes do '
                        'upload no app, emitir a planilha do projeto no sistema do Pool (ou copiar o trabalho_id)')
        if not val.get('numero_projeto'):
            pend.append('número do projeto: a pasta do cliente não termina em " - NNN"')
        nome = f'Projeto {num} - {razao} - Planilha de Cálculo das Oportunidades e Riscos - modelo oficial.xlsx'
    else:
        trocas = {'Sumário Executivo': {'B1': razao, 'B2': f'CNPJ {val.get("cnpj") or PENDENTE}',
                                        'B3': f'Atividade (CNAE): {val.get("cnae") or "—"}'}}
        if not val.get('cnae'):
            pend.append('CNAE: não achado no cabeçalho das consultas (preencher B3 do Sumário pelo cadastro)')
        nome = f'Sumário Executivo - {razao}.xlsm'
    nome = re.sub(r'[\\/:*?"<>|]', '', nome)
    dest = raiz / PASTA_DIAG / '_Análise das consultas' / '_base' / 'modelo_oficial' / nome
    for velho in (dest.parent.glob('*') if dest.parent.is_dir() else []):
        if velho.name != dest.name and velho.is_file():
            velho.unlink()                        # pasta da skill: só o modelo vigente
    _trocar(central, dest, trocas, rodape=(PENDENTE, razao))
    return {'origem': 'oficial_central', 'escritorio': ESCRITORIOS[esc]['nome'], 'chave_escritorio': esc,
            'formato': m['formato'], 'arquivo': str(dest), 'versao_central': man.get('versao'),
            'sha256_central': m['sha256'], 'sha256': _sha(dest), 'evidencias_identidade': ev, 'pendencias': pend}


def resolver(cliente, gravar: bool = True) -> dict:
    """{'formato','arquivo','origem','escritorio',...}; formato None quando não há evidência para escolher."""
    raiz = Path(cliente)
    pool, sk = _candidatos_cliente(raiz)
    esc = escritorio(raiz)
    r = None
    pool_cliente = None
    for p in pool:
        if formato_do_arquivo(p) != 'Pool':
            continue
        if _pool_utilizavel(p):
            r = {'origem': 'pasta_do_cliente', 'formato': 'Pool', 'arquivo': str(p)}
            break
        pool_cliente = pool_cliente or p
    if r is None:
        for p in sk:
            if formato_do_arquivo(p) == 'SK':
                r = {'origem': 'pasta_do_cliente', 'formato': 'SK', 'arquivo': str(p)}
                break
    if r is None:
        if esc.get('escritorio'):                 # sempre do central (determinístico e barato): identidade atualizada
            r = materializar(raiz, esc['escritorio'], pool_cliente)
        else:
            r = {'origem': None, 'formato': None, 'arquivo': None,
                 'motivo': 'modelo do Sumário ausente na pasta do cliente e escritório sem evidência: '
                           + (esc.get('motivo') or ''),
                 'pendencias': ['identificar o escritório responsável pelo cliente (contrato ou pasta do escritório)']}
    r['escritorio_evidencias'] = esc.get('evidencias') or []
    if esc.get('conflito'):
        r['conflito_escritorio'] = esc['conflito']
    if r.get('origem') == 'pasta_do_cliente' and esc.get('escritorio'):
        r['escritorio'] = ESCRITORIOS[esc['escritorio']]['nome']
    if gravar:
        p = _registro(raiz)
        p.parent.mkdir(parents=True, exist_ok=True)
        novo = json.dumps(r, ensure_ascii=False, indent=1)
        # 2.3.16: só regrava com conteúdo novo (a data do arquivo entra na chave do cache do testar)
        if not (p.is_file() and p.read_text(encoding='utf-8') == novo):
            p.write_text(novo, encoding='utf-8')
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    for c in ('escritorio', 'resolver'):
        sub.add_parser(c).add_argument('cliente')
    sub.add_parser('conferir-central')
    at = sub.add_parser('atualizar')
    for e in ESCRITORIOS:
        at.add_argument(f'--{e}')
    at.add_argument('--versao')
    a = ap.parse_args()
    if a.cmd == 'escritorio':
        out = escritorio(a.cliente)
    elif a.cmd == 'resolver':
        out = resolver(a.cliente)
    elif a.cmd == 'conferir-central':
        out = conferir_central()
        print(json.dumps(out, ensure_ascii=False, indent=1))
        sys.exit(1 if out else 0)
    else:
        out = atualizar({e: getattr(a, e) for e in ESCRITORIOS if getattr(a, e)}, a.versao)
    print(json.dumps(out, ensure_ascii=False, indent=1))
