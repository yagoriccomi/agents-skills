"""Estratégia por tributo, independente da seleção editorial e da classe técnica.

Recebe a carteira já filtrada para o canal. Não calcula direito tributário a partir
de pagamento, saldo ou pedido. Aloca somente parcelas confirmadas a recursos
líquidos individualizados, sem reutilizar o mesmo recurso em outra rota/tributo.
"""
from copy import deepcopy
from decimal import Decimal

def numero(v): return Decimal(str(v or 0))
def moeda(v): return float(round(v, 2))
def reais(v):
    if v is None: return 'a apurar'
    return 'R$ ' + f'{v:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')
def nome_tributo(t):
    if t in ('IRPJ', 'CSLL', 'IRPJ/CSLL'): return 'IRPJ/CSLL'
    return t or 'Outros'

def calcular(cart, efetiva):
    confs={x['tributo']:x for x in cart.get('estrategia_tributos') or []}
    limites_unicos={}
    for cfg in confs.values():
        for rota in cfg.get('rotas',[]):
            for recurso in rota.get('recursos',[]):
                rid=recurso['id']; valor=recurso.get('liquido')
                if rid in limites_unicos and limites_unicos[rid] != valor:
                    raise ValueError('Recurso com limites conflitantes: '+rid)
                limites_unicos[rid]=valor
    grupos={}
    for it in efetiva.get('itens', []):
        if not it.get('ativo', True): continue
        grupos.setdefault(nome_tributo(it.get('tributo')), []).append(it)
    saida=[]; gasto_recurso={}; gasto_parcela={}
    # Ordem estável da análise, sem prioridade inferida pelo valor do cartão.
    ordem=list(dict.fromkeys([*confs, *grupos]))
    for tributo in ordem:
        itens=grupos.get(tributo, [])
        if not itens: continue
        cfg=confs.get(tributo,{})
        ops=[i for i in itens if i['tipo']=='Oportunidade']
        parcelas={p['id']:p for i in ops for p in i.get('parcelas', [])
                  if p.get('ativo',True) and not p.get('etapa_de')}
        ids={i['id'] for i in ops}; por_id={i['id']:i for i in ops}
        soma=lambda its,classe=None: moeda(sum((numero(p.get('valor')) for it in its for p in it.get('parcelas',[])
            if p.get('ativo',True) and not p.get('etapa_de') and (classe is None or p.get('classe')==classe)),Decimal(0)))
        confirmado=soma(ops,'confirmada'); composicoes=[]
        for comp in cfg.get('composicoes',[]):
            selecionados=[por_id[i] for i in comp['itens'] if i in ids]
            if not selecionados: continue
            composicoes.append(dict(comp,valor=(soma(selecionados) if any(p.get('valor') is not None for it in selecionados for p in it['parcelas'] if p.get('ativo',True)) else None),confirmado=soma(selecionados,'confirmada'),itens=[i['id'] for i in selecionados]))
        rotas=[]
        for rota in cfg.get('rotas',[]) if ops else []:
            if rota.get('itens') and not ids.intersection(rota['itens']): continue
            r=deepcopy(rota); total=Decimal(0); limites=r.get('recursos') or []
            recursos={x['id']:x for x in limites}
            for a in r.get('alocacoes',[]):
                p=parcelas.get(a['parcela']); recurso=recursos.get(a['recurso'])
                if not p: continue # exclusão editorial não pode reaparecer na rota
                if not recurso or recurso.get('liquido') is None or not recurso.get('provas'):
                    raise ValueError('Alocação sem recurso líquido e prova: '+r['id'])
                if p.get('classe')!='confirmada' or p.get('valor') is None:
                    raise ValueError('Alocação exige crédito confirmado: '+p['id'])
                v=numero(a['valor']); pid=p['id']; rid=recurso['id']
                if v<0 or gasto_parcela.get(pid,Decimal(0))+v>numero(p['valor']):
                    raise ValueError('Parcela alocada acima do crédito: '+pid)
                if gasto_recurso.get(rid,Decimal(0))+v>numero(recurso['liquido']):
                    raise ValueError('Recurso reutilizado ou excedido: '+rid)
                gasto_parcela[pid]=gasto_parcela.get(pid,Decimal(0))+v
                gasto_recurso[rid]=gasto_recurso.get(rid,Decimal(0))+v;total+=v
            r['alocado']=moeda(total);rotas.append(r)
        alocado=moeda(sum((numero(r['alocado']) for r in rotas),Decimal(0)))
        detalhes=[]
        for it in itens:
            pr=it.get('prova_grupo') or {}
            ps=[p for p in it.get('parcelas',[]) if p.get('ativo',True) and not p.get('etapa_de')]
            ds=[d for d in it.get('pendencias',[]) if not d.get('parcelas') or set(d['parcelas']).intersection(p['id'] for p in ps)]
            detalhes.append({'id':it['id'],'titulo':it['titulo'],'tipo':it['tipo'],
                'valor':soma([it]) if any(p.get('valor') is not None for p in ps) else None,
                'confirmado':soma([it],'confirmada'),'usado':it.get('ja_aproveitado_referencia'),
                'uso_nota':it.get('aproveitamento_nota',''),
                'impedimento':pr.get('impedimento') or it.get('falta') or 'Ver evidência e condição da parcela.',
                'documento':('; '.join(dict.fromkeys(d.get('documento','') for d in ds[:3])) or pr.get('documento') or '') + ' — apenas competências selecionadas: ' + ', '.join(dict.fromkeys(str(p.get('competencia','')) for p in ps)),
                'destrava':pr.get('destrava') or 'A parcela selecionada, após validação do direito e exclusão do uso anterior.',
                'documentos_qtd':len(ds),'fonte':pr.get('fonte') or '; '.join(e.get('rotulo') or e.get('arquivo','') for e in it.get('evidencias',[])),
                'sobreposicao':bool(it.get('sobreposicao') or it.get('sobreposicao_externa'))})
        saida.append({'tributo':tributo,'confirmado':confirmado,'alocado':alocado,'restante_confirmado':moeda(numero(confirmado)-numero(alocado)),
            'conclusao':cfg.get('conclusao') if ops else 'Riscos selecionados neste tributo; nenhuma oportunidade selecionada.',
            'motivo_zero':cfg.get('motivo_zero') or 'Nenhuma parcela de crédito novo atingiu os requisitos de confirmação técnica. A revisão editorial não promove a classe.',
            'composicoes':composicoes,'rotas':rotas,'grupos':[g for g in detalhes if g['tipo']=='Oportunidade'],
            'riscos':[g for g in detalhes if g['tipo']=='Risco'],
            'capacidade':cfg.get('capacidade') if ops else None,'fontes':cfg.get('fontes',[]) if ops else [],
            'tabelas':cfg.get('tabelas',[]) if ops else [],'pendencias':cfg.get('pendencias',[]) if ops else []})
    return saida

def email(cart,efetiva):
    linhas=['**Estratégia de aproveitamento por tributo**','']
    for t in calcular(cart,efetiva):
        if not any(g['tipo']=='Oportunidade' for g in t['grupos']):continue
        linhas += [f"**{t['tributo']}**",'',t['conclusao'] or 'Estratégia ainda sem prova específica.',
                   f"Crédito novo confirmado: {reais(t['confirmado'])}. Destinação comprovada: {reais(t['alocado'])}. Saldo confirmado não alocado: {reais(t['restante_confirmado'])}."]
        if not t['confirmado']:linhas.append(t['motivo_zero'])
        for c in t['composicoes']:
            qualificacao='Estimativa ou referência condicionada; fora do total confirmado.' if not c['confirmado'] else f"Parcela confirmada: {reais(c['confirmado'])}; eventual restante é estimativa condicionada."
            linhas.append(f"- {c['rotulo']}: **{reais(c['valor'])}**. {qualificacao} {c.get('nota','')}")
        linhas += ['', 'Contexto documental do tributo: pagamentos, pedidos e saldos concorrentes abaixo não são valores de oportunidade selecionados.', '', '| Destino | Conclusão documental | Alocado | Condição e prazo |','|---|---|---:|---|']
        clean=lambda x:str(x or '').replace('|',' / ').replace('\n',' ')
        for r in t['rotas']:
            linhas.append('| '+' | '.join(map(clean,[r['titulo'],r['conclusao'],reais(r['alocado']),r.get('destrava','')+' '+r.get('prazo','')]))+' |')
        if t['capacidade']:linhas+=['',t['capacidade']]
        linhas+=['','| Grupo / frente selecionada | Valor identificado | Impedimento e documento |','|---|---:|---|']
        for g in t['grupos']:
            if g['tipo']!='Oportunidade':continue
            qualificacao='Estimativa/referência condicionada, fora do total confirmado. ' if not g['confirmado'] else f"Parcela confirmada: {reais(g['confirmado'])}; eventual restante estimado. "
            linhas.append('| '+' | '.join(map(clean,[g['titulo'],reais(g['valor']),qualificacao+g['impedimento']+' Documento: '+g['documento']]))+' |')
        if t['fontes']:linhas+=['','Fontes: '+'; '.join(t['fontes'])+'.']
        linhas+=['']
    return '\n'.join(linhas)
