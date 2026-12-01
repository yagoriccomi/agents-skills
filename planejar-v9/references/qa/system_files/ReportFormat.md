# Relatório do /qa: `.scratch/<feature>/jornadas.md`

Formato da v9 (`references/jornadas.md`): **uma linha por história ou cenário**, com **passou**, **falhou**, **bloqueado** ou **não testado**, a **prova** e a **gravidade**. No fim, a conta. "Não testado" se divide em três coisas que **nunca se misturam** (`Esquemas.md`, esquema 6): **não rodou**, **não testável por desenho** e **pendência de teste**.

## Onde fica tudo

Durante a rodada **nada é gravado no projeto** (gravar em `.scratch/` reinicia o `vite dev`). O material de apoio (capturas, trilhas, sessões, resultados, `verificacao.json`, pacotes, `dev.log`) fica em `~/.cache/qa-v9/<projeto>/<feature>/`. No fim, **de uma vez**, vão para o projeto só:

```
.scratch/<feature>/
├── jornadas.md        # o relatório da rodada final (único arquivo que o usuário precisa ler)
├── jornadas/<alvo>.md # um por rodada parcial (J1.md, J2.md...)
├── defeitos.json      # memória dos defeitos (Esquemas.md, esquema 8)
└── defeitos/          # D-001.md, D-002.md... (FormatoDeDefeito.md); capturas citadas ficam copiadas aqui
```

`<feature>` é o nome da pasta da spec. **Rodada parcial** (`alvo: J<n>`) grava `.scratch/<feature>/jornadas/<alvo>.md`; a **rodada final** grava `.scratch/<feature>/jornadas.md` e cita as parciais (uma linha por parcial, com data e veredito). Nenhuma apaga a outra; só a mesma rodada regravada substitui o próprio arquivo (com data e número da rodada). Rodada final sem verificador (nada a verificar) escreve a linha "verificador: nada a verificar (todas as histórias provadas por e2e que passou)" na seção de custo.

## Estrutura do `jornadas.md`

```markdown
# Jornadas: <feature>
Rodada 1 · 2026-11-15 · modo econômico · spec: `.scratch/clientes/spec.md` · servidor local http://localhost:3000
Personas: vendedor (metódico; impaciente nas histórias com formulário) · Verificador: confirmou 6 de 6 conferidas (4 sucessos fora da amostra) · Subagentes: 3 (custo na seção "Custo")
Jornadas: agrupadas pelo plugin (a spec não tem a seção "Jornadas"): J1 começar, J2 dia a dia, J3 sair. Critério: objetivo da pessoa.

## Conta das histórias

| | Quantas |
|---|---|
| Provadas (passou, com ou sem dificuldade) | 9 de 12 |
| Falharam | 1 (H4) |
| Sem prova (bloqueado, não rodou, a verificar) | 1 (H11) |
| **À parte: não testável por desenho** | 1 (H13: depende de salvar) |
| **À parte: pendência de teste** | 1 (H10: falta teste de isolamento entre contas) |

Veredito: **não pode entregar** (falha alta aberta em H4; H11 obrigatória sem prova).

## Acesso (fora da conta das histórias)

| Cenário | Resultado | Prova |
|---|---|---|
| ACESSO-guard: página protegida sem login | passou | `capturas/acesso-guard.png`: vai para `/login?redirect=/app` |
| ACESSO-primeira-tela: primeira tela logada | passou | `capturas/acesso-primeira-tela.png` |
| ACESSO-redirect: login com `?redirect=` cai na rota pedida | passou | de `/login?redirect=/app/clientes` para `/app/clientes` |

## Histórias e cenários

| ID | História / cenário | Persona · perfil | Resultado | Prova | Gravidade | Classe |
|---|---|---|---|---|---|---|
| H2 | Ver a lista dos clientes | vendedor · metódico | passou | `capturas/vendedor-h2-lista.png`; lista com 3 linhas, igual depois de recarregar; teste `J2` | | |
| H4 | Adicionar cliente | vendedor · impaciente | **falhou** | `capturas/vendedor-h4-duplicado.png`; duas linhas "[QA] Carla" depois de dois cliques | alta | corrigível (D-001) |
| H6 | Buscar | vendedor · metódico | passou, sem conferência do verificador (amostra) | `capturas/...` | | |
| H10 | Isolamento entre contas | | **pendência de teste** | falta: teste no servidor que prova que a conta B não vê dado da A (pedido no ticket 07) | | cobertura ausente |
| H13 | Alternar visão | | não testável por desenho | depende de salvar | | |

História sem jornada (`jornadas: []`) leva "sem jornada" na linha. **Testes sem histórias** (testes e2e que nenhuma marca nem casamento por nome ou tela ligou a uma história) vão numa lista curta em "O que não foi coberto", sem bloquear.

## Achados

Um por linha; os detalhados têm arquivo em `defeitos/`.

| ID | Achado | Gravidade | Classe | Histórias |
|---|---|---|---|---|
## Defeitos abertos da rodada anterior

De `defeitos.json`: todo defeito `aberto` aparece até ser marcado `corrigido` ou a rodada provar que sumiu. Não reexplorado nesta rodada: **"não reconferido nesta rodada"**, e continua no veredito.

## Acabamento

Asserções de acabamento (tamanho de alvo, cor, espaçamento) que falharam, uma linha cada, **com a medida usada** (alvo de toque: área clicável real, com `::after` e padding). Não mudam a linha da história.

## Ressalvas (defeitos médios confirmados)
Só com defeito **médio** confirmado (ou aberto e não reconferido) e nenhum crítico/alto: muda o veredito para "entrega com ressalvas". Ex.: D-002 (média): <o que atrapalha e a saída> — H5

## A verificar (não conta como falha nem como prova)
<achado que não se reproduziu ou que o verificador não confirmou, com o que falta e, se foi o caso, "tentado com login descartável">. Achado baixo aqui **não bloqueia** a entrega.

## Trade-offs (decisões do projeto, não são defeito)
<achado> — registrado em `AGENTS.md:126`: "<trecho>"

## Falsos positivos (voltam como contexto na próxima rodada)
<o que parecia defeito> — motivo: <seletor errado, clique antes da hidratação...>

## Defeitos do próprio plugin
`defeito_do_plugin` e `acesso.json.problemas_do_plugin` (lib, esquema, instrução): o plugin errou, não o app. Vazio se nada.

## Pendências do ticket
Uma linha por teste que falta (`teste_proprio` sem teste), dita como tarefa: "escrever o teste de servidor de isolamento entre contas (H10)"; marque **bloqueia** quando é de segurança ou perda de dado. O `/qa` não gera esse teste.

## Testes e2e

| Jornada | Arquivo | Histórias | Estado |
|---|---|---|---|
| J2 | `e2e/jornada-j2.spec.ts` | H2, H6, H7, H8, H9 | válido (passou 2 vezes rodando, junto com os outros, sessão do `setup`) |

Arquivos novos em `e2e/` e a mudança em `playwright.config.ts` ainda não revisados por pessoa. Sem nada novo a cristalizar: diga `nada_novo` e quais testes já cobrem.

## Custo

| Subagente | Modelo | Tokens | Tempo | Ferramentas |
|---|---|---|---|---|
| BrowserTestAgent vendedor · metódico | sonnet | 258.839 | 12,0 min | 30 |
| VerifierAgent | opus | 182.437 | 2,8 min | 14 |
| **Total dos subagentes** | | **441.276** | **14,8 min** | 44 |

Cada linha vem do resultado da ferramenta Agent (tokens, tempo, chamadas). **O custo do orquestrador (login, dados, análise, pacotes, relatório) não é medido**: a ferramenta só devolve o dos subagentes; o total acima é piso, não o gasto da rodada.

## O que não foi coberto

<não rodou e por quê; o que fica para a publicação; limites da conferência, ex.: "voltar outro dia" provado por recarga, não por login novo>
```

## Resultado de cada linha

Usa as palavras da v9 mais as três de cima. Mapeamento a partir do que o agente diz (`Esquemas.md`) e do verificador:

| Agente | Verificador | Linha |
|---|---|---|
| `conseguiu` | confirmado ou não amostrado | **passou** (se não amostrado: "sem conferência do verificador (amostra)") |
| `conseguiu_com_dificuldade` | confirmado | **passou**, com a dificuldade escrita no resultado e um achado (gravidade média ou baixa) |
| `cumprida_assercao_falhou` | asserção errada (contradito) | **passou**, e o achado da asserção é falso positivo |
| `cumprida_assercao_falhou` | `confirmado_app_falhou` | **falhou** ou **passou com dificuldade**, conforme o `resultado_final` |
| `nao_conseguiu` | confirmado | **falhou**, com achado |
| `bloqueado` | | **bloqueado**, com o motivo |
| `nao_testavel_por_desenho` | | **não testável por desenho**, com o motivo; **conta à parte** |
| `defeito_do_plugin` | | linha **não testado** com o motivo `plugin`, e entrada em "Defeitos do próprio plugin" |
| (devia ter rodado e não rodou) | | **não rodou** |
| `teste_proprio` sem teste | | **pendência de teste** (qual falta) |
| qualquer | contradito / não confirmado | o resultado muda ou a linha vira **a verificar**, e o achado vai para "A verificar" |

Dois perfis na mesma história: vale o **pior**; as duas linhas aparecem.

## Prova (obrigatória, trava a)

Cada linha **passou** ou **falhou** cita a captura, o que apareceu e, havendo dado, o resultado depois de recarregar; sem prova não é `passou` nem `falhou`. Teste e2e que cobre a história: cite o arquivo e que passou (vale como prova do perfil metódico). Verificador sem reconferência (`refez: null`): "confirmado por leitura, sem reconferência".

## Gravidade

| Gravidade | O que é |
|---|---|
| **crítica** | perda de dado ou segurança (ex.: dado de outra conta aparece, guard aberto, dado some depois de recarregar) |
| **alta** | jornada bloqueada (a pessoa não consegue fazer o que veio fazer) |
| **média** | atrapalha, mas tem saída |
| **baixa** | acabamento |


Régua de toque (celular): vale a **área clicável real** (`alvoDeToque`: inclui `::after` e padding), não a caixa visível; abaixo de 44 px é **baixa** e vai em "Acabamento", a menos que impeça a história (então **alta**).

## Regra de entrega

1. **Não pode entregar**: falha **crítica ou alta** aberta (inclusive defeito da rodada anterior não reconferido), **ou** achado **crítico ou alto** que o verificador **não reproduziu** (`nao_confirmado`), **ou** história obrigatória `bloqueado`, `nao_rodou` ou `a_verificar` (a história sem prova do objetivo, não um achado dela), **ou** `pendencia_de_teste` de história com `teste_proprio.bloqueia` (segurança: isolamento, permissão, login; ou perda de dado) até o teste existir.
2. **Entrega com ressalvas**: nada do item 1, mas **defeito médio** confirmado ou aberto não reconferido (ou `passou_com_dificuldade` com achado médio). O veredito **lista** os defeitos. Não bloqueia. Achado **médio** não reproduzido entra na lista como "não reproduzido".
3. **Pode entregar**: nada dos anteriores.
4. **`nao_testavel_por_desenho` não bloqueia** nunca (conta à parte, com o motivo; o veredito pode dizer "pronto para a fatia de tela"). **`pendencia_de_teste` comum** (sem `bloqueia`) não entra nos itens 1 a 3, mas **é cobrada no ticket**. Acabamento e cenários de acesso aprovados não mudam o veredito; acesso que falhou (guard furado) é crítico.

**Achado não reproduzido (`nao_confirmado`):** o verificador antes tenta com um **login descartável próprio** quando o achado depende de sessão nova (`VerifierAgent.md`). Se ainda não reproduz: **crítico ou alto bloqueia**; **baixo** (e médio, só listado) vira **"a verificar" e NÃO bloqueia a entrega**. A história que gerou o achado continua com a linha que o agente e as provas dela sustentam; só ficam sem prova as que dependem do achado.

`nao_rodou` bloqueia; `nao_testavel_por_desenho` não: nunca troque um pelo outro para limpar o veredito. O implementador corrige e o cenário que falhou roda de novo.

## A conta

Provadas (`passou`, com ou sem dificuldade: confirmado, por amostra ou por teste que rodou) · falharam · sem prova (`bloqueado`, `nao_rodou`, `a_verificar`) · à parte (`nao_testavel_por_desenho`, `pendencia_de_teste`). **As cinco linhas somam o total de histórias da spec**; se não somam, o relatório está errado. **Exceção, rodada com `alvo`:** a conta fecha só sobre as histórias do alvo (as cinco linhas somam o tamanho do alvo), o relatório escreve no cabeçalho e junto do veredito **"rodada parcial: <alvo>, N de M histórias"**, e o veredito vale para o alvo, não para o produto.
