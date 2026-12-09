"""Auditoria tributária independente no 92 (P0-13; investigação em handoff/.../INVESTIGACAO-92-93.md).

Por que mudou. O eixo Assertividade recalculava da fonte só os cinco maiores itens. Os outros passavam por dez linhas de
texto conferidas pela forma, por um único revisor de esforço baixo para todos os tributos, sem obrigação de procurar
omissão e sem vínculo entre condição não provada e classe. Agora o eixo roda como três auditores por tributo, com
esforço alto, e cada um entrega um resultado estruturado que este módulo confere de forma determinística:

  - cobertura: todo achado material do domínio auditado;
  - reconstrução: valor reconstruído nas fontes primárias (ou null com o motivo);
  - doze checagens: fato gerador, legislação, regime, metodologia, conciliação com a escrituração, pagamentos e
    compensações, aproveitamento anterior, saldo disponível, duplicidade, monetização, prazos e documentação;
  - fontes: cada fato cita uma fonte que existe na pasta do cliente, que não é papel da própria frente, e que o
    auditor efetivamente abriu (transcrição do processo);
  - coerência: "confirmado" só com valor reconstruído igual (tolerância de 1% ou R$ 100), mesma classe, nenhuma
    checagem em falha e nenhuma condição não provada; o resto vai à correção com RV;
  - ausências: as conclusões de "sem achado" de potencial relevante do domínio examinadas, com fonte.

O Assertividade.md (blocos por achado e RVs) é gerado deste resultado; o 93 recebe os RVs pelo caminho de sempre.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

DOMINIOS = {
    'PISCOFINS': 'PIS/COFINS (créditos, débitos, saldo credor, ressarcimento, suspensões, teses)',
    'FEDERAIS': 'IRPJ, CSLL, retenções, contribuições previdenciárias, pagamentos federais e PER/DCOMP',
    'ICMSIPI': 'ICMS, ICMS-ST, DIFAL, CIAP e IPI',
}
CHECAGENS = ('fato_gerador', 'legislacao', 'regime', 'metodologia', 'conciliacao_escrituracao',
             'pagamentos_compensacoes', 'aproveitamento_anterior', 'saldo_disponivel', 'duplicidade', 'monetizacao',
             'prazos', 'documentacao', 'quantificacao')
VEREDITOS = ('confirmado', 'ajustar', 'refutado', 'condicionar')
FAIXA_RV = {'PISCOFINS': 1, 'FEDERAIS': 101, 'ICMSIPI': 201}   # RV-A<n> por domínio, sem colisão no revisao.md
RX_CHECAGEM = re.compile(r'^(ok|falha|nao_se_aplica|não_se_aplica)\b\s*[:\-]?\s*(.*)$', re.I | re.S)
MIN_TEXTO = 25
TOL_REL, TOL_ABS = 0.01, 100.0
RX_PAPEL_FRENTE = re.compile(r'[\\/]saidas[\\/]\d{2}[\\/]', re.I)


def dominio(a) -> str:
    """Domínio do achado pelo dado, não pela palavra (P0-13; validação na 449: "ICMS" no texto de tese de PIS/COFINS
    levava o T10, o R11 e o T22 ao auditor de ICMS, e os fretes de PIS/COFINS iam ao federal)."""
    rec = ((a.get('calculo') or {}).get('memoria') or {}).get('recuperacao') or {}
    t = ' '.join(str(x or '') for x in (rec.get('tributo'), (a.get('apresentacao') or {}).get('tributo')))
    if re.search(r'PIS|COFINS', t, re.I):
        return 'PISCOFINS'
    if re.search(r'ICMS|\bIPI\b|DIFAL|CIAP', t, re.I):
        return 'ICMSIPI'
    if re.search(r'IRPJ|CSLL|IRRF|INSS|PREVID|CPRB|FUNRURAL', t, re.I):
        return 'FEDERAIS'
    if a.get('pis') is not None or a.get('cofins') is not None:
        return 'PISCOFINS'
    c = str(a.get('consulta') or '')
    if re.fullmatch(r'\d{3}', c):
        n = int(c)
        if 3 <= n <= 24:                   # família da EFD-Contribuições no pool (003 a 024)
            return 'PISCOFINS'
        if 30 <= n <= 75:                  # EFD ICMS/IPI, CIAP, IPI (034 a 075)
            return 'ICMSIPI'
    ap = a.get('apresentacao') or {}
    texto = ' '.join(str(x or '') for x in (ap.get('titulo'), a.get('id'), (a.get('calculo') or {}).get('descricao')))
    if re.search(r'PIS|COFINS|COF_', texto, re.I):
        return 'PISCOFINS'
    if re.search(r'\bICMS|\bIPI\b|CIAP|DIFAL', texto):
        return 'ICMSIPI'
    return 'FEDERAIS'


def materiais(achados, materialidade=3000.0) -> list:
    return [a for a in achados if a.get('status') != 'cancelado' and (
        a.get('status') == 'aprovado' or (a.get('valor') is not None and float(a['valor']) >= materialidade))]


def fontes_acessadas(jsonl) -> set:
    """Nomes de arquivo que aparecem nas chamadas de ferramenta do processo (transcrição stream-json)."""
    nomes = set()
    p = Path(jsonl)
    if not p.is_file():
        return nomes
    for ln in p.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        item = d.get('item') or {}
        if d.get('type') == 'item.completed' and item.get('type') == 'command_execution' and item.get('exit_code') == 0:
            s = str(item.get('command') or '').replace('\\', '/')
            for m in re.findall(r'([^/"\'`*?<>|]{2,120}\.(?:parquet|xlsx|xlsm|csv|json|xml|pdf|txt))', s, re.I):
                nomes.add(Path(m.strip()).name.lower())
        for c in ((d.get('message') or {}).get('content') or []) if isinstance((d.get('message') or {}).get('content'), list) else []:
            if isinstance(c, dict) and c.get('type') == 'tool_use':
                s = json.dumps(c.get('input'), ensure_ascii=False).replace('\\\\', '/').replace('\\', '/')
                for m in re.findall(r'([^/"\'`*?<>|]{2,120}\.(?:parquet|xlsx|xlsm|csv|json|xml|pdf|txt))', s, re.I):
                    nomes.add(Path(m.strip()).name.lower())
    return nomes


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def conferir(cli, achados_dominio, res, acessadas=None) -> list:
    """Falhas do resultado de um auditor (dict lido de auditoria_<DOM>.json)."""
    dom = res.get('dominio') or '?'
    falhas = []
    if not isinstance(res.get('achados'), list):
        return [f'AUDITORIA_FORMATO: {dom}: falta a lista "achados"']
    por_id = {x.get('id'): x for x in res['achados'] if isinstance(x, dict)}
    for a in achados_dominio:
        x = por_id.get(a['id'])
        if not x:
            falhas.append(f'AUDITORIA_SEM_EXAME: {dom}: {a["id"]} (R$ {float(a.get("valor") or 0):,.2f}) não foi auditado')
            continue
        falhas += _conferir_item(cli, a, x, dom, acessadas)
    aus = res.get('ausencias')
    if not isinstance(aus, list) or (not aus and len(str(res.get('ausencias_motivo') or '')) < MIN_TEXTO):
        falhas.append(f'AUDITORIA_AUSENCIAS: {dom}: examine as conclusões de "sem achado" de potencial relevante do '
                      'domínio (frente, tema, fonte, conclusão) ou diga em ausencias_motivo por que não há')
    for k, o in enumerate(res.get('omissoes') or []):
        if not isinstance(o, dict) or _num(o.get('valor_estimado')) is None or not o.get('fonte') or not o.get('rv'):
            falhas.append(f'AUDITORIA_OMISSAO: {dom}: omissão {k + 1} sem valor estimado, fonte ou RV')
    return falhas


def _conferir_item(cli, a, x, dom, acessadas) -> list:
    i = a['id']
    f = []
    ch = x.get('checagens') or {}
    falhou = []
    for k in CHECAGENS:
        m = RX_CHECAGEM.match(str(ch.get(k) or '').strip())
        if not m or (m.group(1).lower() != 'ok' and len(m.group(2).strip()) < MIN_TEXTO):
            f.append(f'AUDITORIA_CHECAGEM: {dom}: {i}: "{k}" exige ok, falha: <motivo> ou nao_se_aplica: <motivo>')
        elif m.group(1).lower() == 'falha':
            falhou.append(k)
    r = _num(x.get('valor_reconstruido'))
    if r is None and len(str(x.get('motivo') or '')) < MIN_TEXTO:
        f.append(f'AUDITORIA_SEM_RECONSTRUCAO: {dom}: {i}: valor_reconstruido nas fontes primárias, ou null com o motivo')
    fatos = [y for y in (x.get('fatos') or []) if isinstance(y, dict)]
    validos = []
    for y in fatos:
        nome = str(y.get('fonte') or '').strip()
        from arquivos_producao import fonte
        try:
            p = fonte(cli, nome, sha256=y.get('sha256'))
        except (OSError, ValueError):
            p = None
        if not nome or p is None or not p.is_file():
            f.append(f'AUDITORIA_FONTE_INEXISTENTE: {dom}: {i}: "{nome[:90]}" não existe na pasta do cliente')
        elif RX_PAPEL_FRENTE.search(str(p)):
            continue                          # papel da frente não é prova independente (pode constar, não conta)
        elif acessadas is not None and p.name.lower() not in acessadas:
            f.append(f'AUDITORIA_FONTE_NAO_ABERTA: {dom}: {i}: "{p.name}" citada sem ter sido aberta pelo auditor')
        else:
            validos.append(y)
    if not validos and r is not None:
        f.append(f'AUDITORIA_SEM_FONTE_PRIMARIA: {dom}: {i}: nenhum fato com fonte primária aberta pelo auditor '
                  '(SPED, consulta, e-CAC, XML; papel da frente não conta)')
    v = str(x.get('veredito') or '').strip().lower()
    if v not in VEREDITOS:
        f.append(f'AUDITORIA_VEREDITO: {dom}: {i}: veredito em {", ".join(VEREDITOS)}')
        return f
    a_val = _num(a.get('valor'))
    classe_a = (a.get('apresentacao') or {}).get('classe') or ('confirmada' if a.get('status') == 'aprovado' else '')
    if v == 'confirmado':
        motivos = []
        if r is not None and a_val is not None and abs(a_val - r) > max(TOL_REL * abs(a_val), TOL_ABS):
            motivos.append(f'reconstruído R$ {r:,.2f} × apresentado R$ {a_val:,.2f}')
        if x.get('classe_correta') and str(x['classe_correta']).lower() != str(classe_a).lower():
            motivos.append(f'classe correta "{x["classe_correta"]}" × "{classe_a}"')
        if falhou:
            motivos.append('checagem em falha: ' + ', '.join(falhou))
        if str(x.get('condicao_nao_provada') or '').strip():
            motivos.append('condição não provada: ' + str(x['condicao_nao_provada'])[:80])
        if motivos:
            f.append(f'AUDITORIA_INCOERENTE: {dom}: {i}: "confirmado" com {"; ".join(motivos)} — o veredito é ajustar, '
                     'refutado ou condicionar, com RV')
    elif not re.fullmatch(r'RV-A\d+', str(x.get('rv') or '')):
        f.append(f'AUDITORIA_SEM_RV: {dom}: {i}: veredito "{v}" exige o RV-A<n> que leva o ponto à correção')
    return f


def markdown(res_por_dom: dict) -> str:
    """Assertividade.md a partir dos resultados: um bloco por achado e os RVs (Alto para refutado e omissão material)."""
    linhas, rvs = [], []
    for dom, res in res_por_dom.items():
        linhas += [f'**Domínio {dom} — {DOMINIOS.get(dom, dom)}**', '']
        for x in res.get('achados') or []:
            if not isinstance(x, dict):
                continue
            ch = x.get('checagens') or {}
            linhas += [f"### {x.get('id')}", ''] + [f'- {k}: {ch.get(k)}' for k in CHECAGENS] + [
                f"- valor reconstruído: {x.get('valor_reconstruido')} (apresentado {x.get('valor_apresentado')})",
                f"- classe correta: {x.get('classe_correta')}; condição não provada: {x.get('condicao_nao_provada') or '—'}",
                f"Veredito: {x.get('veredito')}" + (f" ({x.get('rv')})" if x.get('rv') else ''), '']
            if x.get('rv') and str(x.get('veredito')).lower() != 'confirmado':
                grau = 'Alto' if str(x.get('veredito')).lower() == 'refutado' else 'Médio'
                rvs.append(f"- {x['rv']} [{grau}] {x.get('id')} — {x.get('veredito')}: {str(x.get('motivo') or '')[:400]} — "
                           f"fontes: {'; '.join(str(y.get('fonte')) for y in (x.get('fatos') or []) if isinstance(y, dict))[:240]}"
                           f" — valor reconstruído {x.get('valor_reconstruido')}, classe {x.get('classe_correta')}")
        for o in res.get('omissoes') or []:
            if isinstance(o, dict) and o.get('rv'):
                rvs.append(f"- {o['rv']} [Alto] omissão ({dom}) — {str(o.get('descricao') or '')[:300]} — fonte: "
                           f"{str(o.get('fonte') or '')[:160]} — valor estimado {o.get('valor_estimado')}: registrar na frente "
                           f"dona, com memória, ou descartar com prova")
        for z in res.get('ausencias') or []:
            if isinstance(z, dict):
                linhas.append(f"- Ausência examinada: frente {z.get('frente')} · {z.get('tema')}: {z.get('conclusao')} "
                              f"(fonte: {z.get('fonte')})")
        linhas.append('')
    return '\n'.join(linhas + ['#### Apontamentos', ''] + rvs).rstrip() + '\n'
