"""Controle de cobertura do diagnóstico: toda consulta e toda frente identificada recebe destino explícito.

Genérico: não conhece nenhum tributo. Cada consulta declara, na especificação do cliente, como suas frentes são lidas
(`extrator`) e em que estado está. O gate compara o que as consultas MOSTRAM com o que o diagnóstico REGISTROU e devolve
`cobertura_completa` ou `cobertura_incompleta`.

TRÊS COISAS DISTINTAS (nunca fundir):
  - cobertura:          toda consulta/frente tem destino rastreável. É o único que o gate decide.
  - validação técnica:  por frente; só `confirmada` (achado aprovado) é `validada`. O gate nunca promove estimada.
  - decisão comercial:  por frente; o gate só carrega o que o analista declarou (padrão `nao_decidida`).

Contrato da especificação (chaves novas e opcionais; entram em `parametros_analise`):

  "materialidade": {"limite": 3000.0}                     # configurável; nunca apaga a frente do registro de auditoria
  "descoberta_consultas": {"pasta": "2. Diagnóstico"}     # padrão; null desliga e deixa a cobertura incompleta
  "consultas_inventario": {"096": {"estado": "analisada", "extrator": {...}}, ...}
  "frentes": [{"chave": "096:A", "destino": "estimada", "achado_id": "...", ...}]

Motivos ESTRUTURADOS, sem varredura de palavras: descarte, inaplicabilidade, "sem oportunidades", apoio, consulta parcial e não
executada exigem um código de motivo e os campos que o código pede. O texto livre (`detalhe`) é sempre permitido e nunca é
analisado. Falta de documento não tem código de descarte: sem prova, o destino é `estimada` ou `a_apurar`.
"""
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventario_auto import ler_consulta

DESTINOS = ('excluida_canal', 'confirmada', 'estimada', 'a_apurar', 'risco', 'descartada', 'imaterial', 'inaplicavel')
DESTINOS_COM_ACHADO = ('confirmada', 'estimada', 'a_apurar', 'risco')
ESTADOS_CONSULTA = ('analisada', 'analisada_sem_apontamentos', 'parcial', 'nao_executada', 'inaplicavel', 'apoio', 'lida')
# 'lida' é só automático (consulta lida pelos recortes): nunca equivale a 'analisada'. O analista não a declara.
ELEGIBILIDADE = ('elegivel', 'condicionada', 'inelegivel', 'indefinida')

# Código de motivo -> campos obrigatórios. Não existe código "documental": ausência de prova não exclui oportunidade.
MOTIVOS_EXCLUSAO = {
    'REQUISITO_LEGAL_AUSENTE': ('norma', 'requisito'),
    'DUPLICIDADE_COMPROVADA': ('referencia',),
    'FORA_DO_PRAZO': ('competencias_ou_data_corte',),
    'REGIME_INCOMPATIVEL': ('regime', 'periodo'),
    'ATIVIDADE_INCOMPATIVEL': ('atividade', 'norma'),
}
MOTIVOS_INAPLICAVEL = ('REGIME_INCOMPATIVEL', 'ATIVIDADE_INCOMPATIVEL', 'REQUISITO_LEGAL_AUSENTE')
EXIGE_INELEGIBILIDADE = ('REQUISITO_LEGAL_AUSENTE', 'ATIVIDADE_INCOMPATIVEL')
PAPEIS_APOIO = ('regime', 'apuracao', 'pagamento', 'razao', 'dre', 'cadastro', 'cruzamento', 'inventario')
MOTIVOS_NAO_EXECUTADA = ('arquivo_vazio', 'nao_gerada_no_ma', 'aguardando_cliente', 'aguardando_documento', 'fora_do_escopo_acordado')
LIMITE_PADRAO = 3000.0
CATALOGO_PADRAO = Path(__file__).resolve().parents[1] / 'references' / 'catalogo_consultas.json'
DESCOBERTA_PADRAO = {'pasta': '2. Diagnóstico'}
ESTADO_COMPLETA, ESTADO_INCOMPLETA, ESTADO_NAO_VERIFICADA = 'cobertura_completa', 'cobertura_incompleta', 'cobertura_nao_verificada'


def _texto(valor):
    return '' if valor is None else str(valor).strip()


def _numero(valor):
    if isinstance(valor, bool) or valor is None:
        return None
    if isinstance(valor, (int, float)):
        return round(float(valor), 2)
    t = _texto(valor).replace('R$', '').replace(' ', '')
    if not t:
        return None
    if ',' in t:
        t = t.replace('.', '').replace(',', '.')
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def limite_materialidade(spec):
    limite = (spec.get('materialidade') or {}).get('limite', LIMITE_PADRAO)
    if isinstance(limite, bool) or not isinstance(limite, (int, float)) or limite < 0:
        raise ValueError('materialidade.limite deve ser número >= 0')
    return float(limite)


# ---------------------------------------------------------------- motivos estruturados
def validar_motivo(rotulo, motivo, permitidos, juridico_status=None):
    """Devolve lista de violações do motivo estruturado (vazia = válido). Nunca lê o texto livre `detalhe`."""
    if not isinstance(motivo, dict) or not _texto(motivo.get('codigo')):
        return [f"MOTIVO_AUSENTE: {rotulo} exige motivo estruturado {{'codigo': …}} com um de {sorted(permitidos)}"]
    codigo = motivo['codigo']
    if codigo not in permitidos:
        return [f'MOTIVO_INVALIDO: {rotulo} código {codigo!r} não aceito aqui; aceitos {sorted(permitidos)}. '
                'Falta de documento não tem código de descarte: use estimada ou a_apurar']
    erros = []
    for campo in MOTIVOS_EXCLUSAO[codigo]:
        if campo == 'competencias_ou_data_corte':
            if not (motivo.get('competencias') or _texto(motivo.get('data_corte'))):
                erros.append(f'MOTIVO_INCOMPLETO: {rotulo} {codigo} exige competencias (lista) ou data_corte')
        elif not _texto(motivo.get(campo)):
            erros.append(f'MOTIVO_INCOMPLETO: {rotulo} {codigo} exige o campo {campo!r}')
    if codigo in EXIGE_INELEGIBILIDADE and juridico_status is not None and juridico_status != 'inelegivel':
        erros.append(f'MOTIVO_SEM_INELEGIBILIDADE: {rotulo} {codigo} exige elegibilidade_juridica.status=inelegivel')
    return erros


# ---------------------------------------------------------------- catálogo e descoberta de consultas
def carregar_catalogo(caminho=None):
    arq = Path(caminho) if caminho else CATALOGO_PADRAO
    return json.loads(arq.read_text(encoding='utf-8-sig'))


def descobrir_consultas(raiz, cfg, catalogo):
    """Consultas presentes na pasta, pelas mesmas regras do renomeador (Renomear.ps1): raiz + subpastas de tributo,
    extensões válidas, nome começando pelo código do catálogo. Não trata qualquer Excel como consulta."""
    base = Path(raiz).resolve() / cfg.get('pasta', DESCOBERTA_PADRAO['pasta'])
    subpastas = [s.upper() for s in cfg.get('subpastas', catalogo['subpastas'])]
    extensoes = tuple(e.lower() for e in cfg.get('extensoes', catalogo['extensoes']))
    pastas = [base] + [p for p in sorted(base.iterdir()) if p.is_dir() and p.name.upper() in subpastas]
    codigos, ignorados = {}, []
    for pasta in pastas:
        for arq in sorted(pasta.iterdir()):
            if not arq.is_file() or arq.name.startswith('~$') or arq.suffix.lower() not in extensoes:
                continue
            m = re.match(r'^((?:\d{3})(?:\s*(?:,|\be\b|\+|&)\s*\d{3})*)(?=\s*-)', arq.name)  # '004, 005 - …', '007 e 008 - …'
            achou = [c for c in re.findall(r'\d{3}', m.group(1)) if c in catalogo['consultas']] if m else []
            if not achou:
                ignorados.append(str(arq.relative_to(base)))
                continue
            for c in achou:
                codigos.setdefault(c, []).append(str(arq.relative_to(base)))
    return codigos, ignorados


# ---------------------------------------------------------------- extratores
def _resolver_arquivo(raiz, padrao, sha256=None):
    raiz = Path(raiz).resolve()
    from contrato import origens_consulta
    achados = origens_consulta(raiz, padrao, sha256=sha256)
    if not achados:
        raise FileNotFoundError(f'extrator: nenhum arquivo para {padrao}')
    if len(achados) > 1:
        raise ValueError(f'extrator: {padrao} casa {len(achados)} arquivos; use um padrão único')
    return achados[0]


def extrair_tabela(raiz, codigo, cfg):
    """Frentes de uma tabela-síntese de uma consulta (somente leitura)."""
    from openpyxl import load_workbook
    arquivo = _resolver_arquivo(raiz, cfg['arquivo'], cfg.get('sha256'))
    cols = cfg['colunas']
    wb = load_workbook(arquivo, read_only=True, data_only=True)
    try:
        if cfg['aba'] not in wb.sheetnames:
            raise ValueError(f"{codigo}: aba {cfg['aba']} ausente em {arquivo.name}")
        linhas = list(wb[cfg['aba']].iter_rows(values_only=True))
    finally:
        wb.close()
    cab = None
    for n, linha in enumerate(linhas):
        nomes = [_texto(c) for c in linha]
        if all(v in nomes for v in cols.values()):
            cab = (n, {k: nomes.index(v) for k, v in cols.items()})
            break
    if cab is None:
        raise ValueError(f'{codigo}: cabeçalho {list(cols.values())} não encontrado na aba {cfg["aba"]}')
    n0, idx = cab
    fim = _texto(cfg.get('fim')).upper()
    frentes, total = [], None
    for n in range(n0 + 1, len(linhas)):
        linha = linhas[n]
        ident = _texto(linha[idx['id']] if idx['id'] < len(linha) else None)
        rotulo = ' '.join(_texto(c) for c in linha[:idx['titulo'] + 1]).upper()
        valor = _numero(linha[idx['valor']] if idx['valor'] < len(linha) else None)
        if fim and (rotulo.strip().startswith(fim) or fim in rotulo.split()[:3]):
            total = valor
            break
        if not ident:
            if frentes and not any(_texto(c) for c in linha):
                break
            continue
        titulo = _texto(linha[idx['titulo']])
        if not titulo:
            continue
        frentes.append({'chave': f'{codigo}:{ident}', 'consulta': codigo, 'titulo': titulo, 'valor': valor,
                        'risco_indicado': _texto(linha[idx['risco']]) if 'risco' in idx and idx['risco'] < len(linha) else '',
                        'origem': {'tipo': 'tabela', 'arquivo': arquivo.name, 'aba': cfg['aba'], 'linha': n + 1}})
    if not frentes:
        raise ValueError(f'{codigo}: extrator não encontrou nenhuma frente em {cfg["aba"]}')
    return frentes, total


def frentes_dos_achados(achados, codigo):
    saida = []
    for a in achados:
        if a['consulta'] != codigo:
            continue
        ap = a.get('apresentacao') or {}
        if a['status'] == 'cancelado' and (a.get('revisao_painel') or {}).get('cancelado'):
            destino = 'excluida_canal'
        elif a['tipo'] == 'Risco':
            destino = 'risco'
        elif a['status'] == 'aprovado':
            destino = 'confirmada'
        elif a['status'] == 'pendente' and ap.get('classe') in ('estimada', 'a_apurar'):
            destino = ap['classe']
        else:
            destino = None  # cancelado ou pendente sem classe: exige decisão explícita na especificação
        saida.append({'chave': f"{codigo}:{a['id']}", 'consulta': codigo, 'titulo': a['id'], 'valor': a.get('valor'),
                      'risco_indicado': '', 'achado_id': a['id'], 'destino_auto': destino,
                      'origem': {'tipo': 'achado', 'achado': a['id']}})
    return saida


# ---------------------------------------------------------------- avaliação
def avaliar_cobertura(spec, raiz, achados, catalogo=None, estrito=True):
    """Devolve o registro de auditoria da cobertura.

    estrito=True: violação de contrato levanta ValueError (testes, validação da especificação).
    estrito=False (diagnosticar.py): a violação vira pendência CONTRATO_INVALIDO/EXTRATOR_FALHOU e as demais consultas seguem,
    com a versão saindo preliminar. Uma consulta com problema nunca derruba a análise das independentes."""
    limite = limite_materialidade(spec)
    inv = {k: dict(v) for k, v in (spec.get('consultas_inventario') or {}).items()}
    for codigo in spec.get('consultas', {}):  # consultas lidas pelos recortes entram sozinhas
        inv.setdefault(codigo, {'estado': 'lida', 'auto': True})
    erros, pendencias, avisos = [], [], []
    declaradas = {}
    for f in spec.get('frentes', []):
        chave = _texto(f.get('chave'))
        if not chave:
            erros.append('FRENTE_SEM_CHAVE: toda frente declarada precisa de chave')
            continue
        if chave in declaradas:
            erros.append(f'FRENTE_REPETIDA: {chave}')
        declaradas[chave] = f
    por_id = {a['id']: a for a in achados}
    extraidas, consultas, totais_declarados = {}, [], {}


    for codigo, cfg in sorted(inv.items()):
        estado = cfg.get('estado')
        reg = {'codigo': codigo, 'estado': estado, 'frentes': 0, 'motivo': cfg.get('motivo'), 'detalhe': _texto(cfg.get('detalhe'))}
        if estado not in ESTADOS_CONSULTA or (estado == 'lida' and not cfg.get('auto')):
            erros.append(f'CONSULTA_ESTADO_INVALIDO: {codigo} estado={estado!r}')
            consultas.append(reg)
            continue
        extrator = cfg.get('extrator') or {'tipo': 'achados'}
        encontradas = []
        if estado in ('analisada', 'analisada_sem_apontamentos', 'parcial', 'apoio', 'lida'):
            if extrator.get('tipo') == 'tabela':
                try:
                    encontradas, total = extrair_tabela(raiz, codigo, extrator)
                    if total is not None:
                        totais_declarados[codigo] = total
                except (FileNotFoundError, ValueError, OSError) as erro:
                    if estrito:
                        raise
                    erros.append(f'EXTRATOR_FALHOU: {codigo} {type(erro).__name__}: {erro}')
            elif extrator.get('tipo') == 'achados':
                encontradas = frentes_dos_achados(achados, codigo)
            else:
                erros.append(f"EXTRATOR_DESCONHECIDO: {codigo} tipo={extrator.get('tipo')!r}")
        com_indicio = [e for e in encontradas if (e.get('valor') or 0) > 0]
        if estado == 'analisada' and not encontradas:
            erros.append(f'ANALISADA_SEM_FRENTE: {codigo} foi declarada analisada mas não tem frente nem achado; '
                         'use estado analisada_sem_apontamentos com a verificação que deu zero')
        elif estado == 'lida' and not encontradas:
            pendencias.append({'tipo': 'CONSULTA_NAO_CLASSIFICADA', 'chave': codigo,
                               'mensagem': f'{codigo} foi lida pelos recortes e não gerou achado: o analista precisa declará-la '
                                           '(analisada, analisada_sem_apontamentos, apoio, parcial…); arquivo existente não é consulta analisada'})
        elif estado == 'apoio':
            if cfg.get('papel') not in PAPEIS_APOIO:
                erros.append(f'APOIO_SEM_PAPEL: {codigo} exige papel em {PAPEIS_APOIO}')
            if com_indicio:
                erros.append(f"APOIO_COM_INDICIO: {codigo} declarada como apoio, mas a consulta mostra {', '.join(e['chave'] for e in com_indicio)}")
        elif estado == 'analisada_sem_apontamentos':
            v = cfg.get('verificacao') or {}
            faltam = [c for c in ('criterio', 'resultado', 'referencia') if not _texto(v.get(c))]
            if faltam:
                erros.append(f'SEM_APONTAMENTOS_SEM_VERIFICACAO: {codigo} exige verificacao {{criterio, resultado, referencia}}; faltam {faltam}')
            if com_indicio:
                erros.append(f"SEM_APONTAMENTOS_COM_INDICIO: {codigo} declarada sem oportunidades, mas a consulta mostra "
                             f"{', '.join(e['chave'] for e in com_indicio)}")
        elif estado == 'parcial':
            p = cfg.get('pendente') or {}
            if not _texto(p.get('descricao')):
                erros.append(f'PARCIAL_SEM_DESCRICAO: {codigo} parcialmente analisada exige pendente.descricao (a parte que falta)')
            pendencias.append({'tipo': 'CONSULTA_PARCIAL', 'chave': codigo,
                               'mensagem': f"{codigo} parcialmente analisada: {_texto(p.get('descricao')) or 'sem descrição'}"})
        elif estado == 'nao_executada':
            m = cfg.get('motivo_execucao') or {}
            if m.get('codigo') not in MOTIVOS_NAO_EXECUTADA:
                erros.append(f'NAO_EXECUTADA_SEM_MOTIVO: {codigo} exige motivo_execucao.codigo em {MOTIVOS_NAO_EXECUTADA}')
            pendencias.append({'tipo': 'CONSULTA_NAO_EXECUTADA', 'chave': codigo,
                               'mensagem': f"{codigo} não executada ({m.get('codigo') or 'sem motivo'})"})
        elif estado == 'inaplicavel':
            erros += validar_motivo(f'consulta {codigo}', cfg.get('motivo'), MOTIVOS_INAPLICAVEL)
        for e in encontradas:
            if e['chave'] in extraidas:
                erros.append(f"FRENTE_DUPLICADA_NO_EXTRATOR: {e['chave']}")
            extraidas[e['chave']] = e
        reg['frentes'] = len(encontradas)
        consultas.append(reg)

    # descoberta: consulta presente na pasta e fora do inventário
    descoberta = {'ativa': False}
    cfg_desc = spec['descoberta_consultas'] if 'descoberta_consultas' in spec else DESCOBERTA_PADRAO
    pasta_ok = bool(cfg_desc) and (Path(raiz).resolve() / cfg_desc.get('pasta', '.')).is_dir()
    if not pasta_ok:
        pendencias.append({'tipo': 'UNIVERSO_NAO_VERIFICADO', 'chave': None,
                           'mensagem': 'a pasta de consultas não foi descoberta: não há como provar que todas as consultas foram declaradas'})
    else:
        catalogo = catalogo or carregar_catalogo(cfg_desc.get('catalogo'))
        codigos, ignorados = descobrir_consultas(raiz, cfg_desc, catalogo)
        descoberta = {'ativa': True, 'catalogo': catalogo.get('fonte'), 'codigos_encontrados': sorted(codigos),
                      'arquivos_fora_do_catalogo': ignorados}
        base_desc = Path(raiz).resolve() / cfg_desc.get('pasta', '.')
        regs = {c['codigo']: c for c in consultas}
        for codigo, arqs in sorted(codigos.items()):
            leitura = ler_consulta(base_desc / arqs[0])
            nome = catalogo['consultas'][codigo]['nome']
            if codigo in inv:
                regs[codigo]['leitura'] = leitura
                if leitura['situacao'] == 'ilegivel' and inv[codigo].get('estado') in ('analisada', 'analisada_sem_apontamentos', 'parcial', 'apoio', 'lida'):
                    pendencias.append({'tipo': 'CONSULTA_ILEGIVEL', 'chave': codigo,
                                       'mensagem': f"{codigo} ({nome}) não abre ({leitura['motivo']}): a declaração do analista não se sustenta até corrigir o arquivo"})
                continue
            # Arquivo identificado e lido NUNCA vira consulta analisada: nem por abrir, nem por ter dados, nem por estar sem dados.
            if leitura['situacao'] == 'ilegivel':
                consultas.append({'codigo': codigo, 'estado': 'nao_classificada', 'origem': 'automatico', 'frentes': 0, 'leitura': leitura})
                pendencias.append({'tipo': 'CONSULTA_ILEGIVEL', 'chave': codigo,
                                   'mensagem': f"{codigo} ({nome}) não abre ({leitura['motivo']}): corrigir ou gerar de novo antes de analisar"})
            else:
                lido = {'lido_com_dados': 'foi lida (com dados)', 'lido_sem_dados': 'foi lida (sem linhas de dados)'}.get(leitura['situacao'], 'não tem leitor para o formato')
                consultas.append({'codigo': codigo, 'estado': 'nao_classificada', 'origem': 'automatico', 'frentes': 0, 'leitura': leitura})
                pendencias.append({'tipo': 'CONSULTA_NAO_CLASSIFICADA', 'chave': codigo,
                                   'mensagem': f"{codigo} ({nome}) {lido} e não foi analisada pelo analista ({arqs[0]}): declare analisada, "
                                               'analisada_sem_apontamentos (com verificação), apoio, parcial, nao_executada ou inaplicavel'})
        for esperada in spec.get('consultas_esperadas') or []:
            if esperada not in codigos and (inv.get(esperada) or {}).get('estado') not in ('nao_executada', 'inaplicavel'):
                pendencias.append({'tipo': 'CONSULTA_ESPERADA_AUSENTE', 'chave': esperada,
                                   'mensagem': f"{esperada} é esperada para este perfil e não está na pasta: declare nao_executada (com motivo) ou inaplicavel"})

    if not consultas:  # nada declarado, nada lido e nada classificado automaticamente
        pendencias.insert(0, {'tipo': 'SEM_INVENTARIO', 'chave': None,
                              'mensagem': 'a especificação não declara consultas_inventario nem consultas e a pasta não trouxe consulta classificável: cobertura não verificável'})

    # frentes declaradas à mão (sem extrator)
    for chave, f in declaradas.items():
        if chave not in extraidas:
            if not _texto(f.get('consulta')) or not _texto(f.get('titulo')):
                erros.append(f'FRENTE_DECLARADA_SEM_ORIGEM: {chave} não vem de nenhum extrator e não traz consulta/titulo')
                continue
            extraidas[chave] = {'chave': chave, 'consulta': f['consulta'], 'titulo': f['titulo'], 'valor': _numero(f.get('valor_preliminar')),
                                'risco_indicado': '', 'origem': {'tipo': 'manual'}}

    # destino por frente
    auditoria = []
    for chave, e in sorted(extraidas.items()):
        f = declaradas.get(chave, {})
        destino = f.get('destino') or e.get('destino_auto')
        achado_id = f.get('achado_id') or e.get('achado_id')
        valor = e.get('valor') if f.get('valor_preliminar') is None else _numero(f.get('valor_preliminar'))
        juri = f.get('elegibilidade_juridica') or {}
        juri_status = juri.get('status', 'indefinida')
        if juri_status not in ELEGIBILIDADE:
            erros.append(f'ELEGIBILIDADE_INVALIDA: {chave} status={juri_status!r}')
        rec = {'chave': chave, 'consulta': e['consulta'], 'titulo': e['titulo'], 'origem': e['origem'],
               'indicio': {'existe': True, 'fonte': e['origem']['tipo'], 'risco_indicado_na_consulta': e.get('risco_indicado') or None},
               'valor_preliminar': valor,
               'elegibilidade_juridica': {'status': juri_status, 'fundamento': _texto(juri.get('fundamento'))},
               'grau_risco': f.get('risco') or e.get('risco_indicado') or None,
               'pendencias_documentais': list(f.get('pendencias_documentais') or []),
               'validacao_tecnica': {'status': 'nao_validada', 'achado': achado_id},
               'decisao_comercial': {'status': (f.get('decisao_comercial') or 'nao_decidida')},
               'destino': destino, 'motivo': f.get('motivo'), 'detalhe': _texto(f.get('detalhe')) or None,
               'sobreposicao': list(f.get('sobreposicao') or []), 'materialidade': None}
        auditoria.append(rec)
        if destino is None:
            pendencias.append({'tipo': 'FRENTE_SEM_DESTINO', 'chave': chave,
                               'mensagem': f"{chave} ({e['titulo'][:60]}; valor preliminar {valor}) sem destino explícito"})
            continue
        if destino not in DESTINOS:
            erros.append(f'DESTINO_INVALIDO: {chave} destino={destino!r}')
            continue
        if destino == 'excluida_canal':
            origem = por_id.get(achado_id) or {}
            revisao = origem.get('revisao_painel') or {}
            if origem.get('status') != 'cancelado' or not revisao.get('cancelado'):
                erros.append(f'EXCLUSAO_EDITORIAL_SEM_DECISAO: {chave}')
            else:
                rec['decisao_comercial'] = {'status': 'nao_incluir_neste_canal', 'motivo': revisao.get('motivo')}
                rec['validacao_tecnica']['status'] = 'analise_preservada_no_painel'
        if destino in DESTINOS_COM_ACHADO:
            a = por_id.get(achado_id)
            if not a:
                erros.append(f'ACHADO_INEXISTENTE: {chave} destino {destino} aponta para achado {achado_id!r} que não foi registrado')
                continue
            ap = a.get('apresentacao') or {}
            revisao = a.get('revisao_painel') or {}
            if a['status'] == 'cancelado' and revisao.get('cancelado'):
                # 2.2.6 (D8, 444): o painel tirou o achado do canal (decisão do Diego ou padrão do cartão para hipótese
                # juridicamente impedida). O destino técnico da frente continua válido; a decisão é comercial, como em
                # 'excluida_canal'. Antes acusava DESTINO_INCONSISTENTE e o gerar_entrega abortava.
                rec['decisao_comercial'] = {'status': 'nao_incluir_neste_canal', 'motivo': revisao.get('motivo')}
                rec['validacao_tecnica']['status'] = 'analise_preservada_no_painel'
                continue
            ok = {'confirmada': a['status'] == 'aprovado' and a['tipo'] == 'Oportunidade',
                  'estimada': ap.get('classe') == 'estimada' and a['status'] == 'pendente',
                  'a_apurar': ap.get('classe') == 'a_apurar' and a['status'] == 'pendente',
                  'risco': a['tipo'] == 'Risco'}[destino]
            if not ok:
                erros.append(f"DESTINO_INCONSISTENTE: {chave} declara {destino}, mas o achado {achado_id} está {a['tipo']}/{a['status']}/"
                             f"{ap.get('classe')}")
            if destino == 'confirmada' and ok:
                rec['validacao_tecnica']['status'] = 'validada'
            rec['validacao_tecnica']['status_achado'] = a['status']
        elif destino == 'descartada':
            erros += validar_motivo(chave, f.get('motivo'), tuple(MOTIVOS_EXCLUSAO), juri_status)
        elif destino == 'imaterial':
            if valor is None:
                erros.append(f'IMATERIAL_SEM_VALOR: {chave} precisa de valor_preliminar para aplicar o limite')
            elif valor > limite:
                erros.append(f'IMATERIAL_ACIMA_DO_LIMITE: {chave} valor {valor:.2f} > limite {limite:.2f}')
            rec['materialidade'] = {'limite': limite, 'valor': valor, 'criterio': 'valor <= limite configurado; segue no registro de auditoria'}
        elif destino == 'inaplicavel':
            erros += validar_motivo(chave, f.get('motivo'), MOTIVOS_INAPLICAVEL, juri_status)

    # sobreposição: referências válidas, sem subtotal conjunto
    chaves = {r['chave'] for r in auditoria}
    grupos = []
    for r in auditoria:
        for outra in r['sobreposicao']:
            if outra not in chaves:
                erros.append(f"SOBREPOSICAO_INEXISTENTE: {r['chave']} cita {outra}")
    vistos = set()
    for r in auditoria:
        if r['sobreposicao'] and r['chave'] not in vistos:
            grupo = {r['chave'], *r['sobreposicao']}
            for outra in list(grupo):
                grupo |= set(next((x['sobreposicao'] for x in auditoria if x['chave'] == outra), []))
            vistos |= grupo
            grupos.append({'frentes': sorted(grupo), 'subtotal_conjunto': None,
                           'regra': 'possível mesmo crédito: não somar até conciliar'})

    # conciliação com o total declarado pela própria consulta (aviso, não bloqueio)
    for codigo, total in totais_declarados.items():
        soma = round(sum((r['valor_preliminar'] or 0) for r in auditoria if r['consulta'] == codigo), 2)
        if total is not None and abs(soma - total) > 0.01:
            avisos.append(f'TOTAL_DA_CONSULTA_NAO_FECHA: {codigo} soma das frentes {soma:.2f} != total da consulta {total:.2f}')

    if erros and estrito:
        raise ValueError('Cobertura: ' + str(len(erros)) + ' violação(ões) de contrato:\n - ' + '\n - '.join(erros))
    for e in erros:  # não estrito: a violação vira pendência e o diagnóstico segue preliminar
        tipo, _, resto = e.partition(': ')
        pendencias.append({'tipo': 'EXTRATOR_FALHOU' if tipo == 'EXTRATOR_FALHOU' else 'CONTRATO_INVALIDO', 'chave': resto.split(' ')[0] or None,
                           'mensagem': e})
    por_destino = {}
    for r in auditoria:
        por_destino.setdefault(r['destino'] or 'SEM_DESTINO', []).append(r['chave'])
    status = ESTADO_COMPLETA if not pendencias else ESTADO_INCOMPLETA
    for c in consultas:
        c['categoria'] = _categoria(c, pendencias)
    corpo = {'versao': 2, 'cobertura': status, 'limite_materialidade': limite, 'descoberta': descoberta, 'consultas': consultas,
             'frentes': auditoria, 'por_destino': {k: sorted(v) for k, v in sorted(por_destino.items())}, 'pendencias': pendencias,
             'avisos': avisos, 'grupos_sobreposicao': grupos, 'totais_declarados_pelas_consultas': totais_declarados}
    cats = {}
    for c in consultas:
        cats[c['categoria']] = cats.get(c['categoria'], 0) + 1
    corpo['categorias_de_consulta'] = dict(sorted(cats.items()))
    corpo['cobertura_de_arquivos'], corpo['cobertura_do_checklist'] = _dimensoes(consultas, pendencias, descoberta)
    corpo['sha256'] = hashlib.sha256(json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    corpo['resumo'] = resumo_texto(corpo)
    return corpo


def _categoria(c, pendencias):
    """Estado da consulta em UMA palavra, separando leitura (fato do arquivo) de análise (decisão do analista).

    ilegivel | nao_executada | parcial | analisada | analisada_sem_apontamentos | apoio | inaplicavel | lida_nao_analisada.
    'lida_nao_analisada' cobre o arquivo identificado e lido (com ou sem dados) que ninguém classificou.
    """
    estado = c.get('estado')
    if (c.get('leitura') or {}).get('situacao') == 'ilegivel':
        return 'ilegivel'
    if estado in ('nao_executada', 'parcial', 'apoio', 'inaplicavel', 'analisada_sem_apontamentos'):
        return estado
    if estado in ('analisada', 'lida'):
        meus = [p for p in pendencias if p.get('chave') == c['codigo'] or str(p.get('chave') or '').startswith(c['codigo'] + ':')]
        return 'lida_nao_analisada' if estado == 'lida' and not c.get('frentes') and meus else 'analisada'
    return 'lida_nao_analisada'


TIPOS_DE_ARQUIVO = ('CONSULTA_ILEGIVEL', 'UNIVERSO_NAO_VERIFICADO')


def _dimensoes(consultas, pendencias, descoberta):
    """Duas coberturas distintas (e a validação técnica fica por frente): arquivos x checklist."""
    arq_pend = [p for p in pendencias if p['tipo'] in TIPOS_DE_ARQUIVO]
    chk_pend = [p for p in pendencias if p['tipo'] not in TIPOS_DE_ARQUIVO]
    lidas = [c for c in consultas if (c.get('leitura') or {}).get('situacao') in ('lido_com_dados', 'lido_sem_dados')]
    arquivos = {'identificadas': len(descoberta.get('codigos_encontrados') or []), 'lidas': len(lidas),
                'ilegiveis': sorted(p['chave'] for p in arq_pend if p['tipo'] == 'CONSULTA_ILEGIVEL'),
                'sem_leitor': sorted(c['codigo'] for c in consultas if (c.get('leitura') or {}).get('situacao') == 'nao_lida_formato'),
                'completa': not arq_pend and not any((c.get('leitura') or {}).get('situacao') == 'nao_lida_formato' for c in consultas)}
    classificadas = [c for c in consultas if c.get('estado') not in ('nao_classificada',)]
    checklist = {'consultas_classificadas': len(classificadas),
                 'pendencias': sorted({f"{p['tipo']}:{p['chave']}" for p in chk_pend}), 'completa': not chk_pend}
    return arquivos, checklist


def resumo_texto(cob):
    cats = ', '.join(f'{k} {v}' for k, v in (cob.get('categorias_de_consulta') or {}).items())
    linha_cat = f'Consultas por categoria: {cats}.' if cats else ''
    if cob['cobertura'] == ESTADO_COMPLETA:
        return (f"Cobertura COMPLETA: {len(cob['frentes'])} frente(s) em {len(cob['consultas'])} consulta(s), todas com destino "
                f"({', '.join(f'{k}: {len(v)}' for k, v in cob['por_destino'].items())}). "
                f'Cobertura não é validação técnica nem decisão comercial. {linha_cat}'.strip())
    tipos = {}
    for p in cob['pendencias']:
        tipos[p['tipo']] = tipos.get(p['tipo'], 0) + 1
    linhas = [f"Cobertura INCOMPLETA — diagnóstico PRELIMINAR, NÃO VALIDADO: {', '.join(f'{k} {v}' for k, v in sorted(tipos.items()))}."]
    if linha_cat:
        linhas.append(linha_cat)
    linhas += [' - ' + p['mensagem'] for p in cob['pendencias'][:8]]
    if len(cob['pendencias']) > 8:
        linhas.append(f" - … mais {len(cob['pendencias']) - 8} em achados.json (validacao_cobertura.pendencias)")
    return '\n'.join(linhas)


def estado_cobertura(registro):
    """cobertura_completa só com cobertura completa gravada no registro; registro sem o gate nunca vale como completo."""
    cob = (registro or {}).get('validacao_cobertura')
    if not cob:
        return ESTADO_NAO_VERIFICADA
    if not (cob.get('checklist_execucao') or {}).get('completo'):
        return ESTADO_INCOMPLETA
    return ESTADO_COMPLETA if cob.get('cobertura') == ESTADO_COMPLETA else ESTADO_INCOMPLETA


def faixa_cobertura(registro):
    """Texto da faixa/aviso para Sumário, Termo e e-mail; None quando a cobertura está completa."""
    estado = estado_cobertura(registro)
    if estado == ESTADO_COMPLETA:
        return None
    n = len(((registro or {}).get('validacao_cobertura') or {}).get('pendencias') or [])
    motivo = ('cobertura de consultas e frentes incompleta' + (f' ({n} pendência(s))' if n else '')
              if estado == ESTADO_INCOMPLETA else 'cobertura de consultas e frentes não verificada (versão anterior ao controle)')
    return (f'PRELIMINAR — NÃO VALIDADO · {motivo}. Valores são estimativas do diagnóstico e não constituem '
            'crédito confirmado ou disponível.')


rotulo_validacao = estado_cobertura  # nome anterior mantido para não quebrar chamadas internas


if __name__ == '__main__':  # uso: python frentes.py <especificacao.json> <raiz_cliente> <achados.json>
    import sys
    spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    achados = json.loads(Path(sys.argv[3]).read_text(encoding='utf-8-sig'))['achados']
    resultado = avaliar_cobertura(spec, Path(sys.argv[2]), achados)
    print(resultado['resumo'])
    print(json.dumps({k: resultado[k] for k in ('cobertura', 'por_destino')}, ensure_ascii=False, indent=2))
