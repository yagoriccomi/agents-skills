# Palavras-guia e poda

A elaboração de duas alavancas de [`escrever-para-agentes-mp`](../SKILL.md): o uso de palavras-guia (a definição está no `SKILL.md`) e a poda.

## Palavras-guia

Ela ancora duas vezes. No corpo, a _execução_: o agente busca o mesmo comportamento toda vez que a palavra aparece e, dentro de referência plana, ela foca a atenção em uma classe de coisa a procurar. Em um ponteiro, a _invocação_: quando a mesma palavra vive nos seus prompts, nos seus documentos e na sua base de código, o agente conecta essa linguagem compartilhada ao material e o alcança com mais confiabilidade.

Cace oportunidades de refatorar com palavras-guia. Uma tríade soletrada em três lugares; um ponteiro gastando uma frase para gesticular em direção a uma ideia. Cada um é uma passagem implorando para colapsar em um único token:

- "rápido, determinístico, de baixo overhead" → _apertado_ (um ciclo _apertado_).
- "um ciclo em que você confia" → _vermelho_, transformando um portão vago em um estado binário observável (o ciclo fica _vermelho_ no bug, ou não fica).

Você ganha duas vezes: menos tokens e um gancho mais afiado onde o agente pendura o raciocínio. Presuma que todo documento carrega reformulações que palavras-guia aposentam. Vá encontrá-las.

**Negação** é o modo de falha ao lado desta alavanca: dirigir por proibição arrasta o comportamento proibido para dentro do contexto e o torna _mais_ disponível, não menos. _Não pense em um elefante_, e o elefante é tudo o que existe; a negação é um modificador fraco que o conceito fortemente ativado atropela, então a proibição meio que se lê como uma instrução para fazer a coisa. Estimule o **positivo**: enuncie o comportamento-alvo ("escreva comentários de uma linha"), para que o proibido nunca seja mencionado. Uma proibição só conquista seu lugar como uma barreira rígida que você não consegue formular de forma positiva; e, mesmo assim, acompanhe-a do alvo positivo, para que a atenção pouse no que fazer.

## Poda

- Mantenha cada significado em uma **fonte única da verdade**: um lugar autoritativo, para que mudar o comportamento seja uma edição em um só lugar. **Duplicação** (o mesmo significado em mais de um lugar) custa manutenção e tokens, e infla a proeminência de um significado na escada além do posto real dele. (É o inverso acidental de uma palavra-guia, que repete um token de propósito, nunca o significado.)
- O **ambiente** também é uma fonte da verdade (scripts do `package.json`, arquivos de configuração, o layout de diretórios, a saída de `--help`), e um documento que o repete é um **cache**: uma cópia de uma consulta, que só se paga quando a consulta é cara. Cacheie o que o agente não consegue achar olhando: a convenção não escrita, a razão por trás de uma escolha, a pegadinha que nenhuma configuração confessa. Deixe as consultas de um arquivo e de um comando a cargo do ambiente, onde elas não podem envelhecer.
- Verifique a **relevância** de cada linha: ela ainda diz respeito ao que o documento faz? Uma linha perde relevância por nunca dizer respeito à tarefa (mera exposição, ou uma ramificação que deveria ser divulgada) ou por envelhecer conforme o comportamento ou o mundo que ela descreve muda. Documentos mais curtos são mais fáceis de manter relevantes. Sem uma disciplina de poda, o destino padrão é o **sedimento**: camadas velhas que se acumulam porque adicionar parece seguro e remover parece arriscado, até que você precise perfurar através delas para achar o que ainda está vivo.
- Cace **instruções inócuas (no-ops)** frase a frase: uma instrução que o modelo já obedece por padrão paga carga para não dizer nada. O teste (isto muda o comportamento em relação ao padrão?) é relativo ao modelo, não ao leitor: duas pessoas discordando sobre um no-op estão discordando sobre o padrão, e resolvem isso rodando o documento, não debatendo. Quando uma frase reprova, apague a frase inteira em vez de aparar palavras dela. O teste também avalia palavras-guia: uma palavra fraca demais para vencer o padrão (_seja minucioso_ quando o agente já é razoavelmente minucioso) é um no-op, e a correção é uma palavra mais forte (_implacável_), não outra técnica.
