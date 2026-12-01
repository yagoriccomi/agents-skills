# Protocolo de celular

Vale para todo sistema que será usado no celular, que hoje é todo sistema. Veio inteiro da planejar-v8 (`references/mobile.md`, política do dono nascida na planejar-v6), adaptado ao fluxo da v9: onde a v8 falava em baseline SaaS, gates e matriz de auditoria, aqui valem a direção visual da spec, o ticket 02 e a revisão do design. Nenhuma regra foi tirada.

Preserve escopo, identidade aprovada e stack. O protocolo não exige mockup, entrevista nem aprovação a mais para decisão de rotina.

## 1. Contrato de celular, antes de implementar

Na especificação, junto da direção visual, registre uma decisão curta, proporcional ao produto:

- Destinos principais e navegação em tela compacta e em tela ampla.
- Ação prioritária de cada tela e como alcançá-la.
- Informação essencial das listas e dos cartões, da busca e dos filtros.
- Comportamento de detalhe, de voltar, dos formulários, da rolagem e das áreas seguras.
- Pontos de quebra escolhidos pelo espaço do conteúdo, com critérios de aceitação que dá para verificar: dimensões, modos e o espaço útil que a tarefa precisa, separando compacto de amplo.

A navegação e a adaptação compacta saem da direção visual do produto: este protocolo não impõe outra composição. Uma barra inferior para três a cinco destinos do mesmo nível é uma opção, se couber na direção e a jornada sustentar. Registre a decisão para ela não variar em silêncio de um agente para outro. Ícones com nome e indicação do destino ativo mantêm a orientação. Ação como criar ou apagar não vira destino de navegação.

768 px é só um exemplo possível de ponto de quebra, não obrigação. Não imponha barra inferior a todo site nem botão flutuante a toda tela.

## 2. Referências e precedência

- **Recursos lidos na construção:** [mobile-native](catalogo/emilkowalski/mobile-native/SKILL.md), para a camada de plataforma (hover e toque, altura dinâmica da tela, teclado, rolagem e áreas seguras), e [responsive-design](catalogo/wshobson-ui/responsive-design/SKILL.md), para layout, listas e tabelas, tipografia e adaptação ao espaço. Preserve acessibilidade, zoom, seleção de conteúdo útil e o comportamento no desktop. Registre o que foi aplicado de cada uma e o alcance da verificação.
- **Fora:** `mobile-app-ui-design`, testada e descartada em 14/11/2026; `react-navigation`, `animate-expo` e `write-swift`, que são de aplicativo nativo. Não instale React Native nem migre o app só para reproduzir uma barra inferior.
- **Apple Human Interface Guidelines**, como referência complementar para resolver hierarquia, navegação, ações, formulários e áreas seguras: [tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars) para separar destino de ação, [sheets](https://developer.apple.com/design/human-interface-guidelines/sheets) para tarefa delimitada e [layout](https://developer.apple.com/design/human-interface-guidelines/layout) para adaptação ao espaço. Traduza o princípio para a web e para a stack existente; não exija cara de iPhone, componente nativo nem símbolo da Apple.
- **Uma matriz só:** os achados de celular entram no mesmo relatório da revisão do design, sem auditoria paralela e sem mudar a direção sozinhos.
- **Skill ausente:** declare a ausência e aplique os critérios deste documento. Não afirme ter aplicado arquivo que não leu, e não trave trabalho autorizado por falta de referência opcional.

Precedência, da mais forte para a mais fraca: jornada e requisitos explícitos do produto; direção visual da spec; contrato e critérios deste protocolo; skills técnicas de implementação; referências de celular e HIG; validação no app de verdade. Se duas referências divergirem, preserve o comportamento que o produto exige e justifique no contrato. Em CRM e ferramenta de trabalho, priorize informação organizada e ação compreensível: não aplique por padrão comemoração, imagem, animação ou espaçamento de marketing. Referência complementa julgamento e validação; não substitui nenhum dos dois.

## 3. Critérios de implementação

- **Voltar preserva o contexto:** busca, filtros e posição, quando a jornada espera isso.
- **Lista não esconde o essencial:** identidade, status, responsável e próximo passo, conforme o domínio. Cartão é opção, não obrigação; tabela com rolagem intencional precisa ser usável. Não esconda dado essencial só para caber.
- **Toque:** área de pelo menos 44 por 44 px de CSS nos controles frequentes, texto legível, nome acessível e foco visível. Aumentar a área de toque não autoriza inflar a interface inteira nem mexer na composição do desktop. É meta de projeto web, não equivalência entre px, pt e dp, nem alegação de conformidade com a WCAG.
- **Ação principal alcançável:** se ela for fixa ou flutuante, reserve o espaço e prove que conteúdo e controles continuam alcançáveis. Avalie a área útil perdida e a sobreposição durante a rolagem; o fim da lista estar acessível não prova que nada ficou coberto no meio.
- **Áreas seguras** nas bordas necessárias, sem somar a mesma margem duas vezes. Considere a orientação e a altura dinâmica da tela. Campos e ações continuam alcançáveis com o teclado aberto; janela baixa é só uma aproximação desse teste.
- **Formulários:** em cada um, título, instruções, primeiro e último campo, fechar, cancelar e salvar, erro compreensível, foco inicial e retorno do foco ao fechar. Ao rejeitar o envio, associe a mensagem ao campo e deixe o primeiro erro visível e alcançável. Preserve o que foi preenchido quando falhar.
- **Modais:** confira no CSS compilado. Centralização por `transform` ou `translate` pode persistir quando o celular usa tela inteira. Não anime `top`, `left`, `width`, `height` ou `translate` durante troca de layout sem provar que nada é cortado. Inspecione quem usa os componentes compartilhados, inclusive perfil e confirmações.
- **Estado terminal:** negócio encerrado e outros estados finais pedem orientação compatível com o estado; não mostre pendência que não existe.

## 4. Validação obrigatória

Feita por quem desenha, no ticket 02, e repetida pela leva 1 da revisão do design.

1. **Identifique a versão:** endereço, ambiente, commit ou build, largura, altura e zoom. Não aprove versão antiga em cache como se fosse a nova.
2. **Reproduza antes de corrigir:** para defeito relatado, registre a ação, a condição da janela, o esperado, o observado e a prova visual. Depois da correção, repita exatamente o cenário. Se não conseguir reproduzir, diga.
3. **Inventarie as superfícies:** cada formulário de criar e de editar, detalhes, perfil, menus, confirmações e os componentes compartilhados afetados. Um formulário salvar não prova que o outro abre.
4. **Defina a matriz de tamanhos:** 320, 360, 390 e 430 px de largura; logo abaixo e logo acima de cada ponto de quebra afetado; aparelho deitado e janela baixa (por exemplo 844x390 e 667x375); desktop; e a dimensão do erro relatado, se houver. Ajuste ao produto e registre as exclusões antes de executar.
5. **Separe os modos:** abrir já na dimensão escolhida; redimensionar com o diálogo, painel ou menu aberto, nos dois sentidos; girar com ele aberto; fechar e reabrir; e recarregar são casos diferentes. Cubra cada formulário com abertura nova em tela estreita e na dimensão crítica, e teste as transições. Uma matriz de redimensionamento não conta como matriz de aberturas novas.
6. **Combine as provas:** olhe a captura logo depois da interação e depois de estabilizar; procure corte, ilegibilidade, sobreposição e hierarquia quebrada. Medida no DOM, foco e limite de rolagem complementam a inspeção. Captura que ninguém olhou não conta; medida certa não aprova o visual.
7. **Execute a jornada:** visão geral, detalhe, criar ou concluir a ação, voltar; lista, busca ou filtro, detalhe, voltar; criar um registro e achá-lo em seguida. Adapte ao domínio. Teste envio válido e inválido, cancelar e fechar, e as ações finais depois de rolar o formulário.
8. **Reteste o que mudou:** depois de uma correção, repita os cenários corrigidos e as jornadas afetadas na última versão. Se mudou validação ou gravação, teste de novo o envio válido e o inválido; sucesso anterior não basta. Com os testes necessários passando, só amplie por mudança, falha ou dúvida concreta. Depois de publicar, confirme a versão no ar e repita os cenários corrigidos e as jornadas afetadas no endereço publicado. Na v9, esse reteste faz parte da [publicação](publicacao.md).
9. **Preserve dados e o caminho de volta:** antes de experimento ou comparação, salve um ponto de restauração verificável (commit ou tag) e diga como voltar. Use dados de teste identificáveis e apague só os seus. Backup de código não é backup de banco. Não restaure nem migre dados para reverter só aparência.
10. **Revisão independente:** quem não implementou procura as falhas na interface final. Na v9, são as duas levas da revisão do design. Se não houver revisor, registre como autorrevisão; nunca apresente como independente. Evite duas sessões editando a mesma tela ao mesmo tempo.

### Registro e aprovação

Em `.scratch/<feature>/conferencia-celular.md`, uma linha por caso: versão, dimensão e escala, modo (abertura nova, redimensionar, girar, recarregar), ação, esperado, observado, prova e resultado: **passou**, **falhou**, **bloqueado** ou **não testado**. Não misture resultados nem tire as falhas da conta. Número de medições, de capturas olhadas e de jornadas são coisas diferentes; relate os três.

Não declare a entrega pronta com falha ou lacuna obrigatória. Registre com clareza a cobertura aprovada, o que não foi executado e o próximo passo de cada pendência. Se a ferramenta não deixar exportar captura, descreva a observação e a limitação; não invente arquivo de imagem.

**Janela emulada não comprova aparelho de verdade.** Declare em separado o que não foi testado em Safari no iPhone, Chrome no Android, teclado virtual, rotação física, áreas seguras diferentes de zero, zoom e tecnologia assistiva. Sem acesso a esses ambientes, marque como não testado; não transforme isso em certificado universal de celular, nem crie exigência artificial de teste em aparelho para todo ajuste. Se algum desses casos for critério explícito de aceite, ele fica pendente até haver prova real.

## O que a prova mediu

Em 14/11/2026, no Prosa já com as skills de celular aplicadas, a conferência de antes (só 390, abrindo cada coisa já estreita) achou 2 defeitos baixos. A matriz e os modos deste protocolo acharam mais 16, 10 médios e 6 baixos: 5 ao estreitar a janela com algo aberto (menus soltos ou fora da tela, conversa que sai do fim), 3 em ponto de quebra (painel cobrindo o botão de enviar entre 1025 e 1279), 3 com o aparelho deitado, 2 em 320, 2 ao recarregar e 1 ao girar. As larguras de 360 e 430 e o alargar com algo aberto não acharam nada novo; ficam, por decisão do dono. Custo: 282 mil tokens e 31 minutos (planejar-v9-workspace/iteration-9/crm/prova-protocolo-celular).

## Fontes

- [Apple, Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines): princípios de interface; referência complementar para web, não regra de conformidade com iOS.
- [Material, Navigation bar](https://m3.material.io/components/navigation-bar/guidelines): convenção para destinos principais, não obrigação universal.
- [MDN, Responsive design](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design): adaptação ao conteúdo e ao espaço.
- [WCAG, Target size minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html): separa o mínimo da norma da meta ergonômica do projeto.
- [WCAG, Focus not obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html): conteúdo fixo e foco.

Essas fontes vieram da pesquisa que deu origem ao protocolo, na v6. Revalide a documentação quando uma decisão depender de API, versão ou requisito normativo atual.
