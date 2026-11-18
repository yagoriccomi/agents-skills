---
name: escrever-para-agentes-mp
description: Escrever documentos para agentes. Use ao criar ou editar skills, ou ao modificar AGENTS.md, CLAUDE.md ou GEMINI.md.
---

Referência para escrever qualquer documento que um agente consome: uma skill, um `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`, um doc alcançado por um ponteiro. O empacotamento difere; a escrita não: as mesmas alavancas tornam cada um previsível, já que o agente segue o mesmo _processo_ a cada execução, em vez de produzir a mesma saída.

Quando o documento que você está escrevendo for uma skill, leia [references/mecanica-de-skills.md](references/mecanica-de-skills.md) para frontmatter, escolha de invocação e skills roteadoras.

## Ponteiros de contexto

Um **ponteiro de contexto** é uma referência mantida no contexto do agente que nomeia algum material fora do contexto e codifica a condição para alcançá-lo. A descrição de uma skill é um deles; uma linha no `AGENTS.md` nomeando um doc é o mesmo objeto. É a _formulação_ do ponteiro, não o alvo dele, que decide quando o agente alcança o material, e com que confiabilidade. Um alvo indispensável atrás de um ponteiro mal formulado é um bug de variância: afie a formulação primeiro, e só embuta o material se afiar não resolver.

Um ponteiro faz dois trabalhos: dizer o que é o material e listar as **ramificações** que devem disparar o acesso a ele (uma ramificação é um caso distinto que o documento trata, de modo que execuções diferentes percorrem caminhos diferentes dentro dele). Cada palavra de um ponteiro sempre carregado custa a cada turno, então ele merece uma poda ainda mais dura que o corpo:

- **Ponha a palavra-guia na frente**: o ponteiro é onde ela faz o trabalho de disparo.
- **Um gatilho por ramificação.** Sinônimos que renomeiam uma única ramificação são uma ramificação escrita duas vezes; funda-os e mantenha apenas ramificações genuinamente distintas.
- **Corte a identidade que o corpo já carrega.**

## As duas cargas

Todo documento e ponteiro que você adiciona gasta um de dois orçamentos:

- **Carga de contexto** é o custo do material sempre carregado na janela do agente: uma linha do `AGENTS.md`, a descrição de uma skill, qualquer coisa presente no contexto a cada turno, gastando tokens e atenção quer dispare, quer não.
- **Carga cognitiva** é o custo sobre o humano: quais documentos existem e quando recorrer a cada um. O humano é o índice. Não é um custo a minimizar: é o preço da autonomia humana; gaste-o onde o julgamento humano importa e remova-o onde não importa.

Material alcançado apenas por um ponteiro escapa da carga de contexto ao preço da própria linha do ponteiro; material sem ponteiro nenhum viaja inteiramente sobre a carga cognitiva.

## Hierarquia da informação

Leia [references/hierarquia-da-informacao.md](references/hierarquia-da-informacao.md) quando for decidir onde uma peça de conteúdo fica (no arquivo principal ou atrás de um ponteiro), o que agrupar sob um mesmo título, ou quando o documento estiver longo demais. Lá estão **passos** e **referência**, os três degraus da **hierarquia da informação**, **divulgação progressiva**, **colocalização** e **alastramento**.

## Passos e critérios de conclusão

Todo passo termina em um **critério de conclusão**, a condição que diz ao agente que o trabalho acabou. Duas propriedades fazem dele uma alavanca:

Leia [references/criterios-de-conclusao.md](references/criterios-de-conclusao.md) quando for escrever ou revisar o critério de conclusão de um passo, ou quando o agente encerrar passos cedo demais. Lá estão as duas propriedades, **clareza** e **exigência**, e com elas **conclusão prematura**, **passos pós-conclusão** e **trabalho braçal**.

Os critérios mais fortes são, ao mesmo tempo, verificáveis e exaustivos.

## Quando dividir

Dividir um documento em dois gasta uma das duas cargas, então divida apenas quando o corte se pagar:

- **Por sequência**: divida uma sequência de passos onde os passos pós-conclusão tentam o agente a apressar o passo à frente dele. Mantê-los fora de vista gera mais trabalho braçal na tarefa atual. Cuidado com o inverso: fundir sequências expõe os passos posteriores de cada passo ao que vem depois, convidando à conclusão prematura.
- **Por invocação**, específico de skills: veja [references/mecanica-de-skills.md](references/mecanica-de-skills.md).

## Palavras-guia

Uma **palavra-guia** é um conceito compacto que já vive no pré-treino do modelo e com o qual o agente pensa enquanto executa o documento (_lição_, _névoa da guerra_, _balas traçantes_). Repetida como um token, nunca como uma frase, ela acumula uma definição distribuída e ancora uma região inteira de comportamento no menor número de tokens, recrutando priors que o modelo já possui. Cunhar a sua própria funciona se você a definir com clareza, mas uma palavra inventada não recruta prior nenhum: você paga em tokens de definição o que uma palavra pré-treinada dá de graça; procure uma palavra existente primeiro.

Leia a seção "Palavras-guia" de [references/palavras-guia-e-poda.md](references/palavras-guia-e-poda.md) quando for escolher, cunhar ou refatorar palavras-guia, ou quando o documento dirigir o agente por proibições: lá estão a dupla ancoragem, a caça a reformulações, **negação** e **positivo**.

## Poda

Leia a seção "Poda" de [references/palavras-guia-e-poda.md](references/palavras-guia-e-poda.md) quando for cortar, revisar ou manter um documento existente. Lá estão **fonte única da verdade**, **duplicação**, **ambiente**, **cache**, **relevância**, **sedimento** e **instruções inócuas (no-ops)**.
