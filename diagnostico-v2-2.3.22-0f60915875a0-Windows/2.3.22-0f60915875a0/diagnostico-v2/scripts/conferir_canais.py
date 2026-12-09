"""P1-31 (regra do Diego, 29/11/2026): conferência determinística, item a item, entre o Painel Final e os arquivos da
entrega: Sumário (SK ou Pool), abas de evidência, e-mail e listas de documentos.

O Painel Final (carteira congelada + decisões) é a referência. Para cada canal (Sumário, e-mail), cada cartão ativo
no canal tem de aparecer com o mesmo valor (soma das parcelas ativas no canal), a mesma classificação e o texto
executivo; o cartão descartado ou desligado do canal não pode aparecer. A sobreposição declarada aparece no e-mail. Cada
documento pedido no PF está na lista de documentos do canal. Nenhuma estimada mantida desaparece da entrega.

Não valida só totais: reprova por item (CANAL-*). A pendência documental excepcional (R26/R27) e a hipótese
juridicamente impedida ficam fora da carteira comercial e só são conferidas quando o Diego as liga a um canal.

Uso: python -I conferir_canais.py "<pasta da Entrega revisada ...>"
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import carteira_painel as C  # noqa: E402

FORA = 'Frentes fora da grade'


def _norm(t) -> str:
    t = unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def valor_canal(it):
    vals = [C.D(p['valor']) for p in it.get('parcelas') or [] if p.get('ativo', True) and not p.get('etapa_de')
            and p.get('valor') is not None]
    return C.dinheiro(sum(vals, Decimal(0))) if vals else None


def _tol(it):
    return C.CENTAVO * max(1, sum(1 for p in it.get('parcelas') or [] if p.get('ativo', True)))


def classe_canal(it) -> str:
    cl = {p['classe'] for p in it.get('parcelas') or [] if p.get('ativo', True) and p.get('valor') is not None}
    if it.get('impedida'):
        return 'impedida'
    if it.get('pendencia_excepcional') or not cl:
        return 'pendencia_excepcional'
    if it['tipo'] == 'Oportunidade' and it.get('natureza') == 'nao_pacificado':
        return 'nao_pacificada'
    return 'confirmada' if cl == {'confirmada'} else 'estimada'


def fora_da_carteira(it) -> bool:
    """Impedida e pendência excepcional não são oportunidade comercial: só entram por decisão expressa do Diego."""
    return bool(it.get('impedida') or it.get('pendencia_excepcional'))


# ----------------------------------------------------------------------------------------------- Sumário
def ler_sumario(arq):
    """{id: {'valor', 'onde', 'texto', 'evidencia'}} do Sumário montado (SK ou Pool), pelos nomes definidos da grade
    (Linha_<id>, Achado_<id>), pela aba das frentes fora da grade (Pool) e pelas abas Ev_<id> (quadro do SK)."""
    import openpyxl
    wb = openpyxl.load_workbook(arq, data_only=True, keep_vba=str(arq).lower().endswith('.xlsm'))
    achou, abas = {}, set(wb.sheetnames)

    def _rng(nome):
        try:
            dn = wb.defined_names[nome]
        except KeyError:
            return None
        for folha, ref in dn.destinations:
            return wb[folha], ref.replace('$', '')
        return None

    for nome in list(wb.defined_names.keys()):
        if not nome.startswith('Linha_'):
            continue
        i = nome[len('Linha_'):]
        r = _rng(nome)
        if not r:
            continue
        ws, ref = r
        celulas = [c for linha in ws[ref] for c in (linha if isinstance(linha, tuple) else (linha,))]
        texto = ' '.join(str(c.value) for c in celulas if c.value is not None)
        ev = _rng('Achado_' + i)
        v = ev[0][ev[1]].value if ev else None
        achou[i] = {'valor': v if isinstance(v, (int, float)) else None, 'onde': 'grade', 'texto': texto,
                    'evidencia': bool(ev) and ev[0].title in abas}
    # SK final sem nomes definidos: a linha da tabela aponta, pelo link da Situação, para a aba de evidência do item
    # ("<id> - ..." na grade; "Ev_<id>" no quadro)
    def _id_da_aba(t):
        return t[3:] if t.startswith('Ev_') else (t.split(' - ')[0] if ' - ' in t else None)
    for ws in wb.worksheets:
        if _id_da_aba(ws.title):
            continue
        for row in ws.iter_rows():
            for c in row:
                h = c.hyperlink
                loc = (h.location or '') if h is not None else ''
                if '!' not in loc:
                    continue
                aba = loc.split('!')[0].strip("'").replace("''", "'")
                i = _id_da_aba(aba)
                if not i or i in achou or aba.startswith('Ev_'):
                    continue
                nums = [x.value for x in row if isinstance(x.value, (int, float)) and not isinstance(x.value, bool)]
                achou[i] = {'valor': None, 'numeros': nums, 'onde': 'grade', 'evidencia': aba in abas,
                            'texto': ' '.join(str(x.value) for x in row if x.value is not None)}
    if FORA in abas:
        ws = wb[FORA]
        for row in ws.iter_rows(min_row=5):
            i = str(row[0].value or '').strip()
            if not i:
                continue
            v = row[3].value
            achou.setdefault(i, {'valor': v if isinstance(v, (int, float)) else None, 'onde': 'fora_da_grade',
                                 'texto': ' '.join(str(c.value) for c in row if c.value is not None),
                                 'evidencia': ('Mem ' + i)[:31] in abas or v in (None, 'a apurar')})
    for aba in abas:
        if not aba.startswith('Ev_'):
            continue
        i = aba[3:]
        ws = wb[aba]
        v = ws['C6'].value
        blocos = {str(ws.cell(r, 5).value or ''): str(ws.cell(r, 6).value or '') for r in range(1, 8)}
        achou.setdefault(i, {'valor': v if isinstance(v, (int, float)) else None, 'onde': 'quadro',
                             'texto': ' '.join(blocos.values()) + ' ' + str(ws['A2'].value or ''), 'evidencia': True,
                             'blocos': blocos})
    return achou


def _no_sumario(it, lido):
    for i in [it['id']] + list(it.get('achados') or []):
        for k in lido:
            if k == i or (len(k) == 28 and i.startswith(k)):       # Ev_<id> truncado em 31 caracteres
                return lido[k]
    return None


# ----------------------------------------------------------------------------------------------- e-mail
def _blocos_email(md: str):
    """Cada item do e-mail ocupa uma linha (tópico ou linha de tabela): confere-se linha a linha."""
    return [b for b in md.splitlines() if b.strip()]


def _cabeca(linha: str) -> str:
    """Onde o item se identifica na linha: o trecho em negrito do tópico ou a primeira célula da tabela (a citação do
    item em outra linha, como na nota de sobreposição, não conta como presença)."""
    m = re.search(r'\*\*(.+?)\*\*', linha)
    if m:
        return m.group(1)
    if linha.lstrip().startswith('|'):
        return linha.strip().strip('|').split('|')[0]
    return ''


def _no_email(it, blocos):
    titulos = {_norm(it.get('titulo'))[:60], _norm((it.get('executivo') or {}).get('titulo'))[:60]} - {''}
    return [b for b in blocos if any(t and t in _norm(_cabeca(b)) for t in titulos)]


def _reais_sem_rs(v) -> str:
    return C.reais(v)[3:] if v is not None else ''


# ----------------------------------------------------------------------------------------------- conferência
def conferir(cart, decisoes, sumario=None, email_md=None, lista=None, lista_email=None):
    falhas, avisos = [], []
    canais = {'sumario': C.para_canal(cart, decisoes, 'sumario'), 'email': C.para_canal(cart, decisoes, 'email')}
    lido = ler_sumario(sumario) if sumario else None
    md = Path(email_md).read_text(encoding='utf-8') if email_md else None
    blocos = _blocos_email(md) if md is not None else None
    por_item = []
    for canal, ef in canais.items():
        for it in ef['itens']:
            ativo = it.get('ativo', True)
            cl, v = classe_canal(it), valor_canal(it)
            reg = {'canal': canal, 'id': it['id'], 'ativo': ativo, 'classe': cl, 'valor': v}
            por_item.append(reg)
            if fora_da_carteira(it) and not (it.get('decisao') or {}).get('canais'):
                continue                       # fora da carteira comercial e sem decisão do Diego: não se confere
            if ativo and not (it.get('executivo') or {}).get('situacao'):
                falhas.append(f'CANAL-SEM-EXECUTIVO: {it["id"]} vai ao {canal} sem situação identificada e recomendação')
            if canal == 'sumario' and lido is not None:
                x = _no_sumario(it, lido)
                if ativo and not x:
                    falhas.append(f'CANAL-SUMARIO-AUSENTE: {it["id"]} ({it["titulo"][:60]}) ativo no PF e fora do Sumário'
                                  + (' — estimada mantida desapareceu da entrega' if cl == 'estimada' else ''))
                elif not ativo and x:
                    falhas.append(f'CANAL-SUMARIO-DESCARTADO: {it["id"]} descartado ou fora do canal Sumário e presente no Sumário')
                elif ativo and x:
                    if v is not None and x['valor'] is not None and abs(C.D(x['valor']) - C.D(v)) > _tol(it):
                        falhas.append(f'CANAL-SUMARIO-VALOR: {it["id"]}: PF {C.reais(v)} × Sumário {C.reais(x["valor"])}')
                    if v is not None and x['valor'] is None and x.get('numeros') is not None:
                        if not any(abs(C.D(n) - C.D(v)) <= _tol(it) for n in x['numeros']):
                            falhas.append(f'CANAL-SUMARIO-VALOR: {it["id"]}: PF {C.reais(v)} não está na linha do Sumário')
                    elif v is not None and x['valor'] is None and _reais_sem_rs(v) not in x['texto']:
                        avisos.append(f'CANAL-SUMARIO-VALOR-NAO-LIDO: {it["id"]}: valor do Sumário não localizado na linha')
                    t = x['texto'].lower()
                    if x['onde'] == 'grade':
                        if cl == 'estimada' and 'estimad' not in t:
                            falhas.append(f'CANAL-SUMARIO-CLASSE: {it["id"]} é estimada no PF e a linha da grade não diz')
                        if cl == 'nao_pacificada' and 'não pacificad' not in t and 'judicial' not in t:
                            falhas.append(f'CANAL-SUMARIO-CLASSE: {it["id"]} é tese não pacificada no PF e a linha da grade não diz')
                        if cl == 'confirmada' and 'fora do total' in t:
                            falhas.append(f'CANAL-SUMARIO-CLASSE: {it["id"]} é confirmada pacificada no PF e está fora do total no Sumário')
                    if not x.get('evidencia'):
                        falhas.append(f'CANAL-EVIDENCIA-AUSENTE: {it["id"]} no Sumário sem aba de evidência')
                    b = x.get('blocos')
                    if b is not None and it['tipo'] == 'Oportunidade' and cl == 'estimada':
                        vazios = [k for k in ('Valor estimado', 'Memória de cálculo', 'Documentos específicos',
                                              'O que faremos ao receber os documentos') if not b.get(k, '').strip()]
                        if vazios:
                            falhas.append(f'CANAL-EVIDENCIA-BLOCOS: {it["id"]}: Ev_ sem {", ".join(vazios)}')
            if canal == 'email' and blocos is not None:
                achados = _no_email(it, blocos)
                if ativo and not achados:
                    falhas.append(f'CANAL-EMAIL-AUSENTE: {it["id"]} ({it["titulo"][:60]}) ativo no PF e fora do e-mail'
                                  + (' — estimada mantida desapareceu da entrega' if cl == 'estimada' else ''))
                elif not ativo and achados:
                    falhas.append(f'CANAL-EMAIL-DESCARTADO: {it["id"]} descartado ou fora do canal e-mail e presente no e-mail')
                elif not ativo and _norm(it.get('titulo'))[:60] in _norm(md):
                    falhas.append(f'CANAL-EMAIL-CITA-DESCARTADO: {it["id"]} descartado ou fora do canal e-mail e citado no e-mail')
                elif ativo:
                    txt = ' '.join(achados)
                    if v is not None and _reais_sem_rs(v) not in txt:
                        falhas.append(f'CANAL-EMAIL-VALOR: {it["id"]}: {C.reais(v)} do PF não aparece no e-mail junto do item')
                    low = txt.lower()
                    if it['tipo'] == 'Risco' and cl == 'confirmada' and not any(
                            'exposição confirmada' in _cabeca(b).lower() for b in achados):
                        falhas.append(f'CANAL-EMAIL-CLASSE: {it["id"]} tem exposição confirmada e o e-mail não diz')
                    if cl == 'estimada' and 'estimad' not in low and 'estimativ' not in low:
                        falhas.append(f'CANAL-EMAIL-CLASSE: {it["id"]} é estimada e o e-mail não diz')
                    if cl == 'nao_pacificada' and 'não pacificad' not in low and 'judicial' not in low:
                        falhas.append(f'CANAL-EMAIL-CLASSE: {it["id"]} é tese não pacificada e o e-mail não diz')
                    if it.get('sobreposicao') and not re.search(r'n[aã]o (se )?som|sobrepos', low):
                        falhas.append(f'CANAL-EMAIL-SOBREPOSICAO: {it["id"]} se sobrepõe a outro item e o e-mail não avisa')
    # documentação solicitada: cada documento pedido no PF está na lista do canal
    for canal, arq in (('sumario', lista), ('email', lista_email)):
        if not arq:
            continue
        import openpyxl
        ws = openpyxl.load_workbook(arq, read_only=True).active
        docs = {_norm(r[1]) for r in ws.iter_rows(min_row=2, values_only=True) if r and r[1]}
        for p in C.pendencias(canais[canal]):
            if _norm(p.get('documento')) not in docs:
                falhas.append(f'CANAL-DOCUMENTO-AUSENTE: {canal}: "{str(p.get("documento"))[:70]}" ({p.get("cartao")}) fora da lista de documentos')
    return falhas, avisos, por_item


def conferir_entrega_revisada(pasta):
    pasta = Path(pasta)
    rev = pasta / '_revisao'
    res = C.ler_json(rev / 'resultado.json', {}) or {}
    cart = C.carregar(rev / 'carteira_congelada.json')
    dec = C.ler_decisoes(rev / 'decisoes_carteira.json')
    return conferir(cart, dec, sumario=res.get('sumario'), email_md=res.get('email_md'),
                    lista=res.get('lista_documentos'), lista_email=res.get('lista_documentos_email'))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    f, a, itens = conferir_entrega_revisada(sys.argv[1])
    print(json.dumps({'falhas': f, 'avisos': a, 'itens_conferidos': len(itens)}, ensure_ascii=False, indent=1))
    sys.exit(1 if f else 0)
