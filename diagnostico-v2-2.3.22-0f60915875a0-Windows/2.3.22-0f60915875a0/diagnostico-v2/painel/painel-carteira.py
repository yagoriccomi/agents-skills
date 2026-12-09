# -*- coding: utf-8 -*-
"""Painel FINAL de revisão de oportunidades e riscos: servidor local (127.0.0.1) sobre a carteira do cliente.

Uso: ABRIR PAINEL FINAL.cmd na pasta 2. Diagnóstico.

O Diego abre a empresa, revisa o que a análise concluiu (manter, descartar ou reabrir um cartão ou uma parcela) e
clica em "Gerar Sumário e e-mail". Cada clique grava em '_controle_fluxo\\decisoes_carteira.json' (com backup e
histórico) e recalcula os totais. O botão roda 'gerar_entrega.py' da skill de diagnóstico, que usa exatamente a
carteira revisada no pipeline oficial. Nada é enviado: só arquivos para revisão.

Servidor local da própria publicação, com token por execução e conferência de Host e Origin.
"""
import argparse
import re
import hashlib
import importlib.util
import json
import os
import secrets
import socket
import http.client
import http.server
import time
import sys
import threading
import traceback
import webbrowser
from pathlib import Path
from urllib.parse import urlparse, parse_qs

AQUI = Path(__file__).resolve().parent


MAX_CORPO = 64 * 1024
ARQ_ULTIMA = 'carteira_ultima_geracao.json'


def _modulo(caminho, nome):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


def modulo_carteira(scripts):
    """Arquivo do contrato da carteira na skill: carteira_painel.py (skill com o painel integrado ao fluxo, onde
    carteira.py é a carteira econômica) ou carteira.py (skill que só tem o contrato do painel)."""
    scripts = Path(scripts)
    return scripts / 'carteira_painel.py' if (scripts / 'carteira_painel.py').is_file() else scripts / 'carteira.py'


def primeira_tela(cart, efetiva, C):
    """Quadros da primeira tela declarados na carteira (`primeira_tela`), recalculados pelas decisões. Sem a lista, None
    (o painel usa os totais padrão). Medidas: identificado (soma das parcelas ativas dos cartões listados, por classe e
    destino), demonstrado e monitoramento (dos totais da carteira) e a_apurar (cartões ativos sem valor)."""
    quadros = cart.get('primeira_tela')
    if not quadros:
        return None
    tot = C.totais(efetiva)
    por_id = {it['id']: it for it in efetiva['itens']}
    saida = []
    for q in quadros:
        med = q.get('medida', 'identificado')
        ids = [i for i in q.get('itens') or [] if i in por_id]
        r = {'chave': q.get('chave', ''), 'rotulo': q.get('rotulo', ''), 'nota': q.get('nota', ''), 'medida': med,
             'itens': ids, 'valor': None, 'detalhe': [], 'ativos': [i for i in ids if por_id[i].get('ativo', True)]}
        if med in ('confirmado', 'estimado', 'demonstrado', 'monitoramento'):
            r['valor'] = tot[med]
        elif med == 'a_apurar':
            r['valor'] = None
            r['detalhe'] = [{'rotulo': i, 'valor': None} for i in r['ativos']]
        else:
            soma, por_classe = C.D(0), {}
            for i in ids:
                for p in por_id[i].get('parcelas') or []:
                    if not p.get('ativo', True) or p.get('etapa_de') or p.get('valor') is None:
                        continue
                    soma += C.D(p['valor'])
                    chave = 'já recebido' if p['classe'] == 'ja_aproveitada' else (
                        'sem benefício' if p.get('efeito') == 'sem_efeito' else 'estimado')
                    por_classe[chave] = por_classe.get(chave, C.D(0)) + C.D(p['valor'])
            r['valor'] = C.dinheiro(soma)
            if len(por_classe) > 1:
                r['detalhe'] = [{'rotulo': k, 'valor': C.dinheiro(v)} for k, v in por_classe.items()]
        saida.append(r)
    return saida


class PainelCarteira:
    """Estado do servidor de UM cliente."""

    def __init__(self, pasta, scripts_skill, gerador=None):
        self.pasta = Path(pasta).resolve()
        self.scripts_skill = Path(scripts_skill)
        if str(self.scripts_skill) not in sys.path:
            sys.path.insert(0, str(self.scripts_skill))
        self.C = _modulo(modulo_carteira(self.scripts_skill), 'carteira')
        self.estrategia = (_modulo(self.scripts_skill / 'estrategia_tributos.py', 'painel_estrategia_tributos')
                           if (self.scripts_skill / 'estrategia_tributos.py').is_file() else None)
        self._gerador = gerador
        self.cliente_id = hashlib.sha256(str(self.pasta).lower().encode('utf-8')).hexdigest()[:16]
        self.token = secrets.token_urlsafe(24)
        self.trava = threading.RLock()
        self.raiz = self.C.raiz_cliente(self.pasta)
        self.arq_decisoes = self.C.ctrl(self.pasta) / self.C.ARQ_DECISOES
        self.job = {'estado': 'ocioso'}
        self.linhas = []
        suporte = _modulo(AQUI / 'assistente.py', 'assistente_contextual_pf')
        controle = _modulo(AQUI.parent / 'scripts' / 'controle_execucao.py', 'controle_assistente_pf')
        executores = _modulo(AQUI.parent / 'scripts' / 'executores.py', 'executores_assistente_pf')
        self.assistente = suporte.Assistente(self, controle, executores)

    def atualizacao(self, aplicar=False):
        import atualizacao_pf
        with self.trava:
            if aplicar and self.job.get('estado') == 'em_execucao':
                raise ValueError('Aguarde a geração em andamento.')
            arq = self.arq_carteira()
            resultado = atualizacao_pf.processar(arq, self.arq_decisoes, aplicar)
            resultado['publicacao'] = getattr(self, 'publicacao', '')
            if aplicar and not resultado['ensaio']:
                import fechar
                resultado['atalho'] = fechar.atualizar_atalho_pf(self.raiz / '2. Diagnóstico')
            return resultado

    def consultar_assistente(self, caminho, corpo):
        acao = {'/api/assistente/contexto': self.assistente.abrir,
                '/api/assistente/pergunta': self.assistente.perguntar,
                '/api/assistente/correcao': self.assistente.pedir_correcao}[caminho]
        try:
            return acao(corpo)
        except ValueError as erro:
            return 422, {'erro': str(erro)}
        except (self.assistente.ctrl.Parada, self.assistente.exe.SemExecutor) as erro:
            return 409, {'erro': str(erro)}

    def bloqueios_aprovacao(self):
        p = self.scripts_skill / 'encerramento.py'
        if not p.is_file():
            return []
        rotina = getattr(_modulo(p, 'encerramento_painel'), 'bloqueios_aprovacao', None)
        return rotina(self.raiz) if rotina else []

    # ------------------------------------------------------------ carteira
    def arq_carteira(self):
        arq = self.C.localizar(self.pasta)
        if not arq:
            raise FileNotFoundError('Não há carteira de produção nesta pasta. Nenhum arquivo histórico foi aberto.')
        return arq

    def carteira(self):
        return self.C.carregar(self.arq_carteira())

    def _sha_decisoes(self):
        return self.C.sha_arquivo(self.arq_decisoes) if self.arq_decisoes.is_file() else ''

    def ultima(self):
        controle = self.C.ctrl(self.pasta)
        marca = self.C.ler_json(controle / 'entrega_comercial.json', {}) or {}
        u = marca.get('ultima') or self.C.ler_json(controle / ARQ_ULTIMA, None)
        if u:
            for campo in ('pasta', 'sumario', 'email_html', 'email_md', 'certificado', 'lista_documentos',
                          'lista_documentos_csv', 'lista_documentos_email', 'registro'):
                if u.get(campo):
                    try:
                        u[campo] = str(self.C.fonte_cliente(self.raiz, u[campo]))
                    except (OSError, ValueError):
                        # A cópia não herda permissão para abrir a entrega de outra raiz.
                        return {'atual': False, 'existe': False, 'erro': 'Origem da entrega anterior não confirmada.'}
            atual = (self.C.sha_arquivo(self.arq_carteira()), self._sha_decisoes())
            u['atual'] = (u.get('carteira_sha256_origem'), u.get('decisoes_sha256_origem')) == atual
            if u.get('comunicacao_sha256'):
                cfg = controle / 'comunicacao.json'
                u['atual'] &= cfg.is_file() and u['comunicacao_sha256'] == self.C.sha_arquivo(cfg)
            u['existe'] = bool(u.get('sumario')) and Path(u['sumario']).is_file()
        return u

    def estado(self):
        # A atualização pode criar o índice enquanto outra aba consulta a carteira.
        # Ler carteira e índice sob a mesma trava reentrante da atualização.
        with self.trava:
            versao = self._versao()
            self._tela = self._estado_consistente()
            if versao != self._versao():
                raise ValueError('A carteira mudou durante a leitura. Recarregue o painel.')
            self._base_versao = self._tela['versao_selecao'] = versao
            return self._tela

    def _estado_consistente(self, dec=None, afetados=None):
        C = self.C
        arq = self.arq_carteira()
        rapido = afetados is not None
        if not rapido:
            self._cart = C.carregar(arq)
            self._validacao = C.validar(self._cart)
            self._indice = None
            self._originais = {}
            dec = C.ler_decisoes(self.arq_decisoes)
        cart = self._cart
        erros, avisos = map(list, self._validacao)
        ef = C.aplicar(cart, dec)
        pend = C.pendencias(ef)
        # Sumário executivo interativo (29/11/2026, modelo visual da caso de referência): os textos executivos (título, tributo
        # de origem, situação identificada, recomendação, documentos) vêm do cartão da carteira (`executivo`, gravado pela
        # skill). Carteira antiga sem eles: `executivo.json` ao lado deste script, se houver; senão o painel usa os campos
        # antigos do cartão. Só apresentação: sem efeito em valor, classe ou decisão.
        try:
            execs = json.loads((AQUI / 'executivo.json').read_text(encoding='utf-8')).get('itens', {})
        except (OSError, ValueError):
            execs = {}
        itens = []
        for it in ef['itens']:
            if rapido and it['id'] not in afetados:
                original = self._originais[it['id']]
                itens.append(dict(original, resumo=dict(original['resumo'])))
                continue
            r = C.resumo_item(it)
            itens.append({
                'id': it['id'], 'tipo': it['tipo'], 'titulo': it['titulo'], 'grau': it.get('grau'), 'tributo': it.get('tributo', ''),
                'tributo_comercial': (self.estrategia.grupo_comercial(it) or 'Enquadramento pendente'
                                      if self.estrategia and hasattr(self.estrategia, 'grupo_comercial') else None),
                'natureza': it.get('natureza', ''), 'classificacao': it.get('classificacao', ''),
                'exec': it.get('executivo') or execs.get(it['id']),
                'canais': it['canais'], 'canais_parciais': it['canais_parciais'], 'estado': it['estado'], 'ativo': it['ativo'], 'decisao': it.get('decisao'),
                'o_que_aconteceu': it.get('o_que_aconteceu', ''), 'caminho': it.get('caminho', ''), 'falta': it.get('falta', ''),
                'decisao_diego': it.get('decisao_diego', ''), 'monitoramento': (it.get('monitoramento') or {}).get('condicao_retomada', ''),
                'sobreposicao': list(it.get('sobreposicao') or []) + ([it['sobreposicao_externa']] if it.get('sobreposicao_externa') else []),
                'potencial': it.get('potencial'), 'resumo': r, 'fundamento': it.get('fundamento', ''), 'memoria_calculo': it.get('memoria_calculo', ''),
                'demonstracao_wgm': it.get('demonstracao_wgm'),
                'ja_aproveitado_referencia': it.get('ja_aproveitado_referencia'), 'aproveitamento_nota': it.get('aproveitamento_nota', ''),
                'evidencias': self._originais[it['id']]['evidencias'] if rapido else [{'rotulo': e.get('rotulo') or Path(e.get('arquivo', '')).name, 'aba': e.get('aba', ''),
                                'existe': self._evidencia(e.get('arquivo'), e.get('sha256')) is not None} for e in it.get('evidencias') or []],
                'pendencias': [{k: p.get(k) for k in ('documento', 'conferir', 'detentor', 'destrava_valor', 'chave', 'numero', 'serie',
                                                      'emitente', 'competencia', 'item', 'valor', 'procurado_em', 'parcelas')}
                               for p in it.get('pendencias') or []],
                'parcelas': [{'id': p['id'], 'competencia': p.get('competencia') or C.periodo_texto(C.competencias_da_parcela(p)),
                              'valor': p.get('valor'), 'classe': p['classe'],
                              'origem': p.get('origem', ''), 'quitacao': p.get('quitacao', ''), 'providencia': p.get('providencia', ''),
                              'efeito': p.get('efeito', ''), 'efeito_rotulo': C.ROTULO_EFEITO.get(p.get('efeito'), ''),
                              'via': p.get('via', ''), 'demonstrado': bool(p.get('demonstrado')), 'prazo': p.get('prazo', ''),
                              'destrava': p.get('destrava', ''), 'observacao': p.get('observacao', ''), 'etapa_de': p.get('etapa_de'),
                              'canais': p['canais'], 'estado': p['estado'], 'ativo': p['ativo'], 'decisao': p.get('decisao')}
                             for p in it.get('parcelas') or []]})
        originais = {it['id']:dict(it, resumo=dict(it['resumo'])) for it in itens}
        selecionados = None
        financeiro = {c:C.para_canal(cart,dec,c) for c in ('sumario','email')}
        indice = C.ctrl(self.pasta) / 'evidencias_wgm.json'
        totais_comerciais = None
        if indice.is_file():
            import qualidade_comercial as Q
            if not rapido:
                self._indice = json.loads(indice.read_text(encoding='utf-8-sig'))
            manifesto = self._indice
            if manifesto['diagnostico'] != cart['versao_diagnostico']:
                raise ValueError('Atualize as evidências vinculadas à versão da carteira.')
            try:
                if not rapido:
                    self._erro_indice = None
                    try:
                        Q.conferir_carteira(manifesto, cart, pasta=indice.parent)
                    except ValueError as erro:
                        self._erro_indice = str(erro)
                if self._erro_indice:
                    raise ValueError(self._erro_indice)
                selecionados = Q.projetar(manifesto, cart, dec)
                totais_comerciais = {nome: float(sum(Q.liquido(p) for p in grupo))
                                     for nome, grupo in Q.totalizar(selecionados)}
            except ValueError as exc:
                avisos.append(str(exc))
            # Para a seleção vigente, usar o mesmo recorte e a mesma revisão do Excel e do e-mail.
            pontos = {k: p for p in manifesto['pontos'] for k in p['origens']} if selecionados is not None else {}
            pontos.update({k: p for p in selecionados or [] for k in p['origens']})
            retidos = Q.retidos(manifesto,cart,dec)
            if manifesto.get('escopo_wgm'):
                financeiro = {c:Q.canal_wgm(manifesto,cart,dec,c,financeiro=True) for c in financeiro}
            for item in itens:
                if item['id'] in retidos and not (pontos.get(item['id']) or {}).get('pendente_aceite'):
                    k = item['id']
                    esc = manifesto.get('escopo_wgm') or {}
                    valor = (esc.get('revisoes',{}).get(k) or {}).get('revisto',(pontos.get(k) or {}).get('v'))
                    item.update(valor_comercial=valor,condicao_comercial=retidos[k],
                                soma_comercial=False,radar_bloqueado=True)
                    continue
                p = pontos.get(item['id'])
                if not p:
                    continue
                item['tributo_comercial'] = p['tax']
                item['radar_bloqueado'] = not p['radar']
                item['exec'] = dict(item['exec'] or {}, titulo=p['title'],
                                    situacao=re.sub(r'\{[^{}]+\}', 'correlata', p['desc']),
                                    recomendacao=re.sub(r'\{[^{}]+\}', 'correlata', p['rec']))
                item['juridico_comercial'] = p['jur']
                item['condicao_comercial'] = p['condicao']
                item['valor_comercial'] = p['v']
                if len(p['origens'])==1 and manifesto.get('escopo_wgm',{}).get('potencial'):
                    item['resumo']['valor'] = item['potencial'] = p['v']
                item['origens_comerciais'] = list(p['origens'])
                item['soma_comercial'] = p['totalizar']
        exibidos = Q.canal_wgm(manifesto,cart,dec,'sumario') if indice.is_file() and manifesto.get('escopo_wgm') else C.para_canal(cart,dec,'sumario')
        totais = C.totais(exibidos)
        if exibidos is not ef:
            totais['contagem'] = C.totais(ef)['contagem']
        plano = (self.estrategia.plano_executivo(cart, financeiro['sumario'], self.raiz,
                                                  pontos=selecionados)
                 if self.estrategia and hasattr(self.estrategia, 'plano_executivo') else None)
        if rapido:
            atual = dict(self._atualizacao_base)
            if self._indice:
                inconsistentes = [k for k in self._indice.get('arquivados', {})
                                   if (dec['decisoes'].get(k) or {}).get('estado') != 'descartada']
                if inconsistentes:
                    atual['bloqueios'] = atual['bloqueios'] + [
                        k + ' · Revalidar evidência arquivada antes de reincluir.' for k in inconsistentes]
            import atualizacao_pf
            atualizacao_pf.revisar_selecao(atual, cart, dec, self._indice)
            ultima = dict(self._tela['ultima'], atual=False) if self._tela['ultima'] else None
        else:
            atual, ultima = self.atualizacao(), self.ultima()
            self._atualizacao_base = atual
        self._novos_originais = originais
        if not rapido:
            self._originais = originais
        return {'pode_restaurar':bool(dec.get('ultimo_lote')), 'totais_comerciais': totais_comerciais, 'grupos_comerciais': getattr(self.estrategia, 'GRUPOS_COMERCIAIS', ()), 'wgm': indice.is_file(), 'atualizacao': atual, 'monetizacao': plano, 'cliente': (cart.get('cliente') or {}).get('nome') or self.raiz.name, 'cliente_id': self.cliente_id,
                'cnpj': (cart.get('cliente') or {}).get('cnpj', ''), 'modelo': C.modelo(cart, self.raiz),
                'comunicacao': C.ler_json(C.ctrl(self.pasta) / 'comunicacao.json', {}),
                'pasta_nome': self.raiz.name, 'arquivo_carteira': str(arq.relative_to(self.raiz)),
                'arquivo_decisoes': str(self.arq_decisoes.relative_to(self.raiz)), 'data_analise': cart.get('data_analise', ''),
                'estrategias': self.estrategia.calcular(cart, financeiro['sumario'] if indice.is_file() and manifesto.get('escopo_wgm') else ef) if self.estrategia else [],
                'estrategias_canais': {c: (self.estrategia.calcular(cart, canal) if self.estrategia else []) for c,canal in financeiro.items()},
                'totais_canais': {c:C.totais(canal) for c,canal in financeiro.items()}, 'totais': totais, 'capacidade': list(C.capacidade(cart).values()), 'itens': itens,
                'primeira_tela': (C.primeira_tela(cart, exibidos) if hasattr(C, 'primeira_tela') else primeira_tela(cart, exibidos, C)),
                'preliminar': cart.get('preliminar') or None, 'protocolo': cart.get('protocolo') or [], 'versao_execucao': cart.get('versao_execucao') or {},
                'erros': erros + self.bloqueios_aprovacao(), 'avisos': avisos, 'pendencias': len(pend), 'historico': dec['historico'][-80:][::-1],
                'geracao': self.status(), 'ultima': ultima}

    # ------------------------------------------------------------ decisões
    def _versao(self):
        indice = self.arq_decisoes.parent / 'evidencias_wgm.json'
        return ':'.join((self.C.sha_arquivo(self.arq_carteira()), self._sha_decisoes(),
                         self.C.sha_arquivo(indice) if indice.is_file() else ''))

    def _resumo_selecao(self, doc):
        C, cart = self.C, self._cart
        if self._indice is not None:
            import qualidade_comercial as Q
            pts = Q.projetar(self._indice, cart, doc)
            return {n: {p['id']: Q.liquido(p) for p in grupo}
                    for n, grupo in Q.totalizar(pts) if n in ('Oportunidades', 'Riscos')}
        def valores(itens):
            t = C.totais(dict(cart, itens=itens))
            return {'Oportunidades': sum(C.D(t[k]) for k in ('confirmado','estimado',
                       'confirmado_nao_pacificado','estimado_nao_pacificado')),
                    'Riscos': C.D(t['riscos_confirmados']) + C.D(t['riscos_estimados'])}
        ativos = [i for i in C.para_canal(cart,doc,'sumario')['itens'] if i['ativo']]
        totais = valores(ativos)
        mapa = {n: {i['id']: valores([i])[n] for i in ativos} for n in totais}
        for n in totais:
            mapa[n][None] = totais[n] - sum(mapa[n].values())
        return mapa

    def _lote(self, corpo, doc):
        op = corpo['operacao']
        if corpo['acao']=='comercial' and (op not in ('incluir','excluir') or corpo.get('ids') != [corpo.get('alvo')]):
            raise ValueError('Selecione um único cartão para a ação individual.')
        if self._indice is not None and self._erro_indice:
            raise ValueError(self._erro_indice)
        antes = self._resumo_selecao(doc)
        ids = self.C.selecao(self._cart, doc, op, corpo.get('ids'), corpo.get('motivo'),
                             lote=corpo['acao']=='lote')
        depois = self._resumo_selecao(doc)
        previa = {'ids': ids}
        for nome, novos in depois.items():
            velhos = antes[nome]
            delta = [novos.get(k,0)-velhos.get(k,0) for k in novos.keys() | velhos.keys()]
            previa[nome] = dict(incluido=float(sum(v for v in delta if v>0)),
                                excluido=float(-sum(v for v in delta if v<0)),
                                total=float(sum(novos.values())))
        return previa

    def _registrar(self, corpo):
        C = self.C
        acao, alvo = corpo.get('acao'), corpo.get('alvo')
        chave = corpo.get('chave')
        if not isinstance(chave,str) or not 8 <= len(chave) <= 100:
            raise ValueError('Identificador da operação inválido.')
        doc = C.ler_decisoes(self.arq_decisoes)
        assinatura = hashlib.sha256(json.dumps(corpo,sort_keys=True).encode()).hexdigest()
        anterior = next((h for h in reversed(doc['historico']) if h.get('chave')==chave), None)
        if anterior:
            if anterior.get('assinatura') != assinatura:
                raise ValueError('Identificador reutilizado para outra decisão.')
            return 200, {'ok': True, 'repetida': True, 'estado': self.estado()}
        versao = self._versao()
        if versao != corpo.get('versao') or versao != getattr(self,'_base_versao',None):
            return 409, {'erro':'A seleção mudou em outra janela. Recarregue para conferir.', 'conflito':True}
        if acao == 'manter' or (acao == 'canal' and corpo.get('incluir')):
            bloqueios = self.bloqueios_aprovacao()
            if bloqueios:
                return 422, {'erro':'Aprovação definitiva bloqueada pela auditoria.', 'erros':bloqueios}
        n = len(doc['historico'])
        args = self.arq_decisoes, self._cart, alvo
        if acao in ('lote','comercial'):
            previa = self._lote(corpo,doc)
            if corpo.get('prever'):
                return 200, {'previa':previa}
            if acao=='lote' and previa != corpo.get('confirmacao'):
                raise ValueError('Confirme a prévia da seleção atual.')
        elif acao=='canal':
            canal, incluir = corpo.get('canal'), corpo.get('incluir')
            nivel, pai = C.alvos(self._cart)[alvo]
            filtro = doc.get('apresentacao',{}).get(pai)
            if canal=='sumario' and filtro and nivel=='parcela':
                if type(incluir) is not bool:
                    raise ValueError('Escolha inválida.')
                parcelas = filtro.setdefault('parcelas',{})
                doc['historico'].append(dict(quando=C.agora(),responsavel=C.responsavel(),alvo=alvo,
                    cartao=pai, nivel=nivel, canal=canal, de=parcelas.get(alvo,filtro['incluir']),para=incluir))
                parcelas[alvo] = incluir
            else:
                if canal=='sumario' and nivel=='item':
                    doc.get('apresentacao',{}).pop(alvo,None)
                C.decidir_canal(*args,canal,incluir,documento=doc)
        elif acao=='regularizacao':
            C.decidir_regularizacao(*args,corpo.get('incluir'),documento=doc)
        else:
            C.decidir(*args,acao,corpo.get('motivo'),documento=doc)
        if len(doc['historico']) == n:
            return 200, {'ok': True, 'delta':{}}
        evento = doc['historico'][-1]
        evento.update(chave=chave, assinatura=assinatura, acao=acao, sequencia=n+1)
        doc.update(cliente=doc.get('cliente') or self.raiz.name, atualizado=evento['quando'])
        afetados = set(previa['ids']) if acao in ('comercial','lote') else {C.alvos(self._cart)[alvo][1]}
        novo = self._estado_consistente(doc, afetados)
        if self._versao() != versao:
            return 409, {'erro':'Arquivos alterados durante a edição. Recarregue.', 'conflito':True}
        C._backup(self.arq_decisoes)
        C.gravar_atomico(self.arq_decisoes, doc)
        novo['versao_selecao'] = self._versao()
        self._base_versao = novo['versao_selecao']
        delta = {k:v for k,v in novo.items() if k!='itens' and self._tela.get(k)!=v}
        delta['alterados'] = [i for i,ant in zip(novo['itens'],self._tela['itens']) if ant!=i]
        self._originais = self._novos_originais
        self._tela = novo
        return 200, {'ok':True, 'delta':delta}

    def decidir(self, corpo):
        if self.job.get('estado') == 'em_execucao':
            return 409, {'erro': 'A geração está em andamento; aguarde terminar para mudar decisões.'}
        try:
            with self.trava:
                acao = corpo.get('acao')
                if self.job.get('estado') == 'em_execucao':
                    return 409, {'erro': 'Aguarde a geração para alterar a seleção.'}
                if 'chave' in corpo or acao in ('lote','comercial'):
                    return self._registrar(corpo)
                if acao == 'manter' or (acao == 'canal' and corpo.get('incluir')):
                    bloqueios = self.bloqueios_aprovacao()
                    if bloqueios:
                        return 422, {'erro': 'Aprovação definitiva bloqueada pela auditoria.', 'erros': bloqueios}
                if acao == 'canal':
                    reg, bak = self.C.decidir_canal(self.arq_decisoes, self.carteira(), str(corpo.get('alvo') or ''),
                        corpo.get('canal'), corpo.get('incluir'), cliente=self.raiz.name)
                elif acao == 'regularizacao':
                    reg, bak = self.C.decidir_regularizacao(self.arq_decisoes, self.carteira(),
                                                            corpo.get('alvo'), corpo.get('incluir'))
                else:
                    reg, bak = self.C.decidir(self.arq_decisoes, self.carteira(), str(corpo.get('alvo') or ''),
                                              str(corpo.get('acao') or ''), corpo.get('motivo'), cliente=self.raiz.name)
        except KeyError as exc:
            return 404, {'erro': str(exc).strip("'")}
        except ValueError as exc:
            return 422, {'erro': str(exc)}
        return 200, {'ok': True, 'decisao': reg, 'gravado_em': str(self.arq_decisoes), 'backup': str(bak) if bak else None,
                     'estado': self.estado()}

    # ------------------------------------------------------------ geração
    def status(self):
        return dict(self.job, linhas=self.linhas[-200:])

    def _log(self, linha):
        self.linhas.append(str(linha))

    def gerador(self):
        if self._gerador is None:
            self._gerador = _modulo(self.arq_gerador(), 'gerar_entrega').gerar
        return self._gerador

    def arq_gerador(self):
        """O gerador comercial pertence à publicação que abriu o painel."""
        return AQUI.parent / 'scripts' / 'gerar_entrega.py'

    def gerar(self, corpo):
        chave = str(corpo.get('chave') or '')[:80]
        if not chave:
            return 400, {'erro': 'chave de idempotência obrigatória'}
        with self.trava:
            if self.job.get('estado') == 'em_execucao' or self.job.get('chave') == chave:
                return 200, dict(self.status(), repetida=True)             # duplo clique: a mesma execução
            if 'versao' in corpo and corpo['versao'] != self._versao():
                return 409, {'erro':'A seleção mudou. Recarregue antes de gerar.'}
            erros, _ = self.C.validar(self.carteira())
            erros = erros + self.bloqueios_aprovacao()
            if erros:
                return 422, {'erro': 'A carteira tem %d falha(s) de validação; corrija antes de gerar.' % len(erros), 'erros': erros}
            if 'comunicacao' in corpo:
                dados = corpo['comunicacao']
                campos = ('destinatario', 'assinatura')
                if not isinstance(dados, dict) or any(
                        not isinstance(dados.get(k), str) or not int(k == "assinatura") <= len(dados[k].strip()) <= 120 or
                        re.search(r'[\x00-\x1f<>*#\[\]{}|]|placeholder|a definir|nome do parceiro', dados[k], re.I)
                        for k in campos):
                    return 422, {'erro': 'Confira o nome do destinatário e a assinatura institucional.'}
                cfg = self.C.ctrl(self.pasta) / 'comunicacao.json'
                anterior = self.C.ler_json(cfg, {}) or {}
                atualizado = {**anterior, **{k:dados[k].strip() for k in campos}}
                if anterior != atualizado:
                    self.C.gravar_atomico(cfg, atualizado)
            origem = (self.C.sha_arquivo(self.arq_carteira()), self._sha_decisoes())
            self.job = {'estado': 'em_execucao', 'chave': chave, 'inicio': self.C.agora()}
            self.linhas = ['Conferindo a seleção e as aprovações…']
            threading.Thread(target=self._rodar, args=(chave, origem), daemon=True).start()
            return 202, self.status()

    def _rodar(self, chave, origem):
        try:
            if not self.arq_decisoes.is_file():                # geração sem nenhum clique: registra o arquivo vazio
                self.C.gravar_atomico(self.arq_decisoes, self.C.ler_decisoes(self.arq_decisoes))
                origem = (origem[0], self._sha_decisoes())
            if origem != (self.C.sha_arquivo(self.arq_carteira()), self._sha_decisoes()):
                raise ValueError('Carteira, regras ou decisões mudaram antes da geração.')
            res = self.gerador()(self.arq_carteira(), self.arq_decisoes, log=self._log)
            res = dict(res, carteira_sha256_origem=origem[0], decisoes_sha256_origem=origem[1])
            if not res.get('publicacao_confirmada'):
                self.C.gravar_atomico(self.C.ctrl(self.pasta) / ARQ_ULTIMA, res)
            self.job = dict(self.job, estado='concluido', fim=self.C.agora(), resultado=res)
        except Exception as exc:
            if type(exc).__name__ != 'Falha':
                self._log(traceback.format_exc())
            self.job = dict(self.job, estado='erro', fim=self.C.agora(), erro=str(exc))

    # ------------------------------------------------------------ abrir arquivos (só caminhos conhecidos do servidor)
    def _evidencia(self, relativo, sha256=None):
        if not relativo:
            return None
        try:
            alvo = self.C.fonte_cliente(self.raiz, relativo, sha256=sha256)
            alvo.relative_to(self.raiz)
        except (ValueError, OSError):
            return None
        return alvo if alvo.exists() else None

    def caminho_para_abrir(self, corpo):
        qual = corpo.get('qual')
        if qual == 'evidencia':
            it = next((i for i in self.carteira()['itens'] if i['id'] == corpo.get('item')), None)
            evs = (it or {}).get('evidencias') or []
            idx = int(corpo.get('indice') or 0)
            return self._evidencia(evs[idx].get('arquivo'), evs[idx].get('sha256')) if 0 <= idx < len(evs) else None
        if self.atualizacao()['bloqueado']:
            return None
        u = self.ultima() or {}
        chave = {'sumario': 'sumario', 'email': 'email_html', 'email_md': 'email_md', 'lista': 'lista_documentos',
                 'pasta': 'pasta', 'registro': 'registro'}.get(qual)
        alvo = Path(u[chave]) if chave and u.get(chave) else None
        return alvo if alvo and alvo.exists() else None

    def abrir(self, corpo):
        alvo = self.caminho_para_abrir(corpo)
        if alvo is None:
            return 404, {'erro': 'Arquivo não encontrado.'}
        os.startfile(str(alvo))                                  # noqa: S606 — caminho resolvido pelo servidor, nunca pelo navegador
        return 200, {'ok': True, 'aberto': alvo.name}

    def lista_xlsx(self, item=None):
        """Lista de documentos pendentes (do cartão ou de toda a carteira) pronta para o cliente."""
        C = self.C
        ef = C.aplicar(self.carteira(), C.ler_decisoes(self.arq_decisoes))
        linhas = [p for p in C.pendencias(ef) if not item or p['cartao'] == item]
        nome = 'Lista de documentos' + (' - ' + item if item else '')
        xlsx, _ = C.exportar_pendencias(linhas, C.ctrl(self.pasta) / 'listas', nome)
        return xlsx


def criar_handler(painel, porta_ref):
    """Mesmo contrato HTTP local do painel, sem carregar código do BAT."""
    html = (AQUI / 'painel-carteira.html').read_text(encoding='utf-8')

    class H(http.server.BaseHTTPRequestHandler):
        server_version = 'PainelCarteira/1'

        def log_message(self, *args):
            pass  # o endereço contém o token

        def _host_ok(self):
            permitidos = {f'{nome}:{porta_ref[0]}' for nome in ('localhost', '127.0.0.1')}
            origem = self.headers.get('Origin')
            return self.headers.get('Host') in permitidos and (not origem or origem in {'http://' + x for x in permitidos})

        def _token_ok(self, qs=None):
            t = self.headers.get('X-Painel-Token') or ((qs or {}).get('t') or [''])[0]
            return secrets.compare_digest(t.encode(), painel.token.encode())

        def _json(self, cod, obj):
            b = json.dumps(obj, ensure_ascii=False, default=str).encode('utf-8')
            self.send_response(cod)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def _negado(self, cod=403, msg='acesso negado'):
            self._json(cod, {'erro': msg})

        def do_GET(self):
            u = urlparse(self.path)
            qs = parse_qs(u.query)
            if not self._host_ok():
                return self._negado(403, 'host não permitido')
            if u.path in ('/', '/index.html'):
                b = html.encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                 "script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                self.wfile.write(b)
                return
            if not self._token_ok(qs):
                return self._negado(401, 'token ausente ou inválido')
            try:
                if u.path == '/api/estado':
                    return self._json(200, painel.estado())
                if u.path == '/api/status':
                    return self._json(200, dict(painel.status(), pid=os.getpid(), publicacao=getattr(painel, 'publicacao', ''),
                                                cliente_id=painel.cliente_id))
                if u.path == '/api/lista':
                    with _atividade(painel.pasta):
                        arq = painel.lista_xlsx((qs.get('item') or [''])[0] or None)
                    b = arq.read_bytes()
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                    self.send_header('Content-Disposition', "attachment; filename*=UTF-8''" +
                                     __import__('urllib.parse').parse.quote(arq.name))
                    self.send_header('Cache-Control', 'no-store')
                    self.send_header('Content-Length', str(len(b)))
                    self.end_headers()
                    self.wfile.write(b)
                    return
            except FileNotFoundError as exc:
                return self._json(404, {'erro': str(exc)})
            except Exception as exc:
                self._json(500, {'erro': '%s: %s' % (type(exc).__name__, exc)})
                return
            return self._negado(404, 'não encontrado')

        def do_POST(self):
            import controle_execucao as ctrl
            try:
                with _atividade(painel.pasta):
                    try:
                        return self._post()
                    finally:
                        # A geração assíncrona continua depois da resposta HTTP 202.
                        while painel.job.get('estado') == 'em_execucao':
                            time.sleep(0.2)
            except ctrl.Parada:
                return self._negado(409, 'O painel está gravando ou gerando uma entrega. Aguarde.')

        def _post(self):
            u = urlparse(self.path)
            if not self._host_ok():
                return self._negado(403, 'host não permitido')
            if not self._token_ok():
                return self._negado(401, 'token ausente ou inválido')
            n = int(self.headers.get('Content-Length') or 0)
            if n > MAX_CORPO:
                return self._negado(413, 'corpo grande demais')
            try:
                corpo = json.loads(self.rfile.read(n).decode('utf-8') or '{}')
            except ValueError:
                return self._json(400, {'erro': 'JSON inválido'})
            if not isinstance(corpo, dict):
                return self._json(400, {'erro': 'JSON inválido'})
            if corpo.get('cliente_id') != painel.cliente_id:
                return self._json(409, {'erro': 'Decisão de outro cliente ou de outra sessão: recusada.'})
            try:
                if u.path == '/api/decisao':
                    if not corpo.get('chave') or not corpo.get('versao'):
                        return self._negado(409, 'Recarregue o painel para obter a versão da seleção.')
                    return self._json(*painel.decidir(corpo))
                if u.path == '/api/atualizar':
                    if corpo.get('pacote') != painel.carteira().get('versao_diagnostico'):
                        return self._json(409, {'erro': 'O pacote mudou. Atualize a página.'})
                    resultado = painel.atualizacao(True)
                    return self._json(200, {'resultado': resultado, 'estado': painel.estado()})
                if u.path == '/api/gerar':
                    return self._json(*painel.gerar(corpo))
                if u.path == '/api/abrir':
                    return self._json(*painel.abrir(corpo))
                if u.path in ('/api/assistente/contexto', '/api/assistente/pergunta', '/api/assistente/correcao'):
                    return self._json(*painel.consultar_assistente(u.path, corpo))
            except Exception as exc:
                self._json(500, {'erro': '%s: %s' % (type(exc).__name__, exc)})
                return
            return self._negado(404, 'não encontrado')

    return H


def iniciar(painel, porta=0):
    """Sobe o servidor em 127.0.0.1 (porta 0 = livre). Devolve (servidor, url)."""
    ref = [0]
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', porta), criar_handler(painel, ref))
    srv.daemon_threads = False
    ref[0] = srv.server_address[1]
    return srv, 'http://127.0.0.1:%d/?t=%s' % (ref[0], painel.token), sys.modules[__name__]


ARQ_TRAVA = 'painel_carteira.lock'


def _atividade(pasta):
    import controle_execucao as ctrl
    return ctrl.exclusao('pf-' + hashlib.sha256(str(Path(pasta).resolve()).lower().encode()).hexdigest()[:16])


def _status(info, tempo=3):
    """Somente a porta loopback do processo identificado, sem proxy nem redirecionamento."""
    u = urlparse(info['url'])
    token = parse_qs(u.query).get('t', [''])[0]
    if (u.scheme != 'http' or u.hostname != '127.0.0.1' or u.username or u.password or not u.port
            or u.path != '/' or not token or info.get('url_sem_token') != f'http://127.0.0.1:{u.port}/'):
        raise SystemExit('Endereço inválido no registro do painel. Instância preservada.')
    c = http.client.HTTPConnection('127.0.0.1', u.port, timeout=tempo)
    try:
        c.request('GET', '/api/status', headers={'X-Painel-Token': token})
        r = c.getresponse()
        if r.status != 200 or not r.getheader('Server', '').startswith('PainelCarteira/'):
            raise SystemExit('A porta não confirmou a identidade do painel. Instância preservada.')
        return json.loads(r.read())
    except (OSError, http.client.HTTPException):
        return None
    finally:
        c.close()


def _processo(info, pasta, arq):
    """PID, criação, executável, script, pasta e porta. Nunca encerra por PID isolado."""
    import psutil
    try:
        p = psutil.Process(int(info['pid']))
        criado = p.create_time()
        if criado > arq.stat().st_mtime + 1 or (info.get('inicio') and info['inicio'] != criado):
            return None  # PID reutilizado
        args = p.cmdline()
        script = Path(__file__).resolve()
        if info.get('script') and Path(info['script']).resolve() != script:
            import versoes
            anterior = Path(info['script']).resolve()
            if (anterior.parents[2].parent != versoes.raiz_versoes().resolve()
                    or anterior.relative_to(anterior.parents[2]).as_posix() != 'diagnostico-v2/painel/painel-carteira.py'
                    or versoes.conferir(anterior.parents[2])):
                raise SystemExit('A instalação anterior não pôde ser verificada. Processo preservado.')
        if (Path(p.exe()).name.lower() not in ('python.exe', 'pythonw.exe', 'python', 'python3')
                or '--pasta' not in args or Path(args[args.index('--pasta')+1]).resolve() != Path(pasta).resolve()
                or not any(Path(x).name == 'painel-carteira.py' and Path(x).resolve() in
                           (script, Path(info.get('script', '')).resolve()) for x in args)):
            raise SystemExit('Não foi possível confirmar a instância desta empresa. Processo preservado.')
        port = urlparse(info['url']).port
        ouvindo = [c.laddr for c in p.net_connections(kind='tcp') if c.status == 'LISTEN']
        if ('127.0.0.1', port) not in ouvindo and (ouvindo or any(
                c.status == 'LISTEN' and c.laddr.port == port for c in psutil.net_connections(kind='tcp'))):
            raise SystemExit('Porta divergente. Processo preservado.')
        return p
    except psutil.NoSuchProcess:
        return None
    except (psutil.Error, KeyError, IndexError, ValueError, OSError) as e:
        raise SystemExit('Identidade incerta. Processo preservado.') from e


def _recuperar(p, info, pasta, arq, anterior):
    import controle_execucao as ctrl
    import psutil
    if not info.get('inicio') or not info.get('guarda') or info['guarda'] != str(ctrl.diretorio().resolve()):
        raise SystemExit('Painel anterior sem guarda de gravação. Finalize somente a janela desta empresa após salvar.')
    try:
        with _atividade(pasta):
            def atividade():
                console = Path(os.environ.get('SystemRoot', 'C:/Windows')) / 'System32/conhost.exe'
                filhos = [f for f in p.children() if os.name != 'nt' or Path(f.exe()) != console]
                if any(c.status == 'ESTABLISHED' for c in p.net_connections(kind='tcp')) or filhos:
                    raise SystemExit('Painel em uso. Aguarde o fim da operação.')
                return p.cpu_times(), p.io_counters().write_count
            antes = atividade()
            time.sleep(1)
            if (antes != atividade() or arq.read_bytes() != anterior or _processo(info, pasta, arq) != p
                    or not p.is_running()):
                raise SystemExit('O painel está em atividade ou mudou de processo. Tente novamente.')
            p.terminate()
            p.wait(6)
    except (ctrl.Parada, psutil.Error, OSError) as e:
        raise SystemExit('Operação protegida. Aguarde a conclusão da gravação ou geração.') from e


def reaproveitar(pasta, abrir=webbrowser.open, responde=None, pid_vivo=None, fornecedor=None, revisao=None):
    from arquivos_producao import controle
    arq = controle(pasta) / ARQ_TRAVA
    try:
        anterior = arq.read_bytes()
        info = json.loads(anterior)
    except FileNotFoundError:
        return False
    except (OSError, ValueError) as e:
        raise SystemExit('Registro de abertura incompleto. Aguarde a inicialização do painel.') from e
    if not isinstance(info, dict) or not info.get('pid'):
        raise SystemExit('Registro de instância sem identificação. Nenhum processo foi encerrado.')
    if info.get('host') and info['host'].casefold() != socket.gethostname().casefold():
        raise SystemExit('Painel aberto em outro computador. A instância foi preservada.')
    if responde:
        vivo = responde(info.get('url_sem_token') or info['url'].split('?')[0])
        proc = None
    else:
        proc = _processo(info, pasta, arq)
        estado = _status(info) if proc else None
        if proc and estado is None:
            time.sleep(0.6)
            estado = _status(info)
        vivo = estado is not None
        if vivo and info.get('inicio') and (estado.get('publicacao') != info.get('publicacao')
                or estado.get('cliente_id') != hashlib.sha256(str(Path(pasta).resolve()).lower().encode()).hexdigest()[:16]):
            raise SystemExit('A instância respondeu por outra carteira ou publicação. Nenhum processo foi encerrado.')
        if vivo and (estado.get('pid', proc.pid) != proc.pid or estado.get('estado') == 'em_execucao' and
                     (info.get('revisao_pf') != revisao or info.get('fornecedor') != fornecedor)):
            raise SystemExit('Instância ocupada ou divergente. Aguarde a geração em andamento.')
    if vivo and (not revisao or info.get('revisao_pf') == revisao):
        if info.get('fornecedor') == fornecedor:
            abrir(info['url'])
            return True
        if not proc or fornecedor and info.get('fornecedor'):
            raise SystemExit('O painel já está aberto em outra sessão de fornecedor. Encerre a janela após salvar.')
    if proc:
        _recuperar(proc, info, pasta, arq, anterior)
    if arq.exists():
        if arq.read_bytes() != anterior:
            raise SystemExit('Outra instância iniciou. Abra novamente.')
        arq.unlink()
    return False


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pasta', required=True, type=Path)
    ap.add_argument('--skill', type=Path, default=None)
    ap.add_argument('--porta', type=int, default=0)
    ap.add_argument('--sem-navegador', action='store_true')
    ap.add_argument('--autonomo', action='store_true', help='Abrir pelo Explorador ou D2 sem uso de IA')
    ap.add_argument('--atualizar', action='store_true', help='Aplica as regras da publicação somente à carteira desta pasta')
    ap.add_argument('--orcamento-assistente', type=int, nargs=3, metavar=('TOKENS', 'CHAMADAS', 'SEGUNDOS'),
                    help='registra limites já autorizados para carteira antiga sem orçamento registrado')
    a = ap.parse_args()
    if a.autonomo:
        os.environ['DIAG_V2_ASSISTENTE_SEM_IA'] = '1'
    pasta = a.pasta.resolve()
    if pasta.name != '2. Diagnóstico':
        raise SystemExit('Abra a pasta 2. Diagnóstico da empresa.')
    scripts = (AQUI.parent / 'scripts').resolve()
    if a.skill and (a.skill / 'scripts').resolve() != scripts:
        raise SystemExit('A versão do painel diverge do gerador. Reabra pela skill vigente.')
    sys.path.insert(0, str(scripts))
    import atualizacao_pf
    publicacao = atualizacao_pf.publicacao_ativa(profunda=True)
    painel = PainelCarteira(pasta, scripts)
    try:
        arq = painel.arq_carteira()
    except FileNotFoundError as exc:
        print('[ERRO] %s\n       Pasta: %s' % (exc, pasta))
        return 2
    if a.orcamento_assistente:
        tokens, chamadas, segundos = a.orcamento_assistente
        try:
            painel.assistente.autorizar_limites(dict(tokens=tokens, chamadas=chamadas, segundos=segundos, tentativas=1))
        except (ValueError, painel.assistente.ctrl.Parada, painel.assistente.exe.SemExecutor) as erro:
            print(f'[ERRO] {erro}')
            return 2
    revisao = hashlib.sha256(publicacao['hash'].encode() + b''.join(p.read_bytes() for p in (
        Path(__file__), AQUI / 'painel-carteira.html', AQUI.parent / 'references' / 'melhorias_pf.json',
        AQUI.parent / 'scripts' / 'atualizacao_pf.py'))).hexdigest()
    if a.atualizar and arq.resolve() != painel.C.arquivo_carteira(pasta).resolve():
        raise SystemExit('Abra a pasta da carteira de produção. Cópias de entregas não são atualizáveis.')

    def reabrir(url):
        if a.atualizar:
            from http.client import HTTPConnection
            from urllib.parse import parse_qs
            u = urlparse(url)
            if u.hostname != '127.0.0.1' or u.scheme != 'http' or not u.port:
                raise SystemExit('Endereço local do painel inválido.')
            conexao = HTTPConnection('127.0.0.1', u.port, timeout=120)
            try:
                corpo = dict(cliente_id=painel.cliente_id, pacote=painel.carteira()['versao_diagnostico'])
                conexao.request('POST', '/api/atualizar', json.dumps(corpo),
                                {'X-Painel-Token':parse_qs(u.query)['t'][0], 'Content-Type':'application/json'})
                resposta = conexao.getresponse()
                if resposta.status != 200:
                    raise SystemExit('Painel recusou a atualização. Confira a empresa e a revisão.')
                print(json.loads(resposta.read())['resultado']['situacao'])
            finally:
                conexao.close()
        if not a.sem_navegador:
            webbrowser.open(url)

    import arquivos_producao as AP
    AP.recuperar_entrega(pasta)
    if reaproveitar(pasta, abrir=reabrir, fornecedor=painel.assistente.fornecedor, revisao=revisao):
        return 0
    if a.atualizar:
        import arquivos_producao as AP
        import controle_execucao as CTRL
        with CTRL.exclusao('entrada'), CTRL.exclusao('empresa'):
            CTRL.ativos_da_rodada()
            AP.organizar(pasta)
        painel = PainelCarteira(pasta, scripts)
        arq = painel.arq_carteira()
    import psutil
    import controle_execucao as ctrl
    painel.publicacao = publicacao['hash']
    srv, url, _ = iniciar(painel, a.porta)
    arq_trava = painel.C.ctrl(pasta) / ARQ_TRAVA
    arq_trava.parent.mkdir(parents=True, exist_ok=True)
    info = dict(pid=os.getpid(), inicio=psutil.Process().create_time(), host=socket.gethostname(),
                url=url, revisao_pf=revisao, publicacao=painel.publicacao, url_sem_token=url.split('?')[0],
                fornecedor=painel.assistente.fornecedor, script=str(Path(__file__).resolve()),
                guarda=str(ctrl.diretorio().resolve()))
    try:
        with arq_trava.open('x', encoding='utf-8') as f:
            json.dump(info, f)
    except FileExistsError:
        srv.server_close()
        raise SystemExit('Outra abertura está em curso. Aguarde e abra novamente.')
    try:
        if a.atualizar:
            with _atividade(pasta):
                print(painel.atualizacao(True)['situacao'])
        print('Painel final de revisão: %s' % painel.raiz.name)
        print('Carteira: %s' % arq)
        print('Decisões: %s' % painel.arq_decisoes)
        print('Endereço: %s' % url.split('?')[0])
        print('Deixe esta janela aberta enquanto revisa. Ctrl+C ou fechar a janela encerra o painel.', flush=True)
        if not a.sem_navegador:
            webbrowser.open(url)
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
        while painel.job.get('estado') == 'em_execucao':
            time.sleep(0.2)
        if ctrl.ler(arq_trava, {}).get('url') == url:
            arq_trava.unlink(missing_ok=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
