# Contexto da Empresa — {{NOME_CLIENTE}}

## Dados Cadastrais (Registro 0000)
- **Razão Social:** {{razao_social}}
- **CNPJ:** {{cnpj}}
- **IE:** {{ie}}
- **UF:** {{uf}}
- **CNAE Principal:** {{cnae}} — {{descricao_cnae}}
- **Perfil do Contribuinte:** {{perfil}} (A/B/C)
- **Regime Tributário:** {{regime}} (Lucro Real / Lucro Presumido / Simples Nacional)
- **Período Analisado:** {{periodo_inicio}} a {{periodo_fim}}

## Classificação da Atividade
- [ ] Industrial (transformação/montagem — alíneas A e C do art. 4º RICMS-SP)
- [ ] Comercial (atacado/varejo)
- [ ] Prestador de Serviço de Transporte
- [ ] Prestador de Serviço de Comunicação
- [ ] Outro: {{especificar}}

## Visão Geral da Apuração (E110)

| Campo | Valor |
|-------|-------|
| VL_TOT_DEBITOS | R$ {{debitos}} |
| VL_TOT_CREDITOS | R$ {{creditos}} |
| VL_TOT_AJ_DEBITOS | R$ {{aj_debitos}} |
| VL_TOT_AJ_CREDITOS | R$ {{aj_creditos}} |
| VL_SLD_CREDOR_ANT | R$ {{sld_credor_ant}} |
| VL_SLD_APURAR | R$ {{sld_apurar}} |
| VL_ICMS_RECOLHER | R$ {{icms_recolher}} |
| VL_SLD_CREDOR_TRANSPORTAR | R$ {{sld_credor_transportar}} |

## Benefício Fiscal Identificado (E111)
- **Tipo:** {{tipo_beneficio}} (crédito presumido / outorgado / redução de base / isenção / diferimento)
- **Código de Ajuste:** {{cod_aj_apur}}
- **Descrição:** {{descr_compl_aj}}
- **Valor:** R$ {{vl_aj_apur}}
- **Substitui crédito real?** [ ] Sim [ ] Não [ ] A verificar

## Substituição Tributária (E200/E210)
- **Há apuração de ST?** [ ] Sim [ ] Não
- **UFs com ST:** {{ufs_st}}
- **Saldo ST a recolher:** R$ {{saldo_st}}

## DIFAL (E300/E310)
- **Há apuração de DIFAL?** [ ] Sim [ ] Não
- **Valor DIFAL apurado:** R$ {{difal}}

## Mix de Operações (Relatório 207 — Total por CFOP)

| Tipo de Operação | CFOPs Principais | Valor Total | % do Faturamento |
|------------------|-----------------|-------------|------------------|
| Vendas internas tributadas | 5101, 5102, 5405 | R$ {{}} | {{}}% |
| Vendas interestaduais | 6101, 6102 | R$ {{}} | {{}}% |
| Exportações | 7101, 7102 | R$ {{}} | {{}}% |
| Saídas isentas/NT | 5401, 5910, 6910 | R$ {{}} | {{}}% |
| Transferências | 5151, 5152, 6151, 6152 | R$ {{}} | {{}}% |
| Devoluções | 5201, 5202, 6201, 6202 | R$ {{}} | {{}}% |

## Relatórios MA Disponíveis na Pasta

- [ ] 069 — Entradas Completo
- [ ] 070 — Saídas Completo
- [ ] C100, C101 — Documento e Informação Não Contribuinte
- [ ] C100, C195, C197 — Documento e Ajustes com C197
- [ ] E110 — Apuração ICMS Operações Próprias
- [ ] E111 — Ajuste/Benefício/Incentivo da Apuração
- [ ] E116 — Obrigações ICMS Recolhido/Recolher
- [ ] E200, E210 — Apuração ICMS-ST
- [ ] E250 — Obrigações ICMS-ST
- [ ] E300, E310 — Apuração DIFAL/FCP
- [ ] E311 — Ajuste/Benefício DIFAL
- [ ] E316 — Obrigações Recolhidas DIFAL
- [ ] E500, E520 — Apuração IPI
- [ ] E530 — Ajustes Apuração IPI
- [ ] E530, E531 — Ajustes IPI com Inf. Adicionais
- [ ] G125 — Movimentação Ativo Imobilizado
- [ ] G130, G140, C100, C170 — Documento Fiscal CIAP
- [ ] 207 — Total por CFOP
- [ ] 185 — Cálculo Índice Participação (Fator CIAP)
- [ ] 187 — CIAP NF Não Informadas no G130
- [ ] 197 — Entradas sem Apropriação Créditos ICMS
- [ ] 198 — Notas/Itens EFD vs XMLs NF-e
- [ ] Apuração do ICMS (planilha consolidada)

## Observações Iniciais
{{observacoes}}

## Flags para Investigação
- [ ] Crédito presumido/outorgado identificado — verificar se substitui crédito real
- [ ] Volume significativo de entradas sem crédito (Rel. 197)
- [ ] Ativos não informados no CIAP (Rel. 187)
- [ ] Divergências EFD vs XML (Rel. 198)
- [ ] Operações interestaduais com potencial DIFAL indevido
- [ ] Fornecedores do Simples Nacional com crédito a verificar
- [ ] Combustíveis — verificar se há crédito pelo art. 272
