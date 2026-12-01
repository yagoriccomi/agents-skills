# Modo aprendizado

Uma chave que muda como a skill conversa, não o que ela constrói: vale com o protótipo e com a produção. Com ela ligada, a skill explica o que vai fazer e por quê, para quem está aprendendo a construir um sistema entender o processo enquanto ele acontece. Quem já conhece o processo não quer ser interrompido; por isso o padrão é desligado.

## Como liga

- **No pedido:** "modo aprendizado", "me explica cada etapa", "quero aprender" ligam no nível "grandes etapas"; "explica tudo", "para em cada etapa" ligam no nível "tudo". É a resposta, e a pergunta abaixo não é feita.
- **Na primeira pergunta:** se o pedido não disse, a chamada de `AskUserQuestion` que pergunta o modo ([SKILL.md](../SKILL.md), "Dois modos") leva uma segunda pergunta:

  > Quer que eu explique o que estou fazendo?
  > - Não, só faça (Recomendado)
  > - Sim, nas grandes etapas: paro umas 14 vezes para explicar, e o resto narro sem parar
  > - Sim, em tudo: paro em cada etapa (umas 44 paradas na produção)

- **No meio do caminho:** "pode parar de explicar" desliga; "explica a partir daqui" liga no nível "grandes etapas" dali em diante; "me explica o que você acabou de fazer" explica só aquela etapa, sem ligar o modo.

Registre o nível em `docs/decisoes.md` (desligado, grandes etapas ou tudo) e cada mudança no meio, com a hora. A retomada lê dali e continua no mesmo nível.

**Com delegação** ("aceite tudo por mim") e o modo ligado, não pare: explique e siga, e o usuário lê no `aprendizado.md` depois. "Aceite tudo" diz que ele não quer ser interrompido; a explicação continua valendo, a espera não. **Sem usuário** (a skill rodando dentro de um subagente), idem: só o arquivo.

## Os dois níveis de explicação

**Parada, na entrada de uma etapa grande.** O mapa do que vem, antes de começar, pelo `AskUserQuestion` (ele espera a resposta sem encerrar o turno, então os subagentes que já rodam continuam; nunca pare encerrando o turno com subagente vivo, ver a [implementação](implementacao.md)). Um bloco curto, nesta ordem:

1. **O que vai acontecer:** as sub-etapas, numeradas, uma linha cada.
2. **Por que existe:** o problema que a etapa resolve.
3. **O que daria errado se pulasse:** de preferência um caso real (das provas da skill ou deste projeto).
4. **Quanto custa:** tempo e tokens previstos, dos números medidos nas referências.

Opções: "Continuar", "Me explica mais" (aprofunde e pergunte de novo) e "Seguir sem parar daqui em diante" (passa para só narração). Uma decisão que a etapa já pediria (aprovar o mockup, o "sim" da publicação) vai na mesma parada, não numa segunda.

**Narração, dentro da etapa, sem parar.** Uma linha ao começar cada sub-etapa ("▸ o que e por quê") e uma ao terminar ("✓ o que achou e o que isso significa"). A linha do fim é a que mais ensina: use o resultado real deste projeto, não teoria. "A revisão de pior caso achou que um nome de 80 letras empurrava o botão de enviar para fora da tela no celular: quem desenha usa nomes curtos, o mundo real não" ensina mais que "a revisão procura casos extremos". Narração não espera o usuário.

No nível "tudo", toda etapa da lista abaixo vira parada; a narração continua nas sub-etapas.

## A linguagem

Para quem nunca fez um sistema. Sem jargão, ou com o termo explicado na primeira vez em uma frase ("e2e: um teste que abre o navegador e usa o sistema como uma pessoa"). Frases curtas. O porquê de cada etapa já está escrito nas referências da skill (o custo medido, o que a prova achou): é dali que a explicação sai, não da imaginação. Número só se medido.

## O arquivo `aprendizado.md`

Em `.scratch/<feature>/aprendizado.md` (no protótipo navegável, que ainda não tem feature, na raiz do projeto), cada parada e cada narração, com a hora, no mesmo texto mostrado ao usuário. Quem roda a skill grava; o subagente não escreve nele, mas devolve no relatório o achado que vale narrar. Entra nos commits de status. Fica como material para reler, ou para virar aula.

## As etapas da produção

⏸ = parada no nível "grandes etapas" (14). As demais são narradas.

| # | Etapa | O porquê, em uma linha |
|---|---|---|
| ⏸ 1 | Escolher o modo | O erro mais caro é construir muito bem a coisa errada; o protótipo mostra isso por 1/30 do custo |
| 2 | Conferir o plugin da Cloudflare | As instruções oficiais de cada serviço; sem elas, um comando inventado |
| 3 | Instalar o template | Login, banco e publicação já prontos e testados, em vez de começar do zero |
| 4 | Setup do Matt | O lugar dos tickets e das regras do projeto |
| 5 | Modelo e até onde ir | O custo e onde a skill para |
| ⏸ 6 | Perguntas (grilling) | Tirar antes do código as dúvidas que mudam o produto |
| 7 | Cadastro aberto ou fechado | Quem pode entrar e o risco de abuso no plano gratuito |
| 8 | Necessidades além do template | Cada uma (tempo real, e-mail, arquivos, IA) traz um serviço a mais |
| 9 | Direção visual | A cara do produto |
| 10 | Modelagem do domínio | Nome certo para as coisas e para as regras entre elas |
| ⏸ 11 | Spec com as histórias | O que o sistema precisa fazer, escrito do ponto de vista de quem usa |
| 12 | Arquitetura | Os serviços, com limites e custos |
| 13 | Acesso e dados sensíveis | Quem vê o quê, e o que precisa de cuidado |
| 14 | Jornadas | Os caminhos completos de uso, que viram os testes |
| ⏸ 15 | Mockup | Aprovar o desenho custa minutos aqui e dezenas de minutos depois do código |
| ⏸ 16 | Tickets | Partes pequenas: se algo quebra, sabe-se onde; e várias rodam ao mesmo tempo |
| 17 | Lista fixa do fim | Revisões, segurança e publicação, as mesmas em todo projeto |
| ⏸ 18 | Ticket 01, a base | O template vira o produto: nome, banco novo, só o que ele usa |
| ⏸ 19 | Ticket 02, o design | O mockup vira as telas de verdade, com duas revisões e uma correção |
| 20 | Revisão de interface | Um olhar de designer procurando o feio e o confuso |
| 21 | Revisão de pior caso | Tentar quebrar a tela: nome gigante, lista vazia, celular pequeno |
| 22 | Correção do design | Um agente novo, que não fez o desenho, corrige o achado |
| ⏸ 23 | Fatias do produto | Cada tela ligada ao banco, com o teste escrito antes do código: ele prova o que a tela deve fazer, não o que o código já faz |
| 24 | Merge de cada fatia | Juntar e conferir que nada quebrou |
| ⏸ 25 | Primeira rodada parcial do validador | Uma pessoa simulada usa a jornada pronta e procura defeito; as rodadas seguintes são narradas |
| ⏸ 26 | Revisões do fim | O código contra as regras e contra a spec; o sistema inteiro visto junto |
| 27 | Revisão de interface do todo | Coerência entre as telas |
| 28 | Correção única | Tudo o que as revisões e o validador acharam, numa rodada |
| 29 | Revisão visual por área | Acabamento, com capturas |
| 30 | Passada final de acabamento | Coerência entre as áreas |
| 31 | Passadas opcionais de design | Animação e refino extra, só se o dono quiser |
| 32 | Tirar os dados de exemplo | O sistema vai para o ar vazio, sem dado inventado |
| 33 | Conferir a arquitetura | O código bate com o que a spec prometeu |
| 34 | Conferir o acesso | Um cliente nunca vê os dados de outro, testado no navegador |
| ⏸ 35 | Segurança | Cinco revisões, cada uma pega o que as outras deixam passar |
| 36 | Revisão das mudanças | Linha por linha, só o que foi escrito para este produto |
| 37 | Lista da OWASP | A lista padrão do mercado, item por item, com prova |
| 38 | Login e isolamento | O checklist do login e a separação entre contas |
| 39 | Auditoria completa | Caçadores acham, um segundo agente confere cada achado |
| ⏸ 40 | Validador final | Todas as histórias, inclusive com a internet caindo no meio |
| 41 | Main pronta | Todos os testes uma última vez, e a versão fecha |
| ⏸ 42 | Publicar | O que vai ser criado na conta, e por que cada comando pede o "sim" |
| 43 | Reteste no ar, carga, telas e limpeza | O endereço real, muita gente usando ao mesmo tempo, e quanto cada tela demora para trocar; depois, a conta de teste limpa |
| ⏸ 44 | Entrega | O que foi provado, o que ficou de fora, e a diferença entre testado, publicado e validado no ar |

A etapa 35 abre o mapa das cinco revisões (a de ataque, 36, 37, 38 e 39), como na [segurança](seguranca.md).

## No protótipo

Paradas: 1 (modo), 6 (perguntas, numa rodada só), 11 (spec curta) e 15 (o protótipo navegável). A pausa do protótipo já é uma parada: explique ali as três saídas e o que cada uma constrói, na mesma pergunta. No protótipo funcional, uma parada a mais, na entrada da construção, com o mapa curto (base e design juntos, as fatias, a revisão de código e a publicação de teste).
