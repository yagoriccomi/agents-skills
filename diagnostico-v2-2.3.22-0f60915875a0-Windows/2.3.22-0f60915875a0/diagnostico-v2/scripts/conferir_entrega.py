"""Conferência final da entrega: diagnóstico × carteira × textos ao cliente × e-mail × revisão independente.

Uso:
  python -I conferir_entrega.py "<pasta da versão do diagnóstico>" [--email "<E-mail.html|.md>"] [--sumario "<Sumário oficial>"]
                                [--especificacao "<json>"] [--revisao "<revisao_independente.json>"] [--sem-revisao]

Só lê; não abre Excel. Reprova (código de saída 1) quando:
  1. a versão não tem carteira, ou a cobertura (consultas, frentes, famílias e carteira) está incompleta;
  2. um texto que vai ao cliente traz jargão interno (identificador de achado, nome de coluna com sublinhado, nome de
     arquivo de trabalho, termos do motor) ou classifica oportunidade por risco baixo/médio/alto;
  3. o e-mail omite uma oportunidade com valor, ou o total confirmado da carteira;
  4. a revisão independente não está registrada, ou deixou apontamento de gravidade alta sem tratamento;
  5. o Sumário oficial (`--sumario`) não é, byte a byte, o candidato da última montagem desta versão: foi editado à mão
     ou é de outra versão.
Avisa (sem reprovar) quando o e-mail traz ressalva que dava para testar ("não verifiquei", "não conferi", "não apurei").

Registro da revisão (`revisao_independente.json`, na pasta da versão; ver references/revisao-independente.md):
  {"rodada": 1, "revisor": "...", "data": "AAAA-MM-DD",
   "apontamentos": [{"id": "R1", "alvo": "<achado ou linha>", "gravidade": "alta|media|baixa", "descricao": "...",
                     "tratamento": "corrigido|mantido|pendente", "justificativa": "..."}]}
"""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from carteira import reais

JARGAO = ('recorte', 'recortes.py', 'achados.json', 'especificacao.json', 'ctx.', 'pipeline', 'script', 'parse', 'dataframe',
          'valor_coluna', 'aba_base', 'linha_origem', 'bloco_m=', 'papel_trabalho')
RISCO_COMO_CLASSE = re.compile(r'\b(risco|grau)\s*(de risco)?\s*[:\-–]?\s*(baixo|m[eé]dio|alto)\b', re.I)
ARQUIVO_DE_TRABALHO = re.compile(r'\b[\w\-]+\.(csv|json|py|ps1|md)\b', re.I)
RESSALVA_TESTAVEL = re.compile(r'n[aã]o\s+(verifiquei|conferi|apurei|separei|chequei|confirmei)', re.I)
SUBLINHADO = re.compile(r'\b[A-Za-zÀ-ÿ0-9]+_[A-Za-zÀ-ÿ0-9_]+\b')
# termos de bastidor (equipe, ferramenta, arquivo de trabalho): mesma lista do aceite do 98 e do encerramento
TEXTO_INTERNO = re.compile(
    r'\b(?:d[oa]|ao|pelo|para o|com o) Diego\b|\bDiego (?:decide|aprova|escolhe)|triagem do motor|motor (?:oficial|do '
    r'diagn[óo]stico)|\bticket \d{2}\b|subagente|julgamento\.json|carteira\.json|recortes\.py|\bAP_t\d|\bRV-\d|'
    r'\bClaude\b|\bskill\b|\.scratch|_An[áa]lise das consultas|\bfrente \d{2}\b', re.I)


def linguagem_cliente(texto, ids=()):
    """Problemas de um texto que o cliente vai ler. Lista vazia = pode ir."""
    t = re.sub(r'\S+@\S+|https?://\S+', ' ', str(texto or ''))      # endereço de e-mail e URL não são jargão
    problemas = []
    for m in SUBLINHADO.findall(t):
        problemas.append(f'nome técnico com sublinhado: {m}')
    for m in ARQUIVO_DE_TRABALHO.finditer(t):
        problemas.append(f'nome de arquivo de trabalho: {m.group(0)}')
    baixo = t.lower()
    for j in JARGAO:
        if j in baixo:
            problemas.append(f'termo interno: {j}')
    for i in ids:
        if re.search(r'(?<![\w])' + re.escape(i) + r'(?![\w])', t) and len(i) >= 3:
            problemas.append(f'identificador interno de achado: {i}')
    m = TEXTO_INTERNO.search(t)
    if m:
        problemas.append(f'texto de bastidor: {m.group(0)}')
    if RISCO_COMO_CLASSE.search(t):
        problemas.append('classifica por risco baixo/médio/alto: ao cliente vai só "Pacificado" ou "Não pacificado"')
    return sorted(set(problemas))


def _reais_txt(v):
    s = f'{float(v):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def reconciliar_email(registro, corpo):
    """2.3.9 (112: só 5 de 13 estimadas e nenhum dos 6 riscos chegaram ao cliente): todo achado não cancelado aparece no
    e-mail pelo título (oportunidade, risco e hipótese impedida, esta segregada), e todo líquido da totalização única
    aparece com o valor do motor. Nada some em silêncio; o texto vem de estimadas_email.py."""
    norm = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip().casefold()
    texto = norm(corpo)
    falhas, faltam = [], []
    for a in registro.get('achados') or []:
        if a.get('status') == 'cancelado':
            continue
        titulo = (a.get('apresentacao') or {}).get('titulo')
        if titulo and norm(titulo) not in texto:
            faltam.append(f'{a["tipo"]} "{titulo[:70]}"')
    if faltam:
        falhas.append(f'EMAIL-OMITE: {len(faltam)} achado(s) sem destino no e-mail (gere os blocos com '
                      'estimadas_email.py): ' + '; '.join(faltam[:12]) + (' ...' if len(faltam) > 12 else ''))
    for tipo, g in (registro.get('totalizacao') or {}).items():
        for cl, x in (g or {}).items():
            if x.get('quantidade') and x.get('liquido') and norm(_reais_txt(x['liquido'])) not in texto.replace('\xa0', ' '):
                falhas.append(f'EMAIL-TOTAL: {tipo} {cl} líquido {_reais_txt(x["liquido"])} ausente do e-mail '
                              '(totalização única: bruto, ajustes e líquido)')
    return falhas


def textos_ao_cliente(spec, registro):
    """(onde, texto) de tudo que a especificação e o registro mandam para o Sumário, as abas de evidência e o e-mail."""
    saida = []
    for n, l in enumerate(spec.get('linhas') or [], 1):
        for campo in ('item', 'situacao'):
            saida.append((f'linhas[{n}].{campo}', l.get(campo)))
    for i, ev in (spec.get('evidencias') or {}).items():
        for campo in ('titulo', 'fonte', 'calculo', 'verificacao'):
            saida.append((f'evidencias.{i}.{campo}', ev.get(campo)))
    for i, c in (spec.get('carteira') or {}).items():
        saida.append((f'carteira.{i}.fundamento', c.get('fundamento')))
        mon = c.get('monetizacao') or {}
        for campo in ('como', 'condicao', 'absorve_em'):
            saida.append((f'carteira.{i}.monetizacao.{campo}', mon.get(campo)))
    for a in registro.get('achados', []):
        ap = a.get('apresentacao') or {}
        if a.get('status') == 'cancelado':
            continue
        # catalogo é chave de classificação do motor (obrigatória); o que vai ao cliente é saneado na montagem
        # (layout_auto e montagem_spec.rotulo_ao_cliente, 2.3.9)
        for campo in ('titulo', 'premissa', 'pendencia', 'efeito', 'destrava', 'sobreposicao_externa'):
            saida.append((f'{a["id"]}.apresentacao.{campo}', ap.get(campo)))
        imp = ap.get('impedimento')        # hipótese impedida vai ao quadro próprio do Sumário e ao e-mail (112)
        if isinstance(imp, dict):
            for campo in ('questao_decidida', 'alcance', 'precedente_ou_norma', 'motivo', 'fundamento'):
                saida.append((f'{a["id"]}.apresentacao.impedimento.{campo}', imp.get(campo)))
        elif isinstance(imp, str):
            saida.append((f'{a["id"]}.apresentacao.impedimento', imp))
        docs = ap.get('documentos') or []
        for k, d in enumerate(docs if isinstance(docs, list) else [docs]):
            if isinstance(d, dict):
                for campo in ('documento', 'conferir', 'destrava'):
                    saida.append((f'{a["id"]}.apresentacao.documentos[{k}].{campo}', d.get(campo)))
            else:
                saida.append((f'{a["id"]}.apresentacao.documentos[{k}]', d))
    return [(onde, t) for onde, t in saida if str(t or '').strip()]


def texto_do_email(arquivo):
    bruto = Path(arquivo).read_text(encoding='utf-8-sig', errors='replace')
    sem_tags = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', bruto, flags=re.S | re.I)
    sem_tags = re.sub(r'<[^>]+>', ' ', sem_tags)
    return re.sub(r'\s+', ' ', html.unescape(sem_tags).replace('\xa0', ' '))


def conferir_revisao(arquivo):
    falhas, avisos = [], []
    if not arquivo.is_file():
        return [f'REVISAO-AUSENTE: não há {arquivo.name} na versão. Rode a revisão independente (uma rodada) e registre os apontamentos'], avisos
    try:
        r = json.loads(arquivo.read_text(encoding='utf-8-sig'))
    except ValueError as erro:
        return [f'REVISAO-ILEGIVEL: {erro}'], avisos
    if not str(r.get('revisor') or '').strip() or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(r.get('data') or '')):
        falhas.append('REVISAO-SEM-IDENTIFICACAO: informe revisor e data (AAAA-MM-DD)')
    if isinstance(r.get('rodada'), int) and r['rodada'] > 2:
        avisos.append(f'REVISAO-RODADAS: {r["rodada"]} rodadas; o padrão é uma revisão, as correções e uma conferência final')
    aponts = r.get('apontamentos')
    if not isinstance(aponts, list):
        return falhas + ['REVISAO-SEM-APONTAMENTOS: "apontamentos" deve ser uma lista (vazia se nada foi apontado)'], avisos
    # A montagem do supervisor não autoriza um RV material sem recibo da própria rodada.
    if r.get('revisao_sha256'):
        falhas += [f'REVISAO-SEM-VINCULO: {a.get("id")}' for a in aponts
                   if a.get('gravidade') in ('alta', 'media') and not (a.get('rv_sha') and a.get('vinculo'))]
    for a in aponts:
        ident = a.get('id') or a.get('alvo') or '?'
        if a.get('gravidade') not in ('alta', 'media', 'baixa') or a.get('tratamento') not in ('corrigido', 'mantido', 'pendente', 'divergencia'):
            falhas.append(f'REVISAO-APONTAMENTO-INVALIDO: {ident} exige gravidade (alta|media|baixa) e tratamento (corrigido|mantido|pendente|divergencia)')
            continue
        if a['tratamento'] == 'divergencia':
            # P0-13: duas rodadas sem solução; registrada para decisão técnica, e o achado não é confirmado (o controle
            # DIVERGENCIA_NAO_CONFIRMADA garante); exige o registro do que falta
            if not str(a.get('justificativa') or '').strip():
                falhas.append(f'REVISAO-DIVERGENCIA-SEM-REGISTRO: {ident}')
            continue
        if a['gravidade'] == 'alta' and a['tratamento'] == 'pendente':
            falhas.append(f'REVISAO-ALTA-SEM-TRATAMENTO: {ident}: {str(a.get("descricao") or "")[:140]}')
        if a['tratamento'] == 'mantido' and not str(a.get('justificativa') or '').strip():
            falhas.append(f'REVISAO-MANTIDO-SEM-JUSTIFICATIVA: {ident}')
    return falhas, avisos


def conferir_sumario(pacote, sumario):
    """O Sumário entregue tem de ser o arquivo que o motor montou para esta versão (regra: nunca editar à mão)."""
    sumario = Path(sumario)
    if not sumario.is_file():
        return [f'SUMARIO-AUSENTE: {sumario.name} não existe']
    pasta = pacote.parent.parent / 'apresentacoes' / pacote.name
    tentativas = list(pasta.glob('*/candidato.*'))
    # Montagem do modelo do Pool: o arquivo leva o nome do modelo; a tentativa concluída o registra em estado.json ("arquivo").
    for estado in pasta.glob('*/estado.json'):
        try:
            dados = json.loads(estado.read_text(encoding='utf-8-sig'))
        except ValueError:
            continue
        arquivo = Path(dados.get('arquivo') or '')
        if dados.get('estado') == 'concluída' and arquivo.is_file() and arquivo not in tentativas:
            tentativas.append(arquivo)
    tentativas.sort(key=lambda p: p.stat().st_mtime)
    if not tentativas:
        return ['SUMARIO-SEM-MONTAGEM: não há candidato montado pelo motor para esta versão; rode apresentar.py']
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if sha(tentativas[-1]) != sha(sumario):
        return ['SUMARIO-DIFERENTE-DO-MOTOR: o arquivo oficial não é o candidato da última montagem desta versão (edição à mão ou versão '
                'antiga). Leve a mudança para a especificação e gere de novo']
    return []


def conferir(pacote, email=None, especificacao=None, revisao=None, exigir_revisao=True, sumario=None):
    pacote = Path(pacote)
    falhas, avisos = [], []
    registro = json.loads((pacote / 'achados.json').read_text(encoding='utf-8-sig'))
    carteira = registro.get('carteira')
    cob = registro.get('validacao_cobertura') or {}
    if not carteira:
        falhas.append('CARTEIRA-AUSENTE: versão anterior à carteira econômica; rode o diagnóstico de novo com a skill atual')
        carteira = {'itens': [], 'totais': {}}
    if cob.get('cobertura') != 'cobertura_completa':
        falhas.append(f"COBERTURA-INCOMPLETA: {len(cob.get('pendencias') or [])} pendência(s) de consultas, frentes, famílias ou carteira; "
                      'a entrega é PRELIMINAR')
    from arquivos_producao import fonte
    arquivo_spec = Path(especificacao or registro.get('especificacao') or '')
    if registro.get('raiz_cliente'):
        arquivo_spec = fonte(registro['raiz_cliente'], arquivo_spec.absolute() if especificacao else arquivo_spec)
    spec = json.loads(arquivo_spec.read_text(encoding='utf-8-sig')) if arquivo_spec.is_file() else {}
    if not spec:
        avisos.append('ESPECIFICACAO-NAO-LIDA: textos de linhas e evidências não foram conferidos')
    ids = [a['id'] for a in registro.get('achados', [])]
    for onde, texto in textos_ao_cliente(spec, registro):
        for problema in linguagem_cliente(texto, ids):
            falhas.append(f'LINGUAGEM: {onde}: {problema}')
    if email:
        corpo = texto_do_email(email)
        for problema in linguagem_cliente(corpo, ids):
            falhas.append(f'LINGUAGEM: e-mail: {problema}')
        falhas += reconciliar_email(registro, corpo)
        for x in carteira['itens']:
            if x['valor'] is not None and x['classe'] in ('confirmada', 'estimada') and reais(x['valor'])[3:] not in corpo:
                falhas.append(f"EMAIL-OMITE-OPORTUNIDADE: {x['id']} ({x['titulo']}) de {reais(x['valor'])} não aparece no e-mail")
        # Totais separados (regra de 25/11/2026): confirmado pacificado e confirmado não pacificado são dois números, nunca a
        # soma; o e-mail do [PF] mostra os dois. Hipótese impedida não tem total no e-mail.
        for chave, rotulo in (('confirmado_pacificado', 'pacificado'), ('confirmado_nao_pacificado', 'não pacificado')):
            total = round(carteira['totais'].get(chave) or 0, 2)
            if total and reais(total)[3:] not in corpo:
                falhas.append(f'EMAIL-SEM-TOTAL: o total confirmado {rotulo} da carteira ({reais(total)}) não aparece no e-mail')
        if any(x['natureza'] == 'nao_pacificado' for x in carteira['itens']) and 'não pacificad' not in corpo.lower():
            falhas.append('EMAIL-SEM-CLASSIFICACAO: há oportunidade não pacificada e o e-mail não usa a classificação Pacificado / Não pacificado')
        for m in sorted({m.group(0).lower() for m in RESSALVA_TESTAVEL.finditer(corpo)}):
            avisos.append(f'RESSALVA-TESTAVEL: o e-mail diz "{m}"; o que dá para testar testa-se antes de enviar')
    # padrão executivo (29/11/2026): nenhum item material vai ao Sumário, ao PF ou ao e-mail sem situação identificada e
    # recomendação ao empresário; empresa já diagnosticada pode trazê-las em 2. Diagnóstico/executivo.json
    import comunicacao as CO
    CO.carregar_executivo(registro.get('raiz_cliente'))
    sem_exec = CO.pendentes_executivo(registro)
    if sem_exec:
        falhas.append(f'EXECUTIVO-AUSENTE: {len(sem_exec)} item(ns) apresentável(is) sem situação identificada e recomendação ao '
                      f'empresário: {", ".join(sem_exec[:12])}{" ..." if len(sem_exec) > 12 else ""}. Escreva '
                      'apresentacao.situacao e apresentacao.recomendacao (ou 2. Diagnóstico/executivo.json, em empresa já '
                      'diagnosticada), sem fundamentação legal')
    if sumario:
        falhas += conferir_sumario(pacote, sumario)
    if exigir_revisao:
        f, a = conferir_revisao(Path(revisao) if revisao else pacote / 'revisao_independente.json')
        falhas += f
        avisos += a
    return falhas, avisos


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('pacote')
    p.add_argument('--email')
    p.add_argument('--sumario', help='Sumário oficial entregue: tem de ser igual ao candidato da última montagem da versão')
    p.add_argument('--especificacao')
    p.add_argument('--revisao')
    p.add_argument('--sem-revisao', action='store_true', help='não exige o registro da revisão independente (uso em rascunho)')
    args = p.parse_args()
    try:
        falhas, avisos = conferir(args.pacote, args.email, args.especificacao, args.revisao, not args.sem_revisao, args.sumario)
    except (OSError, ValueError, KeyError) as erro:
        print(f'[ERRO] conferência não executada: {erro}', file=sys.stderr)
        sys.exit(2)
    for a in avisos:
        print('[AVISO] ' + a)
    for f in falhas:
        print('[ERRO] ' + f)
    print(f'Conferência da entrega: {len(falhas)} falha(s), {len(avisos)} aviso(s).')
    sys.exit(1 if falhas else 0)
