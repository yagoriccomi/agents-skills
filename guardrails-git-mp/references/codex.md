# Proteções do Git no Codex

Configurar um hook `PreToolUse` do Codex para bloquear publicação e descarte de alterações conforme solicitado: `git push`, `git reset --hard`, `git clean` com força, `git branch -D` e descarte amplo com `git checkout .` ou `git restore .`.

## Instalação quando solicitada

1. Respeitar o escopo informado. Se não estiver claro se a proteção deve valer para este projeto ou todos, perguntar somente essa escolha. Ler a configuração existente para evitar duplicação.
2. Copiar [assets/block-dangerous-git.py](../assets/block-dangerous-git.py) para `<repo>/.codex/hooks/` ou `~/.codex/hooks/`, conforme o escopo. Usar o Python real disponível no ambiente; o script só inspeciona JSON e nunca executa o comando recebido.
3. Acrescentar um handler ao `PreToolUse` de `.codex/hooks.json` no escopo escolhido, ou à configuração TOML existente se ela já concentrar os hooks. Preservar os demais eventos e handlers; não configurar duas cópias do mesmo bloqueio. O matcher `Bash` cobre os comandos de shell e `exec_command` no Codex.

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "^Bash$",
      "hooks": [{
        "type": "command",
        "command": "python CAMINHO_ABSOLUTO_DO_SCRIPT",
        "timeout": 10
      }]
    }]
  }
}
```

Substituir o comando pelo executável Python e caminho reais, com quoting correto para o shell do host e para JSON; o exemplo é um modelo, não um comando pronto. No Windows, resolver os caminhos sem depender de Bash ou jq.

4. Testar com JSON sintético via stdin: `git status` deve retornar 0; `git push origin main`, `git reset --hard HEAD`, `git clean -df` e `git branch -D teste` devem retornar 2. Testar também o payload real do host e o escopo local/global. Nunca executar os comandos destrutivos para testar o filtro.
5. O Codex exige revisão e confiança para hooks novos ou modificados. Se essa etapa estiver pendente, deixar os arquivos concretos preparados e orientar a revisão dos hooks na interface disponível; no CLI, usar `/hooks`. Não contornar esse controle nem afirmar que o bloqueio está ativo antes da verificação no cliente.

O filtro textual cobre os padrões documentados e variações comuns; aliases, comandos construídos dinamicamente e caminhos de ferramentas fora do hook podem escapar. Não apresentar esse hook como isolamento completo. Para outro conjunto de bloqueios, ajustar os padrões e ampliar os testes correspondentes.

Referência para verificar suporte e configuração no cliente instalado: [Hooks do Codex](https://learn.chatgpt.com/docs/hooks).
