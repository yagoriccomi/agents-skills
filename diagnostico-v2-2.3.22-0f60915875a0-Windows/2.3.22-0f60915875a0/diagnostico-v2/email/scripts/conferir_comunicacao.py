"""Confere o e-mail (Markdown) contra o estado de cobertura e as classes dos achados da versão.

Uso: python -I conferir_comunicacao.py "<pacote da versão>" "<E-mail.md>" [--termo "<candidato.xlsm>" --montagem "<montagem.json>"]
(saída 0 = sem falhas; 1 = falhas). OBRIGATÓRIO para o e-mail final: `md_para_html.py` só gera o HTML depois desta conferência.
Com --termo, confere também a consistência do Termo do arquivo montado com o registro (via diagnostico-tributario-consultas/scripts/conferir_termo.py).

Falha quando:
  - a cobertura não é completa e o e-mail não traz a faixa PRELIMINAR / NÃO VALIDADO no assunto e antes da seção 1;
  - um valor de oportunidade estimada ou "a apurar" aparece em linha sem qualificação de estimativa;
  - o e-mail chama algo de "crédito confirmado/disponível/líquido" ou "valor a recuperar/restituir" sem negar;
  - o e-mail agrega estimativas fora de uma composição rastreada e conferida da revisão do Painel Final;
  - e-mail ao parceiro (modelo CLIENTE_037, com "**1. Descrição da empresa**") que não abre pela "Conclusão do
    diagnóstico" com os quatro grupos na ordem, cada item da carteira no grupo certo e os riscos à parte (2.3.14);
  - "a verificar" em item cuja perspectiva de monetização está demonstrada na carteira;
  - "prazo não demonstrado" em item que tem `prescricao.data_limite` na carteira;
  - tabela em que todos os itens estão "a verificar" quando a carteira traz via ou data limite deles.
Nunca altera nenhum arquivo.
"""
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cobertura_email import COMPLETA, MARCA, estado, ler
import conclusao_email as CONC

QUALIFICA = re.compile(r'estimad|estimativa|pendente de valida|pr[eé]via|a apurar|identificad|sobreposi|poss[ií]vel|teto', re.I)
PROIBIDA = re.compile(r'cr[eé]dito\s+(?:j[aá]\s+)?(?:confirmado|dispon[ií]vel|l[ií]quido|certo)|\ba\s+(?:recuperar|restituir)\b|recuper[aá]vel', re.I)
NEGACAO = re.compile(r'\bn[aã]o\b|\bnem\b|sem\s+(?:presumir|garantir)', re.I)


def reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def preliminares(reg):
    return [a for a in reg['achados'] if a['status'] == 'pendente'
            and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar') and a.get('valor') is not None]



def valores_da_revisao(pacote, reg, email_md, linhas, falhas):
    rev = Path(email_md).resolve().parent / '_revisao'
    if not (rev / 'email' / 'revisao.json').is_file():
        return set()
    from _irma import scripts_diagnostico
    scripts_diagnostico('gerar_entrega.py')
    import carteira_painel as C
    from estrategia_tributos import linhas_composicoes_conferidas
    from gerar_entrega import Falha, RESUMO_EMAIL, conferir_congelado, linhas_resumo_email, revisao_do_pacote

    meta = C.ler_json(Path(pacote) / 'diagnostico.json', {}) or {}
    if C.sha_arquivo(Path(pacote) / 'achados.json') != meta.get('registro_sha256'):
        raise Falha('Integridade do pacote revisado não confere')
    revisao = revisao_do_pacote(pacote, reg, Path(reg['raiz_cliente']))
    conferir_congelado(rev, revisao, C.ler_json(rev / 'email' / 'revisao.json', {}))
    cart = C.carregar(rev / 'carteira_congelada.json')
    efetiva = C.para_canal(cart, C.ler_decisoes(rev / 'decisoes_carteira.json'), 'email')
    if C.revisao_motor(efetiva) != revisao.get('achados'):
        raise Falha('Decisões do e-mail divergentes do pacote revisado')
    if RESUMO_EMAIL not in linhas:
        return set(linhas_composicoes_conferidas(cart, efetiva, reg))
    esperadas = linhas_resumo_email(C.totais(efetiva))
    inicio = linhas.index(RESUMO_EMAIL)
    resumo = []
    for linha in linhas[inicio + 1:]:
        if linha.startswith('**'):
            break
        if linha.startswith('| ') and 'R$ ' in linha:
            resumo.append(linha)
    if resumo != [l for l, _ in esperadas]:
        falhas.append('EMAIL-RESUMO-FINANCEIRO: os valores por classificação divergem da carteira aprovada')
        return set()
    return set(esperadas)

def conferir(pacote, email_md):
    reg = ler(pacote)
    linhas = Path(email_md).read_text(encoding='utf-8-sig').split('\n')
    falhas = []
    executivo = any(l.startswith('**Assunto:** [Projeto ') and ' - Levantamento de Oportunidades e Compliance' in l
                    for l in linhas)
    conferidas = set()
    if executivo:
        from _irma import scripts_diagnostico
        scripts_diagnostico('gerar_entrega.py')
        from gerar_entrega import mensagem_conferida
        esperado = mensagem_conferida(pacote).split('\n')
        if linhas != esperado:
            falhas.append('EMAIL-EXECUTIVO: divergência entre a mensagem e a seleção comercial recalculada')
        else:
            # Subtotais legítimos aparecem também na abertura de cada quadro.
            # A comparação acima inclui a classificação, os canais e cada centavo.
            conferidas = {l for l in esperado if 'R$ ' in l and l.startswith(
                ('| ', 'Identificamos um potencial de ', 'Do potencial identificado, ', 'Identificamos R$ '))}
    if estado(reg) != COMPLETA:
        assunto = next((l for l in linhas if l.startswith('**Assunto:**')), '')
        if MARCA not in assunto:
            falhas.append(f'COBERTURA-SEM-MARCA-NO-ASSUNTO: cobertura {estado(reg)} exige "[{MARCA}]" no assunto')
        corpo_ate_secao1 = []
        for l in linhas:
            if l.startswith('**1.'):
                break
            corpo_ate_secao1.append(l)
        if not any(l.startswith('> ') and MARCA in l for l in corpo_ate_secao1):
            falhas.append(f'COBERTURA-SEM-FAIXA: falta a faixa "> {MARCA} …" antes da seção 1')
    prel = preliminares(reg)
    for a in prel:
        v = reais(a['valor'])
        for n, l in enumerate(linhas, 1):
            if v in l and not QUALIFICA.search(l) and l not in conferidas:
                falhas.append(f"VALOR-PRELIMINAR-SEM-QUALIFICACAO: linha {n} traz {v} ({a['id']}) sem dizer que é estimativa/prévia/a apurar")
    for n, l in enumerate(linhas, 1):
        if PROIBIDA.search(l) and not NEGACAO.search(l):
            falhas.append(f'AFIRMACAO-DE-CREDITO-CONFIRMADO: linha {n}: "{l.strip()[:90]}"')
    # subtotal conjunto de estimativas (2 ou mais) escrito no texto
    # valor zero não compõe subtotal: X + 0 = X fazia todo valor isolado parecer soma (454, O23F = R$ 0,00)
    valores = {a['id']: Decimal(str(a['valor'])) for a in prel if Decimal(str(a['valor'])) > 0}
    montantes = {}
    for linha in linhas:
        for v in set(re.findall(r'R\$ (?:\d{1,3}(?:\.\d{3})*|\d+),\d{2}(?!\d)', linha)):
            montantes.setdefault(v, []).append(linha)
    grupos = valores_da_revisao(pacote, reg, email_md, linhas, falhas)
    # 2.3.14: o bruto e o líquido da totalização do motor são obrigatórios no e-mail (EMAIL-TOTAL, 2.3.9); quando
    # coincidem com a soma de 2 a 4 estimativas (ex.: riscos líquidos de sobreposição), não são subtotal conjunto
    oficiais = {reais(x[k]) for x in ((reg.get('totalizacao') or {}).get('Risco') or {}).values()
                if isinstance(x, dict) for k in ('bruto', 'liquido') if x.get(k) is not None}
    for k in range(2, min(len(valores), 4) + 1):
        for ids in combinations(sorted(valores), k):
            soma = sum(valores[i] for i in ids)
            valor = reais(soma)
            ocorrencias = montantes.get(valor, [])
            if valor not in oficiais and ocorrencias and not all(l in conferidas for l in ocorrencias) and (len(ocorrencias) != 1 or (ocorrencias[0], valor) not in grupos):
                falhas.append(f"SUBTOTAL-CONJUNTO-DE-ESTIMATIVAS: o e-mail traz {valor} = soma de {', '.join(ids)}")
    if modelo_parceiro(linhas) and CONC.pacote_da_v2(pacote):
        cart = CONC.carteira_do_pacote(pacote, reg)
        falhas += conferir_conclusao(reg, cart, linhas) + conferir_itens(reg, cart, linhas) + conferir_30s(reg, cart, linhas)
    return falhas


def conferir_30s(reg, cart, linhas):
    """P1-28 (aprovação da caso de referência): com texto ao empresário nos achados, o e-mail traz "Cada item em 30 segundos"
    na conclusão (antes da seção 1), com cada item gerado por conclusao_email.py, e a "Fundamentação técnica" à parte,
    depois da seção 1."""
    itens = CONC.itens_30s(reg, cart)
    if not itens:
        return []
    i_s1 = next((n for n, l in enumerate(linhas) if l.startswith('**1.')), len(linhas))
    i_30 = next((n for n, l in enumerate(linhas) if l.strip().startswith(f'**{CONC.TITULO_30S}**')), None)
    i_ft = next((n for n, l in enumerate(linhas) if l.strip().startswith(f'**{CONC.TITULO_FUNDAMENTACAO}**')), None)
    falhas = []
    if i_30 is None or i_30 > i_s1:
        falhas.append(f'EMAIL-30S-AUSENTE: falta "{CONC.TITULO_30S}" na conclusão, antes da seção 1 (conclusao_email.py)')
    else:
        texto = '\n'.join(linhas[i_30:i_s1])
        for x in itens:
            if x['texto'][:120] not in texto:
                falhas.append(f'EMAIL-30S-ITEM: "{x["titulo"]}" sem o texto ao empresário gerado (cole sem editar)')
    if i_ft is None or i_ft < i_s1:
        falhas.append(f'EMAIL-FUNDAMENTACAO-AUSENTE: falta a seção "{CONC.TITULO_FUNDAMENTACAO}" no fim do e-mail '
                      '(conclusao_email.py --fundamentacao), separada do texto ao empresário')
    return falhas


SECAO_1 = '**1. Descrição da empresa'
A_VERIFICAR = re.compile(r'a\s+verificar', re.I)
PRAZO_NAO_DEM = re.compile(r'prazo\s+n[aã]o\s+demonstrado', re.I)


def modelo_parceiro(linhas):
    """E-mail ao parceiro no modelo oficial (CLIENTE_037). A revisão interna do painel [PF] tem outro formato."""
    return any(l.startswith(SECAO_1) for l in linhas)


def _titulos(reg, cart):
    """Títulos por id: o da apresentação do achado e o da carteira (o e-mail pode usar qualquer um)."""
    t = {}
    for a in reg.get('achados') or []:
        x = (a.get('apresentacao') or {}).get('titulo')
        if x:
            t.setdefault(a['id'], set()).add(x)
    for it in cart.get('itens') or []:
        if it.get('titulo') and it.get('id'):
            t.setdefault(it['id'], set()).add(it['titulo'])
    return {i: {CONC._celula(x) for x in v if len(x) >= 8} for i, v in t.items()}


def conferir_conclusao(reg, cart, linhas):
    """2.3.14: o e-mail abre pela conclusão (antes da seção 1), com os quatro grupos na ordem, cada item da carteira no
    grupo que o critério de `conclusao_email.classificar` dá, e os riscos à parte."""
    i_s1 = next((n for n, l in enumerate(linhas) if l.startswith('**1.')), len(linhas))
    i_c = next((n for n, l in enumerate(linhas) if l.strip().startswith(f'**{CONC.TITULO_SECAO}**')), None)
    if i_c is None:
        return [f'CONCLUSAO-AUSENTE: o e-mail não abre pela "{CONC.TITULO_SECAO}" (executável já, retificação, '
                'documentação, decisão judicial e riscos à parte); gere com conclusao_email.py e cole logo após a abertura']
    if i_c > i_s1:
        return [f'CONCLUSAO-FORA-DA-ABERTURA: a "{CONC.TITULO_SECAO}" está na linha {i_c + 1}, depois da seção 1 '
                f'(linha {i_s1 + 1}); ela abre o e-mail']
    regiao = linhas[i_c:i_s1]
    falhas, inicio = [], {}
    opcionais = (CONC.SEM_DADOS, CONC.IMPEDIDA)
    for g, rot in CONC.GRUPOS + tuple((o, CONC.ROTULO_GRUPO[o]) for o in opcionais):
        n = next((k for k, l in enumerate(regiao) if l.startswith(f'**{rot} (')), None)
        if n is None and g not in opcionais:
            falhas.append(f'CONCLUSAO-GRUPO-AUSENTE: falta o grupo "{rot}" na conclusão')
        elif n is not None:
            inicio[g] = n
    ordem = [g for g, _ in CONC.GRUPOS if g in inicio]
    if [inicio[g] for g in ordem] != sorted(inicio[g] for g in ordem):
        falhas.append('CONCLUSAO-ORDEM: os grupos não estão na ordem executável já, retificação, documentação, '
                      'decisão judicial')
    i_r = next((k for k, l in enumerate(regiao) if l.startswith('**Riscos')), len(regiao))
    if not inicio:
        return falhas

    def grupo_da_linha(k):
        if k >= i_r:
            return None
        dono = None
        for g, n in sorted(inicio.items(), key=lambda x: x[1]):
            if n <= k:
                dono = g
        return dono

    grupos, rs = CONC.montar(reg, cart)
    titulos = _titulos(reg, cart)
    for g, itens in grupos.items():
        for x in itens:
            nomes = titulos.get(x['id']) or {CONC._celula(x['titulo'])}
            onde = {grupo_da_linha(k) for k, l in enumerate(regiao)
                    if any(l.startswith(f'| {t} |') or l.startswith(f'- **{t} —') for t in nomes)} - {None}
            if not onde:
                falhas.append(f'CONCLUSAO-OMITE: "{x["titulo"]}" não aparece na conclusão (grupo esperado: '
                              f'{CONC.ROTULO_GRUPO[g]})')
            elif g not in onde:
                falhas.append(f'CONCLUSAO-GRUPO-ERRADO: "{x["titulo"]}" está em '
                              f'{", ".join(CONC.ROTULO_GRUPO[o] for o in onde)}; pela carteira é {CONC.ROTULO_GRUPO[g]}')
    if CONC.IMPEDIDA in inicio:
        fim = min([n for g, n in inicio.items() if n > inicio[CONC.IMPEDIDA]] + [i_r])
        if any('ajuizar' in l.lower() for l in regiao[inicio[CONC.IMPEDIDA]:fim]):
            falhas.append('CONCLUSAO-IMPEDIDA-AJUIZAR: hipótese juridicamente impedida aparece com prazo para ajuizar; '
                          'ela não é recomendação de ação')
    if rs['linhas'] and i_r == len(regiao):
        falhas.append('CONCLUSAO-SEM-RISCOS: há riscos no registro e a conclusão não os traz à parte, líquidos de '
                      'sobreposição')
    return falhas


def conferir_itens(reg, cart, linhas):
    """2.3.14: monetização e prazo por item saem da carteira. Reprova "a verificar" em item com perspectiva demonstrada,
    "prazo não demonstrado" em item com data limite e tabela inteira "a verificar" quando a carteira tem via ou prazo."""
    titulos = _titulos(reg, cart)
    itens = {it['id']: it for it in cart.get('itens') or [] if it.get('id')}
    falhas = []

    def dono(l):
        """Item a que a linha se refere: o título que aparece primeiro (a linha pode citar outro item na sobreposição)."""
        achados = [(l.find(t), -len(t), i, t) for i in itens for t in titulos.get(i) or () if t in l]
        return min(achados)[2:] if achados else (None, None)

    for n, l in enumerate(linhas, 1):
        i, nome = dono(l)
        if i:
            it = itens[i]
            demonstrada = (it.get('perspectiva') or {}).get('monetizacao') == 'demonstrada'
            lim = (it.get('prescricao') or {}).get('data_limite')
            if demonstrada and A_VERIFICAR.search(l):
                falhas.append(f'MONETIZACAO-A-VERIFICAR-DEMONSTRADA: linha {n} diz "a verificar" para "{nome}", mas a '
                              'carteira traz a monetização demonstrada')
            if lim and PRAZO_NAO_DEM.search(l):
                falhas.append(f'PRAZO-NAO-DEMONSTRADO-COM-DATA: linha {n} diz "prazo não demonstrado" para "{nome}", '
                              f'mas a carteira traz data limite {str(lim)[:10]}')
    # tabela genérica: todas as linhas de dados "a verificar"
    n = 0
    while n < len(linhas):
        if not linhas[n].startswith('|'):
            n += 1
            continue
        ini = n
        while n < len(linhas) and linhas[n].startswith('|'):
            n += 1
        dados = [l for l in linhas[ini + 1:n] if not re.fullmatch(r'\|[\s|:-]*', l)]
        if len(dados) >= 2 and all(A_VERIFICAR.search(l) for l in dados):
            com_info = [i for i, it in itens.items()
                        if (it.get('vias') or (it.get('prescricao') or {}).get('data_limite'))
                        and any(any(t in l for t in titulos.get(i) or ()) for l in dados)]
            if com_info:
                falhas.append(f'TABELA-GENERICA-A-VERIFICAR: a tabela da linha {ini + 1} traz "a verificar" em todos os '
                              f'{len(dados)} itens, mas a carteira tem via ou data limite de {len(com_info)} deles; '
                              'use a via e o prazo da carteira')
    return falhas


def conferir_termo_arquivo(pacote, candidato, montagem_json):
    """Consistência do Termo do arquivo montado (skill de diagnóstico). Devolve (falhas, avisos)."""
    import json
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _irma import scripts_diagnostico
    try:
        scripts_diagnostico('conferir_termo.py')
    except FileNotFoundError:
        return ['TERMO-NAO-CONFERIVEL: conferir_termo.py não encontrado na skill de diagnóstico irmã'], []
    from conferir_termo import conferir_termo
    montagem = json.loads(Path(montagem_json).read_text(encoding='utf-8-sig'))
    return conferir_termo(candidato, montagem, ler(pacote))


def avisos_de_valores_confirmados(pacote, email_md):
    """Aviso (não falha): valor confirmado que não aparece no e-mail nem como linha nem como soma de grupo."""
    reg = ler(pacote)
    texto = Path(email_md).read_text(encoding='utf-8-sig')
    conf = {a['id']: Decimal(str(a['valor'])) for a in reg['achados'] if a['status'] == 'aprovado' and a.get('valor') is not None}
    avisos = []
    for i, v in conf.items():
        if reais(v) in texto:
            continue
        if any(reais(sum(conf[x] for x in ids)) in texto for k in range(2, min(len(conf), 4) + 1) for ids in combinations(sorted(conf), k) if i in ids):
            continue
        avisos.append(f'VALOR-CONFIRMADO-NAO-ENCONTRADO-NO-EMAIL: {i} ({reais(v)}) não aparece como linha nem como soma de grupo')
    return avisos


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('pacote')
    ap.add_argument('email_md')
    ap.add_argument('--termo')
    ap.add_argument('--montagem')
    a = ap.parse_args(argv)
    falhas = conferir(a.pacote, a.email_md)
    avisos = avisos_de_valores_confirmados(a.pacote, a.email_md)
    if a.termo or a.montagem:
        if not (a.termo and a.montagem):
            falhas.append('TERMO-ARGUMENTOS: --termo e --montagem andam juntos')
        else:
            f, av = conferir_termo_arquivo(a.pacote, a.termo, a.montagem)
            falhas += f
            avisos += av
    return falhas, avisos


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    f, av = main(sys.argv[1:])
    for x in f:
        print('FALHA', x)
    for x in av:
        print('AVISO', x)
    print(f'RESULTADO COMUNICAÇÃO: {len(f)} falha(s)')
    sys.exit(1 if f else 0)
