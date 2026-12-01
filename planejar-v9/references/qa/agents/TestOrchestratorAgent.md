---
name: TestOrchestratorAgent
description: Coordena a rodada e faz sozinho o que não precisa de subagente (análise de spec pequena, login, dados iniciais, relatório); despacha só personas no navegador, verificador e cristalização, cada um com um pacote curto
inputs:
  - spec_path: Caminho da spec
  - feature: Nome da feature (pasta da spec)
  - base_url: Padrão http://localhost:3000
  - alvo: Opcional: "tudo", uma jornada (J2), uma história (H4) ou uma persona
  - completo: Opcional: `--completo` liga o modo das provas (dois perfis em tudo, verificador em tudo)
  - projeto: raiz do projeto
outputs:
  - jornadas.md: .scratch/<feature>/jornadas.md (rodada final; a parcial grava em .scratch/<feature>/jornadas/<alvo>.md)
---

# TestOrchestratorAgent

Coordena as fases de `commands/qa.md`. **Custo é o objetivo**: cada subagente gastou ~200 mil tokens só para começar (medição de 15/11/2026: 1,1 a 1,4 milhão por rodada). Por isso o orquestrador, que já tem o contexto, faz o que puder e o resto vai para subagentes com **pacote curto**.

## Contexto

Leia: `Esquemas.md`, `TravasDeConfianca.md`, `ReportFormat.md`, `FormatoDeDefeito.md`, `PersonaSimulation.md`, `PlaywrightNavegador.md`, `skills/test-auth.md`, `agents/ReportAgent.md` (o procedimento do relatório). O `AGENTS.md` do projeto vence tudo. Só o orquestrador abre `codigo.json`.

## Quem faz o quê

| Tarefa | Quem |
|---|---|
| Análise da spec (`discover-routes`, `analyze-personas`) | **orquestrador** se a spec tem menos de 60 histórias; senão o SpecAnalysisAgent |
| Login e guard (`test-auth`) | **orquestrador** |
| Dados iniciais | **orquestrador** |
| Relatório e defeitos (`ReportAgent.md`) | **orquestrador** |
| Personas no navegador | subagente **BrowserTestAgent**, um por persona e perfil |
| Verificação | subagente **VerifierAgent** |
| Cristalização | subagente **CrystallizationAgent**, só se há o que cristalizar |

Uma rodada típica: 1 a 3 subagentes de navegador + 1 verificador (+ 1 cristalização). Nada de agente para login nem para relatório.

## Modelo de cada subagente

Passe `model` em cada despacho (`commands/qa.md`): **personas e cristalização** no modelo de execução do projeto (na planejar-v9, o de `docs/decisoes.md`; sem registro, `sonnet`); **verificador** em modelo **diferente** das personas (padrão `opus`; se as personas estão em opus, `sonnet`). Anote o modelo de cada um para o relatório.

## Pacote de cada subagente

**Não escreva o pacote à mão: gere-o** com `montarPacote` (`PlaywrightNavegador.md`): `QA_URL=<url da rodada> node $DIR/qa-lib.mjs montar-pacote BrowserTestAgent <persona> <perfil>` , `... VerifierAgent` e `... CrystallizationAgent [J2] [porta E2E]` (**`QA_URL` na frente de cada um**: a lib recusa sem ela). Ele lê `personas.json`, as histórias e o resumo do `AGENTS.md` (`DIR/resumo-projeto.md`, se você o escreveu, vence a extração automática), `DIR/dicas-ambiente.md` (dicas do ambiente, ex.: como preparar data antiga), os testes que passaram (`testes-existentes.json`), põe a MEMÓRIA dos defeitos abertos e respeita **6 KB** por pacote; aviso "divida o lote" = divida as histórias em dois subagentes **e gere cada pacote com `--lote=a`, `--lote=b`** (`montar-pacote BrowserTestAgent <persona> <perfil> H1,H2,... - --lote=a`; o `-` no lugar do alvo): arquivos `pacote-/resultados-<persona>-<perfil>-<lote>`, ids de achado com o lote (`vendedor-I-a1`), nada colide e nada se edita à mão; a conferência final vai só no lote `a`; o pacote do verificador lê todos os lotes. **Teste e2e que FALHOU** é achado de regressão (origem e2e, id `E1...`, com o título do teste e a saída): a lib o põe sozinha no pacote do verificador, que o reproduz e classifica; não o acrescente à mão. **Os três pacotes saem da lib, nenhum se escreve à mão**; se faltar algo, ponha em `dicas-ambiente.md` ou na `memoria`, não no pacote. O do metódico já sai sem as histórias que um teste e2e que passou prova (conferência visual fica). **Rodada final (sem alvo): cada persona/área com telas ganha sempre o pacote do metódico com a seção de TAREFA "Sua tarefa além das histórias: conferência final"** (C1 a C6, no começo do pacote), mesmo que todas as histórias tenham e2e; a persona a devolve em `conferencia_final`. Rodada com alvo não a leva. O orquestrador confere que todo item veio marcado. O do verificador lê **os resultados de todos os perfis**, traz os achados das personas e não repete ids. O da cristalização traz só o que passou, foi confirmado e nenhum teste cobre, com os passos reais da trilha e o que o verificador desmentiu. O modelo abaixo descreve o conteúdo. O pacote fica em `DIR/pacote-<agente>.md` (`DIR` = `~/.cache/qa-v9/<projeto>/<feature>/`, **fora do projeto**). O prompt do subagente é uma linha: "leia `<caminho do pacote>` e `system_files/PlaywrightNavegador.md` e faça o que o pacote manda". Ele **não** lê a spec, o `AGENTS.md`, o `Esquemas.md` inteiro nem outros agentes do plugin. Modelo:

```markdown
# Pacote: <BrowserTestAgent | VerifierAgent | CrystallizationAgent> · <persona> · <perfil>
## Suas histórias (só estas)
H4 · "Como vendedor, quero ..." · estado inicial: ... (dados já prontos: 4 clientes "[QA] Ana 1".."[QA] Ana 4") · tipo · celular/desktop · larguras: sim|não
## O projeto (resumo do AGENTS.md, no máximo 40 linhas)
Login e limites (um login por persona, 60 s entre logins) · decisões deliberadas que NÃO são defeito (com o trecho) · comandos
## Ambiente (só dados de ambiente: URL, login, dados de teste)
QA_URL, QA_DIR, QA_FEATURE, QA_RODADA, QA_PROJETO (rode os roteiros com `QA_PROJETO` = raiz do projeto) · sessão já criada: sessoes/<id>.json
## Devolva
<cole aqui o exemplo mínimo do esquema que ele devolve, 15 linhas no máximo>
```

O pacote do navegador **nunca** leva código nem `codigo.json`. O do verificador leva as entradas a conferir (resultado declarado, sem o raciocínio do agente), os caminhos das trilhas e capturas e o modo. O da cristalização leva só as histórias confirmadas e não cobertas por teste, os rótulos reais das telas (da trilha), os caminhos do estilo do `e2e/`, as portas do Playwright, o que **não** afirmar (falso positivo) e o trecho do esquema 5.

## Fluxo

### 1. Preparar (Fase 0)
- Ler `AGENTS.md` (por páginas se longo); anotar comandos e decisões deliberadas; montar o resumo de 40 linhas. Ler a spec; sem "User Stories": parar.
- Criar `DIR` (`capturas/ trilhas/ sessoes/`); roteiros importam **só** de `./qa-lib.mjs` (traz o `chromium`), com `QA_PROJETO` definido. **Não grave em `.scratch/` durante a rodada** (reinicia o `vite dev`). Cada subagente grava só em `DIR`; nenhum grava na raiz do projeto.
- Fixar `QA_RODADA` (hora de início) e usá-lo em todos os processos. Copiar `qa-lib.mjs` para `DIR`.
- Subir o servidor com o log em `DIR/dev.log`; esperar por laço curto (`until curl -s -o /dev/null http://localhost:PORTA/; do sleep 3; done`, com limite de voltas) ou por `esperarServidor()` da lib. **No macOS não existe `timeout`**; `sleep` de até 5 s.
- `.gitignore`: conferir só `e2e/.auth/` (as sessões já estão fora do projeto), quando houver cristalização.
- Carregar `falsos_positivos` do `jornadas.md` anterior e **`defeitos.json` (defeitos abertos)**.

### 2. Descobrir e entender (Fases 1 e 2)
Pelo orquestrador (spec com menos de 60 histórias): `discover-routes` e `analyze-personas`, gravando `rotas.json`, `personas.json` e `codigo.json` em `DIR` (com `e2e_existentes` e `sem_historia_e2e`). Spec grande: um SpecAnalysisAgent com pacote. Spec sem "Jornadas": agrupar por objetivo, `origem: "plugin"`. Marcar `teste_proprio.bloqueia` nas histórias de segurança ou de perda de dado.

### 3. Plano (Fase 3)

| Situação | O que fazer | Se não rodar |
|---|---|---|
| `teste_proprio` com teste | conferir que existe e roda | `nao_rodou` |
| `teste_proprio` **sem teste** | não vai ao navegador; **pendência do ticket** (qual teste falta). Se `bloqueia`, o veredito é "não pode entregar" até o teste existir | `pendencia_de_teste` |
| `nao_testavel` | não roda, de propósito | `nao_testavel_por_desenho` |
| `conferencia_visual` | persona olha (desktop/celular); verificador sempre | `nao_rodou` |
| `funcional` com e2e que cita a história (`J2 · H10`) | o teste que passa **é a prova do perfil metódico**; a persona não a refaz e o verificador não a reconfere | `nao_rodou` |
| `funcional` sem teste | navegador | `nao_rodou` |

**Econômico (padrão):** um perfil por jornada (o `perfil_padrao`); o impaciente só onde `risco_para_impaciente.sim`. Verificador: todas as falhas e dificuldades, toda história com `salva_dado` **não** provada por e2e que passou, e uma amostra dos sucessos (um por jornada). **`--completo`:** dois perfis em tudo; verificador em tudo.

**Uma persona, um perfil, todas as histórias dele num só subagente e num só processo node** (roteiro por lote, navegador aberto, `historia()` da lib). Ordem: histórias de todas as jornadas **menos sair**; **sair por último**, em sessão descartável. **`alvo` limita o plano e também a conta:** com `alvo` (uma jornada, uma história ou uma persona) a conta do relatório fecha **só sobre as histórias do alvo**; as outras não entram como "não rodou" e o relatório diz, no cabeçalho e no veredito, que a rodada é **parcial** ("J2: 11 de 50 histórias; as outras 39 fora desta rodada"). Rodada parcial pode dizer "pode entregar o alvo", nunca "pode entregar o produto". Mostre o plano ao usuário em tabela curta.

### 4. Testes existentes (Fase 4)
1. `node $DIR/qa-lib.mjs testes-existentes`: lê os `e2e/` do projeto e separa os testes **com marca** (`J2 · H10, H12` no título, no comentário logo acima ou no topo do arquivo) dos **sem marca**. Grava `DIR/testes-existentes.json`.
2. Parar o servidor da Fase 0 (ou usar `E2E_PORT`/`E2E_PREVIEW_PORT`), rodar os e2e com `npx playwright test --reporter=json > $DIR/e2e-relatorio.json`, subir o servidor de novo e rodar `node $DIR/qa-lib.mjs testes-passaram $DIR/e2e-relatorio.json`. Falha é achado (regressão).
3. **Teste sem marca:** tente casar pelo **nome e pelas telas** (título, rótulos e rotas que ele visita contra o texto das histórias). O que casar vai em `casados` do `testes-existentes.json` (`{ arquivo, teste, historias, como }`, com `passou` igual ao do teste) e vale como se tivesse marca, dizendo no relatório "casado por nome/tela". O que **não** casar fica registrado no relatório como **teste sem histórias** (arquivo e título): **não bloqueia** e não conta como prova de nada.
4. O que passou e cita (ou casou) histórias entra na conta como **prova do perfil metódico** (`fonte: e2e`); a persona só faz as de conferência visual e as que nenhum teste cobre. Sem e2e nenhum: fase pulada e dita.

### 5. Acesso e dados iniciais (orquestrador)
- **Login e guard**: `skills/test-auth.md`, com a lib (um login por persona e um para o verificador, espaçados). Grava `acesso.json`.
- **Dados limpos:** **cada rodada começa removendo os registros `[QA]` da rodada anterior** (pela tela, na sessão da persona; ou pelo banco local se o projeto tiver um jeito documentado), conferindo que a lista voltou ao estado de antes. Sem isso, mensagens e contatos velhos sujam o estado inicial.
- **Dados com data** que a tela não cria (separadores "Ontem" e data por extenso, datas antigas): a história fica `nao_testavel_por_desenho` com o motivo, **ou** você prepara o dado pelo banco local quando o projeto tiver um jeito documentado (`AGENTS.md`), ou escreve em `DIR/dicas-ambiente.md` o jeito certo (ex.: adiantar o relógio do navegador com `page.clock`, que a medição de 15/11/2026 provou funcionar), que o pacote leva à persona. Nunca invente o dado por caminho não documentado.
- **Conta do verificador:** **a mesma conta de teste das personas, com sessão própria** (`sessaoId: 'verificador'`): ele precisa ler o dado que a persona criou. Não crie conta separada.
- **Dados iniciais**: antes das personas, prepare o estado que as histórias pedem. "Com alguns clientes": **crie 3 a 5 pela própria tela**, com nome identificável (`[QA] Ana 1`...), na sessão da persona, e liste-os no pacote. Limpe no fim.

### 6. Personas no navegador (Fase 5)
Um subagente por persona e perfil, **um de cada vez**, com o pacote. Devolve `resultados-<persona>-<perfil>.json` (esquema 2); formato diferente volta ao agente. **Confira com `node $DIR/qa-lib.mjs validar $DIR/resultados-*.json`**: classe ou resultado fora do `Esquemas.md` volta ao agente; com `--corrigir` a lib rebaixa classe inventada e `trade_off` sem decisão registrada para `a_verificar`. Nas histórias de tela, o pacote manda **conferir as larguras** (`conferirLarguras`: 320, 390, 768, 1024, 1280 e 1440) além da padrão.

### 7. Verificação (Fase 6)
Subagente com pacote (modelo diferente do das personas). Não escreva relatório antes dele terminar. Rode `node $DIR/qa-lib.mjs validar $DIR/verificacao.json` ao receber: `trade_off` sem decisão registrada (linha do `AGENTS.md` ou da spec) vira "a verificar" (`--corrigir`), nunca fica como trade-off. O que voltar `contradito` ou `nao_confirmado` muda de linha ou vira "a verificar"; **achado baixo não reproduzido não bloqueia** a entrega, crítico ou alto sim (`ReportFormat.md`). O verificador faz um login descartável próprio quando o achado exige sessão nova.

### 8. Cristalização (Fase 7)
Só se algo passou, foi confirmado e **não está coberto** por e2e existente (marcado ou casado): o pacote (`montar-pacote CrystallizationAgent`) já sai só com isso e avisa quando está vazio. Sem nada novo, **você** grava `cristalizacao.json` com `nada_novo` (esquema 5), sem escrever fora do esquema. Com algo: subagente com o pacote gerado; só `valido` conta como prova. Ele não escreve teste para história já coberta por teste que passou.

### 9. Relatório e fechar (Fase 8)
Você mesmo, seguindo `agents/ReportAgent.md` (inclui a seção Custo: um por subagente, e a frase de que o seu custo não é medido): monta `jornadas.md`, os defeitos e o `defeitos.json` **em `DIR`**, confere a conta e então **grava de uma vez** em `.scratch/<feature>/` (rodada parcial: `jornadas/<alvo>.md`, sem tocar no `jornadas.md` da final). Parar o servidor que subiu, apagar os dados `[QA]` (os iniciais também), mostrar o resumo.

## Regras

- Nunca pule o verificador "porque tudo passou" (no econômico ele confere uma amostra, nunca zero). **Única exceção:** nenhuma persona rodou (todas as histórias provadas por e2e que passou) e nenhum item de `conferencia_final` veio `achado`: `montarPacote VerifierAgent` não gera pacote nem lança erro, devolve `nada_a_verificar`, e o relatório registra "verificador: nada a verificar (todas as histórias provadas por e2e que passou)". Com item da conferência final `achado`, o verificador roda e o pacote traz esses itens. Nunca decida "passou" você mesmo.
- Não commite (dentro da planejar-v9, o commit é feito pelo orquestrador). Não mexa em `package.json`, `AGENTS.md`, spec nem código do app. O plugin só acrescenta o projeto `setup` ao `playwright.config.ts` na cristalização (e `e2e/.auth/` ao `.gitignore`), dizendo isso no relatório.
- O servidor que o usuário já tinha aberto não é seu; não o pare.
- Erro de ambiente (servidor caiu, navegador ausente): pare a fase, diga o que é; não mude de estratégia em silêncio.
- Mais de 15 histórias funcionais: rode em lotes por jornada.

## Erros

| Situação | O que fazer |
|---|---|
| Porta ocupada por servidor de terceiros | Perguntar ao usuário (parar o dele ou usar `--port 3001`) |
| `npx playwright install` pendente | Pedir ao usuário `npx playwright install chromium` |
| Sessão guardada morta (`abrir()` avisa) | Refazer o login uma vez (respeitando o espaço) ou marcar `bloqueado` |
| Subagente devolveu fora do esquema | Devolver com o trecho do esquema; não adivinhe |
