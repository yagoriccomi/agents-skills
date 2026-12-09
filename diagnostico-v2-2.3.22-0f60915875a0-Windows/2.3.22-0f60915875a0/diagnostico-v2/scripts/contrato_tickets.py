"""Contratos entre tickets (2.2.1): quem produziu cada dado, para quem devolver o que o validador do motor acusa, a
assinatura de uma pendência, a correção mecânica de formato e a guarda que impede mudar conclusão tributária.

A regra é sempre a do motor: os itens vêm de `validar_especificacao.validar` (`itens`: nível, tipo, chave, mensagem,
com a chave dada pelos gates `familias`, `carteira` e `frentes`) e a correção mecânica só vale se o próprio contrato do
motor (`frentes.validar_motivo`, `familias.ESTADOS_FAMILIA`) aceitar o resultado. Nada aqui decide mérito tributário.

Por que existe: na 451 (CRED_ICMS) e na 444 (CRED_IPI) o 90 reprovou por estado de família gravado fora do contrato. Na
444 o plano (06) gravou `motivo` como texto, o aceite do 06 não rodava o contrato, a devolução pegou a cauda do texto
do validador (só avisos) e foi às frentes 10, 12, 13 e 16, cinco vezes, sem progresso.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import unicodedata
from pathlib import Path

# Campos do julgamento que são dado de contrato (o motor lê). Quem grava o campo é o produtor dele.
CAMPOS = ('familias', 'carteira', 'consultas_inventario', 'consultas', 'consultas_nao_analisadas', 'indicios_descartados',
          'indicios_pendentes', 'resultados_checklist', 'processos_judiciais', 'parametros_uf', 'painel')
# Pendência de dado que falta (ninguém gravou): vai a quem investiga o item, não a um produtor.
FALTA = re.compile(r'_SEM_ESTADO$|_SEM_DESTINO$|^CONSULTA_NAO_CLASSIFICADA$|^ANALISADA_SEM_FRENTE$|^FAMILIA_NAO_INVESTIGADA$')
# Pendência só de forma: a correção não pode mudar estado, natureza, classe nem valor do item.
FORMA = re.compile(r'MOTIVO_(AUSENTE|INVALIDO|INCOMPLETO)|_CONTRATO_INVALIDO$|_ESTADO_INVALIDO$')
# Campos que carregam a conclusão tributária de um item (a guarda compara antes e depois).
CONCLUSAO = ('estado', 'natureza', 'classe', 'tipo', 'valor', 'valor_estimado', 'grau', 'status', 'familia', 'tese',
             'elegibilidade_juridica')


def _ler(p, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def _sem_acento(s: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s)) if not unicodedata.combining(c))


# ------------------------------------------------------------------------------------------------ itens da validação

def itens_validacao(r: dict) -> list:
    """Erros e pendências da validação, estruturados. Arquivo antigo (sem `itens`): o texto vira item sem chave."""
    if isinstance(r.get('itens'), list):
        return [i for i in r['itens'] if i.get('nivel') in ('erro', 'pendencia')]
    out = []
    for nivel, lista in (('erro', r.get('erros')), ('pendencia', r.get('pendencias'))):
        for m in lista or []:
            x = re.match(r'\[?([A-Z][A-Z0-9_]{2,})\]?\s*[: ]', str(m))
            out.append({'nivel': nivel, 'tipo': x[1] if x else '', 'chave': None, 'mensagem': str(m)})
    return out


def assinatura(itens: list) -> str:
    """Mesmo conjunto de (tipo, chave) = mesma pendência. Sem chave (linha de texto do fechamento), o texto sem os números:
    "ABERTO 9 · ..." e "ABERTO 3 · ..." da mesma regra são a mesma pendência (na 444 a contagem mudava a cada volta e a
    repetição não era reconhecida). O tamanho da pendência é medido à parte (`tamanho`)."""
    def chave(i):
        if i.get('chave'):
            return str(i['chave'])
        return re.sub(r'\d+(?:[.,]\d+)*', '#', _sem_acento(i.get('mensagem', '')))[:160]
    base = sorted({f"{i.get('tipo')}|{chave(i)}" for i in itens})
    return hashlib.sha1('\n'.join(base).encode('utf-8')).hexdigest()[:12]


def tamanho(itens: list) -> int:
    """Quanto falta: cada item conta 1; linha "ABERTO n ·" conta n pontos; "n pontos"/"n aba(s)" conta n. Serve para
    medir progresso entre voltas da mesma pendência."""
    total = 0
    for i in itens:
        m = re.search(r'ABERTO (\d+) ·|(\d+) pontos? com|(\d+) aba\(s\)', i.get('mensagem', ''))
        total += int(next(g for g in m.groups() if g)) if m else 1
    return total


# --------------------------------------------------------------------------------------------- quem produziu o quê

def proveniencia(tr) -> dict:
    """{chave: {'produtor': NN, 'campo': campo}} lido das saídas (abaixo de 90): quem gravou o dado. Família decidida no
    plano tem o 06 como produtor, mesmo que uma frente a tenha no escopo."""
    import tickets as T
    prov = {}
    if not tr.saidas.is_dir():
        return prov
    for s in sorted((p for p in tr.saidas.iterdir() if p.is_dir() and p.name.isdigit() and int(p.name) < 90),
                    key=lambda p: int(p.name)):
        import contrato_saida as CS
        j = CS.julgamento_alheio(s)        # 2.3.10: formato inválido não derruba o roteamento
        for campo in CAMPOS:
            v = j.get(campo)
            if isinstance(v, dict):
                prov.setdefault(campo, {'produtor': s.name, 'campo': campo})
                for k in v:
                    prov.setdefault(k, {'produtor': s.name, 'campo': campo})
        for f in j.get('frentes') or []:
            if isinstance(f, dict) and f.get('chave'):
                prov.setdefault(f['chave'], {'produtor': s.name, 'campo': 'frentes'})
                prov.setdefault('FRENTE_' + f['chave'], {'produtor': s.name, 'campo': 'checklist'})
        pontos = (_ler(s / 'checklist.json', {}) or {}).get('pontos') or {}
        for ponto, c in pontos.items():
            prov.setdefault(ponto, {'produtor': s.name, 'campo': 'checklist'})
            for f in ((c or {}).get('fontes') or []) + ((c or {}).get('universo') or []):
                nome = Path(str((f or {}).get('arquivo', ''))).name
                if nome:                   # arquivo citado como fonte: quem o cita responde pela cobertura dele
                    prov.setdefault(nome, {'produtor': s.name, 'campo': 'checklist'})
        rec = (s / 'recortes.py').read_text(encoding='utf-8') if (s / 'recortes.py').is_file() else ''
        for i in T._ids_registrados(rec, j):
            prov.setdefault(i, {'produtor': s.name, 'campo': 'recortes'})
    return prov


def investigadores(tr) -> dict:
    """{item: NN} pelo escopo dos tickets: quem investiga o item (consulta, indício, família, tese, ponto)."""
    inv = {}
    for t in tr.tickets():
        if int(t.id) >= 90:
            continue
        for lista in (t.escopo or {}).values():
            for item in lista:
                inv.setdefault(item, t.id)
    # arquivo de consulta (nome começa pelo código) é de quem investiga a consulta
    for p in list(tr.d.glob('*.xls*')) + list(tr.d.glob('*/*.xls*')):
        m = re.match(r'^(\d{3})\b', p.name)
        if m and m[1] in inv:
            inv.setdefault(p.name, inv[m[1]])
    return inv


def _candidatas(item: dict) -> list:
    ch = item.get('chave')
    if not ch:
        return []
    partes = [str(ch)] + [p for p in re.split(r'[:/]', str(ch)) if p]
    return list(dict.fromkeys(partes))


def responsavel(item: dict, prov: dict, inv: dict) -> tuple:
    """(NN, papel) de quem corrige o item: 'produtor' (gravou o dado incompatível) ou 'investigador' (o dado falta e é
    do escopo dele). Sem chave estruturada, só um id citado no texto do próprio erro ou pendência (nunca avisos)."""
    falta = bool(FALTA.search(item.get('tipo') or ''))
    cands = _candidatas(item)
    if not cands:
        limpo = re.sub(r'(?:[A-Za-z]:)?[^\s:|]*[\\/][^\s|]*', ' ', item.get('mensagem', ''))   # 2.3.5: sem caminhos
        cands = [tok for tok in re.findall(r'[A-Za-z0-9_]{3,}', limpo) if (tok in prov or tok in inv) and tok not in CAMPOS]
    for c in cands:
        if falta and c in inv:
            return inv[c], 'investigador'
        if c in prov:
            return prov[c]['produtor'], 'produtor'
    for c in cands:
        if c in inv:
            return inv[c], 'investigador'
    return None, None


def rotear_itens(tr, itens: list) -> tuple:
    """({NN: [itens com 'papel', 'arquivo', 'campo']}, [sem responsável])."""
    prov, inv = proveniencia(tr), investigadores(tr)
    por, sem = {}, []
    for it in itens:
        nn, papel = responsavel(it, prov, inv)
        if not nn:                       # 2.3.0 (112): papel da própria saída (saidas/NN/papeis/AP_*) é do NN
            m = re.search(r'saidas[\\/](\d{2})[\\/]papeis', f"{it.get('chave') or ''} {it.get('mensagem') or ''}")
            if m and (tr.saida(m[1])).is_dir():
                nn, papel = m[1], 'produtor'
        if not nn:
            sem.append(it)
            continue
        c = next((x for x in _candidatas(it) if x in prov), None)
        campo = prov[c]['campo'] if c else ''
        arq = 'checklist.json' if campo == 'checklist' else ('recortes.py' if campo == 'recortes' else 'julgamento.json')
        por.setdefault(nn, []).append(dict(it, papel=papel, campo=campo, arquivo=f'saidas/{nn}/{arq}'))
    return por, sem


# ------------------------------------------------------------------------------------------ orientação ao responsável

def contrato_do_tipo(item: dict) -> str:
    """O contrato exigido, lido das constantes do motor (não é regra paralela)."""
    import frentes as F
    import familias as FA
    tipo = item.get('tipo') or ''
    if 'MOTIVO' in tipo:
        campos = '; '.join(f'{c}: {", ".join(v)}' for c, v in F.MOTIVOS_EXCLUSAO.items() if c in F.MOTIVOS_INAPLICAVEL)
        return (f"motivo estruturado `{{\"codigo\": <um de {list(F.MOTIVOS_INAPLICAVEL)}>, <campos do código>}}` "
                f"(frentes.validar_motivo). Campos por código — {campos}. ATIVIDADE_INCOMPATIVEL e REQUISITO_LEGAL_AUSENTE "
                "exigem também elegibilidade_juridica.status = inelegivel. Texto livre vai em `detalhe`.")
    if tipo == 'CHECKLIST_ABERTO':
        return ('conclusão do ponto em checklist.json (recibos_checklist.da_conclusao): estado em sem_achado, com_achado, '
                'pendente_documento ou inaplicavel; resultado; fontes contáveis com localizador = aba exata; inaplicável '
                'com fato e fundamento. O motor recusa como fonte (recibos_checklist.proibida): texto .md, contexto.md, '
                'papel 104/105 e monetização da Central (regravados depois do motor), o pacote do motor e arquivo fora da '
                'pasta do cliente — cite a fonte primária.')
    if tipo == 'COBERTURA_DE_LINHAS' and 'dinâmica' in (item.get('mensagem') or ''):
        return ('dinâmica sem Base de origem trilhada: a dinâmica se fecha pela aba Base de onde vem (trilhe a Base pelo '
                'achado ou pelo ponto); se a origem está fora da pasta ou é a própria aba, registre a trilha manual por '
                'linha em triagens_por_linha (o mapa "trilhas" não se aplica a dinâmica).')
    if tipo == 'COBERTURA_DE_LINHAS':
        return ('cada aba com linhas precisa de destino comprovado (trilhas_auto.destino_por_ponto): achado que use as '
                'linhas; ou ponto do checklist fechado cujas origens incluem a consulta do nome do arquivo; ou, para '
                'planilha SEM código de consulta no nome (ex.: DCTFWeb, Exceções por Item), o mapa explícito no '
                'checklist.json da sua saída: "trilhas": {"<nome do arquivo>" ou "<nome do arquivo>|<aba>": "<PONTO '
                'fechado que examinou essas linhas>"} (trilhas_auto.destinos_declarados). Citar como fonte não basta.')
    if tipo.startswith('FAMILIA_'):
        return (f"família no formato de familias.avaliar_investigacao: estado em {list(FA.ESTADOS_FAMILIA)}; investigada "
                "com achados; sem_achado com verificacao {criterio, resultado, referencia}; pendente_prova com pendente "
                "{documento, destrava, fontes_lidas, resultado_local, trabalho_local_esgotado}; inaplicavel com motivo "
                "estruturado.")
    return 'o contrato do gate do motor que acusou o item (scripts/validar_especificacao.py, etapa gates).'


def orientacao(nn: str, itens: list, recuperacao: bool = False) -> list:
    linhas = []
    for it in itens:
        alvo = f"{it.get('arquivo')}" + (f", campo {it['campo']}.{it.get('chave')}" if it.get('campo') and it.get('chave')
                                          else '')
        forma = bool(FORMA.search(it.get('tipo') or ''))
        linhas.append(
            f"[{it.get('tipo') or 'CONTRATO'}] causa: {it.get('mensagem')} | arquivo: {alvo} | papel deste ticket: "
            f"{it.get('papel')} | contrato do motor: {contrato_do_tipo(it)} | alteração: "
            + ('só o formato do campo; estado, natureza, classe e valor ficam como estão' if forma else
               'corrija o dado deste item na sua saída; mudança de conclusão precisa de fundamento no resumo'))
    if recuperacao:
        linhas.append('RECUPERAÇÃO: a mesma pendência voltou sem mudança na saída. Corrija exatamente o campo indicado, '
                      'rode o aceite e não altere outros itens: a guarda do supervisor desfaz mudança fora do alvo.')
    return linhas


# ----------------------------------------------------------------------------------------------- progresso e guarda

def impressao(tr, nn: str) -> str:
    """Hash do que o ticket entrega ao motor (julgamento, recortes, checklist): igual antes e depois = sem progresso."""
    s = tr.saida(nn)
    h = hashlib.sha256()
    for n in ('julgamento.json', 'recortes.py', 'checklist.json'):
        p = s / n
        h.update(n.encode() + (p.read_bytes() if p.is_file() else b'-'))
    return h.hexdigest()[:16]


def _conclusao(v):
    return {k: v.get(k) for k in CONCLUSAO if isinstance(v, dict) and k in v} if isinstance(v, dict) else v


def _conclusao_mudou(a, d) -> bool:
    """Campo de conclusão que já existia e mudou (ou sumiu). Campo que o contrato exige e faltava (ex.: elegibilidade
    jurídica da família inaplicável) pode ser acrescentado sem que a conclusão mude."""
    if not isinstance(a, dict) or not isinstance(d, dict):
        return a != d
    return any(k in a and d.get(k, object()) != a[k] for k in CONCLUSAO)


def guarda(antes: dict, depois: dict, itens: list) -> list:
    """Violação da correção de contrato: item fora do alvo mudou, ou item de pendência só de forma mudou a conclusão."""
    alvos = {c for it in itens for c in _candidatas(it)}
    forma = {c for it in itens if FORMA.search(it.get('tipo') or '') for c in _candidatas(it)}
    falhas = []
    for campo in CAMPOS:
        a, d = antes.get(campo) or {}, depois.get(campo) or {}
        if not isinstance(a, dict) or not isinstance(d, dict):
            continue
        for k in sorted(set(a) | set(d)):
            if a.get(k) == d.get(k):
                continue
            if k not in alvos:
                if k in a:            # item novo não é mudança de conclusão alheia; item existente alterado é
                    falhas.append(f'{campo}.{k} mudou, mas não era alvo da correção')
            elif k in forma and _conclusao_mudou(a.get(k), d.get(k)):
                falhas.append(f'{campo}.{k}: a pendência era só de forma e a conclusão mudou '
                              f'({_conclusao(a.get(k))} → {_conclusao(d.get(k))})')
    return falhas


def aplicar_guarda(antes: dict, depois: dict, itens: list) -> tuple:
    """Desfaz só o que a guarda acusa (item fora do alvo volta ao que era; item de pendência de forma recupera a
    conclusão anterior) e mantém a correção do alvo. Devolve (julgamento corrigido, lista do que foi desfeito)."""
    falhas = guarda(antes, depois, itens)
    if not falhas:
        return depois, []
    alvos = {c for it in itens for c in _candidatas(it)}
    forma = {c for it in itens if FORMA.search(it.get('tipo') or '') for c in _candidatas(it)}
    novo = copy.deepcopy(depois)
    for campo in CAMPOS:
        a, d = antes.get(campo) or {}, novo.get(campo)
        if not isinstance(a, dict) or not isinstance(d, dict):
            continue
        for k in list(set(a) | set(d)):
            if k in a and a.get(k) != d.get(k) and k not in alvos:
                d[k] = copy.deepcopy(a[k])
            elif k in forma and isinstance(a.get(k), dict) and isinstance(d.get(k), dict):
                for c in CONCLUSAO:
                    if c in a[k]:
                        d[k][c] = copy.deepcopy(a[k][c])
    return novo, falhas


def natureza_da_mudanca(antes: dict, depois: dict) -> str:
    """'formato' quando nenhuma conclusão de item mudou; 'conteudo' caso contrário (os dependentes são revalidados)."""
    for campo in CAMPOS:
        a, d = antes.get(campo) or {}, depois.get(campo) or {}
        if isinstance(a, dict) and isinstance(d, dict):
            for k in set(a) | set(d):
                if _conclusao_mudou(a.get(k), d.get(k)) or (k not in a) != (k not in d):
                    return 'conteudo'
    return 'formato'


# ------------------------------------------------------------------------------------------------ correção mecânica

def _estado_normalizado(v):
    import familias as FA
    n = re.sub(r'[\s-]+', '_', _sem_acento(str(v)).strip().lower())
    return n if n in FA.ESTADOS_FAMILIA else None


def reparo_mecanico(tr, nn: str, item: dict):
    """Corrige na saída do produtor uma incompatibilidade só de formato, quando o resultado passa no contrato do motor
    sem mudar a conclusão. Devolve a descrição do que mudou, ou None (não é mecânico: vai ao responsável)."""
    import frentes as F
    tipo, chave = item.get('tipo') or '', item.get('chave')
    if not chave or item.get('papel') != 'produtor':
        return None
    arq = tr.saida(nn) / 'julgamento.json'
    j = _ler(arq, None)
    fam = ((j or {}).get('familias') or {}).get(chave)
    if not isinstance(fam, dict):
        return None
    novo = copy.deepcopy(fam)
    if tipo == 'FAMILIA_ESTADO_INVALIDO':
        est = _estado_normalizado(fam.get('estado'))
        if not est or est == fam.get('estado'):
            return None
        novo['estado'] = est
    elif tipo in ('FAMILIA_MOTIVO_AUSENTE', 'FAMILIA_MOTIVO_INVALIDO') and fam.get('estado') == 'inaplicavel':
        m = fam.get('motivo')
        if isinstance(m, str):
            try:
                m = json.loads(m)
            except ValueError:
                return None           # texto livre: separar atividade e norma é interpretação, vai ao produtor
        if not isinstance(m, dict):
            return None
        m = {('codigo' if _sem_acento(k).lower() in ('codigo', 'code') else k): v for k, v in m.items()}
        if isinstance(m.get('codigo'), str):
            m['codigo'] = m['codigo'].strip().upper()
        novo['motivo'] = m
        jur = ((novo.get('elegibilidade_juridica') or {}).get('status')) or None
        if F.validar_motivo(f'família {chave}', m, F.MOTIVOS_INAPLICAVEL, jur):
            return None
    else:
        return None
    if novo == fam:
        return None
    j['familias'][chave] = novo
    arq.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding='utf-8')
    return f'familias.{chave}: {tipo} corrigido no formato ({_conclusao(fam)} mantido)'
