# As cinco travas

Agente de IA no papel de usuário erra de formas conhecidas: fabrica sucesso ("60 passed" com erro aceito como esperado), aprova tela em branco, mede a página errada (19 de 24 medições foram na tela de login por sessão perdida), afrouxa a asserção para convergir, reporta bug que é limite da automação (85% dos bugs do WebProber eram falsos) e se repete num botão que não responde. Fonte: `~/pesquisas/pesquisa-agente-persona-aceitacao-2026-11-15.md`. As cinco travas abaixo valem para todos os agentes do /qa. **Não são opcionais e nenhum agente as afrouxa.**

## (a) Prova obrigatória por história

Todo resultado leva: **captura**, **o que apareceu** (texto copiado da tela) e, quando a história mexe em dado, **o dado depois de recarregar** (`page.reload()` de verdade).

- Achado sem prova ou que **não se reproduz** numa segunda tentativa vira **"a verificar"**: aparece no relatório, não conta como falha nem como sucesso, e o cenário continua sem prova.
- "Deu certo" por resposta HTTP 2xx ou "console sem erro" não é prova. A prova é o que está na tela e no dado salvo.
- Resultado sem captura nem texto copiado é descartado e a história volta para a fila.

## (b) "Passou" é conferência, nunca a palavra do agente

- Cada "passou" vem de uma **asserção no DOM** executada pelo script com `asserir()` (texto presente, contagem, valor do campo, URL), gravada na trilha com `esperado` e `obtido`; o `ok` vem só da condição, nunca é forçado. O agente **não afrouxa** a asserção para fazer passar (`toBe(5)` não vira `toBeTruthy()`), e "erro esperado" só vale se a spec ou o `AGENTS.md` mandar.
- Antes do relatório, o **VerifierAgent** (outro agente, sem o raciocínio do primeiro, com sessão própria) confirma **cada falha e cada dificuldade, toda história com dado salvo e uma amostra dos sucessos** (no `--completo`, tudo), lendo capturas e trilha e refazendo a conferência por conta própria. O que ele contradiz vira "a verificar". Sucesso que ele não consegue confirmar também. Detalhes em `agents/VerifierAgent.md`.
- Resultado `conseguiu com dificuldade` também passa pelo verificador: a dificuldade tem de aparecer nas capturas ou na trilha (várias tentativas, mensagem confusa).

## (c) Estava logado e na página certa?

Antes de julgar qualquer história, o script chama `conferirContexto`: não caiu em `/login`, está no caminho esperado, e o e-mail da conta de teste aparece na tela quando a história é da área logada. Sem isso, o resultado é **`bloqueado`**, nunca "falhou". Vale também depois de recarregar. A trilha guarda o resultado da conferência junto de cada captura.

Aba parada, tela em branco e skeleton eterno: antes de aprovar ou reprovar, confirme que há **texto de conteúdo** na tela (não só o esqueleto) e que a captura não está em branco.

## (d) Detector de travamento

**A mesma ação repetida 3 vezes sem mudança de estado** faz o agente **mudar de abordagem** (outro caminho, outro seletor, outra tela) **ou parar**. Nunca uma quarta vez. Precisão: o `agir()` do `qa-lib.mjs` lança `Travou` na **3ª execução seguida** da mesma ação em que a assinatura não mudou (a 1ª e a 2ª passam). A assinatura enxerga URL, texto, `aria-pressed/expanded/checked/selected/current`, a classe `dark` do `<html>`, o valor dos campos e o elemento com foco; alternar o tema 3 vezes **não** é travamento.

Parar significa: `nao_conseguiu` (se a pessoa também não acharia saída) ou `bloqueado` (se for limite da automação), com a descrição do que foi tentado.

Exceção: o perfil impaciente clica de novo de propósito. Ele usa `cliqueDuplo` (dblclick real) e `cliquesEmSequencia` (cliques reais) dentro de **uma** ação de `agir()` (os cliques ficam em `cliques` na trilha); a regra das 3 repetições vale entre ações, não dentro dela. Ele confere quantos registros nasceram. `cliquesNoMesmoTick` (N `el.click()` no mesmo tick) é só sonda sintética explícita e não prova defeito: duplicidade só vale se reproduzir com clique real.

## (e) Classificar cada achado

| Classe | O que é | O que fazer |
|---|---|---|
| **corrigível** | Defeito real com causa no código ou na spec, dentro do escopo | Vai para o relatório com gravidade, vira ticket |
| **trade-off** | Comportamento escolhido de propósito: registrado no `AGENTS.md` do projeto, na spec, ou limite conhecido da plataforma | Aparece no relatório como trade-off, citando onde está registrado; **não é defeito** |
| **falso positivo** | Erro da automação ou do agente (seletor errado, sessão perdida, tela em carregamento julgada cedo, limite do navegador sob automação) | Fica no relatório numa seção própria, com o motivo, e **volta como contexto para a próxima rodada** para o agente não repetir |

Na dúvida entre corrigível e falso positivo, o achado é **"a verificar"** (trava a), não corrigível.

Classes extras de `Esquemas.md`: `limite_da_conferencia` (a automação não consegue provar: "voltar outro dia"), `defeito_do_plugin` (o plugin errou) e `cobertura_ausente` (falta teste). Nenhuma é falha do app.

## Precedência: o AGENTS.md do projeto vence o plugin

Em qualquer conflito entre este plugin e o `AGENTS.md` do projeto, vale o `AGENTS.md`. Decisão deliberada registrada lá **não é defeito**: se o agente achar que "falta rate limit na escrita logada", e o `AGENTS.md` diz que a escrita logada não usa `isRateLimited` de propósito, o achado é trade-off, com o trecho citado. O mesmo para regra de tela, de nomes acessíveis e de comandos (`npm run e2e` e não outro). O /qa lê o `AGENTS.md` **antes** de testar (Fase 0) e o orquestrador repassa as decisões aos outros agentes.

O que o plugin não pode: mudar o `AGENTS.md`, o código do app, a configuração do Playwright do projeto ou o `package.json`.
