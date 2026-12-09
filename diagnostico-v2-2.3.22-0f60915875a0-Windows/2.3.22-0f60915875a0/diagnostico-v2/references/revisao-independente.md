# Revisão independente

Duas modalidades. A primeira é etapa padrão de todo diagnóstico; a segunda, só quando o Diego pedir.

## A. Revisão de fechamento (padrão, uma rodada)

Quem montou a carteira não enxerga os próprios erros: valor que inclui o que não foi pago, evidência que não sustenta
a linha, oportunidade esquecida. Antes de apresentar, um revisor que não participou da análise confere o resultado.
**Uma rodada, depois as correções, depois a conferência final.** Não abra segunda rodada para "confirmar": se a
correção for objetiva, `conferir_entrega.py` basta.

### Como rodar

1. Dispare um subagente novo (sem o histórico da análise) com o roteiro abaixo. Entregue a ele a versão do
   diagnóstico (`achados.json`, `carteira.json`, `resumo.txt`), a especificação, o Sumário candidato e o rascunho do
   e-mail. Não entregue a sua conclusão: ele precisa chegar à dele.
2. Ordene o trabalho dele por **materialidade e risco**: primeiro as linhas de maior valor e as condicionadas; item
   imaterial só se sobrar tempo.
3. Ele devolve os apontamentos; você grava `revisao_independente.json` na pasta da versão, trata cada um (corrige
   pelo motor, ou mantém com justificativa) e roda `conferir_entrega.py`.

### Roteiro do revisor — duas missões de igual peso (Diego, 24/11/2026)

**Missão A — contraprova dos achados.** Cada oportunidade e risco apresentado está correto, fundamentado, quantificado e
bem classificado (inclusive: algo provado ficou rebaixado a estimada sem dado faltante?).

**Missão B — descoberta de omissões.** Não confira só a lista: faça uma busca independente pelo que a análise deixou de
encontrar, usando o acervo (SPED, ECD, ECF, e-CAC, consultas) e os resultados estruturados (`_base/papeis`), sem refazer o
processamento determinístico. Pergunte: que oportunidades relevantes ainda podem existir? que fontes foram subutilizadas?
que cruzamentos não foram feitos? que particularidades da atividade foram ignoradas? que hipóteses foram descartadas sem
contraprova? o que um tributarista experiente acharia? a análise foi além das rotinas conhecidas? que rota de
monetização não foi explorada? Todo limite se confere nos dois sentidos: "dentro do limite" afasta o risco, mas não a
sobra não aproveitada (ex.: compensação de prejuízo abaixo de 30% com estoque disponível; estoque que some da Parte B).

**Omissão por conservadorismo (Diego, 25/11/2026).** O revisor verifica também se alguma oportunidade foi omitida só
por conservadorismo jurídico: teses não investigadas (confira `references/teses_obrigatorias.json`), hipóteses
descartadas por precedente sem a análise do alcance, alternativas de recuperação não consideradas e impedimentos
registrados sem distinções avaliadas. O revisor melhora qualidade, amplitude e fundamentação; **não reduz a carteira
para torná-la conservadora**: tese controvertida com fundamento fica, reclassificada se preciso (natureza, grau,
impedimento), nunca apagada. Retirada só por falso positivo de fato ou de cálculo.

Todo apontamento leva `tipo`: `falso_positivo`, `falso_negativo` (oportunidade legítima omitida), `risco_mal_classificado`,
`risco_omitido`, `valor_superestimado`, `valor_subestimado`, `monetizacao_nao_explorada`, `hipotese_descartada_cedo`,
`classe_incorreta`, `omissao_por_conservadorismo`, `impedimento_sem_alcance` ou `forma`.

Para cada oportunidade, do maior valor para o menor:

- **Valor:** refaça a soma a partir da base. A composição fecha? Há parcela que não foi paga, que foi quitada por
  compensação não homologada, que já foi pedida ou que depende de crédito não reconhecido?
- **Aplicabilidade:** o fundamento alcança este fato e este período? O cálculo usou só os meses em que o tributo foi devido?
- **Sobreposição:** o mesmo crédito aparece em outra linha?
- **Evidência:** a aba sustenta o valor da própria linha, documento a documento? Um leitor de fora entende a fonte?
- **Monetização:** a via existe para esse tipo de crédito? O prazo informado está certo? O Termo é coerente com a via
  (item judicial não entra como administrativo)?
- **Omissão:** percorra a matriz de famílias. Alguma `sem_achado` ou `inaplicavel` foi fechada sem verificação que
  convença? Há oportunidade de valor alto que o perfil da empresa sugere e ninguém testou?
- **Consistência:** os números do registro, da carteira, do Sumário e do e-mail são os mesmos? Todas as oportunidades
  aparecem no e-mail?

Classifique cada apontamento: **alta** (muda valor, classificação ou via de uma linha, ou revela oportunidade
omitida), **media** (evidência ou texto que não sustenta o que afirma) ou **baixa** (forma).

Entregue também ao revisor `_Análise das consultas/_base/papeis/indice.json` (resultado das rotinas
determinísticas): ele parte dos indícios já quantificados e gasta o esforço no julgamento.

**Regra do pool contestada.** Quando o revisor discordar de uma regra já decidida pelo Diego (hoje: na 024, Selic só
sobre o indébito de pagamento efetivo, ADR 0001, `references/fluxo.md`), ele registra a objeção em `regras_contestadas`
(regra, argumento, efeito estimado), não como apontamento da linha. A linha segue a regra; a objeção vai ao Diego no
relato final. Assim a revisão continua livre para contestar e a decisão de regra fica com quem a toma.

### Controles preventivos (o analista roda antes de chamar o revisor)

Os 40 apontamentos das revisões de 24/11/2026 viraram controles. Os automáticos rodam em `scripts/fechar.py`
(rotinas e validação prévia); os de julgamento o analista confere linha a linha antes de chamar o revisor:

| Controle | Como |
|---|---|
| Pagamento declarado ≠ comprovado (`pago_dinheiro` só com `prova_pagamento`) | validação da perspectiva; rotina `pagamentos` |
| Mês sem recolhimento é recomposição de saldo, não indébito | rotina `pagamentos` (com guia × sem recolhimento) |
| Quebra da cadeia do saldo 1100/1500 e E110 | rotina `saldo_credor` |
| Receita da ECD sem documento fiscal; D200 sem D201/D205 | rotinas `receita_contabil_fiscal`, `integridade_sped` |
| Imobilizado só na ECD; veículo de passeio no CIAP | rotina `imobilizado` |
| Alíquota cumulativa em mês não cumulativo (e o inverso) | rotina `aliquotas_pis_cofins` |
| Base do crédito das compras nos dois sentidos: ICMS tirado antes de 05/2023, exclusão além do ICMS (IPI embutido), IPI fora da base, base acima do esperado | rotina `base_credito` |
| Rateio pelo 0111 sem conferir a receita efetiva | rotina `rateio_0111` |
| DARF acima do débito × débito sem quitação de PA vizinho | rotina `pagamentos` |
| Competência fora do regime (meses de Simples); prazo de 5 anos vencendo em até 6 meses | rotina `prazos` |
| Prejuízo fiscal e base negativa nos dois sentidos: compensação abaixo do possível (30% × estoque), estoque da Parte B que some ou aparece sem origem | rotina `prejuizo_fiscal` |
| Tese judicial com via demonstrada ou prazo de caixa | validação da carteira |
| Premissas excludentes entre linhas (ex.: industrialização × varejo; DIFAL × CIAP) | julgamento: marcar `sobreposicao` |
| CFOP de transferência de crédito (5601/5602/1601/1602) no universo de oportunidade | julgamento, com alerta da validação |
| Bem alheio à atividade no crédito de ativo | julgamento, com alerta da rotina `imobilizado` |
| Fundamento conferido na fonte primária (alíquota, lista de NCM, vigência) | julgamento; o que não foi conferido vai como limite |

### Registro

```json
{"rodada": 1, "revisor": "subagente independente", "data": "AAAA-MM-DD",
 "apontamentos": [{"id": "R1", "alvo": "<linha ou achado>", "gravidade": "alta", "descricao": "...",
                   "tipo": "valor_superestimado", "missao": "A",
                   "tratamento": "corrigido", "justificativa": "valor refeito pela composição"}],
 "regras_contestadas": [{"regra": "024: Selic só sobre o indébito de pagamento efetivo (ADR 0001)", "argumento": "...", "efeito": "..."}]}
```

`tratamento`: `corrigido`, `mantido` (exige justificativa) ou `pendente`. Apontamento de gravidade alta pendente
reprova a entrega. O que o revisor não conseguiu verificar entra no relato ao Diego, sem virar ressalva no Sumário.

## B. Auditoria completa ("auditor da Receita") — só quando o Diego pedir

Um revisor refaz o trabalho só com os SPEDs e os dados do e-CAC e devolve parecer e divergências; as divergências
refinam as regras. Usada nos clientes de mais operação.

1. **Briefing** (`BRIEFING.md` em `2. Diagnóstico\_Análise das consultas\Auditoria SPED - <data>\`): papel (auditor-fiscal cético, evidência do SPED em cada conclusão); **fontes permitidas** (EFD-Contribuições, EFD ICMS/IPI, ECD, ECF do ReceitaBX; JSON/CSV do e-CAC: DARFs, DCTF, PER/DCOMP, parcelamentos, Situação Fiscal) e **proibidas** (planilhas de consulta do MA, pickles de análise); perfil da empresa; a planilha de pontos (copie para `PONTOS_DA_PLANILHA.txt`); somente leitura; saída por frente; regras do projeto (5 anos, sem SELIC, risco positivo, imaterial ≤ R$ 3.000, nunca falso positivo); formato do entregável.
2. **Frentes em paralelo** (um agente por frente, saída em `<frente>\ACHADOS.md` + CSVs + scripts): créditos PIS/COFINS; débitos e teses PIS/COFINS; IRPJ/CSLL × ECF/ECD (refazer a apuração sem assumir que a ECF está certa); integridade e monetização (retenção previdenciária, PER/DCOMP, parcelamentos, SIEF, efeito líquido).
3. **Entregável por ponto**: `[ID] Tipo (CONFIRMA | CONTESTA valor | CONTESTA mérito | CRÉDITO INDEVIDO NOVO | OPORTUNIDADE NOVA | GARGALO/PENDÊNCIA) · ponto da planilha · valor · grau (Firme/Condicionado/Hipótese) · evidência (registro, campos, competências) · fundamento · recomendação`, com resumo de 10 linhas e tabela ponto × valor da consultoria × valor revisado × posição.
4. **Consolidar** em `PARECER.md` (conclusões, tabela ponto a ponto, achados novos, sobreposições entre pontos, o que depende do Diego, limites da pesquisa).
5. **Validar um item por vez com o Diego** e registrar cada decisão em `DECISOES.md`. **Nada é gravado na planilha nem no e-mail até o último item validado**; depois grava-se em lote (`scripts/gravar_pool_local.ps1`) e só então se atualiza o e-mail.

## Cuidados (as duas modalidades)

- Conferir pessoalmente o fato que muda o raciocínio (ex.: regime pelo 0110) antes de levá-lo ao Diego.
- A mesma verba aparece em mais de uma frente (F100, própria base): conte uma vez e registre a sobreposição.
- Pesquisa jurídica só em fonte secundária deve ser declarada como limite; não afirme prazo ou alíquota que não confirmou.
- Não coloque no Git nada do cliente: o briefing, os pareceres e as imagens ficam na pasta do cliente.

## Identidade entre rodadas

O código RV é um rótulo da rodada. A revisão do 92 preserva a rodada anterior e identifica eixo, alvo,
texto completo e fontes. No 93 dirigido, copie o `escopo_sha` de cada item de `escopo-rv-p0.json` tanto na
correção quanto na verificação. Na verificação integral, informe o `rv_sha` vigente e as fontes por item.
Mudanças de rodada, alvo, conteúdo ou prova exigem vínculo próprio. Nunca migre um veredito por coincidência
de código. No legado, confronte as instruções entregues, sua assinatura e o parecer da época. Preserve a
justificativa apenas com a origem comprovada. Sem prova suficiente, mantenha a revisão pendente e o pacote
assinado intacto. Corrigir uma associação não autoriza alterar o valor ou a conclusão tributária.
