---
name: design-de-interface-projeto
description: "Cria ou refatora interfaces gráficas (Web, Mobile, Desktop) com visual moderno e minimalista, layout intuitivo, temas adaptativos (claro/escuro) e tratamento de erros explícito. ACIONAR sempre que o usuário disser: melhorar design, refatorar interface, aplicar tema, modernizar visual, layout amigável, tratar erros visuais."
---

# Design de Interface do Projeto

Entregue tela clara, coerente com o resto do produto, legível nos temas claro e escuro, e que avisa o usuário quando algo falha.

## Quando entra

- **Entra:** tela nova, mudança de layout, mudança de fluxo, criação ou troca de tema.
- **Não precisa:** ajuste pontual em padrão que já existe (um campo a mais num formulário, um botão igual aos outros, troca de texto). Faça direto, copiando o padrão vizinho.

## Regras

1. **Siga o que o projeto já tem.** Framework, biblioteca de componentes, tokens e convenções vêm do código existente e do arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Reaproveite componente antes de criar outro. Não troque a biblioteca de UI.
2. **Só as telas pedidas.** Leia os componentes, o tema e as chamadas de dados dessas telas. Redesenho do produto inteiro só quando o pedido for esse. Problema visto em outra tela entra no relato.
3. **Simples primeiro.** Hierarquia visual clara, espaçamento consistente, tipografia legível. Elemento sem função sai.
4. **Cor vem de token.** Nenhum hex ou RGB cravado no componente: use variável de tema (CSS custom properties, tema do framework, design tokens).
5. **Nenhuma falha silenciosa.** Todo erro é registrado em log e avisado ao usuário na tela.
6. **Segredo e dado pessoal fora da view.** Chave e URL sensível só por variável de ambiente; exemplos com dado fictício.

## Mockup

Faça mockup ou protótipo antes de codificar só em dois casos: há mais de um caminho visual razoável e a escolha é do usuário, ou o usuário pediu. Mostre 2 ou 3 opções no máximo, com a recomendada marcada, e pergunte uma vez, pela skill `perguntas-simples`. Quando o padrão do projeto já decide o caminho, vá direto ao código.

## Tema claro e escuro

- Defina as duas paletas no arquivo de tema do projeto (`tokens.css`, `theme.ts`, `tailwind.config` ou equivalente), com tokens de nome semântico (`fundo`, `superficie`, `texto`, `borda`, `primaria`, `erro`), não de cor (`azul500`).
- Respeite a preferência do sistema (`prefers-color-scheme` ou equivalente da plataforma) e a escolha manual, se o projeto tiver.
- Confira contraste nos dois temas: 4,5:1 para texto normal, 3:1 para texto grande e para borda de controle.
- Sombra, borda, estado de foco, estado desabilitado e imagem com fundo fixo também precisam funcionar no escuro.
- Se o projeto ainda não tem tema e o pedido é de uma tela, crie os tokens que essa tela usa; não migre o app inteiro sem pedido.

## Erro visível

Cada chamada assíncrona e cada validação das telas tocadas tem quatro estados: carregando, sucesso, erro e vazio.

- **Erro:** capture, registre em log estruturado no nível certo (`WARN` para o contornável, `ERROR` para a falha) e mostre mensagem limpa em toast, alerta na linha ou modal. A mensagem diz o que houve e o que o usuário pode fazer.
- **Nunca** mostre stack trace ou mensagem técnica crua na tela. Nada de `catch` vazio nem carregamento infinito: toda espera tem fim, por sucesso, erro ou tempo esgotado.
- **Validação de formulário:** erro junto do campo, em texto e não só em cor.
- Trate erro e carregamento com retorno antecipado, sem aninhar a tela inteira em condicionais.
- Use o componente de feedback que o projeto já tem; crie um só se não houver.

## Estrutura e desempenho

- Quebre tela grande em componentes coesos com nome que diz o que fazem. Não reestruture componente que a tarefa não toca.
- Imagem em formato moderno (WebP ou AVIF) com dimensão declarada; carregamento sob demanda para imagem fora da primeira dobra, lista longa e tela pesada.
- Alvo de toque de pelo menos 44 px no mobile; layout responsivo nos tamanhos que o projeto suporta.
- Auditoria de acessibilidade completa é da skill `acessibilidade-projeto`; aqui garanta contraste, foco visível e rótulo nos controles que você criar.

## Fluxo

1. **Ler** as telas do pedido: plataforma, framework, tema existente, pontos que podem falhar.
2. **Decidir o caminho.** Um caminho óbvio: siga. Mais de um: mockup e uma pergunta.
3. **Implementar** na sintaxe da plataforma: layout, tokens nos dois temas, os quatro estados de cada chamada.
4. **Verificar.** Rode só os testes dos componentes alterados e a checagem de tipos. Abra a aplicação uma vez, quando o comportamento visível mudou, e olhe a tela nos dois temas e no estado de erro. Sem bateria completa nem E2E por conta desta skill.
5. **Relatar** em poucas linhas: arquivos tocados, o que mudou no layout, tokens criados, estados de erro cobertos, o que não foi verificado e achados fora do escopo.

## Não faça

- Mockup para ajuste pontual em padrão existente.
- Cor cravada no componente ou tema que só funciona no claro.
- Engolir exceção, deixar a tela presa em carregamento ou mostrar erro técnico cru.
- Redesenhar telas que não foram pedidas.
- Trocar a biblioteca de componentes ou criar componente duplicado de um que já existe.
- Empilhar efeito, animação e ornamento que não servem ao uso.
