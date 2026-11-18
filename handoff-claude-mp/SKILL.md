---
name: handoff-claude-mp
description: Passa a conversa atual para um agente novo em segundo plano, que assume o trabalho imediatamente.
argument-hint: "Para que a próxima sessão será usada?"
disable-model-invocation: true
---

Escreva um resumo de passagem de bastão (handoff) da conversa atual, para que um agente novo consiga continuar o trabalho. Em vez de apenas salvá-lo, lance um agente em segundo plano semeado com o resumo como prompt:
- **No Antigravity (Gemini ou Claude):** chame `invoke_subagent` com `TypeName: "self"`, `Role: "<nome descritivo>"` e `Prompt: "<resumo do handoff>"` (ou, se o usuário pedir explicitamente uma sessão externa da CLI do Claude, rode `claude --bg --name "<nome descritivo>" "<resumo do handoff>"` via `run_command`).
- **No Claude Code CLI:** rode `claude --bg --name "<nome descritivo>" "<resumo do handoff>"`. Ele começa no diretório de trabalho atual e retorna imediatamente; o usuário o gerencia com `claude agents`.

Sempre passe um nome descritivo (em `Role` no `invoke_subagent` ou em `-n`/`--name` no `claude --bg`, por exemplo `"Corrigir bug de login"`); ele define o nome exibido na lista de subagentes/jobs e no seletor de sessões.

Inclua no resumo uma seção "skills sugeridas", nomeando quais skills o próximo agente deve carregar (chamando a ferramenta `Skill` no Claude Code ou lendo `~/.gemini/config/skills/<skill>/SKILL.md` com `read_file` no Antigravity).

Não duplique conteúdo já capturado em outros artefatos (specs, planos, ADRs, issues, commits, diffs). Referencie-os por caminho ou URL.

Suprima qualquer informação sensível, como chaves de API, senhas ou dados pessoais identificáveis, já que o resumo vira o prompt do agente.

Se o usuário tiver passado argumentos, trate-os como uma descrição do foco da próxima sessão e adapte o resumo a isso.
