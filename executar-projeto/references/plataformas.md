# Plataformas

A skill roda em quatro ambientes. Identifique o seu pelas ferramentas da sessão e leia só a coluna dele. Se uma ferramenta citada aqui não existir na sessão, use a equivalente que existir; não invente nome nem parâmetro.

| Item | Claude Code | Codex | Antigravity | OpenClaude |
|---|---|---|---|---|
| Arquivo de regras do projeto | `CLAUDE.md` | `AGENTS.md` | `GEMINI.md` ou `AGENTS.md` | `CLAUDE.md` |
| Pasta de skills | `~/.claude/skills` | `~/.agents/skills` | `~/.gemini/config/skills` | `~/.openclaude/skills` |
| Usar outra skill da suíte | ferramenta `Skill`, ou ler `../<nome>/SKILL.md` | ler `../<nome>/SKILL.md` | ler `../<nome>/SKILL.md` | ferramenta `Skill`, ou ler `../<nome>/SKILL.md` |
| Skills do Matt Pocock | plugin: `Skill` com `mattpocock-skills:<nome>` | plugin `mattpocock-skills` | cópia em `~/.gemini/config/skills/<nome>` | cópia em `~/.openclaude/skills/<nome>` |
| Definição dos agentes | `~/.claude/agents/<nivel>.agent.md` | `~/.codex/agents/<nivel>.agent.toml` | `~/.gemini/config/agents/<nivel>.md` | `~/.openclaude/agents/<nivel>.agent.md` |
| Lançar agente | `Agent` com `subagent_type: "<nivel>"` e `run_in_background: true`. Não use `isolation: "worktree"`: a worktree irmã já vem no despacho. | Subagente nomeado `<nivel>`, pelo mecanismo de subagentes da sessão. | `invoke_subagent` com `TypeName: "<nivel>"`, `Workspace: "inherit"`, `Model` da tabela abaixo, `Prompt` igual ao despacho. | Como no Claude Code, com o `model` da tabela abaixo. |
| Acompanhar e parar agentes | Notificação automática ao terminar; `TaskStop` para interromper. | O que a sessão oferecer. | `manage_subagents` (`kill_all` para interromper), `send_message`. | Como no Claude Code. |
| Medidor de limite de uso | `get_usage`, só no app desktop. No terminal não há. | Não há. | Não há. | Não há. |

## Skills do Matt Pocock

Não moram na Master. O `atualizar-matt-skills.ps1` da Master instala o plugin (Claude Code e Codex, com atualização automática), renova a cópia do Antigravity e do OpenClaude e traduz só a `description` de cada skill; nome e instruções ficam em inglês. O `sync-skills.ps1` roda esse script no fim.

Skill do Matt ausente na sessão: rode o `atualizar-matt-skills.ps1` e abra uma sessão nova. Subagente sem a ferramenta de skills lê o `SKILL.md` pelo caminho absoluto que o despacho traz: no Claude Code, `~/.claude/plugins/cache/<marketplace>/mattpocock-skills/<versão>/skills/<grupo>/<nome>/SKILL.md`.

## Níveis e modelos

Os três níveis rodam com **esforço `low`** e **contexto de 256K** (não use variante de contexto estendido).

| Nível | `cx` (Codex) | `ag` (Antigravity) | `cc` (Claude) |
|---|---|---|---|
| `leve` | `cx/gpt-6-luna` | `ag/gemini-4-hydrogen-low` | `cc/claude-haiku-5-5` |
| `medio` | `cx/gpt-6.1-terra` | `ag/gemini-4-argon-low` | `cc/claude-sonnet-5-5` |
| `alto` | `cx/gpt-6.2-sol` | `ag/gemini-4-neon-low` | `cc/claude-opus-5-5` |

- **Claude Code** e **Codex** usam a coluna deles; o modelo já está na definição do agente.
- **OpenClaude** e **Antigravity** aceitam mais de uma família: use a coluna da família do modelo que está **orquestrando** a sessão (coordenador Claude lança agentes `cc/`, coordenador Gemini lança `ag/`, coordenador GPT lança `cx/`). Passe o modelo no lançamento; ele vence o que está no arquivo do agente.
- Modelo da tabela que não existe no provedor configurado: o agente herda o modelo da sessão. Avise o usuário em uma linha.

## Limite de uso

Com medidor, leia-o antes de lançar agentes e a cada entrega recebida. Pare se a janela de 5 horas tiver menos de 10 % restante, ou se a semanal estiver em 95 % ou mais. Sem medidor, pare no primeiro erro de limite devolvido pela plataforma. Ao parar, siga "Pausa pedida ou limite de uso" do `SKILL.md`.

## Instalação dos agentes

As definições vivem em `assets/agentes/` desta skill e são copiadas pelo `sync-skills.ps1` e pelo `instalar-skills.bat`:

- `assets/agentes/*.agent.md` → Claude Code e OpenClaude
- `assets/agentes/antigravity/*.md` → Antigravity
- `assets/agentes/codex/*.agent.toml` → Codex

Antes do primeiro lançamento, confira que os três níveis existem na pasta de agentes da plataforma. O que faltar, copie de `assets/agentes/`.
