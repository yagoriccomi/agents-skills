# Fase 1: como construir o ciclo de feedback

Detalhe da Fase 1 da skill `diagnosticar-bugs-mp`. O critério de conclusão da fase fica no `SKILL.md`.

### Maneiras de construir um, mais ou menos nesta ordem

1. **Teste que falha** na costura que alcança o bug: unitário, integração, e2e.
2. **Script curl / HTTP** contra um servidor de desenvolvimento rodando.
3. **Invocação de CLI** com uma entrada fixa (fixture), comparando o stdout com um snapshot sabidamente correto.
4. **Script de navegador headless** (Playwright / Puppeteer) que dirige a UI e faz asserções sobre DOM/console/rede.
5. **Reproduza um trace capturado.** Salve em disco uma requisição de rede / payload / log de eventos real; reproduza-o pelo caminho de código isoladamente.
6. **Bancada descartável.** Suba um subconjunto mínimo do sistema (um serviço, dependências mockadas) que exercite o caminho de código do bug com uma única chamada de função.
7. **Ciclo de propriedade / fuzz.** Se o bug é "às vezes a saída sai errada", rode 1000 entradas aleatórias e procure o modo de falha.
8. **Bancada de bisseção.** Se o bug apareceu entre dois estados conhecidos (commit, dataset, versão), automatize "inicie no estado X, verifique, repita" para poder rodar `git bisect run`.
9. **Ciclo diferencial.** Rode a mesma entrada na versão antiga vs. na nova (ou em duas configurações) e compare as saídas.
10. **Script bash com humano no ciclo (HITL).** Último recurso. Se um humano precisa clicar, dirija _ele_ com `assets/hitl-loop.template.sh`, para que o ciclo continue estruturado. A saída capturada volta para você.

Construa o ciclo de feedback certo e o bug está 90% resolvido.

### Aperte o ciclo

Trate o ciclo como um produto. Assim que tiver _um_ ciclo, **aperte-o**:

- Consigo deixá-lo mais rápido? (Cachear o setup, pular inicializações não relacionadas, estreitar o escopo do teste.)
- Consigo deixar o sinal mais nítido? (Fazer asserção sobre o sintoma específico, não sobre "não estourou".)
- Consigo deixá-lo mais determinístico? (Fixar o tempo, semear o gerador aleatório, isolar o sistema de arquivos, congelar a rede.)

Um ciclo instável de 30 segundos é pouco melhor do que nenhum ciclo; um determinístico de 2 segundos é apertado — um superpoder de depuração.

### Bugs não determinísticos

O objetivo não é uma reprodução limpa, e sim uma **taxa de reprodução mais alta**. Rode o gatilho 100×, paralelize, adicione estresse, estreite as janelas de tempo, injete sleeps. Um bug que falha 50% das vezes é depurável; 1% não é, então continue aumentando a taxa até ficar depurável.

### Quando você genuinamente não consegue construir um ciclo

Pare e diga isso explicitamente. Liste o que você tentou. Peça ao usuário: (a) acesso a qualquer ambiente que reproduza o problema, (b) um artefato capturado e com dados sensíveis suprimidos (arquivo HAR, dump de log, core dump, gravação de tela com timestamps), ou (c) permissão para adicionar instrumentação temporária em produção. **Não** avance para levantar hipóteses sem um ciclo.
