# -*- coding: utf-8 -*-
"""Rotinas determinísticas (D-03). Cada módulo expõe ROTINA, PONTOS, FAMILIAS e `executar(base, contexto) -> dict`,
e grava `_base/papeis/<rotina>.json` (e `AP_<rotina>.xlsx` quando há indício). Ordem: `prazos` por último, porque lê
os papéis das demais."""
ORDEM = ('saldo_credor', 'integridade_sped', 'receita_contabil_fiscal', 'imobilizado', 'aliquotas_pis_cofins', 'base_credito',
         'rateio_0111', 'pagamentos', 'debitos_sief', 'capacidade_6m', 'prejuizo_fiscal', 'combustivel', 'saldo_credor_icms',
         'servicos_tomados', 'devolucao_compra', 'perdcomp_processamento', 'beneficio_icms_saida', 'suspensao_pis_cofins',
         'credito_ajuste_saidas_isentas', 'ciap_interrompido', 'difal_uso_ativo', 'cerealista_credito_vedado',
         'receitas_financeiras', 'saldo_negativo_nao_pedido', 'retencoes_nao_deduzidas', 'frete_autonomo_presumido',
         'prazos')


def modulo(nome):
    import importlib
    if nome not in ORDEM:
        raise KeyError(f'rotina desconhecida: {nome}')
    return importlib.import_module(f'{__name__}.{nome}')
