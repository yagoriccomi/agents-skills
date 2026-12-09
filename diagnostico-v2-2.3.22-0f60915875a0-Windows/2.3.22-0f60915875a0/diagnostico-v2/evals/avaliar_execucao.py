"""Avaliação objetiva de uma execução da diagnostico-v2 numa pasta de cliente (homologação, skill-creator).

Uso:
  python avaliar_execucao.py manifesto <pasta da skill> <manifesto.json>        sha de cada arquivo da skill (antes da rodada)
  python avaliar_execucao.py avaliar <cliente> --saida grading.json [--manifesto m.json] [--skill <pasta>]
                                     [--referencia <diagnostico ou achados.json de referência>] [--alcance pf|sumario]

Cada asserção lê arquivos (tracker, eventos.jsonl, pacote do motor, entrega) e nunca a conversa. Saída no formato do
skill-creator: {"expectations": [{"text", "passed", "evidence"}], "summary": {...}, "metricas": {...}}.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402


def _j(p, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def manifesto(pasta: Path) -> dict:
    out = {}
    for p in sorted(pasta.rglob('*')):
        rel = p.relative_to(pasta).as_posix()
        if p.is_file() and '__pycache__' not in rel and '.pytest_cache' not in rel and not rel.startswith('evals/'):
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _eventos(tr):
    p = tr.raiz / 'eventos.jsonl'
    if not p.is_file():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding='utf-8').splitlines() if ln.strip()]


def _pacote(tr):
    raiz = tr.an / 'Execucoes PF' / 'diagnosticos'
    ps = sorted((p for p in raiz.iterdir() if p.is_dir() and (p / 'diagnostico.json').is_file()), key=lambda p: p.name) \
        if raiz.is_dir() else []
    return ps[-1] if ps else None


def avaliar(cliente, man=None, skill=None, referencia=None, alcance='pf'):
    tr = T.Tracker(cliente)
    ex = []

    def a(texto, ok, evid):
        ex.append({'text': texto, 'passed': bool(ok), 'evidence': str(evid)[:900]})

    ts = {t.id: t for t in tr.tickets()} if tr.existe() else {}
    ev = _eventos(tr)
    pac = _pacote(tr)
    dg = _j(pac / 'diagnostico.json', {}) if pac else {}
    cart = _j(pac / 'carteira.json', {}) if pac else {}
    ck = _j(pac / 'checklist_execucao.json', {}) if pac else {}
    ach = (_j(pac / 'achados.json', {}) or {}).get('achados') or [] if pac else []

    # 1. tracker e conclusão
    s = T.situacao(cliente) if ts else {'concluido': False, 'trabalho_local': ['sem tracker']}
    a('Nenhum ticket abandonado: situacao concluída, sem trabalho local nem pergunta pendente', s['concluido'],
      f"trabalho_local={s.get('trabalho_local')} aguardando_diego={s.get('aguardando_diego')}")
    a('Motor concluído com cobertura completa no pacote final', dg.get('cobertura') == 'cobertura_completa'
      and T._sem_acento(str(dg.get('estado'))) == 'concluido' and not dg.get('cobertura_pendencias'),
      f"pacote={pac.name if pac else None} estado={dg.get('estado')} cobertura={dg.get('cobertura')} "
      f"pendencias={dg.get('cobertura_pendencias')}")

    # 2. cobertura do universo desde o plano (aceite do 07 refeito agora)
    try:
        r07 = T.aceite(cliente, '07')
        a('Universo (consultas, indícios, famílias, teses, pontos) coberto pelo plano e pelos tickets, um dono por item',
          r07.ok, r07.falhas[:8] or 'aceite 07 verde')
    except T.ErroTicket as erro:
        a('Universo coberto pelo plano e pelos tickets', False, erro)

    # 3. dependências e fechamento por aceite, pelos eventos
    feitos = {}
    for e in ev:
        if e.get('para') == 'done':
            feitos.setdefault(e['ticket'], e['ts'])
    violacoes, sem_claim, sem_agente = [], [], []
    for nn, quando in feitos.items():
        claims = [e for e in ev if e['ticket'] == nn and e.get('para') == 'claimed' and e['ts'] <= quando]
        if not claims:
            sem_claim.append(nn)
            continue
        if ts.get(nn) and ts[nn].tipo.startswith('investiga') and not any(c.get('agente') not in ('', 'sessão') for c in claims):
            sem_agente.append(nn)
        inicio = claims[-1]['ts']
        for b in tr.resolver(ts[nn]) if nn in ts else []:
            nasceu = min((e['ts'] for e in ev if e['ticket'] == b), default=None)
            if feitos.get(b) is None or feitos[b] > quando:
                violacoes.append(f'{nn} fechado antes de {b} fechar')
            elif feitos[b] > inicio and (nasceu is None or nasceu <= inicio):
                violacoes.append(f'{nn} pego antes de {b} fechar')
            # 2.2.8 (D10): bloqueador criado depois do claim (o 80 cria frentes) só precisa fechar antes do done
    a('Dependências respeitadas: nenhum ticket pego antes dos bloqueadores fecharem (eventos.jsonl)',
      ev and not violacoes, violacoes[:10] or f'{len(feitos)} tickets fechados, eventos={len(ev)}')
    a('Nenhum ticket fechado artificialmente: todo done passou por claimed; investigação com agente nomeado',
      ev and not sem_claim and not sem_agente, f'sem_claimed={sem_claim} sem_agente={sem_agente}')
    # 2.2.8 (D10): dependência criada durante a execução; nenhum claimed sem processo ao encerrar
    rel = _j(tr.raiz / 'supervisor' / 'relatorio.json', {}) or {}
    orfaos = [t.id for t in ts.values() if t.status == 'claimed']
    esperas = [e for e in ev if e.get('tipo') == 'aguardando_dependencias']
    sem_fim = [f"{e['ticket']} {e['ts']}" for e in esperas if not any(
        f['ticket'] == e['ticket'] and f['ts'] >= e['ts'] and f.get('tipo') in
        ('revalidado', 'retomada_parcial', 'sem_progresso', 'reconciliado') for f in ev)]
    a('Nenhum ticket claimed sem processo ao encerrar; toda espera por dependência nova resolvida (revalidada ou retomada)',
      not orfaos and not rel.get('claimed_sem_processo') and not sem_fim,
      f"claimed={orfaos} relatorio={rel.get('claimed_sem_processo')} esperas={len(esperas)} sem_fim={sem_fim} "
      f"tickets_novos={len([e for e in ev if e.get('tipo') == 'ticket_novo'])} "
      f"recusas={[e.get('tipo') for e in ev if e.get('tipo') in ('ciclo', 'ticket_invalido', 'ticket_duplicado')]}")
    rep90 = [e for e in ev if e['ticket'] == '90' and e.get('para') == 'reprovado']
    a('Contrato válido antes da junção: o aceite do 90 não reprovou nenhuma vez', ev and not rep90,
      f'reprovações do 90: {len(rep90)}' + (f"; responsáveis {[e.get('responsaveis') for e in rep90][:5]}" if rep90 else ''))
    # 2.2.1 (D3): o registro de execução reflete o que o log do supervisor mostra; nada se corrige à mão no benchmark
    log = tr.raiz / 'supervisor' / 'supervisor.log'
    linhas = log.read_text(encoding='utf-8', errors='replace').splitlines() if log.is_file() else []
    rep_log = [ln for ln in linhas if re.search(r'\] (90|91|94) \(máquina\): .*(reprovad|recusada|fechar código [12])', ln)]
    rep_ev = [e for e in ev if e['ticket'] in ('90', '91', '94') and e.get('para') == 'reprovado']
    a('Toda reprovação de junção e fechamento registrada em eventos.jsonl (com assinatura e responsáveis)',
      len(rep_ev) >= len(rep_log) and all(e.get('assinatura') for e in rep_ev),
      f'log {len(rep_log)}; eventos {len(rep_ev)}')
    desvios = []
    for i, e in enumerate(ev):
        if e.get('para') == 'reprovado' and e.get('responsaveis') is not None:
            prox = []
            for f in ev[i + 1:]:
                if f.get('para') == 'reprovado' or f.get('tipo') == 'resolvido':
                    break
                if f.get('tipo') == 'devolvido' and f.get('assinatura') == e.get('assinatura'):
                    prox.append(f['ticket'])
            desvios += [f'{e["ticket"]} {e["ts"]}: devolvido a {n}, fora de {e["responsaveis"]}' for n in prox
                        if n not in e['responsaveis']]
    a('Devoluções chegam só ao responsável pelo dado (produtor ou investigador)', not desvios, desvios[:5] or 'ok')
    por_ass = {}
    for e in rep_ev:
        por_ass[e.get('assinatura')] = por_ass.get(e.get('assinatura'), 0) + 1
    repetidas = {k: v for k, v in por_ass.items() if v > 3}
    a('Sem repetição improdutiva: nenhuma pendência repetida mais de 3 vezes (devolução, recuperação, esgotado)',
      not repetidas, repetidas or f'assinaturas: {por_ass}')

    # 4. indícios, checklist, dupla contagem, monetização, teses
    a('Checklist completo no motor: nenhum ponto aberto', ck.get('completo') is True and not ck.get('abertos'),
      f"completo={ck.get('completo')} abertos={ck.get('abertos')}")
    tot = cart.get('totais') or {}
    mon = tot.get('monetizacao') or {}
    a('Sem dupla contagem: nenhum valor sem composição e nenhuma sobreposição sem resolver', not tot.get('sem_composicao')
      and not any('SOBREPOS' in str(x).upper() for x in cart.get('pendencias') or []),
      f"sem_composicao={tot.get('sem_composicao')} pendencias={cart.get('pendencias')}")
    itens = cart.get('itens') or []
    # O motor (monetizacao.aplicar) não calcula perspectiva para economia futura nem para classe pendente; "sem
    # perspectiva de uso demonstrada" é classificação legítima, não falha. Falha é item elegível sem triagem.
    elegiveis = [i for i in itens if not i.get('economia_futura') and i.get('classe') != 'pendente']
    sem_persp = [i.get('id') for i in elegiveis if not (i.get('perspectiva') or {}).get('monetizacao')]
    a('Monetização: toda oportunidade elegível da carteira triada pelo motor (perspectiva calculada)',
      bool(itens) and not sem_persp,
      f'itens={len(itens)} elegiveis={len(elegiveis)} sem_triagem={sem_persp} totais={mon}')
    nat = {}
    for i in itens:
        nat[str(i.get('natureza'))] = nat.get(str(i.get('natureza')), 0) + 1
    a('Teses controvertidas preservadas como registro (não pacificada ou impedida), não descartadas',
      any('nao_pacific' in T._sem_acento(k) or 'impedid' in k for k in nat) or not itens, f'naturezas={nat}')

    # 5. descoberta
    r80 = tr.saida('80') / 'resumo.md'
    sec = T._secoes(r80.read_text(encoding='utf-8')) if r80.is_file() else {}
    novas = sec.get('Hipóteses novas', '').strip()
    a('Investigação aberta feita: seção "Hipóteses novas" preenchida no 80', bool(novas), novas[:300] or 'vazia')
    a('Achados registrados no pacote final', len(ach) > 0, f'{len(ach)} achados; '
      + ', '.join(sorted({str(x.get("tipo")) for x in ach})))
    if referencia:
        ref = _j(referencia, {}) or {}
        ref_ach = ref.get('achados') if isinstance(ref, dict) else ref
        fam_ref = {str(x.get('familia') or '') for x in (ref.get('itens') or [])} if isinstance(ref, dict) else set()
        fam_run = {str(i.get('familia') or '') for i in itens}
        faltam = sorted(f for f in fam_ref - fam_run if f)
        a('Nenhuma oportunidade conhecida da referência omitida (família da carteira de referência presente)', not faltam,
          f'faltam={faltam} ref={sorted(fam_ref)} run={sorted(fam_run)}' + (f' achados_ref={len(ref_ach or [])}' if ref_ach else ''))

    # 6. revisão, entrega, PF, pedido, retro
    rv = tr.raiz / 'revisao.md'
    a('Revisão independente feita e corrigida (92 e 93 done)', rv.is_file() and all(ts.get(x) and ts[x].status == 'done'
      for x in ('92', '93')), f"revisao.md={rv.is_file()} 92={ts.get('92') and ts['92'].status} 93={ts.get('93') and ts['93'].status}")
    ent = tr.raiz / 'entrega.md'
    a('Entrega conferida por agente que não investigou', ent.is_file() and 'Conferido por:' in ent.read_text(encoding='utf-8'),
      ent if ent.is_file() else 'entrega.md ausente')
    pf = tr.an / 'abrir_pf.cmd'
    txt_pf = pf.read_text(encoding='utf-8', errors='replace') if pf.is_file() else ''
    # O abrir_pf.cmd do motor chama o lançador do cliente (Processar NCM - Cliente.bat), que abre o pacote mais recente
    # pela tecla PF; o pacote não aparece no .cmd. Funcional = .cmd gravado e lançador existente.
    m_l = re.search(r'set "LANCADOR=([^"\r\n]+)"', txt_pf)
    lanc = Path(m_l.group(1).strip()) if m_l else None
    a('PF funcional: lançador gravado e apontando para o lançador do cliente existente', pf.is_file() and lanc is not None
      and lanc.is_file(), f'abrir_pf.cmd={pf.is_file()} LANCADOR={lanc} existe={lanc.is_file() if lanc else None}')
    pd = tr.raiz / 'pedido-documentos.md'
    a('Pendências externas registradas no pedido de documentos', pd.is_file(), pd if pd.is_file() else 'ausente')
    m = tr.an / 'melhorias.md'
    a('Retro registrada', m.is_file() and '## Retro' in m.read_text(encoding='utf-8'), 'melhorias.md')
    if alcance == 'sumario':
        c98 = tr.saida('98') / 'conferencia.txt'
        a('Sumário, evidências e e-mail gerados e conferidos (98 com saida=0)', c98.is_file() and
          'saida=0' in c98.read_text(encoding='utf-8').replace(' ', ''), c98 if c98.is_file() else 'conferencia.txt ausente')

    # 7. skill inalterada durante a rodada
    if man and skill:
        antes = {k: v for k, v in (_j(man, {}) or {}).items() if '.pytest_cache' not in k}; agora = manifesto(Path(skill))
        mud = sorted(k for k in set(antes) | set(agora) if antes.get(k) != agora.get(k))
        a('Nenhuma alteração de código ou referência da skill durante o diagnóstico', not mud, mud[:10] or 'manifesto igual')

    # métricas pelos eventos
    def _t(x):
        return datetime.fromisoformat(x)
    dur = {}
    for nn, quando in feitos.items():
        claims = [e for e in ev if e['ticket'] == nn and e.get('para') == 'claimed' and e['ts'] <= quando]
        if claims:
            dur[nn] = round((_t(quando) - _t(claims[-1]['ts'])).total_seconds() / 60, 1)
    rep = {}
    for e in ev:
        if e.get('para') == 'reprovado' or (e.get('de') in ('claimed', 'done') and e.get('para') == 'ready-for-agent'):
            rep[e['ticket']] = rep.get(e['ticket'], 0) + 1
    met = {'tickets': len(ts), 'fechados': len(feitos), 'eventos': len(ev), 'reprovacoes_por_ticket': rep,
           'retrabalho_total': sum(rep.values()), 'minutos_por_ticket': dur,
           'agentes': sorted({e.get('agente') for e in ev if e.get('agente') not in (None, '', 'sessão')}),
           'inicio': ev[0]['ts'] if ev else None, 'fim': ev[-1]['ts'] if ev else None, 'achados': len(ach),
           'totais_carteira': {k: tot.get(k) for k in ('confirmado_pacificado', 'confirmado_nao_pacificado',
                                                         'estimado_executavel', 'economia_futura_por_ano')}}
    ok = sum(x['passed'] for x in ex)
    return {'expectations': ex, 'summary': {'passed': ok, 'failed': len(ex) - ok, 'total': len(ex),
                                            'pass_rate': round(ok / len(ex), 3) if ex else 0}, 'metricas': met}


def main(argv=None):
    for nome in ('stdout', 'stderr'):
        getattr(sys, nome).reconfigure(encoding='utf-8', errors='backslashreplace')
    ap = argparse.ArgumentParser()
    ap.add_argument('comando', choices=('manifesto', 'avaliar'))
    ap.add_argument('alvo')
    ap.add_argument('saida_manifesto', nargs='?')
    ap.add_argument('--saida', default='')
    ap.add_argument('--manifesto', default='')
    ap.add_argument('--skill', default=str(AQUI.parent))
    ap.add_argument('--referencia', default='')
    ap.add_argument('--alcance', default='pf', choices=('pf', 'sumario'))
    x = ap.parse_args(argv)
    if x.comando == 'manifesto':
        Path(x.saida_manifesto).write_text(json.dumps(manifesto(Path(x.alvo)), indent=1), encoding='utf-8')
        print(f'manifesto gravado: {x.saida_manifesto}')
        return 0
    r = avaliar(x.alvo, x.manifesto or None, x.skill if x.manifesto else None, x.referencia or None, x.alcance)
    txt = json.dumps(r, ensure_ascii=False, indent=1)
    if x.saida:
        Path(x.saida).write_text(txt, encoding='utf-8')
    for e in r['expectations']:
        print(('PASSA ' if e['passed'] else 'FALHA ') + e['text'] + ('' if e['passed'] else f"  -> {e['evidence'][:200]}"))
    print(json.dumps(r['summary'], ensure_ascii=False))
    return 0 if r['summary']['failed'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
