"""Memória de cálculo reproduzível do achado (2.3.14; reprovação da caso de referência e cotejo da CLIENTE_910 119, 28/11/2026).

Três provas distintas, nesta ordem:
  1. existência  — as linhas do acervo (o registrar já confere que vêm da consulta, sem alteração);
  2. memória     — como o valor se forma, linha a linha, até o número apresentado (este módulo);
  3. recuperável — quanto pode ser monetizado: líquido do que já foi escriturado, pago, pedido ou compensado, dentro do
                   teto da origem (este módulo e `teto_recuperacao.py`).

Uma memória pode estar matematicamente certa e partir de premissa jurídica errada: este módulo prova a conta, não o
direito. A elegibilidade é da frente e da auditoria independente (92 e 96).

Contrato (`calculo.memoria` no `ctx.registrar`; references/contratos.md, seção 2.1):

    "memoria": {
      "colunas":    {"<coluna derivada>": "<expressão>"},       # toda coluna do valor que não vem pronta da fonte
      "parametros": {"<nome>": {"valor": 0.8448, "tipo": "dado_da_empresa|norma|parametro_setorial",
                                "fonte": "<arquivo do acervo>", "como": "<como foi medido>"}},
      "origem":     {"<coluna do papel AP_>": {"tipo": "linha|soma|documento", "fonte": "<arquivo>", ...}},
      "aproveitamento": [{"tipo": "escriturado|apropriado|pago|pedido|ressarcido|compensado", "descricao": "...",
                          "fonte": "<arquivo>", "valor": 123.45, "competencias": ["2024-12"]}],
      "cruzamento_efd": {"nat_bc_cred": ["04"], "F100": {"tratamento": "deduzido|nao_relacionado", "motivo": "..."}},
      "recuperacao": {"natureza": "<NATUREZAS>", "tributo": "PIS/COFINS|IRPJ|...", "pago_coluna": "...", ...},
      "controles":  [{"descricao": "...", "fonte": "<arquivo>", "valor": 1.0, "compara": "base|bruto|liquido",
                      "relacao": "<=|=|>="}]
    }

Expressão: colunas entre colchetes ([Vlr Item]), parâmetros entre chaves ({fator}), números com ponto, texto entre
aspas, + - * / ^, comparações (= <> < > <= >=) e as funções SE/IF, MIN, MAX, ARRED/ROUND, ABS, E/AND, OU/OR, NAO/NOT.
A mesma árvore é avaliada em Python (reprodução) e escrita como fórmula de Excel (memória entregue).

A pasta `<id>_memoria.xlsx` tem uma aba `Memoria` autocontida: as fórmulas só referenciam células da própria aba. As
linhas 1 a 6 seguem o leiaute da aba de evidência do Sumário (C6 = valor líquido, por fórmula), para o montador copiar
a aba inteira. `avaliar_pasta` recalcula as fórmulas gravadas, sem confiar em valor em cache: é a conferência que o
aceite, o 96 e o 98 usam.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from arquivos_producao import fonte as fonte_cliente

CENT = 0.01
NATUREZAS_RECUPERACAO = ('repeticao_indebito', 'credito_escritural', 'ressarcimento', 'saldo_negativo', 'compensacao',
                         'reducao_debito', 'economia_futura', 'realizacao_condicionada')
# só estas dependem de pagamento anterior: o teto de caixa (Σ pedido ≤ Σ pago) vale para elas e para nenhuma outra
NATUREZAS_COM_PAGAMENTO = ('repeticao_indebito', 'compensacao')
TIPOS_APROVEITAMENTO = ('escriturado', 'apropriado', 'pago', 'pedido', 'ressarcido', 'compensado')
TIPOS_PARAMETRO = ('dado_da_empresa', 'norma', 'parametro_setorial')
TIPOS_ORIGEM = ('linha', 'soma', 'documento')
TRATAMENTOS_EFD = ('deduzido', 'nao_relacionado')
LIMITE_ORIGEM_DOCUMENTO = 50          # valor lido à mão de documento: aceitável para poucas linhas, não para um universo
LINHAS_MAX_PASTA = 20000              # acima disso a pasta não vai à evidência do Sumário (fica no pacote)


class ErroExpressao(ValueError):
    pass


# ----------------------------------------------------------------------------------------------------- expressões

_TOKEN = re.compile(r'\s*(?:\[(?P<col>[^\]]+)\]|\{(?P<par>[A-Za-z_][A-Za-z0-9_]*)\}|"(?P<str>[^"]*)"'
                    r'|(?P<num>\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|(?P<op><=|>=|<>|[-+*/^(),=<>])'
                    r'|(?P<nome>[A-Za-z_][A-Za-z0-9_]*))')
FUNCOES = {'SE': 'IF', 'IF': 'IF', 'MIN': 'MIN', 'MAX': 'MAX', 'ARRED': 'ROUND', 'ROUND': 'ROUND', 'ABS': 'ABS',
           'E': 'AND', 'AND': 'AND', 'OU': 'OR', 'OR': 'OR', 'NAO': 'NOT', 'NOT': 'NOT'}
_PREC = {'=': 1, '<>': 1, '<': 1, '>': 1, '<=': 1, '>=': 1, '+': 2, '-': 2, '*': 3, '/': 3, '^': 4}


def _tokens(txt):
    pos, out = 0, []
    txt = str(txt)
    while pos < len(txt):
        m = _TOKEN.match(txt, pos)
        if not m or m.end() == pos:
            if txt[pos:].strip() == '':
                break
            raise ErroExpressao(f'símbolo não reconhecido em "{txt[pos:pos + 20]}"')
        pos = m.end()
        k = m.lastgroup
        out.append((k, m.group(k)))
    return out


class _Parser:
    def __init__(self, txt):
        self.t = _tokens(txt)
        self.i = 0
        if not self.t:
            raise ErroExpressao('expressão vazia')

    def ver(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def tomar(self, op=None):
        k, v = self.ver()
        if op is not None and v != op:
            raise ErroExpressao(f'esperado "{op}", encontrado "{v}"')
        self.i += 1
        return k, v

    def expr(self, prec=0):
        esq = self.unario()
        while True:
            k, v = self.ver()
            if k != 'op' or v not in _PREC or _PREC[v] <= prec:
                return esq
            p = _PREC[v]
            self.tomar()
            dir_ = self.expr(p - 1 if v == '^' else p)
            esq = ('bin', v, esq, dir_)

    def unario(self):
        k, v = self.ver()
        if k == 'op' and v == '-':
            self.tomar()
            return ('neg', self.unario())
        if k == 'op' and v == '+':
            self.tomar()
            return self.unario()
        return self.primario()

    def primario(self):
        k, v = self.tomar()
        if k == 'num':
            return ('num', float(v))
        if k == 'str':
            return ('str', v)
        if k == 'col':
            return ('col', v.strip())
        if k == 'par':
            return ('par', v)
        if k == 'nome':
            nome = v.upper()
            if nome not in FUNCOES:
                raise ErroExpressao(f'função "{v}" não aceita; use {sorted(set(FUNCOES))}')
            self.tomar('(')
            args = []
            if self.ver()[1] != ')':
                args.append(self.expr())
                while self.ver()[1] == ',':
                    self.tomar()
                    args.append(self.expr())
            self.tomar(')')
            return ('fn', FUNCOES[nome], args)
        if k == 'op' and v == '(':
            e = self.expr()
            self.tomar(')')
            return e
        raise ErroExpressao(f'termo inesperado "{v}"')


def analisar(txt):
    p = _Parser(txt)
    arv = p.expr()
    if p.i != len(p.t):
        raise ErroExpressao(f'sobra na expressão a partir de "{p.t[p.i][1]}"')
    return arv


def referencias(arv, tipo):
    if arv[0] == tipo:
        return {arv[1]}
    if arv[0] == 'bin':
        return referencias(arv[2], tipo) | referencias(arv[3], tipo)
    if arv[0] == 'neg':
        return referencias(arv[1], tipo)
    if arv[0] == 'fn':
        return set().union(*[referencias(a, tipo) for a in arv[2]]) if arv[2] else set()
    return set()


def _num(v):
    if v is None or v == '':
        return 0.0
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return 0.0 if isinstance(v, float) and math.isnan(v) else float(v)
    if isinstance(v, Decimal):
        return float(v)
    s = str(v).strip()
    try:
        return float(s)
    except ValueError:
        raise ErroExpressao(f'valor não numérico "{s[:30]}" em operação aritmética')


def _cmp(op, a, b):
    """Comparação como o Excel: texto × texto sem diferenciar maiúscula; vazio vale "" contra texto e 0 contra número;
    texto contra número nunca é igual e o texto é sempre maior (o CST "50" gravado como texto não é igual a 50)."""
    ta, tb = isinstance(a, str), isinstance(b, str)
    if a is None:
        a = '' if tb else 0.0
    if b is None:
        b = '' if ta else 0.0
    ta, tb = isinstance(a, str), isinstance(b, str)
    if ta and tb:
        a, b = a.upper(), b.upper()
    elif ta or tb:
        a, b = (1, 0) if ta else (0, 1)     # posição de tipo: número < texto
    else:
        a, b = _num(a), _num(b)
    return {'=': a == b, '<>': a != b, '<': a < b, '>': a > b, '<=': a <= b, '>=': a >= b}[op]


def _arred(x, n=0):
    # Como o Excel: o número com 15 dígitos significativos, meio para longe do zero. Pela repr, 7,3 × 0,35
    # (2,5549999999999997) daria 2,55 e o Excel dá 2,56; aceite e montagem discordavam (P1-26, caso de referência 98).
    q = Decimal(1).scaleb(-int(_num(n)))
    return float(Decimal(format(float(_num(x)), '.15g')).quantize(q, rounding='ROUND_HALF_UP'))


def avaliar(arv, linha, params):
    t = arv[0]
    if t == 'num':
        return arv[1]
    if t == 'str':
        return arv[1]
    if t == 'col':
        v = linha.get(arv[1])
        if isinstance(v, float) and math.isnan(v):
            return None
        return v
    if t == 'par':
        return params[arv[1]]
    if t == 'neg':
        return -_num(avaliar(arv[1], linha, params))
    if t == 'bin':
        op = arv[1]
        a, b = avaliar(arv[2], linha, params), avaliar(arv[3], linha, params)
        if op in ('=', '<>', '<', '>', '<=', '>='):
            return _cmp(op, a, b)
        a, b = _num(a), _num(b)
        if op == '+':
            return a + b
        if op == '-':
            return a - b
        if op == '*':
            return a * b
        if op == '/':
            if b == 0:
                raise ErroExpressao('divisão por zero')
            return a / b
        if op == '^':
            return a ** b
    if t == 'fn':
        f, args = arv[1], arv[2]
        if f == 'IF':
            if len(args) not in (2, 3):
                raise ErroExpressao('SE(condição; se verdadeiro; se falso)')
            c = avaliar(args[0], linha, params)
            if c if isinstance(c, bool) else _num(c) != 0:
                return avaliar(args[1], linha, params)
            return avaliar(args[2], linha, params) if len(args) == 3 else False
        vals = [avaliar(a, linha, params) for a in args]
        if f in ('MIN', 'MAX'):
            # como o Excel: célula vazia e texto referenciados são ignorados; sem número, o resultado é 0
            nums = [_num(v) for v, a in zip(vals, args) if not (a[0] == 'col' and (v is None or isinstance(v, str)))]
            return (min(nums) if f == 'MIN' else max(nums)) if nums else 0.0
        if f == 'ROUND':
            return _arred(*vals)
        if f == 'ABS':
            return abs(_num(vals[0]))
        if f == 'AND':
            return all(bool(v) for v in vals)
        if f == 'OR':
            return any(bool(v) for v in vals)
        if f == 'NOT':
            return not bool(vals[0])
    raise ErroExpressao(f'nó desconhecido {t}')


def _excel_num(v):
    if float(v).is_integer():
        return str(int(v))
    return repr(float(v))


def excel(arv, colref, parref):
    """Fórmula de Excel (sem o "="): colref(nome) → referência da célula da linha; parref(nome) → célula absoluta."""
    t = arv[0]
    if t == 'num':
        return _excel_num(arv[1])
    if t == 'str':
        return '"' + arv[1].replace('"', '""') + '"'
    if t == 'col':
        return colref(arv[1])
    if t == 'par':
        return parref(arv[1])
    if t == 'neg':
        return f'(-{excel(arv[1], colref, parref)})'
    if t == 'bin':
        return f'({excel(arv[2], colref, parref)}{arv[1]}{excel(arv[3], colref, parref)})'
    if t == 'fn':
        return f'{arv[1]}(' + ','.join(excel(a, colref, parref) for a in arv[2]) + ')'
    raise ErroExpressao(f'nó desconhecido {t}')


# ------------------------------------------------------------------------------------------- leitura de fonte (origem)

def _chave(v):
    """Normaliza chave de junção: data → AAAA-MM-DD; número inteiro → sem ".0"; texto → aparado."""
    if v is None:
        return ''
    if isinstance(v, float) and math.isnan(v):
        return ''
    if hasattr(v, 'to_pydatetime'):
        v = v.to_pydatetime()
    if isinstance(v, datetime):
        return v.date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def ler_fonte(raiz, arquivo, aba=None, registro=None):
    """DataFrame de um arquivo do acervo: parquet, csv, xlsx/xlsm (aba indicada, 'Base' ou a primeira) ou json
    (lista de objetos, ou a lista em `registro`)."""
    import pandas as pd
    import metricas as MET
    p = fonte_cliente(raiz, arquivo)
    if not p.is_file():
        raise FileNotFoundError(f'fonte inexistente: {arquivo}')
    # 2.3.16 (perf, 112: 501 de 553 s do testar da frente 14 relendo 79 MB e 43 MB pelo openpyxl a cada aceite): a fonte
    # lida fica em cache por assinatura do conteúdo (sha256 do arquivo), em memória e em _base/cache_fontes; arquivo
    # mudado = assinatura nova = leitura nova
    sig = _assinatura_fonte(p, aba, registro)
    if sig in _CACHE_FONTES:
        MET.registrar('leitura_fonte', arquivo=p.name, cache='hit_memoria', segundos=0)
        return _CACHE_FONTES[sig]
    disco = _dir_cache(raiz) / f'{sig}.pkl'
    if disco.is_file():
        import pickle
        with MET.medir('leitura_fonte', arquivo=p.name, cache='hit_disco'):
            with open(disco, 'rb') as f:
                df = pickle.load(f)
        _CACHE_FONTES[sig] = df
        return df
    with MET.medir('leitura_fonte', arquivo=p.name, cache='miss'):
        df = _ler_fonte(p, aba, registro)
    _gravar_cache(disco, df)
    _CACHE_FONTES[sig] = df
    return df


_CACHE_FONTES = {}
_CACHE_MAPAS = {}
VERSAO_CACHE_FONTES = '1'


_SIG = {}


def _assinatura_fonte(p: Path, aba=None, registro=None) -> str:
    """sha256 do conteúdo (não só data e tamanho: cópia com data antiga não engana o cache); calculada uma vez por
    processo enquanto o arquivo não muda de tamanho nem de data."""
    st = p.stat()
    k = (str(p), st.st_size, st.st_mtime_ns, aba, registro)
    if k in _SIG:
        return _SIG[k]
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    _SIG[k] = hashlib.sha256(f'{VERSAO_CACHE_FONTES}|{h.hexdigest()}|{aba}|{registro}'.encode('utf-8')).hexdigest()[:40]
    return _SIG[k]


def _dir_cache(raiz) -> Path:
    return Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'cache_fontes'


def _gravar_cache(arq: Path, obj):
    import pickle
    import uuid
    try:
        arq.parent.mkdir(parents=True, exist_ok=True)
        tmp = arq.with_suffix('.' + uuid.uuid4().hex + '.tmp')
        with open(tmp, 'wb') as f:
            pickle.dump(obj, f)
        tmp.replace(arq)
    except OSError:
        pass                                   # cache é otimização: falha de gravação não muda o resultado


def _ler_fonte(p, aba=None, registro=None):
    import pandas as pd
    suf = p.suffix.lower()
    if suf == '.parquet':
        return pd.read_parquet(p)
    if suf == '.csv':
        txt = p.read_text(encoding='utf-8-sig')
        sep = ';' if txt[:4000].count(';') >= txt[:4000].count(',') else ','
        import io
        return pd.read_csv(io.StringIO(txt), sep=sep, dtype=str)
    if suf in ('.xlsx', '.xlsm'):
        import openpyxl
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        try:
            nome = aba or ('Base' if 'Base' in wb.sheetnames else wb.sheetnames[0])
            ws = wb[nome]
            ws.reset_dimensions()
            it = ws.iter_rows(values_only=True)
            cab = [str(c) if c is not None else f'_col{i}' for i, c in enumerate(next(it))]
            return pd.DataFrame([tuple(r)[:len(cab)] + (None,) * (len(cab) - len(r)) for r in it], columns=cab)
        finally:
            wb.close()
    if suf == '.json':
        d = json.loads(p.read_text(encoding='utf-8'))
        if registro:
            for parte in str(registro).split('.'):
                d = d[parte]
        if isinstance(d, dict):
            d = next((v for v in d.values() if isinstance(v, list)), [])
        return pd.DataFrame(d)
    raise ValueError(f'formato de fonte não lido: {p.suffix}')


def conferir_origem(raiz, coluna, decl, linhas, data_analise=None):
    """Confere, linha a linha, que a coluna do papel de trabalho sai da fonte declarada. Devolve (problemas, resumo)."""
    import pandas as pd
    problemas = []
    if not isinstance(decl, dict) or decl.get('tipo') not in TIPOS_ORIGEM or not decl.get('fonte'):
        return [f'origem de [{coluna}] exige {{"tipo": {"|".join(TIPOS_ORIGEM)}, "fonte": <arquivo do acervo>, ...}}'], {}
    tipo = decl['tipo']
    fonte = decl['fonte']
    try:
        p_fonte = fonte_cliente(raiz, fonte, sha256=decl.get('sha256'))
    except (OSError, ValueError) as erro:
        return [f'origem de [{coluna}]: {erro}'], {}
    if tipo == 'documento':
        p = p_fonte
        if not p.is_file():
            return [f'origem de [{coluna}]: documento inexistente {fonte}'], {}
        if not str(decl.get('localizador') or '').strip():
            return [f'origem de [{coluna}]: documento sem localizador (página, campo ou aba onde o valor está)'], {}
        if len(linhas) > LIMITE_ORIGEM_DOCUMENTO:
            return [f'origem de [{coluna}]: {len(linhas)} linhas lidas à mão de documento; acima de '
                    f'{LIMITE_ORIGEM_DOCUMENTO} o valor tem de vir de fonte tabular conferível (tipo "linha" ou "soma")'], {}
        return [], {'tipo': tipo, 'fonte': fonte, 'conferidas': 0, 'manual': len(linhas)}
    try:
        df = ler_fonte(raiz, p_fonte, decl.get('aba'), decl.get('registro'))
    except (OSError, ValueError, KeyError) as erro:
        return [f'origem de [{coluna}]: {erro}'], {}
    campo = decl.get('campo')
    chave = decl.get('chave') or {}
    if not campo or campo not in df.columns:
        return [f'origem de [{coluna}]: campo "{campo}" não está na fonte {fonte} (colunas: {", ".join(map(str, list(df.columns)[:15]))})'], {}
    if not isinstance(chave, dict) or not chave:
        return [f'origem de [{coluna}]: "chave" = {{<coluna do papel>: <coluna da fonte>}} para casar as linhas'], {}
    faltam = [c for c in chave if c not in linhas.columns] + [f for f in chave.values() if f not in df.columns]
    if faltam:
        return [f'origem de [{coluna}]: colunas da chave ausentes: {faltam}'], {}
    # o mapa chave → valor (filtro aplicado) também fica em cache pela assinatura da fonte e da declaração
    k_mapa = hashlib.sha256((_assinatura_fonte(p_fonte, decl.get('aba'), decl.get('registro')) + json.dumps(
        [tipo, campo, chave, decl.get('filtro')], ensure_ascii=False, sort_keys=True)).encode('utf-8')).hexdigest()[:40]
    disco_mapa = _dir_cache(raiz) / f'mapa_{k_mapa}.pkl'
    mapa = _CACHE_MAPAS.get(k_mapa)
    if mapa is None and disco_mapa.is_file():
        import pickle
        try:
            with open(disco_mapa, 'rb') as f:
                mapa = pickle.load(f)
        except (OSError, ValueError, EOFError, pickle.UnpicklingError):
            mapa = None
    if mapa is None:
        if decl.get('filtro'):
            try:
                arv = analisar(decl['filtro'])
                df = df[[bool(avaliar(arv, r, {})) for r in df.to_dict('records')]]
            except ErroExpressao as erro:
                return [f'origem de [{coluna}]: filtro inválido: {erro}'], {}
        df = df.copy()
        df['_k'] = ['|'.join(_chave(r[f]) for f in chave.values()) for r in df.to_dict('records')]
        vals = pd.to_numeric(df[campo], errors='coerce').fillna(0)
        if tipo == 'linha':
            dup = df['_k'][df['_k'].duplicated()]
            if len(dup):
                return [f'origem de [{coluna}]: a chave {list(chave.values())} não é única na fonte ({len(dup)} repetidas, '
                        f'ex. {dup.iloc[0]}); use tipo "soma" ou uma chave mais fina'], {}
            mapa = dict(zip(df['_k'], vals))
        else:
            mapa = vals.groupby(df['_k']).sum().to_dict()
        _gravar_cache(disco_mapa, mapa)
    _CACHE_MAPAS[k_mapa] = mapa
    divergentes, ausentes, n = [], [], 0
    for r in linhas.to_dict('records'):
        k = '|'.join(_chave(r[c]) for c in chave)
        n += 1
        if k not in mapa:
            ausentes.append(k)
            continue
        v = _num(r.get(coluna))
        if abs(v - float(mapa[k])) > CENT:
            divergentes.append((k, v, float(mapa[k])))
    if ausentes:
        problemas.append(f'origem de [{coluna}]: {len(ausentes)} linha(s) sem correspondente na fonte {fonte} '
                         f'(ex. chave {ausentes[0]})')
    if divergentes:
        k, v, f = divergentes[0]
        problemas.append(f'origem de [{coluna}]: {len(divergentes)} linha(s) com valor diferente da fonte {fonte} '
                         f'(ex. chave {k}: papel {v:,.2f}, fonte {f:,.2f})')
    return problemas, {'tipo': tipo, 'fonte': fonte, 'campo': campo, 'chave': chave, 'conferidas': n - len(ausentes) - len(divergentes),
                       'linhas': n, 'filtro': decl.get('filtro')}


# --------------------------------------------------------------------------------------------- cruzamento EFD-Contrib

def cruzamento_efd(base_sped, competencias, nat=None, chaves=None, participantes=None):
    """Créditos tomados no F100/F120/F130 que podem ser os do achado: todo crédito escriturado a partir da primeira
    competência do achado, porque o extemporâneo entra num mês posterior com a data da operação desse mês (o F100 de
    12/2024 da 112 trouxe energia, locação e fretes de 2022 a 2024 com DT_OPER em 12/2024). Devolve {registro: {base,
    credito, por_natureza, por_conta, linhas}} só com os registros que têm valor."""
    import pandas as pd
    out = {}
    comps = set(competencias or [])
    if not comps:
        return out
    for reg in ('F100', 'F120', 'F130'):
        p = Path(base_sped) / f'{reg}.parquet'
        if not p.is_file():
            continue
        try:
            d = pd.read_parquet(p)
        except (OSError, ValueError):
            continue
        if d.empty or 'competencia' not in d.columns:
            continue
        sel = d['competencia'].astype(str) >= min(comps)
        if 'DT_OPER' in d.columns:
            dt = pd.to_datetime(d['DT_OPER'], errors='coerce').dt.strftime('%Y-%m')
            sel = sel | dt.isin(comps)
        if reg == 'F100' and 'IND_OPER' in d.columns:
            sel = sel & (d['IND_OPER'].astype(str).str.strip() == '0')
        if 'CST_PIS' in d.columns:
            cst = pd.to_numeric(d['CST_PIS'], errors='coerce')
            sel = sel & cst.between(50, 66)
        if nat and 'NAT_BC_CRED' in d.columns:
            sel = sel & d['NAT_BC_CRED'].astype(str).str.zfill(2).isin({str(x).zfill(2) for x in nat})
        x = d[sel]
        if x.empty:
            continue
        col = 'VL_BC_PIS' if 'VL_BC_PIS' in x.columns else next((c for c in x.columns if str(c).startswith('VL_')), None)
        v = pd.to_numeric(x[col], errors='coerce').fillna(0) if col else pd.Series(0, index=x.index)
        cred = (pd.to_numeric(x.get('VL_PIS', 0), errors='coerce').fillna(0)
                + pd.to_numeric(x.get('VL_COFINS', 0), errors='coerce').fillna(0)) if 'VL_PIS' in x.columns else v * 0
        out[reg] = {'base': round(float(v.sum()), 2), 'credito': round(float(cred.sum()), 2), 'linhas': int(len(x)),
                    'por_natureza': {str(k): round(float(s), 2) for k, s in v.groupby(x.get('NAT_BC_CRED', '')).sum().items()} if 'NAT_BC_CRED' in x.columns else {},
                    'por_conta': {str(k): round(float(s), 2) for k, s in v.groupby(x['COD_CTA']).sum().sort_values(ascending=False).head(8).items()} if 'COD_CTA' in x.columns else {},
                    'competencias_registro': sorted(set(x['competencia'].astype(str)))[:12]}
    # demais registros de crédito (C170, C191, C501, D101, A170), pelo módulo único creditos_escriturados (29/11/2026,
    # regressão caso de referência: energia, frete e depreciação creditados como item do C170). Só com filtro de relevância
    # (natureza declarada ou chave/participante das linhas do achado): sem ele, todo crédito de mercadoria viraria ruído.
    if nat or chaves or participantes:
        try:
            import creditos_escriturados as CE
            extra = CE.cruzar(base_sped, sorted(comps), nat=nat, chaves=chaves, participantes=participantes)
        except Exception:          # noqa: BLE001 - registro ausente ou layout antigo não derruba a memória
            extra = {}
        for reg, info in extra.items():
            if reg not in out and info.get('credito', 0) > 0:
                out[reg] = info
    return out


_RX_CONTA = re.compile(r'^(cod[_ .]?cta|conta|conta cont[aá]bil|c[oó]d(igo)?\.? ?(da )?conta( cont[aá]bil)?)$', re.I)
_RX_DC = re.compile(r'^(ind[_ ]?dc|d/c|natureza do lan[cç]amento|deb(ito)?/cred(ito)?)$', re.I)
_PLANO = {}


def _plano_contas(ecd):
    """{conta: {ano: descrição}} do I050 da ECD (cache por arquivo)."""
    p = Path(ecd) / 'I050.parquet'
    if p in _PLANO:
        return _PLANO[p]
    out = {}
    if p.is_file():
        try:
            import pandas as pd
            d = pd.read_parquet(p, columns=['competencia', 'COD_CTA', 'CTA'])
            for r in d.itertuples(index=False):
                out.setdefault(str(r.COD_CTA).strip(), {})[str(r.competencia)[:4]] = str(r.CTA).strip()
        except (OSError, ValueError, KeyError):
            out = {}
    _PLANO[p] = out
    return out


def contabeis(linhas, original, calculo, tipo, mem, ecd):
    """Regras gerais tiradas da revisão crítica da caso de referência (não conclusões do cliente):
    - conta com outro sentido em outro exercício (a 421020034 era pedágio até 2023 e multa de trânsito em 2024-2025);
    - multa não gera crédito de PIS/COFINS;
    - lançamento contábil somado pelos débitos sem os estornos (créditos) da mesma conta no mesmo mês."""
    import pandas as pd
    out = []
    col_conta = next((c for c in linhas.columns if _RX_CONTA.match(str(c).strip())), None)
    verif = mem.get('contas_verificadas') if isinstance(mem.get('contas_verificadas'), dict) else {}
    just = mem.get('justificativas') if isinstance(mem.get('justificativas'), dict) else {}
    plano = _plano_contas(ecd) if col_conta else {}
    if col_conta and plano and '_competencia' in linhas.columns:
        anos_achado = sorted({str(c)[:4] for c in linhas['_competencia']})
        for conta in sorted({str(x).strip() for x in linhas[col_conta].dropna()}):
            desc = plano.get(conta) or {}
            nomes = {a: d for a, d in desc.items() if a in anos_achado or not anos_achado}
            if len({re.sub(r'\W+', ' ', d.upper()).strip() for d in nomes.values()}) > 1 and \
                    len(str(verif.get(conta) or '').strip()) < 30:
                out.append(('CONTA_SENTIDO_DIFERENTE',
                            f'a conta {conta} muda de descrição entre os exercícios do achado '
                            f'({"; ".join(f"{a}: {d}" for a, d in sorted(nomes.items()))}): classifique os lançamentos pela '
                            'natureza de cada exercício e declare memoria.contas_verificadas["' + conta + '"] com o critério'))
    if credito_pis_cofins(calculo, tipo) and not str(just.get('multa') or '').strip():
        textos = [c for c in linhas.columns if linhas[c].dtype == object and not str(c).startswith('_')]
        n = 0
        for c in textos:
            n += int(linhas[c].astype(str).str.contains(r'\bMULTA', case=False, regex=True, na=False).sum())
        if col_conta and plano:
            comps = linhas['_competencia'] if '_competencia' in linhas.columns else [''] * len(linhas)
            for x, comp in zip(linhas[col_conta], comps):
                desc = (plano.get(str(x).strip()) or {}).get(str(comp)[:4]) or ''
                n += int('MULTA' in desc.upper())
        if n:
            out.append(('CREDITO_SOBRE_MULTA', f'{n} linha(s) do crédito citam multa (histórico, descrição ou conta): multa não é '
                        'insumo nem despesa que gera crédito; exclua com motivo ou declare memoria.justificativas.multa'))
    col_dc = next((c for c in original.columns if _RX_DC.match(str(c).strip())), None)
    col_v = calculo.get('valor_coluna') or calculo.get('base_coluna')
    if col_dc and col_conta and col_v in original.columns and col_v in linhas.columns and '_competencia' in original.columns:
        o = original[[col_conta, col_dc, col_v, '_competencia']].copy()
        o['_s'] = pd.to_numeric(o[col_v], errors='coerce').fillna(0) * o[col_dc].astype(str).str.upper().str[:1].map({'D': 1, 'C': -1}).fillna(0)
        chaves = set(zip(linhas[col_conta].astype(str), linhas['_competencia'].astype(str)))
        o = o[[k in chaves for k in zip(o[col_conta].astype(str), o['_competencia'].astype(str))]]
        liquido = max(float(o['_s'].sum()), 0.0) if tipo == 'Oportunidade' else abs(float(o['_s'].sum()))
        incluido = float(pd.to_numeric(linhas[col_v], errors='coerce').fillna(0).sum())
        if incluido - liquido > max(CENT, 0.005 * abs(incluido)) and not str(just.get('estorno') or '').strip():
            out.append(('CONTABIL_SEM_ESTORNO', f'as linhas somam {incluido:,.2f} e o saldo líquido das mesmas contas e meses '
                        f'(débitos menos créditos/estornos) é {liquido:,.2f}: some o líquido, não só os débitos, ou declare '
                        'memoria.justificativas.estorno'))
    return out


# 2.3.16 (P0-08, caso de referência): O13A tinha quadriciclo, Doblò, moto, cimento, notebook, TV e geladeira como máquina
# (R$ 720 mil apresentados, R$ 110,7 mil provados) e O13AE tratava obra em andamento como edificação em uso (R$ 265,7 mil
# apresentados, R$ 8,1 mil provados). O crédito sobre o ativo exige a classe de cada bem na memória.
CLASSES_BEM_COM_CREDITO = ('maquina_producao', 'equipamento_producao', 'veiculo_producao', 'edificacao_producao',
                           'benfeitoria_producao')
CLASSES_BEM_SEM_CREDITO = ('veiculo_administrativo', 'movel_escritorio', 'informatica_administrativa', 'eletrodomestico',
                           'material_consumo', 'obra_em_andamento', 'fora_producao')
_RX_IMOB = re.compile(r'IMOBILIZ|\bATIVO\b|DEPRECIA|EDIFICA|BENFEITORIA|MAQUINA|\bF1[23]0\b|\b(?:24|48) MESES')


def eh_imobilizado(calculo, tipo, fonte_arquivo, apresentacao, linhas) -> bool:
    """Crédito de PIS/COFINS sobre bem do ativo: pela fonte, pela descrição ou pelo CFOP de compra de ativo (x551/x406)."""
    if not credito_pis_cofins(calculo, tipo):
        return False
    import unicodedata
    txt = ' '.join(str(x or '') for x in (fonte_arquivo, calculo.get('descricao'), (apresentacao or {}).get('titulo')))
    txt = unicodedata.normalize('NFKD', txt).encode('ascii', 'ignore').decode().upper()
    if _RX_IMOB.search(txt):
        return True
    col = next((c for c in linhas.columns if 'CFOP' in str(c).upper()), None)
    if col is not None and len(linhas):
        cf = linhas[col].astype(str).str.extract(r'(\d{4})')[0]
        return float(cf.str[1:].isin(['551', '406']).mean()) > 0.5
    return False


def bens(linhas, calculo, tipo, mem, fonte_arquivo, apresentacao) -> list:
    """Crédito sobre o ativo: cada linha com a classe do bem (`memoria.bens.classe_coluna`); classe sem direito ao
    crédito não fica nas linhas (sai por exclusão com motivo); edificação e benfeitoria só depois do início de uso
    (`memoria.bens.inicio_uso_coluna`, AAAA-MM), nunca obra em andamento."""
    if not eh_imobilizado(calculo, tipo, fonte_arquivo, apresentacao, linhas):
        return []
    cfg = mem.get('bens') if isinstance(mem.get('bens'), dict) else {}
    col = cfg.get('classe_coluna')
    classes = CLASSES_BEM_COM_CREDITO + CLASSES_BEM_SEM_CREDITO
    if not col or col not in linhas.columns:
        return [('IMOBILIZADO_SEM_CLASSIFICACAO',
                 'crédito sobre bem do ativo exige a classe de cada bem: coluna no papel de trabalho declarada em '
                 f'memoria.bens.classe_coluna, com um de {list(classes)} por linha (máquina de produção, veículo, móvel, '
                 'informática e obra têm regras distintas)')]
    out = []
    v = linhas[col].astype(str).str.strip()
    sem = int((~v.isin(classes)).sum())
    if sem:
        exemplos = sorted(set(v[~v.isin(classes)]))[:5]
        out.append(('IMOBILIZADO_SEM_CLASSIFICACAO', f'{sem} linha(s) com classe fora da lista em {col} ({exemplos}): use '
                    f'um de {list(classes)}'))
    fora = v.isin(CLASSES_BEM_SEM_CREDITO)
    if int(fora.sum()):
        out.append(('IMOBILIZADO_BEM_SEM_DIREITO', f'{int(fora.sum())} linha(s) de bem sem direito ao crédito '
                    f'({", ".join(sorted(set(v[fora])))}): exclua com motivo (veículo administrativo, móvel, informática, '
                    'eletrodoméstico, material de consumo, obra em andamento e bem fora da produção não dão crédito)'))
    imovel = v.isin(('edificacao_producao', 'benfeitoria_producao'))
    if int(imovel.sum()):
        cu = cfg.get('inicio_uso_coluna')
        if not cu or cu not in linhas.columns:
            out.append(('IMOBILIZADO_OBRA_SEM_INICIO_USO', 'edificação e benfeitoria exigem memoria.bens.inicio_uso_coluna '
                        '(AAAA-MM da conclusão e início de uso): obra em andamento não é edificação em uso'))
        elif '_competencia' in linhas.columns:
            ini = linhas.loc[imovel, cu].astype(str).str.slice(0, 7)
            comp = linhas.loc[imovel, '_competencia'].astype(str).str.slice(0, 7)
            vazio = ~ini.str.match(r'^\d{4}-\d{2}$')
            antes = (~vazio) & (comp < ini)
            if int(vazio.sum()):
                out.append(('IMOBILIZADO_OBRA_SEM_INICIO_USO', f'{int(vazio.sum())} linha(s) de edificação sem início de '
                            f'uso em {cu} (AAAA-MM): sem conclusão da obra, o crédito não começa'))
            if int(antes.sum()):
                out.append(('IMOBILIZADO_CREDITO_ANTES_DO_USO', f'{int(antes.sum())} linha(s) de edificação com crédito em '
                            'competência anterior ao início de uso: obra em andamento não gera crédito (a parcela vincenda '
                            'também não é vencida)'))
    return out


def fonte_ausente(raiz, fonte, exigir_arquivo=False):
    """Fonte que parece arquivo e não existe no acervo; com exigir_arquivo, texto que não é arquivo também falta."""
    f = str(fonte or '').strip()
    if not f:
        return True
    parece = bool(re.search(r'\.(xlsx|xlsm|xls|pdf|json|txt|csv|parquet|xml)\b', f, re.I)) or '/' in f or '\\' in f
    if not parece:
        return exigir_arquivo
    caminho = re.split(r'\s[(#]|#', f)[0].strip()
    try:
        return not fonte_cliente(raiz, caminho).is_file()
    except (OSError, ValueError):
        return True


def credito_pis_cofins(calculo, tipo):
    if tipo != 'Oportunidade':
        return False
    if 'aliquota_pis' in calculo or 'pis_coluna' in calculo:
        return True
    rec = ((calculo.get('memoria') or {}).get('recuperacao') or {}) if isinstance(calculo.get('memoria'), dict) else {}
    return str(rec.get('tributo') or '').upper() in ('PIS', 'COFINS') or bool(rec.get('tributo_coluna'))


# ------------------------------------------------------------------------------------------------- construção

def _ordem(colunas):
    """Ordem de avaliação das derivadas (dependências antes); ciclo é erro."""
    arvs = {}
    for c, txt in colunas.items():
        arvs[c] = analisar(txt)
    feitas, ordem = set(), []

    def visita(c, pilha):
        if c in feitas:
            return
        if c in pilha:
            raise ErroExpressao(f'ciclo entre colunas derivadas: {" → ".join(pilha + [c])}')
        for d in referencias(arvs[c], 'col'):
            if d in arvs:
                visita(d, pilha + [c])
        feitas.add(c)
        ordem.append(c)
    for c in arvs:
        visita(c, [])
    return ordem, arvs


def colunas_do_valor(calculo):
    return [calculo[k] for k in ('valor_coluna', 'base_coluna', 'pis_coluna', 'cofins_coluna') if calculo.get(k)]


def eh_papel_da_frente(arquivo):
    """Papel de trabalho montado pela frente (saidas/NN/papeis/AP_*.xlsx): as colunas foram calculadas fora do motor e
    só valem com origem conferida. O papel das rotinas (_base/papeis/AP_*) é do motor; a consulta do MA é fonte."""
    s = str(arquivo).replace('\\', '/').lower()
    return '/.scratch/diagnostico/saidas/' in s or ('/ap_' in s and '/_base/papeis/' not in s)


def construir(*, id, tipo, calculo, linhas, original, exclusoes, deducoes, valor_bruto, raiz, fonte_arquivo,
              base_sped=None, apresentacao=None, data_analise=None):
    """Monta a memória do achado a partir do que o registrar já tem. Não grava nada; devolve o resumo (vai ao
    achados.json) com `problemas` [(código, mensagem)] e os dados que `gravar_pasta` escreve."""
    mem = calculo.get('memoria') if isinstance(calculo.get('memoria'), dict) else {}
    problemas = []
    resumo = {'declarada': bool(mem), 'papel_da_frente': eh_papel_da_frente(fonte_arquivo), 'colunas': {}, 'parametros': {},
              'origem': {}, 'aproveitamento': [], 'controles': [], 'cruzamento_efd': {}, 'recuperacao': None,
              'consumo': [], 'linhas': int(len(linhas))}
    if calculo.get('memoria') is not None and not isinstance(calculo.get('memoria'), dict):
        problemas.append(('MEMORIA_FORMATO', 'calculo.memoria é objeto {colunas, parametros, origem, aproveitamento, ...}'))
    sem_valor = valor_bruto is None
    # parâmetros
    params = {}
    for nome, p in (mem.get('parametros') or {}).items():
        if not isinstance(p, dict) or isinstance(p.get('valor'), bool) or not isinstance(p.get('valor'), (int, float)):
            problemas.append(('MEMORIA_PARAMETRO_INVALIDO', f'parâmetro {{{nome}}} exige {{"valor": número, "tipo", "fonte", "como"}}'))
            continue
        if p.get('tipo') not in TIPOS_PARAMETRO or not str(p.get('fonte') or '').strip() or not str(p.get('como') or '').strip():
            problemas.append(('MEMORIA_PARAMETRO_SEM_FONTE', f'parâmetro {{{nome}}} = {p.get("valor")} sem tipo ({"|".join(TIPOS_PARAMETRO)}), '
                              'fonte ou "como" (de onde vem e como foi medido)'))
        elif fonte_ausente(raiz, p.get('fonte'), exigir_arquivo=p.get('tipo') == 'dado_da_empresa'):
            problemas.append(('MEMORIA_PARAMETRO_SEM_FONTE', f'parâmetro {{{nome}}}: a fonte "{p.get("fonte")}" não está no acervo '
                              '(dado da empresa vem de arquivo do acervo; norma e parâmetro setorial citam a fonte)'))
        params[nome] = float(p['valor'])
        resumo['parametros'][nome] = {k: p.get(k) for k in ('valor', 'tipo', 'fonte', 'como')}
    # derivadas
    decl_cols = mem.get('colunas') or {}
    if not isinstance(decl_cols, dict):
        problemas.append(('MEMORIA_FORMATO', 'memoria.colunas = {"<coluna>": "<expressão>"}'))
        decl_cols = {}
    try:
        ordem, arvs = _ordem({str(k): str(v) for k, v in decl_cols.items()})
    except ErroExpressao as erro:
        problemas.append(('MEMORIA_FORMULA_INVALIDA', str(erro)))
        ordem, arvs = [], {}
    for c in ordem:
        if not referencias(arvs[c], 'col'):
            problemas.append(('MEMORIA_CONSTANTE', f'[{c}] = "{decl_cols[c]}" não usa nenhuma coluna: valor digitado não é fórmula'))
        faltam_p = referencias(arvs[c], 'par') - set(params)
        if faltam_p:
            problemas.append(('MEMORIA_PARAMETRO_INVALIDO', f'[{c}] usa parâmetro sem declaração: {sorted(faltam_p)}'))
    originais = set(map(str, original.columns))
    papel = resumo['papel_da_frente']
    origem_decl = mem.get('origem') or {}
    fonte_ok = set() if papel else (originais - {'_linha_origem'})
    # o que alimenta o valor
    usadas = colunas_do_valor(calculo)
    pendentes = list(usadas)
    vistas = set()
    entradas = set()
    while pendentes:
        c = pendentes.pop()
        if c in vistas:
            continue
        vistas.add(c)
        if c in arvs:
            pendentes += [d for d in referencias(arvs[c], 'col')]
        elif c in fonte_ok or c in ('_competencia',):
            entradas.add(c)
        elif papel and c in originais:
            entradas.add(c)
            if c not in origem_decl:
                problemas.append(('MEMORIA_ORIGEM_AUSENTE',
                                  f'[{c}] é coluna do papel de trabalho da frente: declare memoria.origem["{c}"] '
                                  '({"tipo": "linha"|"soma", "fonte": <arquivo do acervo>, "campo", "chave"}) ou a '
                                  'fórmula em memoria.colunas; valor calculado fora do motor não é memória'))
        elif c not in originais and c not in linhas.columns:
            problemas.append(('MEMORIA_FORMULA_INVALIDA', f'[{c}] não existe nas linhas nem em memoria.colunas'))
        else:
            problemas.append(('MEMORIA_COLUNA_SEM_FORMULA',
                              f'[{c}] entra no valor e não vem da fonte: declare a fórmula em memoria.colunas '
                              '(extração com valor calculado à parte não é memória de cálculo)'))
    resumo['entradas'] = sorted(entradas)
    if usadas and not (entradas - {'_competencia'}) and not sem_valor:
        problemas.append(('MEMORIA_CONSTANTE', 'o valor não depende de nenhuma coluna da fonte: a memória tem de partir das linhas'))
    # reprodução das derivadas linha a linha
    registros = linhas.to_dict('records')
    calculadas = {c: [] for c in ordem}
    erro_aval = None
    for r in registros:
        for c in ordem:
            try:
                v = avaliar(arvs[c], r, params)
            except (ErroExpressao, KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError) as erro:
                erro_aval = erro_aval or f'[{c}]: {erro}'
                v = None
            calculadas[c].append(v)
            r[c] = v if v is not None else r.get(c)
    if erro_aval:
        problemas.append(('MEMORIA_FORMULA_INVALIDA', f'avaliação falhou em {erro_aval}'))
    for c in ordem:
        resumo['colunas'][c] = decl_cols[c]
        if c in linhas.columns:
            dif = [(i, _num(linhas[c].iloc[i]), _num(v)) for i, v in enumerate(calculadas[c])
                   if v is not None and not isinstance(v, (bool, str)) and abs(_num(linhas[c].iloc[i]) - _num(v)) > CENT]
            if dif:
                i, a, b = dif[0]
                problemas.append(('MEMORIA_DIVERGENTE',
                                  f'[{c}] da memória não reproduz a coluna gravada em {len(dif)} linha(s) (ex. linha de origem '
                                  f'{int(linhas["_linha_origem"].iloc[i])}: gravado {a:,.2f}, fórmula {b:,.2f})'))
    # origem do papel
    if papel:
        for c, d in origem_decl.items():
            if c not in linhas.columns:
                problemas.append(('MEMORIA_ORIGEM_INVALIDA', f'origem declarada para [{c}], que não é coluna do papel'))
                continue
            p, r = conferir_origem(raiz, c, d, linhas, data_analise)
            resumo['origem'][c] = r
            problemas += [('MEMORIA_ORIGEM_INVALIDA', m) for m in p]
    # aproveitamento (já escriturado, pago, pedido, compensado...): sai do líquido, com fonte
    aprov_total = 0.0
    for n, a in enumerate(mem.get('aproveitamento') or [], 1):
        ok = (isinstance(a, dict) and a.get('tipo') in TIPOS_APROVEITAMENTO and str(a.get('descricao') or '').strip()
              and not isinstance(a.get('valor'), bool) and isinstance(a.get('valor'), (int, float)) and a['valor'] >= 0)
        if not ok:
            problemas.append(('APROVEITAMENTO_INVALIDO', f'aproveitamento[{n}] = {{"tipo": {"|".join(TIPOS_APROVEITAMENTO)}, '
                              '"descricao", "fonte", "valor" >= 0, "competencias"}'))
            continue
        if not a.get('fonte') or not fonte_cliente(raiz, a['fonte']).is_file():
            problemas.append(('APROVEITAMENTO_SEM_FONTE', f'aproveitamento[{n}] ({a["descricao"][:60]}) sem fonte existente no acervo: '
                              f'{a.get("fonte")}'))
        aprov_total += float(a['valor'])
        resumo['aproveitamento'].append({k: a.get(k) for k in ('tipo', 'descricao', 'fonte', 'valor', 'competencias')})
    resumo['aproveitado'] = round(aprov_total, 2)
    # controles cruzados com a fonte oficial
    for n, c in enumerate(mem.get('controles') or [], 1):
        if not (isinstance(c, dict) and c.get('descricao') and c.get('fonte') and isinstance(c.get('valor'), (int, float))
                and c.get('compara') in ('base', 'bruto', 'liquido') and c.get('relacao', '=') in ('<=', '=', '>=')):
            problemas.append(('MEMORIA_CONTROLE_INVALIDO', f'controles[{n}] = {{descricao, fonte, valor, compara: base|bruto|liquido, '
                              'relacao: <=|=|>=}'))
            continue
        if fonte_ausente(raiz, c.get('fonte'), exigir_arquivo=True):
            problemas.append(('MEMORIA_CONTROLE_INVALIDO', f'controles[{n}] ({str(c["descricao"])[:50]}): a fonte "{c.get("fonte")}" '
                              'não está no acervo'))
        tol = c.get('tolerancia')
        if tol is not None and (isinstance(tol, bool) or not isinstance(tol, (int, float))
                                or tol > max(1.0, 0.005 * abs(float(c['valor'])))):
            problemas.append(('MEMORIA_CONTROLE_INVALIDO', f'controles[{n}]: tolerância {tol} acima de 0,5% do valor (mínimo R$ 1)'))
        resumo['controles'].append({k: c.get(k) for k in ('descricao', 'fonte', 'valor', 'compara', 'relacao', 'tolerancia')})
    # cruzamento com F100/F120/F130 (crédito de PIS/COFINS como oportunidade)
    if credito_pis_cofins(calculo, tipo) and not sem_valor and base_sped and not (Path(base_sped) / '0000.parquet').is_file():
        problemas.append(('CRUZAMENTO_EFD_PENDENTE', 'EFD-Contribuições não extraída na _base (sped/efd_contrib): o crédito '
                          'não pode ser conciliado com F100/F120/F130; rode a preparação da base'))
    if credito_pis_cofins(calculo, tipo) and not sem_valor and base_sped and '_competencia' in linhas.columns:
        ce = mem.get('cruzamento_efd') or {}
        nat = ce.get('nat_bc_cred') if isinstance(ce, dict) else None
        col_ch = next((k for k in linhas.columns if str(k).upper() in ('CHV_NFE', 'CHAVE', 'CHAVE_NFE', 'CHAVE NF-E')), None)
        chaves = sorted({str(v).strip() for v in linhas[col_ch] if len(str(v).strip()) == 44}) if col_ch else None
        achado = cruzamento_efd(base_sped, sorted(set(linhas['_competencia'])), nat, chaves=chaves or None)
        resumo['cruzamento_efd'] = {'registros': achado, 'declarado': ce if isinstance(ce, dict) else None}
        for reg, info in achado.items():
            d = ce.get(reg) if isinstance(ce, dict) else None
            if not isinstance(d, dict) or d.get('tratamento') not in TRATAMENTOS_EFD:
                problemas.append(('CRUZAMENTO_EFD_PENDENTE',
                                  f'o {reg} tem crédito de PIS/COFINS nas competências deste achado (base R$ {info["base"]:,.2f}, '
                                  f'{info["linhas"]} linhas; naturezas {info["por_natureza"]}; contas {list(info["por_conta"])[:5]}; '
                                  f'registro em {info["competencias_registro"][:4]}): concilie antes de classificar como '
                                  f'oportunidade e declare memoria.cruzamento_efd.{reg} = {{"tratamento": "deduzido"|'
                                  '"nao_relacionado", "motivo"}}; "deduzido" exige o aproveitamento com a fonte'))
            elif d['tratamento'] == 'deduzido':
                def cita(x, *ks, reg=reg):
                    return reg in ' '.join(str(x.get(k, '')) for k in ks)
                no_aprov = [float(x['valor']) for x in resumo['aproveitamento'] if cita(x, 'fonte', 'descricao')]
                nas_ded = [float(x.get('pis') or 0) + float(x.get('cofins') or 0) for x in deducoes or []
                           if isinstance(x, dict) and cita(x, 'fonte', 'motivo')]
                if not no_aprov and not nas_ded:
                    problemas.append(('CRUZAMENTO_EFD_PENDENTE', f'{reg} declarado "deduzido" sem dedução que o cite '
                                      '(memoria.aproveitamento ou deducoes, na fonte ou na descrição)'))
                elif no_aprov and nas_ded:
                    problemas.append(('APROVEITAMENTO_DUPLICADO', f'o {reg} foi descontado em deducoes e de novo em '
                                      'memoria.aproveitamento: o mesmo crédito sai duas vezes; use um só'))
                elif sum(no_aprov + nas_ded) - info['credito'] > CENT:
                    problemas.append(('APROVEITAMENTO_INVALIDO', f'a dedução do {reg} ({sum(no_aprov + nas_ded):,.2f}) passa do '
                                      f'crédito escriturado nele ({info["credito"]:,.2f})'))
            elif d['tratamento'] == 'nao_relacionado' and len(str(d.get('motivo') or '').strip()) < 40:
                problemas.append(('CRUZAMENTO_EFD_PENDENTE', f'{reg} "nao_relacionado" exige motivo (natureza, conta ou documento '
                                  'que mostra que o crédito tomado não é o mesmo deste achado)'))
    # aprendizados da revisão crítica da 112 que viram regra (natureza da conta por exercício, multa, estorno)
    if not sem_valor and base_sped:
        problemas += contabeis(linhas, original, calculo, tipo, mem, Path(base_sped).parent / 'ecd')
    if not sem_valor:
        problemas += bens(linhas, calculo, tipo, mem, fonte_arquivo, apresentacao)
    # recuperação: natureza e consumo para o teto
    rec = mem.get('recuperacao')
    impedida = bool((apresentacao or {}).get('impedimento'))
    if tipo == 'Oportunidade' and not sem_valor and not impedida:
        if not isinstance(rec, dict) or rec.get('natureza') not in NATUREZAS_RECUPERACAO:
            problemas.append(('MEMORIA_RECUPERACAO_AUSENTE',
                              f'memoria.recuperacao.natureza exige uma de {list(NATUREZAS_RECUPERACAO)}: repetição de indébito e '
                              'compensação de pagamento consomem o DARF (teto de caixa); crédito escritural, ressarcimento, '
                              'saldo negativo, redução de débito, economia futura e realização condicionada não'))
        else:
            resumo['recuperacao'] = {k: rec.get(k) for k in ('natureza', 'tributo', 'pago_coluna', 'origem_coluna',
                                                              'estabelecimento_coluna', 'competencia_coluna', 'fonte_pagamento')}
            resumo['consumo'], p = consumo(id, calculo, linhas, rec)
            problemas += p
            pc = rec.get('pago_coluna')
            for col in (pc.values() if isinstance(pc, dict) else [pc] if pc else []):
                if papel and col not in origem_decl:
                    problemas.append(('MEMORIA_ORIGEM_AUSENTE', f'recuperacao.pago_coluna [{col}] vem do papel da frente: declare '
                                      f'memoria.origem["{col}"] conferida com o DARF (o teto não aceita pagamento sem prova)'))
    # linhas de valor (para a pasta e o recálculo)
    if calculo.get('base_coluna') and registros:
        resumo['base'] = round(sum(_num(r.get(calculo['base_coluna'])) for r in registros), 2)
    resumo['bruto'] = valor_bruto
    resumo['liquido'] = None if sem_valor else round(float(valor_bruto) - aprov_total, 2)
    if resumo['liquido'] is not None and resumo['liquido'] < -CENT:
        problemas.append(('APROVEITAMENTO_INVALIDO', f'o aproveitamento ({aprov_total:,.2f}) passa do bruto ({float(valor_bruto):,.2f})'))
    resumo['problemas'] = [{'codigo': c, 'mensagem': m} for c, m in problemas]
    resumo['_registros'] = registros
    resumo['_params'] = params
    resumo['_ordem'] = ordem
    return resumo


def _tributos_linha(calculo, r, rec):
    """Valor de cada tributo na linha (para o consumo do teto)."""
    out = {}
    if calculo.get('base_coluna'):
        b = _num(r.get(calculo['base_coluna']))
        out['PIS'] = b * float(calculo.get('aliquota_pis') or 0)
        out['COFINS'] = b * float(calculo.get('aliquota_cofins') or 0)
    elif calculo.get('pis_coluna'):
        out['PIS'] = _num(r.get(calculo['pis_coluna']))
        out['COFINS'] = _num(r.get(calculo.get('cofins_coluna')))
    elif calculo.get('valor_coluna'):
        trib = r.get(rec['tributo_coluna']) if rec.get('tributo_coluna') else rec.get('tributo')
        out[str(trib or 'indefinido').upper()] = _num(r.get(calculo['valor_coluna']))
    return out


def consumo(id, calculo, linhas, rec):
    """Agrega o que o achado pede por (tributo, competência, estabelecimento, origem do pagamento)."""
    problemas, agg = [], {}
    comp_col = rec.get('competencia_coluna') or '_competencia'
    pc = rec.get('pago_coluna')
    for col in (pc.values() if isinstance(pc, dict) else []):
        if col not in linhas.columns:
            return [], [('MEMORIA_RECUPERACAO_AUSENTE', f'recuperacao.pago_coluna "{col}" não é coluna das linhas')]
    for campo in ('competencia_coluna', 'estabelecimento_coluna', 'origem_coluna', 'pago_coluna', 'tributo_coluna'):
        if isinstance(rec.get(campo), dict):
            continue
        if rec.get(campo) and rec[campo] not in linhas.columns:
            problemas.append(('MEMORIA_RECUPERACAO_AUSENTE', f'recuperacao.{campo} = "{rec[campo]}" não é coluna das linhas'))
            return [], problemas
    if comp_col not in linhas.columns:
        return [], [('MEMORIA_RECUPERACAO_AUSENTE', f'recuperacao.competencia_coluna "{comp_col}" ausente')]
    if calculo.get('valor_coluna') and '/' in str(rec.get('tributo') or ''):
        problemas.append(('MEMORIA_RECUPERACAO_AUSENTE', f'recuperacao.tributo "{rec.get("tributo")}" junta tributos: com '
                          'valor_coluna, separe PIS e COFINS (pis_coluna e cofins_coluna, ou tributo_coluna por linha); o teto '
                          'confere cada DARF pelo seu código'))
    if calculo.get('valor_coluna') and not (rec.get('tributo') or rec.get('tributo_coluna')):
        problemas.append(('MEMORIA_RECUPERACAO_AUSENTE', 'recuperacao.tributo (ou tributo_coluna) é obrigatório com valor_coluna'))
    pago_cfg = rec.get('pago_coluna')
    for r in linhas.to_dict('records'):
        comp = str(r.get(comp_col) or '')[:7]
        est = _chave(r.get(rec['estabelecimento_coluna'])) if rec.get('estabelecimento_coluna') else ''
        org = _chave(r.get(rec['origem_coluna'])) if rec.get('origem_coluna') else ''
        tribs = _tributos_linha(calculo, r, rec)
        for trib, v in tribs.items():
            k = (trib, comp, est, org)
            x = agg.setdefault(k, {'tributo': trib, 'competencia': comp, 'estabelecimento': est, 'origem': org,
                                   'valor': 0.0, 'pago_declarado': None})
            x['valor'] += v
            # pagamento da linha: {"PIS": coluna, "COFINS": coluna} ou uma coluna só quando a linha tem um tributo
            col = pago_cfg.get(trib) if isinstance(pago_cfg, dict) else (pago_cfg if len(tribs) == 1 else None)
            if col:
                x['pago_declarado'] = (x['pago_declarado'] or 0.0) + _num(r.get(col))
    out = []
    for x in agg.values():
        x['valor'] = round(x['valor'], 2)
        if x['pago_declarado'] is not None:
            x['pago_declarado'] = round(x['pago_declarado'], 2)
            if x['valor'] - x['pago_declarado'] > CENT:
                problemas.append(('TETO_RECUPERACAO_EXCEDIDO',
                                  f'{x["tributo"]} {x["competencia"]}: pede {x["valor"]:,.2f} e o pagamento declarado na própria '
                                  f'memória é {x["pago_declarado"]:,.2f}'))
        if abs(x['valor']) > CENT:
            out.append(x)
    return sorted(out, key=lambda x: (x['tributo'], x['competencia'], x['estabelecimento'], x['origem'])), problemas


# ------------------------------------------------------------------------------------------------- pasta de trabalho

def _letra(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _identificacao(cols):
    """Colunas que dizem de onde a linha vem: documento, estabelecimento, competência, participante, item, conta."""
    alvo = re.compile(r'(per[ií]odo|compet|cnpj|estab|chave|n[uú]m|documento|nota|participante|fornecedor|cliente|item|'
                      r'descri|ncm|cfop|cst|conta|hist|data|c[oó]digo|placa|bem)', re.I)
    return [c for c in cols if alvo.search(str(c))][:12]


def gravar_pasta(destino, achado, resumo, linhas_df, exclusoes=(), carteira=None, data_analise=None, _agregado=None):
    """Grava `<id>_memoria.xlsx` com a aba Memoria autocontida. Devolve {arquivo, sha256, celula_valor, valor_formula}.

    2.3.16 (P1-11, CLIENTE_910: T18_SUBVENCAO com 192 mil linhas, 9,6 MB e 58 s só para copiar a aba no Sumário): acima de
    LINHAS_MAX_PASTA linhas grava também `<id>_memoria_resumo.xlsx`, uma linha por competência com as somas tiradas da
    memória completa (recalculada pelas fórmulas), e devolve em `resumo`. O Sumário leva o resumo; a memória completa,
    com fórmula por linha, fica no pacote e é a que o 96 e o 98 recalculam. O resumo só é gravado se o valor dele
    coincidir com o da memória completa."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    calculo = achado['calculo']
    ap = achado.get('apresentacao') or {}
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Memoria'
    negrito = Font(bold=True)
    cab_fill = PatternFill('solid', fgColor='1F4E78')
    cab_font = Font(bold=True, color='FFFFFF')
    ws['A1'] = ap.get('titulo') or achado['id']
    ws['A1'].font = Font(bold=True, size=16)
    ws['A2'] = ' · '.join(x for x in (achado['tipo'], ap.get('classe') or achado.get('status'), ap.get('periodo')) if x)
    ws['A3'] = ap.get('premissa') or calculo.get('descricao') or ''
    ws['A4'] = ap.get('pendencia') or ''
    ws['B5'] = (f'Memória de cálculo de {achado["id"]}: fórmulas recalculáveis a partir das linhas abaixo' if not _agregado
                else f'Resumo por competência da memória de cálculo de {achado["id"]}: a memória completa '
                     f'({_agregado["completa"]["linhas"]} linhas, fórmula por linha) está no pacote em bases/'
                     f'{Path(_agregado["completa"]["arquivo"]).name} (sha256 {_agregado["completa"]["sha256"][:12]}); '
                     f'as somas por competência abaixo são as dela')
    ws['A6'] = 'Valor líquido do achado (fórmula sobre as linhas, menos o já aproveitado)'
    ws['A6'].font = negrito
    r = 8
    ws.cell(r, 1, 'Cálculo').font = negrito
    ws.cell(r, 2, calculo.get('descricao') or '')
    r += 1
    # parâmetros
    parref = {}
    if resumo['parametros']:
        ws.cell(r, 1, 'Parâmetros').font = negrito
        for k, h in enumerate(('nome', 'valor', 'tipo', 'fonte', 'como'), 2):
            ws.cell(r, k, h).font = negrito
        r += 1
        for nome, p in resumo['parametros'].items():
            ws.cell(r, 2, nome)
            ws.cell(r, 3, float(p['valor']))
            ws.cell(r, 4, p.get('tipo'))
            ws.cell(r, 5, p.get('fonte'))
            ws.cell(r, 6, p.get('como'))
            parref[nome] = f'$C${r}'
            r += 1
    aliq = {}
    if calculo.get('base_coluna'):
        ws.cell(r, 1, 'Alíquotas').font = negrito
        for trib, chave in (('PIS', 'aliquota_pis'), ('COFINS', 'aliquota_cofins')):
            ws.cell(r, 2, trib)
            ws.cell(r, 3, float(calculo.get(chave) or 0))
            aliq[trib] = f'$C${r}'
            r += 1
    data_ref = (data_analise or date.today().isoformat())[:7]
    ws.cell(r, 1, 'Competência de referência (vencidas até ela)').font = negrito
    ws.cell(r, 3, data_ref).data_type = 's'
    ref_venc = f'$C${r}'
    r += 2
    # tabela de linhas
    regs = resumo['_registros'] if not _agregado else _agregado['linhas']
    ident = [c for c in _identificacao([c for c in linhas_df.columns if not str(c).startswith('_')]) if c not in resumo['colunas']]
    entradas = [c for c in resumo.get('entradas', []) if c not in ident and c != '_competencia']
    derivadas = list(resumo['_ordem'])
    cols = ['_linha_origem', '_competencia'] + ident + entradas + derivadas
    cols = list(dict.fromkeys(c for c in cols if c in linhas_df.columns or c in derivadas))
    trib_cols = []
    if calculo.get('base_coluna'):
        trib_cols = [('PIS', 'base'), ('COFINS', 'base')]
    elif calculo.get('pis_coluna'):
        trib_cols = [('PIS', calculo['pis_coluna']), ('COFINS', calculo.get('cofins_coluna'))]
    else:
        trib_cols = [('Valor', calculo.get('valor_coluna'))] if calculo.get('valor_coluna') else []
    if _agregado:
        # uma linha por competência: as somas vêm da memória completa; total e situação por fórmula
        cols, derivadas = ['_competencia', 'linhas'], []
    cab = r
    pos = {}
    for k, c in enumerate(cols, 1):
        rot = {'_linha_origem': 'Linha na fonte', '_competencia': 'Competência',
               'linhas': 'Linhas na memória completa'}.get(c, c)
        if c in derivadas:
            rot = f'{c} (fórmula)'
        ws.cell(cab, k, rot)
        pos[c] = k
    k0 = len(cols)
    calc_pos = {}
    for j, (rot, _) in enumerate(trib_cols, 1):
        ws.cell(cab, k0 + j, f'{rot} (fórmula)' if not _agregado else f'{rot} (soma na memória completa)')
        calc_pos[rot] = k0 + j
    k_total = k0 + len(trib_cols) + 1
    ws.cell(cab, k_total, 'Total da linha (fórmula)')
    k_sit = k_total + 1
    ws.cell(cab, k_sit, 'Situação')
    for k in range(1, k_sit + 1):
        ws.cell(cab, k).font = cab_font
        ws.cell(cab, k).fill = cab_fill
        ws.cell(cab, k).alignment = Alignment(wrap_text=True)
    primeira = cab + 1
    arvs = {c: analisar(resumo['colunas'][c]) for c in derivadas}
    for i, reg in enumerate(regs):
        lr = primeira + i
        for c in cols:
            if c in arvs:
                f = excel(arvs[c], lambda nome, lr=lr: f'{get_column_letter(pos[nome])}{lr}' if nome in pos else '0',
                          lambda nome: parref.get(nome, '0'))
                ws.cell(lr, pos[c], '=' + f)
            else:
                v = reg.get(c)
                if hasattr(v, 'item'):
                    v = v.item()
                if hasattr(v, 'to_pydatetime'):
                    v = v.to_pydatetime()
                if isinstance(v, float) and math.isnan(v):
                    v = None
                cel = ws.cell(lr, pos[c], v)
                if isinstance(v, str):
                    cel.data_type = 's'
        for rot, origem_col in trib_cols:
            if _agregado:
                ws.cell(lr, calc_pos[rot], float(reg.get(rot) or 0))
            elif origem_col == 'base':
                bc = calculo['base_coluna']
                ref_b = f'{get_column_letter(pos[bc])}{lr}' if bc in pos else '0'
                ws.cell(lr, calc_pos[rot], f'={ref_b}*{aliq[rot]}')
            else:
                ref = f'{get_column_letter(pos[origem_col])}{lr}' if origem_col in pos else '0'
                ws.cell(lr, calc_pos[rot], f'={ref}')
        soma = '+'.join(f'{get_column_letter(calc_pos[rot])}{lr}' for rot, _ in trib_cols) or '0'
        ws.cell(lr, k_total, f'={soma}')
        comp_ref = f'{get_column_letter(pos["_competencia"])}{lr}' if '_competencia' in pos else '""'
        ws.cell(lr, k_sit, f'=IF({comp_ref}<={ref_venc},"vencida","vincenda")')
    ultima = primeira + max(len(regs), 1) - 1
    r = ultima + 2
    lt = get_column_letter(k_total)
    ls = get_column_letter(k_sit)
    rng = f'{lt}{primeira}:{lt}{ultima}'
    ws.cell(r, 1, 'Bruto (soma das linhas)').font = negrito
    ws.cell(r, 3, f'=ROUND(SUM({rng}),2)')
    bruto = f'C{r}'
    r += 1
    for rot, _ in trib_cols:
        lc = get_column_letter(calc_pos[rot])
        ws.cell(r, 2, f'{rot}')
        ws.cell(r, 3, f'=ROUND(SUM({lc}{primeira}:{lc}{ultima}),2)')
        r += 1
    ws.cell(r, 2, 'Parcela vencida (competência até a referência)')
    ws.cell(r, 3, f'=ROUND(SUMIF({ls}{primeira}:{ls}{ultima},"vencida",{rng}),2)')
    r += 1
    ws.cell(r, 2, 'Parcela vincenda')
    ws.cell(r, 3, f'=ROUND(SUMIF({ls}{primeira}:{ls}{ultima},"vincenda",{rng}),2)')
    r += 2
    # valor por competência e prazo: o prazo vem com o valor que ele de fato ameaça
    if '_competencia' in pos and regs:
        lc = get_column_letter(pos['_competencia'])
        ws.cell(r, 1, 'Valor por competência e prazo (5 anos da competência; confirme a regra da via)').font = negrito
        r += 1
        for comp in sorted({str(x.get('_competencia')) for x in regs if x.get('_competencia')}):
            ano, mes = int(comp[:4]), int(comp[5:7])
            ws.cell(r, 2, comp).data_type = 's'
            ws.cell(r, 3, f'=ROUND(SUMIF({lc}{primeira}:{lc}{ultima},B{r},{rng}),2)')
            ws.cell(r, 4, f'{ano + 5:04d}-{mes:02d}').data_type = 's'
            r += 1
        r += 1
    # deduções do registrar (PIS/COFINS) e aproveitamento
    ded_refs = []
    if achado.get('deducoes') or resumo['aproveitamento']:
        ws.cell(r, 1, 'Já escriturado, pago, pedido ou compensado (sai do líquido)').font = negrito
        r += 1
        for d in achado.get('deducoes') or []:
            ws.cell(r, 2, d.get('motivo'))
            ws.cell(r, 3, float(d.get('pis') or 0) + float(d.get('cofins') or 0))
            ws.cell(r, 4, d.get('fonte'))
            ws.cell(r, 5, ', '.join(d.get('competencias') or []))
            ded_refs.append(f'C{r}')
            r += 1
        for a in resumo['aproveitamento']:
            ws.cell(r, 2, f'{a["tipo"]}: {a["descricao"]}')
            ws.cell(r, 3, float(a['valor']))
            ws.cell(r, 4, a.get('fonte'))
            ws.cell(r, 5, ', '.join(a.get('competencias') or []))
            ded_refs.append(f'C{r}')
            r += 1
        r += 1
    ws.cell(r, 1, 'Valor líquido').font = negrito
    # o bruto do registrar já desconta as deduções de PIS/COFINS; o da pasta é a soma das linhas, então desconta tudo
    ws.cell(r, 3, f'=ROUND({bruto}' + ''.join(f'-{x}' for x in ded_refs) + ',2)')
    ws.cell(r, 3).font = negrito
    liquido = f'C{r}'
    ws['C6'] = f'={liquido}'
    ws['C6'].font = Font(bold=True, size=14)
    r += 2
    # exclusões
    if exclusoes:
        ws.cell(r, 1, 'Linhas excluídas (cada uma com motivo no arquivo de excluídos do pacote)').font = negrito
        r += 1
        for e in exclusoes:
            ws.cell(r, 2, e['motivo'])
            ws.cell(r, 3, len(e['linhas']))
            ws.cell(r, 4, 'linhas de origem: ' + ', '.join(str(x) for x in e['linhas'][:40]) + (' ...' if len(e['linhas']) > 40 else ''))
            r += 1
        r += 1
    # origem do papel de trabalho
    if resumo['origem']:
        ws.cell(r, 1, 'Origem das colunas do papel de trabalho (conferida linha a linha)').font = negrito
        r += 1
        for c, o in resumo['origem'].items():
            ws.cell(r, 2, c)
            ws.cell(r, 3, o.get('tipo'))
            ws.cell(r, 4, o.get('fonte'))
            ws.cell(r, 5, f'campo {o.get("campo")}; chave {o.get("chave")}; {o.get("conferidas")} de {o.get("linhas")} linhas conferidas')
            r += 1
        r += 1
    # controles
    if resumo['controles'] or resumo.get('cruzamento_efd', {}).get('registros'):
        ws.cell(r, 1, 'Controles com a fonte oficial').font = negrito
        r += 1
        alvo = {'bruto': bruto, 'liquido': liquido, 'base': bruto}
        for c in resumo['controles']:
            ws.cell(r, 2, c['descricao'])
            ws.cell(r, 3, float(c['valor']))
            ws.cell(r, 4, c['fonte'])
            ws.cell(r, 5, f'{c["compara"]} {c.get("relacao", "=")} controle')
            ws.cell(r, 6, f'={alvo[c["compara"]]}-C{r}')
            r += 1
        for reg, info in (resumo.get('cruzamento_efd', {}).get('registros') or {}).items():
            d = ((resumo['cruzamento_efd'].get('declarado') or {}).get(reg) or {})
            ws.cell(r, 2, f'{reg}: crédito já tomado nas competências do achado (base)')
            ws.cell(r, 3, float(info['base']))
            ws.cell(r, 4, f'_base/sped/efd_contrib/{reg}.parquet')
            ws.cell(r, 5, f'{d.get("tratamento", "não conciliado")}: {d.get("motivo", "")}')
            r += 1
        r += 1
    # monetização
    cart = carteira or {}
    mon = cart.get('monetizacao') if isinstance(cart.get('monetizacao'), dict) else {}
    rec = resumo.get('recuperacao') or {}
    if mon or rec or cart.get('prescricao'):
        ws.cell(r, 1, 'Monetização').font = negrito
        r += 1
        for rot, v in (('Natureza da recuperação', rec.get('natureza')), ('Via', ', '.join(mon.get('via') or [])),
                       ('Como', mon.get('como')), ('Condição', mon.get('condicao')),
                       ('Prazo (primeira competência)', (cart.get('prescricao') or {}).get('data_limite'))):
            if v:
                ws.cell(r, 2, rot)
                ws.cell(r, 3, str(v)).data_type = 's'
                r += 1
        r += 1
    docs = ap.get('documentos') or []
    if docs:
        ws.cell(r, 1, 'Documentos pendentes').font = negrito
        r += 1
        for d in docs:
            ws.cell(r, 2, d.get('documento'))
            ws.cell(r, 3, d.get('conferir'))
            r += 1
    for k in range(1, k_sit + 1):
        ws.column_dimensions[get_column_letter(k)].width = 18
    ws.column_dimensions['A'].width = 34
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    v, plan = _avaliar_pasta(destino)
    out = {'arquivo': str(destino), 'sha256': hashlib.sha256(destino.read_bytes()).hexdigest(), 'celula_valor': 'Memoria!C6',
           'celula_liquido': f'Memoria!{liquido}', 'valor_formula': v.get('valor'), 'avaliacao': {k: v[k] for k in v if k != 'valor'}}
    if not _agregado and len(regs) > LINHAS_MAX_PASTA and plan is not None and v.get('valor') is not None and trib_cols:
        try:
            out['resumo'] = _gravar_resumo(destino, achado, resumo, linhas_df, exclusoes, carteira, data_analise, out,
                                           plan, primeira, ultima, pos, calc_pos, trib_cols, len(regs))
        except (ValueError, ErroExpressao, ZeroDivisionError, OverflowError, TypeError, OSError) as erro:
            out['resumo_erro'] = f'{type(erro).__name__}: {erro}'      # sem resumo: o Sumário leva a completa
    return out


def _gravar_resumo(destino, achado, resumo, linhas_df, exclusoes, carteira, data_analise, completa, plan, primeira,
                   ultima, pos, calc_pos, trib_cols, n):
    """P1-11: somas por competência e tributo lidas da memória completa já recalculada (as mesmas células que o total
    soma); grava o resumo e confere que o valor dele é o da completa."""
    from openpyxl.utils import get_column_letter
    lc = get_column_letter(pos['_competencia']) if '_competencia' in pos else None
    grupos = {}
    for lr in range(primeira, ultima + 1):
        comp = str(plan.celula(lc, lr) or '') if lc else ''
        g = grupos.setdefault(comp, {'_competencia': comp, 'linhas': 0})
        g['linhas'] += 1
        for rot, _ in trib_cols:
            g[rot] = g.get(rot, 0.0) + _num(plan.celula(get_column_letter(calc_pos[rot]), lr) or 0)
    destino = Path(destino)
    arq = destino.with_name(destino.stem + '_resumo' + destino.suffix)
    agregado = {'linhas': [grupos[k] for k in sorted(grupos)], 'completa': {'arquivo': completa['arquivo'],
                                                                         'sha256': completa['sha256'], 'linhas': n}}
    r = gravar_pasta(arq, achado, resumo, linhas_df, exclusoes, carteira, data_analise, _agregado=agregado)
    if r.get('valor_formula') is None or abs(float(r['valor_formula']) - float(completa['valor_formula'])) > CENT:
        arq.unlink(missing_ok=True)
        raise ValueError(f'resumo dá {r.get("valor_formula")} e a memória completa {completa["valor_formula"]}')
    return {k: r[k] for k in ('arquivo', 'sha256', 'celula_valor', 'valor_formula')} | {'linhas': len(grupos),
                                                                                          'linhas_completa': n}


# ----------------------------------------------------------------------------------- avaliador independente das fórmulas

_REF = re.compile(r'\$?([A-Z]{1,3})\$?(\d+)')
_FTOK = re.compile(r'\s*(?:(?P<str>"(?:[^"]|"")*")|(?P<rng>\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3}\$?\d+)|(?P<ref>\$?[A-Z]{1,3}\$?\d+)'
                   r'|(?P<num>\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|(?P<fn>[A-Z][A-Z0-9.]*)\(|(?P<op><=|>=|<>|[-+*/^(),=<>&])'
                   r'|(?P<bool>TRUE|FALSE))')


class _Erro:
    def __init__(self, erro):
        self.erro = erro


def _col_idx(letras):
    n = 0
    for ch in letras:
        n = n * 26 + ord(ch) - 64
    return n


class _Planilha:
    """Avalia as fórmulas da aba (subconjunto que a memória usa e o montador preserva): aritmética, comparação, &,
    SUM, SUMIF, IF, MIN, MAX, ROUND, ABS, AND, OR, NOT e referências da própria aba."""

    def __init__(self, ws):
        self.ws = ws
        self.cache = {}
        self.pilha = set()
        self.formulas = 0
        self.faixa_formulas = 0         # maior número de fórmulas numa faixa somada (o total passa pelas linhas)

    def celula(self, col, lin):
        k = (col, lin)
        if k in self.cache:
            return self.cache[k]
        if k in self.pilha:
            raise ValueError(f'referência circular em {col}{lin}')
        v = self.ws.cell(lin, _col_idx(col)).value
        if isinstance(v, str) and v.startswith('='):
            self.pilha.add(k)
            estado = (getattr(self, 't', None), getattr(self, 'i', None))   # fórmula aninhada: preserva o parser de quem chamou
            try:
                v = self.formula(v[1:])
            finally:
                self.pilha.discard(k)
                self.t, self.i = estado
            self.formulas += 1
        self.cache[k] = v
        return v

    def faixa(self, txt):
        a, b = txt.replace('$', '').split(':')
        ma, mb = _REF.fullmatch(a), _REF.fullmatch(b)
        c1, c2 = sorted((_col_idx(ma[1]), _col_idx(mb[1])))
        l1, l2 = sorted((int(ma[2]), int(mb[2])))
        from openpyxl.utils import get_column_letter
        n = sum(1 for l in range(l1, l2 + 1) for c in range(c1, c2 + 1)
                if isinstance(self.ws.cell(l, c).value, str) and str(self.ws.cell(l, c).value).startswith('='))
        self.faixa_formulas = max(self.faixa_formulas, n)
        return [[self.celula(get_column_letter(c), l) for c in range(c1, c2 + 1)] for l in range(l1, l2 + 1)]

    def formula(self, txt):
        self.t = []
        pos = 0
        while pos < len(txt):
            m = _FTOK.match(txt, pos)
            if not m or m.end() == pos:
                if not txt[pos:].strip():
                    break
                raise ValueError(f'fórmula não avaliável: "{txt[pos:pos + 25]}"')
            pos = m.end()
            self.t.append((m.lastgroup, m.group(m.lastgroup)))
        self.i = 0
        v = self._expr(0)
        if self.i != len(self.t):
            raise ValueError(f'sobra na fórmula "{txt}"')
        return v

    _P = {'=': 1, '<>': 1, '<': 1, '>': 1, '<=': 1, '>=': 1, '&': 2, '+': 3, '-': 3, '*': 4, '/': 4, '^': 5}

    def _ver(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def _expr(self, prec):
        esq = self._un()
        while True:
            k, v = self._ver()
            if k != 'op' or v not in self._P or self._P[v] <= prec:
                return esq
            self.i += 1
            dir_ = self._expr(self._P[v])
            esq = self._bin(v, esq, dir_)

    def _bin(self, op, a, b):
        if op in ('=', '<>', '<', '>', '<=', '>='):
            return _cmp(op, a, b)
        if op == '&':
            return f'{"" if a is None else a}{"" if b is None else b}'
        a, b = _num(a), _num(b)
        if op == '+':
            return a + b
        if op == '-':
            return a - b
        if op == '*':
            return a * b
        if op == '/':
            return (a / b) if b else float('nan')
        return a ** b

    def _un(self):
        k, v = self._ver()
        if k == 'op' and v in '-+':
            self.i += 1
            x = self._un()
            return -_num(x) if v == '-' else _num(x)
        return self._prim()

    def _arg(self, capturar):
        if not capturar:
            return self._expr(0)
        try:
            return self._expr(0)
        except (ErroExpressao, ZeroDivisionError, OverflowError, TypeError) as erro:
            # erro de valor num ramo: pula o resto do argumento até a vírgula ou o parêntese do mesmo nível
            nivel = 0
            while self.i < len(self.t):
                k, v = self.t[self.i]
                if k == 'op' and v == '(' or k == 'fn':
                    nivel += 1
                elif k == 'op' and v == ')':
                    if nivel == 0:
                        break
                    nivel -= 1
                elif k == 'op' and v == ',' and nivel == 0:
                    break
                self.i += 1
            return _Erro(erro)

    def _args(self, capturar=False):
        args = []
        if self._ver()[1] != ')':
            args.append(self._arg(capturar))
            while self._ver()[1] == ',':
                self.i += 1
                args.append(self._arg(capturar))
        if self._ver()[1] != ')':
            raise ValueError('parêntese não fechado')
        self.i += 1
        return args

    def _prim(self):
        k, v = self._ver()
        self.i += 1
        if k == 'num':
            return float(v)
        if k == 'str':
            return v[1:-1].replace('""', '"')
        if k == 'bool':
            return v == 'TRUE'
        if k == 'ref':
            m = _REF.fullmatch(v.replace('$', ''))
            return self.celula(m[1], int(m[2]))
        if k == 'rng':
            return ('faixa', self.faixa(v))
        if k == 'op' and v == '(':
            x = self._expr(0)
            if self._ver()[1] != ')':
                raise ValueError('parêntese não fechado')
            self.i += 1
            return x
        if k == 'fn':
            if v == 'IF':
                # como o Excel: só o ramo escolhido conta (o erro do ramo descartado não derruba a fórmula)
                args = self._args(capturar=True)
                c = args[0]
                if isinstance(c, _Erro):
                    raise c.erro
                ok = c if isinstance(c, bool) else _num(c) != 0
                x = args[1] if ok else (args[2] if len(args) > 2 else False)
                if isinstance(x, _Erro):
                    raise x.erro
                return x
            return self._fn(v, self._args())
        raise ValueError(f'termo inesperado "{v}"')

    @staticmethod
    def _plano(args):
        for a in args:
            if isinstance(a, tuple) and a and a[0] == 'faixa':
                for linha in a[1]:
                    for x in linha:
                        yield x
            else:
                yield a

    def _fn(self, nome, args):
        if nome == 'IF':
            c = args[0]
            ok = c if isinstance(c, bool) else _num(c) != 0
            return args[1] if ok else (args[2] if len(args) > 2 else False)
        if nome == 'SUM':
            return sum(_num(x) for x in self._plano(args) if not isinstance(x, str))
        if nome == 'SUMIF':
            crit = [x for x in self._plano([args[0]])]
            soma = [x for x in self._plano([args[2] if len(args) > 2 else args[0]])]
            alvo = args[1]
            return sum(_num(s) for c, s in zip(crit, soma) if _cmp('=', c, alvo))
        if nome in ('MIN', 'MAX'):
            nums = [_num(x) for x in self._plano(args) if x is not None and not isinstance(x, str)]
            return (min(nums) if nome == 'MIN' else max(nums)) if nums else 0.0
        if nome == 'ROUND':
            return _arred(args[0], args[1] if len(args) > 1 else 0)
        if nome == 'ABS':
            return abs(_num(args[0]))
        if nome == 'AND':
            return all(bool(x) for x in self._plano(args))
        if nome == 'OR':
            return any(bool(x) for x in self._plano(args))
        if nome == 'NOT':
            return not bool(args[0])
        raise ValueError(f'função {nome} fora do conjunto avaliável')


def avaliar_pasta(arquivo, aba='Memoria', celula='C6'):
    """Recalcula a célula do valor a partir das fórmulas gravadas (sem o valor em cache). Devolve {valor, formula,
    constante, formulas_avaliadas, erro}. `constante` = a célula do valor ou o total não é fórmula (valor digitado)."""
    return _avaliar_pasta(arquivo, aba, celula)[0]


def _avaliar_pasta(arquivo, aba='Memoria', celula='C6'):
    """avaliar_pasta e o avaliador já com as células calculadas (o resumo por competência reaproveita)."""
    import openpyxl
    out = {'valor': None, 'formula': None, 'constante': False, 'formulas_avaliadas': 0, 'erro': None, 'referencias_externas': False}
    try:
        wb = openpyxl.load_workbook(arquivo, data_only=False)
    except (OSError, ValueError, KeyError) as erro:
        out['erro'] = f'pasta ilegível: {erro}'
        return out, None
    if aba not in wb.sheetnames:
        out['erro'] = f'aba {aba} ausente'
        return out, None
    ws = wb[aba]
    bruto = ws[celula].value
    out['formula'] = bruto if isinstance(bruto, str) and bruto.startswith('=') else None
    if out['formula'] is None:
        out['constante'] = True
    for linha in ws.iter_rows():
        for c in linha:
            if isinstance(c.value, str) and c.value.startswith('=') and ('!' in c.value or '[' in c.value):
                out['referencias_externas'] = True
    p = _Planilha(ws)
    try:
        v = p.celula(re.match(r'([A-Z]+)', celula)[1], int(re.search(r'(\d+)', celula)[1]))
        out['valor'] = round(_num(v), 2) if v is not None and not isinstance(v, str) else v
    except (ValueError, ErroExpressao, ZeroDivisionError, OverflowError, TypeError) as erro:
        out['erro'] = str(erro)
    out['formulas_avaliadas'] = p.formulas
    digitadas = 0
    # 2.3.16 (CLIENTE_910, T18_SUBVENCAO, 192 mil linhas): no openpyxl, max_row e max_column percorrem todas as células a cada
    # chamada; dentro do laço, o teste ficava quadrático (mais de 1 h). Calculados uma vez só.
    ult_linha, ult_col = ws.max_row, ws.max_column
    cab = next((r for r in range(1, min(ult_linha, 400) + 1)
                if any(str(ws.cell(r, k).value or '').endswith('(fórmula)') for k in range(1, min(ult_col, 80) + 1))), None)
    if cab:
        cols = [k for k in range(1, ult_col + 1) if str(ws.cell(cab, k).value or '').endswith('(fórmula)')]
        r = cab + 1
        while r <= ult_linha and ws.cell(r, 1).value not in (None, ''):
            digitadas += sum(1 for k in cols if not (isinstance(ws.cell(r, k).value, str) and ws.cell(r, k).value.startswith('=')))
            r += 1
    out['celulas_digitadas'] = digitadas
    # o valor tem de depender de fórmula sobre as linhas: o caminho do total passa por uma soma de faixa com fórmulas
    out['total_sobre_linhas'] = p.faixa_formulas > 0
    return out, p


def conferir_pasta(arquivo, valor, aba='Memoria', celula='C6'):
    """Problemas da memória gravada: valor digitado, fórmula que não reconstrói o valor, referência externa."""
    if valor is None:
        return []
    return conferir_avaliacao(avaliar_pasta(arquivo, aba, celula), valor, aba, celula)


def conferir_avaliacao(a, valor, aba='Memoria', celula='C6'):
    """Os problemas de `conferir_pasta` a partir de uma avaliação já feita (gravar_pasta acabou de recalcular a pasta:
    2.3.16, a memória grande da CLIENTE_910 era recalculada duas vezes seguidas)."""
    if valor is None:
        return []
    if a['erro']:
        return [f'memória não recalculável: {a["erro"]}']
    out = []
    if a['constante']:
        out.append(f'{aba}!{celula} é constante: o valor está digitado, não calculado')
    if a['referencias_externas']:
        out.append(f'a aba {aba} referencia outra aba ou pasta: a memória tem de ser autocontida')
    if not a['total_sobre_linhas']:
        out.append('o total não é fórmula sobre as linhas da memória')
    if a.get('celulas_digitadas'):
        out.append(f'{a["celulas_digitadas"]} célula(s) das colunas de fórmula estão digitadas')
    if a['valor'] is None or isinstance(a['valor'], str) or abs(float(a['valor']) - float(valor)) > CENT:
        out.append(f'o recálculo das fórmulas dá {a["valor"]} e o valor do achado é {float(valor):,.2f}')
    return out


def sem_registros(resumo):
    """Resumo que vai ao achados.json (sem as linhas em memória)."""
    return {k: v for k, v in resumo.items() if not k.startswith('_')}


def conferir_pacote(pacote):
    """Recálculo independente do pacote final (96 e 98): cada achado com valor tem a memória no pacote, as fórmulas
    reconstroem o valor e a pasta é a que o motor gravou. Devolve (problemas, recalculo {id: valor})."""
    pac = Path(pacote)
    try:
        reg = json.loads((pac / 'achados.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as erro:
        return [f'achados.json do pacote ilegível: {erro}'], {}
    problemas, recalc = [], {}
    for a in reg.get('achados') or []:
        if a.get('status') == 'cancelado' or a.get('valor') is None:
            continue
        i = a['id']
        arq = pac / 'bases' / f'{i}_memoria.xlsx'
        if not arq.is_file():
            problemas.append(f'{i}: sem memória de cálculo no pacote (bases/{i}_memoria.xlsx): o valor {float(a["valor"]):,.2f} '
                             'não se reconstrói a partir da evidência')
            continue
        sha = ((a.get('memoria') or {}).get('pasta') or {}).get('sha256')
        if sha and hashlib.sha256(arq.read_bytes()).hexdigest() != sha:
            problemas.append(f'{i}: a memória do pacote foi alterada depois do motor (sha256 diferente)')
        av = avaliar_pasta(arq)
        recalc[i] = av.get('valor')
        problemas += [f'{i}: {m}' for m in conferir_pasta(arq, a['valor'])]
    return problemas, recalc


# ------------------------------------------------------------------------------------------------- gates do aceite

def _vivo(a):
    return a.get('status') != 'cancelado'


def _premissas_estimadas(a, cart):
    out = [n for n, p in ((a.get('memoria') or {}).get('parametros') or {}).items() if p.get('tipo') == 'parametro_setorial']
    out += [str(p.get('premissa'))[:60] for p in (cart.get('premissas') or []) if isinstance(p, dict)
            and p.get('tipo') == 'parametro_setorial']
    out += [str(p.get('parcela'))[:60] for p in (cart.get('composicao') or []) if isinstance(p, dict)
            and str(p.get('prova', '')).startswith('estim')]
    return out


def _busca_a_apurar(raiz, busca):
    """A ausência do documento é demonstrada pela busca no acervo, não presumida."""
    import glob
    if not isinstance(busca, dict) or not busca.get('documento') or not busca.get('padroes') or not busca.get('pastas'):
        return 'apresentacao.busca = {"documento", "padroes": ["*DU-E*", ...], "pastas": ["1. Documentos", ...]} (a busca feita)'
    achados = []
    for pasta in busca['pastas']:
        p = fonte_cliente(raiz, pasta)
        if not p.is_dir():
            return f'pasta da busca inexistente: {pasta}'
        for pad in busca['padroes']:
            achados += glob.glob(str(p / '**' / pad), recursive=True)
    if achados:
        nomes = sorted({Path(x).name for x in achados})[:5]
        return (f'a busca declarada encontra {len(achados)} arquivo(s) no acervo ({", ".join(nomes)}): o documento não está '
                'ausente; leia-o e calcule')
    return None


def controles(achados, raiz, spec):
    """Erros do contrato da memória, um por problema, no formato `CÓDIGO: <id>: mensagem`."""
    erros = []
    cart_decl = (spec or {}).get('carteira') or {}
    for a in achados:
        if not _vivo(a):
            continue
        i = a['id']
        ap = a.get('apresentacao') or {}
        mem = a.get('memoria')
        cart = cart_decl.get(i) or {}
        if a.get('valor') is not None and not isinstance(mem, dict):
            erros.append(f'MEMORIA_AUSENTE: {i}: achado com valor sem memória de cálculo reproduzível (registrado antes da 2.3.14 '
                         'ou fora do motor): o valor não se reconstrói a partir da evidência')
            continue
        for p in (mem or {}).get('problemas') or []:
            erros.append(f'{p["codigo"]}: {i}: {p["mensagem"]}')
        if a.get('valor') is None:
            if ap.get('classe') == 'a_apurar':
                falta = _busca_a_apurar(raiz, ap.get('busca'))
                if falta:
                    erros.append(f'A_APURAR_SEM_BUSCA: {i}: "a apurar" exige a prova de que o documento não está no acervo: {falta}')
            continue
        # controles declarados: a relação com a fonte oficial tem de valer
        alvo = {'bruto': mem.get('bruto'), 'liquido': mem.get('liquido'), 'base': mem.get('base', mem.get('bruto'))}
        for c in mem.get('controles') or []:
            v, ref = float(c['valor']), alvo.get(c['compara'])
            if ref is None:
                continue
            tol = float(c.get('tolerancia') or CENT)
            rel = c.get('relacao', '=')
            ok = (abs(ref - v) <= tol) if rel == '=' else (ref <= v + tol if rel == '<=' else ref >= v - tol)
            if not ok:
                erros.append(f'CONTROLE_DIVERGENTE: {i}: {c["descricao"]}: {c["compara"]} {ref:,.2f} {rel} {v:,.2f} ({c["fonte"]}) não vale')
        # confirmada: memória reproduzível + documento que prova cada premissa + controle com a fonte oficial
        if a.get('status') == 'aprovado' and a.get('tipo') == 'Oportunidade' and not ap.get('impedimento'):
            est = _premissas_estimadas(a, cart)
            if est:
                erros.append(f'CONFIRMADA_COM_PREMISSA_ESTIMADA: {i}: confirmada com premissa estimada ({"; ".join(est[:3])}): '
                             'a classe é estimada até o documento provar a premissa')
            if not mem.get('controles'):
                erros.append(f'CONFIRMADA_SEM_CONTROLE: {i}: crédito confirmado exige memoria.controles com a fonte oficial que '
                             'comprova o saldo ou a base (E110, M200/M600, M105, ECF N630/Y570, DCTFWeb, PER/DCOMP, DARF)')
            if any(o.get('tipo') == 'documento' for o in (mem.get('origem') or {}).values()) and not mem.get('controles'):
                erros.append(f'CONFIRMADA_SEM_PROVA: {i}: valor lido à mão de documento sem controle cruzado')
            prem = [p for p in (cart.get('premissas') or []) if isinstance(p, dict)]
            for p in prem:
                f = str(p.get('fonte') or '').strip()
                parece_arquivo = bool(re.search(r'\.(xlsx|xlsm|pdf|json|txt|csv|parquet|xml)\b', f, re.I))
                if p.get('tipo') == 'dado_da_empresa' and parece_arquivo and not fonte_cliente(raiz, f).is_file():
                    erros.append(f'CONFIRMADA_SEM_PROVA: {i}: a premissa "{str(p.get("premissa"))[:60]}" cita fonte que não está '
                                 f'no acervo: {f}')
    return erros
