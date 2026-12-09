"""Camada 2 do diagnóstico: investigação exploratória por famílias de oportunidade.

As consultas do MA mostram o que foi parametrizado para aparecer. As maiores oportunidades costumam estar fora delas
(retenção sofrida e não deduzida, débito quitado duas vezes, saldo parado, tese do setor). Este módulo exige que cada
família do catálogo (`references/familias_oportunidades.json`) receba um estado explícito na especificação do cliente e
junta o resultado ao registro do gate de cobertura (`frentes.py`): família sem estado deixa a versão PRELIMINAR.

Contrato (chaves novas e opcionais da especificação; entram em `parametros_analise`):

  "perfil":   {"irpj": "lucro_real", "pis_cofins": "cumulativo", "receita_servicos": true, ...}   # só orienta `propor`
  "familias": {
     "RET_CONTRIB": {"estado": "investigada", "achados": ["A1"]},
     "PAG_A_MAIOR": {"estado": "sem_achado", "verificacao": {"criterio": "...", "resultado": "...", "referencia": "..."}},
     "CRED_ICMS":   {"estado": "inaplicavel", "motivo": {"codigo": "ATIVIDADE_INCOMPATIVEL", "atividade": "...", "norma": "..."},
                     "elegibilidade_juridica": {"status": "inelegivel"}},
     "PREV_VERBAS": {"estado": "nao_investigada", "pendente": {"descricao": "...", "destrava": "..."}}
  }

Estados:
  investigada      a família gerou achado(s) registrados (confirmado, estimado, a apurar, risco, ou cancelado com motivo).
  sem_achado       investigada e nada encontrado: exige o critério testado, o resultado e onde está a prova.
  inaplicavel      a lei ou a atividade afasta a família: motivo estruturado (os mesmos códigos do gate de cobertura).
  nao_investigada  ainda não olhada: exige o que falta e o que destrava; SEMPRE deixa a cobertura incompleta.

Falta de documento não torna a família inaplicável nem sem achado: registre a oportunidade como `a_apurar` (com o dado
que destrava o cálculo) e a família fica `investigada`. Chaves iniciadas por `_` são dicas do `propor` e são ignoradas.

Uso:
  python -I familias.py listar
  python -I familias.py propor  "<especificacao.json>"                # imprime o esqueleto de "familias"; não grava
  python -I familias.py avaliar "<especificacao.json>" ["<achados.json>"]
"""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frentes import ESTADO_INCOMPLETA, MOTIVOS_INAPLICAVEL, _texto, resumo_texto, validar_motivo

CATALOGO_FAMILIAS = Path(__file__).resolve().parents[1] / 'references' / 'familias_oportunidades.json'
ESTADOS_FAMILIA = ('investigada', 'sem_achado', 'inaplicavel', 'nao_investigada', 'pendente_prova')


def carregar_familias(caminho=None):
    arquivo = Path(caminho or CATALOGO_FAMILIAS)
    dados = json.loads(arquivo.read_text(encoding='utf-8-sig'))
    ids = [f.get('id') for f in dados.get('familias', [])]
    if not ids or len(ids) != len(set(ids)) or not all(ids):
        raise ValueError('Catálogo de famílias vazio ou com id repetido')
    dados['_sha256'] = hashlib.sha256(arquivo.read_bytes()).hexdigest()
    return dados


def _pendencia(tipo, chave, mensagem):
    return {'tipo': tipo, 'chave': chave, 'mensagem': f'{tipo}: {mensagem}'}


def familia_do_achado(spec, achado):
    """Família declarada para o achado em `carteira.<id>.familia` (especificação) ou em `apresentacao.familia`."""
    return ((spec.get('carteira') or {}).get(achado['id']) or {}).get('familia') or (achado.get('apresentacao') or {}).get('familia')


def avaliar_investigacao(spec, achados, catalogo=None):
    """Devolve o registro de auditoria da camada 2. Nunca levanta por erro de contrato: a violação vira pendência e a
    versão sai preliminar, como no gate de cobertura em modo não estrito."""
    dados = catalogo or carregar_familias()
    fams = {f['id']: f for f in dados['familias']}
    declarado = spec.get('familias')
    pend, avisos, linhas, familia_de = [], [], [], {}
    por_id = {a['id']: a for a in achados}
    if declarado is None:
        pend.append(_pendencia('INVESTIGACAO_NAO_REGISTRADA', None,
                               'a especificação não traz a matriz "familias" (camada 2). Gere o esqueleto com `familias.py propor` '
                               'e dê um estado a cada família'))
    elif not isinstance(declarado, dict):
        pend.append(_pendencia('FAMILIA_CONTRATO_INVALIDO', None, '"familias" deve ser um objeto {id: {estado: …}}'))
    decl = declarado if isinstance(declarado, dict) else {}
    for fid in sorted(set(decl) - set(fams)):
        pend.append(_pendencia('FAMILIA_DESCONHECIDA', fid, f'{fid} não existe no catálogo de famílias'))

    for fid, fam in fams.items():
        d = decl.get(fid)
        reg = {'id': fid, 'grupo': fam['grupo'], 'titulo': fam['titulo'], 'estado': None, 'achados': []}
        linhas.append(reg)
        if d is None:
            if isinstance(declarado, dict):
                pend.append(_pendencia('FAMILIA_SEM_ESTADO', fid, f'{fid} ({fam["titulo"]}) não tem estado na especificação'))
            continue
        if not isinstance(d, dict):
            pend.append(_pendencia('FAMILIA_CONTRATO_INVALIDO', fid, f'{fid} deve ser um objeto com "estado"'))
            continue
        estado = d.get('estado')
        reg['estado'] = estado
        if _texto(d.get('detalhe')):
            reg['detalhe'] = _texto(d.get('detalhe'))
        if estado not in ESTADOS_FAMILIA:
            pend.append(_pendencia('FAMILIA_ESTADO_INVALIDO', fid, f'{fid} estado={estado!r}; aceitos {list(ESTADOS_FAMILIA)}'))
        elif estado == 'investigada':
            ids = d.get('achados')
            if not isinstance(ids, list) or not ids:
                pend.append(_pendencia('FAMILIA_SEM_ACHADO_DECLARADO', fid,
                                       f'{fid} investigada exige "achados" (ids registrados); sem achado, use sem_achado com a verificação'))
                ids = []
            for i in ids:
                if i not in por_id:
                    pend.append(_pendencia('FAMILIA_ACHADO_INEXISTENTE', f'{fid}:{i}', f'{fid} cita o achado {i}, que não está no registro'))
                elif familia_de.get(i, fid) != fid:
                    pend.append(_pendencia('ACHADO_EM_DUAS_FAMILIAS', i, f'{i} citado em {familia_de[i]} e em {fid}'))
                else:
                    familia_de[i] = fid
            reg['achados'] = list(ids)
        elif estado == 'pendente_prova':
            p = d.get('pendente') or {}
            if not all(_texto(p.get(k)) for k in ('documento', 'destrava', 'fontes_lidas', 'resultado_local')):
                pend.append(_pendencia('PROVA_EXTERNA_INCOMPLETA', fid, f'{fid}: exige documento, destrava, fontes_lidas e resultado_local'))
            if p.get('trabalho_local_esgotado') is not True:
                pend.append(_pendencia('TRABALHO_LOCAL_ABERTO', fid, f'{fid}: conclua as verificações independentes antes da revisão'))
            reg['pendente'] = p
        elif estado == 'sem_achado':
            v = d.get('verificacao') or {}
            faltam = [c for c in ('criterio', 'resultado', 'referencia') if not _texto(v.get(c) if isinstance(v, dict) else None)]
            if faltam:
                pend.append(_pendencia('FAMILIA_SEM_VERIFICACAO', fid,
                                       f'{fid} sem_achado exige verificacao {{criterio, resultado, referencia}}; faltam {faltam}'))
            else:
                reg['verificacao'] = {c: _texto(v[c]) for c in ('criterio', 'resultado', 'referencia')}
        elif estado == 'inaplicavel':
            juridico = _texto((d.get('elegibilidade_juridica') or {}).get('status'))
            for erro in validar_motivo(f'família {fid}', d.get('motivo'), MOTIVOS_INAPLICAVEL, juridico):
                tipo, _, resto = erro.partition(': ')
                pend.append(_pendencia('FAMILIA_' + tipo, fid, resto))
            reg['motivo'] = d.get('motivo')
        else:  # nao_investigada: fica visível e bloqueia a cobertura completa
            p = d.get('pendente') or {}
            faltam = [c for c in ('descricao', 'destrava') if not _texto(p.get(c) if isinstance(p, dict) else None)]
            if faltam:
                pend.append(_pendencia('FAMILIA_PENDENTE_INCOMPLETA', fid, f'{fid} nao_investigada exige pendente {{descricao, destrava}}; faltam {faltam}'))
            else:
                reg['pendente'] = {c: _texto(p[c]) for c in ('descricao', 'destrava')}
            pend.append(_pendencia('FAMILIA_NAO_INVESTIGADA', fid, f'{fid} ({fam["titulo"]}) ainda não foi investigada'))

    # Cada oportunidade ativa pertence a uma família (pela matriz ou pela declaração do próprio achado).
    estado_de = {l['id']: l['estado'] for l in linhas}
    for a in achados:
        fid = familia_do_achado(spec, a)
        if a['id'] not in familia_de and fid:
            if fid not in fams:
                pend.append(_pendencia('ACHADO_FAMILIA_DESCONHECIDA', a['id'], f'{a["id"]} declara a família {fid!r}, que não existe no catálogo'))
                continue
            familia_de[a['id']] = fid
            if isinstance(declarado, dict) and estado_de.get(fid) in ('sem_achado', 'inaplicavel', 'nao_investigada', 'pendente_prova'):
                pend.append(_pendencia('FAMILIA_ESTADO_INCOERENTE', fid,
                                       f'{fid} está como {estado_de[fid]}, mas o achado {a["id"]} pertence a ela'))
            next(l for l in linhas if l['id'] == fid)['achados'].append(a['id'])
        if (isinstance(declarado, dict) and a['tipo'] == 'Oportunidade' and a['status'] != 'cancelado'
                and a['id'] not in familia_de):
            pend.append(_pendencia('ACHADO_SEM_FAMILIA', a['id'],
                                   f'{a["id"]} não pertence a nenhuma família: cite-o em "familias.<id>.achados" ou em "carteira.{a["id"]}.familia"'))

    por_estado = {}
    for l in linhas:
        por_estado.setdefault(l['estado'] or 'SEM_ESTADO', []).append(l['id'])
    corpo = {'versao': 1, 'catalogo': {'versao': dados.get('versao'), 'atualizado_em': dados.get('atualizado_em'),
                                       'familias': len(fams), 'sha256': dados.get('_sha256')},
             'familias': linhas, 'por_estado': {k: sorted(v) for k, v in sorted(por_estado.items())},
             'familia_de': dict(sorted(familia_de.items())), 'pendencias': pend, 'avisos': avisos, 'completa': not pend}
    corpo['resumo'] = _resumo(corpo)
    return corpo


def _resumo(inv):
    contagem = ', '.join(f'{k} {len(v)}' for k, v in inv['por_estado'].items())
    if inv['completa']:
        return f"Investigação (camada 2) COMPLETA: {inv['catalogo']['familias']} famílias com estado ({contagem})."
    linhas = [f"Investigação (camada 2) INCOMPLETA: {len(inv['pendencias'])} pendência(s) ({contagem})."]
    linhas += [' - ' + p['mensagem'] for p in inv['pendencias'][:6]]
    if len(inv['pendencias']) > 6:
        linhas.append(f" - … mais {len(inv['pendencias']) - 6} em achados.json (validacao_cobertura.investigacao)")
    return '\n'.join(linhas)


def incorporar(cobertura, investigacao, carteira=None):
    """Junta a camada 2 (e a carteira, quando houver) ao registro do gate de cobertura, sem mudar o que já existe:
    pendência de família ou de carteira deixa `cobertura` incompleta e a versão sai PRELIMINAR pelos mesmos caminhos."""
    novo = {k: v for k, v in cobertura.items() if k not in ('sha256', 'resumo')}
    extras = list(investigacao['pendencias']) + list((carteira or {}).get('pendencias', []))
    novo['investigacao'] = {k: investigacao[k] for k in ('versao', 'catalogo', 'familias', 'por_estado', 'familia_de')}
    novo['cobertura_da_investigacao'] = {'familias': investigacao['catalogo']['familias'],
                                         'pendencias': sorted({f"{p['tipo']}:{p['chave']}" for p in investigacao['pendencias']}),
                                         'completa': investigacao['completa']}
    if carteira is not None:
        novo['cobertura_da_carteira'] = {'oportunidades': len(carteira['itens']),
                                         'pendencias': sorted({f"{p['tipo']}:{p['chave']}" for p in carteira['pendencias']}),
                                         'completa': not carteira['pendencias']}
    novo['avisos'] = list(cobertura.get('avisos', [])) + list(investigacao['avisos']) + list((carteira or {}).get('avisos', []))
    if extras:
        novo['pendencias'] = list(cobertura['pendencias']) + extras
        novo['cobertura'] = ESTADO_INCOMPLETA
    novo['sha256'] = hashlib.sha256(json.dumps(novo, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    novo['resumo'] = resumo_texto(novo) + '\n' + investigacao['resumo']
    return novo


def propor(spec, catalogo=None):
    """Esqueleto da matriz para colar na especificação. Mantém o que já está declarado; nas demais, traz a pergunta e as
    fontes como dica (`_…`) e, quando o `perfil` contradiz o que a família requer, a sugestão de inaplicabilidade."""
    dados = catalogo or carregar_familias()
    perfil = spec.get('perfil') or {}
    atual = spec.get('familias') if isinstance(spec.get('familias'), dict) else {}
    saida = {}
    for f in dados['familias']:
        if f['id'] in atual:
            saida[f['id']] = atual[f['id']]
            continue
        item = {'estado': None, '_titulo': f['titulo'], '_pergunta': f['pergunta'], '_gatilho': f['gatilho'], '_fontes': f['fontes'],
                '_cruzamento': f['cruzamento'], '_contraprova': f['contraprova'], '_nao_conta': f['nao_conta'], '_vias': f['vias']}
        # Antes de aprofundar a família ou pedir documento: a triagem de monetização decide o esforço (monetizacao.py).
        item['_triagem'] = ('ao achar indício, responda em carteira.<id>.perspectiva, com os dados já disponíveis: passado (que pagamento '
                            'efetivo teria sido menor), futuro (débito que absorve, descontado o saldo credor) e outra via; rode '
                            'monetizacao.py triagem. Só "aprofundar" justifica investigação longa, subagente ou pedido ao cliente')
        if f.get('script'):
            item['_script'] = f['script']
        if f.get('quantificacao'):
            item['_quantificacao'] = f['quantificacao']
        if f.get('verificacao_judicial'):
            item['_verificacao_judicial'] = 'somente documentos do acervo; existência de ação anterior pode permanecer não verificada, sem bloquear'
        contra = {k: perfil[k] for k, aceitos in (f.get('requer') or {}).items() if k in perfil and perfil[k] not in aceitos}
        if contra:
            item['_sugestao'] = (f'provável inaplicavel pelo perfil {contra}: confirme no fato e informe o motivo estruturado '
                                 '(REGIME_INCOMPATIVEL, ATIVIDADE_INCOMPATIVEL ou REQUISITO_LEGAL_AUSENTE)')
        saida[f['id']] = item
    return saida


def _main(argv):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    if len(argv) < 2 or argv[1] not in ('listar', 'propor', 'avaliar') or (argv[1] != 'listar' and len(argv) < 3):
        print(__doc__)
        return 2
    dados = carregar_familias()
    if argv[1] == 'listar':
        for f in dados['familias']:
            print(f"{f['id']:26} | {f['grupo']:30} | {f['titulo']}")
        return 0
    spec = json.loads(Path(argv[2]).read_text(encoding='utf-8-sig'))
    if argv[1] == 'propor':
        print(json.dumps({'familias': propor(spec, dados)}, ensure_ascii=False, indent=2))
        return 0
    achados = json.loads(Path(argv[3]).read_text(encoding='utf-8-sig'))['achados'] if len(argv) > 3 else []
    inv = avaliar_investigacao(spec, achados, dados)
    print(inv['resumo'])
    return 0 if inv['completa'] else 1


if __name__ == '__main__':
    sys.exit(_main(sys.argv))
