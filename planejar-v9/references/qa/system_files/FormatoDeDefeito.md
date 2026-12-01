# Formato de defeito

Um arquivo por defeito em `.scratch/<feature>/defeitos/D-NNN.md` (gravado de uma vez no fim da rodada, junto com `defeitos.json`: a memória dos defeitos abertos, esquema 8), só para o que o verificador **confirmou**. Substitui o "bug enriquecido" e os arquivos de issue da original. O defeito é escrito para quem vai corrigir: reproduz, vê a prova, sabe qual história quebrou.

```markdown
---
id: D-001
titulo: "Salvar cliente duas vezes cria dois registros"
gravidade: alta            # crítica | alta | média | baixa
classe: corrigivel         # corrigivel | cobertura_ausente | defeito_do_plugin (trade_off e falso_positivo não têm arquivo)
historias: [H4]
jornada: J1
persona: vendedor
perfil: impaciente
verificado: confirmado     # confirmado | a-verificar
rodada: 1
---

# D-001: Salvar cliente duas vezes cria dois registros

**Gravidade:** alta · **Histórias:** H4 (J1) · **Persona:** vendedor, perfil impaciente

## O que a pessoa queria
"Como vendedor, quero adicionar um cliente com nome, e-mail e situação, para começar a acompanhá-lo."

## O que aconteceu
Passos feitos (como aconteceu, não como roteiro):
1. Entrou em `/app/clientes`, abriu "Novo cliente", preencheu `[QA] Carla` e `carla@exemplo.test`.
2. Clicou em "Adicionar" duas vezes em seguida, porque nada indicou que estava salvando.

**Esperado (spec / AGENTS.md):** um cliente na lista.
**Obtido:** duas linhas `[QA] Carla`, e as duas continuam depois de recarregar.

## Prova
- Captura: `../capturas/vendedor-h4-duplicado.png`
- Trilha: `../trilhas/vendedor-impaciente.jsonl`, linhas 14 a 17
- Depois de recarregar: 2 linhas com o e-mail
- Reproduzido pelo verificador: sim, em contexto limpo

## Onde olhar no código
`src/lib/clientes-fns.ts` (criar cliente) e o diálogo em `src/routes/_app/app/clientes.tsx`: o botão não fica desabilitado enquanto salva. *(Pista, não diagnóstico; confirme antes de corrigir. `diagnosing-bugs` do catálogo Matt serve para isso.)*

## Como saber que foi corrigido
1. Rodar de novo o cenário H4 no perfil impaciente: uma linha só.
2. O teste `J1 · H4` em `e2e/jornada-j1.spec.ts` confere o envio duplicado.
```

## Campos

- **id**: `D-<rodada>-<jornada>-<n>` (ex.: `D-VJ2-J4-01`; o prefixo é o do ticket da rodada, VJ ou F3), como em [jornadas](../../jornadas.md). Mudou a rodada, o id do mesmo defeito se mantém.
- **gravidade**: tabela de `ReportFormat.md`.
- **classe**: trava (e) de `TravasDeConfianca.md`. `trade-off` e `falso-positivo` **não** viram arquivo de defeito: ficam só nas seções do `jornadas.md`. Se existir arquivo, é `corrigivel` ou `cobertura_ausente` (abaixo).
- **verificado**: só `confirmado` vira arquivo de defeito. "A verificar" fica no `jornadas.md`.

## Regras

- **Esperado vem da spec ou do `AGENTS.md`**, nunca "do que seria bom". Cite a história.
- **Prova real:** captura que existe, linha da trilha que existe.
- **Sem remédio inventado.** A seção "Onde olhar" é pista; o relatório não escreve o conserto, o ticket de correção faz.
- Defeito de acabamento (baixa) pode ficar só na tabela de achados, sem arquivo próprio.

## Defeito de cobertura ausente

Quando o defeito é "falta o teste que a spec manda" (`classe: cobertura_ausente`, ex.: isolamento entre contas), o arquivo diz **qual teste falta**, não o que a pessoa viu na tela:

- **O que falta:** "teste de servidor que cria duas contas e prova que a B não lista os clientes da A".
- **Onde a spec manda:** história e trecho.
- **Como saber que foi corrigido:** o teste existe, roda no `npm run e2e`/`npm test` e falha quando se tira o filtro por dono.
- Gravidade: **alta** quando o risco é dado de outra conta (segurança); senão média.

Esse defeito cobra o **ticket**, não o código do app (que pode estar certo). O `/qa` não escreve esse teste.
