---
name: diagnosticar-bugs-mp
description: Ciclo de diagnóstico para bugs difíceis e regressões de performance. Use quando o usuário disser "diagnostique"/"debug isso", ou relatar algo quebrado/lançando erro/falhando/lento.
---

# Diagnosticando Bugs

Uma disciplina para bugs difíceis. Pule fases apenas quando houver justificativa explícita.

Ao explorar a base de código, leia o `CONTEXT.md` (se existir) para formar um modelo mental claro dos módulos relevantes, e verifique os ADRs da área que você estiver tocando.

## Suprima informações sensíveis

Esta skill faz você mostrar comandos, saídas e artefatos capturados. **Suprima todo segredo primeiro**: escreva `<REDACTED>` no lugar. Construa os ciclos usando variáveis de ambiente, para que a credencial fique no ambiente e não naquilo que você mostra. Artefatos capturados carregam cabeçalhos de autenticação: cite apenas as linhas que carregam o sinal relevante.

Se a saída suprimida não for suficiente para diagnosticar o bug, diga isso e pergunte ao usuário.

## Fase 1: Construa um ciclo de feedback

**Isto é a skill.** Todo o resto é mecânico. Se você tiver um sinal **apertado** de passa/falha para o bug (um que fique vermelho _neste_ bug), você vai encontrar a causa; bisseção, teste de hipóteses e instrumentação apenas consomem esse sinal. Se você não tiver um, nenhuma quantidade de tempo encarando o código vai te salvar.

Gaste um esforço desproporcional aqui. **Seja agressivo. Seja criativo. Recuse-se a desistir.**

Leia `references/construir-ciclo-de-feedback.md` ao entrar nesta fase, antes de escolher como construir o ciclo, e de novo quando for apertá-lo, quando o bug for não determinístico ou quando você não conseguir construir um ciclo.

### Critério de conclusão: um ciclo apertado que fica vermelho

A Fase 1 termina quando o ciclo estiver **apertado** e **capaz de ficar vermelho**: você consegue nomear **um comando** (um caminho de script, uma invocação de teste, um curl) que você **já rodou pelo menos uma vez** (mostre a invocação e a saída, com os dados sensíveis suprimidos), e que seja:

- [ ] **Capaz de ficar vermelho**: ele percorre o caminho de código real do bug e faz asserção sobre o **sintoma exato do usuário**, de modo que possa ficar vermelho neste bug e verde depois de corrigido. Não basta "roda sem dar erro"; ele precisa ser capaz de _pegar este bug específico_.
- [ ] **Determinístico**: o mesmo veredicto a cada execução (para bugs instáveis: uma taxa de reprodução alta e fixada, conforme "Bugs não determinísticos" em `references/construir-ciclo-de-feedback.md`).
- [ ] **Rápido**: segundos, não minutos.
- [ ] **Executável por um agente**: você consegue rodá-lo sem supervisão; humano no ciclo apenas via `assets/hitl-loop.template.sh`.

Se você se pegar lendo código para montar uma teoria antes desse comando existir, **pare: pular direto para uma hipótese é exatamente a falha que esta skill previne.** Sem comando capaz de ficar vermelho, não há Fase 2.

## Fase 2: Reproduza + minimize

Rode o ciclo. Observe-o ficar vermelho quando o bug aparecer.

Leia `references/reproduzir-e-levantar-hipoteses.md` ao entrar nesta fase: traz o que confirmar na reprodução e como minimizar.

Concluído quando **cada elemento restante for estrutural**: remover qualquer um deles faz o ciclo ficar verde.

Não prossiga até ter reproduzido **e** minimizado.

## Fase 3: Levante hipóteses

Gere **3–5 hipóteses ranqueadas** antes de testar qualquer uma delas. Gerar uma hipótese única ancora você na primeira ideia plausível.

Cada hipótese precisa ser **falseável**: enuncie a previsão que ela faz.

Leia `references/reproduzir-e-levantar-hipoteses.md` ao entrar nesta fase, antes de enunciar a primeira hipótese: traz o formato da previsão.

**Mostre a lista ranqueada ao usuário antes de testar.** Ele frequentemente tem conhecimento de domínio que reordena tudo na hora ("acabamos de fazer deploy de uma mudança no item 3"), ou conhece hipóteses que já foram descartadas. Ponto de checagem barato, grande economia de tempo. Não trave por causa disso; prossiga com o seu ranqueamento se o usuário estiver ausente.

## Fase 4: Instrumente

Cada sonda precisa mapear para uma previsão específica da Fase 3. **Mude uma variável por vez.**

Leia `references/instrumentar-e-corrigir.md` ao entrar nesta fase, antes de adicionar a primeira sonda ou log, e sempre que o bug for uma regressão de performance.

## Fase 5: Correção + teste de regressão

Escreva o teste de regressão **antes da correção**, mas apenas se existir uma **costura correta** para ele.

Leia `references/instrumentar-e-corrigir.md` antes de escrever o teste de regressão: define a costura correta e os passos da correção.

**Se não existe costura correta, isso em si é o achado.** Registre. A arquitetura da base de código está impedindo que o bug seja travado. Sinalize isso para a fase seguinte.

## Fase 6: Limpeza

Obrigatório antes de declarar concluído:

- [ ] A reprodução original não reproduz mais (rode novamente o ciclo da Fase 1)
- [ ] O teste de regressão passa (ou a ausência de costura está documentada)
- [ ] Toda instrumentação `[DEBUG-...]` foi removida (faça `grep` do prefixo)
- [ ] Protótipos descartáveis foram apagados (ou movidos para um local de depuração claramente marcado)
- [ ] A hipótese que se mostrou correta está registrada na mensagem de commit / PR, para que o próximo a depurar aprenda com isso
