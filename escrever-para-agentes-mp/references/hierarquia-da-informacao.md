# Hierarquia da informação

A elaboração da hierarquia da informação de [`escrever-para-agentes-mp`](../SKILL.md): onde cada peça de conteúdo fica, o que fica ao lado dela e o que fazer quando o documento cresce demais.

## A escada

Um documento é construído com dois tipos de conteúdo: **passos** (as ações ordenadas que o agente executa) e **referência** (definições, regras, fatos consultados sob demanda). Os dois se misturam livremente: só passos (uma receita), só referência (as regras de uma revisão, esta skill), ou ambos. A decisão central é onde cada peça fica na **hierarquia da informação**, uma escada ordenada por quão imediatamente o agente precisa do material:

1. **Passo no arquivo** é o degrau primário: o que o agente faz, em ordem.
2. **Referência no arquivo** é consultada sob demanda. Frequentemente é um conjunto legitimamente plano de pares (todas as regras de uma revisão no mesmo degrau), o que é um arranjo adequado, não um cheiro ruim.
3. **Referência divulgada** é empurrada para um arquivo separado, alcançada por um ponteiro de contexto, carregada apenas quando o ponteiro dispara. Vai desde um arquivo irmão na mesma pasta até referência totalmente externa, que vive em qualquer lugar e para a qual qualquer documento pode apontar.

Empurre pouco demais para baixo e o topo incha; empurre demais e você esconde material de que o agente realmente precisa. Essa tensão é a decisão inteira.

## Divulgação progressiva

**Divulgação progressiva** é o movimento escada abaixo (para fora do arquivo principal e para trás de um ponteiro), para que o topo continue legível. Não é primariamente uma otimização de tokens: é como a hierarquia é protegida. Ramificação é o teste de divulgação mais limpo: embuta o que toda ramificação precisa e empurre para trás de um ponteiro o que só algumas ramificações alcançam. Quando um documento tem passos, referência no arquivo que deveria ter sido divulgada os soterra e transforma a atenção a eles em cara ou coroa: uma alavanca de variância, não apenas de legibilidade.

## Colocalização

**Colocalização** é a companheira dentro do arquivo: onde a escada decide _quão embaixo_ uma peça fica, a colocalização decide _o que fica ao lado dela_ ali. Mantenha a definição, as regras e as ressalvas de um conceito sob um único título, em vez de espalhadas, para que ler uma parte traga junto as vizinhas. O teste: o documento deve se ler como documentação escrita para o agente. Material agrupado se lê assim; material espalhado, não. (Distinto de duplicação: aquela repete um significado em dois lugares; o espalhamento fragmenta um significado por muitos.)

## Alastramento

**Alastramento** é o modo de falha aqui: um documento simplesmente longo demais, mesmo quando cada linha é viva e única. A atenção se dilui pelo excesso, e cada linha extra é mais uma para manter relevante. A cura é a escada: divulgue referência atrás de ponteiros e divida por ramificação ou por sequência, para que cada caminho carregue apenas o que precisa.
