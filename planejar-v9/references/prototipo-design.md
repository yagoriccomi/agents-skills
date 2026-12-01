# Direção visual do produto

O template é a base, não o design do produto. Cada sistema ganha a própria direção visual, que substitui a do template. Ela tem duas partes:

- **Estrutura:** como a tela se organiza e como a pessoa navega. Exemplo: "a estrutura do WhatsApp Web: barra de ícones à esquerda, coluna da lista, área principal com o chat; no celular, uma coluna por vez".
- **Pele:** nome, logo, paleta e tipografia do produto.

A personalidade de um sistema vem das duas juntas. Trocar só as cores de uma tela montada com a organização do template dá um resultado genérico; foi o que as provas de 13/11/2026 mostraram, e é o que o projeto Zapflow, feito a partir deste template, evitou.

## 1. De onde vem a direção

- **O pedido já traz a referência** ("com a cara do WhatsApp", "parecido com o Linear", um site, uma captura): ela é a direção. No grilling, confirme em uma pergunta a estrutura que será copiada e o que será próprio (nome, paleta). Não faça protótipo de variantes.
- **O pedido não traz referência:** proponha uma direção em duas frases, a partir do que o produto faz e de quem usa, e confirme por múltipla escolha. Se o usuário quiser escolher olhando, use o ponto de partida do passo 2.
- **O usuário pede um estilo de autor:** as orientações [frontend-design](design/frontend-design/SKILL.md), [SaaS](design/saas/SKILL.md) e [taste-skill](design/taste-skill/SKILL.md) acompanham a skill. Quem for definir a pele lê a orientação pedida. Da `taste-skill` aproveite só o sistema visual; ela foi escrita para sites de empresa.

## 2. Escolher olhando, quando não há referência

Só quando o usuário pedir para ver antes de decidir. Na branch `prototipo/design`, um subagente monta a tela principal como rota do template, seguindo `.claude/skills/tela/SKILL.md`, com dados de exemplo em memória. Capture a tela nos quatro temas do template (autonomia, neutro, editorial, brutal), em celular e desktop, e mostre ao usuário. O tema escolhido é o ponto de partida da pele; a estrutura continua sendo decidida no passo 1. O tema fica em `localStorage['app-theme']`; o seletor do template só existe no cabeçalho das páginas públicas.

## 3. Onde a direção fica registrada

- **Na especificação:** uma seção com os sete itens abaixo, o que sai do template e o que fica. Uma direção vaga ("parecido com o WhatsApp") não basta: quem monta a tela precisa da lista de peças.
  1. **Estrutura, peça por peça**, em desktop e em celular. Exemplo: "barra estreita de ícones à esquerda (Conversas, Contatos, Funil no topo; Configurações e avatar embaixo); coluna da lista com busca e filtros em pílulas; área principal com cabeçalho da conversa, fundo com padrão sutil, balões recebidos à esquerda e enviados à direita, com hora e marcas de entrega, separador de dia e barra de digitar embaixo. No celular, uma coluna por vez, com abas embaixo".
  2. **Pele própria**, para o produto não ser cópia da referência: o nome, a cor da marca e onde ela é usada (por exemplo, como preenchimento do botão principal, do contador e do foco), a tipografia, claro e escuro.
     A pele não é só a cor da marca. Ela também define as cores de apoio: uma cor por pessoa nos avatares (tons suaves, sorteados pelo nome) e uma cor por estado ou etapa, usada como ponto ou marca ao lado do rótulo. Tela em que tudo fora o botão principal é cinza sai apagada.
  3. **Os detalhes de assinatura da referência:** as coisas pequenas que fazem a referência ser reconhecida, listadas uma a uma. Para um chat: o padrão de desenhos no fundo da conversa, a cauda do balão, as marcas de entrega, o contador de não lidas, o separador de dia. Os que são só visuais ficam sempre. Os que dependem de uma função que o produto não tem são adaptados para algo que o produto tem (o contador de não lidas vira contador de retornos pendentes), e não apagados.
  4. **O que é do produto e não da referência:** onde os dados do domínio aparecem dentro da estrutura copiada. Exemplo: "em cada conversa, a etapa do funil e as etiquetas do contato; um painel lateral do contato, aberto pelo cabeçalho do chat, com etapa, responsável, valor e notas". Sem este item o resultado é um clone da referência.
  5. **As telas principais**, cada uma com o que mostra.
  6. **Os dados de exemplo** que as telas precisam para serem julgadas: variados e plausíveis (texto curto, texto longo, link, item não lido, lista vazia, valores distribuídos).
  7. **O contrato de celular**, como o [protocolo de celular](protocolo-mobile.md) pede: navegação em tela compacta e ampla, ação prioritária de cada tela, o essencial das listas, o comportamento de voltar e dos formulários, e os pontos de quebra.
- **No projeto:** o `DESIGN.md` da raiz, no formato aberto do Google (`npx designmd spec --rules` mostra as regras do formato), é reescrito no ticket 02 com a direção, os tokens, as peças e o texto do produto. A partir daí ele é a fonte única da aparência para todos os tickets e para a skill `tela`. O `src/CLAUDE.md` guarda só o que é do código: as regras numeradas que têm teste, as exceções e o histórico da direção.

## 4. Os dois primeiros tickets: base e design

Todo sistema começa por dois tickets, nesta ordem. Eles são separados porque são trabalhos diferentes: a base é mecânica e barata; o design define a aparência do produto inteiro, é o trabalho mais caro e o que mais se refaz. Separado, o design pode ser repetido sem tocar na base.

### Ticket 01: base do produto a partir do template

Sem bloqueios. Implementador no modelo de execução. Não desenha nada. O checklist de aceite cobre:

- **Nome:** trocado em todos os pontos que o template lista (package, wrangler, config do app, textos), com o endereço do app e o e-mail de suporte da config do app (na prova de 17/11/2026, a conferência de arquitetura achou o endereço ainda no localhost).
- **Cadastro:** o modo que o grilling decidiu, aberto ou só para e-mails liberados. O template já traz os dois: o ticket liga o modo escolhido, não o reimplementa (nas provas anteriores, cada produto reescreveu a lista do zero).
- **Sobras removidas:** o que o produto não usa sai, com as rotas e os bindings; o que era do banco sai por uma migração nova. Candidatos: landing, blog, docs, páginas legais, sitemap público, demos, rotas de exemplo, o Durable Object de exemplo e os temas extras. O que sai e o que fica é decidido no grilling; um produto que precisa de landing a mantém.
- **O que fica funcionando:** autenticação, auditoria, conta, avatar, cabeçalhos de segurança, rate limit e o teste de regras.
- **Região do Worker:** se o produto continua com banco (o normal), mantém a região fixa do `wrangler.jsonc` perto dele; se tirou o banco, tira a região fixa (apaga a linha `placement`) e volta ao padrão. Público fora das Américas: banco e região mudam juntos.
- **Banco:** nunca se zera o histórico. As migrações do template ficam, e uma migração nova apaga ou troca as tabelas de exemplo (por exemplo `clientes`); a antiga nunca é editada, e o banco local do setup continua válido.
- **Skills do template:** `.claude/skills/tela/SKILL.md` e `.claude/skills/deploy/SKILL.md` deixam de citar o exemplo de clientes, `/estilo` e `/blocos` e passam a apontar para as telas do próprio produto. A tabela de peças não mora mais na `tela`: está na seção Components do `DESIGN.md`, que o ticket 02 reescreve; o 01 só tira dela e do resto do `DESIGN.md` as citações a arquivos que ele apagou (`/estilo`, a lista de exemplo, a tela de clientes), senão o `src/design.test.ts` falha. Enquanto nenhuma tela do produto estiver ligada ao banco, o modelo de "lista ligada ao banco" que a `tela` manda copiar é a tela de clientes do template, lida no histórico (o commit do setup); a `tela` diz isso, para os tickets de dados não ficarem sem modelo.
- **Rotas:** `/` leva à área logada; as rotas principais da spec existem, protegidas por login e vazias.
- **Textos do projeto:** `AGENTS.md` e `README` passam a descrever o produto.
- **Playwright:** o projeto `setup` (login uma vez, sessão guardada com `storageState`) na configuração do Playwright. Todos os tickets e a cristalização do validador o reaproveitam; ninguém cria outro.
- **Gitignore:** o ignore do git cobre a sessão do Playwright e as capturas (as capturas não vão para o git; os relatórios .md vão). Os caminhos concretos de tudo o que este checklist cita (sessão, capturas, arquivo de tokens, teste de regras) vão no pedido de despacho, não no ticket.
- **Verde:** `typecheck`, `check`, `test`, `build` e o e2e, com os testes do que saiu removidos ou ajustados.

### Mockup da direção, no fim da spec

É planejamento, não implementação: logo depois da spec, antes dos tickets, um subagente no modelo da sessão faz um mockup estático e navegável da direção: HTML em `.scratch/<feature>/mockup/`, com a casca de navegação levando a todas as telas principais da spec (a casca troca de tela, sem servidor), os tokens da pele (cores, tipografia, raios, sombras do [acabamento](acabamento-visual.md)) e os dados de exemplo da spec; dos estados, só o vazio de primeira vez e um erro. Sem React, sem o template e sem testes. Uma captura 2x por tela, em 1440x900 e 390x844, no claro. O HTML funciona sem internet (uma aula pode não ter rede): a fonte vai embutida no próprio arquivo, ou se usa a fonte do sistema, e os ícones são SVG no próprio HTML, nunca de um CDN. Medido em 16/11/2026: a tela principal sozinha saiu em cerca de 3 minutos; todas as telas, na casa de 10 a 15. Com usuário, abra o `index.html` no navegador dele e ajuste até ele aprovar a direção (estrutura, cor, tipografia e detalhes de assinatura): corrigir aqui custa minutos, e no 02, dezenas. Com o aceite prévio do dono, siga. O mockup aprovado vai no despacho do 02 como alvo visual de cada tela; o 02 o traduz para o template, não o reinventa.

**O mockup entrega também o `DESIGN.md` da direção**, em `.scratch/<feature>/mockup/DESIGN.md`, no formato do Google (`npx designmd spec --rules`, rodado na pasta do projeto, mostra as regras). É o contrato entre o que o usuário aprovou e o que o 02 constrói. Traz o Overview (a referência e para quem é a tela), os tokens de cor nos dois modos, tipografia, cantos e sombras, e a prosa de cada seção; a seção Components fica só com as peças que o mockup desenhou, sem caminho de arquivo, porque as peças ainda não existem. As variáveis CSS do mockup têm os mesmos nomes e valores dos tokens desse arquivo: o mockup é desenhado a partir dele, não o contrário. `npx designmd lint` nele sem erro (só os erros contam). Ajuste pedido pelo usuário no mockup muda o `DESIGN.md` da direção junto.

### Ticket 02: design do produto

Bloqueado pelo 01 e bloqueando todos os outros. Um implementador só, no modelo da sessão principal e não no de execução. Parte do mockup aprovado.

Antes de desenhar a primeira tela, o implementador lê os recursos do catálogo. Eles entram aqui, na construção, e não como passada depois: aplicar a `shadcn` sobre um design pronto custou 433 mil tokens e 38 minutos para quase nenhuma mudança visível (14/11/2026).

- **Peças e tokens:** [shadcn](catalogo/shadcn/shadcn/SKILL.md), com os arquivos de `rules/` que ela aponta, e [tailwind-design-system](catalogo/wshobson/tailwind-design-system/SKILL.md). Antes de escrever uma peça à mão (balão, rolagem de conversa, separador, estado vazio, aviso, grupo de opções, formulário), procure a peça pronta com `npx shadcn@latest search` e `view`, e instale com `add`.
- **Regras de como fazer:** os seis domínios do pacote Better Interface, em `catalogo/jakubkrehel/`: [better-accessibility](catalogo/jakubkrehel/better-accessibility/SKILL.md), [better-layout](catalogo/jakubkrehel/better-layout/SKILL.md), [better-writing](catalogo/jakubkrehel/better-writing/SKILL.md), [better-typography](catalogo/jakubkrehel/better-typography/SKILL.md), [better-colors](catalogo/jakubkrehel/better-colors/SKILL.md) e [better-ui](catalogo/jakubkrehel/better-ui/SKILL.md). Leia o `SKILL.md` de cada um; os arquivos de referência, só quando a tela pedir.
- **Acabamento:** as [regras de acabamento visual](acabamento-visual.md) (cinzas com papel fixo, contorno com anel e duas sombras, contraste de camadas, tipografia com hierarquia, raios pequenos), aplicadas nos tokens e nas peças compartilhadas antes das telas, dentro da direção.
- **Celular:** o [protocolo de celular](protocolo-mobile.md), que é regra e não recurso, mais [mobile-native](catalogo/emilkowalski/mobile-native/SKILL.md), para o site se comportar como app no celular (toque, altura da tela, campo que dá zoom, área do entalhe), e [responsive-design](catalogo/wshobson-ui/responsive-design/SKILL.md), para o layout que se adapta à largura e a medida das áreas de toque.

Onde uma regra desses recursos bater com uma regra do projeto (`AGENTS.md`, `DESIGN.md`, `src/CLAUDE.md`) ou com a direção da spec, vale a do projeto e a da direção. Uma peça que mudar a aparência é ajustada à direção, e uma que não couber não é adotada. Preferência genérica de um recurso não redefine a direção aprovada.

O checklist de aceite cobre:

- **Pele:** tokens de cor, forma e tipografia refeitos em `:root` e `.dark` do arquivo de tokens, incluindo as cores de apoio, seguindo as [regras de acabamento visual](acabamento-visual.md). Um visual só, em claro e escuro, salvo se o usuário pedir mais de um tema.
- **Estrutura:** a casca de navegação da direção escolhida, em desktop e celular.
- **Telas principais:** as telas listadas na spec, desenhadas dentro da casca, navegáveis, com os dados de exemplo da spec em memória, num módulo só (por exemplo `src/lib/exemplo.ts`). Sem banco, sem regra de negócio e sem testes de comportamento: aqui se define a aparência.
- **Detalhes de assinatura:** cada um da lista da spec está na tela, como ficou ou como foi adaptado.
- **Desenho e refino:** como a seção 5 manda, com as capturas finais guardadas na pasta principal, como diz "Revisão do design".
- **`DESIGN.md` do produto:** o `DESIGN.md` da raiz nasce do `DESIGN.md` da direção, o do mockup aprovado: o 02 o copia para a raiz e o completa (peças com arquivo, moldes, estados), sem reescrever os tokens. No fim, `npx designmd diff .scratch/<feature>/mockup/DESIGN.md DESIGN.md` lista o que mudou entre o aprovado e o entregue: token acrescentado é esperado (peças e estados que o mockup não tinha); token aprovado que mudou de valor ou sumiu vai no relatório com o motivo, e é mostrado ao usuário junto com as capturas. Ele fica nas seções do formato e na ordem delas. O Overview dá uma referência específica e diz para quem é a tela, sem lista de adjetivos. Os tokens têm os mesmos nomes e valores do arquivo de tokens, nos dois modos (o `src/design.test.ts` falha se divergirem ou se faltar uma cor). A seção Components traz a tabela "preciso de, peça, arquivo" com as peças que as telas do produto usam de verdade, cada uma com o caminho `@src/...` (o teste falha se o arquivo não existir), mais as telas prontas que servem de molde. Cada estado tem a sua linha na tabela, com a peça e a tela onde ele já existe: vazio, busca sem resultado, carregando, erro, sucesso e a confirmação de apagar (na prova de 19/11/2026, dois agentes tiveram de procurar no código o molde de apagar, que a tabela não apontava). Peça compartilhada não leva texto fixo de uma tela só (o campo de busca e o estado vazio recebem o texto por propriedade), e o que a peça espera de quem a usa (classes de moldura, propriedades) está dito na linha dela; peça do template que nenhuma tela usa sai da tabela, e o arquivo dela é apagado ou marcado no `DESIGN.md` como sobra que não é molde. Voice e Do's and Don'ts trazem o texto e as proibições do produto. `npm run design:lint` sem erro. Do lint só os erros contam: os avisos de cor sem componente (`orphaned-tokens`) são ruído num produto real (62 na prova de 19/11/2026) e ninguém os conserta nem os relata como pendência.
- **Regras visuais:** `src/CLAUDE.md` atualizado com as regras numeradas do produto, a data e o histórico da direção, apontando para o `DESIGN.md`, sem repetir tokens nem tabela de peças; o teste de regras atualizado. Uma regra do template que a direção nova contraria é reescrita junto com o seu teste, nunca burlada. A direção da v9 quebra de propósito regras conhecidas do `src/CLAUDE.md` do template e do `src/rules.test.ts` (por exemplo "texto nunca tem cor", para a inicial do avatar em tom do mesmo matiz, e "sombra zero", para o anel com duas sombras): o despacho do 02 avisa que o teste vai falhar nesses pontos e que reescrevê-los é parte do ticket.
- **Aparência nas peças:** a aparência é escrita nas peças, com classes de token; nada de folha de estilo paralela com classes próprias (o teste de regras do template falha se aparecer outro arquivo CSS além do de tokens). Na prova de 19/11/2026, um ticket 02 pôs a aparência num CSS à parte de 2.600 linhas, e os tickets seguintes tiveram de lê-lo para achar classes que o `DESIGN.md` não citava.
- **Verde:** `typecheck`, `check`, `test`, `build` e o e2e. O 02 troca a casca, a tela de login e as rotas, e o e2e que o 01 deixou verde depende delas: teste de navegador reescrito sem rodar não está provado. Numa prova, o 02 reescreveu os e2e de rotas e login e entregou sem executá-los.

### Base e design juntos (protótipo funcional)

O protótipo funcional junta o 01 e o 02 num ticket só, no modelo de execução. Do checklist do 02 valem: a pele em claro e escuro (tokens refeitos), as regras visuais principais (`DESIGN.md` do produto e `src/CLAUDE.md` reescritos, com o teste de regras e o de igualdade verdes) e os nomes acessíveis fixados. Ficam de fora: refino além de uma rodada (desktop e 390 px, no claro), a matriz de celular e as duas revisões. A meta é caber em uma hora; na prova de 17/11/2026, sem esta lista, o ticket levou 2h09.

### Revisão do design, antes de mostrar

Quem desenha não enxerga o próprio erro: em 14/11/2026, um separador de dia por cima de um balão passou por três rodadas de refino do próprio autor. Por isso, fechado o ticket 02, o design é revisado por outros agentes antes de o usuário ver. Nenhum deles corrige o produto.

São duas levas, cada uma com um subagente novo do tipo `planejar-v9:implementador` (tem Bash para o Playwright), no modelo da sessão, rodando ao mesmo tempo. Elas enxergam coisas diferentes e quase não se repetem: em 14/11/2026, sobre as mesmas telas, a primeira achou 15 problemas e a segunda 31, com só três em comum.

**Leva 1, as regras foram seguidas?** O revisor segue a [better-interface](catalogo/jakubkrehel/better-interface/SKILL.md) como está escrita, com o escopo "as telas principais da spec". Ela coordena os seis domínios, na ordem dela, e devolve um relatório único, ordenado, com no máximo 15 achados. É a mesma régua que o implementador leu antes de desenhar. Vale o princípio dela: prova, não gosto; uma escolha deliberada da direção não é achado. Confere também as [regras de acabamento visual](acabamento-visual.md). Ela acha o que não aparece em captura comum: foco de teclado, contraste medido, toque, movimento reduzido. Esse revisor não altera nenhum arquivo do projeto.

Para ter o que provar, ele sobe o sistema na worktree do ticket 02, que usa só para leitura (não altera nada nela), com porta própria, e abre cada tela no navegador, em 1440x900 e 390x844, mais a matriz de tamanhos e os modos de abertura do [protocolo de celular](protocolo-mobile.md) nas 3 telas mais usadas (as outras só em 390 e 1440), em claro e escuro (como na seção 5), rolando a tela inteira e abrindo o que abre (painel, menu, diálogo), e usa o teclado nas telas principais. Além dos seis domínios, confere dois pontos que são desta skill: cada cor de apoio e cada detalhe de assinatura da direção está na tela, e toda tela e estado da spec existe e abre.

**Leva 2, a tela aguenta?** O revisor segue a [break-ui](catalogo/emilkowalski/break-ui/SKILL.md) como está escrita, nas telas principais: troca os dados de exemplo pelo pior caso (nome enorme, texto sem espaço, emoji, valores extremos, zero itens, lista gigante) e, onde a tela já grava, duas ações rápidas seguidas (enviar duas vezes em menos de 1 s, clicar duas vezes), com recarga para conferir que gravou, e relata o que quebrou. Ela cria dados de teste e um alternador no projeto; por isso roda numa branch própria, criada a partir da do ticket 02, que nunca é mesclada e é apagada na limpeza das worktrees. A skill pede respostas do usuário em alguns pontos: sem perguntar, o escopo são as telas principais, o relatório lista os defeitos sem propor conserto, e nada é corrigido por ela.

**Onde ficam as capturas e os relatórios do design** (ticket 02, levas e correção): na pasta principal, em `.scratch/<feature>/`, por caminho absoluto dado pelo orquestrador no pedido de despacho (não no ticket), nunca dentro da worktree. Valem para as capturas (`capturas/`) e para `conferencia-celular.md`. Cada leva entrega o seu relatório em `.scratch/<feature>/revisao-design-regras.md` e `.scratch/<feature>/revisao-design-pior-caso.md`, com a lista do que não conseguiu conferir. Só entra o que foi visto ou medido.

Um implementador novo (não o do ticket 02 retomado), com os relatórios das duas levas, corrige, na branch do ticket 02, os achados de gravidade alta e média das duas levas, e os de gravidade baixa que forem triviais, em uma rodada só, e refaz as capturas. Achado que é regra de negócio e não de tela (por exemplo, valor arredondado) vai para o ticket que cuida daquele dado. O que sobrar vai junto na hora de mostrar.

### Mostrar ao usuário

Depois da revisão e da correção, mostre as capturas ao usuário, com o que ficou sem conferir e os defeitos que sobraram. Se ele pedir mudança, o ticket 02 é ajustado ou refeito; os tickets seguintes só começam com o design aceito. Só então o ticket 02 é mesclado na integração (nunca antes das duas levas e da correção). Sem usuário disponível, siga e registre que o design não foi visto; a delegação registrada vale como aceite, como diz a SKILL.md (Perguntas).

### Os tickets seguintes

Ligam dados e comportamento reais nas telas do ticket 02, trocando os dados de exemplo pelos do banco, sem redesenhá-las; o último que usa o módulo de exemplo o remove (no protótipo funcional, a C1). Tela que não estava entre as principais é montada no ticket dela, seguindo o `DESIGN.md` do produto e as telas prontas como modelo; peça nova entra na tabela da seção Components no mesmo ticket.

### Quanto tempo leva

Na prova de 16/11/2026 (agenda de barbearia, em Opus), o ticket 02 levou 44 minutos e 501 mil tokens (na de 14/11, num CRM de cinco telas, foram de 20 a 25 minutos e de 260 a 280 mil). As duas levas de revisão levaram 16 minutos em paralelo: 328 mil tokens a `better-interface` e 162 mil a `break-ui`. A correção levou 14 minutos e cerca de 105 mil tokens. Na prova do CRM (iteration-12), o design inteiro (ticket 02, levas e correção) custou cerca de 1,47 milhão de tokens e 83 minutos; na da barbearia, perto de 1,1 milhão e 75 minutos. Não há atalho sem cortar o refino no navegador, que é o que dá o acabamento. Avise o usuário disso quando o ticket 02 começar.

## 5. Como uma tela é desenhada

Vale para o ticket 02 e para todo ticket que entrega tela. Quem desenha abre a tela no navegador, com os dados de exemplo da spec, em desktop e celular, em claro e escuro (o escuro do template liga pela classe `dark` no `<html>`, com next-themes, e não por `prefers-color-scheme`: a captura "escuro" liga a classe), olha as capturas (sempre em 2x, `deviceScaleFactor: 2`: em 1x a captura fica borrada e esconde o acabamento) e refina pelo menos duas rodadas antes de fechar o ticket: espaçamento, alinhamento, tamanhos, os estados (selecionado, não lido, vazio), o texto longo e o celular. As rodadas de refino são no claro; o escuro entra só na última rodada, uma captura por tela, porque os tokens do escuro derivam dos do claro e conferi-lo a cada rodada dobrava as capturas sem achar mais. A tela tem de parecer um produto pronto, não um esqueleto.

Dado se mostra como informação, não como formulário. Num painel de detalhe, o valor aparece em destaque, a etapa como progresso ou como opções marcáveis, as etiquetas como etiquetas; o campo de edição só aparece quando a pessoa pede para editar. Uma pilha de campos com rótulo é tela de cadastro, não de consulta.

No ticket 02, a matriz de tamanhos e os modos de abertura valem só para as **3 telas mais usadas** da spec (as da jornada principal); as outras telas e os estados (carregando, vazio, erro, busca sem resultado, diálogos) são conferidos só em 390 e 1440. As rodadas de refino capturam no claro, em 390 e 1440; o escuro e a matriz entram uma vez, na última. Como ordem de grandeza: de 30 a 40 capturas por rodada num produto de cinco telas. Na prova de 16/11/2026, a matriz em todas as telas e estados deu 108 casos e 3 rodadas; na de 17/11, o ticket 02 fez 64 capturas e 95 casos, e a leva 1, 270 capturas. Nos outros tickets com tela e na leva 1, a conferência segue o [protocolo de celular](protocolo-mobile.md) inteiro: os critérios de implementação, a matriz de tamanhos (320, 360, 390 e 430; em volta de cada ponto de quebra; deitado), os modos de abertura (abrir estreito, redimensionar, girar, recarregar), as jornadas e o registro em `conferencia-celular.md` (no lugar que "Revisão do design" define), com o que não foi testado em aparelho de verdade listado à parte.

Antes de fechar, confira as capturas contra os itens 2 e 3 da direção: as cores de apoio estão em uso e cada detalhe de assinatura está na tela. As capturas finais ficam em `capturas/` (no lugar que "Revisão do design" define).

## 6. Revisão visual no fim

São os tickets V1 (um por área do sistema, por exemplo: a tela principal; configurações e login) e V2, bloqueados pela correção única ([fechamento](fechamento.md)), com os dados reais já ligados: cada área numa branch própria, com um subagente no modelo da sessão. Ele abre as telas no navegador, em celular e desktop, em claro e escuro (como na seção 5), compara com a direção registrada em `src/CLAUDE.md` e corrige o acabamento: espaçamento, alinhamento, tamanhos, estados vazios, mídia e textos longos. A passada final de acabamento (V2) fecha o conjunto.

Nessa altura o módulo de exemplo do ticket 02 já saiu (o ticket 09 ou a F7 o apaga), então "dados reais" quer dizer dados criados pela tela e, quando há integração, o servidor falso dos testes. O despacho do V1 diz como popular, do jeito que os e2e fazem, e pede variedade que expõe acabamento: nome longo, sem nome, cada tipo de mídia, não lida, arquivada, lista longa, item vazio. Sem isso, o revisor olha uma conta vazia e só confere o estado vazio.

## Sem usuário disponível

Use a referência que o pedido trouxer. Se não houver, proponha a direção, registre-a como suposição em `docs/decisoes.md` e siga.

Decisão de produto que muda o que aparece na tela (por exemplo, se o chat envia mensagens de verdade ou só registra) é sempre pergunta do grilling. Sem resposta, escolha a opção mais fiel à referência do pedido e registre como suposição: quem pediu "a cara do WhatsApp" espera ver o que o WhatsApp mostra.

## O que as provas mediram

Em 13/11/2026, numa tela de CRM: a tela montada com as peças e os quatro temas do template custou cerca de 83 mil tokens em Sonnet, e os temas só mudaram o acabamento. Levar um estilo próprio como um quinto tema custou 173 mil tokens em Opus, e a personalidade só apareceu quando a composição da tela foi refeita. O Zapflow, que trocou a direção inteira no ticket 01, é a referência de resultado.

Em 14/11/2026, o pedido "um crm simples com a cara do whatsapp" virou quatro telas navegáveis (Conversas, painel do contato, Funil e Contatos), com dados em memória, por 171 mil tokens e 13 min 30 s de um único agente em Opus. O pedido que ele recebeu tinha os itens da seção 3 e as rodadas de refino da seção 5; o dono aprovou o resultado. Por isso as telas principais são desenhadas por um agente só, no modelo da sessão.

No mesmo dia, a skill 0.6.0 rodou só até o ticket 01 com o mesmo pedido. A estrutura se repetiu, mas o acabamento saiu mais apagado que o das telas aprovadas: avatares cinza, etapas sem cor, fundo do chat só com pontos, sem marcas de entrega e com o painel do contato em forma de formulário. A spec não pedia nada disso, e o implementador seguiu a spec. Daí vêm as cores de apoio, os detalhes de assinatura e a regra do dado como informação. Custo: US$ 6,54 de planejamento em Opus mais 280 mil tokens para concluir o ticket 01, que também limpa o template. Não medido: o ticket 01 completo (limpeza do template mais as telas) nem os tickets seguintes ligando dados reais nelas.

A mesma rodada mostrou que juntar a limpeza do template com o desenho das telas num ticket só o deixa caro e difícil de refazer; por isso base e design são dois tickets. Com as regras da 0.6.1 aplicadas sobre aquelas telas (250 mil tokens em Opus, 19 minutos), o resultado chegou ao nível das telas aprovadas e o dono confirmou. Não medido: uma rodada do zero com os dois tickets separados.

Ainda em 14/11/2026, Fable e Opus desenharam o mesmo produto a partir da mesma base e da mesma spec, cada um num agente: 262 mil tokens e 23 minutos em Fable, 280 mil tokens e 21 minutos em Opus. Os resultados saíram quase iguais, ambos no nível das telas aprovadas; quem decidiu o resultado foi a spec, não o modelo. Ressalvas: os dois leram o `src/CLAUDE.md` anterior, que descrevia o desenho antigo em texto, e foi uma rodada de cada. Por isso o design não tem escolha de modelo própria: segue o da sessão.

As duas levas de revisão foram medidas em 14/11/2026 sobre o design de Fable. `better-interface`: 15 achados (5 altos), 433 mil tokens, 30 minutos; cinco conferidos no código, todos reais. `break-ui` com `state-machine`: 42 achados (4 altos), 356 mil tokens, 29 minutos; a `break-ui` trouxe 31 e todos os altos, a `state-machine` trouxe 11, nenhum alto e três repetidos, e criou a maior parte do código de teste, por isso ficou de fora. Decidido: as levas rodam logo depois do ticket 02.

As skills de celular foram medidas em 14/11/2026, aplicadas sobre o design de Fable: 58 pontos achados, 38 corrigidos, 314 mil tokens, 31 minutos, 22 arquivos alterados e o desktop idêntico pixel a pixel. A `mobile-native` achou 15 pontos que nenhuma outra viu e a `responsive-design` trouxe a medição das áreas de toque. A `mobile-app-ui-design` foi testada e descartada: de 16 pontos só 4 entraram, e as sete regras de pele dela, aplicadas à parte para o dono ver (branch `pele-mobile-app`), pioraram o produto. Ela é escrita para aplicativo de consumo, não para ferramenta de trabalho.
