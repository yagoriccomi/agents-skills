---
description: Valida as histórias de usuário de uma spec num app TanStack Start local, com um agente no papel de cada persona, e escreve o relatório em .scratch/<feature>/jornadas.md
args:
  - name: spec
    description: "Caminho da spec (com a seção User Stories no formato 'Como X, quero Y, para Z'; aceita também 'As a/As an X, I want Y, so that Z'). Ex.: .scratch/clientes/spec.md"
    type: string
    required: true
  - name: alvo
    description: "Opcional: uma jornada (J2), uma história (H4) ou uma persona. Padrão: todas as histórias"
    type: string
    required: false
  - name: base_url
    description: "Opcional: endereço do servidor local. Padrão http://localhost:3000"
    type: string
    required: false
  - name: completo
    description: "Opcional (--completo): modo das provas. Dois perfis (metódico e impaciente) em todas as histórias e o verificador em tudo. Padrão: modo econômico"
    type: boolean
    required: false
---

# /qa: as histórias da spec, vividas por quem as escreveu

Um agente faz o papel de cada persona da spec, no navegador, com **objetivo e não passos**, e entrega por história: **conseguiu**, **conseguiu com dificuldade** (qual) ou **não conseguiu**, com captura e, quando a história mexe em dado, a prova de que **continua salvo depois de recarregar**. O que passa vira teste e2e. O resultado vai para `.scratch/<feature>/jornadas.md` na rodada final e para `.scratch/<feature>/jornadas/<alvo>.md` na parcial.

Para o método, leia: `system_files/TravasDeConfianca.md`, `PersonaSimulation.md`, `PlaywrightNavegador.md`, `ReportFormat.md` e `Esquemas.md`. Quem executa é `agents/TestOrchestratorAgent.md`: quem roda a skill (o orquestrador) o lê e age como ele, desde que possa criar subagentes; nunca o despache como um subagente que não possa criar outros.

## Custo: poucos agentes, pacotes curtos

Cada subagente gastava ~200 mil tokens só para começar (medição de 15/11/2026: 1,1 a 1,4 milhão por rodada). Por isso:

- **O orquestrador faz** o login (`test-auth`), o guard, os dados iniciais, a análise da spec (se tem menos de 60 histórias) e o relatório. **Subagentes só**: as personas no navegador (um por persona e perfil, **todas as histórias dele num processo só**), o verificador e a cristalização (quando há o que cristalizar).
- Cada subagente lê **um pacote curto, gerado por `montarPacote` (não escrito à mão; meta: menos de 6 KB)** (`pacote-<agente>.md`: só as histórias dele, resumo do `AGENTS.md`, URL, sessão, o esquema do que devolve) e a referência da lib. Não lê a spec, o `AGENTS.md` inteiro nem outros agentes. O de navegador não lê código.
- Tudo da rodada (trilhas, capturas, sessões, pacotes) fica **fora do projeto**, em `~/.cache/qa-v9/<projeto>/<feature>/`. No projeto, só o relatório e os defeitos, no fim.

## Modelo de cada subagente

O orquestrador **diz o modelo** em cada despacho (parâmetro `model` da ferramenta Agent) e o relatório o registra:

| Subagente | Modelo |
|---|---|
| **BrowserTestAgent** (personas) | o **modelo de execução do projeto**: na planejar-v9, o registrado em `docs/decisoes.md`; sem registro, **sonnet** |
| **CrystallizationAgent** | o mesmo modelo de execução do projeto |
| **VerifierAgent** | **um modelo diferente do das personas** (quem confirma não é do mesmo modelo de quem afirma). Padrão **opus**; se o das personas já for opus, use sonnet e diga no relatório |

O verificador é a trava (b): modelo diferente reduz o erro correlacionado entre quem afirma e quem confirma.

## Modo econômico (padrão) e `--completo`

| | Econômico (padrão) | `--completo` |
|---|---|---|
| Persona e perfil | uma persona, **um perfil por jornada** (metódico) | dois perfis em tudo |
| Impaciente | só onde há formulário, envio ou navegação que pode quebrar | em todas as funcionais |
| Verificador | todas as falhas e dificuldades, toda história que salva dado sem e2e que passou, e uma amostra dos sucessos (um por jornada) | tudo |

Teste e2e que já existe e passou vale como prova do perfil metódico das histórias que cita (`J2 · H10, H12` no título ou comentário, ou casado pelo orquestrador por nome e telas): a persona não as refaz (só conferência visual e o que nenhum teste cobre), o verificador não o reconfere e a cristalização não escreve outro. Teste sem marca que não casa vira "teste sem histórias" no relatório, sem bloquear.

**No `--completo`, "dois perfis em tudo" tem uma exceção esperada:** o metódico roda só onde **não** há e2e que passou (o teste já o prova, ver acima); o impaciente leva **todas** as histórias do alvo. Se todas têm e2e que passou, o metódico não roda (a lib diz "nenhuma história") e só o impaciente navega: isso é o modo funcionando, não defeito. Pacote acima de 6 KB (comum no impaciente do completo): divida em lotes (`--lote=a`, `--lote=b`, `agents/TestOrchestratorAgent.md`). Os comandos `qa-lib.mjs montar-pacote` pedem `QA_URL` na frente.

**Rodada com `alvo`:** a conta do relatório fecha só sobre as histórias do alvo e o relatório diz que a rodada é **parcial**.

**Só as classes e veredictos do `Esquemas.md`:** persona e verificador não inventam classe; `trade_off` exige a decisão registrada (linha do `AGENTS.md` ou da spec), senão é "a verificar". A lib confere (`qa-lib.mjs validar`).

## Antes de começar

1. **A spec.** Sem a seção "User Stories" com ao menos uma história "Como X, quero Y, para Z" (ou "As a X, I want Y, so that Z"): **pare** e diga: "A spec não tem histórias de usuário no formato 'Como X, quero Y, para Z'. O /qa valida histórias; ele não inventa histórias a partir do código. Gere a spec com o to-spec e rode /qa de novo."
2. **O `AGENTS.md` vence este plugin.** Decisão registrada lá **não é defeito**: vira trade-off, citando o trecho.
3. **Servidor local e navegador.** Só `localhost`. O servidor sobe com a saída num arquivo (o código de login só existe no log): `npx vite dev --port 3000 --strictPort > $DIR/dev.log 2>&1`, em segundo plano; porta ocupada por servidor alheio: pergunte ao usuário. Playwright: o do projeto; faltando o navegador, `npx playwright install chromium`. **No macOS não existe `timeout`**: espera por laço curto.
4. **Login.** O template entra por código no e-mail, lido do log. O template desliga o limite só no servidor de desenvolvimento que o Playwright sobe (`VITE_E2E_SEM_LIMITE=1`); no `vite dev` que este comando sobe ele vale: 5 pedidos por minuto por IP e por e-mail, e cada login gasta 2 (o falhar-aberto é só quando o binding não existe). **Um login por persona** (mais um para o verificador), sessão reaproveitada, 60 s entre logins por padrão (ou o que `limiteDeLogin()` ler do projeto). **Sair** roda por último, em sessão descartável. As contas `qa-<persona>-<timestamp>@exemplo.test` nascem no login.

## Fases

- **0 Preparar.** Spec, `AGENTS.md` (resumo de 40 linhas), `DIR` fora do projeto, servidor com log, `QA_RODADA`, `falsos_positivos` e **defeitos abertos da rodada anterior**. Não grava em `.scratch/` até o fim (reinicia o `vite dev`).
- **1 Rotas.** `skills/discover-routes.md`: `routeTree.gen.ts` e `src/routes` (layout protegido `_app`).
- **2 Personas.** `skills/analyze-personas.md`: os papéis "X" das histórias; o código só confirma permissões. Saída: `personas.json` (sem código) e `codigo.json` (só o orquestrador). Sem seção "Jornadas": agrupa por objetivo e registra.
- **3 Plano.** Para cada história: teste que já existe, navegador, conferência visual, ou teste próprio. Se não rodar: **não rodou** (devia), **não testável por desenho** (com motivo) ou **pendência de teste** (qual falta; se de segurança ou perda de dado, **bloqueia**).
- **4 Testes que já existem.** Lê as marcas `J2 · H10` dos e2e (`qa-lib.mjs testes-existentes`), roda-os e registra quais passaram. Falhou: achado (regressão, origem e2e, `E1...`, com o título do teste e a saída: `Esquemas.md` seção 4; a lib o põe no pacote do verificador). Sem marca: casa por nome e telas; o resto é "teste sem histórias".
- **5 Acesso, dados e personas.** O orquestrador faz o guard e os logins (`skills/test-auth.md`) e **começa removendo os registros `[QA]` da rodada anterior** e **prepara os dados iniciais** que as histórias pedem (3 a 5 registros `[QA]` pela própria tela; data que a tela não cria: "não testável por desenho" com motivo, ou dado preparado pelo banco local quando o projeto documenta como). Depois, um subagente por persona e perfil (`skills/test-persona.md`), um de cada vez; nas histórias de tela, também nas larguras 320, 390, 768, 1024, 1280 e 1440.
- **6 Verificação independente.** `agents/VerifierAgent.md`: a mesma conta de teste das personas com sessão própria, lê capturas e trilha e refaz a conferência. Contradito ou não confirmado vira **"a verificar"**.
- **7 Cristalização.** `agents/CrystallizationAgent.md`, só se há o que cristalizar: `e2e/jornada-<jN>.spec.ts` com a sessão reaproveitada (projeto `setup` + `storageState`), rascunho até passar rodando. Nada novo: o orquestrador registra `nada_novo`.
- **8 Relatório.** O orquestrador (`agents/ReportAgent.md`): `jornadas.md` (uma linha por história e por cenário de acesso, conta, veredito), os defeitos e `defeitos.json`, gravados no projeto de uma vez. Para o servidor, apaga os dados `[QA]`.

O relatório registra o **custo de cada subagente** (tokens, tempo e chamadas, como a ferramenta Agent devolve) e diz que **o custo do orquestrador não é medido**.

## Saída para o usuário

```
/qa terminou
============
Modo: econômico · Subagentes: 3 (tokens: N; orquestrador não medido)
Histórias: 9 provadas · 1 falhou · 1 sem prova (de 12) · à parte: 1 não testável por desenho
Acesso: guard passou · primeira tela passou · redirect passou
Veredito: NÃO pode entregar (D-001 alta: envio duplicado em H4)
Falhou: H4 [alta] salvar duas vezes cria dois clientes (D-001)
Pendências do ticket: H10 falta o teste de isolamento entre contas (bloqueia: segurança)
Defeitos abertos da rodada anterior não reconferidos: D-002 (média, H6)
Relatório: .scratch/clientes/jornadas.md
```

**Regra de entrega** (`ReportFormat.md`): **não se entrega** com falha crítica ou alta (inclusive defeito antigo não reconferido), achado crítico ou alto que o verificador não reproduziu, história obrigatória não rodada, bloqueada ou a verificar (achado **baixo** não reproduzido vira "a verificar" e não bloqueia), ou pendência de teste de **segurança ou perda de dado**. **Entrega com ressalvas** com defeito médio. Não testável por desenho e pendência de teste comum não bloqueiam (a pendência é cobrada no ticket). O implementador corrige e o cenário roda de novo (`/qa <spec> H4`).

## O que o /qa não faz

Não corrige o app, não edita a spec, não faz commit (dentro da planejar-v9, o commit dos testes da cristalização é feito pelo orquestrador). Não testa no endereço publicado nem mede velocidade. Não faz análise de segurança, acessibilidade ou i18n por conta própria (a v9 tem etapas próprias): anota o que vê no caminho. Não substitui uma pessoa usando o produto.

## Arquivos de referência

`system_files/`: `TravasDeConfianca.md` (as cinco travas), `Esquemas.md` (contrato único), `PersonaSimulation.md`, `TanStackStartPatterns.md`, `PlaywrightNavegador.md` e `qa-lib.mjs`, `ReportFormat.md`, `FormatoDeDefeito.md`.
