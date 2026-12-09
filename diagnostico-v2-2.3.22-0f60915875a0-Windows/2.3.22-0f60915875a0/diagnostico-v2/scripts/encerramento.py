"""Encerramento por entregável (2.2.13): o diagnóstico não está entregue só porque todo ticket está done.

Cada entregável tem existência, integridade, conteúdo e vínculo ao pacote final comprovados:

- tecnico     o pacote final (o que tem revisao_independente.json) concluído, com cobertura completa;
- pf          o lançador do painel gravado e apontando para um lançador que existe;
- sumario     a planilha montada pelo motor para ESTE pacote (apresentacoes/<pacote>/), legível, igual ao candidato da
              montagem (conferir_entrega.conferir_sumario) e com toda oportunidade e risco ativo do pacote presente:
              na grade, no quadro de pendentes ou nas frentes fora da grade (nada some em silêncio);
- evidencias  cada linha da grade com a aba de evidência na planilha;
- email       o e-mail do pacote (md e html), gerado depois do pacote e conferido pelo conferir_entrega (sem falha);
- externas    o que depende de terceiro: documentos do pedido (95), nome do parceiro, modelo do Sumário ausente.

Uso: python encerramento.py "<cliente>" [--alcance pf|sumario] [--json <saida>]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

MARCADOR_PARCEIRO = re.compile(r'\[nome do parceiro\]', re.I)


def _ler(p: Path, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def pacote_final(an: Path):
    pac = sorted((an / 'Execucoes PF' / 'diagnosticos').glob('*/revisao_independente.json'),
                 key=lambda p: p.stat().st_mtime)
    return pac[-1].parent if pac else None


def pacote_mais_recente(an: Path):
    """O pacote que o 92 revisa: o mais recente gerado pelo 91, com ou sem revisão registrada. P0-13: o 92 usava
    pacote_final, que exige revisao_independente.json; na primeira rodada não havia, e o gate da revisão não rodava."""
    pac = sorted((an / 'Execucoes PF' / 'diagnosticos').glob('*/achados.json'), key=lambda p: p.stat().st_mtime)
    return pac[-1].parent if pac else None


def _montagem(an: Path, pacote: Path):
    """(montagem.json, arquivo montado) da última tentativa concluída deste pacote."""
    pasta = an / 'Execucoes PF' / 'apresentacoes' / pacote.name
    melhor = None
    for est in pasta.glob('*/estado.json'):
        e = _ler(est, {}) or {}
        from arquivos_producao import fonte
        arq = fonte(an.parent.parent, e.get('arquivo') or '')
        if e.get('estado') == 'concluída' and arq.is_file():
            if melhor is None or arq.stat().st_mtime > melhor[1].stat().st_mtime:
                melhor = (_ler(est.parent / 'montagem.json', {}) or {}, arq)
    return melhor or ({}, None)


def _texto_planilha(arq: Path):
    import openpyxl
    wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)
    try:
        abas = list(wb.sheetnames)
        txt = []
        for ws in wb.worksheets:
            for linha in ws.iter_rows(values_only=True):
                txt += [str(v) for v in linha if v not in (None, '')]
        return abas, '\n'.join(txt)
    finally:
        wb.close()


def bloqueios_aprovacao(cli):
    from arquivos_producao import tracker
    marcador = tracker(Path(cli) / '2. Diagnóstico') / 'saidas' / '93' / 'bloqueio-aprovacao.json'
    historico = _ler(marcador.with_name('verificacao.json'), {}) or {}
    if not marcador.is_file() and not historico:
        return []
    import tickets as T
    import auditoria_pareto as AP
    tr = T.Tracker(Path(cli))
    escopo = AP.apontamentos(tr)
    ativos = AP.verificados(tr, historico.get('itens') or {}, escopo)
    pend = []
    faltam = [k for k in escopo if k not in ativos]
    for k, r in ativos.items():
        if r.get('estado') not in AP.ESTADOS_FINAIS:
            pend.append(f'{k}: {r.get("falta") or r.get("evidencia") or "divergência sem resolução"}')
    if marcador.is_file():
        r = _ler(marcador)
        if not isinstance(r, dict) or not isinstance(r.get('bloqueios'), list):
            return pend + ['Registro de divergências da auditoria ilegível']
        itens = r['bloqueios']
    else:
        itens = [dict(v, id=k) for k, v in (historico.get('itens') or {}).items()
                 if isinstance(v, dict) and v.get('estado') in {'reaberto', 'divergencia'}]
    for v in itens:
        if not isinstance(v, dict):
            pend.append('Divergência sem identificação')
        elif not AP.vigente(tr, escopo.get(v.get('id')), v):
            pend.append(f'{v.get("id")}: bloqueio histórico sem vínculo com a revisão atual. Conferir separadamente.')
    if faltam:
        pend.append('Verificação sem vínculo comprovado na rodada atual: ' + ', '.join(faltam))
    return pend


def alvo_pf(cmd: Path) -> tuple[bool, str]:
    """Valida os lançadores gerados para o painel direto e para o menu legado do BAT."""
    if not cmd.is_file():
        return False, 'abrir_pf.cmd ausente'
    texto = cmd.read_text(encoding='utf-8-sig', errors='replace')
    variaveis = {nome.upper(): Path(valor.replace('%%', '%')) for nome, valor in
                re.findall(r'^\s*set "([A-Za-z_]+)=([^"\r\n]+)"', texto, re.M | re.I)}
    if 'PAINEL' in variaveis:
        if str(variaveis.get('PASTA')) in ('%~dp0.', '%~dp0..'):
            import fechar
            interno = cmd.name.lower() == 'abrir_pf.cmd'
            if cmd.read_bytes() != fechar.conteudo_pf(interno):
                return False, 'Atalho divergente do lançador oficial'
            return True, 'Painel Final pela publicação canônica vigente'
        invalidos = [nome for nome in ('PY', 'PAINEL', 'SKILL', 'PASTA') if nome not in variaveis or
                     not (variaveis[nome].is_file() if nome in ('PY', 'PAINEL') else variaveis[nome].is_dir())]
        if invalidos:
            return False, f'abrir_pf.cmd com destinos inválidos: {", ".join(invalidos)}'
        return True, f'abrir_pf.cmd presente; painel {variaveis["PAINEL"]}'
    if 'LANCADOR' in variaveis:
        lancador = variaveis['LANCADOR']
        return lancador.is_file(), f'abrir_pf.cmd presente; lançador {lancador}'
    return False, 'abrir_pf.cmd presente; painel e lançador ausentes'


def verificar(cliente, alcance='sumario', exigir_98=True) -> dict:
    cli = Path(cliente)
    d = cli / '2. Diagnóstico'
    an = d / '_Análise das consultas'
    out = {}

    def item(nome, ok, evidencia, detalhe=None):
        out[nome] = {'ok': bool(ok), 'evidencia': evidencia, **({'detalhe': detalhe} if detalhe else {})}

    bloqueios = bloqueios_aprovacao(cli)
    if bloqueios:
        item('auditoria', False, 'aprovação definitiva bloqueada por divergência material', bloqueios)
        return {**out, 'entregue': False}

    pac = pacote_final(an)
    if pac is None:
        item('tecnico', False, 'nenhum pacote final com revisão independente registrada')
        out['entregue'] = False
        return out
    dg = _ler(pac / 'diagnostico.json', {}) or {}
    estado = str(dg.get('estado') or '')
    velho = []
    try:                                     # 2.2.18 (454): o pacote final tem de refletir as saídas atuais dos tickets
        import tickets as T
        tr = T.Tracker(cli)
        if tr.existe():
            velho = T._juncao_atual(tr)
            fech, jj = tr.base / 'fechamento.json', tr.raiz / 'juntar.json'
            if not velho and fech.is_file() and jj.is_file() and fech.stat().st_mtime < jj.stat().st_mtime:
                velho = ['o fechamento é anterior à última junção']
            if (tr.saida('96') / 'conferencia.json').is_file():        # 2.3.0: entrega assinada e intacta
                velho += [f'96: {x}' for x in T.checar_assinatura_96(tr, comercial=alcance == 'pf')]
            # 2.3.0: o pacote é da versão fixada desta execução (skill_versao.json do motor × manifesto publicado)
            import versoes
            pin = versoes.versao_da_execucao(tr.raiz)
            man = _ler(Path(pin['caminho']) / 'manifesto.json', {}) if pin and pin.get('caminho') else {}
            skv = (_ler(pac / 'skill_versao.json', {}) or {}).get('arquivos') or {}
            # só pacote gerado depois da fixação (ou da última migração registrada) tem de ser da versão fixada; o
            # anterior é de uma versão já registrada na transição (2.3.1, 453: pacote da 2.2.19 adotada na 2.3.0)
            marcos = [pin.get('fixada_em')] + [m.get('em') for m in (pin.get('migracoes') or [])] if pin else []
            marco = max((m for m in marcos if m), default='')
            from datetime import datetime as _dtt
            gerado = _dtt.fromtimestamp((pac / 'achados.json').stat().st_mtime).isoformat(timespec='seconds')
            if man and skv and gerado >= marco:
                dif = [k for k, v in skv.items() if man.get(f'diagnostico-v2/{k}') not in (None, v)]
                if dif:
                    velho.append(f'pacote gerado por outra versão da skill: {len(dif)} arquivo(s) diferente(s) da '
                                 f'versão fixada {pin.get("versao")} (ex.: {dif[0]})')
    except Exception as erro:                # noqa: BLE001
        velho = [f'não conferi a atualidade do pacote: {type(erro).__name__}: {erro}']
    item('tecnico', estado.startswith('conclu') and dg.get('cobertura') == 'cobertura_completa' and not velho,
         f'pacote {pac.name}: estado {estado}, {dg.get("cobertura")}', velho or None)

    item('pf', *alvo_pf(an / 'abrir_pf.cmd'))

    externas = []
    from arquivos_producao import tracker
    pedido = tracker(d) / 'pedido-documentos.md'
    if pedido.is_file():
        docs = [ln for ln in pedido.read_text(encoding='utf-8').splitlines() if re.match(r'\s*[-*] ', ln)]
        if docs:
            externas.append(f'{len(docs)} documento(s) pedidos ao cliente (pedido-documentos.md)')

    if alcance == 'sumario':
        montagem, arq = _montagem(an, pac)
        modelo = _ler(an / '_base' / 'modelo_sumario.json', {}) or {}
        if arq is None:
            item('sumario', False, f'nenhuma planilha montada para o pacote {pac.name}',
                 [modelo.get('motivo') or 'rode sumario_pacote.py "<cliente>" (modelo do escritório pelo modelos.py)'])
            item('evidencias', False, 'sem Sumário montado')
        else:
            from conferir_entrega import conferir_sumario
            import modelos
            falhas = conferir_sumario(pac, arq)
            fmt = modelos.formato_do_arquivo(arq)          # os dois formatos, pela estrutura (não pelo nome)
            if fmt is None:
                falhas.append(f'SUMARIO-FORMATO-DESCONHECIDO: {arq.name} não tem a estrutura do Pool nem a do SK')
            elif modelo.get('formato') and fmt != modelo['formato']:
                falhas.append(f'SUMARIO-FORMATO-TROCADO: montado como {fmt}, o modelo resolvido é {modelo["formato"]}')
            try:
                abas, texto = _texto_planilha(arq)
            except Exception as erro:             # noqa: BLE001
                abas, texto = [], ''
                falhas.append(f'SUMARIO-ILEGIVEL: {type(erro).__name__}: {erro}')
            reg = _ler(pac / 'achados.json', {}) or {}
            from carteira_automatica import titulo_de
            econ = {x['id']: x for x in ((_ler(pac / 'carteira.json', {}) or {}).get('itens') or [])}
            # montagem.json guarda o componente inteiro (dict com "id"); o layout guarda só o id
            na_grade = {(c.get('id') if isinstance(c, dict) else c) for ln in montagem.get('linhas') or []
                        for c in ln.get('componentes') or []}
            pendentes = {x.get('id') for x in montagem.get('pendentes_validacao') or []}
            sumidos = []
            for a in reg.get('achados') or []:
                if a.get('status') == 'cancelado' or a['id'] in na_grade or a['id'] in pendentes:
                    continue
                if titulo_de(a, econ.get(a['id']) or {}) not in texto:
                    sumidos.append(a['id'])
            if sumidos:
                falhas.append('SUMARIO-OMITE: ' + ', '.join(sumidos) + ' não aparecem na grade, no quadro de pendentes '
                              'nem nas frentes fora da grade')
            item('sumario', not falhas, f'{arq.name} (formato {fmt}; {len(na_grade)} na grade, {len(pendentes)} no '
                                        f'quadro de pendentes) do pacote {pac.name}', falhas or None)
            sem_aba = [ln.get('aba') for ln in montagem.get('linhas') or [] if ln.get('aba') and ln['aba'] not in abas]
            # 2.3.14 (caso de referência): cada valor se reconstrói pela memória do pacote; achado com valor sem aba de memória
            # (grade: "Mem <id>"; quadro: "Ev_<id>") no Sumário reprova
            import memoria as MEM
            prob_mem, _ = MEM.conferir_pacote(pac)
            sem_mem = []
            for ln in montagem.get('linhas') or []:
                for c in ln.get('componentes') or []:
                    if isinstance(c, dict) and c.get('valor') is not None and c.get('memoria_aba') not in abas:
                        sem_mem.append(c.get('id'))
            # SK: quadro de pendentes com "Ev_<id>"; Pool: frentes fora da grade com "Mem <id>"
            for p in (montagem.get('pendentes_validacao') or []) + (montagem.get('frentes_fora') or []):
                if p.get('valor') is not None and not ({('Ev_' + str(p.get('id')))[:31], ('Mem ' + str(p.get('id')))[:31]} & set(abas)):
                    sem_mem.append(p.get('id'))
            det = (['aba de evidência ausente: ' + ', '.join(sem_aba)] if sem_aba else []) + prob_mem \
                + (['achado com valor sem a aba da memória de cálculo no Sumário: ' + ', '.join(map(str, sem_mem))] if sem_mem else [])
            item('evidencias', not det and not falhas,
                 f'{len(montagem.get("linhas") or [])} linha(s) da grade com aba de evidência; memórias recalculadas '
                 'a partir do pacote', det or None)

        emails = sorted(d.glob('E-mail Diagnóstico*.html'))
        md = sorted(d.glob('E-mail Diagnóstico*.md'))
        if not emails:
            item('email', False, 'e-mail (.html) ausente em 2. Diagnóstico')
        else:
            html = emails[-1]
            from conferir_entrega import conferir
            falhas, _ = conferir(pac, email=html)
            recente = html.stat().st_mtime >= (pac / 'achados.json').stat().st_mtime
            if not recente:
                falhas.append('EMAIL-ANTERIOR-AO-PACOTE: o e-mail foi gerado antes do pacote final')
            corpo = (md[-1].read_text(encoding='utf-8', errors='replace') if md else '') + \
                html.read_text(encoding='utf-8', errors='replace')
            if MARCADOR_PARCEIRO.search(corpo):
                externas.append('nome e contato do parceiro (A/C) a preencher no e-mail')
            item('email', not falhas, f'{html.name} conferido contra o pacote {pac.name}', falhas or None)
        if modelo.get('origem') == 'oficial_central':
            externas.append(f'Sumário montado no modelo oficial central {modelo.get("escritorio")} v'
                            f'{modelo.get("versao_central")} (a pasta do cliente não tinha o modelo)')
        externas += [f'modelo do Sumário: {p}' for p in modelo.get('pendencias') or []]

    if alcance == 'sumario':
        # 2.3.11 (112: encerramento declarou entregue um Sumário que o aceite do 98 recusava por texto interno)
        try:
            import tickets as T
            tr = T.Tracker(cli)
            if tr.existe():
                for f in T._checar_texto_interno(tr):
                    alvo = 'email' if 'e-mail' in f else 'sumario'
                    if alvo in out:
                        out[alvo]['ok'] = False
                        out[alvo]['detalhe'] = (out[alvo].get('detalhe') or []) + [f]
                t98 = next((t for t in tr.tickets() if t.id == '98'), None)
                # o próprio aceite do 98 chama este verificador com exigir_98=False (2.3.12: senão o 98 nunca fecha)
                if exigir_98 and t98 is not None and t98.status != 'done':
                    out['sumario']['ok'] = False
                    out['sumario']['detalhe'] = (out['sumario'].get('detalhe') or []) + [
                        f'ticket 98 em {t98.status}: a entrega só vale com o aceite do 98 aprovado']
        except Exception as erro:          # noqa: BLE001 — sem a conferência, não declara entregue
            out.setdefault('sumario', {'ok': False, 'evidencia': ''})
            out['sumario']['ok'] = False
            out['sumario']['detalhe'] = (out['sumario'].get('detalhe') or []) + [
                f'conferência do aceite do 98 não executada: {type(erro).__name__}: {erro}']
    out['externas'] = {'ok': True, 'evidencia': externas or ['nenhuma']}
    obrig = ['tecnico', 'pf'] + (['sumario', 'evidencias', 'email'] if alcance == 'sumario' else [])
    out['pacote'] = pac.name
    out['entregue'] = all(out[k]['ok'] for k in obrig)
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('cliente')
    ap.add_argument('--alcance', choices=('pf', 'sumario'), default='sumario')
    ap.add_argument('--json')
    a = ap.parse_args()
    r = verificar(a.cliente, a.alcance)
    txt = json.dumps(r, ensure_ascii=False, indent=1)
    if a.json:
        Path(a.json).write_text(txt, encoding='utf-8')
    print(txt)
    sys.exit(0 if r.get('entregue') else 2)
