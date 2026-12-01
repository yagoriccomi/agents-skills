# Esquemas: o contrato entre as peças

Um arquivo só. **Todo agente e o `qa-lib.mjs` usam estes formatos e nenhum outro.** Campo que não está aqui não existe: não invente. Precisa de um campo novo? Mude **este arquivo** primeiro, na mesma alteração que o usa. Quem **lê o arquivo inteiro é o orquestrador**: os subagentes recebem, no pacote (`agents/TestOrchestratorAgent.md`), só o trecho que devolvem.

Valores sem acento (`nao_conseguiu`), para servirem de chave. No relatório voltam a ser português.

Onde ficam: tudo da rodada (trilhas, capturas, sessões, pacotes, resultados, roteiros) em **`~/.cache/qa-v9/<projeto>/<feature>/`** (`DIR` da lib), **fora do projeto**. No projeto, só no fim e de uma vez: `.scratch/<feature>/jornadas.md` (rodada final) ou `.scratch/<feature>/jornadas/<alvo>.md` (rodada parcial), `defeitos/D-NNN.md` e `defeitos.json`.

| Arquivo (em `DIR`) | Escreve | Lê |
|---|---|---|
| `personas.json` (1), `codigo.json` (1b) | orquestrador (ou SpecAnalysisAgent, spec grande) | `codigo.json` só o orquestrador |
| `acesso.json` (7) | orquestrador | relatório |
| `pacote-<agente>.md` | `montarPacote` da lib (nunca à mão); os três: BrowserTestAgent, VerifierAgent, CrystallizationAgent | o subagente dono dele |
| `testes-existentes.json` (9) | lib (`testes-existentes`, `testes-passaram`); o orquestrador acrescenta `casados` | `montarPacote`, relatório |
| `dicas-ambiente.md` | orquestrador (texto livre, uma dica por linha) | pacotes da persona, do verificador e da cristalização |
| `resultados-<persona>-<perfil>.json` (2) | BrowserTestAgent | VerifierAgent, relatório |
| `trilhas/<persona>-<perfil>.jsonl` (3) | `qa-lib.mjs` | VerifierAgent |
| `verificacao.json` (4) | VerifierAgent | relatório, CrystallizationAgent |
| `cristalizacao.json` (5) | CrystallizationAgent, ou o orquestrador quando não há o que cristalizar | relatório |
| `defeitos.json` (8), em `.scratch/<feature>/` | orquestrador (relatório) | rodada seguinte |

## 1. `personas.json`

**Sem referência de código** (nada de `arquivo:linha`); elas vão em `codigo.json`.

```json
{
  "spec": ".scratch/clientes/spec.md", "feature": "clientes",
  "agrupamento": { "origem": "spec", "motivo": "A spec tem a seção Jornadas." },
  "jornadas": { "J1": { "titulo": "Primeiro uso", "origem": "spec", "historias": ["H1", "H4"] } },
  "personas": [{
    "id": "vendedor", "papel": "vendedor", "contexto": "usa todo dia, no computador e às vezes no celular",
    "perfil_padrao": "metodico", "conta_de_teste": { "email": "qa-vendedor-1731660000@exemplo.test" },
    "historias": [{
      "id": "H4", "texto": "Como vendedor, quero adicionar um cliente, para começar a acompanhá-lo.",
      "para": "começar a acompanhá-lo", "jornadas": ["J1"], "estado_inicial": "logado, com alguns clientes",
      "viewport": "desktop", "tipo": "funcional", "salva_dado": true,
      "risco_para_impaciente": { "sim": true, "motivo": "formulário com envio" },
      "nao_testavel": null, "teste_proprio": null, "implementada": "sim"
    }]
  }],
  "divergencias": [{ "historia": "H7", "texto": "A spec manda X; a tela mostra Y." }],
  "decisoes_do_projeto": [{ "texto": "escrita logada sem rate limit, de propósito", "onde": "AGENTS.md:103" }]
}
```

- `agrupamento.origem` e `jornadas.<Jn>.origem`: `spec` ou `plugin` (agrupou por objetivo; `motivo` diz o critério). O relatório registra quando `plugin`.
- `personas[].id`: slug do papel; **é a chave** de sessão, trilha e captura. `conta_de_teste.email`: já resolvido (`qa-<id>-<timestamp>@exemplo.test`).
- `perfil_padrao`: `metodico` (padrão), `explorador`, `confuso`. O impaciente roda só onde `risco_para_impaciente.sim`.
- `historias[].id`: `H` + o número da spec. `jornadas`: **lista**, pode ser **vazia** (história fora de qualquer jornada: teste próprio, conferência visual; o relatório a lista como "sem jornada").
- `tipo`: `funcional` | `conferencia_visual` | `teste_proprio` | `nao_testavel`.
  - `teste_proprio` = `{ "existe": bool, "arquivo": "src/x.test.ts"|null, "bloqueia": bool }`; `bloqueia: true` quando a história é de **segurança** (isolamento, permissão, login) ou de **perda de dado**. Outros tipos: `null`.
  - `nao_testavel` = `{ "motivo": "depende de salvar" }`; outros tipos: `null`.
- `salva_dado`: cria, altera ou apaga dado. `risco_para_impaciente`: `{ sim, motivo }`. `implementada`: `sim` | `nao_encontrada` | `desconhecido`. `viewport`: `desktop` | `celular`.
- `estado_inicial` que pede dados ("com alguns clientes"): o **orquestrador prepara** antes das personas (orquestrador, "Dados iniciais").

### 1b. `codigo.json` (só o orquestrador)

```json
{
  "permissoes_no_codigo": [{ "persona": "vendedor", "regra": "protegida por _app", "onde": "src/routes/_app.tsx:25" }],
  "telas": [{ "historia": "H4", "rota": "/app/clientes", "onde": "src/routes/_app/app/clientes.tsx" }],
  "divergencias_com_codigo": [{ "historia": "H7", "onde": "src/x.ts:10", "texto": "..." }],
  "e2e_existentes": [{ "arquivo": "e2e/jornada-j2.spec.ts", "jornadas": ["J2"], "historias": ["H2", "H6"] }],
  "sem_historia_e2e": ["H10"]
}
```

`e2e_existentes`: testes do projeto que citam jornadas ou histórias. `sem_historia_e2e`: histórias `funcional` que nenhum teste cobre.

## 2. Resultado por história (`resultados-<persona>-<perfil>[-<lote>].json`)

```json
{
  "persona": "vendedor", "perfil": "metodico", "lote": null, "rodada": "<QA_RODADA>",
  "conferencia_final": [{ "item": "C3", "estado": "achado", "achados": ["vendedor-M1"], "nota": "foco some no modal" }],
  "historias": [{
    "id": "H4", "resultado": "conseguiu_com_dificuldade",
    "dificuldade": "clicou em Salvar duas vezes porque nada indicava que salvava", "motivo": null,
    "captura": "capturas/vendedor-h4-lista.png", "apareceu": "Carla Souza · carla@x.com · Ativo",
    "depois_de_recarregar": "o cliente continua na lista (1 linha)",
    "assercoes": [{ "descricao": "1 linha com o e-mail", "esperado": 1, "obtido": 1, "ok": true }],
    "achados_de_acabamento": [{ "descricao": "alvo de toque", "esperado": ">= 44px", "obtido": "36x36px", "medida": "area clicavel", "ok": false }],
    "contexto_ok": true, "travou": false, "achados": ["vendedor-M1"]
  }],
  "achados": [{
    "id": "vendedor-M1", "titulo": "alvo de toque de 36 px", "historias": ["H4"], "gravidade": "baixa",
    "classe": "a_verificar", "decisao_do_projeto": null, "descricao": "o que a pessoa viu, em uma ou duas frases", "captura": "capturas/vendedor-h4-toque.png"
  }]
}
```

`assercoes[]` e `achados_de_acabamento[]` são os objetos que `asserir()` e `asserirAcabamento()` da lib devolvem: copie-os. **Asserção de acabamento** (tamanho de alvo, cor, espaçamento) **nunca** vai em `assercoes` nem faz a história virar `cumprida_assercao_falhou`: vira achado à parte, com a medida usada. Alvo de toque: área clicável real (`alvoDeToque`: inclui `::after` e padding).

**Id de achado único entre personas e perfis: `<persona>-<perfil><n>`** (persona = o `id` de `personas[]`; perfil `M` metódico, `I` impaciente, `E` explorador, `C` confuso): `dono-M1`, `cliente-M1`, `vendedor-I1`. **Pacote dividido em lotes** (a lib avisa "divida o lote"): `montar-pacote ... --lote=a`, `--lote=b`; o arquivo vira `resultados-<persona>-<perfil>-<lote>.json`, o resultado leva `"lote": "a"` e o id de achado leva o lote (`vendedor-I-a1`, `vendedor-I-b1`), então dois lotes da mesma persona e perfil não colidem e ninguém edita o pacote à mão. Sem lote, nada muda. O verificador usa `V1...` (sem persona). O mesmo id vai em `achados[]` do resultado e em `historias[].achados`; `qa-lib.mjs validar` rejeita id sem o prefixo da persona.

**`conferencia_final`** (só na rodada final, sem alvo; o pacote a pede como TAREFA no começo): um objeto por item da conferência do fim (`C1` telas/menus/modais/abaixo da dobra, `C2` estados, `C3` teclado, `C4` conteúdo extremo, `C5` histórias de conferência visual, `C6` celular): `{ item, estado: feito | achado | nao_aplicavel, achados?: [ids], nota? }`. `achado` cita os ids; `nao_aplicavel` exige `nota` com o motivo.

`resultado` (decide a linha da história):

| Valor | Quando |
|---|---|
| `conseguiu` | chegou ao objetivo, com prova, todas as `assercoes` `ok` |
| `conseguiu_com_dificuldade` | chegou, tropeçou; `dificuldade` diz **qual** (obrigatório) |
| `cumprida_assercao_falhou` | chegou, mas uma `assercao` (não de acabamento) falhou; `motivo` diz qual e por quê. O agente não altera a asserção; o verificador decide |
| `nao_conseguiu` | não chegou, ou chegou ao resultado errado |
| `bloqueado` | não deu para julgar: login, sessão morta, servidor. `motivo` obrigatório |
| `nao_testavel_por_desenho` | não julgável nesta rodada por desenho; `motivo` obrigatório; não bloqueia |
| `defeito_do_plugin` | falhou o plugin (lib, esquema, instrução), não o app; `motivo` obrigatório |

Achado: `gravidade` `critica`|`alta`|`media`|`baixa`; `classe` (proposta do agente, o verificador confirma): `corrigivel` | `trade_off` | `falso_positivo` | `a_verificar` | `limite_da_conferencia` | `defeito_do_plugin` | `cobertura_ausente`. **Nenhuma outra** ("acabamento", "usabilidade" e afins não existem; acabamento vai em `achados_de_acabamento`). **`trade_off` exige `decisao_do_projeto`** (a linha do `AGENTS.md` ou da spec que registra a decisão, ex.: `AGENTS.md:103`); sem ela a classe é `a_verificar`. `qa-lib.mjs validar` confere isto ao gravar (`--corrigir` rebaixa). O mesmo vale para `resultado` e `veredito`: só os valores das tabelas.

**Marca nos testes e2e do projeto:** `J2 · H10, H12` no título do `test(...)`, num comentário logo acima ou no comentário do topo do arquivo. É ela que a lib lê (`testes-existentes`) para saber que história o teste prova.

## 3. Trilha (`trilhas/<persona>-<perfil>.jsonl`)

Uma linha JSON por evento, escrita **pela lib**; o agente não escreve linha à mão. A trilha guarda **todas as execuções da rodada** (cada processo acrescenta). Campos comuns: `t`, `rodada` (a rodada inteira, `QA_RODADA`), `execucao` (este processo node). Roteiros temporários **não se apagam até o fim da rodada**.

| `tipo` | Campos |
|---|---|
| `acao` | `acao`, `url`, `mudou`, `cliques`?, `sintetico`? (`true` só com `sondaSintetica`), `erro`? |
| `asserir` | `descricao`, `ok`, `esperado`?, `obtido`?, `acabamento`? |
| `observacao` | `texto` |
| `login` | `etapa` (`pedir_codigo` ou `entrar`), `url`, `ok`, `erro`? |
| `sessao` | `evento` (`reaproveitada`, `morta`, `nova`, `descartavel`), `motivo`? |
| `historia` | `evento` (`inicio`, `fim`, `erro`), `id`, `ok`?, `travou`?, `erro`? |
| `largura` | `historia`, `largura`, `ok`, `corteDaPagina`, `culpados`, `cortados`, `cobrem`, `dividem`, `captura`? |

## 4. Veredito do verificador (`verificacao.json`)

```json
{
  "rodada": "<QA_RODADA>", "modo": "economico",
  "entradas": [{
    "persona": "vendedor", "perfil": "impaciente", "historia": "H4",
    "declarado": "conseguiu_com_dificuldade", "veredito": "confirmado", "resultado_final": "conseguiu_com_dificuldade",
    "motivo": "1 linha após recarregar; dois cliques sem mudança na trilha",
    "refez": { "o_que": "recarregou /app/clientes e contou linhas", "obtido": 1 }
  }],
  "achados": [{ "id": "vendedor-I1", "classe": "corrigivel", "gravidade": "media", "decisao_do_projeto": null, "motivo": "reproduzido em contexto limpo", "captura": "capturas/verificador-h4-medida.png" }]
}
```

`veredito`:
- `confirmado`: `resultado_final` = `declarado`.
- `confirmado_app_falhou`: a asserção estava certa e **o app errou** (`cumprida_assercao_falhou` confirmada); `resultado_final` é `nao_conseguiu` ou `conseguiu_com_dificuldade`, com o achado. Não é `contradito`: o agente não errou.
- `contradito`: `resultado_final` muda; `motivo` diz o que o outro agente errou. Dois perfis divergentes: registre o `resultado_final` de cada um; a história vale o **pior**.
- `nao_confirmado`: nem confirma nem contradiz; vai para "a verificar", não conta como provada.
- `nao_amostrado`: sucesso limpo fora da amostra (modo econômico); vale o declarado e o relatório diz "sem conferência".

`refez`: objeto quando o verificador refez a conferência (`login_novo: true` quando precisou de um login descartável próprio para reproduzir); **`null` quando não houve** (só leu trilha e captura). Com `refez: null` o `motivo` diz "só leitura" e o relatório escreve **"confirmado por leitura, sem reconferência"**; isso basta para sucesso limpo, **não** para falha nem para história que salva dado (essas pedem `refez`, senão `nao_confirmado`).

Entradas que não vêm de agente de navegador (login, guard, teste próprio, **e2e que passou**): `perfil: null`, `fonte`: `"acesso"` | `"e2e"` | `"teste_proprio"` e, para e2e, `teste`: `"e2e/jornada-j2.spec.ts"`. **Teste que passou vale como prova do perfil metódico** das histórias que cita, e o verificador **não o reconfere** (`confirmado`, `refez: null`, `motivo: "e2e passou nesta rodada"`).

`achados[].id`: o do resultado (`dono-M1`, `vendedor-I1`, `vendedor-I-a1`), `V1...` se é do verificador ou `E1...` se é **regressão de e2e** (abaixo).

**Achado de origem e2e (regressão):** teste e2e que **falhou** na rodada (`passou: false` em `testes-existentes.json`) é achado do orquestrador, não de persona: `{ "id": "E1", "origem": "e2e", "arquivo": "e2e/jornada-j2.spec.ts", "teste": "J2 · H10: registra com Enter", "historias": ["H10"], "saida": "<erro do Playwright, até 600 caracteres>", "gravidade": "alta", "classe": "corrigivel" }`. A lib o monta (`regressoesE2e()`), numera `E1, E2...` na ordem do arquivo e o põe no pacote do verificador na seção "Regressões"; o verificador reproduz rodando o teste e devolve o achado em `achados[]` com o mesmo id, classe e gravidade finais. Persona e achado de persona não usam `origem` (ausente = persona). Com teste que falhou, o verificador roda mesmo que todas as histórias tenham e2e. `captura`: a da própria medição (obrigatória para achado criado por ele). `classe`: as de `resultados`. `modo`: `economico` | `completo`.

## 5. `cristalizacao.json`

```json
{
  "jornadas": [{ "jornada": "J2", "arquivo": "e2e/jornada-j2.spec.ts", "historias": ["H2", "H6"], "estado": "valido", "execucoes": 2, "sessao": "storageState" }],
  "nao_cristalizado": [{ "historia": "H11", "motivo": "conferência visual (celular)" }],
  "nada_novo": null
}
```

`estado`: `valido` | `rascunho` | `rascunho_que_falhou`; só `valido` conta como prova. `sessao`: `storageState` (projeto `setup`) ou `serial` (um único arquivo). **Nada novo para cristalizar** (os e2e existentes já cobrem o que passou): o orquestrador escreve `"jornadas": []` e `"nada_novo": { "motivo": "...", "cobertos_por": ["e2e/jornada-j2.spec.ts"] }`, neste formato e em nenhum outro.

## 6. Estado final de cada história (o que o relatório conta)

| Estado | Grupo na conta | Bloqueia a entrega? |
|---|---|---|
| `passou`, `passou_com_dificuldade` | provada | não |
| `falhou` | falhou | **sim** se crítica ou alta; média vira ressalva |
| `bloqueado`, `nao_rodou`, `a_verificar` | sem prova | **sim** |
| `nao_testavel_por_desenho` | à parte | não |
| `pendencia_de_teste` | à parte | **não**, salvo `teste_proprio.bloqueia: true` (segurança ou perda de dado): então **sim**, até o teste existir. Sempre cobrada no ticket |

`nao_rodou` (devia ter rodado) e `nao_testavel_por_desenho` (decidido, com motivo) nunca se misturam.

## 7. `acesso.json` (guard, login, primeira tela)

```json
{
  "guard": { "resultado": "passou", "captura": "capturas/acesso-guard.png" },
  "logins": [{ "persona": "vendedor", "resultado": "passou", "sessao": "sessoes/vendedor.json", "reaproveitou": false, "primeira_tela": "capturas/acesso-primeira-tela.png" }],
  "redirect": { "pedido": "/login?redirect=/app/clientes", "chegou": "/app/clientes", "resultado": "passou" },
  "problemas_do_plugin": [{ "onde": "conferirContexto", "texto": "e-mail só no menu" }]
}
```

O guard não precisa de persona: sua trilha é `acesso-guard.jsonl`. O relatório tem **uma linha própria** para cada cenário de acesso (guard, primeira tela, redirect), fora da conta das histórias. `problemas_do_plugin` vão para "Defeitos do próprio plugin".

## 8. `defeitos.json` (memória dos defeitos, em `.scratch/<feature>/`)

```json
{ "defeitos": [{
  "id": "D-002", "titulo": "busca sensível a acento", "gravidade": "media", "historias": ["H6"],
  "estado": "aberto", "desde_rodada": "2026-11-15T09:00:00Z", "ultima_vez_visto": "2026-11-15T09:00:00Z",
  "reconferido_na_ultima_rodada": true, "arquivo": "defeitos/D-002.md"
}] }
```

`estado`: `aberto` | `corrigido`. O relatório **carrega todos os abertos** da rodada anterior. Saem de `aberto` só quando (a) alguém marca `corrigido` ou (b) a rodada reexplorou a história e o defeito **não apareceu** (o relatório diz qual entrada do verificador mostrou isso). Aberto não reexplorado continua no veredito, com `reconferido_na_ultima_rodada: false` e a marca **"não reconferido nesta rodada"**.

## 9. `testes-existentes.json`

```json
{
  "lido_em": "2026-11-15T19:00:00Z",
  "marcados": [{ "arquivo": "e2e/jornada-j2.spec.ts", "teste": "J2 · H12, H10: registra com Enter...", "jornadas": ["J2"], "historias": ["H12", "H10"], "passou": true }],
  "sem_marca": [{ "arquivo": "e2e/login.spec.ts", "teste": "apaga o contato", "passou": true }],
  "casados": [{ "arquivo": "e2e/login.spec.ts", "teste": "apaga o contato", "historias": ["H9"], "como": "nome e tela", "passou": true }]
}
```

`passou`: `true`, `false` ou `null` (não rodou). Teste que **falhou** guarda a `saida` (erro do Playwright, sem cores) e vira achado de regressão `E<n>` (seção 4). Só teste que **passou** conta: as histórias dele (marcadas ou `casados`) saem do lote da persona (conferência visual não), do pacote da cristalização e da reconferência do verificador. `sem_marca` que o orquestrador não casou vai ao relatório como "teste sem histórias" e não bloqueia.

## 10. Rodada com `alvo`

A conta do relatório fecha só sobre as histórias do alvo e o relatório diz que a rodada é **parcial** (`ReportFormat.md`). O total da spec não entra como "não rodou".
