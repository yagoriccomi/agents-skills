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
from contrato import carregar_spec, caminho, dinheiro, hash_base, parametros_analise, salvar_json, versao_arquivo
from iss_base import caminho_avaliacao, linha_resumo
from validar_iss import validar as validar_iss


def arquivar(origem, destino, esperado=None):
    antes = versao_arquivo(origem)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origem, destino)
    if antes != versao_arquivo(origem) or hash_base(destino) != (esperado or hash_base(origem)):
        raise ValueError(f'Fonte mudou durante o arquivamento: {origem}')
    return antes


def diagnosticar(especificacao):
    # Alocar o estado antes de validar a configuração fiscal.
    spec, raiz, saida = carregar_spec(especificacao)
    versao = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:12]
    pacote = saida / 'diagnosticos' / versao
    pacote.mkdir(parents=True, exist_ok=False)
    estado = pacote / 'diagnostico.json'
    apresentacao = saida / 'apresentacoes' / versao
    meta = {'versao_analise': versao, 'cliente': spec.get('cliente') or raiz.name,
            'raiz_cliente': str(raiz), 'escopo': spec.get('escopo') or list(spec.get('consultas', {}))}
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
            destino = pacote / 'fontes' / str(idx) / origem.name
            tamanho, mtime = arquivar(origem, destino, fonte['sha256'])
            identidade = [str(origem), spec['consultas'][codigo]['aba_base'], tamanho, mtime]
            if hashlib.sha256(json.dumps(identidade).encode()).hexdigest() != fonte['versao']:
                raise ValueError(f'{codigo}: fonte mudou desde a leitura')
            fonte['copia'] = str(destino.relative_to(pacote))
        documentos = {}
        for idx, (relativo, assinatura) in enumerate(ctx.documentos.items()):
            origem = caminho(raiz, relativo)
            destino = pacote / 'documentos' / str(idx) / origem.name
            if arquivar(origem, destino) != assinatura:
                raise ValueError(f'Documento alterado durante a execução: {relativo}')
            documentos[relativo] = {'copia': str(destino.relative_to(pacote)), 'sha256': hash_base(destino)}
        for a in ctx.achados:
            a['base'] = str(Path(a['base']).relative_to(pacote))
        reg = ctx.finalizar(gravar=False)
        cobertura = {'consultas_lidas': list(ctx.fontes), 'fora_da_leitura': {},
                     'limitacoes': spec.get('limitacoes', [])}
        for codigo in spec['consultas'].keys() - ctx.fontes.keys():
            motivo = spec.get('consultas_nao_analisadas', {}).get(codigo)
            if not motivo:
                raise ValueError(f'{codigo}: consulta declarada sem leitura ou limitação documentada')
            cobertura['fora_da_leitura'][codigo] = motivo
        cobertura['sem_achados'] = sorted(ctx.fontes.keys() - {a['consulta'] for a in ctx.achados})
        totais = {}
        resumo = [f"Diagnóstico {meta['cliente']} · {versao}", f"Escopo: {meta['escopo']}",
                  f"Consultas lidas: {', '.join(ctx.fontes) or 'nenhuma'}. Achados: {len(ctx.achados)}."]
        for tipo in ('Oportunidade', 'Risco'):
            totais[tipo] = {}
            for situacao in ('aprovado', 'pendente', 'cancelado'):
                grupo = [a for a in ctx.achados if a['tipo'] == tipo and a['status'] == situacao]
                valores = [Decimal(str(a['valor'])) for a in grupo if a['valor'] is not None]
                totais[tipo][situacao] = {'quantidade': len(grupo), 'valor': dinheiro(sum(valores)),
                                          'sem_valor': len(grupo) - len(valores)}
            resumo.append(tipo + ' · ' + ' | '.join(f"{k}: {v['quantidade']} (R$ {v['valor']:.2f})" for k,v in totais[tipo].items()))
            # Regra de 16/11/2026: estimadas e "a apurar" vão ao Sumário/e-mail, fora do total confirmado.
            # Sobrepostas ficam fora de qualquer subtotal conjunto até a conciliação.
            apresentaveis = [a for a in ctx.achados if a['tipo'] == tipo and a['status'] == 'pendente'
                             and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar')]
            sobrepostas = {a['id'] for a in apresentaveis
                           if a['apresentacao'].get('sobreposicao') or a['apresentacao'].get('sobreposicao_externa')}
            for a in apresentaveis:
                sobrepostas |= set(a['apresentacao'].get('sobreposicao') or []) & {b['id'] for b in apresentaveis}
            estimadas = [a for a in apresentaveis if a['apresentacao']['classe'] == 'estimada']
            livres = [a for a in estimadas if a['id'] not in sobrepostas]
            totais[tipo]['apresentacao'] = {
                'confirmado': totais[tipo]['aprovado']['valor'],
                'estimadas': len(estimadas), 'a_apurar': len(apresentaveis) - len(estimadas),
                'estimado_sem_sobreposicao': dinheiro(sum(Decimal(str(a['valor'])) for a in livres)),
                'sobrepostas_fora_do_subtotal': sorted(sobrepostas)}
            if apresentaveis:
                ap = totais[tipo]['apresentacao']
                resumo.append(f"{tipo} · total confirmado R$ {ap['confirmado']:.2f} | estimadas: {ap['estimadas']} "
                              f"(R$ {ap['estimado_sem_sobreposicao']:.2f} sem sobreposição; fora do total) | a apurar: {ap['a_apurar']}"
                              + (f" | sobrepostas, sem subtotal conjunto: {', '.join(ap['sobrepostas_fora_do_subtotal'])}" if sobrepostas else ''))
        iss = json.loads(avaliacao_iss.read_text(encoding='utf-8-sig'))
        resumo.append(linha_resumo(iss))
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
        reg.update(meta, sobreposicoes=sobreposicoes, cobertura=cobertura, totais_por_status=totais, documentos_arquivados=documentos,
                   iss={'totais': iss['totais'], 'cenarios': iss['cenarios'], 'avaliacao': str(avaliacao_iss.relative_to(raiz)),
                        'entradas_hash': iss['entradas_hash']})
        salvar_json(pacote / 'achados.json', reg)
        (pacote / 'resumo.txt').write_text('\n'.join(resumo) + '\n', encoding='utf-8')
        salvar_json(apresentacao / 'estado.json', dict(versao_analise=versao, estado='aguardando montagem'))
        # Última gravação libera a leitura do pacote. Uma interrupção deixa a versão inelegível.
        salvar_json(estado, dict(meta, estado='concluído', registro_sha256=hash_base(pacote / 'achados.json')))
    except Exception as erro:
        salvar_json(estado, dict(meta, estado='falhou', erro=str(erro)))
        raise
    return pacote


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('especificacao')
    print(diagnosticar(p.parse_args().especificacao))
