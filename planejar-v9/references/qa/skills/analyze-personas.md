---
name: analyze-personas
description: Lê as histórias de usuário da spec, agrupa por papel e monta as personas (formato de Esquemas.md); o código só confirma permissões e vai para um arquivo à parte
category: spec-analysis
---

# Skill: Personas da spec

Detalhes e fichas em `system_files/PersonaSimulation.md`. Aqui, só a ordem do trabalho.

## Entradas

- `spec_path`: caminho da spec.
- `rotas`: `DIR/rotas.json`.
- `agents_md`: o `AGENTS.md` do projeto (para as decisões deliberadas).

## Passos

### 1. Extrair as histórias

Na seção "User Stories" da spec, pegue cada item "Como X, quero Y, para Z" (ou "As a/As an X, I want Y, so that Z"), com o número da spec (H1, H2...). Se a seção não existir ou nenhuma história tiver o formato, **pare e avise**: sem histórias não há o que validar, e o /qa não inventa histórias a partir do código.

Guarde o texto original da história; ele aparece no relatório.

### 2. Extrair as jornadas

Seção "Jornadas" da spec (`J1 ...: histórias 1, 3, 4`), **se existir**; tabela de cobertura e estados de tela **se existirem** (a spec do `to-spec` nem sempre os tem: não os procure como se fossem obrigatórios). Cada história fica com:

- `jornadas`: **lista** dos códigos `Jn` que a cobrem (uma história pode estar em duas; **pode ser vazia**: história fora de jornada);
- `tipo`: `funcional`, `conferencia_visual`, `teste_proprio` ou `nao_testavel`, como a tabela de cobertura disser. Sem tabela: `funcional`, e "celular" ou "aparência" no texto vira `conferencia_visual`. `teste_proprio` leva `{ existe, arquivo, bloqueia }` (procure o teste no projeto; `bloqueia: true` se a história é de **segurança** (isolamento, permissão, login) ou de **perda de dado**); `nao_testavel` leva `{ motivo }` (ex.: "depende de salvar", quando a rodada é só de tela);
- `salva_dado` e `risco_para_impaciente` (`{ sim, motivo }`: formulário, envio ou navegação que pode quebrar).

**Spec sem a seção "Jornadas":** agrupe por objetivo, nomeie `J1`, `J2`..., marque `origem: "plugin"` e registre o critério em `agrupamento` (regras em `PersonaSimulation.md`, "Spec sem Jornadas"). A história de sair fica na última jornada.

Numeração: a spec numera "1.", "2."; o id é `H` + o número (`H1`). Anote isso uma vez no `agrupamento.motivo` se a spec não usar o prefixo.

### 3. Agrupar por papel

Uma persona por papel X. Contexto da história ("sem nenhum cliente ainda", "novo") vira `estado_inicial`, não persona nova. Veja as regras em `PersonaSimulation.md`.

### 4. Confirmar permissões no código

Para cada persona, 3 a 5 linhas: o que ela alcança, o que o código barra, e se o código distingue o papel. Sempre com `arquivo:linha`. Divergência spec x código vai para `divergencias_com_codigo`.

**Estas linhas vão em `codigo.json`, não em `personas.json`** (`Esquemas.md`, 1b): o agente de navegador não recebe nem lê código. Em `personas.json` entra só a divergência escrita em palavras de quem usa (`divergencias`), sem arquivo nem linha.

### 5. Escolher os perfis

`perfil_padrao`: `metodico` (ou `explorador`/`confuso` se as histórias pedirem; uma frase com o motivo). O **impaciente** não é um segundo perfil geral: ele entra nas histórias com `risco_para_impaciente.sim` (modo econômico; com `--completo`, em todas).

### 6. Decisões deliberadas

No `AGENTS.md`, procure o que ele registra como decisão ("de propósito", "trade-off", "aceitável", "não usamos"). Liste as que tocam alguma história em `decisoes_do_projeto` com o trecho. Quando o agente achar algo que bate numa delas, é trade-off, não defeito (veja `TravasDeConfianca.md`, trava e).

### 7. Salvar

Dois arquivos em `DIR` (`~/.cache/qa-v9/<projeto>/<feature>/`, fora do projeto), nos formatos de `system_files/Esquemas.md`:

- `personas.json` (esquema 1): para o orquestrador e para os agentes de navegador. **Sem referência de código.**
- `codigo.json` (esquema 1b): `permissoes_no_codigo`, `telas` e `divergencias_com_codigo`, com `arquivo:linha`. **Só o orquestrador abre.**

A `conta_de_teste.email` sai **resolvida** (`qa-<id>-<timestamp>@exemplo.test`, com o timestamp do momento).

## Relato ao usuário

```
Personas da spec
================
12 histórias, 1 persona: vendedor
  perfil padrão: metódico · impaciente em 5 histórias (formulário ou envio)
  histórias funcionais: 10 | conferência visual: 1 | teste próprio: 1
  jornadas: da spec (ou: agrupadas pelo plugin, a spec não tem a seção)
Divergências spec x código: nenhuma
```
