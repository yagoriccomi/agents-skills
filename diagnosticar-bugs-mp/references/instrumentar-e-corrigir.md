# Fases 4 e 5: instrumentar e corrigir

Detalhe das Fases 4 e 5 da skill `diagnosticar-bugs-mp`. O objetivo e o critério de saída de cada fase ficam no `SKILL.md`.

## Fase 4: Instrumente

Preferência de ferramenta:

1. **Depurador / inspeção via REPL**, se o ambiente permitir. Um breakpoint vale mais que dez logs.
2. **Logs direcionados** nas fronteiras que distinguem as hipóteses.
3. Nunca "logue tudo e faça grep".

**Marque todo log de depuração** com um prefixo único, por exemplo `[DEBUG-a4f2]`. A limpeza no final vira um único grep. Logs sem marcação sobrevivem; logs marcados morrem.

**Ramo de performance.** Para regressões de performance, logs geralmente são a ferramenta errada. Em vez disso: estabeleça uma medição de linha de base (bancada de cronometragem, `performance.now()`, profiler, plano de consulta) e então bissecione. Meça primeiro, corrija depois.

## Fase 5: Correção + teste de regressão

Uma costura correta é aquela em que o teste exercita o **padrão real do bug** como ele ocorre no ponto de chamada. Se a única costura disponível for rasa demais (teste de um único chamador quando o bug exige múltiplos chamadores; teste unitário que não consegue replicar a cadeia que disparou o bug), um teste de regressão ali dá falsa confiança.

Se existir uma costura correta:

1. Transforme a reprodução minimizada em um teste que falha naquela costura.
2. Observe-o falhar.
3. Aplique a correção.
4. Observe-o passar.
5. Rode novamente o ciclo de feedback da Fase 1 contra o cenário original (não minimizado).
