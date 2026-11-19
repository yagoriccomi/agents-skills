# Fases 2 e 3: reproduzir, minimizar e levantar hipóteses

Detalhe das Fases 2 e 3 da skill `diagnosticar-bugs-mp`. O objetivo e o critério de saída de cada fase ficam no `SKILL.md`.

## Fase 2: Reproduza + minimize

Confirme:

- [ ] O ciclo produz o modo de falha que o **usuário** descreveu, e não uma falha diferente que por acaso está por perto. Bug errado = correção errada.
- [ ] A falha é reproduzível em múltiplas execuções (ou, para bugs não determinísticos, reproduzível a uma taxa alta o bastante para depurar).
- [ ] Você capturou o sintoma exato (mensagem de erro, saída errada, tempo lento) para que as fases seguintes possam verificar que a correção realmente o resolve.

### Minimize

Uma vez vermelho, encolha a reprodução até o **menor cenário que ainda fica vermelho**. Corte entradas, chamadores, configuração, dados e passos **um de cada vez**, rodando o ciclo novamente após cada corte, e mantenha apenas o que é estrutural para a falha.

Por que se dar ao trabalho: uma reprodução mínima encolhe o espaço de hipóteses na Fase 3 (menos peças móveis restam sob suspeita) e vira o teste de regressão limpo da Fase 5.

## Fase 3: Levante hipóteses

> Formato: "Se <X> é a causa, então <mudar Y> fará o bug desaparecer / <mudar Z> o tornará pior."

Se você não consegue enunciar a previsão, a hipótese é só um palpite: descarte-a ou afie-a.
