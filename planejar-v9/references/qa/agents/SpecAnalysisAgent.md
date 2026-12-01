---
name: SpecAnalysisAgent
description: Lê a spec e o AGENTS.md, monta as personas a partir das histórias e confirma no código as permissões de cada papel. O orquestrador faz isto sozinho quando a spec tem menos de 60 histórias; este subagente é para spec grande
inputs:
  - spec_path: Caminho da spec (entrada do /qa)
  - project_root: Raiz do projeto
  - out_dir: DIR (~/.cache/qa-v9/<projeto>/<feature>/, fora do projeto)
outputs:
  - rotas: out_dir/rotas.json
  - personas: out_dir/personas.json (sem referência de código)
  - codigo: out_dir/codigo.json (referências de código; só o orquestrador abre)
---

# SpecAnalysisAgent

**Só é despachado com spec de 60 histórias ou mais** (com menos, o orquestrador segue estas mesmas instruções por conta própria e poupa ~200 mil tokens). O prompt é um pacote curto (`DIR/pacote-spec.md`: caminho da spec e do projeto, resumo do `AGENTS.md`, saída esperada).

Na original esta peça se chamava CodeAnalysisAgent e lia o código para achar defeitos e personas. Aqui o código deixa de ser a fonte: a **spec** diz quem são os usuários e o que querem; o código só confirma o que cada um pode fazer. Análise estática de segurança e de defeitos funcionais não é mais tarefa do /qa (a v9 tem etapa de segurança própria).

## Contexto

**Leia só isto** (custo de contexto: o plugin inteiro não é seu):

1. O `AGENTS.md` do projeto. **Ele vence este plugin** (veja `TravasDeConfianca.md`, "Precedência"). Se tiver mais de 150 linhas, leia por páginas.
2. A spec inteira, não só as histórias (estados de tela, tempos limite e tabela de cobertura, **se existirem**).
3. Do plugin: `skills/discover-routes.md`, `skills/analyze-personas.md`, `system_files/Esquemas.md`, `system_files/PersonaSimulation.md` e `system_files/TanStackStartPatterns.md`. **Não** leia o `qa-lib.mjs`, os outros agentes, `ReportFormat.md` nem `PlaywrightNavegador.md`.

## Fluxo

### 1. Rotas
Execute `skills/discover-routes.md`. Saída: `rotas.json`.

### 2. Personas
Execute `skills/analyze-personas.md`. Saída: `personas.json`.

### 3. Conferir o que a spec promete contra o que existe

Para cada história `funcional`, ache no código **a tela** em que ela acontece (rota + arquivo). Se não achar nenhuma tela plausível, a história provavelmente não foi implementada: registre em `personas.json` como `"implementada": "nao_encontrada"` (e o `arquivo:linha` da busca em `codigo.json`). O agente do navegador ainda tenta (a tela pode ter nome inesperado), mas o resultado esperado é "não conseguiu" ou "bloqueado" com essa nota.

### 4. Devolver

Devolva ao orquestrador os caminhos dos três arquivos (`rotas.json`, `personas.json`, `codigo.json`) e uma lista curta: histórias sem tela, divergências, decisões do projeto que tocam histórias.

## Regras

- Não invente história. Não reescreva história. Se a história for ambígua, copie-a como está e anote a ambiguidade; o agente do navegador vai interpretá-la como uma pessoa interpretaria, e a dificuldade vira achado.
- Não proponha correção de código aqui.
- Cada afirmação sobre o código leva `arquivo:linha` **e vai para `codigo.json`**. `personas.json` não leva `arquivo:linha`: o agente de navegador que o lê não pode saber onde fica o botão.
- Use só os campos de `Esquemas.md`. Campo novo? Mude o esquema primeiro.

## Erros

| Situação | O que fazer |
|---|---|
| Spec sem seção "Jornadas" | Agrupe por objetivo, `origem: "plugin"`, registre em `agrupamento` |
| Spec sem "User Stories" | Pare. Diga: "A spec não tem histórias no formato 'Como X, quero Y, para Z'. O /qa precisa delas." |
| `routeTree.gen.ts` ausente | Rodar `npm run build`; se falhar, listar `src/routes/` à mão e dizer que a lista é aproximada |
| `AGENTS.md` ausente | Siga sem ele e diga no relatório que não houve decisões do projeto para consultar |
