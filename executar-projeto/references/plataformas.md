# Plataformas

A skill roda em quatro ambientes. Identifique o seu pelas ferramentas da sessão e leia só a coluna dele. Se uma ferramenta citada aqui não existir na sessão, use a equivalente que existir; não invente nome nem parâmetro.

| Item | Claude Code | Codex | Antigravity | OpenClaude |
|---|---|---|---|---|
| Arquivo de regras do projeto | `CLAUDE.md` | `AGENTS.md` | `GEMINI.md` ou `AGENTS.md` | `CLAUDE.md` |
| Pasta de skills | `~/.claude/skills` | `~/.agents/skills` | `~/.gemini/config/skills` | `~/.openclaude/skills` |
| Usar outra skill | ferramenta `Skill`, ou ler `../<nome>/SKILL.md` | ler `../<nome>/SKILL.md` | ler `../<nome>/SKILL.md` | ferramenta `Skill`, ou ler `../<nome>/SKILL.md` |
| Definição dos agentes | `~/.claude/agents/<nivel>.agent.md` | `~/.codex/agents/<nivel>.agent.toml` | `~/.gemini/config/agents/<nivel>.md` | `~/.openclaude/agents/<nivel>.agent.md` |
| Lançar agente | `Agent` com `subagent_type: "<nivel>"` e `run_in_background: true`. Não use `isolation: "worktree"`: a worktree irmã já vem no brief. | Subagente nomeado `<nivel>`, pelo mecanismo de subagentes da sessão. | `invoke_subagent` com `TypeName: "<nivel>"`, `Workspace: "inherit"`, `Prompt` igual ao brief. | Como no Claude Code. |
| Acompanhar e parar agentes | Notificação automática ao terminar; `TaskStop` para interromper. | O que a sessão oferecer. | `manage_subagents` (`kill_all` para interromper), `send_message`. | Como no Claude Code. |
| Medidor de limite de uso | `get_usage`, só no app desktop. No terminal não há. | Não há. | Não há. | Não há. |

Sem medidor, a regra de parada é o primeiro erro de limite devolvido pela plataforma.

## Níveis e modelos

| Nível | Claude Code | Codex | Antigravity | OpenClaude |
|---|---|---|---|---|
| `leve` | Haiku | esforço `low` | `Model: "flash_lite"` | o modelo definido em `leve.agent.md` |
| `medio` | Sonnet | esforço `medium` | `Model: "flash"` | o modelo definido em `medio.agent.md` |
| `alto` | Opus | esforço `high` | `Model: "inherit"` ou `"pro"` | o modelo definido em `alto.agent.md` |

No Codex os três níveis usam o modelo da sessão e mudam só `model_reasoning_effort`. No OpenClaude o modelo real depende do provedor configurado; se o nome do arquivo de agente não existir no provedor, o agente herda o modelo da sessão.

## Instalação dos agentes

As definições vivem em `assets/agentes/` desta skill e são copiadas pelo `sync-skills.ps1` e pelo `instalar-skills.bat`:

- `assets/agentes/*.agent.md` → Claude Code e OpenClaude
- `assets/agentes/antigravity/*.md` → Antigravity
- `assets/agentes/codex/*.agent.toml` → Codex

Antes do primeiro lançamento, confira que os três níveis existem na pasta de agentes da plataforma. O que faltar, copie de `assets/agentes/`.
