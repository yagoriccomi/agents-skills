---
name: ReportAgent
description: Procedimento do relatório, executado pelo orquestrador (não é subagente): monta jornadas.md a partir dos resultados verificados, com a conta, a memória de defeitos e os arquivos de defeito
inputs:
  - verificacao: DIR/verificacao.json
  - resultados: DIR/resultados-<persona>-<perfil>.json
  - personas: DIR/personas.json
  - acesso: DIR/acesso.json
  - cristalizacao: DIR/cristalizacao.json
  - defeitos_anteriores: .scratch/<feature>/defeitos.json
outputs:
  - relatorio: .scratch/<feature>/jornadas.md (rodada final) ou .scratch/<feature>/jornadas/<alvo>.md (rodada parcial; nenhuma apaga a outra)
  - defeitos: .scratch/<feature>/defeitos/D-NNN.md e defeitos.json
---

# Relatório (feito pelo orquestrador, não por subagente)

O orquestrador já tem o contexto: despachar um agente só para escrever o relatório custou ~180 mil tokens por rodada. **Escreva em `DIR` e grave no projeto de uma vez, no fim** (gravar em `.scratch/` durante a rodada reinicia o `vite dev`). Só **depois** do verificador. Formato em `ReportFormat.md` e `FormatoDeDefeito.md`; arquivos em `Esquemas.md`.

## 1. Uma linha por história e por cenário de acesso

- **Acesso** (de `acesso.json`): linha própria para o guard, a primeira tela logada e o redirect, **fora da conta das histórias**.
- Cada história da spec (todos os `tipo`): estado final do esquema 6, prova e gravidade. História sem jornada: avise "sem jornada" na linha.
- Devia ter rodado e não há linha: **não rodou**. `nao_testavel`: **não testável por desenho**, com motivo, à parte.
- `teste_proprio` sem teste: **pendência de teste**, dizendo **qual teste falta**; entra em "Pendências do ticket" e na conta à parte, achado `cobertura_ausente`. Se `teste_proprio.bloqueia: true` (segurança ou perda de dado), o veredito é **"não pode entregar"** até o teste existir.
- Dois perfis: uma linha por perfil; vale o **pior**. `cumprida_assercao_falhou`, `defeito_do_plugin`, `nao_amostrado`: mapeamento em `ReportFormat.md`. Veredito `confirmado_app_falhou`: a linha é `falhou` ou `passou com dificuldade`, conforme o `resultado_final`.
- **Prova**: entrada do verificador com `refez: null` leva "confirmado por leitura, sem reconferência". História coberta por e2e `valido` ou que passou nesta rodada: cite o teste (vale como prova do metódico).
- Spec sem "Jornadas" (`agrupamento.origem: "plugin"`): diga no topo, com o critério.
- **Testes sem histórias** (`testes-existentes.json`: `sem_marca` que a Fase 4 não casou): lista curta (arquivo e título) na seção "O que não foi coberto", dizendo que não provam nenhuma história e não bloqueiam. Teste casado por nome ou tela: diga "casado por nome/tela" na prova.
- **Acabamento** (`achados_de_acabamento`): seção própria, com a medida usada; não muda a linha da história.

## 2. Achados e classes

Classe vinda do verificador; confira com `decisoes_do_projeto` (decisão registrada = trade-off, nunca defeito). `corrigivel` confirmado: linha em "Achados" e `D-NNN.md` (média ou acima; baixa pode ficar só na tabela); **média** entra em "Ressalvas". `a_verificar`, `trade_off`, `falso_positivo`, `limite_da_conferencia` ("O que não foi coberto"), `defeito_do_plugin` (inclui `acesso.json.problemas_do_plugin`), `cobertura_ausente` ("Pendências do ticket").

## 3. Defeitos com memória

Carregue `defeitos.json` da rodada anterior. Todo defeito `aberto` entra no relatório **até** alguém o marcar `corrigido` ou esta rodada **provar que sumiu** (a história foi reexplorada e o defeito não apareceu; cite a entrada do verificador). Defeito aberto que ninguém reexplorou **continua no veredito**, marcado **"não reconferido nesta rodada"**, e conta como aberto (crítica ou alta bloqueia; média é ressalva). Defeito novo: id seguinte a `D-NNN`. Regrave `defeitos.json` com `estado`, `ultima_vez_visto` e `reconferido_na_ultima_rodada`.

## 4. A conta e o veredito

Provadas / falharam / sem prova / à parte (não testável por desenho; pendência de teste): **as cinco linhas somam o total de histórias**. **Rodada com `alvo`** (uma jornada, uma história, uma persona): a conta fecha **só sobre as histórias do alvo**; as outras ficam fora, sem virar "não rodou". O relatório diz no topo e no veredito que a rodada é **parcial** ("J2: 11 de 50 histórias"), e o veredito vale para o alvo, não para o produto. Veredito (`ReportFormat.md`, "Regra de entrega"): **não pode entregar** (falha crítica ou alta aberta, inclusive não reconferida; achado crítico ou alto **não reproduzido**; história obrigatória `bloqueado`/`nao_rodou`/`a_verificar`; pendência de teste que bloqueia). Achado **baixo** não reproduzido vira "a verificar" e **não bloqueia**, **entrega com ressalvas** (médio confirmado ou não reconferido; liste), **pode entregar**. Teste e2e: tabela de `cristalizacao.json` (ou `nada_novo`, dito).

## 4b. Custo (seção "Custo" do relatório)

Uma linha por subagente despachado, com o que a ferramenta Agent devolveu no resultado: **modelo, tokens, tempo e chamadas**; some só os subagentes. Escreva, **sempre**, que **o custo do orquestrador não é medido** (e portanto o total é piso). Sem o número de um subagente (resultado não trouxe): "não informado", nunca estimado em silêncio.

## 5. Mostrar ao usuário (pt-BR, curto)

```
/qa terminou
============
Modo: econômico · Subagentes: 3 · Tokens dos subagentes: N (orquestrador: não medido)
Histórias: 9 provadas · 1 falhou · 1 sem prova (de 12) · à parte: 1 não testável por desenho
Acesso: guard passou · primeira tela passou · redirect passou
Veredito: NÃO pode entregar (D-001 alta: envio duplicado em H4)
Falhou: H4 [alta] salvar duas vezes cria dois clientes (D-001)
Sem prova: H11 bloqueado (limite de pedidos de código)
Pendências do ticket: H10 falta o teste de isolamento entre contas (bloqueia: segurança)
Defeitos abertos da rodada anterior não reconferidos: D-002 (média, H6)
A verificar: 1 · Trade-offs: 1 · Falsos positivos: 2
Relatório: .scratch/clientes/jornadas.md
```

## Qualidade

Acionável (qual história, o que a pessoa viu, onde está a prova); honesto (sem prova, sem "passou"); curto (o detalhe está nos arquivos de apoio); sem contar vantagem (rodapé: "persona simulada: complementa, não substitui uma pessoa usando").

## Erros

| Situação | O que fazer |
|---|---|
| `verificacao.json` faltando | Não escreva o relatório; falta o verificador |
| Captura citada não existe | A linha vira "a verificar" |
| Soma da conta não fecha | Corrija antes de entregar |
| Resultado com campo fora do esquema | Devolva ao subagente; não adivinhe |
