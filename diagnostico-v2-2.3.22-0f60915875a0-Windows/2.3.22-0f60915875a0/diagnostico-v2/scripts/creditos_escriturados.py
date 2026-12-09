# -*- coding: utf-8 -*-
"""Créditos de PIS/COFINS já escriturados na EFD-Contribuições, de todos os registros que dão crédito, numa tabela só
(29/11/2026). Módulo único para todas as investigações que precisam saber "isso já foi creditado?" antes de chamar
algo de oportunidade: memória (R02, CRUZAMENTO_EFD_PENDENTE), rotinas e frentes.

Origem do erro que motivou o módulo (caso de referência, regressão): a frente tomou a consulta de energia sem crédito como
índice e não desceu ao registro de origem; a energia estava creditada no C170/C191. A conciliação olhava só
F100/F120/F130.

Registros lidos (só entradas e só CST de crédito 50 a 66):
- C170 (com o C100: IND_OPER 0, participante, chave da NF-e);
- C191/C195 (consolidação de aquisições por participante; item e NCM do C190 anterior no arquivo);
- C501/C505 (energia, água, gás; participante e documento do C500 anterior);
- D101/D105 (frete na aquisição e na venda);
- A170 (serviços tomados; A100 IND_OPER 0);
- F100 (IND_OPER 0), F120 (depreciação), F130 (aquisição de imobilizado).
Natureza da base (NAT_BC_CRED): a do registro quando existe; no C170/C191 a natureza é inferida do CFOP (energia
x252/x253, frete x352/x353, ativo x551/x406, uso e consumo x556/x407, devolução x201/x202/x411, comunicação x30x)
e marcada como inferida.

Uso:
    from creditos_escriturados import carregar, cruzar
    df = carregar(pasta_efd_contrib, desde='2021-01', nat={'04'}, chaves={...}, participantes={...}, itens={...})
    info = cruzar(pasta_efd_contrib, competencias, nat=None, chaves=None, participantes=None, itens=None)
`carregar` devolve uma linha por registro de crédito: registro, arquivo, linha, competencia, dt_oper, nat_bc_cred,
nat_inferida, cst, cfop, cod_item, ncm, participante, chave, descricao, base, pis, cofins, credito, cod_cta.
Os filtros são opcionais e se somam (E); sem filtro de relevância (nat, chave, participante ou item) o C170 e o C191
ficam de fora do `cruzar`, porque toda empresa tem crédito de mercadoria neles e o cruzamento viraria ruído.
"""
from __future__ import annotations

from pathlib import Path

NAT_CFOP = {'04': ('252', '253'), '07': ('352', '353'), '09': ('551', '406'), '13': ('556', '407'),
            '12': ('201', '202', '411'), '03': ('301', '302', '303', '304', '305', '306')}
AMPLOS = ('C170', 'C191')
# Item "de fachada" no C170 (caso de referência: "ENERGIA ELETRICA", "FRETES", "Depreciações de Ativo Imobilizado", "Pedagio"
# lançados como item de nota com CFOP 1556): a descrição do 0200 diz a natureza melhor que o CFOP.
NAT_DESCR = (('04', r'ENERGIA EL|ENERGIA$|^LUZ$'), ('09', r'DEPRECIA'), ('07', r'^FRETES?(?![A-Z])|FRETE S/? ?(?:COMPRA|VENDA)'),
             ('05', r'ALUGU|LOCA[CÇ][AÃ]O DE (?:PR[EÉ]DIO|IM[OÓ]VEL|SALA|GALP)'), ('06', r'ARRENDAMENTO|LEASING'),
             ('03', r'SERVI[CÇ]OS? (?:UTILIZADOS )?COMO INSUMO|PED[AÁ]GIO'))
TODOS = ('C170', 'C191', 'C501', 'D101', 'A170', 'F100', 'F120', 'F130')


def _num(expr):
    return f"TRY_CAST(replace(replace(CAST({expr} AS VARCHAR), '.', ''), ',', '.') AS DOUBLE)"


def _numv(expr):
    """Número em coluna nomeada: já pode vir como DOUBLE (ponto decimal) ou como texto com vírgula."""
    return (f"COALESCE(TRY_CAST({expr} AS DOUBLE), "
            f"TRY_CAST(replace(replace(CAST({expr} AS VARCHAR), '.', ''), ',', '.') AS DOUBLE))")


def _cfop_nat():
    casos = ' '.join(f"WHEN substr(cfop, 2, 3) IN ({', '.join(repr(x) for x in v)}) THEN '{k}'" for k, v in NAT_CFOP.items())
    return f"CASE {casos} ELSE NULL END"


def _sql(pasta, reg):
    p = Path(pasta)

    def f(r):
        q = p / f'{r}.parquet'
        return f"read_parquet('{q.as_posix()}')" if q.is_file() else None
    cfop_nat = _cfop_nat()
    it = (f"LEFT JOIN (SELECT arquivo, campos[1] AS cod, any_value(campos[2]) AS descr_item, any_value(campos[7]) AS ncm_item "
          f"FROM {f('0200')} GROUP BY 1, 2) it ON it.arquivo = i.arquivo AND it.cod = CAST(i.COD_ITEM AS VARCHAR)") if f('0200') else ''
    if reg == 'C170' and f('C170') and f('C100'):
        return f"""SELECT 'C170' registro, i.arquivo, i.linha, i.competencia, CAST(d.DT_DOC AS VARCHAR) dt_oper,
            NULL nat_reg, trim(CAST(i.CST_PIS AS VARCHAR)) cst, trim(CAST(i.CFOP AS VARCHAR)) cfop, CAST(i.COD_ITEM AS VARCHAR) cod_item,
            {'it.ncm_item' if it else 'NULL'} ncm, CAST(d.COD_PART AS VARCHAR) participante, CAST(d.CHV_NFE AS VARCHAR) chave,
            COALESCE({'it.descr_item' if it else 'NULL'}, CAST(i.DESCR_COMPL AS VARCHAR)) descricao,
            {_numv('i.VL_BC_PIS')} base, {_numv('i.VL_PIS')} pis, {_numv('i.VL_COFINS')} cofins, CAST(i.COD_CTA AS VARCHAR) cod_cta
            FROM {f('C170')} i JOIN {f('C100')} d ON d.arquivo = i.arquivo AND d.linha = i.pai_linha {it}
            WHERE trim(CAST(d.IND_OPER AS VARCHAR)) = '0'"""
    if reg == 'C191' and f('C191') and f('C190'):
        # C191 e C195 vêm na mesma ordem sob cada C190: o k-ésimo C195 do arquivo é a COFINS do k-ésimo C191
        cof = (f"LEFT JOIN (SELECT arquivo, campos, row_number() OVER (PARTITION BY arquivo ORDER BY linha) rk "
               f"FROM {f('C195')}) c5 ON c5.arquivo = x.arquivo AND c5.rk = x.rk") if f('C195') else ''
        cof_val = _num('c5.campos[10]') if cof else f"{_num('x.campos[10]')} * 7.6 / 1.65"
        return f"""SELECT 'C191' registro, x.arquivo, x.linha, x.competencia, NULL dt_oper, NULL nat_reg,
            trim(x.campos[2]) cst, trim(x.campos[3]) cfop, CAST(p.campos[4] AS VARCHAR) cod_item, CAST(p.campos[5] AS VARCHAR) ncm,
            x.campos[1] participante, NULL chave, {'i2.descr_item' if it else 'NULL'} descricao, {_num('x.campos[6]')} base,
            {_num('x.campos[10]')} pis, {cof_val} cofins, x.campos[11] cod_cta
            FROM (SELECT *, row_number() OVER (PARTITION BY arquivo ORDER BY linha) rk FROM {f('C191')}) x
            ASOF JOIN {f('C190')} p ON p.arquivo = x.arquivo AND p.linha < x.linha {cof}
            {it.replace(' it ', ' i2 ').replace('it.arquivo = i.arquivo AND it.cod = CAST(i.COD_ITEM AS VARCHAR)', 'i2.arquivo = x.arquivo AND i2.cod = p.campos[4]') if it else ''}"""
    if reg == 'C501' and f('C501') and f('C500'):
        cof = (f"LEFT JOIN (SELECT arquivo, linha, campos, row_number() OVER (PARTITION BY arquivo ORDER BY linha) rk "
               f"FROM {f('C505')}) c5 ON c5.arquivo = x.arquivo AND c5.rk = x.rk") if f('C505') else ''
        cof_val = _num('c5.campos[6]') if cof else f"{_num('x.campos[6]')} * 7.6 / 1.65"
        return f"""SELECT 'C501' registro, x.arquivo, x.linha, x.competencia, CAST(p.campos[7] AS VARCHAR) dt_oper,
            trim(x.campos[3]) nat_reg, trim(x.campos[1]) cst, NULL cfop, NULL cod_item, NULL ncm, p.campos[1] participante,
            p.campos[6] chave, 'energia/água/gás (C500)' descricao, {_num('x.campos[4]')} base, {_num('x.campos[6]')} pis,
            {cof_val} cofins, x.campos[7] cod_cta
            FROM (SELECT *, row_number() OVER (PARTITION BY arquivo ORDER BY linha) rk FROM {f('C501')}) x
            ASOF JOIN {f('C500')} p ON p.arquivo = x.arquivo AND p.linha < x.linha {cof}"""
    if reg == 'D101' and f('D101'):
        cof = (f"LEFT JOIN (SELECT arquivo, pai_linha, {_numv('VL_COFINS')} v, row_number() OVER (PARTITION BY arquivo, pai_linha "
               f"ORDER BY linha) rk FROM {f('D105')}) c5 ON c5.arquivo = x.arquivo AND c5.pai_linha = x.pai_linha AND c5.rk = x.rk"
               ) if f('D105') else ''
        return f"""SELECT 'D101' registro, x.arquivo, x.linha, x.competencia, NULL dt_oper, trim(CAST(x.NAT_BC_CRED AS VARCHAR)) nat_reg,
            trim(CAST(x.CST_PIS AS VARCHAR)) cst, NULL cfop, NULL cod_item, NULL ncm, NULL participante, NULL chave,
            'frete (D100)' descricao, {_numv('x.VL_BC_PIS')} base, {_numv('x.VL_PIS')} pis,
            {'c5.v' if cof else _numv('x.VL_PIS') + ' * 7.6 / 1.65'} cofins, CAST(x.COD_CTA AS VARCHAR) cod_cta
            FROM (SELECT *, row_number() OVER (PARTITION BY arquivo, pai_linha ORDER BY linha) rk FROM {f('D101')}) x {cof}"""
    if reg == 'A170' and f('A170') and f('A100'):
        return f"""SELECT 'A170' registro, i.arquivo, i.linha, i.competencia, CAST(d.DT_DOC AS VARCHAR) dt_oper,
            trim(CAST(i.NAT_BC_CRED AS VARCHAR)) nat_reg, trim(CAST(i.CST_PIS AS VARCHAR)) cst, NULL cfop,
            CAST(i.COD_ITEM AS VARCHAR) cod_item, NULL ncm, CAST(d.COD_PART AS VARCHAR) participante, CAST(d.CHV_NFSE AS VARCHAR) chave,
            CAST(i.DESCR_COMPL AS VARCHAR) descricao, {_numv('i.VL_BC_PIS')} base, {_numv('i.VL_PIS')} pis, {_numv('i.VL_COFINS')} cofins,
            CAST(i.COD_CTA AS VARCHAR) cod_cta
            FROM {f('A170')} i JOIN {f('A100')} d ON d.arquivo = i.arquivo AND d.linha = i.pai_linha
            WHERE trim(CAST(d.IND_OPER AS VARCHAR)) = '0'"""
    if reg == 'F100' and f('F100'):
        return f"""SELECT 'F100' registro, arquivo, linha, competencia, CAST(DT_OPER AS VARCHAR) dt_oper,
            trim(CAST(NAT_BC_CRED AS VARCHAR)) nat_reg, trim(CAST(CST_PIS AS VARCHAR)) cst, NULL cfop, CAST(COD_ITEM AS VARCHAR) cod_item,
            NULL ncm, CAST(COD_PART AS VARCHAR) participante, NULL chave, CAST(DESC_DOC_OPER AS VARCHAR) descricao,
            {_numv('VL_BC_PIS')} base, {_numv('VL_PIS')} pis, {_numv('VL_COFINS')} cofins, CAST(COD_CTA AS VARCHAR) cod_cta
            FROM {f('F100')} WHERE trim(CAST(IND_OPER AS VARCHAR)) = '0'"""
    if reg in ('F120', 'F130') and f(reg):
        return f"""SELECT '{reg}' registro, arquivo, linha, competencia, NULL dt_oper, trim(CAST(NAT_BC_CRED AS VARCHAR)) nat_reg,
            trim(CAST(CST_PIS AS VARCHAR)) cst, NULL cfop, CAST(IDENT_BEM_IMOB AS VARCHAR) cod_item, NULL ncm, NULL participante,
            NULL chave, CAST(DESC_BEM_IMOB AS VARCHAR) descricao, {_numv('VL_BC_PIS')} base, {_numv('VL_PIS')} pis,
            {_numv('VL_COFINS')} cofins, CAST(COD_CTA AS VARCHAR) cod_cta FROM {f(reg)}"""
    return None


def _lista(xs):
    return ', '.join("'" + str(x).replace("'", "''") + "'" for x in xs)


def carregar(pasta, desde=None, nat=None, chaves=None, participantes=None, itens=None, registros=TODOS, ncm=None):
    """DataFrame de créditos escriturados (entradas, CST 50 a 66). Filtros opcionais, combinados por E."""
    import duckdb
    import pandas as pd
    partes = [s for s in (_sql(pasta, r) for r in registros) if s]
    if not partes:
        return pd.DataFrame(columns=['registro', 'arquivo', 'linha', 'competencia', 'dt_oper', 'nat_bc_cred', 'nat_inferida',
                                     'cst', 'cfop', 'cod_item', 'ncm', 'participante', 'chave', 'descricao', 'base', 'pis',
                                     'cofins', 'credito', 'cod_cta'])
    u = ' UNION ALL '.join(f'({s})' for s in partes)
    onde = ["TRY_CAST(cst AS INTEGER) BETWEEN 50 AND 66"]
    if desde:
        onde.append(f"(competencia >= '{desde}' OR substr(dt_oper, 1, 7) >= '{desde}')")
    if chaves:
        onde.append(f"chave IN ({_lista(chaves)})")
    if participantes:
        onde.append(f"participante IN ({_lista(participantes)})")
    if itens:
        onde.append(f"cod_item IN ({_lista(itens)})")
    if ncm:
        onde.append('(' + ' OR '.join(f"starts_with(COALESCE(ncm, ''), '{n}')" for n in ncm) + ')')
    sql = (f"SELECT *, {_cfop_nat()} AS nat_cfop FROM ({u}) t")
    sql = f"SELECT * FROM ({sql}) WHERE " + ' AND '.join(onde)
    d = duckdb.query(sql).df()
    d['nat_descr'] = None
    up = d.descricao.fillna('').astype(str).str.upper()
    for n, rx in reversed(NAT_DESCR):
        d.loc[up.str.contains(rx, regex=True), 'nat_descr'] = n
    d['nat_cfop'] = d.nat_descr.where(d.nat_descr.notna(), d.nat_cfop)
    d['nat_bc_cred'] = d.nat_reg.where(d.nat_reg.notna() & (d.nat_reg.astype(str).str.strip() != ''), d.nat_cfop)
    d['nat_bc_cred'] = d.nat_bc_cred.map(lambda v: str(v).zfill(2) if v is not None and str(v) not in ('', 'nan', 'None') else None)
    d['nat_inferida'] = d.nat_reg.isna() & d.nat_cfop.notna()
    for k in ('base', 'pis', 'cofins'):
        d[k] = pd.to_numeric(d[k], errors='coerce').fillna(0.0)
    d['credito'] = d.pis + d.cofins
    if nat:
        d = d[d.nat_bc_cred.isin({str(x).zfill(2) for x in nat})]
    return d.drop(columns=['nat_reg', 'nat_cfop', 'nat_descr'])


def cruzar(pasta, competencias, nat=None, chaves=None, participantes=None, itens=None):
    """{registro: {base, credito, linhas, por_natureza, por_conta, competencias_registro}} dos créditos que podem ser os
    do achado: escriturados a partir da primeira competência do achado (o extemporâneo entra num mês posterior com a
    data da operação desse mês). C170 e C191 só entram com filtro de relevância (nat, chave, participante ou item)."""
    comps = sorted(set(competencias or []))
    if not comps:
        return {}
    relevancia = bool(nat or chaves or participantes or itens)
    regs = TODOS if relevancia else tuple(r for r in TODOS if r not in AMPLOS)
    d = carregar(pasta, desde=comps[0], nat=nat, chaves=chaves, participantes=participantes, itens=itens, registros=regs)
    out = {}
    for reg, x in d.groupby('registro'):
        out[reg] = {'base': round(float(x.base.sum()), 2), 'credito': round(float(x.credito.sum()), 2), 'linhas': int(len(x)),
                    'por_natureza': {str(k): round(float(s), 2) for k, s in x.groupby(x.nat_bc_cred.fillna('')).base.sum().items()},
                    'por_conta': {str(k): round(float(s), 2) for k, s in
                                  x.groupby(x.cod_cta.fillna('')).base.sum().sort_values(ascending=False).head(8).items()},
                    'competencias_registro': sorted(set(x.competencia.astype(str)))[:12],
                    'natureza_inferida_do_cfop': bool(x.nat_inferida.any())}
    return out


# ICMS: créditos lançados por ajuste na apuração (E111) ou no documento (C197), além do VL_ICMS do item. Mesmo princípio:
# antes de chamar algo de crédito não aproveitado, somar o que já entrou por qualquer registro (29/11/2026, caso de referência:
# diesel monofásico creditado por E111 "Conv. ICMS 172/2023" desde 06/2024, fora do item da nota).
RX_AJUSTE_DIESEL = r'CONV\w*\.? ?(?:ICMS )?(?:199|172|173|126|113)|MONOF|AD ?REM|COMBUST|DIESEL'


def ajustes_icms(con, regex, credito=True):
    """{competência AAAA-MM: valor} dos ajustes de crédito (E111 com 4º caractere do código 2 = outros créditos ou 3 = estorno de
    débito) cuja descrição casa com `regex`. `con` é a conexão DuckDB das rotinas."""
    import re
    import pandas as pd
    rx = re.compile(regex, re.I)
    out = {}

    def tem(v):
        return bool(con.execute("SELECT count(*) FROM catalogo WHERE view = ?", [v]).fetchone()[0])
    if tem('efd_icms_e111'):
        e = con.execute('SELECT competencia, COD_AJ_APUR, DESCR_COMPL_AJ, VL_AJ_APUR FROM efd_icms_e111').df()
        tipo = e.COD_AJ_APUR.astype(str).str.strip().str[3:4]      # 4º caractere: utilização (2 outros créditos, 3 estorno de débito)
        sel = e.DESCR_COMPL_AJ.astype(str).str.contains(rx) & (tipo.isin(['2', '3']) if credito else tipo.isin(['0', '1']))
        v = pd.to_numeric(e.VL_AJ_APUR, errors='coerce').fillna(0)
        for comp, x in v[sel].groupby(e.competencia.astype(str).str[:7][sel]).sum().items():
            out[comp] = out.get(comp, 0.0) + float(x)
    return out
