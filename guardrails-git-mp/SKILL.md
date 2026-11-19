---
name: guardrails-git-mp
description: Configura hooks do Antigravity (Gemini/Claude), do Claude Code e do Codex para bloquear comandos git perigosos (push, reset --hard, clean, branch -D etc.) antes que sejam executados. Use quando o usuário quiser impedir operações git destrutivas, adicionar hooks de segurança do git, ou bloquear git push/reset no Antigravity, no Claude Code ou no Codex.
---

# Configurar Guardrails do Git

Configura um hook `PreToolUse` que intercepta e bloqueia comandos git perigosos antes que o agente (Antigravity com Gemini/Claude, Claude Code ou Codex) os execute.

## O que é bloqueado

- `git push` (todas as variantes, incluindo `--force`)
- `git reset --hard`
- `git clean -f` / `git clean -fd`
- `git branch -D`
- `git checkout .` / `git restore .`

Quando bloqueado, o agente recebe a recusa informando que ele não tem autoridade para executar esses comandos.

## Passos

### 1. Pergunte o escopo e o destino

Pergunte ao usuário:
- **Escopo:** instalar **apenas para este projeto** ou **para todos os projetos (global)**?
- **Ambiente:** configurar para **Antigravity**, **Claude Code**, **Codex** ou **todos os instalados (recomendado)**?

### 2. Copie o script do hook

Os scripts empacotados estão em:
- Bash (Linux/macOS/Git Bash): [assets/block-dangerous-git.sh](assets/block-dangerous-git.sh)
- PowerShell (Windows nativo): [assets/block-dangerous-git.ps1](assets/block-dangerous-git.ps1)

Ambos os scripts detectam automaticamente em runtime se o payload JSON veio do **Antigravity** (`.toolCall.args.CommandLine`, respondendo `{"decision":"deny","reason":"..."}`) ou do **Claude Code** (`.tool_input.command`, saindo com código `2` no stderr).

Copie para os destinos conforme o escopo escolhido:

- **Antigravity (Projeto):** `.agents/hooks/block-dangerous-git.ps1` (e/ou `.sh`)
- **Antigravity (Global):** `~/.gemini/config/hooks/block-dangerous-git.ps1` (e/ou `.sh`)
- **Claude Code (Projeto):** `.claude/hooks/block-dangerous-git.sh` (e/ou `.ps1`)
- **Claude Code (Global):** `~/.claude/hooks/block-dangerous-git.sh` (e/ou `.ps1`)

Em sistemas Unix, torne o `.sh` executável com `chmod +x`.

### 3. Adicione o hook às configurações

Adicione ao(s) arquivo(s) de configuração apropriado(s) (fundindo caso o arquivo já exista, sem sobrescrever outras configurações):

#### A. No Antigravity (`.agents/hooks.json` para projeto ou `~/.gemini/config/hooks.json` para global)

No Windows:
```json
{
  "git-guardrails": {
    "PreToolUse": [
      {
        "matcher": "run_command",
        "hooks": [
          {
            "type": "command",
            "command": "powershell -NoProfile -ExecutionPolicy Bypass -File \"./hooks/block-dangerous-git.ps1\""
          }
        ]
      }
    ]
  }
}
```
*(Em Linux/macOS, use `"command": "./hooks/block-dangerous-git.sh"`).*

#### B. No Claude Code (`.claude/settings.json` para projeto ou `~/.claude/settings.json` para global)

**Projeto** (`.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ]
  }
}
```

**Global** (`~/.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ]
  }
}
```

#### C. No Codex

O Codex usa script próprio em Python ([assets/block-dangerous-git.py](assets/block-dangerous-git.py)), `.codex/hooks.json` e exige revisão dos hooks pelo usuário. Leia `references/codex.md` e siga-o quando o ambiente escolhido incluir o Codex.

### 4. Pergunte sobre personalização

Pergunte se o usuário quer adicionar ou remover algum padrão da lista de bloqueio. Edite o script copiado conforme a resposta.

### 5. Verifique

Rode um teste rápido nos dois formatos de payload:

```bash
# Formato Claude Code (deve sair com código 2 e mensagem BLOCKED no stderr):
echo '{"tool_input":{"command":"git push origin main"}}' | <comando-do-script>

# Formato Antigravity (deve sair com código 0 e {"decision":"deny",...} no stdout):
echo '{"toolCall":{"name":"run_command","args":{"CommandLine":"git push origin main"}}}' | <comando-do-script>
```
