"""Validação prévia da especificação: todos os erros de contrato numa passada, sem gerar versão.

Uso:  python -I validar_especificacao.py "<especificacao.json>" [--sem-recortes] [--json <saida.json>]

Por que existe: nos diagnósticos de 24/11/2026 o contrato do motor foi descoberto por tentativa (até 6 execuções do
`diagnosticar.py`, ~2–3 min cada), porque o motor para no primeiro erro. Aqui as verificações rodam todas e o
resultado lista tudo de uma vez:

  1. Estrutura (`contrato.carregar_spec`), `recortes` (.py que compila e define `levantar`), consultas declaradas
     (o glob casa exatamente um arquivo; a aba base existe), comprimento de caminho (260, limite do Windows para Excel e COM).
  2. Recortes executados num diretório temporário (mesmo cache de leitura do motor), sem gerar pacote nem carteira.
  3. Gates com os achados: cobertura (`frentes.avaliar_cobertura`, modo não estrito), famílias
     (`familias.avaliar_investigacao`), carteira e monetização (`carteira.avaliar_carteira`), estratégia do painel
     (`carteira_painel.validar_estrategia_pendencias`).
  4. Controles da reengenharia: 024 com principal + Selic só do indébito de pagamento efetivo (ADR 0001) e
     natureza não pacificada;
     CFOP de transferência de crédito (5601/5602/1601/1602) em oportunidade (aviso).

Saída: `erros` (contrato: o motor recusaria ou o [PF] quebraria), `pendencias` (a versão sairia PRELIMINAR) e
`avisos`. Código 0 sem erros nem pendências; 1 com qualquer um deles; 2 se a validação não conseguiu rodar.
Nenhum critério fiscal é avaliado aqui além do que os próprios gates do motor já avaliam.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

LIMITE_CAMINHO = 259          # MAX_PATH do Windows menos 1: acima disso Excel/COM e ferramentas antigas falham
CFOP_TRANSFERENCIA = ('5601', '5602', '6601', '6602', '1601', '1602', '2601', '2602')


def _msg(p):
    if isinstance(p, dict):
        return f"{p.get('tipo') or p.get('codigo') or ''}: {p.get('mensagem') or p.get('descricao') or p}".strip(': ')
    return str(p)


def _item(nivel, p):
    """Item estruturado do que o motor acusa: o roteamento lê `tipo` e `chave` em vez de interpretar o texto (na 444,
    a cauda do texto perdeu a pendência e os avisos decidiram para quem devolver)."""
    if isinstance(p, dict):
        return {'nivel': nivel, 'tipo': str(p.get('tipo') or p.get('codigo') or ''), 'chave': p.get('chave'),
                'mensagem': _msg(p)}
    txt = str(p)
    m = re.match(r'\[?([A-Z][A-Z0-9_]{2,})\]?\s*[: ]', txt)
    # 2.3.4: erro de sobreposição leva o achado como chave (o roteamento acha a frente que o gravou)
    k = re.match(r'(?:SOBREPOSICAO_[A-Z_]+|BASE_COM_RESSALVA_BAT|MEMORIA_[A-Z_]+|TETO_[A-Z_]+|CRUZAMENTO_EFD_[A-Z_]+'
                 r'|APROVEITAMENTO_[A-Z_]+|CONFIRMADA_[A-Z_]+|A_APURAR_[A-Z_]+|CONTROLE_[A-Z_]+|CONTA_SENTIDO_DIFERENTE'
                 r'|CREDITO_SOBRE_MULTA|CONTABIL_SEM_ESTORNO|IMOBILIZADO_[A-Z_]+):\s*([A-Za-z][A-Za-z0-9_]*):', txt)
    return {'nivel': nivel, 'tipo': m[1] if m else '', 'chave': k[1] if k else None, 'mensagem': txt}


def estrutura(spec, raiz, saida, especificacao):
    erros, avisos = [], []
    from contrato import origens_consulta
    from arquivos_producao import fonte
    try:
        rec = fonte(raiz, spec.get('recortes', ''))
    except ValueError as erro:
        erros.append(f'RECORTES: {erro}')
        rec = Path()
    if rec.suffix != '.py' or not rec.exists():
        erros.append(f'RECORTES: arquivo .py não encontrado: {spec.get("recortes")}')
    else:
        try:
            codigo = compile(rec.read_bytes(), str(rec), 'exec')
            if 'levantar' not in codigo.co_names and b'def levantar' not in rec.read_bytes():
                erros.append('RECORTES: o módulo não define levantar(ctx)')
        except SyntaxError as erro:
            erros.append(f'RECORTES: erro de sintaxe na linha {erro.lineno}: {erro.msg}')
    for codigo, cfg in sorted((spec.get('consultas') or {}).items()):
        try:
            achados = origens_consulta(raiz, cfg['arquivo'], saida, sha256=cfg.get('sha256')) if cfg.get('arquivo') else []
        except ValueError as erro:
            erros.append(f'CONSULTA {codigo}: {erro}')
            continue
        if len(achados) != 1:
            erros.append(f'CONSULTA {codigo}: "{cfg.get("arquivo")}" casa {len(achados)} arquivo(s) (precisa casar 1)')
            continue
        aba = cfg.get('aba_base')
        if aba and achados[0].suffix.lower() in ('.xlsx', '.xlsm'):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(achados[0], read_only=True)
                try:
                    if aba not in wb.sheetnames:
                        erros.append(f'CONSULTA {codigo}: aba "{aba}" não existe (abas: {", ".join(wb.sheetnames[:6])})')
                finally:
                    wb.close()
            except (OSError, ValueError, KeyError) as erro:
                erros.append(f'CONSULTA {codigo}: não abriu {Path(achados[0]).name}: {erro}')
        nome = Path(achados[0]).name
        estimado = len(str(Path(saida) / 'diagnosticos' / ('X' * 29) / 'fontes' / '99' / nome))
        if estimado > LIMITE_CAMINHO:
            avisos.append(f'CAMINHO {codigo}: cópia da fonte no pacote terá ~{estimado} caracteres (acima de '
                          f'{LIMITE_CAMINHO + 1}, Excel e COM falham); encurte "saida" na especificação')
    return erros, avisos


MIN_FUNDAMENTO_EXCECAO = 60


def controles_024(achados, raiz, spec=None):
    """ADR 0001 (Diego, 29/11/2026): a 024 leva Selic só sobre o indébito de pagamento efetivo.

    - valor da linha = calculo.valor_principal + calculo.selic;
    - Selic acima da permitida por `consulta_024.apurar` (só o pago em DARF, inclusive na repercussão) é recusada
      (SELIC_024), salvo exceção com fundamentação jurídica específica em calculo.selic_excecao.fundamento;
    - a 024 é tese judicial não pacificada (Tema 1.067): natureza "nao_pacificado", fora do subtotal executável.
    O "Total a Recuperar" da Metodologia 01 (regra antiga do pool) fica só como referência."""
    erros, avisos = [], []
    linhas = [a for a in achados if str(a.get('consulta')) == '024' and a.get('status') != 'cancelado']
    if not linhas:
        return erros, avisos
    ref = None
    try:
        import consulta_024
        r = consulta_024.apurar(raiz)
        ref = r if r.get('estado') == 'APURADO' else None
    except (OSError, ValueError, KeyError, ImportError) as erro:
        avisos.append(f'024: não recalculei a Selic permitida ({erro})')
    decl = (spec or {}).get('carteira') or {}
    for a in linhas:
        i = a.get('id')
        calc = a.get('calculo') or {}
        vp, sel = calc.get('valor_principal'), calc.get('selic')
        if vp is None or sel is None:
            erros.append(f'024 {i}: registre calculo.valor_principal e calculo.selic (scripts/consulta_024.py; ADR 0001: '
                         'Selic só sobre o indébito de pagamento efetivo, sem Selic na recomposição escritural)')
            continue
        vp, sel = float(vp), float(sel)
        seg_a = calc.get('segregacao_024')
        faltam = [k for k in ('indebito_pagamento', 'recomposicao_escritural', 'reducao_debito_nao_pago', 'dcomp')
                  if not isinstance(seg_a, dict) or k not in seg_a]
        if faltam:
            erros.append(f'024 {i}: registre calculo.segregacao_024 (a "segregacao" de consulta_024.py): principal, Selic, '
                         f'indébito de pagamento, recomposição escritural, DCOMP e redução de débito não pago (faltam: '
                         f'{", ".join(faltam)})')
        if a.get('valor') is not None and abs(float(a['valor']) - (vp + sel)) > 0.01:
            erros.append(f'024 {i}: valor da linha {float(a["valor"]):.2f} difere de principal {vp:.2f} + Selic '
                         f'{sel:.2f} (ADR 0001)')
        if ref is not None:
            seg = ref.get('segregacao') or {}
            perm = float(seg.get('selic') or 0)
            # com exclusões da frente, o principal pode ser menor que o da consulta: a Selic permitida acompanha
            base = float(ref.get('valor_principal') or 0)
            if base > 0 and 0 < vp < base:
                perm = perm * vp / base
            exc = calc.get('selic_excecao') if isinstance(calc.get('selic_excecao'), dict) else {}
            fund = str(exc.get('fundamento') or '').strip()
            if sel > perm + 0.01:
                if len(fund) >= MIN_FUNDAMENTO_EXCECAO:
                    avisos.append(f'024 {i}: Selic {sel:.2f} acima da permitida {perm:.2f} por exceção fundamentada '
                                  f'(calculo.selic_excecao): "{fund[:120]}"')
                else:
                    erros.append(f'SELIC_024: {i}: Selic {sel:.2f} acima da permitida {perm:.2f}. ADR 0001: Selic só '
                                 'sobre o indébito de pagamento efetivo (DARF), do marco legal; a recomposição de crédito '
                                 'escritural, a DCOMP (tratamento do crédito de origem), o parcelamento e o débito não '
                                 'pago não levam Selic na 024. Exceção só com fundamentação jurídica específica em '
                                 f'calculo.selic_excecao.fundamento (mínimo {MIN_FUNDAMENTO_EXCECAO} caracteres)')
            if seg.get('a_identificar'):
                avisos.append(f'024 {i}: R$ {float(seg["a_identificar"]):,.2f} do principal sem forma de extinção '
                              'identificada (bloco M ou debitos_quitacao.json): sem Selic até identificar')
            if seg.get('repercussao_sem_fator'):
                avisos.append(f'024 {i}: R$ {float(seg["repercussao_sem_fator"]):,.2f} de pagamento posterior absorvido pelo '
                              'saldo recomposto em competência sem fator Selic na 024: Selic a calcular do pagamento')
            if seg.get('parcelado') or seg.get('dcomp'):
                avisos.append(f'024 {i}: parcela parcelada ({float(seg.get("parcelado") or 0):,.2f}) e extinta por DCOMP '
                              f'({sum((seg.get("dcomp") or {}).values()):,.2f}) segregadas, sem Selic da 024; a atualização '
                              'segue a parcela e o crédito de origem')
        ap = a.get('apresentacao') or {}
        natureza = (decl.get(i) or {}).get('natureza') or ap.get('natureza')
        if a.get('tipo') == 'Oportunidade' and natureza != 'nao_pacificado':
            erros.append(f'024 {i}: tese judicial não pacificada (Tema 1.067): natureza "nao_pacificado", fora do subtotal '
                         f'administrativo executável (está "{natureza or "sem natureza"}")')
    return erros, avisos


def controles_classe(achados, raiz, spec):
    """Assertividade (Diego, 24/11/2026): classe técnica é da prova, não da monetização.
    - estimada sem dado faltante declarado (apresentacao.documentos vazio) → aviso: confirmar ou nomear o dado;
    - débitos exigíveis no SIEF (RSF em 1. Documentos/Dados/situacao_fiscal.json) acima da materialidade sem linha de risco → aviso."""
    avisos = []
    for a in achados:
        ap = a.get('apresentacao') or {}
        if ap.get('classe') == 'estimada' and not ap.get('documentos'):
            avisos.append(f"ESTIMADA_SEM_DADO_FALTANTE: {a.get('id')} está estimada sem documento faltante declarado; se a prova e o "
                          'valor estão no acervo, confirme (decisao="aprovado"); senão informe em apresentacao.documentos o dado que '
                          'muda o valor (monetização não demonstrada não rebaixa a classe)')
    sf = Path(raiz) / '1. Documentos' / 'Dados' / 'situacao_fiscal.json'
    if sf.exists():
        try:
            dados = json.loads(sf.read_text(encoding='utf-8'))
            exig = [i for s in dados.get('secoes', []) if s.get('exigivel') and s.get('sistema') == 'SIEF'
                    and str(s.get('titulo', '')).startswith('Pendência - Débito') for i in (s.get('itens') or [])]
            total = sum(float(i.get('valor_original') or 0) for i in exig)
            limite = float((spec.get('materialidade') or {}).get('limite') or 3000)
            tem_risco = any(a.get('tipo') == 'Risco' and ('SIEF' in json.dumps(a.get('filtros') or {}, ensure_ascii=False)
                                                         or str(a.get('consulta')) == '101') for a in achados)
            if total > limite and not tem_risco:
                avisos.append(f'SIEF_SEM_RISCO: {len(exig)} débito(s) exigível(is) no SIEF somam {total:,.2f} de valor original '
                              '(RSF) e nenhum Risco os registra; débito exigível conferido no RSF é risco confirmado '
                              '(separe os com exigibilidade suspensa)')
        except (OSError, ValueError, TypeError) as erro:
            avisos.append(f'[AVISO] situacao_fiscal.json não lido para o controle do SIEF: {erro}')
    return avisos


FORMATO_EVIDENCIA = ('evidencia={"tipo": "consulta", "aba_origem": <aba da dinâmica na fonte>, "celula_valor": <célula da '
                     'aba de destino com o valor do achado>, "formulas": {<célula>: "=GETPIVOTDATA(...)"}, "liberar": [], '
                     '"limpar": []} (references/fluxo-registro.md, "Evidências"); sem dinâmica, "documental" com '
                     'aba_origem, faixa_origem e celula_valor')
RX_CELULA = re.compile(r'^\$?[A-Z]{1,3}\$?[1-9][0-9]{0,6}$')


def _evidencia_incompleta(a, complemento=None):
    """2.2.13 (440, rc1): a frente registrou evidencia={"tipo","aba_origem"} e o Excel falhou na montagem do 98
    (celula_valor ausente). O formato é conferido no aceite da frente, não na montagem. `complemento`: o que o layout
    manual do cliente acrescenta à evidência (montagem_spec faz o mesmo merge); `origem: base_do_achado` é completada
    pela montagem (evidencia_da_base)."""
    ev = a.get('evidencia')
    if not ev:
        return None
    if not isinstance(ev, dict) or ev.get('tipo') not in ('consulta', 'documental'):
        return 'tipo fora de consulta|documental'
    ev = dict(ev, **(complemento or {}))
    if ev.get('origem') == 'base_do_achado':
        return None
    faltam = [k for k in ('aba_origem', 'celula_valor') + (('faixa_origem',) if ev['tipo'] == 'documental' else ())
              if not str(ev.get(k) or '').strip()]
    if faltam:
        return 'sem ' + ', '.join(faltam)
    if not RX_CELULA.match(str(ev['celula_valor']).strip()):
        return f'celula_valor "{ev["celula_valor"]}" não é uma célula (ex.: E3)'
    abas = (a.get('fonte') or {}).get('abas')
    if ev['tipo'] == 'consulta' and abas and ev['aba_origem'] not in abas:
        return f'aba_origem "{ev["aba_origem"]}" não é aba da fonte ({", ".join(map(str, abas[:6]))})'
    if ev.get('formulas') is not None and not isinstance(ev['formulas'], dict):
        return 'formulas deve ser {célula: fórmula}'
    return None


def controles_entrega(achados, raiz):
    """O que o botão do [PF] exige para levar um achado CONFIRMADO à planilha (24/11/2026, demonstração do botão):
    no modelo Pool, item existente no Catálogo; e evidência registrada quando a fonte tem dinâmica (sem dinâmica, a
    evidência documental é automática pela base do achado). Antes, isso só aparecia ao gerar o Sumário."""
    erros, avisos = [], []
    try:
        import layout_auto as la
        r = la.detectar_modelo(Path(raiz))
        tipo_modelo, modelo = (r[0], r[1]) if isinstance(r, tuple) else (None, r)
        catalogo = la._catalogo(modelo) if tipo_modelo == 'Pool' and modelo else None
    except Exception as erro:      # modelo do cliente ilegível: avisa (aviso devolvido), não bloqueia a análise
        falha = f'[AVISO] modelo do Sumário não lido para conferir catálogo e evidência: {type(erro).__name__}: {erro}'
    else:
        falha = None
    if falha:
        return [], [falha]
    try:
        arq_manual = la.layout_do_cliente(Path(raiz))
        manual = json.loads(Path(arq_manual).read_text(encoding='utf-8-sig')) if arq_manual else {}
    except (OSError, ValueError):
        manual = {}
    for a in achados:
        ap = a.get('apresentacao') or {}
        item = ap.get('catalogo') or ap.get('item')
        # O achado do motor traz `status`; `decisao` é o nome do argumento do registrar. Ler só `decisao` deixava o
        # controle sempre calado e o defeito aparecia no clique "Gerar Sumário" (25/11/2026, operação de campo).
        aprovado = (a.get('status') or a.get('decisao')) == 'aprovado'
        if ap.get('impedimento'):          # impedida nunca vai à grade (quadro fora do total, pela base do achado)
            continue
        # 2.2.13 (440: 17 estimadas sem evidência no Sumário): a estimada elegível à grade (Oportunidade com valor) tem o
        # mesmo contrato do aprovado — Rótulo exato do Catálogo do modelo e evidência quando a fonte tem dinâmica — ou
        # destino declarado: apresentacao.fora_da_grade = "<por que não vai à grade>" (segue preservada, com valor,
        # metodologia e o que falta, na aba "Frentes fora da grade" / quadro de pendentes). Nada some em silêncio.
        estimada = (not aprovado and a.get('tipo') == 'Oportunidade' and ap.get('classe') == 'estimada'
                    and a.get('valor') is not None)
        inc = _evidencia_incompleta(a, (manual.get('evidencias') or {}).get(a.get('id')))
        vai_a_grade = aprovado or (estimada and not ap.get('fora_da_grade'))
        if inc and vai_a_grade:
            erros.append(f"EVIDENCIA_INCOMPLETA: {a.get('id')}: {inc}; registre {FORMATO_EVIDENCIA}")
        ev = a.get('evidencia') or {}
        base = Path(str(a.get('base') or ''))
        if (vai_a_grade and base.is_absolute() and base.is_file() and a.get('id') not in (manual.get('evidencias') or {})
                and (ev.get('origem') == 'base_do_achado' or (not ev and not la._fonte_tem_dinamica(a)))):
            # 2.2.13 (460, rc3): o cálculo usava coluna derivada ausente da base gravada e a montagem caía no 98
            inv = la._evidencia_automatica_inviavel(a, base.parent)
            interno = None if inv else la._texto_interno_na_base(a, base.parent)
            if interno:
                erros.append(f'EVIDENCIA_COM_TEXTO_INTERNO: {a.get("id")}: a base do achado vai inteira à aba de evidência '
                             f'do cliente e traz "…{interno}…": descreva a origem para o cliente (ex.: "ECD 2024, I250, '
                             'linha 14405"), sem caminho de arquivo de trabalho, ou declare apresentacao.fora_da_grade')
            if inv:
                erros.append(f"EVIDENCIA_AUTOMATICA_INVIAVEL: {a.get('id')}: {inv}; a evidência pela base do achado não "
                             f'se monta: calcule sobre coluna gravada na base, registre {FORMATO_EVIDENCIA} ou declare '
                             'apresentacao.fora_da_grade com o motivo')
        if estimada and not ap.get('fora_da_grade'):
            if catalogo is not None and (not item or item not in catalogo):
                erros.append(f"ESTIMADA_SEM_CATALOGO: {a.get('id')}: use em apresentacao.catalogo o Rótulo exato do "
                             "Catálogo do modelo Pool (ex.: 'PC-067 — ...') ou declare apresentacao.fora_da_grade com o "
                             'motivo (sem item correspondente no Catálogo)')
            if not a.get('evidencia') and la._fonte_tem_dinamica(a):
                erros.append(f"ESTIMADA_SEM_EVIDENCIA: {a.get('id')}: a fonte tem dinâmica; registre {FORMATO_EVIDENCIA}"
                             ' ou declare apresentacao.fora_da_grade com o motivo (ex.: depende de documento ausente)')
            continue
        if estimada:
            continue
        if catalogo is not None and item and item not in catalogo and not ap.get('fora_da_grade'):
            (erros if aprovado else avisos).append(
                f"CATALOGO_INEXISTENTE: {a.get('id')}: '{str(item)[:70]}' não está no Catálogo do modelo Pool"
                + (' (achado confirmado não entra na grade)' if aprovado else ''))
        if not aprovado:
            continue
        if catalogo is not None and not item:
            erros.append(f"APROVADO_SEM_CATALOGO: {a.get('id')}: informe apresentacao.catalogo com um item do Catálogo do Pool")
        if not a.get('evidencia') and la._fonte_tem_dinamica(a):
            erros.append(f"APROVADO_SEM_EVIDENCIA: {a.get('id')}: a fonte tem dinâmica; registre evidencia="
                         '{"tipo": "consulta", "aba_origem": <aba da dinâmica>, "celula_valor": ..., "formulas": {...}}')
    return erros, avisos


def _texto_achado(a):
    return json.dumps({k: a.get(k) for k in ('id', 'filtros', 'calculo', 'apresentacao', 'pendencias')}, ensure_ascii=False)


PENDENCIA_CAMPOS = ('documento', 'destrava', 'fontes_lidas')


def controles_indicios(achados, spec, base):
    """Investigação obrigatória dos indícios (Diego, 24/11/2026, encerramento da engenharia). Todo indício de rotina
    determinística tem destino antes de fechar, e o destino é um destes:
      - achado que cite o id do indício (AP_<rotina> sozinho só basta quando a rotina tem um indício), quantificado
        (confirmado ou estimado) quando o indício traz valor; achado sem valor exige pendência externa no próprio achado;
      - descarte com fundamento: `julgamento.indicios_descartados[<id>] = {"motivo": ..., "contraprova": ...}`;
      - pendência externa específica: `julgamento.indicios_pendentes[<id>] = {"documento", "destrava", "fontes_lidas": [...],
        "trabalho_local_esgotado": true}` (só depois de esgotado o trabalho local).
    Fora disso é ERRO: `fechar.py` não conclui e nada vira tarefa de investigação para o Diego."""
    erros, avisos = [], []
    idx = Path(base) / 'papeis'
    if not idx.is_dir():
        return erros, avisos
    textos = [(a, _texto_achado(a)) for a in achados]
    descartes = spec.get('indicios_descartados') or {}
    pendentes = spec.get('indicios_pendentes') or {}
    for papel in sorted(idx.glob('*.json')):
        try:
            pj = json.loads(papel.read_text(encoding='utf-8'))
        except (OSError, ValueError) as erro:
            erros.append(f'PAPEL_ILEGIVEL: {papel.name} ({type(erro).__name__}): rode as rotinas de novo (rodar_rotinas.py) '
                         'para conferir os indícios dessa rotina')
            continue
        if not isinstance(pj, dict) or pj.get('estado') != 'com_indicio':
            continue
        rotina = pj.get('rotina') or papel.stem
        # homologação de descoberta (caso de referência): um achado sobre AP_<rotina> não dá destino a todos os indícios dela;
        # com mais de um indício, o achado precisa citar o id (o P1 passou assim, coberto por outro achado da rotina)
        cobre_ap = len(pj.get('indicios') or []) == 1
        for ind in pj.get('indicios') or []:
            iid = str(ind.get('id') or '')
            v = ind.get('valor_referencia')
            ref = f' (referência {v:,.2f})' if isinstance(v, (int, float)) else ''
            citam = [a for a, txt in textos if iid and iid in txt]
            if not citam and cobre_ap:
                citam = [a for a in achados if str(a.get('consulta')) == f'AP_{rotina}']
            if citam:
                sem_valor = [a for a in citam if a.get('valor') is None and not a.get('faixa') and not a.get('pendencias')]
                if isinstance(v, (int, float)) and v > 0 and len(sem_valor) == len(citam):
                    erros.append(f'INDICIO_SEM_QUANTIFICACAO: {rotina}/{iid}{ref}: o achado '
                                 f'{", ".join(str(a.get("id")) for a in citam)} está sem valor e sem pendência externa; estime com '
                                 'a base da rotina ou registre no achado o documento externo que destrava o cálculo')
                continue
            d = descartes.get(iid) or {}
            if d.get('motivo') and d.get('contraprova'):
                continue
            p = pendentes.get(iid)
            if isinstance(p, dict):
                falta = [k for k in PENDENCIA_CAMPOS if not p.get(k)]
                if p.get('trabalho_local_esgotado') is not True:
                    falta.append('trabalho_local_esgotado=true')
                if falta:
                    erros.append(f'INDICIO_PENDENCIA_INCOMPLETA: {rotina}/{iid}: pendência externa exige {", ".join(falta)}; '
                                 'o trabalho local possível é feito antes de fechar')
                # R25 (regra do Diego, 29/11/2026, caso de referência): indício com valor de referência material não fica só como
                # pendência documental. Calcula-se a estimativa com o que existe e lança-se o achado estimado,
                # condicionado à validação documental; só a impossibilidade de estimar, registrada, dispensa
                elif isinstance(v, (int, float)) and v >= 3000 and len(str(p.get('sem_base_de_calculo') or '').strip()) < 60:
                    erros.append(f'INDICIO_PENDENCIA_COM_VALOR: {rotina}/{iid}{ref}: há base para estimar. Registre o achado '
                                 'estimado que cite o id (valor com a base disponível, memória, documentos e o que faremos ao '
                                 'recebê-los); a pendência documental não substitui a oportunidade. Só sem base de cálculo, '
                                 'diga por quê em indicios_pendentes.<id>.sem_base_de_calculo')
                continue
            erros.append(f'INDICIO_SEM_DESTINO: {rotina}/{iid}{ref}: investigue e registre achado quantificado que cite o id, '
                         'descarte com motivo e contraprova (julgamento.indicios_descartados) ou pendência externa específica '
                         '(julgamento.indicios_pendentes)')
    return erros, avisos


TESES_CONTROVERTIDAS = Path(__file__).resolve().parent.parent / 'references' / 'teses_controvertidas.json'


def controles_teses(achados, spec, arquivo=TESES_CONTROVERTIDAS):
    """Natureza em controvérsia (Diego, 24/11/2026, O_PRE da caso de referência): enquanto a tese registrada em
    `references/teses_controvertidas.json` estiver `em_controversia`, a oportunidade fica no diagnóstico como
    nao_pacificado (grau Alto, via com acao_judicial) e não entra na autorização administrativa do Termo. Outra natureza
    é ERRO. Não decide a tese: só impede que a linha saia do diagnóstico como pacificada antes da decisão do Diego."""
    erros = []
    try:
        reg = json.loads(Path(arquivo).read_text(encoding='utf-8'))
    except FileNotFoundError:
        return erros
    except (OSError, ValueError) as erro:
        return [f'TESES_CONTROVERTIDAS: {Path(arquivo).name} ilegível ({type(erro).__name__}): {erro}']
    teses = [x for x in reg.get('teses') or [] if x.get('situacao') == 'em_controversia']
    if not teses:
        return erros
    carteira = spec.get('carteira') or {}
    por_id = {str(a.get('id')): a for a in achados}
    for i, c in carteira.items():
        if not isinstance(c, dict):
            continue
        a = por_id.get(str(i)) or {}
        if str(a.get('tipo') or '').lower().startswith('risco'):
            continue
        txt = _texto_achado(a) + json.dumps({k: c.get(k) for k in ('fundamento', 'tese')}, ensure_ascii=False)
        for x in teses:
            rc = x.get('reconhece') or {}
            casa = c.get('tese') == x.get('id') or any(k in txt for k in rc.get('indicios') or [])
            if not casa and rc.get('regex'):
                casa = bool(re.search(rc['regex'], txt, re.I)) and all(re.search(e, txt, re.I) for e in rc.get('exige') or [])
            if casa and c.get('natureza') != x.get('natureza_enquanto_em_controversia', 'nao_pacificado'):
                erros.append(f'TESE_CONTROVERTIDA: {i} ({x.get("id")}): natureza em controvérsia ainda não resolvida pelo Diego '
                             f'({"; ".join(x.get("fontes") or [])}). Mantenha a oportunidade no diagnóstico como nao_pacificado, '
                             'grau Alto e via com acao_judicial, fora da autorização administrativa do Termo; não reclassifique '
                             'por conta própria')
    return erros


def controles_cfop(achados):
    avisos = []
    for a in achados:
        if a.get('tipo') != 'Oportunidade':
            continue
        texto = json.dumps(a.get('filtros') or {}, ensure_ascii=False) + json.dumps(a.get('calculo') or {}, ensure_ascii=False)
        hit = [c for c in CFOP_TRANSFERENCIA if c in texto]
        if hit:
            avisos.append(f'{a.get("id")}: CFOP de transferência de crédito ({", ".join(hit)}) no recorte de oportunidade; '
                          'confirme que não é transferência de saldo (revisão de 24/11, A4)')
    return avisos


RX_JURIDICO = re.compile(r'(Tema\s*\d|S[úu]mula|\bSTF\b|\bSTJ\b|\bCARF\b|REsp|\bRE\s*\d|precedente|jurisprud|'
                         r'decidid[oa]\s+contra|vedad[oa]|veda[çc][ãa]o|\btese\b|n[ãa]o\s+(?:se\s+)?aplica|n[ãa]o\s+aplicad[oa]|'
                         r'n[ãa]o\s+pacificad|monof[áa]sic|al[íi]quota\s+zero|n[ãa]o\s+gera\s+cr[ée]dito|sem\s+direito\s+a\s+cr[ée]dito|'
                         r'n[ãa]o\s+d[áa]\s+direito)', re.I)
TESES_OBRIGATORIAS = Path(__file__).resolve().parent.parent / 'references' / 'teses_obrigatorias.json'
VALOR_ANALISE_ECONOMICA = 100000


def controles_amplitude(achados, spec, arquivo=TESES_OBRIGATORIAS):
    """Diretriz de amplitude (Diego, 25/11/2026). Ponto de tese obrigatória não se encerra por fundamento jurídico sem
    hipótese registrada (Oportunidade citada pelo id: confirmada, estimada, a apurar ou juridicamente impedida).
    Devolve (pendencias, avisos)."""
    pend, avisos = [], []
    try:
        pontos = json.loads(Path(arquivo).read_text(encoding='utf-8')).get('pontos') or {}
    except (OSError, ValueError):
        return pend, [f'[AVISO] teses obrigatórias ilegíveis ({arquivo})']
    oportunidades = {a['id'] for a in achados if a.get('tipo') == 'Oportunidade'}
    for ponto, rotulo in pontos.items():
        r = (spec.get('resultados_checklist') or {}).get(ponto)
        if not isinstance(r, dict) or r.get('estado') not in ('sem_achado', 'inaplicavel'):
            continue
        texto = ' '.join(str(r.get(k) or '') for k in ('resultado', 'fato', 'fundamento', 'criterio'))
        citadas = {i for i in re.findall(r'\b[OR]\d+[A-Z]?\b', texto) if i in oportunidades}
        if RX_JURIDICO.search(texto) and not citadas:
            pend.append(f'DESCARTE_JURIDICO_SEM_REGISTRO: {ponto} ({rotulo}) encerrado por fundamento jurídico sem hipótese '
                        'registrada. Registre a Oportunidade (não pacificada ou juridicamente impedida, com apresentacao.impedimento '
                        'e o valor teórico) e cite o id no ponto; precedente ou vedação não descarta, classifica.')
    for i, d in (spec.get('indicios_descartados') or {}).items():
        motivo = str((d or {}).get('motivo') or '')
        if RX_JURIDICO.search(motivo):
            avisos.append(f'DESCARTE_JURIDICO_DE_INDICIO: {i} descartado por fundamento jurídico ({motivo[:90]}); '
                          'se houver valor, registre como hipótese juridicamente impedida (valor teórico segregado).')
    carteira = spec.get('carteira') or {}
    for a in achados:
        c = carteira.get(a['id']) or {}
        if (a.get('tipo') == 'Oportunidade' and c.get('natureza') == 'nao_pacificado' and not c.get('analise_economica')
                and not (a.get('apresentacao') or {}).get('impedimento') and float(a.get('valor') or 0) >= VALOR_ANALISE_ECONOMICA):
            avisos.append(f'ANALISE_ECONOMICA_AUSENTE: {a["id"]} é tese não pacificada relevante sem '
                          'carteira.<id>.analise_economica (references/inteligencia-financeira.md)')
    return pend, avisos


def ids_para_existencia(especificacao, achados):
    """Ids contra os quais a sobreposição confere a existência: na especificação completa (90, fechamento), os achados
    dela; na parcial do aceite (saidas/NN/_teste), os do ticket mais os externos completos, ou None (fica para o 90)."""
    todos = {a.get('id') for a in achados}
    if Path(especificacao).parent.name != '_teste':
        return todos
    ext = Path(especificacao).parent / 'ids_externos.json'
    return (todos | set(json.loads(ext.read_text(encoding='utf-8')))) if ext.is_file() else None


def validar(especificacao, executar_recortes=True):
    from contrato import carregar_spec
    r = dict(erros=[], pendencias=[], avisos=[], etapas={}, itens=[])
    try:
        spec, raiz, saida = carregar_spec(especificacao)
    except Exception as erro:          # contrato inválido: devolve o motivo em vez de parar sem explicação
        r['erros'].append(f'ESPECIFICACAO: {type(erro).__name__}: {erro}')
        return _estruturar(r, [])
    estruturadas = []                  # pendências dos gates do motor com tipo e chave (dict), na ordem em que saem
    e, a = estrutura(spec, raiz, saida, especificacao)
    r['erros'] += e
    r['avisos'] += a
    r['etapas']['estrutura'] = 'ok' if not e else 'erro'
    try:
        from carteira_painel import validar_estrategia_pendencias
        r['erros'] += validar_estrategia_pendencias((spec.get('painel') or {}))
    except ImportError as erro:
        r['avisos'].append(f'[AVISO] validação da estratégia indisponível: {erro}')
    if not executar_recortes or e:
        if e:
            r['avisos'].append('recortes não executados: corrija os erros de estrutura primeiro')
        return _estruturar(r, estruturadas)
    tmp = Path(tempfile.mkdtemp(prefix='validacao_', dir=str(saida) if Path(saida).exists() else None))
    try:
        from levantamento import Contexto, executar_recortes as executar
        ctx = Contexto(especificacao)
        ctx.verificar_conteudo = True     # mesmo critério do motor: consulta conferida pelo conteúdo (verificacao.py)
        ctx.saida = tmp
        try:
            executar(ctx)
            r['etapas']['recortes'] = f'ok ({len(ctx.achados)} achados)'
            try:                         # 2.3.5 (auditoria da 112): a mesma função do motor; antes só o motor acusava
                from diagnosticar import consultas_fora_da_leitura
                consultas_fora_da_leitura(spec, ctx.fontes)
            except ValueError as erro:
                r['erros'].append(f'CONSULTA_FORA_DA_LEITURA: {erro}')
        except Exception as erro:      # erro do recorte do cliente: mostra a linha, segue com o que foi registrado
            tb = traceback.extract_tb(erro.__traceback__)
            onde = next((f'{Path(f.filename).name}:{f.lineno}' for f in reversed(tb) if 'recortes' in f.filename.lower()), '')
            r['erros'].append(f'RECORTES {onde}: {type(erro).__name__}: {erro}')
            r['etapas']['recortes'] = 'erro'
        achados = list(ctx.achados)
        if r['etapas'].get('recortes', '').startswith('ok'):
            try:
                from trilhas_auto import gravar_achados_execucao
                gravar_achados_execucao(especificacao, spec, Path(raiz), achados)
            except (OSError, ValueError, KeyError, TypeError) as erro:
                r['avisos'].append(f'[AVISO] achados da validação não compartilhados com as trilhas ({erro})')
        from frentes import avaliar_cobertura
        from familias import avaliar_investigacao, carregar_familias
        from carteira import avaliar_carteira
        cob = avaliar_cobertura(spec, raiz, achados, estrito=False)
        cat = carregar_familias()
        inv = avaliar_investigacao(spec, achados, cat)
        cart = avaliar_carteira(spec, achados, inv, cat)
        for gate in (cob, inv, cart):
            lista = list((gate or {}).get('pendencias', []))
            r['pendencias'] += [_msg(p) for p in lista]
            estruturadas += [p for p in lista if isinstance(p, dict)]
        r['avisos'] += [_msg(p) for p in (cart or {}).get('avisos', [])][:20]
        r['avisos'] += [m for it in (cart or {}).get('itens', []) for m in (it.get('avisos_controle') or [])]
        e24, a24 = controles_024(achados, raiz, spec)
        r['erros'] += e24
        import controles_deterministicos as CD   # P0-13: o que se verifica por cálculo não fica para o julgamento
        e_cd, a_cd = CD.controles(achados, raiz)
        r['erros'] += e_cd
        r['avisos'] += a_cd
        r['avisos'] += a24 + controles_cfop(achados) + controles_classe(achados, raiz, spec)
        e_ind, a_ind = controles_indicios(achados, spec, Path(raiz) / '2. Diagnóstico' / '_Análise das consultas' / '_base')
        r['erros'] += e_ind + controles_teses(achados, spec)
        r['avisos'] += a_ind
        e_ent, a_ent = controles_entrega(achados, raiz)
        r['erros'] += e_ent
        import totalizacao as TZ           # 2.3.4 (112): sobreposição fora do formato parava o motor do 94 sem chave
        # 2.3.8 (112: falso SOBREPOSICAO_INEXISTENTE na revalidação): a especificação parcial do aceite (saidas/NN/_teste)
        # só tem os achados do próprio ticket. Ali a existência do id de outro ticket só se confere com os ids externos
        # completos (todos os outros produtores concluídos, gravados pelo testar); sem eles, quem decide é o 90.
        ids_conhecidos = ids_para_existencia(especificacao, achados)
        r['erros'] += TZ.validar(achados, ids_conhecidos)
        # 2.3.9 (112: premissas com "O13F", "O2_ARMAZ_FRETE_2025" e "R1_F100_EXTEMP_4T24" e Item "saldo_credor_quebra"
        # só caíam na conferência do 98): a MESMA checagem de linguagem do 98 roda no aceite, sobre o texto ao cliente
        # que esta especificação produz; ids de outro ticket entram quando os externos estão completos (senão, no 90)
        from conferir_entrega import linguagem_cliente, textos_ao_cliente
        lista_ids = sorted(i for i in (ids_conhecidos or {a.get('id') for a in achados}) if i)
        for onde, texto in textos_ao_cliente(spec, {'achados': achados}):
            for problema in linguagem_cliente(texto, lista_ids):
                r['erros'].append(f'TEXTO_AO_CLIENTE: {onde.split(".")[0]}: {onde}: {problema}')
        import manifesto_bat as MB         # 2.3.4 (CLIENTE_910 119): valor afetado ou comprometido pelo BAT não é base comprovada
        r['erros'] += MB.controles(achados, raiz)
        # 2.3.14 (caso de referência, CLIENTE_910 119): memória reproduzível, classe pela prova e teto de recuperação entre achados
        import memoria as MEM
        import teto_recuperacao as TETO
        r['erros'] += MEM.controles(achados, raiz, spec)
        r['erros'] += TETO.controles(achados, raiz)
        r['avisos'] += a_ent
        p_amp, a_amp = controles_amplitude(achados, spec)
        r['pendencias'] += p_amp
        r['avisos'] += a_amp
        try:
            import aprendizado
            _, e_ap = aprendizado.validar(Path(raiz))
            r['avisos'] += [f'APRENDIZADO: {m}' for m in e_ap]
        except (OSError, ValueError) as erro:
            r['avisos'].append(f'[AVISO] aprendizado.json ilegível: {erro}')
        r['etapas']['gates'] = 'ok'
    except Exception as erro:          # falha da própria validação: código 2, motivo visível
        r['erros'].append(f'[ERRO] validação interrompida: {type(erro).__name__}: {erro}')
        r['etapas']['gates'] = 'interrompida'
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return _estruturar(r, estruturadas)


def _estruturar(r, estruturadas):
    """`itens`: cada erro e pendência uma vez, com nível, tipo e chave (a chave vem do gate do motor; texto solto fica
    com chave nula). As listas de texto continuam iguais para quem já as lê."""
    vistos = {_msg(p) for p in estruturadas}
    r['itens'] = ([_item('erro', m) for m in r['erros']] + [_item('pendencia', p) for p in estruturadas]
                  + [_item('pendencia', m) for m in r['pendencias'] if m not in vistos])
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('especificacao')
    ap.add_argument('--sem-recortes', action='store_true')
    ap.add_argument('--json', default='')
    a = ap.parse_args(argv)
    r = validar(a.especificacao, executar_recortes=not a.sem_recortes)
    prioridade = ('INDICIO_SEM', 'ESTIMADA_SEM', 'SIEF_SEM', 'VIA_JUDICIAL', 'PAGAMENTO_SEM', 'CATALOGO')   # assertividade antes de forma
    r['avisos'].sort(key=lambda m: (not m.startswith(prioridade), 'CFOP' not in m))
    if a.json:
        Path(a.json).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"Validação prévia: {len(r['erros'])} erro(s) · {len(r['pendencias'])} pendência(s) · {len(r['avisos'])} aviso(s) · "
          + ' · '.join(f'{k} {v}' for k, v in r['etapas'].items()))
    for rotulo, lista, n in (('ERRO', r['erros'], 25), ('PENDENCIA', r['pendencias'], 25), ('AVISO', r['avisos'], 10)):
        for m in lista[:n]:
            print(f'[{rotulo}] {m[:300]}')
        if len(lista) > n:
            print(f'… mais {len(lista) - n} ({rotulo.lower()}); use --json para a lista completa')
    if any(m.startswith('[ERRO] validação interrompida') for m in r['erros']):
        return 2
    return 1 if r['erros'] or r['pendencias'] else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
