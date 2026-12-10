"""Conclui e publica uma versão do levantamento, sem dependência do Excel COM."""
import argparse
import hashlib
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import shutil
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levantamento import Contexto, executar_recortes
from contrato import (arquivos_da_skill, carregar_spec, caminho, dinheiro, hash_base, parametros_analise,
                      salvar_json, versao_arquivo, versao_skill)
from iss_base import caminho_avaliacao, linha_resumo
from validar_iss import validar as validar_iss
from frentes import avaliar_cobertura, estado_cobertura
from familias import avaliar_investigacao, carregar_familias, incorporar
from carteira import avaliar_carteira, tabela_markdown


def arquivar(origem, destino, esperado=None):
    antes = versao_arquivo(origem)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origem, destino)
    if antes != versao_arquivo(origem) or hash_base(destino) != (esperado or hash_base(origem)):
        raise ValueError(f'Fonte mudou durante o arquivamento: {origem}')
    return antes


def destino_curto(pasta, nome, limite=259):
    """Cópia no pacote abaixo do MAX_PATH: encurta o nome, nunca a pasta (449, 079 com 280 caracteres, 10/12/2026)."""
    d = Path(pasta) / nome
    excesso = len(str(d)) - limite
    if excesso <= 0:
        return d
    stem, suf = Path(nome).stem, Path(nome).suffix
    return d.with_name(stem[:max(8, len(stem) - excesso)].rstrip(' .-') + suf)


def consultas_fora_da_leitura(spec, lidas):
    """{código: motivo} das consultas declaradas em `spec.consultas` que os recortes não leram. Cada uma exige o motivo
    em `spec.consultas_nao_analisadas`; sem ele, ValueError. Função pura (AO04): `lidas` são os códigos lidos (no motor,
    ctx.fontes); um validador prévio pode passar as consultas que os recortes leem."""
    fora = {}
    for codigo in spec['consultas'].keys() - set(lidas):
        motivo = spec.get('consultas_nao_analisadas', {}).get(codigo)
        if not motivo:
            raise ValueError(f'{codigo}: consulta declarada sem leitura ou limitação documentada')
        fora[codigo] = motivo
    return fora


def diagnosticar(especificacao):
    # Alocar o estado antes de validar a configuração fiscal.
    spec, raiz, saida = carregar_spec(especificacao)
    versao = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:12]
    pacote = saida / 'diagnosticos' / versao
    pacote.mkdir(parents=True, exist_ok=False)
    estado = pacote / 'diagnostico.json'
    apresentacao = saida / 'apresentacoes' / versao
    raiz_skill = Path(__file__).resolve().parent.parent
    skill = versao_skill(raiz_skill)       # qual implementação produziu esta versão: hash, grupos, commit e release
    meta = {'versao_analise': versao, 'cliente': spec.get('cliente') or raiz.name,
            'raiz_cliente': str(raiz), 'escopo': spec.get('escopo') or list(spec.get('consultas', {})),
            'versao_skill': skill}
    salvar_json(estado, dict(meta, estado='em andamento'))
    try:
        # Conferência obrigatória do ISS (Tema 118): sem registro rastreável por competência, a versão não é concluída.
        falhas_iss = validar_iss(raiz)
        if falhas_iss:
            raise ValueError('Conferência ISS reprovada (' + str(len(falhas_iss)) + ' falha(s)): ' + ' | '.join(falhas_iss[:3]))
        avaliacao_iss = caminho_avaliacao(raiz)
        ctx = Contexto(especificacao)
        ctx.saida = pacote
        regras = caminho(raiz, spec['recortes'])
        arquivar(regras, pacote / 'recortes.py')
        parametros = parametros_analise(spec)
        salvar_json(pacote / 'parametros.json', parametros)
        salvar_json(pacote / 'skill_versao.json', {'versao_skill': skill, 'arquivos': arquivos_da_skill(raiz_skill),
                                                   'consultas_declaradas': sorted(spec.get('consultas', {}))})
        for relativo in spec.get('arquivos_analise', []):
            ctx.documentos[relativo] = versao_arquivo(caminho(raiz, relativo))
        ctx.documentos[str(avaliacao_iss.relative_to(raiz))] = versao_arquivo(avaliacao_iss)
        ctx.verificar_conteudo = True
        executar_recortes(ctx)
        if hash_base(regras) != hash_base(pacote / 'recortes.py'):
            raise ValueError('Recortes mudaram durante a execução')
        if parametros_analise(carregar_spec(especificacao)[0]) != parametros:
            raise ValueError('Parâmetros fiscais mudaram durante a execução')
        for idx, (codigo, fonte) in enumerate(ctx.fontes.items()):
            origem = Path(fonte['arquivo'])
            destino = destino_curto(pacote / 'fontes' / str(idx), origem.name)
            tamanho, mtime = arquivar(origem, destino, fonte['sha256'])
            identidade = [str(origem), spec['consultas'][codigo]['aba_base'], tamanho, mtime]
            if hashlib.sha256(json.dumps(identidade).encode()).hexdigest() != fonte['versao']:
                raise ValueError(f'{codigo}: fonte mudou desde a leitura')
            fonte['copia'] = str(destino.relative_to(pacote))
        documentos = {}
        for idx, (relativo, assinatura) in enumerate(ctx.documentos.items()):
            origem = caminho(raiz, relativo)
            destino = destino_curto(pacote / 'documentos' / str(idx), origem.name)
            if arquivar(origem, destino) != assinatura:
                raise ValueError(f'Documento alterado durante a execução: {relativo}')
            documentos[relativo] = {'copia': str(destino.relative_to(pacote)), 'sha256': hash_base(destino)}
        for a in ctx.achados:
            a['base'] = str(Path(a['base']).relative_to(pacote))
        reg = ctx.finalizar(gravar=False)
        cobertura = {'consultas_lidas': list(ctx.fontes), 'fora_da_leitura': {},
                     'limitacoes': spec.get('limitacoes', [])}
        cobertura['fora_da_leitura'] = consultas_fora_da_leitura(spec, ctx.fontes)
        cobertura['sem_achados'] = sorted(ctx.fontes.keys() - {a['consulta'] for a in ctx.achados})
        # Gate de completude: cada consulta e frente identificada tem destino explícito; sem isso a versão sai PRELIMINAR.
        validacao_cobertura = avaliar_cobertura(spec, raiz, ctx.achados, estrito=False)
        # Camada 2 (18/11/2026): toda família de oportunidade tem estado, e toda oportunidade tem natureza, monetização, prazo e
        # composição do valor. Pendência aqui deixa a versão PRELIMINAR pelo mesmo caminho do gate de cobertura.
        from conferir_trilhas import aplicar as conferir_linhas
        validacao_cobertura = conferir_linhas(spec, raiz, saida, pacote, ctx, validacao_cobertura)
        catalogo_familias = carregar_familias()
        investigacao = avaliar_investigacao(spec, ctx.achados, catalogo_familias)
        carteira = avaliar_carteira(spec, ctx.achados, investigacao, catalogo_familias)
        validacao_cobertura = incorporar(validacao_cobertura, investigacao, carteira)
        totais = {}
        resumo = [f"Diagnóstico {meta['cliente']} · {versao}", f"Escopo: {meta['escopo']}",
                  f"Consultas lidas: {', '.join(ctx.fontes) or 'nenhuma'}. Achados: {len(ctx.achados)}."]
        from levantamento import achado_impedido
        for tipo in ('Oportunidade', 'Risco'):
            totais[tipo] = {}
            # hipótese juridicamente impedida (25/11/2026): valor teórico em grupo próprio, fora de aprovado/pendente e do
            # total confirmado; não é crédito confirmado nem disponível
            for situacao in ('aprovado', 'pendente', 'cancelado'):
                grupo = [a for a in ctx.achados if a['tipo'] == tipo and a['status'] == situacao
                         and (situacao == 'cancelado' or not achado_impedido(a))]
                valores = [Decimal(str(a['valor'])) for a in grupo if a['valor'] is not None]
                totais[tipo][situacao] = {'quantidade': len(grupo), 'valor': dinheiro(sum(valores)),
                                          'sem_valor': len(grupo) - len(valores)}
            impedidas = [a for a in ctx.achados if a['tipo'] == tipo and a['status'] != 'cancelado' and achado_impedido(a)]
            resumo.append(tipo + ' · ' + ' | '.join(f"{k}: {v['quantidade']} (R$ {v['valor']:.2f})" for k,v in totais[tipo].items()))
            if impedidas:
                vi = [Decimal(str(a['valor'])) for a in impedidas if a['valor'] is not None]
                totais[tipo]['impedido'] = {'quantidade': len(impedidas), 'valor': dinheiro(sum(vi)),
                                            'sem_valor': len(impedidas) - len(vi)}
                resumo.append(f"{tipo} · hipóteses juridicamente impedidas: {len(impedidas)} "
                              f"(R$ {totais[tipo]['impedido']['valor']:.2f} de valor teórico; fora de aprovado, pendente e de "
                              f"todo total: não é crédito confirmado nem disponível) · {', '.join(a['id'] for a in impedidas)}")
            # Regra de 16/11/2026: estimadas e "a apurar" vão ao Sumário/e-mail, fora do total confirmado.
            # Sobrepostas ficam fora de qualquer subtotal conjunto até a conciliação.
            apresentaveis = [a for a in ctx.achados if a['tipo'] == tipo and a['status'] == 'pendente' and not achado_impedido(a)
                             and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar')]
            import totalizacao as TZ
            sobrepostas = {a['id'] for a in apresentaveis
                           if TZ.ids(a) or a['apresentacao'].get('sobreposicao_externa')}
            for a in apresentaveis:
                sobrepostas |= set(TZ.ids(a)) & {b['id'] for b in apresentaveis}
            estimadas = [a for a in apresentaveis if a['apresentacao']['classe'] == 'estimada']
            livres = [a for a in estimadas if a['id'] not in sobrepostas]
            totais[tipo]['apresentacao'] = {
                'confirmado': totais[tipo]['aprovado']['valor'],
                'estimadas': len(estimadas), 'a_apurar': len(apresentaveis) - len(estimadas),
                'estimado_sem_sobreposicao': dinheiro(sum(Decimal(str(a['valor'])) for a in livres)),
                'sobrepostas_fora_do_subtotal': sorted(sobrepostas)}
            # 2.3.0: totalização única (bruto, ajustes demonstrados, líquido) — a mesma que carteira, PF e e-mail usam
            tz = (reg.get('totalizacao') or {}).get(tipo)
            if tz:
                totais[tipo]['totalizacao'] = tz
                for cl in ('confirmado', 'estimado'):
                    if tz[cl]['quantidade']:
                        resumo.append(f'{tipo} · {cl}: ' + TZ.texto(tz[cl]))
            if apresentaveis or impedidas:
                ap = totais[tipo]['apresentacao']
                resumo.append(f"{tipo} · total confirmado R$ {ap['confirmado']:.2f} | estimadas: {ap['estimadas']} "
                              f"(R$ {ap['estimado_sem_sobreposicao']:.2f} sem sobreposição; fora do total) | a apurar: {ap['a_apurar']}"
                              + (f" | sobrepostas, sem subtotal conjunto: {', '.join(ap['sobrepostas_fora_do_subtotal'])}" if sobrepostas else ''))
        iss = json.loads(avaliacao_iss.read_text(encoding='utf-8-sig'))
        resumo.append(linha_resumo(iss))
        resumo.append(validacao_cobertura['resumo'])
        resumo.append(carteira['resumo'])
        resumo.extend(f'{k}: {v}' for k,v in cobertura['fora_da_leitura'].items())
        resumo.extend(cobertura['limitacoes'])
        if cobertura['sem_achados']:
            resumo.append('Consultas lidas sem achado registrado: ' + ', '.join(cobertura['sem_achados']))
        # Os motivos individuais completos ficam no registro, inclusive em lotes extensos.
        pendentes = [a for a in ctx.achados if a['pendencias']]
        for a in pendentes[:5]:
            resumo.append(a['id'] + ': ' + ', '.join(a['pendencias']))
        if len(pendentes) > 5:
            resumo.append(f'Mais {len(pendentes) - 5} achados com pendências em achados.json.')
        # Linhas da mesma consulta podem constar em hipóteses pendentes ou canceladas.
        # O motor já bloqueia sobreposição aprovada de mesmo tipo sobre a mesma base.
        sobreposicoes = []
        for i, a in enumerate(ctx.achados):
            ids = set(a['linhas_origem'])
            for b in ctx.achados[:i]:
                if (a['fonte']['arquivo'] != b['fonte']['arquivo'] or
                    spec['consultas'][a['consulta']]['aba_base'] != spec['consultas'][b['consulta']]['aba_base']):
                    continue
                comuns = ids.intersection(b['linhas_origem'])
                if comuns:
                    sobreposicoes.append({'achados': [b['id'], a['id']], 'linhas_origem': sorted(comuns)})
        reg.update(meta, sobreposicoes=sobreposicoes, cobertura=cobertura, validacao_cobertura=validacao_cobertura,
                   carteira=carteira, totais_por_status=totais, documentos_arquivados=documentos,
                   iss={'totais': iss['totais'], 'cenarios': iss['cenarios'], 'avaliacao': str(avaliacao_iss.relative_to(raiz)),
                        'entradas_hash': iss['entradas_hash']})
        from checklist_execucao import incorporar as incorporar_checklist
        pos_resumo = resumo.index(validacao_cobertura['resumo'])
        incorporar_checklist(reg, spec, pacote)
        resumo[pos_resumo] = validacao_cobertura['resumo']
        salvar_json(pacote / 'achados.json', reg)
        (pacote / 'resumo.txt').write_text('\n'.join(resumo) + '\n', encoding='utf-8')
        salvar_json(pacote / 'carteira.json', carteira)
        (pacote / 'carteira.md').write_text(tabela_markdown(carteira), encoding='utf-8')
        salvar_json(apresentacao / 'estado.json', dict(versao_analise=versao, estado='aguardando montagem'))
        # Última gravação libera a leitura do pacote. Uma interrupção deixa a versão inelegível.
        salvar_json(estado, dict(meta, estado='concluído' if estado_cobertura(reg) == 'cobertura_completa' else 'trabalho_local_pendente', registro_sha256=hash_base(pacote / 'achados.json'),
                                 cobertura=estado_cobertura(reg), cobertura_pendencias=len(validacao_cobertura['pendencias'])))
    except Exception as erro:
        salvar_json(estado, dict(meta, estado='falhou', erro=str(erro)))
        raise
    # Painel final [PF]: a carteira da versão fica pronta para a revisão do Diego (references/carteira-painel.md). A
    # geração da entrega revisada roda este motor de novo com spec['revisao'] e não regrava a carteira que ele revisa.
    # Falha no painel preserva a análise, mas impede declarar a execução concluída.
    if not spec.get('revisao'):
        try:
            from carteira_automatica import gravar as gravar_carteira
            arq, aviso = gravar_carteira(pacote)
            print(f'[PF] Carteira pronta para revisão no painel final: {arq}', file=sys.stderr)
            if aviso:
                print('[AVISO] ' + aviso, file=sys.stderr)
        except Exception as erro:
            salvar_json(estado, dict(meta, estado='falhou_painel', erro=str(erro), analise_preservada=True))
            raise RuntimeError(f'Painel não gerado; análise preservada em {pacote}: {erro}') from erro
        if aviso:
            salvar_json(estado, dict(meta, estado='reconciliar_carteira', erro=aviso, analise_preservada=True))
            raise RuntimeError(aviso)
        if estado_cobertura(reg) != 'cobertura_completa':
            salvar_json(estado, dict(meta, estado='trabalho_local_pendente', cobertura=estado_cobertura(reg), analise_preservada=True))
            raise RuntimeError('Concluir itens de cobertura local antes de devolver para revisão; carteira preservada para continuação.')
    if spec.get('revisao') and estado_cobertura(reg) != 'cobertura_completa':
        raise RuntimeError('Revisão preliminar. Confira cada pendência no checklist por consulta.')
    return pacote


def configurar_saida():
    """D1 (F0, 16/11/2026): stdout e stderr em UTF-8 em qualquer ambiente, inclusive com `python -I`, que ignora
    PYTHONIOENCODING. Sem isso, em pipe no Windows o caminho do pacote ("2. Diagnóstico") saía em cp1252 e quem lê
    em UTF-8 recebia o caminho corrompido. Mesmo padrão de levantamento.py."""
    for nome in ('stdout', 'stderr'):
        fluxo = getattr(sys, nome)
        try:
            fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError as erro:
            # Erro recuperável: saída sem reconfigure (pythonw, objeto substituto). Use --json, que só emite ASCII.
            if sys.stderr is not None and nome == 'stdout':
                print(f'[AVISO] saída sem UTF-8 ({erro}); use --json', file=sys.stderr)


if __name__ == '__main__':
    configurar_saida()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('especificacao')
    p.add_argument('--json', action='store_true',
                   help='uma linha JSON só com ASCII (acentos escapados), para leitura por outro programa: '
                        '{"estado": "concluído", "pacote": ...} ou, na falha, {"estado": "falhou", "erro": ...}')
    args = p.parse_args()
    try:
        pacote = diagnosticar(args.especificacao)
    except Exception as erro:
        # A falha continua impeditiva: o traceback vai para o stderr e o código de saída é 1.
        if args.json:
            print(json.dumps({'estado': 'falhou', 'erro': f'{type(erro).__name__}: {erro}'}, ensure_ascii=True))
        raise
    if args.json:
        print(json.dumps({'estado': 'concluído', 'pacote': str(pacote)}, ensure_ascii=True))
    else:
        print(pacote)
