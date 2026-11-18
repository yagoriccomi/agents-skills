#!/bin/bash

INPUT=$(cat)

# Detecta se o payload veio do Antigravity (.toolCall.args.CommandLine) ou do Claude Code (.tool_input.command)
IS_AGY=$(echo "$INPUT" | jq -r 'if .toolCall != null then "1" else "0" end' 2>/dev/null)
if [ "$IS_AGY" = "1" ]; then
  COMMAND=$(echo "$INPUT" | jq -r '.toolCall.args.CommandLine // ""')
else
  COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // ""')
fi

DANGEROUS_PATTERNS=(
  "git push"
  "git reset --hard"
  "git clean -fd"
  "git clean -f"
  "git branch -D"
  "git checkout \."
  "git restore \."
  "push --force"
  "reset --hard"
)

for pattern in "${DANGEROUS_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -qE "$pattern"; then
    MSG="BLOCKED: '$COMMAND' matches dangerous pattern '$pattern'. The user has prevented you from doing this."
    if [ "$IS_AGY" = "1" ]; then
      jq -nc --arg reason "$MSG" '{decision: "deny", reason: $reason}'
      exit 0
    else
      echo "$MSG" >&2
      exit 2
    fi
  fi
done

if [ "$IS_AGY" = "1" ]; then
  echo '{"decision":"allow"}'
fi
exit 0
