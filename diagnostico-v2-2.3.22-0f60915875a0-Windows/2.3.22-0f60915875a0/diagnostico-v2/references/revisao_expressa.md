# Revisão expressa de empresa já diagnosticada

Regra do Diego (29/11/2026): o Sumário executivo interativo e o `executivo.json` servem às empresas já diagnosticadas.
O diagnóstico existente é reaproveitado sem rodar de novo o BAT, as investigações ou a cadeia de tickets. Valores,
classes e decisões já gravadas não mudam. Só a comunicação ao empresário é escrita e conferida.

## Pré-requisito

A pasta do cliente tem o pacote do diagnóstico em
`2. Diagnóstico/_Análise das consultas/Execucoes PF/diagnosticos/<pacote>/achados.json`. A revisão usa o pacote final
(com revisão independente) ou, na falta dele, o mais recente.

## Procedimento mínimo

1. **Preparar.**

   ```
   python -I scripts/revisao_expressa.py preparar "<pasta do cliente>"
   ```

   O comando grava ou completa `2. Diagnóstico/executivo.json`, com um esqueleto para cada item apresentável sem texto
   executivo. O que já está escrito não é apagado. Depois, o comando regenera a carteira do Painel Final e lista os
   itens que faltam.

2. **Escrever os textos** no `executivo.json` (o agente da skill ou o analista), item a item, para todo item
   apresentado, qualquer que seja o valor:
   - `situacao`: o que aconteceu na empresa, compreensível sem conhecer o diagnóstico (60 a 900 caracteres);
   - `recomendacao`: exatamente o que fazer para recuperar ou regularizar. Na estimada, os documentos e o que faremos ao
     recebê-los;
   - `documentos[].finalidade`: para que serve cada documento pedido;
   - `titulo` (opcional): título objetivo.

   Regras dos textos:
   - Sem fundamentação legal: nada de artigo, lei, tema, súmula, registro do SPED, código ou id interno.
   - A referência técnica está em `_referencia`, só para quem escreve, e não vai ao cliente.
   - Formato: `{"itens": {id: {titulo, tributo_origem, situacao, recomendacao, documentos: [{documento, finalidade}]}}}`,
     o mesmo do modelo da caso de referência.

3. **Conferir os textos.**

   ```
   python -I scripts/revisao_expressa.py estado "<pasta do cliente>"
   ```

   Sai com código 0 quando nenhum item apresentável ficou sem texto executivo. Texto técnico ou fora do tamanho não
   conta como escrito.

4. **Regenerar a carteira** com `revisao_expressa.py preparar`. O comando não sobrescreve os textos.

5. **Abrir o Painel Final executivo e decidir.**

   ```
   python -I painel/painel-carteira.py --pasta "<pasta do cliente>/2. Diagnóstico" --skill <pasta da skill>
   ```

   O Diego decide no painel: manter, descartar, reabrir e os canais (Sumário, e-mail). As decisões já gravadas são
   preservadas.

6. **Gerar Sumário e e-mail** pelo botão do painel (`gerar_entrega.py`).
   - Roda só o motor de cálculo com as decisões.
   - Monta o Sumário (SK ou Pool), as abas de evidência, o e-mail e as listas de documentos.
   - Executa a conferência entre canais (`conferir_canais.py`).
   - Reprova a geração se algum item, parcela, valor, classe, sobreposição, decisão por canal ou documento divergir
     entre o PF e os arquivos.
   - Reprova também se uma estimada mantida sumir da entrega.

7. **Conferir a entrega.** `conferir_entrega.py` também reprova item apresentável sem texto executivo
   (EXECUTIVO-AUSENTE).

## O que não se faz na revisão expressa

- Não roda o BAT, as consultas, as frentes, os tickets nem os auditores.
- Não altera o registro selado do pacote (`achados.json`): os textos ficam no `executivo.json`.
- Não muda valor, classe ou decisão: uma correção tributária exige a investigação normal.
