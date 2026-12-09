"""Verificação judicial das teses: a empresa já tem ação, título ou decisão sobre a oportunidade?

Não pesquisa nada. Pesquisa processual automática desativada. O padrão usa somente documentos do acervo;
a ausência de consulta externa é registrada como nao_verificada e não gera bloqueio. Este módulo é só o CONTRATO do resultado, para que o
diagnóstico, o revisor, o Sumário e o e-mail usem a mesma informação, e o controle que cobra o registro.

Quando é exigida (gatilho): oportunidade não pacificada, com via `acao_judicial`, ou de família marcada com
`verificacao_judicial` no catálogo (exclusões de base, teses do setor, verbas de folha, terceiros).

Contrato na especificação:

  "processos_judiciais": {                       # cada processo é registrado UMA vez e citado pelas oportunidades
    "<número>": {"tribunal": "TRF5, 1º grau", "partes": "...", "objeto": "pedido exato", "periodo": "...",
                 "liminar": "...", "sentenca": "...", "recurso": "...", "transito_em_julgado": false,
                 "situacao": "andamento atual", "inteiro_teor_lido": true, "consultado_em": "AAAA-MM-DD"}
  },
  "carteira": {"<id>": {"verificacao_judicial": {
      "estado": "<um de ESTADOS>",
      "consultado_em": "AAAA-MM-DD",
      "fontes": [{"tribunal": "TRF5, 1º grau", "chave": "CNPJ da matriz", "resultado": "consultado|indisponivel|captcha|exige_login"}],
      "processos": ["<número>"],
      "efeito": "<um de EFEITOS>",               # obrigatório quando há processo
      "proxima_acao": "o que fazer agora",
      "limites": "o que a pesquisa não cobriu (filiais, 2º grau, segredo de justiça)"}}}

Ausência de resultado não prova inexistência: `nenhuma_acao_localizada` exige ao menos uma fonte de fato consultada e os
limites da pesquisa. Tribunal fora do ar, captcha ou login viram `pesquisa_inconclusiva`, que fica registrada como
pendência visível e NÃO interrompe o diagnóstico. Nada aqui muda a classificação comercial nem autoriza recuperação.
"""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frentes import _texto

ESTADOS = {
    'nao_verificada': 'Existência de ação anterior não verificada',
    'acao_com_objeto_confirmado': 'Ação existente, com objeto confirmado',
    'acao_sem_identidade_de_objeto': 'Ação existente, mas sem identidade de objeto',
    'titulo_favoravel_alcance_a_verificar': 'Título judicial favorável, com alcance a verificar',
    'acao_pendente_de_julgamento': 'Ação pendente de julgamento',
    'decisao_desfavoravel': 'Decisão desfavorável',
    'nenhuma_acao_localizada': 'Nenhuma ação localizada nas fontes consultadas',
    'pesquisa_inconclusiva': 'Pesquisa inconclusiva',
}
COM_PROCESSO = ('acao_com_objeto_confirmado', 'acao_sem_identidade_de_objeto', 'titulo_favoravel_alcance_a_verificar',
                'acao_pendente_de_julgamento', 'decisao_desfavoravel')
EFEITOS = {
    'credito_judicial_nao_aproveitado': 'crédito judicial ainda não aproveitado',
    'periodos_recuperaveis_nao_utilizados': 'períodos recuperáveis ainda não utilizados',
    'economia_futura': 'economia tributária daqui para frente',
    'habilitar_credito': 'crédito depende de habilitação',
    'aguardar_transito_em_julgado': 'aproveitamento depende do trânsito em julgado',
    'limitacao_de_periodo_ou_valor': 'título limita o período ou o valor',
    'impede_nova_acao': 'impede nova ação com o mesmo objeto',
    'sem_efeito_sobre_a_oportunidade': 'não altera a oportunidade',
}
RESULTADOS_FONTE = ('consultado', 'indisponivel', 'captcha', 'exige_login')
CAMPOS_PROCESSO = ('tribunal', 'objeto', 'situacao')


def _pendencia(tipo, chave, mensagem):
    return {'tipo': tipo, 'chave': chave, 'mensagem': f'{tipo}: {mensagem}'}


def exige_verificacao(familia, natureza, vias, catalogo):
    marcadas = {f['id'] for f in (catalogo or {}).get('familias', []) if f.get('verificacao_judicial')}
    return natureza == 'nao_pacificado' or 'acao_judicial' in (vias or []) or familia in marcadas


def avaliar(ident, bloco, processos, vias, exigida):
    """Confere o bloco `verificacao_judicial` de uma oportunidade. Devolve (resumo para a carteira ou None, pendências, avisos)."""
    pend, avisos = [], []
    if bloco is None or (isinstance(bloco, dict) and bloco.get('estado') == 'nao_verificada'):
        resumo = {'estado': 'nao_verificada', 'rotulo': ESTADOS['nao_verificada'], 'consultado_em': '',
                  'processos': [], 'efeito': None, 'proxima_acao': 'Conferir título e alcance antes da execução jurídica, quando aplicável.',
                  'limites': 'Pesquisa processual automática desativada; somente documentos do acervo.',
                  'fontes': [], 'impede_nova_acao': False, 'recomendacao': 'provisoria'}
        return resumo, [], [f'ACAO_ANTERIOR_NAO_VERIFICADA: {ident}; não impede o diagnóstico'] if exigida else []
    if not isinstance(bloco, dict) or bloco.get('estado') not in ESTADOS:
        return None, [_pendencia('VERIFICACAO_JUDICIAL_INVALIDA', ident, f'{ident}: estado deve ser um de {sorted(ESTADOS)}')], avisos
    estado = bloco['estado']
    fontes = [f for f in (bloco.get('fontes') or []) if isinstance(f, dict)]
    if not fontes or any(f.get('resultado') not in RESULTADOS_FONTE or not _texto(f.get('tribunal')) for f in fontes):
        pend.append(_pendencia('VERIFICACAO_JUDICIAL_SEM_FONTE', ident,
                               f'{ident}: informe fontes [{{tribunal, chave, resultado}}]; resultado em {list(RESULTADOS_FONTE)}'))
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', _texto(bloco.get('consultado_em'))):
        pend.append(_pendencia('VERIFICACAO_JUDICIAL_SEM_DATA', ident, f'{ident}: informe consultado_em (AAAA-MM-DD)'))
    numeros = [n for n in (bloco.get('processos') or []) if isinstance(n, str)]
    citados = []
    for n in numeros:
        proc = (processos or {}).get(n)
        if not isinstance(proc, dict):
            pend.append(_pendencia('PROCESSO_NAO_REGISTRADO', f'{ident}:{n}', f'{ident} cita o processo {n}, que não está em "processos_judiciais"'))
            continue
        faltam = [c for c in CAMPOS_PROCESSO if not _texto(proc.get(c))]
        if faltam:
            pend.append(_pendencia('PROCESSO_INCOMPLETO', n, f'processo {n}: faltam {faltam}'))
        citados.append(dict(proc, numero=n))
    if estado in COM_PROCESSO:
        if not numeros:
            pend.append(_pendencia('VERIFICACAO_JUDICIAL_SEM_PROCESSO', ident, f'{ident}: o estado {estado} exige o número do processo'))
        if bloco.get('efeito') not in EFEITOS:
            pend.append(_pendencia('VERIFICACAO_JUDICIAL_SEM_EFEITO', ident, f'{ident}: informe o efeito sobre a oportunidade; um de {sorted(EFEITOS)}'))
        if not _texto(bloco.get('proxima_acao')):
            pend.append(_pendencia('VERIFICACAO_JUDICIAL_SEM_PROXIMA_ACAO', ident, f'{ident}: informe proxima_acao'))
    if estado in ('acao_com_objeto_confirmado', 'titulo_favoravel_alcance_a_verificar', 'decisao_desfavoravel') \
            and citados and not any(p.get('inteiro_teor_lido') is True for p in citados):
        pend.append(_pendencia('OBJETO_NAO_CONFIRMADO_NO_INTEIRO_TEOR', ident,
                               f'{ident}: assunto parecido não é pedido idêntico. Sem ler a decisão, o estado é pesquisa_inconclusiva '
                               'ou acao_sem_identidade_de_objeto'))
    if estado == 'nenhuma_acao_localizada':
        if not any(f.get('resultado') == 'consultado' for f in fontes):
            pend.append(_pendencia('NENHUMA_ACAO_SEM_CONSULTA', ident,
                                   f'{ident}: nenhuma fonte foi de fato consultada; o estado é pesquisa_inconclusiva'))
        if not _texto(bloco.get('limites')):
            pend.append(_pendencia('NENHUMA_ACAO_SEM_LIMITES', ident,
                                   f'{ident}: ausência de resultado não prova inexistência; informe os limites da pesquisa'))
    if estado == 'pesquisa_inconclusiva':
        if not _texto(bloco.get('limites')) and all(f.get('resultado') == 'consultado' for f in fontes):
            pend.append(_pendencia('INCONCLUSIVA_SEM_MOTIVO', ident, f'{ident}: diga por que a pesquisa não concluiu (limites ou resultado das fontes)'))
        avisos.append(f'VERIFICACAO_JUDICIAL_INCONCLUSIVA: {ident}: recomendação jurídica provisória até a pesquisa concluir; o diagnóstico segue')
    transitou = any(p.get('transito_em_julgado') is True for p in citados)
    if 'compensacao' in (vias or []) and estado in ('acao_pendente_de_julgamento', 'titulo_favoravel_alcance_a_verificar') and not transitou:
        pend.append(_pendencia('COMPENSACAO_ANTES_DO_TRANSITO', ident,
                               f'{ident}: há ação sem trânsito em julgado; a via não pode incluir compensacao (CTN, art. 170-A)'))
    resumo = {'estado': estado, 'rotulo': ESTADOS[estado], 'consultado_em': _texto(bloco.get('consultado_em')), 'processos': citados,
              'efeito': bloco.get('efeito') if bloco.get('efeito') in EFEITOS else None, 'proxima_acao': _texto(bloco.get('proxima_acao')),
              'limites': _texto(bloco.get('limites')), 'fontes': fontes,
              'impede_nova_acao': estado == 'acao_com_objeto_confirmado' or bloco.get('efeito') == 'impede_nova_acao',
              'recomendacao': 'provisoria' if estado == 'pesquisa_inconclusiva' else 'definitiva'}
    return resumo, pend, avisos


def frase(j):
    """Uma frase para o Sumário e o e-mail, com o processo e a situação."""
    if not j:
        return ''
    procs = '; '.join(f"{p['numero']} ({p.get('tribunal', '')}): {p.get('situacao', '')}".strip() for p in j['processos'])
    partes = [j['rotulo'] + (': ' + procs if procs else '')]
    if j['efeito']:
        partes.append(EFEITOS[j['efeito']])
    if j['proxima_acao']:
        partes.append('próxima ação: ' + j['proxima_acao'])
    if j['estado'] in ('nenhuma_acao_localizada', 'pesquisa_inconclusiva') and j['limites']:
        partes.append('limites da pesquisa: ' + j['limites'])
    return 'Verificação judicial em ' + (j['consultado_em'] or 'data não informada') + ': ' + '; '.join(partes) + '.'
