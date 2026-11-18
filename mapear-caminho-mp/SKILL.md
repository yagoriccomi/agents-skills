---
name: mapear-caminho-mp
description: Planeja um bloco enorme de trabalho (grande demais para caber em uma sessão de agente) como um mapa compartilhado de tickets de decisão no seu issue tracker, e resolve um de cada vez até que o caminho até o destino fique claro.
disable-model-invocation: true
---

Chegou uma ideia solta, grande demais para uma sessão de agente e envolta em neblina: o caminho daqui até o **destino** ainda não está visível. Mapear o caminho é encontrar esse trajeto, não avançar de cabeça em direção ao destino. Esta skill traça o caminho como um **mapa compartilhado** no issue tracker do repositório e depois trabalha os **tickets de decisão** dele (perguntas cuja resolução é uma decisão, não fatias de uma construção a executar) um de cada vez, até a rota ficar clara.

## Planeje, não execute

Mapear o caminho é **planejamento** por padrão: cada ticket resolve uma decisão, e o mapa está pronto quando o caminho está claro, sem nada a decidir antes que alguém vá e faça a coisa. A vontade de simplesmente fazer o trabalho normalmente é o sinal de que você chegou à borda do mapa e é hora de repassar. Uma empreitada pode sobrepor isso nas **Notas** dela, trazendo a execução para dentro do mapa; mas, na ausência disso, produza decisões, não entregáveis.

## Refira-se pelo nome

Todo mapa e todo ticket é uma issue, então tem um **nome**: o título dela. Em tudo o que o humano lê (narrativa, o "Decisões até aqui" do mapa), refira-se a ele por esse nome, nunca por um id, número ou slug pelado. Uma parede de `#42, #43, #44` é ilegível; nomes se leem de relance. O id e a URL não somem; um nome envolve o link dele, mas eles viajam _dentro_ do nome, nunca no lugar dele.

## O Mapa

**Onde o mapa, os tickets-filhos, o bloqueio e as consultas de fronteira vivem fisicamente é específico de cada tracker.** O issue tracker deveria ter sido fornecido a você. Se não foi, diga ao usuário para rodar `/configurar-skills-matt-pocock-mp`. Consulte a seção "Wayfinding operations" do documento do tracker para saber como _este_ repositório expressa isso. Se nenhum tracker tiver sido fornecido, use por padrão o tracker em markdown local.

Detalhe sob demanda:

- Leia `references/formato-do-mapa-e-tickets.md` quando for nomear o destino, criar ou editar o mapa, criar, reivindicar ou bloquear um ticket, ou calcular a **fronteira**.
- Leia `references/tipos-de-ticket.md` quando for escolher o tipo de um ticket novo ou resolver um ticket: ele diz se o ticket é HITL ou AFK e qual skill carregar.
- Leia `references/nevoa-e-fora-de-escopo.md` quando for decidir se algo vira ticket, vai para **Ainda não especificado** ou para **Fora de escopo**, ou quando um ticket se revelar além do destino.

## Invocação

Dois modos. Em ambos, **nunca resolva mais de um ticket por sessão**, com exceção dos tickets de pesquisa.

### Traçar o mapa

O usuário invoca com uma ideia solta.

1. **Nomeie o destino.** Carregue as skills `"sabatina-mp"` e `"modelagem-de-dominio-mp"` (via ferramenta `Skill` no Claude Code ou `read_file` em `~/.gemini/config/skills/` no Antigravity) para fixar o que este mapa está buscando alcançar: a spec, a decisão ou a mudança. O destino fixa o escopo, então é resolvido primeiro.
2. **Mapeie a fronteira.** Sabatine de novo, desta vez em **largura**: espalhe-se por todo o espaço em vez de aprofundar em um único fio, trazendo à tona as decisões abertas e os primeiros passos que já são pegáveis. **Se isso não revelar névoa alguma** (o caminho até o destino já está claro, a jornada inteira pequena o suficiente para uma sessão), você não precisa de um mapa. Pare e pergunte ao usuário como ele quer prosseguir.
3. **Crie o mapa** (label `wayfinder:map`): Destino e Notas preenchidos, Decisões-até-aqui vazio, a névoa esboçada em **Ainda não especificado**.
4. **Crie os tickets que você já consegue especificar** como issues-filhas do mapa, e depois conecte as arestas de bloqueio em uma **segunda passada** (issues precisam de ids antes de poderem referenciar umas às outras). A conexão os separa entre fronteira e bloqueados; tudo o que você ainda não consegue especificar fica na névoa: a seção **Ainda não especificado**.
5. **Dispare os subagentes de pesquisa.** Para cada ticket `research` que você acabou de criar, suba um subagente (`invoke_subagent` no Antigravity ou `Agent` no Claude Code) que carregue a skill `"pesquisar-mp"` para resolvê-lo em paralelo, registrando os achados em uma branch descartável `research/<nome>` com um ponteiro de contexto a partir do ticket.
6. Pare: traçar o mapa é o trabalho de uma sessão; ele não resolve nada por conta própria.

### Percorrer o mapa

O usuário invoca com um mapa (URL ou número). Um ticket é **opcional**: sem um, quem escolhe a próxima decisão é você, não o usuário.

1. Carregue o **mapa**: a visão em baixa resolução, não o corpo de cada ticket.
2. Escolha o ticket. Se o usuário nomeou um, use-o. Caso contrário, pegue o primeiro ticket da fronteira, em ordem. **Reivindique-o**: atribua-o a si mesmo antes de qualquer trabalho.
3. Resolva-o. **Amplie conforme necessário**: busque o corpo completo de qualquer ticket relacionado ou fechado sob demanda; carregue as skills que o bloco `## Notas` nomear (via ferramenta `Skill` no Claude Code ou `read_file` no Antigravity). Na dúvida, carregue `"sabatina-mp"` e `"modelagem-de-dominio-mp"`.
4. Registre a resolução: publique a resposta como um **comentário de resolução**, **feche** a issue e **acrescente um ponteiro de contexto** ao Decisões-até-aqui do mapa.
5. Adicione os tickets recém-revelados (crie e depois conecte); gradue qualquer névoa que a resposta tenha tornado especificável, limpando cada trecho graduado de **Ainda não especificado**, para que ele passe a existir apenas como o novo ticket dele. Se a resposta revelar que um ticket (este ou outro) está além do destino, **declare-o fora de escopo** em vez de resolvê-lo na rota. Se a decisão invalidar outras partes do mapa, atualize ou apague aqueles tickets.

O usuário pode rodar tickets desbloqueados em paralelo, então espere que outras sessões estejam editando o tracker simultaneamente.
