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

### Roteiro do revisor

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

### Registro

```json
{"rodada": 1, "revisor": "subagente independente", "data": "AAAA-MM-DD",
 "apontamentos": [{"id": "R1", "alvo": "<linha ou achado>", "gravidade": "alta", "descricao": "...",
                   "tratamento": "corrigido", "justificativa": "valor refeito pela composição"}]}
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
